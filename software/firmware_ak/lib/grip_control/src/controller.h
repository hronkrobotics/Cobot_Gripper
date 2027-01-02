// The motion and force controller, the same for the rail gripper and the link gripper. Call tick() every millisecond.
//
// It thinks in opening (mm between the pads), finger speed (mm/s of ONE finger) and pad force (N on EACH finger), and plans its
// moves in motor angle, because the cam of the link gripper ends flat: there the motor turns and the fingers stand still.
// Everything that differs between the grippers is in struct Gripper. Pad force is calculated from motor current: there is
// no force sensor. Nothing here is a safety function.
//
// The motor closes the fast loop itself (MIT mode): torque = kp (position - actual) + kd (speed - actual) + torque.
//   moving    kp and kd follow a planned move, torque carries friction, springs and acceleration
//   gripping  kp = 0. Torque makes the pad force, kd only damps
//   resting   no torque at all, on the parking place or closed on nothing
#pragma once
#include <cstdint>

#include "ak45_can.h"
#include "gearing.h"
#include "heat.h"
#include "supply.h"

namespace grip {

struct Limit {                      // N m that the motor may give at this opening. One finger alone may have to carry it
  float opening, close, open;
};

struct Hold {                       // N that one finger may hold for hours at this opening: heat of the motor, and plastic that creeps
  float opening, force;
};

struct Gripper {                    // the mechanics, written by tools/make_grippers.py
  const char* name;
  Gearing gearing;
  const Limit* limits;
  int limitCount;
  const Hold* holds;
  int holdCount;
  float stopClosed, stopOpen;       // rad, where the rubber stops are touched
  float parkFrom, parkAt, parkTo;   // rad, here the hand stays fully open without power. All 0 = there is no such place
  float gripMost;                   // N on each finger
  float nearClosed, nearOpen;       // mm of opening, rad: from here on slowly towards the stops. At full speed a stop could break
  float nearRate, homeRate;         // rad/s, the most in these last bits, and while homing does not know the place
  float inertia;                    // kg m2 at the motor output: rotor x ratio^2
  float fingerMass;                 // kg that moves with one finger
  float friction;                   // N m at the motor output. Homing measures it
  float homePush;                   // N m that homing may push against a stop
  float heatForEver, heatWarm, heatTime;                // N m, N m, s: see heat.h
  float direction;                  // 1 if the hand opens while the turning face of the motor turns clockwise, as you look at it, else -1
  float meetAt;                     // mm of opening where the pads of the drawing touch each other: 0 with two fingers, 2.6 where three round tips meet
  float topRate;                    // rad/s, the most that a move asks for
  float waitEmpty;                  // mm: the widest place where homing leaves the empty hand. Not for a hand that parks
  float fingerStiffness;            // N/mm of one finger with its pad, estimate
  float peakPerSpeed;               // N per mm/s: contact peak on a hard part, from the simulation
  float lossPerTorque2 = 2.18f;     // W per (N m)^2, hot winding and driver: 1.236 / 0.95 / (10 x 0.9 x 0.0858)^2
  constexpr bool parks() const { return parkTo > 0.0f; }
  Limit limit(float opening) const;
  float holdForce(float opening) const;
};

struct Tuning {
  float bandwidth = 100.0f;         // rad/s of the position loop. Sets kp and kd from the inertia
  float pressDamping = 1.3f;        // 1 = critical damping of motor on finger spring
  float observer = 250.0f;          // rad/s, how fast the contact force estimate follows
  float latency = 0.003f;           // s from measuring to acting, both CAN messages and the waiting in between
  float contactForce = 4.0f;        // N on top of the friction margin that counts as contact
  int contactMs = 2;
  float moveForce = 15.0f;          // N that the fingers may push before contact is noticed
  float peakPerSpeed = 0.0f;        // N per mm/s: contact peak on a hard part. 0 = what Gripper says, another number is for experiments
  float minSpeed = 10.0f, maxSpeed = 125.0f;            // mm/s of one finger
  float minForce = 5.0f, maxForce = 100.0f;             // N on each finger
  float acceleration = 1250.0f;     // mm/s2 of one finger
  float slowZone = 6.0f;            // mm of opening before the expected width where the slow part starts
  float ramp = 400.0f;              // N/s
  float emptyWidth = 1.0f;          // mm: a stop below this is an empty grip
  float lostWay = 1.5f;             // mm the fingers may close further before the part counts as lost
  float pastClosed = 5.0f;          // mm: pads that meet more than this from 0 mean a wrong type, a part in between, or a slipped drive
  float homeSpeed = 20.0f;          // mm/s of one finger, once homing knows the place
  float hotEnd = 80.0f, hotFault = 85.0f, hotOver = 65.0f;      // C of the driver: weakest grip, no more closing, closing again
  int longHold = 30 * 60000;                                   // ms of a grip stronger than Gripper::holds until it warns. Assumed, the drawing says hours
  float heatWarn = 0.85f, heatFade = 0.90f;                     // part of the heat account: warning, and from here on the force fades
  float fadeSpeed = 0.2f;           // N m/s, a grip never gets weaker faster than this because of heat
  float lowVoltage = 18.0f;
  int hostTimeout = 1250;           // ms, 0 = never
  int softStart = 300;              // ms from no torque to full torque after activation
  SupplyLimits supply;
};

struct Trial {                      // found by trial(): how far the hand turned, and the most torque each way
  float turn = 0.0f, drawn = 0.0f, closing = 0.0f, opening = 0.0f;                    // rad, rad, N m, N m
  int count = 0;                    // goes up with every finished trial
};

// Found by silence(): what the motor did while the board sent nothing. GOES_ON and STOPPED: seen in a trial, without springs nothing tells
// a motor that holds from one that lets go. STANDS and LETS_GO: seen with springs, there one that goes on with its last command stands too.
enum class Alone : uint8_t { NOT_HEARD, GOES_ON, STOPPED, STANDS, LETS_GO };
struct Silence {
  Alone motor = Alone::NOT_HEARD;
  int ms = 0, after = 0;            // how long the board was silent, 0 = it was canceled. After how many ms the motor changed what it did
  float way = 0.0f;                 // in that time: deg of the motor in a trial, else mm of one finger
  int count = 0;                    // goes up with every finished test
};

struct Calibration {                // found by home(), kept by the application over power off
  bool valid = false;
  float zero = 0.0f;                // rad, motor angle where the table starts
  float padsMeet = 0.0f;            // mm, opening by the table where the real pads touch
  float friction = 0.0f;            // N m
  float springScale = 1.0f;
  float positionScale = 1.0f;       // real range of the position in the MIT frame / 12.56 rad
};

struct Sense {                      // what the board knows in this tick
  uint32_t now = 0;                 // ms, may overflow
  bool fresh = false;               // a new status frame arrived
  bool silent = true;               // the watchdog of the link says no status frames
  bool rebooted = false;            // the motor started again
  float angle = 0.0f, speed = 0.0f, torque = 0.0f;      // motor output: rad, rad/s, N m
  float boardCelsius = 25.0f;
  uint8_t motorFault = 0;
  float volts = -1.0f;              // 24 V of the robot, below 0 = not measured
  float brakeAmps = 0.0f;           // current through the brake transistor
};

struct Output {
  bool send = false;                // false = stay silent. The motor then gets no command at all
  ak::Mit command;
};

enum class State : uint8_t { OFF, STARTING, READY, HOMING, RELEASING, RELEASED, FAULT };
enum class Motion : uint8_t { STANDING, MOVING, PRESSING, GRIPPING };
enum class Contact : uint8_t { MOVING = 0, OPENING = 1, CLOSING = 2, ARRIVED = 3 };       // as gOBJ in the register map
enum class Fault : uint8_t {                                                             // as gFLT in the register map
  NONE = 0, WAIT = 5, NOT_ACTIVE = 7, HOT = 8, NO_HOST = 9, LOW_VOLTAGE = 10, RELEASING = 11, INTERNAL = 12, ACTIVATION = 13,
  OVERLOAD = 14, RELEASED = 15
};
enum class Detail : uint8_t {
  NONE = 0, MOTOR_SILENT, MOTOR_RESTARTED, MOTOR_FAULT, ANGLE, NOT_HOMED, NO_OPEN_STOP, PADS_NOT_FOUND, TOO_LONG, SUPPLY, BOARD_HOT, TABLE,
  SLOW_FEEDBACK, POSITION_RANGE, WRONG_TYPE, BRAKE_ON, NO_DIRECTION, WRONG_WAY,
  MOTOR_WINDING_HOT = 21, MOTOR_OVER_CURRENT, MOTOR_OVER_VOLTAGE, MOTOR_UNDER_VOLTAGE, MOTOR_ENCODER, MOTOR_BOARD_HOT, MOTOR_STALL  // 20 + ak::Fault
};
enum class StopReason : uint8_t { NONE = 0, TARGET, PART, BLOCKED_OPENING, CLOSED_EMPTY, STOPPED, PART_LOST, ROBOT_SILENT, FAULT, TOO_HOT };

struct Goal {
  float opening = 0.0f;             // mm. 0 or less = close until something stops the fingers
  float speed = 50.0f;              // mm/s of one finger
  float force = 20.0f;              // N on each finger
  float expected = -1.0f;           // mm, width of the part if somebody knows it, else below 0
  bool regrip = true;               // close again if the part gets lost
};

class Controller {
 public:
  Controller(const Gripper& gripper, const Tuning& tuning) : t_(tuning) { take(gripper); }
  void setLimits(int hostTimeout, const SupplyLimits& supply);            // settings that may change while it runs
  // What a clockwise turn of the motor face does to the angle that this motor reports: 1 = it grows, -1 = it falls, 0 = nobody knows, then
  // nothing starts. Only while the hand is off. Another one than before ends the homing.
  void setClockwise(int counts);
  int clockwise() const { return clockwise_; }
  float sign() const { return sign_; }                                    // 1 if the hand opens while the angle of the motor grows, else -1
  bool load(const Calibration& c);        // false = broken: home again
  bool load(const Gripper& gripper, const Calibration& c) { take(gripper); return load(c); }              // before the first activation
  const Gripper& gripper() const { return *g_; }
  const Calibration& calibration() const { return cal_; }
  bool takeSave() { const bool s = save_; save_ = false; return s; }      // the calibration is new, store it

