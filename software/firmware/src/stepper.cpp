#include "stepper.h"

#include <driver/gptimer.h>
#include <esp_cpu.h>
#include <hal/gpio_ll.h>

#include "board.h"
#include "pulses.h"

using cg::StepPulses;

static constexpr uint32_t PULSE_US = 2;        // a DRV8825 needs 1.9 us, the others less
static portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;
static StepPulses pulses;
static gptimer_handle_t timer = nullptr;
static uint32_t pulseCycles = 0;

static bool IRAM_ATTR onAlarm(gptimer_handle_t t, const gptimer_alarm_event_data_t* event, void*) {
  gptimer_alarm_config_t next = {};
  uint32_t high = 0;
  portENTER_CRITICAL_ISR(&lock);
  const StepPulses::Pin pin = pulses.fire(event->count_value, next.alarm_count);
  if (pin == StepPulses::Pin::STEP) {
    gpio_ll_set_level(&GPIO, static_cast<gpio_num_t>(PIN_STEP), 1);
    high = esp_cpu_get_cycle_count();
  } else if (pin == StepPulses::Pin::DIR) {
    gpio_ll_set_level(&GPIO, static_cast<gpio_num_t>(PIN_DIR), pulses.up());
  }
  if (pulses.waiting()) gptimer_set_alarm_action(t, &next);
  portEXIT_CRITICAL_ISR(&lock);
  if (pin == StepPulses::Pin::STEP) {
    while (esp_cpu_get_cycle_count() - high < pulseCycles) {
    }
    gpio_ll_set_level(&GPIO, static_cast<gpio_num_t>(PIN_STEP), 0);
  }
  return false;
}

// The interrupt runs on the core that sets it up. On the ESP32-S3 that is core 0, the control loop has core 1.
static void setUpTimer(void* caller) {
  gptimer_config_t config = {};
  config.clk_src = GPTIMER_CLK_SRC_DEFAULT;
  config.direction = GPTIMER_COUNT_UP;
  config.resolution_hz = StepPulses::TICKS_HZ;
  config.intr_priority = 3;
  ESP_ERROR_CHECK(gptimer_new_timer(&config, &timer));
  gptimer_event_callbacks_t callbacks = {};
  callbacks.on_alarm = onAlarm;
  ESP_ERROR_CHECK(gptimer_register_event_callbacks(timer, &callbacks, nullptr));
  ESP_ERROR_CHECK(gptimer_enable(timer));
  ESP_ERROR_CHECK(gptimer_start(timer));
  xTaskNotifyGive(static_cast<TaskHandle_t>(caller));
  vTaskDelete(nullptr);
}

void Stepper::begin() {
  gpio_set_level(static_cast<gpio_num_t>(PIN_DIR), pulses.up());
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_STEP, OUTPUT);
  digitalWrite(PIN_STEP, LOW);
  pulseCycles = PULSE_US * getCpuFrequencyMhz();
  xTaskCreatePinnedToCore(setUpTimer, "timer", 4096, xTaskGetCurrentTaskHandle(), 5, nullptr, 0);
  ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
}

void Stepper::enable(bool on) { digitalWrite(PIN_ENABLE, on ? LOW : HIGH); }

void Stepper::run(int32_t target, uint32_t hz) {
  gptimer_alarm_config_t next = {};
  uint64_t now = 0;
  portENTER_CRITICAL(&lock);
  gptimer_get_raw_count(timer, &now);
  pulses.aim(target, hz, now, next.alarm_count);
  if (pulses.waiting()) gptimer_set_alarm_action(timer, &next);
  portEXIT_CRITICAL(&lock);
}

int32_t Stepper::position() const { return pulses.position(); }
