#include "axis.h"

#include "util.h"

namespace cg {

constexpr float FIELD_GAIN = 200.0f;      // 1/s, pulls the step count onto the plan
constexpr float STILL_STEPS = 0.25f;      // full steps in 64 ms, 0.016 mm of opening
constexpr float HELD_BACK = 0.2f;         // part of the set speed. Below this the lead limit holds the motor back
constexpr float TRACK_SLOPE = 0.15f;      // zero lead may follow this fraction of the motion
constexpr float SLIP_LEAD = 2.2f;         // beyond 2 full steps the rotor falls back into another cycle
constexpr float CREEP = 0.15f;            // slowest approach, fraction of the set speed
constexpr float LEAD_NOISE = 0.1f;        // full steps, encoder noise and motor ripple stay below this
constexpr float FREE_ROOM = 0.6f;          // lead above friction that is allowed before anything is touched
constexpr float TRIP_MAX = 0.13f;
constexpr float FOLLOW = 0.002f;          // per full step of travel
constexpr float DAMPING = 0.3f;            // part of the ringing that the field follows, see damp()
constexpr float DAMP_MAX = 0.15f;         // full steps
constexpr float JOLT = 0.4f;              // lead above friction that means contact if the rotor also slows down

void Axis::start(const Sensors& in) {
  encoder.start(in.encoderRaw);
  stepPos_ = stepRef_ = in.stepPos;
  rotorRef_ = 0.0f;
  r0_ = r1_ = r2_ = rotorNow_ = smooth_ = encoder.steps();
  fieldRef_ = field_ = fieldBefore_ = rotorNow_;
  velocity_ = 0.0f;
  restartLead();
  missed_ = 0;
}

void Axis::restartLead() {
  leadMean_ = lead_ = leadBefore_ = field_ - rotorNow_;
  for (float& v : leads_) v = leadMean_;
}

void Axis::restartHistory() {
  historyFill_ = 0;
  still_ = slow_ = false;
  arrived_ = 0;
}

// Puts the rotor here, it was at the other place in the last cycle. Returns the lead.
float Axis::place(float rotor, float before) {
  r0_ = rotor;
  if (late_ > 0) {                         // the last cycle is longer ago than usual: put the history on even times
    const float perMs = (rotor - before) / static_cast<float>(1 + late_);
    r1_ = rotor - perMs;
    r2_ = r1_ - perMs;
  }
  velocity_ = (r0_ - r2_) * (0.5f / DT);
  rotorNow_ = r0_ + velocity_ * delay;
  return field_ - rotorNow_;
}

void Axis::measure(const Sensors& in) {
  stepPos_ = in.stepPos;
  late_ = in.late;
  fieldBefore_ = field_;
  field_ = fieldRef_ + static_cast<float>((stepPos_ - stepRef_) * direction) / ratio;
  // Without a reading: a motor that keeps its steps moves with its field.
  const float before = r0_, follow = r0_ + (enabled_ && !jogging_ ? field_ - fieldBefore_ : 0.0f);
  fieldBefore_ = field_ - (field_ - fieldBefore_) / static_cast<float>(1 + late_);
  r2_ = r1_;
  r1_ = r0_;
  missed_ = min2(missed_ + 1 + late_, 1000);
  const bool good = in.encoderOk && encoder.update(in.encoderRaw, missed_);
  if (good) missed_ = 0;
  float lead = place(good ? encoder.steps() + rotorRef_ : follow, before);
  if (enabled_ && tracking_) {
    const float room = TRACK_SLOPE * fabsf(field_ - fieldBefore_);
    shiftLead(clamp(lead * 0.15f, -room, room));
    lead = field_ - rotorNow_;
  } else if (enabled_ && !jogging_ && !openLoop_ && fabsf(lead) > SLIP_LEAD) {
    if (!apart_) {                         // may be a wrong reading, the next one tells
      apart_ = true;
      lead = place(follow, before);
    } else {
      apart_ = false;
      slips_++;
      totalSlips_++;
      rewrap();
      lead = field_ - rotorNow_;
    }
  } else {
    apart_ = false;
  }
  lowPass(smooth_, r0_, fabsf(r0_ - smooth_) > 1.0f ? 1.0f : 0.08f);
  averageLead(lead);
  // Heavy filter for noise, no filter for a real change such as a contact at speed.
  leadBefore_ = lead_;
  const float change = fabsf(lead - lead_);
  lowPass(lead_, enabled_ ? lead : 0.0f, clamp(0.2f + (change - LEAD_NOISE) * 4.0f, 0.2f, 1.0f));

  if ((++tick_ & 3) == 0) {
    const float way = historyFill_ >= HISTORY ? fabsf(smooth_ - history_[historyAt_]) : 1e6f;       // in 64 ms
    still_ = way < STILL_STEPS;
    slow_ = way < HELD_BACK * speed_ * 4.0f * static_cast<float>(HISTORY) * DT;
    history_[historyAt_] = smooth_;
    historyAt_ = (historyAt_ + 1) % HISTORY;
    if (historyFill_ < HISTORY) historyFill_++;
  }
}

// Mean over one full step of travel, because the uneven microsteps and the magnets of the motor repeat every full
// step, and over at least one period of the ringing. What is left is load.
void Axis::averageLead(float lead) {
  leadAt_ = (leadAt_ + 1) % WINDOW;
  leads_[leadAt_] = lead;
  const float v = fabsf(planner_.vel());
  const int n = v < 1000.0f / WINDOW ? WINDOW : max2(static_cast<int>(1000.0f / v), RING);
  float sum = 0.0f;
  for (int i = 0; i < n; i++) sum += leads_[(leadAt_ + WINDOW - i) % WINDOW];
  leadMean_ = sum / static_cast<float>(n);
}

void Axis::setEnabled(bool on) {
  if (on == enabled_) return;
  enabled_ = on;
  jogging_ = false;
  pushing_ = 0.0f;
  if (on) {
    rewrap();
    target_ = field_;
    speed_ = 0.0f;
  }
  restartLead();
  restartHistory();
}

void Axis::moveTo(float target, float speed, float acceleration, float blind) {
  if (jogging_) {
    jogging_ = false;
    planner_.reset(field_);
  }
  target_ = target;
  setSpeed(speed);
  acceleration_ = acceleration;
  blind_ = blind;
  startAt_ = rotorNow_;
  freeAt_ = -1e6f;
  base_ = friction;
  slips_ = loaded_ = 0;
  pushing_ = 0.0f;
  touching_ = false;
  for (float& v : leads_) v = 0.0f;        // the load of the move before says nothing about this one
  leadMean_ = 0.0f;
  restartHistory();
}

void Axis::retarget(float target, float speed, float acceleration) {
  target_ = target;
  setSpeed(speed);
  acceleration_ = acceleration;
  arrived_ = 0;
}

void Axis::setSpeed(float speed) { speed_ = min2(speed, 0.95f * MAX_STEP_RATE / ratio); }

void Axis::setLimits(float opening, float closing, bool strict) {
  limitOpening_ = opening;
  limitClosing_ = closing;
  strict_ = strict;
}

void Axis::halt() {
  const float v = planner_.vel();
  target_ = planner_.pos() + v * fabsf(v) / (2.0f * acceleration_);
}

void Axis::freeze() {
  planner_.reset(field_);
  target_ = field_;
}

void Axis::jog(int32_t microsteps, float hz) {
  jogging_ = true;
  jogTarget_ = stepPos_ + microsteps;
  jogHz_ = hz;
}

void Axis::setDrive(float microsteps, int dir) {
  ratio = microsteps;
  direction = dir;
  stepRef_ = stepPos_;
  fieldRef_ = field_ = fieldBefore_ = rotorNow_;
  jogging_ = false;
  planner_.reset(field_);
  target_ = field_;
}

void Axis::setTravel(float mm) { shiftTravel(mm - smooth_ * MM_PER_STEP); }

void Axis::shiftTravel(float mm) {
  const float by = mm / MM_PER_STEP;
  rotorRef_ += by;
  fieldRef_ += by;
  r0_ += by;
  r1_ += by;
  r2_ += by;
  rotorNow_ += by;
  smooth_ += by;
  touchedAt_ += by;
  field_ += by;
  fieldBefore_ += by;
  target_ += by;
  planner_.reset(planner_.pos() + by, planner_.vel());
  restartHistory();
}

void Axis::calibrate(const TurnError& e, float zero) {
  encoder.setError(e);
  r0_ = r1_ = r2_ = rotorNow_ = smooth_ = encoder.steps() + rotorRef_;
  velocity_ = 0.0f;
  shiftLead(zero);
  restartLead();
  restartHistory();
}

void Axis::shiftLead(float by) {
  fieldRef_ -= by;
  field_ -= by;
  fieldBefore_ -= by;
  planner_.reset(planner_.pos() - by, planner_.vel());
}

void Axis::rewrap() {
  const float turns = roundf((field_ - rotorNow_) * 0.25f);
  fieldRef_ -= 4.0f * turns;
  field_ -= 4.0f * turns;
  fieldBefore_ = field_;
  restartLead();
  planner_.reset(field_);
}

// More load than friction means that something is touched. Friction changes slowly along the screw, so the
// comparison value follows slow changes a little. A part makes the load rise much faster.
void Axis::lookForContact(float limit, bool opening) {
  if (fabsf(rotorNow_ - startAt_) < blind_) return;
  blind_ = 0.0f;
  const float way = opening ? 1.0f : -1.0f;
  const float trip = clamp(0.6f * (limit - friction), LEAD_NOISE, TRIP_MAX);
  const float follow = FOLLOW * fabsf(planner_.vel()) * DT;
  if (!touching_) base_ = clamp(base_ + clamp(way * leadMean_ - base_, -follow, follow), 0.0f, friction + LEAD_NOISE);
  const bool load = way * leadMean_ > base_ + trip;
  const bool jolt = way * rawLead() > friction + JOLT && way * velocity_ < 0.6f * fabsf(planner_.vel());
  loaded_ = load || jolt ? loaded_ + 1 : 0;
  if (!touching_ && loaded_ >= 2) {
    touching_ = true;
    touchMs_ = 0;
    if (!sameTouch()) touchedAt_ = rotorNow_;
    planner_.reset(planner_.pos(), way * min2(fabsf(planner_.vel()), CREEP * speed_));
  } else if (touching_ && ++touchMs_ > 40 && way * leadMean_ < base_ + 0.5f * trip) {
    touching_ = false;
    freeAt_ = rotorNow_;
  }
}

// A rotor in its magnetic field is a spring and a mass with little friction: it rings at 150 to 250 Hz, and at
// some speeds the steps themselves keep it ringing. The field follows a part of this motion. The encoder tells
// about it 1 to 1.5 ms late, a quarter of a period, and a push that comes a quarter of a period late is a brake.
void Axis::damp() {
  const float away = r0_ - planner_.pos();
  lowPass(away_, away, 0.12f);
  const float ringing = away - away_;
  damp_ = fabsf(ringing) < 0.03f ? 0.0f : clamp(DAMPING * ringing, -DAMP_MAX, DAMP_MAX);
}

void Axis::command(MotorCmd& out) {
  out.enable = enabled_;
  out.target = stepPos_;
  out.hz = 0;
  if (!enabled_) return;
  if (jogging_) {
    out.target = jogTarget_;
    out.hz = static_cast<uint32_t>(jogHz_);
    return;
  }

  const bool opening = target_ > planner_.pos();
  const float limit = opening ? limitOpening_ : limitClosing_;
  if (!openLoop_) lookForContact(limit, opening);        // without a calibrated encoder the lead says nothing
  // While nothing is touched the lead may rise well above friction, so ringing and tight spots do not stop
  // the motion. From the first contact on the lead stays below the limit, and the speed drops with the room left.
  const float room = touching_ || strict_ ? limit : max2(limit, min2(friction + FREE_ROOM, MAX_LEAD));
  const float used = opening ? leadMean_ : -leadMean_;
  const float scale = touching_ ? clamp((limit - used) / (0.35f * limit), CREEP, 1.0f) : 1.0f;

  for (int i = 0; i < min2(late_, RESERVE); i++) planner_.step(target_, speed_, acceleration_, DT);   // the pulses ran on
  const float before = planner_.pos();
  float next = planner_.step(target_, speed_, acceleration_, DT);
  const float cap = speed_ * scale;
  if (!openLoop_ && scale < 1.0f && fabsf(planner_.vel()) > cap) {
    planner_.reset(before + signOf(planner_.vel()) * cap * DT, signOf(planner_.vel()) * cap);
    next = planner_.pos();
  }

  // The field may not run further from the rotor than the limits allow. The rotor of the next cycle is
  // estimated from the field and the filtered lead, which is much smoother than the encoder itself.
  const float rotor = field_ - lead_;
  const float ahead = still_ ? smooth_ : rotor + (rotor - (fieldBefore_ - leadBefore_));
  const float low = ahead - (opening ? MAX_LEAD : room), high = ahead + (opening ? room : MAX_LEAD);
  const bool limited = !openLoop_ && (next < low || next > high);
  if (limited) {
    next = clamp(next, low, high);
    if (still_ && fabsf(next - before) < 0.02f) next = before;
    const float v = planner_.vel();
    planner_.reset(next, clamp((next - before) / DT, min2(v, 0.0f), max2(v, 0.0f)));
  }
  lowPass(pushing_, limited ? 1.0f : 0.0f, 0.06f);

  const bool there = !limited && planner_.vel() == 0.0f && next == target_ && fabsf(velocity_) < 100.0f;
  arrived_ = there ? arrived_ + 1 : 0;

  const float from = before + damp_;
  damp();
  const float forward = (next + damp_ - from) / DT;
  const float rate = fabsf(forward + (from - field_) * FIELD_GAIN) * ratio;
  // The pulse rate sets the speed. The goal lies some cycles further on, so a late loop does not stop the field.
  const float goal = limited ? next + damp_ : next + damp_ + forward * (static_cast<float>(RESERVE) * DT);
  out.target = stepRef_ + direction * static_cast<int32_t>(lroundf((goal - fieldRef_) * ratio));
  out.hz = static_cast<uint32_t>(clamp(rate, 20.0f * ratio, MAX_STEP_RATE));
}

}  // namespace cg