  void homingNotStored();           // the flash did not take it: a homing that is gone after power off is no homing

  // Commands. Only these start a motion.
  bool activate();                  // needs a calibration and a motor that talks. Does not move the fingers
  bool home();                      // closes gently, opens to the stop, closes until the pads meet, opens again
  bool home(const Gripper& gripper);                  // the same, and from now on it is this gripper
  // First run of a new hand, WITHOUT springs: once to each end with at most Gripper::homePush, then off. Learns nothing for later.
  bool trial(const Gripper& gripper);
  const Trial& trialResult() const { return trialResult_; }
  // A test: sends nothing for so many ms and looks what the motor does then. Afterwards the same as after a broken CAN cable. Only while a
  // trial opens the hand, or while it closes with SILENT_SPEED and SILENT_FORCE or less. stop(), release(), reset() and a new goal end it.
  static constexpr float SILENT_SPEED = 50.0f, SILENT_FORCE = 30.0f;     // mm/s of one finger, N
  bool silence(int ms);
  const Silence& silenceResult() const { return silence_; }
  Detail homingProblem(const Gripper& gripper) const;                     // what home() would fail with at once, NONE = nothing
  bool canHome() const { return (state_ == State::OFF || state_ == State::READY) && !holding() && !hot_; }
  bool goTo(const Goal& goal);      // also while moving or gripping, as often as you like
  void stop();                      // brakes and stands. A grip stays a grip
  bool release(bool open);          // slow, then needs a new activation
  void reset();                     // rACT = 0. The motor only damps, springs may close the fingers slowly
  bool brake();                     // while it is off: makes the motor damp also if nobody has activated it since power on
  void hostAlive() { hostAt_ = ms_; watchHost_ = true; hostLost_ = false; }      // call for every message of the robot
  void hostIgnore() { watchHost_ = hostLost_ = false; }                   // a person gives the commands: nobody has to keep talking

