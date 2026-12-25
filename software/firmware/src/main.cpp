// Firmware of the two-finger gripper: connects the core in lib/gripper_core to the XIAO board.
// One task does everything once per millisecond. Only the step pulses come from a timer interrupt.
#include <Arduino.h>
#include <esp_log.h>
#include <esp_task_wdt.h>

#include "as5600.h"
#include "board.h"
#include "button.h"
#include "console.h"
#include "flash_store.h"
#include "modbus.h"
#include "registers.h"
#include "stepper.h"
#include "tmc_link.h"
#include "usb_port.h"

static cg::Settings settings;
static FlashStore flash;
static cg::Gripper gripper(settings, flash);
static cg::Registers registers(gripper, settings);
static cg::RtuPort bus(registers);
static UsbPort usb;
static cg::Console console(gripper, settings, registers, usb);
static cg::ButtonLed button(gripper, settings);
static Stepper stepper;
static As5600 encoder;

static void startBus() {
  static const uint32_t FORMAT[] = {SERIAL_8N1, SERIAL_8E1, SERIAL_8O1};
  const uint32_t baud = settings[cg::S_BAUD] * 100u;
  Serial1.setRxBufferSize(512);
  Serial1.setTxBufferSize(512);
  Serial1.begin(baud, FORMAT[settings[cg::S_PARITY]], PIN_BUS_RX, PIN_BUS_TX);    // with a pull-up on RX, which floats while sending
  Serial1.setMode(UART_MODE_RS485_HALF_DUPLEX);
  Serial1.setPins(-1, -1, -1, PIN_BUS_SEND);     // after the mode, so the pin never goes high by accident
  Serial1.setRxTimeout(1);
  Serial1.setRxFIFOFull(8);
  bus.setBaud(baud);
  bus.setId(static_cast<uint8_t>(settings[cg::S_ID]));
  console.setId(static_cast<uint8_t>(settings[cg::S_ID]));
}

static void serveBus() {
  uint8_t reply[cg::RTU_MAX];
  while (Serial1.available() > 0) bus.receive(static_cast<uint8_t>(Serial1.read()), micros());
  const size_t size = bus.poll(micros(), reply);
  if (size > 0) Serial1.write(reply, size);
  registers.setTraffic(bus.frames() + console.requests(), bus.errors());
}

static void serveUsb() {
  for (int i = 0; i < 128; i++) {
    const int c = usb.read();
    if (c < 0) break;
    console.receive(static_cast<uint8_t>(c));
  }
  console.tick();
  usb.tick();
}

// A TMC2209 forgets its setup without 24 V, so it is set up again every time they come back.
static void serveDriver() {
  enum class Link { UNKNOWN, GOOD, BAD };
  static Link link = Link::UNKNOWN;
  static uint16_t amps = 0;
  static uint32_t tried = 0;
  if (!settings[cg::S_TMC] || gripper.supply() < settings.real(cg::S_LOWVOLT, 0.1f)) {
    link = Link::UNKNOWN;
    return;
  }
  if (gripper.axis().enabled()) {
    if (link == Link::BAD) gripper.driverFailed();
    return;
  }
  if ((link == Link::GOOD && amps == settings[cg::S_AMPS]) || (link == Link::BAD && millis() - tried < 500)) return;
  if (!busQuiet()) return;                       // setUp() blocks interrupts for up to 3 ms
  amps = settings[cg::S_AMPS];
  link = tmc_link::setUp(settings.real(cg::S_AMPS, 0.001f)) ? Link::GOOD : Link::BAD;
  tried = millis();
}

static float readSupply() {
  return static_cast<float>(analogReadMilliVolts(PIN_SUPPLY)) * settings.real(cg::S_VSCALE, 0.00001f);
}

static void control(void*) {
  const esp_task_wdt_config_t watchdog = {.timeout_ms = 2000, .idle_core_mask = 0, .trigger_panic = true};
  esp_task_wdt_reconfigure(&watchdog);           // restarts the board if this loop hangs, with the motor off
  esp_task_wdt_add(nullptr);

  cg::Sensors in;
  cg::MotorCmd out;
  in.supply = readSupply();
  TickType_t wake = xTaskGetTickCount(), last = wake;
  uint32_t longest = 0, cycles = 0;
  int restart = 50;                              // ms, so the last reply still gets out
  for (;;) {
    if (xTaskDelayUntil(&wake, 1) == pdFALSE) {
      wake = xTaskGetTickCount();                // late: go on at the next full ms, so the cycles stay evenly spaced
      xTaskDelayUntil(&wake, 1);
    }
    const uint32_t start = micros();

    in.encoderOk = encoder.read(in.encoderRaw);
    in.stepPos = stepper.position();             // right after the angle, so both belong together
    const TickType_t now = xTaskGetTickCount();
    in.late = static_cast<uint8_t>(min<TickType_t>(max<TickType_t>(now - last, 1) - 1, 255));
    last = now;
    gripper.tick(in, out);
    stepper.enable(out.enable);
    stepper.run(out.enable ? out.target : stepper.position(), out.hz);

    encoder.readSlow();
    in.encoderStatus = encoder.status();
    in.encoderGain = encoder.gain();
    if (cycles % 4 == 3) in.supply = readSupply();         // takes long on the ESP32-C3. Not in a cycle with readSlow()
    digitalWrite(PIN_BUTTON, button.tick(digitalRead(PIN_BUTTON)) ? LOW : HIGH);
    serveBus();
    serveUsb();
    serveDriver();

    longest = max(longest, static_cast<uint32_t>(micros() - start));
    if (++cycles % 1000 == 0) {
      registers.setLoopTime(longest);
      longest = 0;
    }
    esp_task_wdt_reset();
    if (registers.restartNow() && --restart <= 0) ESP.restart();
  }
}

void setup() {
  // Before anything else: motor off.
  gpio_set_level(static_cast<gpio_num_t>(PIN_ENABLE), 1);
  pinMode(PIN_ENABLE, OUTPUT);
  esp_log_level_set("*", ESP_LOG_NONE);          // messages of the system would slow down the loop

  tmc_link::begin();
  gpio_set_level(static_cast<gpio_num_t>(PIN_BUTTON), 1);
  pinMode(PIN_BUTTON, OUTPUT_OPEN_DRAIN | PULLUP);
  stepper.begin();
  encoder.begin();
  flash.begin();
  gripper.begin();
  registers.setSerial(static_cast<uint32_t>(ESP.getEfuseMac() >> 16));
  startBus();
  usb.begin();
  xTaskCreatePinnedToCore(control, "control", 8192, nullptr, 20, nullptr, ARDUINO_RUNNING_CORE);
}

void loop() { vTaskDelete(nullptr); }            // nothing to do here, the control task does it all
