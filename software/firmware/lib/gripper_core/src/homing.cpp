#include "homing.h"

#include "geometry.h"
#include "util.h"

namespace cg {

using params::CLOSED_FREE;
using params::OPEN_STOP_GAP;
using params::RACK_TRAVEL;

constexpr float PROBE_HZ = 1600.0f;           // microsteps per second
constexpr int32_t PROBE_COUNTS = 61;          // 3 full steps on the encoder, done twice
constexpr int32_t PROBE_STEPS = 420;          // microsteps, a little more than 6 full steps at 1/64
constexpr float STOP_LEAD = 0.35f;            // half of the hold torque
constexpr float BREAK_LEAD = 1.5f;            // full torque even if zero lead is still wrong by half a step
constexpr float LOOSEN_SPEED = 60.0f;         // full steps/s
constexpr float SHUTTLE_SPEED = 800.0f;
constexpr float TURN_BEGIN = 90.0f, TURN_END = 290.0f;     // full steps from the stop. One turn, and enough way on both
constexpr float SHUTTLE_END = 360.0f;                      // sides that the rotor has stopped ringing when it begins
constexpr float SLOW_SPEED = 400.0f;          // both well above the speed where the steps make the rotor ring
constexpr float CRAWL_SPEED = 40.0f;          // slow enough that the rotor stands in balance at every step
constexpr float CRAWL_WAY = 12.0f;
constexpr float TOUCH_SPEED = 6.0f;           // mm/s of opening
constexpr float CLOSED_END = -0.8f;           // mm of rack, last position before the rack touches bottom
constexpr int32_t WIGGLE = 32;                // microsteps, 1 full step at 1/32
constexpr float TIME_ALWAYS = 15000.0f;       // ms, longest time for everything that does not depend on the speed
constexpr float WAY_ALL = 300.0f;             // mm of opening, the full way there and back

void Homing::start(Axis& axis, MotorModel& motor, const Setup& setup) {
  setup_ = setup;
  result_ = Result();
  error_ = HomingError::NONE;
  tries_ = total_ = 0;
  limit_ = static_cast<int>(TIME_ALWAYS + 1000.0f * WAY_ALL / setup.speed);
  direction_ = setup.firstDirection;
  acceleration_ = 1000.0f / 5.8f / MM_PER_STEP;
  motor.friction = 0.0f;
  axis.encoder.clearError();
  axis.delay = 0.0f;
  axis.friction = 0.0f;
  axis.track(false);
  axis.openLoop(false);
  axis.setEnabled(true);
  axis.jog(0, PROBE_HZ);
  go(Step::SETTLE);
}

bool Homing::fail(HomingError e) {
  error_ = e;
  step_ = Step::DONE;
  return false;
}

// Speed of the axis in full steps/s for a finger speed in mm/s.
float Homing::rackSpeed(float opening, float s) const { return opening / geo::gain(s) / MM_PER_STEP; }

void Homing::closeTo(Axis& axis, float speed) {
  axis.moveTo(CLOSED_END / MM_PER_STEP, rackSpeed(speed, axis.travel()), acceleration_);
}

void Homing::openBy(Axis& axis, float mm) {
  const float s = axis.travel();
  axis.setLimits(Axis::MAX_LEAD, Axis::MAX_LEAD);
  axis.moveTo((s + mm / geo::gain(s)) / MM_PER_STEP, rackSpeed(0.5f * setup_.speed, s), acceleration_);
}

const char* Homing::stepName() const {
  static const char* const NAMES[] = {"settle",    "probe",     "probe",     "probe", "find open stop", "calibrate", "calibrate", "calibrate",
                                      "calibrate", "calibrate", "calibrate", "close", "close",          "close",     "close",     "back off",  "done"};
  return NAMES[static_cast<int>(step_)];
}

bool Homing::tick(Axis& axis, MotorModel& motor) {
  if (step_ == Step::DONE) return false;
  ms_++;
  if (++total_ > limit_) return fail(HomingError::TIMEOUT);
  const float full = RACK_TRAVEL + OPEN_STOP_GAP;      // rack position of the hard stop, mm

  switch (step_) {
    case Step::SETTLE:           // the rotor snaps to the field when the driver comes on
      if (ms_ < 40) break;
      step0_ = axis.stepPos();
      axis.jog(direction_ * WIGGLE, PROBE_HZ);
      go(Step::WIGGLE);
      break;

    case Step::WIGGLE:           // a rotor stuck exactly between two poles falls to one side
      if (ms_ == 25) axis.jog(step0_ - axis.stepPos(), PROBE_HZ);
      if (ms_ < 70) break;
      count0_ = axis.encoder.counts();
      step0_ = axis.stepPos();
      half_ = 0;
      axis.jog(direction_ * PROBE_STEPS, PROBE_HZ);
      go(Step::PROBE);
      break;

    case Step::PROBE: {
      const int32_t moved = axis.encoder.counts() - count0_, sent = axis.stepPos() - step0_;
      const int32_t dist = moved < 0 ? -moved : moved, steps = sent < 0 ? -sent : sent;
      if (half_ == 0 && dist >= PROBE_COUNTS) half_ = steps;
      if (dist >= 2 * PROBE_COUNTS) {
        const float found = static_cast<float>(steps) * COUNTS_PER_STEP / static_cast<float>(dist);
        const float even = static_cast<float>(steps - half_) / static_cast<float>(half_);
        float ratio = 8.0f;
        while (ratio < 64.0f && found > ratio * 1.414f) ratio *= 2.0f;
        // Both halves must agree. They do not if the motor pushes against something and loses steps.
        if (fabsf(found / ratio - 1.0f) > 0.25f || fabsf(even - 1.0f) > 0.35f) {
          if (++tries_ == 4) return fail(HomingError::RATIO);
          axis.jog(-sent, PROBE_HZ);
          direction_ = -direction_;
          go(Step::RETURN);
          break;
        }
        const bool opened = axis.encoder.sign() * static_cast<float>(moved) > 0.0f;
        direction_ = opened == (sent > 0) ? 1 : -1;
        axis.setDrive(ratio, direction_);
        axis.track(true);
        const float way = (full + CLOSED_FREE + 2.0f) / MM_PER_STEP;      // longer than the whole travel
        const float speed = setup_.mode == Setup::Mode::ACTIVATE ? 0.75f * setup_.speed : setup_.speed;   // less impact
        axis.moveTo(axis.rotor() + (setup_.mode == Setup::Mode::CLOSE_ONLY ? -way : way),
                    rackSpeed(speed, 0.5f * RACK_TRAVEL), acceleration_);
        go(Step::FIND_STOP);
      } else if ((steps >= 64 && dist * 8 < steps) || steps >= PROBE_STEPS) {      // 40 % of the motion at 1/64
        // Blocked on this side. Take the steps back and try the other way.
        if (++tries_ == 4) return fail(HomingError::NO_MOTION);
        axis.jog(-sent, PROBE_HZ);
        direction_ = -direction_;
        go(Step::RETURN);
      }
      break;
    }

    case Step::RETURN:
      if (axis.stepPos() == step0_) go(Step::SETTLE);
      break;

    case Step::FIND_STOP: {
      // Full torque at first, a strong grip may have to be released.
      const float limit = ms_ < 150 ? BREAK_LEAD : STOP_LEAD;
      axis.setLimits(limit, limit, true);
      if (axis.arrived()) return fail(HomingError::NO_STOP);
      if (!(axis.pushing() && axis.still() && ms_ > 230)) break;
      if (setup_.mode != Setup::Mode::ACTIVATE) {
        go(Step::DONE);
        return false;
      }
      axis.setTravel(full);
      axis.track(false);
      axis.openLoop(true);
      stop_ = axis.rotor();
      axis.moveTo(stop_ - 60.0f, LOOSEN_SPEED, acceleration_);
      go(Step::LOOSEN);
      break;
    }

    case Step::LOOSEN:           // the screw may have jammed at the stop: pull with full torque, cycle after cycle
      if (axis.arrived()) return fail(HomingError::BLOCKED);
      if (axis.rotor() > stop_ - 5.0f) break;
      axis.rewrap();
      fitting_ = false;
      axis.moveTo(stop_ - SHUTTLE_END, SHUTTLE_SPEED, acceleration_);
      go(Step::SHUTTLE_CLOSE);
      break;

    case Step::SHUTTLE_CLOSE:
    case Step::SHUTTLE_OPEN: {
      const bool close = step_ == Step::SHUTTLE_CLOSE;
      TurnFit& fit = close ? closing_ : opening_;
      const float behind = axis.rotor() - axis.field();
      if (fabsf(behind) > 6.0f) return fail(HomingError::BLOCKED);
      const bool inside = close ? axis.rotor() < stop_ - TURN_BEGIN : axis.rotor() > stop_ - TURN_END;
      if (!fitting_ && inside) {
        fit.start(axis.encoder.counts(), behind);
        fitting_ = true;
      } else if (fitting_) {
        fit.add(axis.encoder.counts(), behind);
      }
      if (!axis.arrived()) break;
      if (!fit.done()) return fail(HomingError::BLOCKED);
      fitting_ = false;
      if (close) {
        axis.moveTo(stop_ - 60.0f, SHUTTLE_SPEED, acceleration_);
        go(Step::SHUTTLE_OPEN);
        break;
      }
      // The error of the encoder looks the same in both directions, friction and delay change sign.
      TurnError e;
      float spread = 0.0f, size = 0.0f;
      for (int k = 0; k < TurnError::N; k++) {
        const float c1 = closing_.error().cosine[k], c2 = opening_.error().cosine[k];
        const float s1 = closing_.error().sine[k], s2 = opening_.error().sine[k];
        e.cosine[k] = 0.5f * (c1 + c2);
        e.sine[k] = 0.5f * (s1 + s2);
        spread += (c1 - c2) * (c1 - c2) + (s1 - s2) * (s1 - s2);
        size += e.cosine[k] * e.cosine[k] + e.sine[k] * e.sine[k];
      }
      result_.tableSpread = 0.5f * sqrtf(spread);
      if (result_.tableSpread > 0.3f) return fail(HomingError::BLOCKED);
      result_.encoderError = sqrtf(size);
      drag_ = 0.5f * (closing_.mean() - opening_.mean());
      axis.calibrate(e, -0.5f * (closing_.mean() + opening_.mean()));
      axis.moveTo(stop_ - TURN_END - 10.0f, SLOW_SPEED, acceleration_);
      sum_ = 0.0f;
      samples_ = 0;
      go(Step::SLOW);
      break;
    }

    case Step::SLOW: {
      if (fabsf(axis.rawLead()) > 2.0f) return fail(HomingError::BLOCKED);
      // The same turn once more. What repeats with every turn does not change the mean.
      if (axis.rotor() < stop_ - TURN_BEGIN && axis.rotor() > stop_ - TURN_END) {
        sum_ -= axis.rawLead();
        samples_++;
      }
      if (!axis.arrived()) break;
      const float slow = samples_ > 0 ? sum_ / static_cast<float>(samples_) : drag_;
      axis.delay = clamp((drag_ - slow) / (SHUTTLE_SPEED - SLOW_SPEED), 0.0f, 0.0012f);
      axis.friction = clamp(drag_ - SHUTTLE_SPEED * axis.delay, 0.02f, 0.4f);
      motor.friction = motor.torque(axis.friction);
      axis.moveTo(axis.rotor() - CRAWL_WAY, CRAWL_SPEED, acceleration_);
      sum_ = last_ = peak_ = 0.0f;
      go(Step::CRAWL_CLOSE);
      break;
    }

    case Step::CRAWL_CLOSE:
    case Step::CRAWL_OPEN: {
      const bool close = step_ == Step::CRAWL_CLOSE;
      const float lead = close ? -axis.rawLead() : axis.rawLead();
      lowPass(sum_, min2(lead, last_), 0.4f);             // one wrong reading does not count
      last_ = lead;
      peak_ = max2(peak_, sum_);
      if (!axis.arrived()) break;
      if (close) {
        axis.moveTo(axis.rotor() + CRAWL_WAY, CRAWL_SPEED, acceleration_);
        sum_ = last_ = 0.0f;
        go(Step::CRAWL_OPEN);
        break;
      }
      axis.needed = clamp(peak_ + 0.04f, axis.friction + 0.05f, 0.6f);
      axis.openLoop(false);
      closeTo(axis, setup_.speed);
      tries_ = 0;
      gave_ = 0.0f;
      go(Step::CLOSE);
      break;
    }

    case Step::CLOSE:            // the first contact, too fast to be exact
    case Step::TOUCH:
    case Step::PRESS: {
      const float s = axis.travel();
      const float press = max2(motor.leadForForce(setup_.force, s), axis.needed);
      const float hard = motor.leadForForce(2.0f * motor.forceAt(press, s), s);
      axis.setLimits(Axis::MAX_LEAD, step_ == Step::PRESS ? hard : press, step_ != Step::CLOSE);
      if (step_ == Step::CLOSE) axis.setSpeed(rackSpeed(setup_.speed, s));
      if (step_ != Step::CLOSE && (contact_ - s) * geo::gain(s) > 3.0f && tries_ < 5) {
        tries_++;                                         // nothing here, the contact before was only a tight spot
        closeTo(axis, setup_.speed);
        go(Step::CLOSE);
        break;
      }
      const bool end = axis.arrived();                    // the pads never meet, closed is where the rack ends
      if (!end && !(axis.pushing() && axis.still() && ms_ > 80)) break;
      if (step_ == Step::CLOSE && !end) {
        contact_ = s;
        openBy(axis, 2.0f);
        go(Step::RETREAT);
        break;
      }
      if (step_ == Step::TOUCH && !end) {
        contact_ = s;
        go(Step::PRESS);
        break;
      }
      // Rack travel between the two forces. If it is long, measure again: soft fingers give way by the same amount
      // every time, a tight spot does not.
      const float gave = end ? 0.0f : max2(contact_ - s, 0.0f);
      const bool same = fabsf(gave - gave_) * geo::gain(s) < 0.3f;
      gave_ = gave;
      if (gave * geo::gain(s) > 0.6f && !same && ++tries_ < 5) {
        closeTo(axis, setup_.speed);
        go(Step::CLOSE);
        break;
      }
      result_.closed = s + 2.0f * (same ? gave : min2(gave, 0.1f));
      if (geo::openingFromTravel(result_.closed) > setup_.closedMax) return fail(HomingError::CLOSED_EARLY);
      openBy(axis, 1.0f);
      go(Step::BACK_OFF);
      break;
    }

    case Step::RETREAT:
      if (ms_ > 1000) return fail(HomingError::BLOCKED);
      if (!axis.arrived()) break;
      closeTo(axis, TOUCH_SPEED);
      go(Step::TOUCH);
      break;

    case Step::BACK_OFF:
      if (ms_ > 1000) return fail(HomingError::BLOCKED);
      if (!axis.arrived()) break;
      go(Step::DONE);
      return false;

    case Step::DONE:
      return false;
  }
  return true;
}

}  // namespace cg