  Output tick(const Sense& in);

  State state() const { return state_; }
  Motion motion() const { return motion_; }
  StopReason stopReason() const { return reason_; }
  Contact contact() const { return state_ == State::READY ? contact_ : Contact::MOVING; }
  Fault fault() const;
  Detail detail() const { return detail_; }
  bool located() const { return placed_ && cal_.valid && !silent_; }       // else opening() means nothing
  bool parked() const { return located() && resting_ && g_->parks() && angle_ > g_->parkFrom - PARK_PLAY; }     // open, and stays so without power
  float opening() const { return opening_ - cal_.padsMeet; }              // mm between the real pads
  float speed() const { return -closing_ * slope_ * 0.5f; }               // mm/s of one finger, opening = plus
  float force() const;                                                    // N on each finger, calculated
  float outsideForce() const { return forceOf(outside_); }                // N, what the observer sees
  float possibleForce() const;                                            // N on each finger that this opening and the heat allow now
  float waitOpening() const;                                              // mm: standing open up to here never gets too warm
  float heatUsed() const { return heat_.used(boardCelsius_); }            // 1 = as warm as the motor may get
  bool heldLong() const { return heldLong_; }                             // warning: the plastic creeps, this grip is too strong for hours
  bool warm() const { return warm_; }                                     // warning: a strong grip gets weaker soon
  float forceSetting() const { return goal_.force; }
  bool holding() const { return contact_ == Contact::CLOSING && (motion_ == Motion::GRIPPING || motion_ == Motion::PRESSING); }
  bool partLost() const { return lost_; }
  bool limited() const { return limited_; }                               // less force than asked: opening, supply or heat allow no more
  float torqueAsked() const { return asked_; }                            // N m, opening = plus
  bool hot() const { return hot_; }
  float messageGap() const { return gap_; }                               // ms between two status frames of the motor
  uint32_t regrips() const { return regrips_; }
  const Supply& supply() const { return supply_; }
  float kp() const { return inertia() * bandwidth() * bandwidth(); }
  float kd() const { return 2.0f * inertia() * bandwidth(); }
  float bandwidth() const;
  float pressKd() const;
  float touchSpeed(float force) const;                                    // mm/s of one finger that is gentle enough for this force

