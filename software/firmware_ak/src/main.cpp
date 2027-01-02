// Firmware for all three hands with the AK45-10 motor: connects lib/gripper_app to the XIAO board.
//
//   control task    every ms: CAN, voltage of the robot, brake, motor control, button. Never waits for the other one
//   loop()          Modbus on RS485 and USB, text commands, flash
#include <Arduino.h>
#include <Preferences.h>
#include <driver/uart.h>
#include <esp_log.h>
#include <esp_system.h>
#include <esp_task_wdt.h>

#include "board.h"
#include "can_port.h"
#include "console.h"
#include "panel.h"
#include "usb_port.h"

namespace {

constexpr uint32_t CONTROL_STACK = 6144;

class Board : public app::Platform {
 public:
  void begin() {
    mutex_ = xSemaphoreCreateMutexStatic(&memory_);        // whoever holds it runs at the priority of whoever waits for it
    nvs_.begin("gripper_ak", false);
  }
  void lock() override { xSemaphoreTake(mutex_, portMAX_DELAY); }
  void unlock() override { xSemaphoreGive(mutex_); }
  size_t load(const char* key, void* data, size_t size) override {
    const size_t n = nvs_.isKey(key) ? nvs_.getBytesLength(key) : 0;
    return n == 0 || n > size ? n : nvs_.getBytes(key, data, size);
  }
  bool save(const char* key, const void* data, size_t size) override {
    beforeFlash();
    return nvs_.putBytes(key, data, size) == size;
  }
  bool erase(const char* key) override {
    if (!nvs_.isKey(key)) return true;
    beforeFlash();
    return nvs_.remove(key);
  }

 private:
  Preferences nvs_;
  StaticSemaphore_t memory_;
  SemaphoreHandle_t mutex_ = nullptr;
  // While the flash is written, interrupts wait. One of them ends the sending on RS485.
  static void beforeFlash() { uart_wait_tx_done(UART_NUM_1, pdMS_TO_TICKS(100)); }
};

Board board;
app::App gripper(board, BRAKE_WATTS);
app::RtuPort bus(gripper);
CanPort can;
UsbPort usb;
app::ButtonLed button(gripper);
TaskHandle_t controlTask;
volatile uint32_t longest = 0, late = 0;                   // us, and how often a tick came too late

const char* lastReset() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON: return "power on";
    case ESP_RST_BROWNOUT: return "supply too low (brown-out)";
    case ESP_RST_PANIC: return "CRASH, please report it";
    case ESP_RST_INT_WDT:
    case ESP_RST_TASK_WDT:
    case ESP_RST_WDT: return "WATCHDOG, a task hung, please report it";
    case ESP_RST_USB: return "USB port";
    case ESP_RST_SW: return "software";
    default: return "reset button or other";
  }
}

void health(app::Port& out) {
  out.print(app::Line("  board     ").s(ARDUINO_BOARD).s(", on for ").n(static_cast<long>(esp_timer_get_time() / 60000000)).s(" min").str());
  out.print(app::Line("  started   ").s(lastReset()).str());
  out.print(app::Line("  control   longest tick ").n(static_cast<long>(longest)).s(" us of 1000, ").n(static_cast<long>(late)).s(" times late").str());
  out.print(app::Line("  stack     never used: control ").n(static_cast<long>(uxTaskGetStackHighWaterMark(controlTask))).s(", loop ")
                .n(static_cast<long>(uxTaskGetStackHighWaterMark(nullptr))).s(" bytes").str());
  out.print(app::Line("  RS485     id ").n(gripper.slaveId()).s(", ").n(static_cast<long>(bus.frames())).s(" messages, ").n(static_cast<long>(bus.errors())).s(" damaged").str());
  out.print(app::Line("  CAN       bus failed ").n(static_cast<long>(can.failures())).s(" times").str());
}

app::Console console(gripper, usb, health, UsbPort::LOADER);

float readVolts(uint8_t pin) { return static_cast<float>(analogReadMilliVolts(pin)) * 0.001f; }

void control(void*) {
  esp_task_wdt_add(nullptr);
  TickType_t wake = xTaskGetTickCount();
  float volts = readVolts(PIN_SUPPLY) * SUPPLY_SCALE, brakeAmps = 0.0f;
  bool other = false;
  for (;;) {
    if (xTaskDelayUntil(&wake, 1) == pdFALSE) {            // late, for example because the flash was written: skip, do not catch up
      late = late + 1;
      wake = xTaskGetTickCount();
    }
    const uint32_t start = micros();
    if ((other = !other)) brakeAmps = readVolts(PIN_BRAKE) * BRAKE_AMPS_PER_VOLT;                  // one of the two every ms
    else volts = readVolts(PIN_SUPPLY) * SUPPLY_SCALE;
    can.tick();
    gripper.control(millis(), volts, can, brakeAmps);
    digitalWrite(PIN_BUTTON, button.tick(digitalRead(PIN_BUTTON) == HIGH) ? LOW : HIGH);
    const uint32_t took = micros() - start;
    if (took > longest) longest = took;
    esp_task_wdt_reset();
  }
}

void startBus() {
  Serial1.setRxBufferSize(512);
  Serial1.setTxBufferSize(512);
  Serial1.begin(regs::BAUD, SERIAL_8N1, PIN_BUS_RX, PIN_BUS_TX);                 // with a pull-up on RX, which floats while sending
  Serial1.setMode(UART_MODE_RS485_HALF_DUPLEX);
  Serial1.setPins(-1, -1, -1, PIN_BUS_SEND);     // after the mode, so the pin never goes high by accident
  Serial1.setRxTimeout(1);
  Serial1.setRxFIFOFull(8);
  bus.setId(gripper.slaveId());
}

}  // namespace

void setup() {
  esp_log_level_set("*", ESP_LOG_NONE);          // messages of the system would disturb Modbus on USB
  usb.begin();                                   // first of all: from here on no program on the PC can restart an ESP32-S3
  gpio_set_level(static_cast<gpio_num_t>(PIN_BUTTON), 1);
  pinMode(PIN_BUTTON, OUTPUT_OPEN_DRAIN | PULLUP);
  board.begin();
  gripper.begin();                               // the motor stays off until somebody activates
  can.begin(PIN_CAN_TX, PIN_CAN_RX);
  startBus();
  const esp_task_wdt_config_t watchdog = {.timeout_ms = 2000, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&watchdog);           // a task that hangs restarts the board. Then nothing moves until somebody activates
  enableLoopWDT();
  xTaskCreatePinnedToCore(control, "control", CONTROL_STACK, nullptr, 20, &controlTask, ARDUINO_RUNNING_CORE);
}

void loop() {
  uint8_t reply[app::RTU_MAX];
  while (Serial1.available() > 0) bus.receive(static_cast<uint8_t>(Serial1.read()), micros());
  const size_t size = bus.poll(micros(), reply);
  if (size > 0) Serial1.write(reply, size);
  for (int i = 0; i < 128; i++) {
    const int c = usb.read();
    if (c < 0) break;
    console.receive(static_cast<uint8_t>(c));
  }
  console.tick(millis());
  usb.tick();
  gripper.serve();
  delay(1);
}
