// The gripper: commands in, motion out. Call tick() every millisecond.
//
// States: RESET -> ACTIVATING -> READY, plus the automatic release and faults, as on common two-finger grippers with Modbus RTU.
// The motor is only on while the fingers move and for a short time after. The self-locking screw keeps the grip.
#pragma once
#include "axis.h"
#include "hardware.h"
#include "homing.h"
#include "motor.h"
#include "settings.h"

namespace cg {

// Bits of the action byte, same places in command and status.
constexpr uint8_t ACT = 0x01, GTO = 0x08, ATR = 0x10, ARD = 0x20;

enum class State : uint8_t { RESET, ACTIVATING, READY, RELEASING, RELEASED, FAULT };
enum class Motion : uint8_t { PARKED, MOVING, HOLDING, CHECKING };      // PARKED = motor off
enum class Contact : uint8_t { MOVING = 0, OPENING = 1, CLOSING = 2, ARRIVED = 3 };   // gOBJ

enum class Fault : uint8_t {
  NONE = 0, WAIT_ACTIVATION = 5, NOT_ACTIVE = 7, HOT = 8, NO_COMMS = 9, LOW_VOLTAGE = 10, RELEASING = 11,
  INTERNAL = 12, ACTIVATION = 13, BLOCKED = 14, RELEASED = 15
};

// Why a fault happened. Register 3005 and the status command show it.
enum class Detail : uint8_t {
  NONE = 0, ENCODER_MISSING = 1, MAGNET_MISSING = 2, MAGNET_WEAK = 3, MAGNET_STRONG = 4, SUPPLY = 5, COMMS = 6,
  LOST_STEPS = 7, NO_RELEASE = 8, DRIVER_UART = 9, HOMING = 10     // HOMING + HomingError
};
const char* detailText(Detail d);
const char* faultText(Fault f);

struct Command {
  uint8_t action = 0, position = 0, speed = 0, force = 0;
  bool operator==(const Command& c) const {
    return action == c.action && position == c.position && speed == c.speed && force == c.force;
  }
};
// The parts of a command that a master has written, one bit for each register.
constexpr uint8_t HAS_ACTION = 1, HAS_POSITION = 2, HAS_SPEED = 4, HAS_ALL = 7;
// Who gives a command: a person (text command or button), or a Modbus master on one of the two ports. After a command
// from a master the gripper watches that port and stops when it goes silent.
enum class Source : uint8_t { LOCAL, BUS, USB };

constexpr float COUNT_OPEN = 3.0f, COUNT_CLOSED = 230.0f;   // position byte at both ends of the stroke

struct Counters {
  uint32_t grips = 0, regrips = 0;        // since power on
};

class Gripper {
 public:
  Gripper(Settings& settings, Storage& storage) : settings_(settings), storage_(storage) {}
  void begin();                                         // loads settings and memory, never moves
  void tick(const Sensors& in, MotorCmd& out);

  // ---- commands ----
  void command(const Command& c, Source from, uint8_t written = HAS_ALL);
  void heard(Source from) { if (from == watch_) lastMessage_ = ms_; }   // a good Modbus request came in
  void moveTo(float mm, uint8_t speed, uint8_t force);  // finer than the position byte, used by USB text and bench
  void stop();
  void activate();                                      // clear and activate in one go, for USB text and button
  void applySettings();                                 // after a change of settings
  void saveSettings() { toSave_ |= SETTINGS_LIST; }     // done as soon as the motor is off
  void driverFailed() { fail(Fault::INTERNAL, Detail::DRIVER_UART); }
  void keepOn(bool on) { keepOn_ = on; }                // the motor stays on after a stop, for the heat test

