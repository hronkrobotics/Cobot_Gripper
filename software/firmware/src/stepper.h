// Step and direction pulses from a hardware timer. They stay even while the control loop is busy.
#pragma once
#include <stdint.h>

class Stepper {
 public:
  void begin();                                // the driver stays off
  void enable(bool on);
  void run(int32_t target, uint32_t hz);       // go to this step count, then stop
  int32_t position() const;                    // steps sent
};