 private:
  static constexpr float PARK_PLAY = 0.035f;                              // rad, 2 deg. That near to the flat place friction holds it too
  enum class Step : uint8_t { SHUT, OPEN_STOP, CLOSE, BACK, REST };       // of the homing. In the first two nobody knows the place
  enum class Mute : uint8_t { NO, WAITS, SILENT, LISTENS };               // of silence(): for an even motion, then silent, then for news from the motor
  struct Mean {
    float sum = 0.0f;
    int n = 0;
    void add(float x) { sum += x; n++; }
    float value() const { return n > 0 ? sum / static_cast<float>(n) : 0.0f; }
  };

  const Gripper* g_ = nullptr;
  int clockwise_ = 0;
  float sign_ = 1.0f;
  Tuning t_;
  Supply supply_;
  Heat heat_;
  Calibration cal_;
  Goal goal_;
  State state_ = State::OFF;
  Motion motion_ = Motion::STANDING;
  Contact contact_ = Contact::MOVING;
  Fault fault_ = Fault::NONE;
  Detail detail_ = Detail::NONE;
  StopReason reason_ = StopReason::NONE;
  Step step_ = Step::SHUT;
  Mean meanOpen_, meanClose_, meanSpring_;
  uint32_t ms_ = 0, bootAt_ = 0, freshAt_ = 0, hostAt_ = 0, stateAt_ = 0, silentAt_ = 0, regrips_ = 0;
  float steepest_ = 1.0f, strongestPull_ = 0.0f, strongest_ = 0.0f;       // of this gripper: mm/rad, N m of the springs, N m of the motor
  // measured, all for the closed table: angle_ and opening_ grow when the fingers open, closing_ and push_ grow when they close
  float raw_ = 0.0f, angle_ = 0.0f, opening_ = 0.0f, closing_ = 0.0f, push_ = 0.0f, slope_ = 1.0f, turns_ = 0.0f;
  float grade_ = 1.0f;                                                    // slope_, but never near 0: turns mm/s into rad/s
  float inertia_ = 0.0f, drawnSpring_ = 0.0f;                             // kg m2 and N m at this place. Springs as in the drawing
  float calm_ = 0.0f;                                                     // rad/s, closing_ over 40 ms: judges standstill in spite of noise
  float fastest_ = 0.0f;                                                  // rad/s, highest speed of the last ms, fading
  float observer_ = 0.0f, outside_ = 0.0f;                                // N m that resists closing
  float pull_ = 0.0f;                                                     // N m, springs as felt while nobody knows the place
  float target_ = 0.0f, slowFrom_ = 0.0f, nearFrom_ = 0.0f;               // rad, where the move ends, where its slow part starts, and the bit before the closed stop
  float planAt_ = 0.0f, planSpeed_ = 0.0f, planAcc_ = 0.0f;               // rad, rad/s, rad/s2, opening = plus
  float hold_ = 1.0f, ease_ = 0.0f;                                       // standing: 0 = let go, and how much friction helps
  float strong_ = 0.0f;                                                   // N m that heat allows for a grip
  float forceNow_ = 0.0f, forceSign_ = 1.0f, contactAt_ = 0.0f, gripAt_ = 0.0f, soft_ = 0.0f, standAt_ = 0.0f, shutAt_ = 0.0f;
  float torqueSeen_ = 0.0f, boardCelsius_ = 25.0f, hit_ = 0.0f, asked_ = 0.0f, gap_ = 2.0f, bias_ = 0.0f;
  bool heldLong_ = false, trial_ = false;
  Trial trialResult_;
  Mute mute_ = Mute::NO;
  Silence silence_;
  uint32_t muteAt_ = 0;
  float muteFrom_ = 0.0f, muteRate_ = 0.0f;                               // rad and rad/s when the silence began
  int heldMs_ = 0;                                                       // with more force than Gripper::holds
  int contactMs_ = 0, stallMs_ = 0, stillMs_ = 0, lowMs_ = 0, movedMs_ = 0, doneMs_ = 0, wrongMs_ = 0, brake_ = 0, parkTries_ = 0;
  bool known_ = false, lost_ = false, limited_ = false, hot_ = false, warm_ = false, save_ = false, silent_ = true;
  bool booted_ = false;                                                   // the first tick is over
  bool awake_ = false;                                                    // the motor gets commands
  bool quiets_ = false;                                                   // it started again: only braked until quietAt_, then no commands
  uint32_t quietAt_ = 0;
  bool placed_ = false;                                                   // we know where the fingers are
  bool blind_ = true;                                                     // nobody knows the place: no springs from the table, smallest limits
  bool letGo_ = false, resting_ = false;                                  // standing without torque: wanted, and reached
  bool started_ = false;                                                  // homing: the fingers have begun to open
  bool wrongWay_ = false;                                                 // the last homing found a wrong sign
  bool watchHost_ = false, hostLost_ = false, refused_ = false, relax_ = false, ranging_ = false;