  // ---- state ----
  State state() const { return state_; }
  Motion motion() const { return motion_; }
  Contact contact() const { return going() ? contact_ : Contact::MOVING; }
  Fault fault() const;
  Detail detail() const { return detail_; }
  const Command& lastCommand() const { return command_; }
  uint32_t commandCount() const { return commands_; }   // so that others see when somebody else took over
  bool ready() const { return state_ == State::READY; }
  bool going() const { return ready() && (command_.action & GTO); }
  bool moving() const { return state_ == State::ACTIVATING || state_ == State::RELEASING || motion_ == Motion::MOVING; }
  bool holdingPart() const { return ready() && (contact_ == Contact::CLOSING || contact_ == Contact::OPENING); }
  bool lost() const { return commsLost_; }
  bool hot() const { return hot_; }
  bool savePending() const { return toSave_ != 0; }
  uint8_t actionStatus() const;                         // status byte 0
  uint8_t positionCount() const;                        // gPO
  float opening() const;                                // mm
  float openingSpeed() const;                           // mm/s
  float targetOpening() const { return goal_.mm; }
  float forceSetting() const { return goal_.force; }    // N
  float force() const;                                  // N on each pad, estimated from the lead, 0 with the motor off
  float current() const;                                // A, part of the phase current that makes torque
  float maxForce() const { return maxForce_; }
  float supply() const { return supply_; }
  float motorTemperature() const { return settings_.real(S_AMBIENT) + heat_.rise(); }
  uint8_t magnetGain() const { return gain_; }
  uint8_t magnetStatus() const { return magnet_; }
  uint32_t milliseconds() const { return ms_; }
  const Axis& axis() const { return axis_; }
  const Homing& homing() const { return homing_; }
  const Counters& counters() const { return count_; }
  float heldLead() const { return heldLead_; }          // when the motor was switched off
  float closedOffset() const { return closedOffset_; }  // opening of standard fingers where the fitted pads meet
  bool homed() const { return homed_; }
  // What the gripper did when the power went off. For display only, it never leads to a motion.
  bool heldAtPowerOff() const { return bootHeld_; }
  bool positionKnown() const { return homed_ || bootKnown_ || stopFound(); }

  float speedOf(uint8_t setting) const;                 // mm/s
  float forceOf(uint8_t setting) const;                 // N

 private:
  struct Goal {
    float mm = 0.0f, speed = 0.0f, force = 0.0f;
    bool regrip = false, otherForce = false;      // not the force of the goal before
  };
  struct Last {                 // written at power loss and now and then, only used for display and motor temperature
    int16_t opening = 0;        // 0.01 mm
    uint16_t raw = 0;           // encoder angle, bit 15: a part was held, bit 14: position is known
    uint8_t warmth = 0;         // K, motor above the air
    uint8_t spare = 0;
    uint16_t crc = 0;
  };
  enum Save : uint8_t { SETTINGS_LIST = 1, DIRECTION = 2, LAST = 4 };

  Settings& settings_;
  Storage& storage_;
  Axis axis_;
  MotorModel motor_;
  MotorHeat heat_;
  Homing homing_;
  Counters count_;
  Command command_, master_;    // in force now, and as the masters wrote it
  Goal goal_;
  Last last_;
  State state_ = State::RESET;
  Motion motion_ = Motion::PARKED;
  Contact contact_ = Contact::MOVING;
  Fault fault_ = Fault::NONE;
  Detail detail_ = Detail::NONE;
  Source watch_ = Source::LOCAL;                // the port that must not go silent, LOCAL = none
  uint32_t ms_ = 0, lastMessage_ = 0, masterAt_ = 0, since_ = 0, savedAt_ = 0, commands_ = 0;
  int lowMs_ = 0, magnetMs_ = 0, pushMs_ = 0;
  float supply_ = 0.0f, closedOffset_ = 0.0f, padsExtra_ = 0.0f, contactAt_ = 0.0f, startAt_ = 0.0f, maxForce_ = 0.0f, heldForce_ = 0.0f, heldLead_ = 0.0f;
  int press_ = 0;                               // the fingers press on something: 1 while opening, -1 while closing, 0 not
  float touchAt_ = 0.0f, release_ = 0.0f;       // where they touched it first, way with full torque to let it go
  float bootOpening_ = 0.0f;
  uint8_t magnet_ = 0x20, gain_ = 0, toSave_ = 0;
  bool started_ = false, sawClear_ = false, stopped_ = false, commsLost_ = false, hot_ = false, homed_ = false;
  bool wasOff_ = false, hurry_ = false, keepOn_ = false, bootHeld_ = false, bootKnown_ = false;
  bool closing_ = false;                        // direction of this move
  uint16_t bootRaw_ = 0;
  int8_t storedDirection_ = 1;

  bool stopFound() const { return state_ == State::ACTIVATING && homing_.stopFound(); }
  bool repeated(const Command& c, uint8_t written);
  void supervise(const Sensors& in);
  Detail magnetProblem() const;
  void fail(Fault f, Detail d);
  void reset();
  void startHoming(Homing::Setup::Mode mode);
  void stepHoming();
  void startRelease();
  void setGoal(float mm);
  void startMove();
  void stepMotion();
  float moved() const;
  void updateLimits();
  void hold(Contact c, bool pressing);
  void park();
  void interrupt();
  bool movedOn() const;
  void follow();
  void useClosed(float rack);
  float rackSpeed(float openingSpeed) const;
  float targetTravel(float mm) const;
  void saveLast(bool now);
  void store();
};

}  // namespace cg
