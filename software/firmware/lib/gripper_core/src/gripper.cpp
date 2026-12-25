#include "gripper.h"

#include <string.h>

#include "geometry.h"
#include "modbus.h"
#include "util.h"

namespace cg {

using params::RACK_TRAVEL;
using params::STROKE;

constexpr float MAX_THRUST = 342.0f;          // N on the screw bearing, limit of the design spec
constexpr float CLOSED_END = -0.8f;           // mm of rack, last position before the rack touches bottom
constexpr float PRINT_ERROR = 0.35f;          // mm of rack, 2 mm of opening
constexpr float SQUEEZE = 0.6f;               // mm of rack past closed, so thin parts still get the full force
constexpr float RELEASE_SPEED = 25.0f;        // mm/s, automatic release
constexpr float RELEASE_FORCE = 10.0f;        // N, automatic release toward closed
constexpr float LET_GO = 30.0f;               // full steps with full torque when a grip is opened, at least
constexpr float REGRIP_STEPS = 5.0f;          // 0.3 mm of opening, the part moved or is gone
constexpr float GIVE_WAY = 0.01f;             // full steps per ms. A soft part gives way slowly, that is not a loss
constexpr float STUCK_SPEED = 100.0f;         // full steps/s
constexpr int PUSH_MAX_MS = 300;              // still creeping after this long: count it as contact
constexpr uint32_t SAVE_EVERY = 60000;        // ms, spares the flash
constexpr uint32_t REPEATING = 500;           // ms, the same command again within this time: the master sends it in a loop
constexpr float COOL_DOWN = 10.0f;            // C below the trip before the gripper moves again
constexpr float MM_PER_COUNT = STROKE / (COUNT_CLOSED - COUNT_OPEN);

const char* faultText(Fault f) {
  switch (f) {
    case Fault::NONE: return "no fault";
    case Fault::WAIT_ACTIVATION: return "waiting for the activation to finish";
    case Fault::NOT_ACTIVE: return "not activated, clear rACT and set it again";
    case Fault::HOT: return "motor too hot, wait";
    case Fault::NO_COMMS: return "no Modbus messages, holding";
    case Fault::LOW_VOLTAGE: return "24 V too low, activate again";
    case Fault::RELEASING: return "automatic release running";
    case Fault::INTERNAL: return "internal fault, activate again";
    case Fault::ACTIVATION: return "activation failed";
    case Fault::BLOCKED: return "motor blocked, activate again";
    case Fault::RELEASED: return "automatic release done, activate again";
  }
  return "";
}

const char* detailText(Detail d) {
  switch (d) {
    case Detail::NONE: return "";
    case Detail::ENCODER_MISSING: return "encoder does not answer, check the 4 wires";
    case Detail::MAGNET_MISSING: return "encoder sees no magnet";
    case Detail::MAGNET_WEAK: return "magnet too far from the encoder chip";
    case Detail::MAGNET_STRONG: return "magnet too close to the encoder chip";
    case Detail::SUPPLY: return "check the 24 V supply and the fuse";
    case Detail::COMMS: return "Modbus master went silent";
    case Detail::LOST_STEPS: return "motor lost steps, check driver current and free motion";
    case Detail::NO_RELEASE: return "fingers do not let go";
    case Detail::DRIVER_UART: return "TMC2209 does not answer, check the jumper or set tmc 0";
    default: break;
  }
  switch (static_cast<HomingError>(static_cast<int>(d) - static_cast<int>(Detail::HOMING))) {
    case HomingError::NO_MOTION: return "motor does not turn: screw jammed, or check driver, motor cable and coupler";
    case HomingError::RATIO: return "motor turns but steps do not fit, check microstep jumpers and motor cable";
    case HomingError::NO_STOP: return "no open stop found, check coupler and rack";
    case HomingError::BLOCKED: return "motor blocked while calibrating: clear the fingers, grease the screw or lower hspeed";
    case HomingError::CLOSED_EARLY: return "something is between the fingers";
    case HomingError::TIMEOUT: return "homing took too long";
    default: return "";
  }
}

// ---- start ----

void Gripper::begin() {
  settings_.load(storage_);
  storage_.load("direction", &storedDirection_, 1);
  Last last;
  if (storage_.load("last", &last, sizeof last) == sizeof last && crc16(reinterpret_cast<uint8_t*>(&last), sizeof last - 2) == last.crc) {
    bootHeld_ = last.raw & 0x8000;
    bootKnown_ = last.raw & 0x4000;
    bootRaw_ = last.raw & 0x0FFF;
    bootOpening_ = static_cast<float>(last.opening) * 0.01f;
    heat_.set(last.warmth);                                // nobody knows how long it was off
  }
  applySettings();
}

void Gripper::applySettings() {
  motor_.setCurrent(settings_.real(S_AMPS, 0.001f), settings_.real(S_RATED, 0.001f), settings_.real(S_TORQUE, 0.001f));
  motor_.friction = motor_.torque(axis_.friction);
  // The largest force the motor can give everywhere on the stroke. The linkage needs most torque near closed.
  const float thrust = min2((motor_.torque(Axis::MAX_LEAD) - motor_.friction) / screwArm(), MAX_THRUST);
  const float best = 0.9f * max2(thrust, 0.0f) * params::SECTOR_RADIUS / (2.0f * params::LINK) * settings_.real(S_FSCALE, 0.01f);
  maxForce_ = settings_[S_FMAX] ? min2(best, settings_.real(S_FMAX, 0.1f)) : best;
}

float Gripper::speedOf(uint8_t setting) const {
  const float high = settings_.real(S_VMAX), low = min2(settings_.real(S_VMIN), high);
  return low + (high - low) * static_cast<float>(setting) / 255.0f;
}

float Gripper::forceOf(uint8_t setting) const {
  const float low = min2(settings_.real(S_FMIN, 0.1f), maxForce_);
  return low + (maxForce_ - low) * static_cast<float>(setting) / 255.0f;
}

// ---- commands ----

// Notes what a master has written. True if this is only its last command once more, sent in a loop.
bool Gripper::repeated(const Command& c, uint8_t written) {
  Command now = master_;
  if (written & HAS_ACTION) now.action = c.action;
  if (written & HAS_POSITION) now.position = c.position;
  if (written & HAS_SPEED) {
    now.speed = c.speed;
    now.force = c.force;
  }
  const bool again = now == master_ && ms_ - masterAt_ < REPEATING;
  master_ = now;
  masterAt_ = ms_;
  return again;
}

void Gripper::command(const Command& c, Source from, uint8_t written) {
  // A stop by hand must hold, also if a master sends its command again and again.
  if (from != Source::LOCAL && repeated(c, written) && stopped_) return;
  const Command before = command_;
  command_ = c;
  commands_++;
  commsLost_ = stopped_ = false;
  lastMessage_ = ms_;
  watch_ = c.action & ACT ? from : Source::LOCAL;
  if (!(c.action & ACT)) {
    if (from == Source::LOCAL) sawClear_ = false;
    else if (written & HAS_ACTION) sawClear_ = true;
    reset();
    return;
  }
  // The master must write the activation bit as 0 before a 1 counts, after power-up and after "off". One that just
  // keeps sending its last command would otherwise start the opening move by itself.
  if (state_ == State::RESET && sawClear_) startHoming(Homing::Setup::Mode::ACTIVATE);
  if ((c.action & ATR) && (state_ == State::READY || state_ == State::ACTIVATING)) {
    startRelease();
    return;
  }
  if (!ready()) return;
  if (hot_) {
    command_.action = static_cast<uint8_t>(command_.action & ~GTO);      // ask again when it has cooled down
    interrupt();
    return;
  }
  const bool go = c.action & GTO;
  if (go && (!(before.action & GTO) || c.position != before.position)) {
    setGoal((COUNT_CLOSED - static_cast<float>(c.position)) * MM_PER_COUNT);
    startMove();
  } else if (go && motion_ == Motion::MOVING) {
    setGoal(goal_.mm);                 // speed and force may change on the way, after a stop they wait for the next move
  } else if (!go) {
    interrupt();
  }
}

void Gripper::moveTo(float mm, uint8_t speed, uint8_t force) {
  if (!ready() || hot_) return;
  commands_++;
  commsLost_ = stopped_ = false;
  watch_ = Source::LOCAL;
  const float count = clamp(COUNT_CLOSED - mm / MM_PER_COUNT, COUNT_OPEN, COUNT_CLOSED);
  command_ = Command{ACT | GTO, static_cast<uint8_t>(lroundf(count)), speed, force};
  setGoal(mm);
  startMove();
}

void Gripper::stop() {
  if (state_ == State::ACTIVATING || state_ == State::RELEASING) return command(Command{}, Source::LOCAL);
  if (!ready()) return;
  Command c = command_;
  c.action = static_cast<uint8_t>(c.action & ~GTO);
  command(c, Source::LOCAL);
  stopped_ = true;
}

void Gripper::activate() {
  command(Command{}, Source::LOCAL);
  sawClear_ = true;
  command(Command{ACT, 0, 0, 0}, Source::LOCAL);
}

void Gripper::reset() {
  axis_.setEnabled(false);
  state_ = State::RESET;
  motion_ = Motion::PARKED;
  contact_ = Contact::MOVING;
  fault_ = Fault::NONE;
  detail_ = Detail::NONE;
}

void Gripper::fail(Fault f, Detail d) {
  axis_.setEnabled(false);
  saveLast(d == Detail::SUPPLY);         // the board runs on for a moment when the 24 V go away
  state_ = State::FAULT;
  motion_ = Motion::PARKED;
  contact_ = Contact::MOVING;
  fault_ = f;
  detail_ = d;
}

Fault Gripper::fault() const {
  switch (state_) {
    case State::FAULT: return fault_ == Fault::HOT && !hot_ ? Fault::NOT_ACTIVE : fault_;    // it has cooled down
    case State::RELEASING: return Fault::RELEASING;
    case State::RELEASED: return Fault::RELEASED;
    case State::RESET: return command_.action & (ACT | GTO) ? Fault::NOT_ACTIVE : Fault::NONE;
    case State::ACTIVATING:
      if (command_.action & GTO) return Fault::WAIT_ACTIVATION;
      break;
    case State::READY: break;
  }
  if (hot_) return Fault::HOT;
  return commsLost_ ? Fault::NO_COMMS : Fault::NONE;
}

uint8_t Gripper::actionStatus() const {
  const uint8_t status = state_ == State::ACTIVATING ? 1 : (ready() ? 3 : 0);
  return static_cast<uint8_t>((state_ == State::RESET ? 0 : ACT) | (command_.action & GTO) | status << 4 |
                              static_cast<uint8_t>(contact()) << 6);
}

// ---- measured values ----

float Gripper::opening() const {
  if (homed_ || stopFound()) return geo::openingFromTravel(axis_.travel()) - padsExtra_;
  return bootKnown_ ? bootOpening_ : 0.0f;
}

uint8_t Gripper::positionCount() const {
  if (!positionKnown()) return 0;
  return static_cast<uint8_t>(lroundf(clamp(COUNT_CLOSED - opening() / MM_PER_COUNT, COUNT_OPEN, COUNT_CLOSED)));
}

float Gripper::openingSpeed() const { return axis_.velocity() * MM_PER_STEP * geo::gain(axis_.travel()); }

float Gripper::force() const {
  if (!axis_.enabled()) return holdingPart() ? heldForce_ : 0.0f;
  return motor_.forceAt(axis_.lead(), axis_.travel()) * settings_.real(S_FSCALE, 0.01f);
}

float Gripper::current() const { return axis_.enabled() ? motor_.currentAt(axis_.lead()) : 0.0f; }

// ---- every millisecond ----

void Gripper::tick(const Sensors& in, MotorCmd& out) {
  ms_++;
  if (!started_ && in.encoderOk) {
    axis_.encoder.setSign(settings_[S_ENCDIR] ? 1 : -1);
    axis_.start(in);
    started_ = true;
    const int off = abs(static_cast<int>(in.encoderRaw) - static_cast<int>(bootRaw_));
    if (off > 40 && off < 4056) bootKnown_ = false;       // the screw was turned while the power was off
  }
  axis_.measure(in);
  supervise(in);
  switch (state_) {
    case State::ACTIVATING:
      stepHoming();
      break;
    case State::RELEASING:
      if (homed_) stepMotion(); else stepHoming();
      break;
    case State::READY:
      stepMotion();
      break;
    default:
      break;
  }
  axis_.command(out);
  store();
}

Detail Gripper::magnetProblem() const {
  if (!(magnet_ & 0x20)) return Detail::MAGNET_MISSING;
  if (settings_[S_MAGNET] && (magnet_ & 0x10)) return Detail::MAGNET_WEAK;
  if (settings_[S_MAGNET] && (magnet_ & 0x08)) return Detail::MAGNET_STRONG;
  return Detail::NONE;
}

void Gripper::supervise(const Sensors& in) {
  const bool active = state_ == State::ACTIVATING || state_ == State::READY || state_ == State::RELEASING;
  if (ms_ == 1) supply_ = in.supply;
  lowPass(supply_, in.supply, 0.2f);
  magnet_ = in.encoderStatus;
  gain_ = in.encoderGain;

  lowMs_ = supply_ < settings_.real(S_LOWVOLT, 0.1f) ? min2(lowMs_ + 1, 1000) : 0;
  if (active && lowMs_ >= 5) fail(Fault::LOW_VOLTAGE, Detail::SUPPLY);
  if (axis_.missedReads() > 20) {
    homed_ = bootKnown_ = false;
    if (active) fail(Fault::INTERNAL, Detail::ENCODER_MISSING);
  }
  magnetMs_ = magnetProblem() != Detail::NONE ? min2(magnetMs_ + 1, 1000) : 0;
  if (active && magnetMs_ > 300) fail(Fault::INTERNAL, magnetProblem());

  heat_.tick(axis_.enabled(), motor_.amps, settings_.real(S_OHMS, 0.1f));
  const float trip = settings_.real(S_HOT);
  if (motorTemperature() < trip - COOL_DOWN) hot_ = false;
  if (!hot_ && motorTemperature() > trip) {
    hot_ = true;
    if (state_ == State::ACTIVATING) {
      fail(Fault::HOT, Detail::NONE);
    } else if (ready()) {
      interrupt();
      if (motion_ == Motion::HOLDING) park();
    }
  }

  if (watch_ != Source::LOCAL && !commsLost_ && settings_[S_TIMEOUT] && ms_ - lastMessage_ > settings_[S_TIMEOUT]) {
    commsLost_ = true;
    if (state_ == State::ACTIVATING || state_ == State::RELEASING) {
      fail(Fault::ACTIVATION, Detail::COMMS);
    } else if (ready()) {
      interrupt();
    }
  }
}

// ---- activation and automatic release ----

void Gripper::startHoming(Homing::Setup::Mode mode) {
  homed_ = bootKnown_ = bootHeld_ = false;
  closedOffset_ = padsExtra_ = 0.0f;
  if (lowMs_ > 0) return fail(Fault::LOW_VOLTAGE, Detail::SUPPLY);
  if (!started_ || axis_.missedReads() > 3) return fail(Fault::INTERNAL, Detail::ENCODER_MISSING);
  if (magnetProblem() != Detail::NONE) return fail(Fault::INTERNAL, magnetProblem());
  if (hot_ && mode == Homing::Setup::Mode::ACTIVATE) return fail(Fault::HOT, Detail::NONE);
  Homing::Setup s;
  s.mode = mode;
  s.speed = mode == Homing::Setup::Mode::ACTIVATE ? settings_.real(S_HSPEED) : RELEASE_SPEED;
  s.force = settings_.real(S_HFORCE, 0.1f) / settings_.real(S_FSCALE, 0.01f);
  s.closedMax = settings_.real(S_HMAX, 0.1f);
  s.firstDirection = storedDirection_ < 0 ? -1 : 1;
  state_ = mode == Homing::Setup::Mode::ACTIVATE ? State::ACTIVATING : State::RELEASING;
  motion_ = Motion::MOVING;
  contact_ = Contact::MOVING;
  axis_.encoder.setSign(settings_[S_ENCDIR] ? 1 : -1);
  homing_.start(axis_, motor_, s);
}

void Gripper::stepHoming() {
  if (homing_.tick(axis_, motor_)) return;
  if (homing_.error() != HomingError::NONE)
    return fail(Fault::ACTIVATION, static_cast<Detail>(static_cast<int>(Detail::HOMING) + static_cast<int>(homing_.error())));
  park();
  if (axis_.direction != storedDirection_) {
    storedDirection_ = static_cast<int8_t>(axis_.direction);
    toSave_ |= DIRECTION;
  }
  if (state_ == State::RELEASING) {
    state_ = State::RELEASED;
    return;
  }
  homed_ = true;
  press_ = 0;
  useClosed(homing_.result().closed);
  applySettings();
  state_ = State::READY;
  contact_ = Contact::ARRIVED;
  if (command_.action & GTO) {
    setGoal((COUNT_CLOSED - static_cast<float>(command_.position)) * MM_PER_COUNT);
    startMove();
  }
}

// The pads do not meet exactly at rack position 0. A small difference comes from the printed stop, the gear teeth
// and the links, so the rack position is corrected. A large one means other fingertips, they change the opening.
void Gripper::useClosed(float rack) {
  closedOffset_ = geo::openingFromTravel(rack);
  if (fabsf(rack) < PRINT_ERROR) {
    axis_.shiftTravel(-rack);
  } else {
    padsExtra_ = closedOffset_;
  }
}

void Gripper::startRelease() {
  const bool open = command_.action & ARD;
  if (!homed_) return startHoming(open ? Homing::Setup::Mode::OPEN_ONLY : Homing::Setup::Mode::CLOSE_ONLY);
  setGoal(open ? STROKE : 0.0f);
  goal_.speed = RELEASE_SPEED;
  goal_.force = open ? maxForce_ : min2(RELEASE_FORCE, maxForce_);
  startMove();
  state_ = State::RELEASING;
}

// ---- moves ----

float Gripper::rackSpeed(float openingSpeed) const { return openingSpeed / geo::gain(axis_.travel()) / MM_PER_STEP; }

// Rack position for an opening. Half a position count from closed means closed, a little beyond the first touch.
float Gripper::targetTravel(float mm) const {
  if (mm < 0.5f * MM_PER_COUNT) return max2(geo::travelFromOpening(padsExtra_) - SQUEEZE, CLOSED_END);
  return min2(geo::travelFromOpening(mm + padsExtra_), RACK_TRAVEL);
}

// Speed and force come from the command.
void Gripper::setGoal(float mm) {
  const float force = forceOf(command_.force);
  goal_.mm = clamp(mm, 0.0f, STROKE);
  goal_.otherForce = force < goal_.force || force > goal_.force;
  goal_.force = force;
  goal_.speed = speedOf(command_.speed);
  goal_.regrip = command_.force > 0;
  if (settings_[S_IMPACT])
    goal_.speed = min2(goal_.speed, max2(100.0f * goal_.force / settings_.real(S_IMPACT), settings_.real(S_VMIN)));
}

void Gripper::startMove() {
  const float target = targetTravel(goal_.mm) / MM_PER_STEP, rotor = axis_.rotor(), speed = rackSpeed(goal_.speed);
  const float acceleration = settings_.real(S_ACCEL) / geo::gain(axis_.travel()) / MM_PER_STEP;
  const bool closing = target < rotor, moving = motion_ == Motion::MOVING;
  const bool deeper = holdingPart() && closing == (contact_ == Contact::CLOSING) && fabsf(target - rotor) > REGRIP_STEPS;

  // Some masters send targets in a stream. Another one on the same way must not make the gripper forget the contact.
  if (moving && closing == closing_) {
    axis_.retarget(target, speed, acceleration);
    updateLimits();
    return;
  }
  // The motor still presses on the part, and the new target lies behind it: nothing changes.
  if (motion_ == Motion::HOLDING && deeper && !goal_.otherForce) {
    axis_.retarget(target, speed, acceleration);
    since_ = ms_;
    return;
  }

  // Letting go needs more torque than the small force that may be set for this move. A soft part goes on pushing
  // until the fingers are back where they first touched it. Fingers on their way press on nothing, their lead comes
  // from friction and ringing.
  const int way = closing ? -1 : 1;
  const float load = static_cast<float>(-way) * (axis_.enabled() ? axis_.meanLead() : heldLead_);
  const bool stuck = !moving || (axis_.touching() && fabsf(axis_.velocity()) < STUCK_SPEED);
  if (press_ == 0 && stuck && load > axis_.needed + 0.05f) {
    press_ = -way;
    touchAt_ = axis_.touchedAt();
  }
  release_ = press_ == -way ? LET_GO + 1.5f * fabsf(rotor - touchAt_) : 0.0f;
  closing_ = closing;
  axis_.setEnabled(true);
  startAt_ = axis_.rotor();
  contact_ = Contact::MOVING;
  motion_ = Motion::MOVING;
  since_ = ms_;
  pushMs_ = 0;
  axis_.moveTo(target, speed, acceleration, release_);
  updateLimits();
}

// Full steps since the start of this move.
float Gripper::moved() const { return fabsf(axis_.rotor() - startAt_); }

void Gripper::updateLimits() {
  const float s = axis_.travel();
  float lead = motor_.leadForForce(min2(goal_.force / settings_.real(S_FSCALE, 0.01f), geo::padForce(MAX_THRUST, s)), s);
  lead = moved() < release_ ? Axis::MAX_LEAD : clamp(lead, axis_.needed, Axis::MAX_LEAD);
  // A part that is held already gets no more than the set force. Otherwise every new press would add a little.
  axis_.setLimits(lead, lead, press_ == (closing_ ? -1 : 1) && fabsf(axis_.rotor() - contactAt_) < REGRIP_STEPS);
  axis_.setSpeed(rackSpeed(goal_.speed));
}

// Stops a motion. A new go request is needed to start again. A part that is held stays held.
void Gripper::interrupt() {
  if (motion_ == Motion::CHECKING) park();
  if (motion_ != Motion::MOVING) return;
  command_.action = static_cast<uint8_t>(command_.action & ~GTO);
  axis_.halt();
}

void Gripper::hold(Contact c, bool pressing) {
  const int way = closing_ ? -1 : 1;
  const float touched = axis_.touchedAt();
  if (pressing) {
    // Pressed again on the same part: it begins where it was touched the first time.
    if (press_ != way || fabsf(touched - contactAt_) > LET_GO) touchAt_ = touched;
    press_ = way;
  } else if (moved() > LET_GO) {
    press_ = 0;
  }
  contact_ = c;
  contactAt_ = axis_.rotor();
  motion_ = Motion::HOLDING;
  since_ = ms_;
  if (holdingPart()) count_.grips++;
  else axis_.freeze();
}

void Gripper::park() {
  heldForce_ = force();
  heldLead_ = axis_.meanLead();
  axis_.setEnabled(false);
  motion_ = Motion::PARKED;
  since_ = ms_;
  saveLast(false);
}

// The fingers went further than the part allowed before, so it moved or it is gone.
bool Gripper::movedOn() const {
  const float way = axis_.rotor() - contactAt_;
  return (contact_ == Contact::CLOSING ? -way : way) > REGRIP_STEPS;
}

// The part moved or is gone: go on closing, or just stop and say so if re-grip is off.
void Gripper::follow() {
  if (goal_.regrip) {
    count_.regrips++;
    contact_ = Contact::MOVING;
    motion_ = Motion::MOVING;
    pushMs_ = 0;
  } else {
    hold(Contact::ARRIVED, false);
  }
}

void Gripper::stepMotion() {
  const uint32_t t = ms_ - since_;
  if (motion_ != Motion::PARKED && (ms_ & 7) == 0) updateLimits();
  if (axis_.slips() >= 4) return fail(Fault::BLOCKED, Detail::LOST_STEPS);

  switch (motion_) {
    case Motion::MOVING: {
      if (release_ > 0.0f && moved() >= release_) {
        release_ = 0.0f;
        press_ = 0;                      // free
      }
      pushMs_ = axis_.pushing() || axis_.creeping() ? pushMs_ + 1 : max2(pushMs_ - 1, 0);
      const bool stopped = (axis_.pushing() && axis_.still()) || pushMs_ > PUSH_MAX_MS;
      if (!axis_.arrived() && !stopped) break;
      if (stopped && moved() < min2(release_, LET_GO)) {
        if (t > 600) fail(Fault::BLOCKED, Detail::NO_RELEASE);
        break;
      }
      const bool closing = axis_.target() < axis_.rotor();
      const bool part = stopped && (command_.action & GTO) && !(closing && opening() < settings_.real(S_EMPTY, 0.01f));
      // The target may lie just inside a part. The fingers arrive, but they press on it.
      hold(!part ? Contact::ARRIVED : (closing ? Contact::CLOSING : Contact::OPENING), stopped || axis_.touched());
      if (state_ == State::RELEASING) {
        park();
        state_ = State::RELEASED;
      }
      break;
    }

    case Motion::HOLDING:
      contactAt_ += clamp(axis_.rotor() - contactAt_, -GIVE_WAY, GIVE_WAY);
      if (holdingPart() && going() && movedOn()) {
        follow();
      } else if (t >= settings_[S_HOLD] && !keepOn_) {
        park();
      }
      break;

    case Motion::PARKED:
      // The screw holds without current, so a lost part cannot be seen. Press again for a moment now and then.
      if (holdingPart() && going() && !commsLost_ && !hot_ && settings_[S_CHECK] && t >= settings_[S_CHECK]) {
        axis_.setEnabled(true);
        axis_.moveTo(targetTravel(goal_.mm) / MM_PER_STEP, rackSpeed(goal_.speed),
                     settings_.real(S_ACCEL) / geo::gain(axis_.travel()) / MM_PER_STEP);
        motion_ = Motion::CHECKING;
        since_ = ms_;
        updateLimits();
      }
      break;

    case Motion::CHECKING:
      if (movedOn()) {
        follow();
      } else if ((axis_.pushing() && axis_.still()) || t > 300) {
        contactAt_ = axis_.rotor();
        park();
      }
      break;
  }
}

// ---- memory ----

void Gripper::saveLast(bool now) {
  if (!homed_) return;
  if (!now && !(toSave_ & LAST) && ms_ - savedAt_ < SAVE_EVERY && savedAt_ != 0) return;
  savedAt_ = ms_;
  last_.opening = static_cast<int16_t>(lroundf(opening() * 100.0f));
  last_.raw = static_cast<uint16_t>(axis_.encoder.raw() | 0x4000 | (holdingPart() ? 0x8000 : 0));
  last_.warmth = static_cast<uint8_t>(clamp(heat_.rise(), 0.0f, 255.0f));
  last_.crc = crc16(reinterpret_cast<uint8_t*>(&last_), sizeof last_ - 2);
  toSave_ |= LAST;
  hurry_ = now;
}

// A flash write stops the processor for some ms, and with it the step pulses and the end of a reply on the bus. So it
// waits until the driver has been off for a cycle and the bus is quiet. When the 24 V go away there is no time to ask.
void Gripper::store() {
  const bool off = !axis_.enabled();
  if (toSave_ != 0 && off && wasOff_ && (hurry_ || storage_.ready())) {
    if (toSave_ & LAST) storage_.save("last", &last_, sizeof last_);
    if (toSave_ & DIRECTION) storage_.save("direction", &storedDirection_, 1);
    if (toSave_ & SETTINGS_LIST) settings_.save(storage_);
    toSave_ = 0;
    hurry_ = false;
  }
  wasOff_ = off;
}

}  // namespace cg
