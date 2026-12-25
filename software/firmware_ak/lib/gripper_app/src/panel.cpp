#include "panel.h"

namespace app {

// The status block, read once: on the ESP32-C3 every read takes about 70 us.
struct Status {
  uint16_t all[regs::STATUS.count];
  regs::State state;
  explicit Status(App& app) {
    app.read(regs::STATUS.start, regs::STATUS.count, all);
    state = static_cast<regs::State>((*this)[regs::STATE.address]);
  }
  uint16_t operator[](uint16_t address) const { return all[address - regs::STATUS.start]; }
  unsigned operator[](const regs::Bits& b) const { return b.get((*this)[b.address]); }
};

uint16_t ButtonLed::pattern() {
  const Status s(app_);
  if (s.state == regs::State::FAULT || s[regs::gFLT] == static_cast<unsigned>(regs::Fault::HOT)) return 0x0015;              // three flashes, pause
  if (s.state == regs::State::HOMING || s.state == regs::State::RELEASING) return 0x5555;                                     // fast blinking: moves
  if (s.state != regs::State::READY) return 0x00FF;                                                                           // slow blinking: not active
  if (s[regs::HOLDING]) return 0xFFF5;                                                                                        // on with two short gaps: holds a part
  return s[regs::gGTO] && s[regs::gOBJ] == 0 ? 0x5555 : 0xFFFF;
}

bool ButtonLed::tick(bool pinHigh) {
  const uint32_t slot = ++ms_ & 15;
  if (slot == 14) pattern_ = pattern();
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
      if (regs::gSTA.get(app_.get(regs::GRIPPER_STATUS)) != 0) return false;                // it is active already: a part would drop
      app_.byHand(regs::ACTION, {0});
      app_.byHand(regs::ACTION, {regs::rACT.mask()});
    }
  }
  return slot < 14 && (pattern_ >> (ms_ / 125 & 15) & 1);
}

void ButtonLed::press() {
  const Status s(app_);
  if (s.state == regs::State::HOMING || s.state == regs::State::RELEASING) {
    app_.byHand(regs::ACTION, {0});                        // moving by itself: cancel
  } else if (s.state == regs::State::READY) {
    if (s[regs::gGTO] && s[regs::gOBJ] == 0) {
      app_.byHand(regs::ACTION, {regs::rACT.mask()});      // moving: stop
      return;
    }
    const bool open = s[regs::HOLDING] || s[regs::OPENING.address] < 700;
    app_.byHand(regs::MOVE.start, {static_cast<uint16_t>(open ? 1400 : 0), 50, 300, 0});    // 50 mm/s, 30 N
  }
}

}  // namespace app
