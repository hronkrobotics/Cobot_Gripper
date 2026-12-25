#include "tmc_link.h"

#include <esp_cpu.h>

#include "board.h"
#include "tmc2209.h"

namespace tmc = cg::tmc;

static constexpr uint32_t BAUD = 57600;                  // the driver finds the speed by itself
static constexpr uint32_t REPLY_US = 2000;
static portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;

static void waitUntil(uint32_t cycle) {
  while (static_cast<int32_t>(esp_cpu_get_cycle_count() - cycle) < 0) {
  }
}

static uint32_t bitCycles() { return getCpuFrequencyMhz() * 1000000u / BAUD; }

static void sendBytes(const uint8_t* data, size_t size) {
  const uint32_t bit = bitCycles();
  pinMode(PIN_DRIVER_UART, OUTPUT);
  portENTER_CRITICAL(&lock);
  uint32_t edge = esp_cpu_get_cycle_count();
  for (size_t i = 0; i < size; i++) {
    const uint32_t frame = 0x200u | static_cast<uint32_t>(data[i]) << 1;       // start bit, 8 bits, stop bit
    for (int k = 0; k < 10; k++) {
      gpio_set_level(static_cast<gpio_num_t>(PIN_DRIVER_UART), frame >> k & 1);
      waitUntil(edge += bit);
    }
  }
  portEXIT_CRITICAL(&lock);
}

static bool receiveBytes(uint8_t* data, size_t size) {
  const uint32_t bit = bitCycles(), limit = getCpuFrequencyMhz() * REPLY_US;
  const auto level = []() { return gpio_get_level(static_cast<gpio_num_t>(PIN_DRIVER_UART)); };
  pinMode(PIN_DRIVER_UART, INPUT_PULLUP);
  bool ok = true;
  portENTER_CRITICAL(&lock);
  for (size_t i = 0; i < size && ok; i++) {
    const uint32_t start = esp_cpu_get_cycle_count();
    while (level() && ok) ok = esp_cpu_get_cycle_count() - start < limit;
    uint32_t sample = esp_cpu_get_cycle_count() + bit / 2;
    uint8_t value = 0;
    for (int k = 0; k < 8 && ok; k++) {
      waitUntil(sample += bit);
      value = static_cast<uint8_t>(value >> 1 | level() << 7);
    }
    waitUntil(sample += bit);                                                  // into the stop bit
    data[i] = value;
  }
  portEXIT_CRITICAL(&lock);
  gpio_set_level(static_cast<gpio_num_t>(PIN_DRIVER_UART), 1);
  pinMode(PIN_DRIVER_UART, OUTPUT);
  return ok;
}

static bool readRegister(uint8_t address, uint8_t reg, uint32_t& value) {
  uint8_t request[4], reply[8];
  tmc::readMessage(address, reg, request);
  sendBytes(request, sizeof request);
  const bool ok = receiveBytes(reply, sizeof reply) && tmc::parseReply(reply, reg, value);
  delay(2);                                                                    // the driver starts over after a pause
  return ok;
}

static void writeRegister(uint8_t address, uint8_t reg, uint32_t value) {
  uint8_t message[8];
  tmc::writeMessage(address, reg, value, message);
  sendBytes(message, sizeof message);
  delay(1);
}

void tmc_link::begin() {
  gpio_set_level(static_cast<gpio_num_t>(PIN_DRIVER_UART), 1);
  pinMode(PIN_DRIVER_UART, OUTPUT);
}

bool tmc_link::setUp(float peakAmps) {
  const tmc::Config config = tmc::config(peakAmps);
  for (uint8_t address : {3, 0, 1, 2}) {                                       // MS1 and MS2 are pulled up: 3
    uint32_t before = 0, after = 0;
    if (!readRegister(address, tmc::IFCNT, before)) continue;
    writeRegister(address, tmc::GCONF, config.gconf);
    writeRegister(address, tmc::CHOPCONF, config.chopconf);
    writeRegister(address, tmc::IHOLD_IRUN, config.iholdIrun);
    return readRegister(address, tmc::IFCNT, after) && ((after - before) & 0xFF) == 3;    // it counts good writes
  }
  return false;
}
