#include "controller.h"

#include <cmath>

namespace grip {
namespace {

constexpr float DT = 0.001f, TURN = 6.2831853f;
constexpr float TURN_ROOM = 0.10f;                                       // rad that must stay free in one motor turn
constexpr float FARTHEST = 12.3f;                                        // rad of motor angle that an MIT frame can still ask for
constexpr float STANDING_ROOM = 2.0f;                                    // mm that standing fingers may be pushed away before they stay there
constexpr uint32_t STILL_MS = 100;
constexpr int SILENT_FAULT = 200, LOW_MS = 5, HOME_TIMEOUT = 25000, STALL_MS = 250;      // ms
constexpr float LEAD = 5.0f;                                             // mm of opening that a plan may be ahead of blocked fingers
constexpr uint32_t STALE_MS = 10;
constexpr float FALLING = 4.0f;                                          // rad/s that the springs reach in some ms
constexpr float PADS_FREE = 0.25f;                                       // rad. Opening further than this is no longer the pads that push back
constexpr float NEAR_PADS = 5.5f;                                        // mm, a little more than the pads may meet too early
constexpr float MOST_SAID = 7.5f;                                        // N m, the torque field of an MIT frame ends at 8
constexpr float BOUNCE_MS = 12.0f;                                       // how long a high speed is remembered
constexpr uint32_t BRAKE_MS = 100;                                       // how long a motor that started again is asked to brake
constexpr int HOMING_CONTACT_MS = 6;                                     // the pads are looked for slowly, so there is time not to believe noise
constexpr int WRONG_BRAKE_MS = 10, WRONG_MS = 30;                        // the springs seem to open the hand: longer than bouncing off the pads, and for sure
constexpr float CHECK_TO = 100.0f;                                       // mm: homing opens so far to measure friction and springs
constexpr int PARK_TRIES = 3;
constexpr int BRAKE_FULL = 3000;                                         // see watchBrake()
constexpr uint32_t WARM_EVERY = 64;                                      // ms
constexpr float SILENT_WAY = 5.0f;                                        // mm. Fingers that go further without a command are not held
constexpr uint32_t MOTOR_START = 3000;                                    // ms after power on in which the motor may still be starting

float clamp(float x, float low, float high) { return x > low ? (x < high ? x : high) : low; }
float least(float a, float b) { return a < b ? a : b; }
float most(float a, float b) { return a > b ? a : b; }

}  // namespace

Limit Gripper::limit(float opening) const {
  const Limit *a = limits, *last = limits + limitCount - 1;
  if (!(opening > a->opening)) return *a;
  if (opening >= last->opening) return *last;
  while (opening > a[1].opening) a++;
  const float t = (opening - a->opening) / (a[1].opening - a->opening);
  return {opening, a->close + t * (a[1].close - a->close), a->open + t * (a[1].open - a->open)};
}

float Gripper::holdForce(float opening) const {
  const Hold *a = holds, *last = holds + holdCount - 1;
  if (!(opening > a->opening)) return a->force;
  if (opening >= last->opening) return last->force;
  while (opening > a[1].opening) a++;
  return a->force + (opening - a->opening) / (a[1].opening - a->opening) * (a[1].force - a->force);
}

// ---- small sums ----------------------------------------------------------------------------------------------------
void Controller::take(const Gripper& gripper) {
  if (g_ != &gripper) heat_.setup(gripper.heatForEver, gripper.heatWarm, gripper.heatTime);
  g_ = &gripper;
  sign_ = clockwise_ < 0 ? -gripper.direction : gripper.direction;
  steepest_ = gripper.gearing.steepest();
  strongestPull_ = gripper.gearing.strongestPull();
  strongest_ = 0.0f;
  for (int i = 0; i < gripper.limitCount; i++) strongest_ = most(strongest_, most(gripper.limits[i].close, gripper.limits[i].open));
  strong_ = strongest_;
  supply_.setup(t_.supply, gripper.lossPerTorque2);
}

void Controller::locate(float angle) {
  const Gearing::Point p = g_->gearing.at(angle);
  angle_ = angle;
  opening_ = p.opening;
  slope_ = p.slope;
  grade_ = most(slope_, 0.8f * steepest_);
  const float arm = slope_ * 0.0005f;                                   // m of finger per rad
  inertia_ = g_->inertia + 2.0f * g_->gearing.pairs() * g_->fingerMass * arm * arm;
  drawnSpring_ = blind_ ? 0.0f : p.spring * slope_ * 0.001f * g_->gearing.pairs();
}

// Blind: the angle says nothing about the place. Then the observer finds out what the springs do.
void Controller::blind(bool on) {
  blind_ = on;
  pull_ = 0.0f;
  locate(angle_);
  observer_ = inertia() * closing_;
  outside_ = 0.0f;
}

float Controller::forceOf(float torque) const { return torque * 1000.0f / most(slope_, 0.25f * steepest_) * g_->gearing.efficiency() / g_->gearing.pairs(); }

// The most that the motor may give here, closing and opening. No state may leave this out: see finish().
Limit Controller::limitNow() const {
  if (blind_) {
    // Only what every place allows, and on top what the springs take. Where the cam gets flat they take little, and so little is allowed.
    const float p = g_->homePush;
    const auto room = [p](float pull) { return least(1.1f * pull + p, most(p, 2.2f * pull)); };
    // If the springs seem to open the hand, the sign is wrong, and what seems to be a closing torque has to brake them.
    const bool wrong = wrongWay_ ? closing_ < 0.0f && outside_ > 0.0f : wrongMs_ > WRONG_BRAKE_MS;
    return {0.0f, wrong ? least(room(outside_), g_->limits[0].close) : p, least(room(pull_), strongest_)};
  }
  const float soon = opening_ - closing_ * t_.latency * slope_;         // where the fingers are when the command arrives
  const Limit a = g_->limit(opening_), b = g_->limit(soon);
  return {opening_, least(a.close, b.close), least(a.open, b.open)};
}

float Controller::contactTorque() const {
  return t_.contactForce * most(slope_, 0.5f * steepest_) * 0.001f / g_->gearing.efficiency() * g_->gearing.pairs() + 0.35f * friction();
}
// Torque that closes with this pad force. On the way up friction and tooth losses are added, on the way down they help.
float Controller::pressTorque(float force) const {
  const float loss = 1.0f + (1.0f / g_->gearing.efficiency() - 1.0f) * forceSign_;
  return force * slope_ * 0.001f * loss * g_->gearing.pairs() + forceSign_ * friction();
}
// The MIT frame ends at kd = 5. A heavy rotor (AK45-36) reaches that first, then the loop has to be slower.
float Controller::bandwidth() const { return least(t_.bandwidth, 4.9f / (2.0f * inertia())); }
// How far the torque rises until a closed hand starts to open: two fifths more than its springs take there, and homePush. With the wrong
// sign, or with another hand than the one that was named, this torque presses the fingers together. So it stays below the limit for that.
float Controller::startPull() const { return least(1.4f * g_->gearing.pull(0), (g_->limits[0].close - g_->homePush) / 1.1f); }
// Soft, because a wrong range pulls with it. Where no springs pull the motor may push only a little, there it has to be softer still.
float Controller::rangeKp() const { return (pull_ > 0.5f * strongestPull_ ? 0.5f : 0.25f) * kp(); }
// While homing, friction and springs are only known from the drawing. Leave room for a quarter more spring and twice the friction.
float Controller::guess() const { return state_ == State::HOMING ? 0.25f * springTorque() + 1.2f * g_->friction : 0.0f; }
float Controller::pressKd() const {
  const float stiffness = g_->fingerStiffness * slope_ * slope_ / 2000.0f * g_->gearing.pairs();           // N m/rad, all fingers
  return clamp(t_.pressDamping * 2.0f * std::sqrt(stiffness * inertia()), kd(), 4.5f);
}
float Controller::touchSpeed(float force) const { return clamp(force / (t_.peakPerSpeed > 0.0f ? t_.peakPerSpeed : g_->peakPerSpeed), t_.minSpeed, t_.maxSpeed); }

float Controller::force() const {
  if (!awake_ || motion_ == Motion::MOVING || !(contact_ == Contact::CLOSING)) return 0.0f;
  const float loss = 1.0f + (1.0f / g_->gearing.efficiency() - 1.0f) * forceSign_;
  return most(0.0f, (torqueSeen_ + springTorque() - forceSign_ * friction()) * 1000.0f / (loss * most(slope_, 0.25f * steepest_)) / g_->gearing.pairs());
}

float Controller::possibleForce() const {
  if (!located()) return 0.0f;
  // The springs press on the part also where the cam is flat and the motor feels nothing of them.
  const float springs = cal_.springScale * g_->gearing.at(angle_).spring * g_->gearing.efficiency();
  return clamp(springs + most(0.0f, forceOf(least(limitNow().close, strong_) - friction())), 0.0f, g_->gripMost);
}

// Friction helps to hold them, but nobody counts on it here.
float Controller::waitOpening() const {
  const Gearing& g = g_->gearing;
  float before = 0.0f;
  for (int i = 0; i < g.count(); i++) {
    const float need = cal_.springScale * g.pull(i);
    if (need > g_->heatForEver) {
      const float part = i > 0 ? (g_->heatForEver - before) / (need - before) : 0.0f, from = i > 0 ? g.row(i - 1).opening : 0.0f;
      return most(0.0f, from + part * (g.row(i).opening - from));
    }
    before = need;
  }
  return g.maxOpening();
}

Fault Controller::fault() const {
  if (fault_ != Fault::NONE) return fault_;
  if (state_ == State::RELEASED) return Fault::RELEASED;
  if (hostLost_) return Fault::NO_HOST;
  if (hot_) return Fault::HOT;
  if (state_ == State::RELEASING) return Fault::RELEASING;
  if (refused_) return state_ == State::STARTING || state_ == State::HOMING ? Fault::WAIT : state_ == State::OFF ? Fault::NOT_ACTIVE : Fault::NONE;
  return Fault::NONE;
}

// ---- calibration ---------------------------------------------------------------------------------------------------
float Controller::lowestAngle() const {
  const float press = g_->gearing.spring(0.0f) + g_->gearing.force(g_->friction, 0.0f);
  return most(g_->stopClosed, g_->gearing.angle(g_->meetAt + cal_.padsMeet - 2.0f * press / g_->fingerStiffness));
}

void Controller::setLimits(int hostTimeout, const SupplyLimits& supply) {
  t_.hostTimeout = hostTimeout;
  t_.supply = supply;
  supply_.setup(supply, g_->lossPerTorque2);
}

void Controller::setClockwise(int counts) {
  if (counts == clockwise_) return;
  clockwise_ = counts;
  take(*g_);
  cal_ = Calibration{};                                                 // made with the other sign
  blind(true);
}

bool Controller::load(const Calibration& c) {
  const auto within = [](float x, float low, float high) { return x >= low && x <= high; };       // false for a broken number
  const bool fits = c.valid && within(c.zero, -100.0f, 100.0f) && within(c.padsMeet, -5.5f, 5.5f) && within(c.springScale, 0.59f, 1.41f) &&
                    within(c.positionScale, 0.99f, 1.01f) && within(c.friction, 0.29f * g_->friction, 3.01f * g_->friction);
  cal_ = fits ? c : Calibration{};
  blind(true);                                                          // until an activation finds the right turn
  return fits;
}

// ---- commands ------------------------------------------------------------------------------------------------------
void Controller::enter(State s) {
  state_ = s;
  stateAt_ = ms_;
  refused_ = false;
}

void Controller::fail(Fault f, Detail d) {
  if (state_ == State::FAULT && (d != Detail::BRAKE_ON || detail_ == d)) return;
  // A grip stays: over a broken CAN cable, see State::FAULT in tick(), and until somebody has switched off the 24 V of a broken brake.
  const bool keep = (d == Detail::MOTOR_SILENT && motion_ == Motion::GRIPPING) || (d == Detail::BRAKE_ON && holding());
  fault_ = f;
  detail_ = d;
  motion_ = keep ? Motion::GRIPPING : Motion::STANDING;
  if (!cal_.valid) blind(true);                                         // a homing that did not finish
  wrongWay_ = wrongWay_ || d == Detail::WRONG_WAY;
  reason_ = StopReason::FAULT;
  enter(State::FAULT);
}

void Controller::reset() {
  if (mute_ == Mute::WAITS || mute_ == Mute::SILENT) endSilence(0);
  mute_ = Mute::NO;
  fault_ = Fault::NONE;
  detail_ = Detail::NONE;
  motion_ = Motion::STANDING;
  contact_ = Contact::MOVING;
  reason_ = StopReason::NONE;
  lost_ = hostLost_ = watchHost_ = false;
  enter(State::OFF);
}

// No push, only a brake. That works on a hand that the board knows nothing about, with either sign.
bool Controller::brake() {
  if (state_ != State::OFF || silent_) return false;
  awake_ = placed_ = true;
  quiets_ = false;
  return true;
}

void Controller::homingNotStored() {
  cal_ = Calibration{};
  fail(Fault::ACTIVATION, Detail::NONE);
}

bool Controller::activate() {
  if (state_ != State::OFF) return false;
  Detail problem = homingProblem(*g_);
  if (problem == Detail::MOTOR_SILENT && motorStarts()) problem = Detail::NONE;       // State::STARTING waits for it
  if (problem == Detail::NONE && !cal_.valid) problem = Detail::NOT_HOMED;
  if (problem != Detail::NONE) {
    fail(Fault::ACTIVATION, problem);
    return false;
  }
  enter(State::STARTING);
  return true;
}

bool Controller::motorStarts() const { return !known_ && ms_ - bootAt_ < MOTOR_START; }

bool Controller::home() { return home(*g_); }

Detail Controller::homingProblem(const Gripper& gripper) const {
  return !gripper.gearing.good() ? Detail::TABLE : clockwise_ == 0 ? Detail::NO_DIRECTION : silent_ ? Detail::MOTOR_SILENT
         : gap_ > 4.5f           ? Detail::SLOW_FEEDBACK : Detail::NONE;
}

bool Controller::home(const Gripper& gripper) {
  if (!canHome()) return false;
  const Detail problem = homingProblem(gripper);
  if (problem != Detail::NONE) {
    fail(Fault::ACTIVATION, problem);
    return false;
  }
  take(gripper);
  cal_ = Calibration{};
  ranging_ = started_ = trial_ = wrongWay_ = false;
  bias_ = 0.0f;
  cal_.zero = raw_;                     // for now. The open stop gives the real one
  turns_ = 0.0f;
  angle_ = 0.0f;
  blind(true);
  meanOpen_ = meanClose_ = meanSpring_ = Mean{};
  step_ = Step::SHUT;
  soft_ = 0.0f;
  stallMs_ = 0;
  contact_ = Contact::MOVING;
  reason_ = StopReason::NONE;
  motion_ = Motion::MOVING;
  awake_ = placed_ = known_ = true;
  quiets_ = false;
  enter(State::HOMING);
  return true;
}

bool Controller::goTo(const Goal& wanted) {
  cancelSilence();
  if (state_ != State::READY) {
    refused_ = true;
    return false;
  }
  if (!std::isfinite(wanted.opening) || !std::isfinite(wanted.speed) || !std::isfinite(wanted.force) || !std::isfinite(wanted.expected)) return false;
  Goal goal = wanted;
  goal.opening = clamp(goal.opening, 0.0f, g_->gearing.maxOpening());
  goal.speed = clamp(goal.speed, t_.minSpeed, t_.maxSpeed);
  goal.force = clamp(goal.force, t_.minForce, least(t_.maxForce, g_->gripMost));
  const bool opens = goal.opening > opening();
  if (hot_ && !opens && !holding()) {                                   // letting go is always possible, and a grip stays
    if (motion_ == Motion::MOVING) stand(Contact::ARRIVED, StopReason::TOO_HOT);
    reason_ = StopReason::TOO_HOT;
    return false;
  }
  goal_ = goal;
  aim();
  parkTries_ = 0;
  if (motion_ == Motion::PRESSING || motion_ == Motion::GRIPPING) {
    if (goal.opening < opening() + 0.5f) return true;                   // it already pushes against the part: only the force changes
  } else if (motion_ == Motion::MOVING) {
    return true;                                                        // the running plan takes the new target
  } else if (goal.opening < emptyUpTo() ? opening() < emptyUpTo() :
             letGo_ && opening() > emptyUpTo() ? full(goal.opening) : std::fabs(target_ - angle_) * grade_ < 0.2f) {
    contact_ = Contact::ARRIVED;
    reason_ = goal.opening < emptyUpTo() ? StopReason::CLOSED_EMPTY : StopReason::TARGET;
    lost_ = false;
    return true;
  }
  startMove();
  return true;
}

void Controller::stop() {
  cancelSilence();
  if (state_ == State::READY && motion_ == Motion::MOVING) stand(Contact::ARRIVED, StopReason::STOPPED);
}

bool Controller::release(bool open) {
  cancelSilence();
  if (state_ != State::READY) {
    refused_ = true;
    return false;
  }
  goal_ = Goal{};
  goal_.opening = open ? g_->gearing.maxOpening() : 0.0f;
  goal_.speed = t_.homeSpeed;
  goal_.force = t_.moveForce;
  enter(State::RELEASING);
  aim();
  parkTries_ = 0;
  startMove();
  return true;
}

// ---- measuring -----------------------------------------------------------------------------------------------------
void Controller::read(const Sense& in) {
  silent_ = in.silent;
  if (!in.fresh) return;
  const uint32_t since = ms_ - freshAt_;
  const float gap = static_cast<float>(since < 50 ? since : 50);        // ms
  freshAt_ = ms_;
  if (known_) gap_ += 0.3f * (gap - gap_);                              // the first one says nothing
  // Further than the motor can turn: it lost its place. It still follows our last command, from the wrong place. So do not go
  // silent, ask it to brake at once.
  if (known_ && placed_ && std::fabs(in.angle - raw_) > least(0.1f + 0.016f * gap, 0.6f)) {
    fail(Fault::INTERNAL, Detail::MOTOR_RESTARTED);
    placed_ = false;
    blind(true);
  }
  raw_ = in.angle;
  known_ = true;
  locate(sign_ * (in.angle - cal_.zero) + turns_);
  closing_ = -sign_ * in.speed;
  fastest_ = most(std::fabs(closing_), fastest_ * (1.0f - least(1.0f, gap / BOUNCE_MS)));
  calm_ += 0.05f * (closing_ - calm_);
  push_ = -sign_ * in.torque;
  torqueSeen_ += 0.02f * (push_ - torqueSeen_);
  if (motion_ == Motion::MOVING && gap > 10.0f) {                       // what happened in between is not a contact
    observer_ = inertia() * closing_;
    outside_ = 0.0f;
  }
}

// Force that the outside world puts against closing, from  inertia x acceleration = push + spring - friction - outside.
// It needs no differentiated speed, so it is quiet and still sees a contact within a few ms.
void Controller::observe() {
  const float momentum = inertia() * closing_;
  const float applied = push_ + springTorque(), moving = clamp(std::fabs(closing_) / 0.3f, 0.0f, 1.0f);
  // Standing still, friction takes whatever is applied, up to its limit. Without this every start would look like a contact.
  const float drag = moving * std::copysign(friction(), closing_) + (1.0f - moving) * clamp(applied, -friction(), friction());
  observer_ += (applied - drag - outside_) * DT;
  outside_ = t_.observer * (observer_ - momentum);
  // Springs only ever close a hand. If they seem to open it, the board has the wrong sign.
  wrongMs_ = blind_ && closing_ < -0.3f * homeRate() && outside_ > g_->homePush + 0.1f ? wrongMs_ + 1 : 0;
  if (!blind_) return;
  const float seen = most(0.0f, -outside_);
  if (trial_ && state_ == State::HOMING && step_ == Step::OPEN_STOP) {  // no springs, so nothing is added to the gentle push
    pull_ = 0.0f;
    return;
  }
  if (state_ != State::HOMING || step_ != Step::OPEN_STOP) pull_ = seen;
  else if (-closing_ > 0.5f * homeRate()) {                             // the fingers follow: this is what the springs take
    // Springs change slowly over the way. What rises faster is the rubber stop, and must not count as a spring. Only a clear drop,
    // where the cam gets flat, is followed at once. The same speed up and down for the rest: else noise would pull it down.
    const float off = seen - pull_, step = 0.8f * DT * -closing_;
    pull_ += off < -0.1f ? 0.2f * (off + 0.1f) - step : clamp(0.05f * off, -step, step);
    started_ = started_ || angle_ - shutAt_ > PADS_FREE;
  } else if (!started_) {
    pull_ = least(pull_ + 1.5f * DT, startPull());                      // until they start. Blocked later on it stays as it is
  }
}

// The transistor of the brake must be off while the 24 V are there. Only a motor that pushes energy back may switch it on for a
// moment. Broken, it lets a current through all the time: counted fast if it is large, slowly if it is small. Without the 24 V the
// springs close the fingers and make a current for a second or two, more than three seconds cannot be.
void Controller::watchBrake(const Sense& in) {
  const bool power = in.volts < 0.0f || in.volts >= t_.lowVoltage;
  // The motor holds something back, or runs free so fast that it gives more than the 24 V.
  const bool ours = (push_ * closing_ < 0.0f && std::fabs(closing_) > 0.5f) || std::fabs(closing_) > 15.0f;
  const bool on = in.brakeAmps > (power && ours ? 1.5f : 0.15f);
  brake_ = !on ? 0 : brake_ + (!power ? 1 : in.brakeAmps > 2.0f ? 600 : 30);           // a fault after 5 ms, 0.1 s, or 3 s
  if (brake_ < BRAKE_FULL) return;
  brake_ = BRAKE_FULL;
  fail(Fault::INTERNAL, Detail::BRAKE_ON);
}

// A grip gets weaker slowly and before it is too late. Standing open is never given up: that would be a motion nobody asked for.
void Controller::warmUp() {
  heat_.tick(awake_ && !silent_ ? push_ : 0.0f);
  if (ms_ % WARM_EVERY != 0) return;
  const float used = heatUsed(), ever = g_->heatForEver;
  warm_ = used > (warm_ ? t_.heatWarn - 0.05f : t_.heatWarn);
  // Only a warning. Softer again it is forgotten within a minute, without a part at once.
  constexpr int every = WARM_EVERY;
  if (!holding()) heldMs_ = 0;
  else if (motion_ == Motion::GRIPPING && force() > g_->holdForce(opening()) + 2.0f) heldMs_ += heldMs_ < t_.longHold ? every : 0;
  else heldMs_ = heldMs_ > 20 * every ? heldMs_ - 20 * every : 0;
  heldLong_ = heldMs_ >= t_.longHold || (heldLong_ && heldMs_ > t_.longHold / 2);
  const float left = clamp((1.0f - used) / (1.0f - t_.heatFade), 0.0f, 1.0f);
  const float cool = clamp((t_.hotEnd - boardCelsius_) / (t_.hotEnd - Heat::DRIVER_WARM), 0.0f, 1.0f);
  const float wanted = left > 0.0f ? ever + left * most(0.0f, strongest_ - ever) : ever * (0.7f + 0.3f * cool);
  const float step = t_.fadeSpeed * DT * static_cast<float>(WARM_EVERY);
  strong_ = clamp(wanted, strong_ - step, strong_ + step);
}

void Controller::supervise(const Sense& in) {
  if (in.rebooted && awake_) {
    fail(Fault::INTERNAL, Detail::MOTOR_RESTARTED);
    // It may have heard one last position command already, and now reads it a turn wrong: silence would let it run into a stop.
    // So ask it to brake for a moment, then no more commands until somebody activates again.
    placed_ = false;
    quiets_ = true;
    quietAt_ = ms_ + BRAKE_MS;
    blind(true);
  }
  if (quiets_ && static_cast<int32_t>(ms_ - quietAt_) >= 0) awake_ = quiets_ = false;
  if (!in.silent || motorStarts()) silentAt_ = ms_;
  const bool active = state_ != State::OFF && state_ != State::FAULT;
  if (active && ms_ - silentAt_ > SILENT_FAULT) fail(Fault::INTERNAL, Detail::MOTOR_SILENT);
  // A dip has 5 ms to end. If the brake works at the same time it is a real power cut: then do not lose the few ms that are left.
  lowMs_ = !(in.volts >= 0.0f && in.volts < t_.lowVoltage) ? 0 : in.brakeAmps > 0.1f || lowMs_ >= LOW_MS ? LOW_MS : lowMs_ + 1;
  if (active && lowMs_ >= LOW_MS) fail(Fault::LOW_VOLTAGE, Detail::SUPPLY);
  if (active && in.motorFault != 0) {
    const ak::Fault m = static_cast<ak::Fault>(in.motorFault);
    fail(m == ak::Fault::MOTOR_HOT || m == ak::Fault::BOARD_HOT ? Fault::HOT
         : m == ak::Fault::UNDER_VOLTAGE                        ? Fault::LOW_VOLTAGE
         : m == ak::Fault::OVER_CURRENT || m == ak::Fault::STALL ? Fault::OVERLOAD
                                                                 : Fault::INTERNAL,
         in.motorFault <= static_cast<uint8_t>(ak::Fault::STALL) ? static_cast<Detail>(20 + in.motorFault) : Detail::MOTOR_FAULT);
  }
  // The angle does not fit into an MIT frame. The motor would run to the nearest angle that does, with all its force. This needs
  // a motor that was turned by hand for more than a turn since power on.
  if (active && std::fabs(raw_) > FARTHEST) fail(Fault::INTERNAL, Detail::POSITION_RANGE);
  // Further open than the stop allows: the angle is a turn wrong, or the drive slipped.
  if (state_ == State::READY && angle_ > g_->stopOpen + 6.0f / steepest_) fail(Fault::INTERNAL, Detail::ANGLE);
  // Further closed than the pads allow, after taking out the bend of the fingers: the wrong gripper type, or the drive slipped.
  if ((state_ == State::READY || state_ == State::RELEASING) &&
      opening() + 2.0f * most(0.0f, outsideForce()) / g_->fingerStiffness < g_->meetAt - t_.pastClosed) fail(Fault::INTERNAL, Detail::WRONG_TYPE);
  if (in.boardCelsius >= t_.hotFault) hot_ = true;
  if (in.boardCelsius < t_.hotOver) hot_ = false;
  watchBrake(in);
  if (watchHost_ && t_.hostTimeout > 0 && ms_ - hostAt_ > static_cast<uint32_t>(t_.hostTimeout)) {
    watchHost_ = false;
    hostLost_ = true;
    if (state_ == State::READY && motion_ == Motion::MOVING) stand(Contact::ARRIVED, StopReason::ROBOT_SILENT);
    if (state_ == State::HOMING || state_ == State::RELEASING) fail(Fault::NO_HOST, Detail::NONE);
  }
}

// ---- moving --------------------------------------------------------------------------------------------------------
// From mm to motor angle, once for each new goal. The firmware stops before the rubber stops, except where the pads should meet.
void Controller::aim() {
  const Gearing& g = g_->gearing;
  if (full(goal_.opening) && g_->parks()) target_ = g_->parkAt;
  else if (goal_.opening < g_->meetAt + 0.5f * t_.emptyWidth) target_ = g.angle(g_->meetAt + cal_.padsMeet - 10.0f);              // the pads end it
  else target_ = least(g.angle(goal_.opening + cal_.padsMeet), g_->stopOpen - 0.3f / steepest_);
  slowFrom_ = g.angle(most(goal_.expected, g_->meetAt) + cal_.padsMeet + t_.slowZone);
  nearFrom_ = g.angle(g_->nearClosed + most(cal_.padsMeet, 0.0f));
}

// mm/s of one finger that is allowed so many rad before the slow bit in front of a stop.
float Controller::nearStop(float way) const {
  const float slow = 0.5f * grade_ * (state_ == State::HOMING ? g_->homeRate : g_->nearRate);
  return std::sqrt(slow * slow + 1.8f * t_.acceleration * 0.5f * grade_ * most(0.0f, way));
}

void Controller::startMove() {
  planAt_ = angle_;
  const float top = least(2.0f * t_.maxSpeed / grade_, g_->topRate);
  planSpeed_ = clamp(-closing_, -top, top);
  contactMs_ = stallMs_ = movedMs_ = doneMs_ = 0;
  contact_ = Contact::MOVING;
  reason_ = StopReason::NONE;
  motion_ = Motion::MOVING;
  lost_ = letGo_ = resting_ = false;
}

void Controller::stand(Contact c, StopReason why) {
  planAt_ = angle_;
  planSpeed_ = planAcc_ = 0.0f;
  contact_ = c;
  reason_ = why;
  motion_ = Motion::STANDING;
  // Two places need no motor: closed on nothing, where the springs press the pads together, and the parking place.
  letGo_ = why == StopReason::CLOSED_EMPTY || (g_->parks() && angle_ > g_->parkFrom);
  hold_ = 1.0f;
  ease_ = 0.0f;
}

// Standing: friction holds a part of the springs, so the motor needs less. Or it lets go, and looks if the fingers stay.
void Controller::rest() {
  ease_ = least(1.0f, ease_ + DT / 2.0f);
  if (!letGo_) return;
  hold_ = most(0.0f, hold_ - DT / 0.2f);
  resting_ = hold_ <= 0.0f && std::fabs(calm_ * grade_) < 1.0f;
  if (!g_->parks() || opening() < 0.5f * g_->gearing.maxOpening() || angle_ > g_->parkFrom - PARK_PLAY) return;
  // It slid off its parking place. Try again, then hold it with the motor.
  letGo_ = resting_ = false;
  if (state_ == State::READY && full(goal_.opening) && parkTries_ < PARK_TRIES) {
    parkTries_++;
    return startMove();
  }
  planAt_ = angle_;
  hold_ = 1.0f;
}

// One step of a speed-limited move that can stop in time. speed and acceleration of one finger.
void Controller::plan(float speed) {
  const float rate = 2.0f * t_.acceleration / grade_, way = target_ - planAt_;
  const float top = least(least(2.0f * speed / grade_, g_->topRate), std::sqrt(2.0f * 0.9f * rate * std::fabs(way)));
  const float wanted = way >= 0.0f ? top : -top, before = planSpeed_;
  planSpeed_ = clamp(wanted, planSpeed_ - rate * DT, planSpeed_ + rate * DT);
  planAcc_ = (planSpeed_ - before) / DT;
  const float next = planAt_ + planSpeed_ * DT;
  planAt_ = std::fabs(way) < std::fabs(planSpeed_) * DT ? target_ : next;
  if (std::fabs(target_ - planAt_) * grade_ < 0.01f && std::fabs(planSpeed_) < 2.0f * rate * DT) {
    planAt_ = target_;
    planSpeed_ = planAcc_ = 0.0f;
  }
  planAt_ = clamp(planAt_, angle_ - LEAD / grade_, angle_ + LEAD / grade_);              // never far ahead of blocked fingers
}

void Controller::startPress(Contact c) {
  contact_ = c;
  reason_ = StopReason::PART;
  contactAt_ = opening_;
  forceNow_ = least(goal_.force, most(t_.contactForce, forceOf(outside_)));
  forceSign_ = 1.0f;
  hit_ = 0.0f;
  relax_ = false;
  stillMs_ = 0;
  motion_ = Motion::PRESSING;
}

void Controller::stepReady() {
  if (silent_) {                                                        // old numbers prove nothing: no contact, no stall, no lost part
    planSpeed_ = planAcc_ = 0.0f;
    return;
  }
  if (motion_ == Motion::MOVING && soft_ < 1.0f) {                      // just activated: a weak motor against the springs looks like a contact
    planSpeed_ = planAcc_ = 0.0f;
    planAt_ = clamp(planAt_, angle_ - STANDING_ROOM / grade_, angle_ + STANDING_ROOM / grade_);          // somebody may push the fingers meanwhile
    return;
  }
  if (motion_ == Motion::MOVING) {
    const bool closes = target_ < planAt_;
    float speed = least(goal_.speed, nearStop(closes ? planAt_ - nearFrom_ : g_->nearOpen - planAt_));
    if (closes) {
      speed = least(speed, supply_.brakeSpeed(springTorque() - friction()) * grade_ * 0.5f);
      const float touch = touchSpeed(goal_.force);
      const float way = most(0.0f, planAt_ - slowFrom_) * grade_ * 0.5f;                  // of one finger, until the slow part starts
      if (goal_.expected >= 0.0f) speed = least(speed, std::sqrt(touch * touch + 1.8f * t_.acceleration * way));
      else speed = least(speed, touch);                                 // nobody knows where the part is: gentle all the way
    }
    plan(speed);
    if (movedMs_ <= 50) movedMs_++;                                     // a robot may stream targets for weeks
    const float against = closes ? outside_ : -outside_;
    // While speeding up or slowing down, the inertia and the delays make the estimate less sure.
    const bool pads = state_ == State::HOMING && step_ == Step::CLOSE && opening_ < g_->meetAt + NEAR_PADS;           // there bias_ is known
    const float unsure = 0.3f * inertia() * std::fabs(planAcc_) + (pads ? bias_ : guess());
    contactMs_ = against > contactTorque() + unsure ? contactMs_ + 1 : 0;
    const bool slow = std::fabs(calm_) < 0.1f * std::fabs(planSpeed_) || std::fabs(planAt_ - angle_) * grade_ > 0.98f * LEAD;
    stallMs_ = slow && movedMs_ > 50 ? stallMs_ + 1 : 0;
    if (contactMs_ >= (pads ? HOMING_CONTACT_MS : t_.contactMs) || stallMs_ > 80) {
      if (!closes) stand(Contact::OPENING, StopReason::BLOCKED_OPENING);
      else if (opening() < emptyUpTo() || state_ == State::HOMING) stand(Contact::ARRIVED, StopReason::CLOSED_EMPTY);
      else startPress(Contact::CLOSING);
      return;
    }
    if (planSpeed_ != 0.0f || planAt_ != target_) {
      doneMs_ = 0;
      return;
    }
    // The plan is finished. Usually the fingers are there. If friction holds them a little short, wait a moment and accept it.
    const float miss = std::fabs(angle_ - target_) * grade_;
    if (miss < 0.3f || ++doneMs_ > 250) {
      if (miss < 2.0f) stand(Contact::ARRIVED, StopReason::TARGET);
      else if (angle_ > target_) startPress(Contact::CLOSING);
      else stand(Contact::OPENING, StopReason::BLOCKED_OPENING);
      if (miss < 0.3f) planAt_ = target_;
    }
    return;
  }
  if (motion_ == Motion::STANDING) return rest();
  if (motion_ != Motion::PRESSING && motion_ != Motion::GRIPPING) return;

  const float closed = contactAt_ - opening_;
  if (motion_ == Motion::PRESSING) {
    const float step = t_.ramp * DT, way = goal_.force - forceNow_;
    if (std::fabs(way) > step) forceSign_ = way > 0.0f ? 1.0f : -1.0f;  // friction helps on the way down and costs on the way up
    forceNow_ += clamp(way, -step, step);
    // Much further than the fingers can bend: it was a tight spot or the part slipped out. Come again at touch speed.
    if (closed > 2.0f * forceNow_ / g_->fingerStiffness + 2.0f * t_.lostWay && closing_ * grade_ * 0.5f > 5.0f) {
      if (opening() < emptyUpTo()) return stand(Contact::ARRIVED, StopReason::CLOSED_EMPTY);
      goal_.speed = least(goal_.speed, touchSpeed(goal_.force));
      startMove();
      return;
    }
    hit_ = most(hit_, forceOf(outside_));
    stillMs_ = forceNow_ == goal_.force && std::fabs(calm_ * grade_) < 1.5f ? stillMs_ + 1 : 0;
    if (stillMs_ <= 60) return;
    stillMs_ = 0;
    if (!relax_ && hit_ > 1.1f * goal_.force) {
      // The impact squeezed harder than wanted, and friction holds on to it. Let friction pull the other way until the
      // force comes down to the goal, then press again from below.
      relax_ = true;
      forceSign_ = -1.0f;
    } else if (relax_ && forceSign_ < 0.0f && hit_ > 0.0f) {
      forceSign_ = 1.0f;
      hit_ = -1e9f;
    } else {
      motion_ = Motion::GRIPPING;
      gripAt_ = opening_;
    }
    return;
  }
  // Gripping. Slowly take the friction part away: friction itself keeps the pad force, and the motor needs less current.
  forceSign_ -= clamp(forceSign_, -DT / 0.3f, DT / 0.3f);
  if (forceNow_ != goal_.force) {
    motion_ = Motion::PRESSING;
    stillMs_ = 0;
    relax_ = true;                                                      // no impact here, the ramp knows its direction
    hit_ = -1e9f;
    contactAt_ = opening_;
  } else if (gripAt_ - opening_ > t_.lostWay) {
    if (goal_.regrip) {
      regrips_++;
      goal_.speed = least(goal_.speed, touchSpeed(goal_.force));
      startMove();
    } else {
      stand(Contact::ARRIVED, StopReason::PART_LOST);
    }
    lost_ = true;
  }
}

bool Controller::trial(const Gripper& gripper) {
  if (!home(gripper)) return false;
  trial_ = true;
  trialResult_ = Trial{0.0f, g_->stopOpen - g_->stopClosed, 0.0f, 0.0f, trialResult_.count};
  return true;
}

// ---- a silent motor line -------------------------------------------------------------------------------------------
bool Controller::silence(int ms) {
  const bool closes = state_ == State::READY && motion_ == Motion::MOVING && target_ < planAt_ && goal_.speed <= SILENT_SPEED && goal_.force <= SILENT_FORCE;
  if (mute_ != Mute::NO || !(closes || (state_ == State::HOMING && trial_))) return false;
  silence_ = Silence{Alone::NOT_HEARD, ms, 0, 0.0f, silence_.count};
  mute_ = Mute::WAITS;
  return true;
}

void Controller::cancelSilence() {
  if (mute_ == Mute::WAITS) endSilence(0);
  if (mute_ == Mute::SILENT) silence_.ms = 0;                           // muted() ends it with a brake
}

void Controller::endSilence(int ms) {
  mute_ = Mute::NO;
  silence_.ms = ms;
  silence_.count++;
}

// true = no command to the motor in this tick. Its own messages go on being read, if it still sends any.
bool Controller::muted() {
  const bool springs = !trial_;
  const int past = static_cast<int>(ms_ - muteAt_);
  if (mute_ == Mute::WAITS) {
    if (motion_ != Motion::MOVING) endSilence(0);                       // it touched something, or a fault
    if (mute_ == Mute::NO) return false;
    // In a trial only while it opens, away from the closed stop: 0.3 N m cannot open a hand with all its springs. Weak ones show below.
    const bool even = springs ? planAcc_ == 0.0f && planSpeed_ != 0.0f && std::fabs(calm_) > 0.8f * std::fabs(planSpeed_)
                              : step_ == Step::OPEN_STOP && angle_ - shutAt_ > PADS_FREE && -calm_ > 0.5f * homeRate();
    if (!even) return false;
    mute_ = Mute::SILENT;
    muteAt_ = ms_;
    muteFrom_ = angle_;
    muteRate_ = std::fabs(calm_);
    return true;
  }
  if (mute_ == Mute::SILENT) {
    // Until when did it do the same as in the beginning: turn in a trial, stand against the springs.
    if (!silent_ && (std::fabs(closing_) < 0.5f * muteRate_) == springs) silence_.after = past;
    // Another fault, or nobody sees any more what the springs do, or a trial closes, so it has springs: brake now. That says nothing
    // about the motor.
    if ((state_ == State::FAULT && detail_ != Detail::MOTOR_SILENT) || (springs ? silent_ : closing_ > 0.25f * muteRate_)) silence_.ms = 0;
    if (springs && closing_ > 1.5f * muteRate_) silence_.motor = Alone::LETS_GO;        // the springs have the fingers: brake now
    if (past < silence_.ms && silence_.motor != Alone::LETS_GO) return true;
    mute_ = Mute::LISTENS;
    muteAt_ = ms_;
    if (silence_.ms > past) silence_.ms = past;
    fail(Fault::INTERNAL, Detail::MOTOR_SILENT);
  }
  if (silent_ && ms_ - muteAt_ < 1000) return false;                    // it fell silent too, the first command wakes it up
  endSilence(silence_.ms);
  if (silent_) {
    silence_.motor = Alone::NOT_HEARD;
    return false;
  }
  const float turned = std::fabs(angle_ - muteFrom_), way = 0.5f * turned * grade_;
  silence_.way = springs ? way : turned * 360.0f / TURN;
  if (!springs) {                                                       // it may stand at the end of its way and still push
    const bool on = turned > 0.0008f * muteRate_ * static_cast<float>(silence_.ms) || std::fabs(torqueSeen_) > 0.5f * g_->homePush;
    silence_.motor = on ? Alone::GOES_ON : Alone::STOPPED;
  } else if (silence_.motor != Alone::LETS_GO) silence_.motor = way > SILENT_WAY ? Alone::LETS_GO : Alone::STANDS;
  return false;
}

// ---- homing --------------------------------------------------------------------------------------------------------
// Nobody knows where the fingers are, also not if they are parked. So first close, gently: the springs do most of it. Then open
// with what the springs take and a little more, until the open stop ends it. From there on the place is known.
void Controller::stepBlind() {
  const bool opens = step_ == Step::OPEN_STOP;
  const bool waits = soft_ < 1.0f || (!trial_ && opens && !started_ && pull_ < startPull());
  if (wrongMs_ > WRONG_MS) return fail(Fault::ACTIVATION, Detail::WRONG_WAY);
  if (trial_ && std::fabs(calm_) > 0.5f * homeRate()) {                  // the tightest place on the way, not the push against the stops
    float& tight = opens ? trialResult_.opening : trialResult_.closing;
    tight = most(tight, std::fabs(torqueSeen_));
  }
  stallMs_ = !waits && std::fabs(calm_) < 0.1f * homeRate() ? stallMs_ + 1 : 0;
  if (std::fabs(angle_ - (opens ? shutAt_ : 0.0f)) > TURN) return fail(Fault::ACTIVATION, Detail::NO_OPEN_STOP);
  if (stallMs_ < STALL_MS) return;
  stallMs_ = 0;
  if (!opens) {
    shutAt_ = angle_;
    step_ = Step::OPEN_STOP;
    pull_ = 0.0f;
    return;
  }
  if (trial_) {
    trialResult_.turn = angle_ - shutAt_;
    trialResult_.count++;
    return reset();
  }
  if (!started_) return fail(Fault::ACTIVATION, Detail::WRONG_WAY);     // it presses the closed fingers together, or something holds them
  if (!ranging_) {
    ranging_ = true;                                                    // homeCommand() now asks for this place, with rangeKp()
    standAt_ = angle_;
    return;
  }
  // The manual gives two different position ranges for the MIT frame, 12.56 and 12.5 rad. Standing still, the measured
  // torque shows which one is true: a wrong one shifts the commanded angle by 0.5 %.
  const float told = sign_ * (standAt_ - turns_) + cal_.zero;
  const float shift = sign_ * (-torqueSeen_ - asked_) / rangeKp();
  // Near the zero of the motor both ranges mean almost the same, and the last bits of the frame and of the current would decide.
  if (std::fabs(told) > 2.0f && std::fabs(shift) > 0.0024f * std::fabs(told) + 0.002f) {
    if (std::fabs(1.0f + shift / told - 12.5f / 12.56f) > 0.002f) return fail(Fault::ACTIVATION, Detail::POSITION_RANGE);
    cal_.positionScale = 12.5f / 12.56f;
  }
  // Two things tell the grippers apart: whether the springs still pull at the open end, and how far the motor turned.
  const float miss = (angle_ - shutAt_ - (g_->stopOpen - lowestAngle())) * steepest_;                      // mm
  const Gearing::Point end = g_->gearing.at(g_->stopOpen);
  const bool pulls = std::fabs(pull_ - end.spring * end.slope * 0.001f * g_->gearing.pairs()) < 0.5f * strongestPull_;
  if ((started_ && !pulls) || miss > t_.pastClosed) return fail(Fault::ACTIVATION, Detail::WRONG_TYPE);
  if (miss < -t_.pastClosed) return fail(Fault::ACTIVATION, Detail::PADS_NOT_FOUND);
  // The stop is stiff, so it gives a better zero than the pads. The place counts where the fingers stood before the angles were compared:
  // a wrong range has pulled them off a little since then.
  cal_.zero = told - sign_ * g_->stopOpen;
  turns_ = 0.0f;
  angle_ = sign_ * (raw_ - cal_.zero);
  blind(false);
  goal_ = Goal{0.0f, t_.homeSpeed, t_.moveForce, -1.0f, false};
  step_ = Step::CLOSE;
  aim();
  startMove();
}

void Controller::stepHoming() {
  if (ms_ - stateAt_ > HOME_TIMEOUT) return fail(Fault::ACTIVATION, Detail::TOO_LONG);
  if (blind_) return stepBlind();
  const bool steady = motion_ == Motion::MOVING && planAcc_ == 0.0f && opening_ > 25.0f && opening_ < 85.0f && step_ != Step::REST;
  if (steady) {
    (step_ == Step::CLOSE ? meanClose_ : meanOpen_).add(-push_);
    if (step_ == Step::CLOSE) meanSpring_.add(drawnSpring_);
  }
  // What the observer sees while nothing touches is the error of the drawn springs and friction. Just before the pads it is taken out.
  if (step_ == Step::CLOSE && opening_ > g_->meetAt + NEAR_PADS && opening_ < 25.0f) bias_ += 0.02f * (outside_ - bias_);
  const float touched = forceOf(outside_ - bias_);
  stepReady();
  if (motion_ == Motion::MOVING) return;
  if (step_ == Step::CLOSE) {
    // Take the bend of the fingers out. On the rubber stop nobody can tell how much of the force the pads carry: then the drawing counts.
    float meet = opening_ - g_->meetAt + 2.0f * most(0.0f, touched) / g_->fingerStiffness;
    if (onClosedStop(angle_)) meet = least(meet, 0.0f);
    if (std::fabs(meet) > t_.pastClosed) return fail(Fault::ACTIVATION, Detail::PADS_NOT_FOUND);
    cal_.padsMeet = meet;
    // Pads that meet too late use up the free part of the turn. After power off the angle could then be read a turn wrong.
    if (g_->stopOpen - lowestAngle() > TURN - TURN_ROOM) return fail(Fault::ACTIVATION, Detail::PADS_NOT_FOUND);
    return homeTo(Step::BACK, g_->parks() ? g_->gearing.maxOpening() : least(CHECK_TO, waitOpening()));
  }
  if (contact_ != Contact::ARRIVED || (step_ == Step::REST && reason_ != StopReason::TARGET)) return fail(Fault::ACTIVATION, Detail::TOO_LONG);
  if (step_ == Step::REST) return homed();
  // Same way, both directions: half the difference is friction, the mean is the springs.
  cal_.friction = clamp(0.5f * (meanOpen_.value() - meanClose_.value()), 0.3f * g_->friction, 3.0f * g_->friction);
  if (meanSpring_.value() > 0.05f) {
    const float found = 0.5f * (meanOpen_.value() + meanClose_.value()) / meanSpring_.value();
    // Three springs: with one missing it reads 0.67. And a Rail with a part of about 20 mm between its jaws turns as far as an Iris, but reads above 1.27.
    if (g_->gearing.pairs() > 1.0f && std::fabs(found - 1.0f) > 0.2f) return fail(Fault::ACTIVATION, Detail::WRONG_TYPE);
    cal_.springScale = clamp(found, 0.6f, 1.4f);
  }
  // So much friction that the gentle push of the first steps may have ended before the stop. Springs that still pull there leave more room.
  const float spare = g_->homePush + 0.1f * cal_.springScale * g_->gearing.pull(g_->gearing.count() - 1);
  if (cal_.friction > 0.85f * spare) return fail(Fault::ACTIVATION, Detail::TOO_LONG);
  // It ends where the empty hand may stay for hours: on the parking place, or not quite open. An Iris that stands wide open breaks its teeth
  // if the motor lets go, so it closes again.
  if (!g_->parks() && g_->waitEmpty < opening_ - 1.0f) return homeTo(Step::REST, g_->waitEmpty);
  homed();
}

void Controller::homeTo(Step step, float opening) {
  goal_ = Goal{opening, t_.homeSpeed, t_.moveForce, -1.0f, false};
  step_ = step;
  aim();
  startMove();
}

void Controller::homed() {
  cal_.valid = save_ = true;
  enter(State::READY);
}

// ---- torque --------------------------------------------------------------------------------------------------------
ak::Mit Controller::moveCommand() {
  ak::Mit c;
  c.position = planAt_;
  c.speed = planSpeed_;
  c.kp = kp();
  c.kd = kd();
  // The springs where the fingers will be when the motor hears this. At the end of the cam their pull goes to nothing within some ms.
  const Gearing::Point soon = g_->gearing.at(angle_ - closing_ * t_.latency);
  c.torque = cal_.springScale * soon.spring * soon.slope * 0.001f * g_->gearing.pairs() + 0.8f * friction() * clamp(planSpeed_ * grade_ / 5.0f, -1.0f, 1.0f) + inertia() * planAcc_;
  if (motion_ != Motion::STANDING) return c;
  if (letGo_) c.kd = kd() + (dampCommand().kd - kd()) * (1.0f - hold_);              // somebody may pull the closed fingers open: no snapping back
  c.kp *= hold_;
  c.torque = hold_ * most(0.0f, springTorque() - 0.6f * ease_ * friction());
  return c;
}

ak::Mit Controller::pressCommand() {
  ak::Mit c;
  c.kd = pressKd();
  c.torque = springTorque() - pressTorque(forceNow_);
  return c;
}

// While nobody knows the place, only the speed is controlled: half the usual kd, so that bouncing off a hard stop asks for little.
ak::Mit Controller::homeCommand() {
  const float way = step_ == Step::OPEN_STOP ? 1.0f : -1.0f;
  ak::Mit c;
  c.speed = way * homeRate();
  c.kd = 0.5f * kd();
  c.torque = way * friction() + pull_;
  if (ranging_) {
    // It stands on the stop and has to press while the angles are compared, but not with all it may: finish() needs room for kp.
    c.speed = 0.0f;
    c.torque = way * 0.7f * g_->homePush + pull_;
    c.position = standAt_;
    c.kp = rangeKp();
  }
  return c;
}

// No push at all, only a brake that keeps the springs from slamming the fingers shut.
ak::Mit Controller::dampCommand() {
  const float pull = blind_ ? strongestPull_ : springTorque(), calm = 2.0f * t_.minSpeed / grade_;
  ak::Mit c;
  // The motor filters its speed. A stronger brake than this turns a jerk into a loud shaking that lasts for half a second.
  c.kd = clamp(pull / calm, kd(), least(700.0f * inertia(), 4.5f));
  return c;
}

// Keeps the sum of all three terms between low and high, and inside what the parts, the supply and the heat allow.
Output Controller::finish(ak::Mit c, float low, float high) {
  const bool brakes = c.kp == 0.0f && c.speed == 0.0f && c.torque == 0.0f;
  const Limit limit = limitNow();
  const bool grips = motion_ == Motion::PRESSING || motion_ == Motion::GRIPPING;
  // Pushing along with the motion takes power from the 24 V, braking takes only the heat in the winding. Only pushing starts
  // softly: a motor that may not brake yet would let the springs slam the fingers shut.
  const float along = supply_.torqueLimit(closing_) * soft_, brake = supply_.torqueLimit(0.0f);
  const float capClose = least(grips ? least(limit.close, strong_) : limit.close, closing_ > 0.0f ? along : brake);
  const float capOpen = least(limit.open, closing_ > 0.0f ? brake : along);
  // Where the motor will be when the command arrives. At 100 mm/s an angle that is 3 ms old is worth 0.4 N m.
  const float then = angle_ - closing_ * t_.latency;
  float sum = ak::commandedTorque(c, then, -closing_);
  const float wanted = clamp(sum, low, high), given = clamp(wanted, -capClose, capOpen);
  // The motor calculates kp and kd again with every new angle. If something stops the fingers dead, one alone or both, they push
  // on for some ms, until our next command. Also then the limit of the parts must hold: take kp and kd down to what is left.
  // Without news from the motor the springs may have the fingers moving again already. And fingers that bounce off something stand still
  // for a moment before they come back almost as fast: so the speed of the last ms counts too.
  const float fast = ms_ - freshAt_ > STALE_MS ? most(fastest_, FALLING) : fastest_;
  const float kick = (c.kd + c.kp * t_.latency) * fast, room = closing_ > 0.0f ? limit.close + given : limit.open - given;
  if (kick > room) {
    const float part = most(0.0f, room) / kick;
    c.kp *= part;
    c.kd *= part;
    sum = ak::commandedTorque(c, then, -closing_);
  }
  // On its closed stop the drive cannot follow the fingers any more: what the motor adds there goes into the rubber, not into the part.
  limited_ = grips && (std::fabs(given - wanted) > 0.02f || onClosedStop(angle_) || goal_.force > possibleForce() + 2.0f) && soft_ >= 1.0f;
  asked_ = given;
  // The motor goes on with its last command if it hears nothing more. What should only brake stays a pure brake, a weaker one if it
  // has to: a torque that makes up for a kd that is too strong would drive the fingers as soon as they get slower.
  if (!brakes) {
    c.torque += given - sum;
    // More than the frame can say would be cut off, and kp alone would then drive the motor with all its force. Seen in the simulation
    // when somebody pulled the fingers far away from the planned place.
    if (std::fabs(c.torque) > MOST_SAID) {
      c.kp = c.kd = 0.0f;
      c.torque = given;
    }
  } else if (std::fabs(sum) > std::fabs(given)) c.kd *= given / sum;
  Output out;
  out.send = awake_;
  out.command = {(cal_.zero + sign_ * (c.position - turns_)) / cal_.positionScale, sign_ * c.speed, c.kp, c.kd, sign_ * c.torque};
  return out;
}

Output Controller::tick(const Sense& in) {
  ms_ = in.now;
  if (!booted_) bootAt_ = ms_;
  booted_ = true;
  boardCelsius_ = in.boardCelsius;
  read(in);
  supervise(in);
  supply_.step(awake_ ? push_ : 0.0f, closing_, DT);
  warmUp();
  observe();
  if (mute_ != Mute::NO && muted()) return Output{};
  const bool dampOnly = state_ == State::OFF || state_ == State::STARTING || (state_ == State::FAULT && motion_ != Motion::GRIPPING);
  soft_ = dampOnly ? 1.0f : least(1.0f, soft_ + 1.0f / static_cast<float>(t_.softStart));

  switch (state_) {
    case State::STARTING: {
      // Springs may still be closing the fingers. Fingers that turn around stand still for a moment too, so look for a while.
      if (!known_ || silent_ || std::fabs(calm_ * grade_) > 2.0f) stateAt_ = ms_;
      if (ms_ - stateAt_ < STILL_MS) break;
      if (gap_ > 4.5f) {
        fail(Fault::ACTIVATION, Detail::SLOW_FEEDBACK);
        break;
      }
      const float half = 0.5f * (lowestAngle() + g_->stopOpen);         // choose the turn nearest to the middle of the real way
      turns_ = 0.0f;
      const float plain = sign_ * (raw_ - cal_.zero);
      turns_ = -TURN * std::floor((plain - half) / TURN + 0.5f);
      angle_ = plain + turns_;
      blind(false);
      if (angle_ < lowestAngle() - 3.0f / steepest_ || angle_ > g_->stopOpen + 3.0f / steepest_) {
        blind(true);
        fail(Fault::ACTIVATION, Detail::ANGLE);
        break;
      }
      soft_ = 0.0f;
      awake_ = placed_ = true;
      quiets_ = false;
      enter(State::READY);
      goal_ = Goal{};
      parkTries_ = 0;
      const float held = cal_.springScale * g_->gearing.spring(angle_);
      if (held > 0.0f && opening() > emptyUpTo() && opening() < g_->gearing.maxOpening() - 1.0f && std::fabs(calm_ * grade_) < 2.0f) {
        // The springs stand on something. Take the grip over as it is instead of moving.
        contact_ = Contact::CLOSING;
        reason_ = StopReason::PART;
        motion_ = Motion::GRIPPING;
        goal_.force = forceNow_ = held;
        forceSign_ = 0.0f;
        gripAt_ = contactAt_ = opening_;
      } else {
        // Parked or closed on nothing it goes on without torque: nothing moves.
        stand(Contact::ARRIVED, StopReason::NONE);
        letGo_ = letGo_ || opening() < emptyUpTo();
        if (letGo_) hold_ = 0.0f;
        if (full(opening())) goal_.opening = g_->gearing.maxOpening();
      }
      break;
    }
    case State::READY:
      stepReady();
      break;
    case State::RELEASING:
      stepReady();
      if (motion_ != Motion::MOVING) {
        if (motion_ != Motion::STANDING) stand(Contact::ARRIVED, reason_);
        enter(State::RELEASED);
      }
      break;
    case State::RELEASED:
      if (!silent_) rest();
      break;
    case State::HOMING:
      stepHoming();
      break;
    case State::FAULT:
      // A grip kept over a broken CAN cable. If the part is gone when the motor comes back, nothing would stop the fingers.
      if (motion_ == Motion::GRIPPING && !silent_ && gripAt_ - opening_ > t_.lostWay) {
        motion_ = Motion::STANDING;
        lost_ = true;
      }
      break;
    default:
      break;
  }

  if (dampOnly) {
    resting_ = std::fabs(calm_ * grade_) < 1.0f;
    return finish(dampCommand(), -strongest_, strongest_);
  }
  if (state_ == State::HOMING && blind_) return finish(homeCommand(), -strongest_, strongest_);
  if (motion_ == Motion::PRESSING || motion_ == Motion::GRIPPING) return finish(pressCommand(), -strongest_, strongest_);
  // Fingers that somebody pushed away stay there. Without this they would jump back as soon as he lets go.
  if (motion_ == Motion::STANDING) planAt_ = clamp(planAt_, angle_ - STANDING_ROOM / grade_, angle_ + STANDING_ROOM / grade_);
  const ak::Mit c = moveCommand();
  const float allowed = motion_ == Motion::MOVING ? most(2.0f * t_.contactForce, least(goal_.force, t_.moveForce)) : 2.0f * t_.moveForce;
  const float late = 0.0015f * std::fabs(closing_) * c.kp;              // the delay is not known better than this
  const float room = allowed * grade_ * 0.001f / g_->gearing.efficiency() * g_->gearing.pairs() + friction() + late + guess();
  return finish(c, c.torque - room, c.torque + room);
}

}  // namespace grip