  void take(const Gripper& gripper);
  void locate(float angle);                                               // sets all that depends on the place
  void blind(bool on);
  float inertia() const { return inertia_; }
  float springTorque() const { return cal_.springScale * drawnSpring_; }
  float friction() const { return cal_.valid || cal_.friction > 0.0f ? cal_.friction : g_->friction; }
  float forceOf(float torque) const;                                      // N on each finger. On the flat end only an estimate
  Limit limitNow() const;
  float emptyUpTo() const { return g_->meetAt + t_.emptyWidth; }           // mm of opening. Less than this is an empty grip
  bool full(float opening) const { return opening > g_->gearing.maxOpening() - 0.3f; }
  bool motorStarts() const;                                               // not heard yet, and the power has just come
  float contactTorque() const;
  float pressTorque(float force) const;
  float guess() const;
  void read(const Sense& in);
  void observe();
  void supervise(const Sense& in);
  void watchBrake(const Sense& in);
  void warmUp();
  void fail(Fault f, Detail d);
  void enter(State s);
  float lowestAngle() const;                                              // empty and without power: springs press the pads together
  bool onClosedStop(float angle) const { return angle < g_->stopClosed + 0.004f; }
  void aim();
  void startMove();
  void stand(Contact c, StopReason why);
  void rest();
  void startPress(Contact c);
  void plan(float speed);
  bool muted();
  void cancelSilence();
  void endSilence(int ms);
  void stepReady();
  void stepHoming();
  void homeTo(Step step, float opening);
  void homed();
  void stepBlind();
  float homeRate() const { return g_->homeRate; }                         // rad/s
  float startPull() const;                                                // N m
  float nearStop(float way) const;
  float rangeKp() const;
  ak::Mit moveCommand();
  ak::Mit pressCommand();
  ak::Mit homeCommand();
  ak::Mit dampCommand();
  Output finish(ak::Mit c, float low, float high);
};

}  // namespace grip
