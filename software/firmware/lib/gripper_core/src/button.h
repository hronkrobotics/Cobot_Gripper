// One pin for the push button (to GND) and the status LED (with 1 k to 3V3).
// Pulling the pin low lights the LED. Every 16 ms the pin is released for a moment to read the button.
//   short press: open or close, or stop if the fingers move
//   long press (1.5 s): activate
#pragma once
#include "gripper.h"

namespace cg {

class ButtonLed {
 public:
  ButtonLed(Gripper& gripper, const Settings& settings) : gripper_(gripper), settings_(settings) {}
  bool tick(bool pinHigh);          // every ms with the pin level, true = pull the pin low now
  uint16_t pattern() const;         // 16 steps of 125 ms, lowest bit first, 1 = LED on

 private:
  static constexpr int LONG_MS = 1500;
  Gripper& gripper_;
  const Settings& settings_;
  uint32_t ms_ = 0;
  int held_ = 0;                    // ms
  bool last_ = true, pressed_ = true, long_ = true;       // a button that is down at power-up does nothing
  void press();
};

}  // namespace cg
