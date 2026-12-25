// The button with its light.
#pragma once
#include "app.h"

namespace app {

// One pin for the push button (to GND) and the LED (with 1 k to 3V3). Pulling the pin low lights the LED. Every 16 ms the pin is
// released for a moment to read the button.
//   short press         open or close, or stop if the fingers move
//   press for 1.5 s     activate. It never starts a homing
class ButtonLed {
 public:
  explicit ButtonLed(App& app) : app_(app) {}
  bool tick(bool pinHigh);          // every ms with the pin level, true = pull the pin low now

 private:
  static constexpr int LONG_MS = 1500;
  App& app_;
  uint32_t ms_ = 0;
  uint16_t pattern_ = 0;            // 16 steps of 125 ms, lowest bit first, 1 = LED on
  int held_ = 0;                    // ms
  bool last_ = true, pressed_ = true, long_ = true;       // a button that is down at power on does nothing
  uint16_t pattern();
  void press();
};

}  // namespace app
