// What the core needs from the board every millisecond, and what it gives back.
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace cg {

struct Sensors {
  uint8_t late = 0;             // ms that the control loop has lost since the last cycle, normally 0
  bool encoderOk = false;       // the AS5600 answered in this cycle
  uint16_t encoderRaw = 0;      // 0 to 4095
  uint8_t encoderStatus = 0;    // AS5600 STATUS: 0x20 magnet found, 0x10 too weak, 0x08 too strong
  uint8_t encoderGain = 0;      // AS5600 AGC, 0 to 128 at 3.3 V
  float supply = 0.0f;          // V
  int32_t stepPos = 0;          // microsteps sent since boot, signed
  bool button = false;          // pressed
};

struct MotorCmd {
  bool enable = false;
  int32_t target = 0;           // run to this microstep position and stop there
  uint32_t hz = 0;              // microsteps per second
};

// Flash storage. Only used while the motor is off, a flash write stops the processor for some ms.
class Storage {
 public:
  virtual ~Storage() = default;
  virtual size_t load(const char* key, void* data, size_t size) = 0;         // bytes read, 0 if missing
  virtual bool save(const char* key, const void* data, size_t size) = 0;
  virtual bool ready() { return true; }      // false: a write would disturb something now, ask again
};

}  // namespace cg
