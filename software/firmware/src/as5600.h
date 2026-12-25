// AS5600 magnetic angle sensor on the back of the motor screw, read over I2C.
#pragma once
#include <stddef.h>
#include <stdint.h>

class As5600 {
 public:
  void begin();
  bool read(uint16_t& raw);                    // angle, 0 to 4095. Call every millisecond
  void readSlow();                             // magnet status and gain. Call after read()
  uint8_t status() const { return status_; }
  uint8_t gain() const { return gain_; }

 private:
  uint8_t status_ = 0, gain_ = 0;
  uint32_t ms_ = 0, good_ = 0, restarted_ = 0;     // good_, restarted_: time of the last good reading and bus restart
  bool failing_ = false, fast_ = true, ready_ = false;

  bool get(uint8_t reg, uint8_t* data, size_t size);
  bool setUp();
  void failed();
};
