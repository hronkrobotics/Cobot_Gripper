#include "as5600.h"

#include <Wire.h>

#include "board.h"

static constexpr uint8_t ADDRESS = 0x36;
static constexpr uint8_t REG_CONF = 0x07, REG_STATUS = 0x0B, REG_RAW_ANGLE = 0x0C, REG_AGC = 0x1A;
static constexpr uint8_t CONF_HIGH = 0x03;     // slow filter 2x: the least delay, 0.29 ms
static constexpr uint32_t STUCK_MS = 8;        // no answer for so long: start the bus again
static constexpr uint32_t LOST_MS = 20;        // the gripper goes on without a reading for this long, then it is a fault

void As5600::begin() {
  Wire.setTimeOut(3);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  good_ = millis();
}

// Frees a stuck bus soon enough that a short disturbance does not end the move. Long or bad wires may not work at
// 400 kHz, so later every second try is slower. Not before the fault: homing measures the delay of the reading, and
// that depends on the speed of the bus.
void As5600::failed() {
  const uint32_t now = millis(), silent = now - good_;
  failing_ = true;
  ready_ = false;
  if (silent < STUCK_MS || now - restarted_ < (silent > LOST_MS ? 250 : STUCK_MS)) return;
  if (silent > LOST_MS) fast_ = !fast_;
  restarted_ = now;
  Wire.end();
  Wire.begin(PIN_SDA, PIN_SCL, fast_ ? 400000 : 100000);
}

bool As5600::get(uint8_t reg, uint8_t* data, size_t size) {
  Wire.beginTransmission(ADDRESS);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0 || Wire.requestFrom(ADDRESS, size) != size) return false;
  for (size_t i = 0; i < size; i++) data[i] = static_cast<uint8_t>(Wire.read());
  return true;
}

// Only in its working memory. Nothing is burned into the chip.
bool As5600::setUp() {
  Wire.beginTransmission(ADDRESS);
  Wire.write(REG_CONF);
  Wire.write(CONF_HIGH);
  Wire.write(0);
  return Wire.endTransmission() == 0;
}

bool As5600::read(uint16_t& raw) {
  ms_++;
  if (failing_ && millis() - good_ > 2 * LOST_MS && (ms_ & 15) != 0) return false;    // no sensor: each try costs time
  uint8_t data[2];
  if (!get(REG_RAW_ANGLE, data, 2)) {
    failed();
    return false;
  }
  good_ = millis();
  failing_ = false;
  if (!ready_) ready_ = setUp();
  raw = static_cast<uint16_t>((data[0] << 8 | data[1]) & 0x0FFF);
  return true;
}

void As5600::readSlow() {
  if (failing_) return;
  uint8_t value = 0;
  switch (ms_ & 63) {
    case 1:
      if (get(REG_STATUS, &value, 1)) status_ = value;
      break;
    case 22:
      if (get(REG_AGC, &value, 1)) gain_ = value;
      break;
    case 43:                                   // a sensor that lost power for a moment forgets its setup
      if (get(REG_CONF, &value, 1) && (value & 0x03) != CONF_HIGH) ready_ = false;
      break;
    default:
      break;
  }
}
