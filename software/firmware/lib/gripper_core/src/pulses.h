// Decides when the next step pulse comes. The timer interrupt on the board and the simulator in the tests both
// run this code. Times are counts of a free running timer.
//
// The control loop gives a new goal every millisecond. If it is late once, the pulses run on to the last goal and
// stop there, they never run away.
#pragma once
#include <stdint.h>

#include "util.h"

namespace cg {

class StepPulses {
 public:
  static constexpr uint32_t TICKS_HZ = 20000000;   // timer counts per second
  static constexpr uint32_t MIN_GAP = 100;         // 5 us between two pulses, a DRV8825 needs 3.8 us
  static constexpr uint32_t DIR_SETUP = 100;       // 5 us from a change of DIR to the next pulse
  enum class Pin : uint8_t { NONE, STEP, DIR };

  int32_t position() const { return position_; }   // pulses sent, signed
  bool up() const { return way_ > 0; }             // level of the DIR pin
  bool waiting() const { return waiting_; }        // the alarm has to be set

  // New goal from the control loop. Set the alarm if waiting() is true afterwards.
  void aim(int32_t target, uint32_t hz, uint64_t now, uint64_t& alarm) {
    target_ = target;
    waiting_ = hz > 0 && target != position_;
    if (!waiting_) return;
    period_ = max2(TICKS_HZ / hz, MIN_GAP);
    plan(now, alarm);
  }

  // The alarm went off. Returns the pin to move. Set the alarm again if waiting() is true afterwards.
  Pin fire(uint64_t now, uint64_t& alarm) {
    if (!waiting_) return Pin::NONE;
    if (now < due_) {                              // left over from before the last aim()
      alarm = due_;
      return Pin::NONE;
    }
    const int8_t way = target_ > position_ ? 1 : -1;
    if (way != way_) {
      way_ = way;
      due_ = alarm = now + DIR_SETUP;
      return Pin::DIR;
    }
    position_ += way;
    last_ = now - due_ < period_ ? due_ : now;     // a late interrupt does not slow down the average
    pulsed_ = now;
    waiting_ = position_ != target_;
    plan(now, alarm);
    return Pin::STEP;
  }

 private:
  static constexpr uint32_t SOON = 10;             // 0.5 us, the alarm must not lie in the past

  void plan(uint64_t now, uint64_t& alarm) {
    due_ = max2<uint64_t>(last_ + period_, max2<uint64_t>(pulsed_ + MIN_GAP, now + SOON));
    alarm = due_;
  }

  volatile int32_t position_ = 0;
  int32_t target_ = 0;
  uint32_t period_ = MIN_GAP;
  uint64_t last_ = 0, due_ = 0, pulsed_ = 0;       // last pulse as planned, next one, last pulse as it was
  int8_t way_ = 1;
  bool waiting_ = false;
};

}  // namespace cg
