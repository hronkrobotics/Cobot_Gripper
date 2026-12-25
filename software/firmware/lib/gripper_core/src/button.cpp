#include "button.h"

#include "console.h"
#include "gripper_params.h"

namespace cg {

uint16_t ButtonLed::pattern() const {
  if (gripper_.state() == State::FAULT || gripper_.fault() == Fault::HOT) return 0x0015;   // three flashes, pause
  if (gripper_.moving()) return 0x5555;                                                    // fast blinking
  if (gripper_.holdingPart()) return 0xFFF5;                                               // on with two short gaps
  if (gripper_.ready()) return 0xFFFF;                                                     // on
  return 0x00FF;                                                                           // slow blinking: not active
}

bool ButtonLed::tick(bool pinHigh) {
  const uint32_t slot = ++ms_ & 15;
  if (slot == 15) {
    const bool down = !pinHigh;
    if (down == last_ && down != pressed_) {       // two equal readings, 16 ms apart
      pressed_ = down;
      if (!down && !long_) press();
      held_ = 0;
      long_ = false;
    }
    last_ = down;
    if (pressed_ && !long_ && (held_ += 16) >= LONG_MS) {
      long_ = true;
      gripper_.activate();
    }
  }
  return slot < 14 && (pattern() >> (ms_ / 125 & 15) & 1);
}

void ButtonLed::press() {
  if (gripper_.moving()) return gripper_.stop();
  if (!gripper_.ready()) return;
  const bool open = gripper_.holdingPart() || gripper_.opening() < 0.5f * params::STROKE;
  gripper_.moveTo(open ? params::STROKE : 0.0f, byteFromPercent(settings_[S_SPEED]), byteFromPercent(settings_[S_FORCE]));
}

}  // namespace cg
