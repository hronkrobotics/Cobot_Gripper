// Written by software/registers/gen.py from registers.json. Do not edit, your change would be lost.
// Registers of all grippers. What they mean is in software/registers/README.md.
#pragma once
#include <cmath>
#include <cstdint>

namespace regs {

constexpr int MAP_VERSION = 2;                    // VERSION register = 100 x this + number of the firmware
constexpr uint8_t SLAVE_ID = 9;
constexpr uint32_t BAUD = 115200;                  // 8N1
constexpr uint16_t NOT_KNOWN = 65535;
constexpr float STROKE = 140.0f;                  // mm. The scale of rPR and gPO on every hand
constexpr float STROKE_IRIS = 150.0f;             // mm
constexpr float COUNT_OPEN = 3.0f, COUNT_CLOSED = 230.0f;          // rPR and gPO at both ends
constexpr float SPEED_MIN = 10.0f, SPEED_MAX = 125.0f;        // mm/s of each finger at rSP 0 and 255
constexpr float FORCE_MIN = 5.0f, FORCE_MAX = 100.0f;         // N on each finger at rFR 0 and 255

enum class Reply : uint8_t {                          // Modbus exception codes
  OK = 0,
  BAD_REGISTER = 2,     // there is no such register, or it cannot be written
  BAD_VALUE = 3,        // a value is out of range, or a block was not written as a whole. Nothing was changed
  NOT_NOW = 6,          // not possible in this state, for example a move before the activation. Nothing was changed
};

enum class Activation : uint8_t {               // gSTA
  OFF = 0,                  // off, or stopped by a fault
  BUSY = 1,                 // activating or homing
  READY = 3,                // ready, takes commands
};
inline const char* text(Activation x) {
  switch (x) {
    case Activation::OFF: return "off, or stopped by a fault";
    case Activation::BUSY: return "activating or homing";
    case Activation::READY: return "ready, takes commands";
  }
  return "unknown";
}

enum class Contact : uint8_t {                  // gOBJ, only while rGTO is 1
  MOVING = 0,               // moving
  OPENING = 1,              // stopped by something while opening
  CLOSING = 2,              // stopped by something while closing: a part is held
  ARRIVED = 3,              // at the target, no part found or the part is lost
};
inline const char* text(Contact x) {
  switch (x) {
    case Contact::MOVING: return "moving";
    case Contact::OPENING: return "stopped by something while opening";
    case Contact::CLOSING: return "stopped by something while closing: a part is held";
    case Contact::ARRIVED: return "at the target, no part found or the part is lost";
  }
  return "unknown";
}

enum class Fault : uint8_t {                    // gFLT
  NONE = 0,                 // no fault
  WAIT = 5,                 // activation or homing must finish first
  NOT_ACTIVE = 7,           // not activated
  HOT = 8,                  // too hot. If gSTA is 3: opening works, closing has to wait
  NO_HOST = 9,              // no message for too long, stopped. A grip stays a grip
  LOW_VOLTAGE = 10,         // 24 V too low
  RELEASING = 11,           // automatic release running
  INTERNAL = 12,            // motor, its data cable, or the board
  ACTIVATION = 13,          // activation or homing refused or failed
  OVERLOAD = 14,            // the motor reports too much current or a stall
  RELEASED = 15,            // automatic release done
};
inline const char* text(Fault x) {
  switch (x) {
    case Fault::NONE: return "no fault";
    case Fault::WAIT: return "activation or homing must finish first";
    case Fault::NOT_ACTIVE: return "not activated";
    case Fault::HOT: return "too hot. If gSTA is 3: opening works, closing has to wait";
    case Fault::NO_HOST: return "no message for too long, stopped. A grip stays a grip";
    case Fault::LOW_VOLTAGE: return "24 V too low";
    case Fault::RELEASING: return "automatic release running";
    case Fault::INTERNAL: return "motor, its data cable, or the board";
    case Fault::ACTIVATION: return "activation or homing refused or failed";
    case Fault::OVERLOAD: return "the motor reports too much current or a stall";
    case Fault::RELEASED: return "automatic release done";
  }
  return "unknown";
}

enum class Detail : uint8_t {                   // register 2006
  NONE = 0,                 // nothing to add
  MOTOR_SILENT = 1,         // no messages from the motor, check its plug and the 24 V
  MOTOR_RESTARTED = 2,      // the motor started again, its supply was gone for a moment
  MOTOR_FAULT = 3,          // the motor reports a fault that is not in this list
  ANGLE = 4,                // the motor angle does not fit the gripper: home it again
  NOT_HOMED = 5,            // home it first
  NO_OPEN_STOP = 6,         // open stop not found, does the motor turn the fingers?
  PADS_NOT_FOUND = 7,       // the pads do not meet where they should: is something between them, or is the gripper type wrong? If neither, do test T04
  TOO_LONG = 8,             // homing took too long, do the fingers move freely?
  SUPPLY = 9,               // check the 24 V and the fuse
  BOARD_HOT = 10,           // motor driver too hot, let it cool down
  TABLE = 11,               // wrong numbers in the firmware, report it
  SLOW_FEEDBACK = 12,       // the motor reports too seldom, set 500 Hz periodic feedback in its PC tool
  POSITION_RANGE = 13,      // the motor does not go where it is told: is the motor type right? If it is, do test T04
  WRONG_TYPE = 14,          // the travel or the springs do not fit this gripper type: home it as the type that it is. Else a spring is missing, or do test T04
  BRAKE_ON = 15,            // THE BRAKE ON THE BOARD IS BROKEN AND GETS VERY HOT: switch the 24 V off now, then change the board
  NO_DIRECTION = 16,        // the board does not know yet which way its motor turns: type direction at its USB port
  WRONG_WAY = 17,           // the hand did not open, or it moved the wrong way: is it the type that you named, is something in its way, do the gears turn easily? Else type direction again
  MOTOR_WINDING_HOT = 21,   // motor: winding too hot
  MOTOR_OVER_CURRENT = 22,  // motor: too much current
  MOTOR_OVER_VOLTAGE = 23,  // motor: voltage too high, check the brake resistor
  MOTOR_UNDER_VOLTAGE = 24, // motor: voltage too low
  MOTOR_ENCODER = 25,       // motor: position sensor fault
  MOTOR_BOARD_HOT = 26,     // motor: driver too hot
  MOTOR_STALL = 27,         // motor: blocked
};
inline const char* text(Detail x) {
  switch (x) {
    case Detail::NONE: return "nothing to add";
    case Detail::MOTOR_SILENT: return "no messages from the motor, check its plug and the 24 V";
    case Detail::MOTOR_RESTARTED: return "the motor started again, its supply was gone for a moment";
    case Detail::MOTOR_FAULT: return "the motor reports a fault that is not in this list";
    case Detail::ANGLE: return "the motor angle does not fit the gripper: home it again";
    case Detail::NOT_HOMED: return "home it first";
    case Detail::NO_OPEN_STOP: return "open stop not found, does the motor turn the fingers?";
    case Detail::PADS_NOT_FOUND: return "the pads do not meet where they should: is something between them, or is the gripper type wrong? If neither, do test T04";
    case Detail::TOO_LONG: return "homing took too long, do the fingers move freely?";
    case Detail::SUPPLY: return "check the 24 V and the fuse";
    case Detail::BOARD_HOT: return "motor driver too hot, let it cool down";
    case Detail::TABLE: return "wrong numbers in the firmware, report it";
    case Detail::SLOW_FEEDBACK: return "the motor reports too seldom, set 500 Hz periodic feedback in its PC tool";
    case Detail::POSITION_RANGE: return "the motor does not go where it is told: is the motor type right? If it is, do test T04";
    case Detail::WRONG_TYPE: return "the travel or the springs do not fit this gripper type: home it as the type that it is. Else a spring is missing, or do test T04";
    case Detail::BRAKE_ON: return "THE BRAKE ON THE BOARD IS BROKEN AND GETS VERY HOT: switch the 24 V off now, then change the board";
    case Detail::NO_DIRECTION: return "the board does not know yet which way its motor turns: type direction at its USB port";
    case Detail::WRONG_WAY: return "the hand did not open, or it moved the wrong way: is it the type that you named, is something in its way, do the gears turn easily? Else type direction again";
    case Detail::MOTOR_WINDING_HOT: return "motor: winding too hot";
    case Detail::MOTOR_OVER_CURRENT: return "motor: too much current";
    case Detail::MOTOR_OVER_VOLTAGE: return "motor: voltage too high, check the brake resistor";
    case Detail::MOTOR_UNDER_VOLTAGE: return "motor: voltage too low";
    case Detail::MOTOR_ENCODER: return "motor: position sensor fault";
    case Detail::MOTOR_BOARD_HOT: return "motor: driver too hot";
    case Detail::MOTOR_STALL: return "motor: blocked";
  }
  return "unknown";
}

enum class StopReason : uint8_t {               // register 2005
  NONE = 0,                 // moving, or nothing has moved yet
  TARGET = 1,               // reached the target
  PART = 2,                 // touched a part while closing and holds it
  BLOCKED_OPENING = 3,      // hit something while opening
  CLOSED_EMPTY = 4,         // the pads met, no part
  STOPPED = 5,              // stop command: rGTO went to 0
  PART_LOST = 6,            // the part is gone and closing again is off (rFR 0)
  ROBOT_SILENT = 7,         // no message for too long
  FAULT = 8,                // a fault, see gFLT and the detail
  TOO_HOT = 9,              // closing refused, too hot
};
inline const char* text(StopReason x) {
  switch (x) {
    case StopReason::NONE: return "moving, or nothing has moved yet";
    case StopReason::TARGET: return "reached the target";
    case StopReason::PART: return "touched a part while closing and holds it";
    case StopReason::BLOCKED_OPENING: return "hit something while opening";
    case StopReason::CLOSED_EMPTY: return "the pads met, no part";
    case StopReason::STOPPED: return "stop command: rGTO went to 0";
    case StopReason::PART_LOST: return "the part is gone and closing again is off (rFR 0)";
    case StopReason::ROBOT_SILENT: return "no message for too long";
    case StopReason::FAULT: return "a fault, see gFLT and the detail";
    case StopReason::TOO_HOT: return "closing refused, too hot";
  }
  return "unknown";
}

enum class State : uint8_t {                    // register 2009
  OFF = 0,                  // off
  STARTING = 1,             // activating
  READY = 2,                // ready
  HOMING = 3,               // homing
  RELEASING = 4,            // automatic release running
  RELEASED = 5,             // automatic release done
  FAULT = 6,                // stopped by a fault
};
inline const char* text(State x) {
  switch (x) {
    case State::OFF: return "off";
    case State::STARTING: return "activating";
    case State::READY: return "ready";
    case State::HOMING: return "homing";
    case State::RELEASING: return "automatic release running";
    case State::RELEASED: return "automatic release done";
    case State::FAULT: return "stopped by a fault";
  }
  return "unknown";
}

enum class GripperType : uint8_t {              // registers 1201 and 2014
  NOT_SET = 0,              // not known, home it
  RAIL = 1,                 // jaws on rails
  LINK = 2,                 // arms
  IRIS = 3,                 // three fingers
};
inline const char* text(GripperType x) {
  switch (x) {
    case GripperType::NOT_SET: return "not known, home it";
    case GripperType::RAIL: return "jaws on rails";
    case GripperType::LINK: return "arms";
    case GripperType::IRIS: return "three fingers";
  }
  return "unknown";
}

constexpr float strokeOf(GripperType type) { return type == GripperType::IRIS ? STROKE_IRIS : STROKE; }      // mm, fully open

// ---- places --------------------------------------------------------------------------------------------------------
struct Block {
  uint16_t start, count;
  bool whole;                       // may only be written in one message with all its registers
  constexpr bool has(uint32_t address) const { return address >= start && address < uint32_t{start} + count; }
};
struct Bits {                       // some bits of one register
  uint16_t address;
  uint8_t shift, width;
  constexpr uint16_t mask() const { return static_cast<uint16_t>(((1u << width) - 1u) << shift); }
  constexpr unsigned get(uint16_t reg) const { return (reg & mask()) >> shift; }
  constexpr uint16_t put(uint16_t reg, unsigned x) const { return static_cast<uint16_t>((reg & ~mask()) | ((x << shift) & mask())); }
};
struct Value {                      // a whole register that is one number
  uint16_t address;
  float scale;                      // real value = number x scale
  bool negative;                    // signed
  int32_t low, high, standard;      // as in the register, standard = default of a setting
  const char* name;
  int32_t number(uint16_t reg) const { return negative ? static_cast<int16_t>(reg) : reg; }
  bool allowed(uint16_t reg) const { return number(reg) >= low && number(reg) <= high; }
  float real(uint16_t reg) const { return static_cast<float>(number(reg)) * scale; }
  // Real value to register. Too large or too small becomes the limit, a value that is not a number becomes NOT_KNOWN or 0.
  uint16_t pack(float x) const;
};

constexpr Block COMMAND{1000, 8, false};        // read and write
constexpr Block MOVE{1100, 4, true};            // read and write
constexpr Block HOME{1200, 2, true};            // write, reads as 0
constexpr Block STATUS{2000, 16, false};        // read only
constexpr Block RESERVE{2100, 4, false};        // read only
constexpr Block SETTINGS{4000, 4, false};       // read and write

constexpr uint16_t ACTION = 1000;
constexpr Bits rACT{1000, 8, 1};            // 1 = activate, 0 = off and clear faults
constexpr Bits rGTO{1000, 11, 1};           // 1 = go to the target, 0 = stop
constexpr Bits rATR{1000, 12, 1};           // 1 = automatic release: slowly to the end, stays there, then needs a new activation
constexpr Bits rARD{1000, 13, 1};           // direction of the release, 1 = open, 0 = close
constexpr uint16_t POSITION = 1001;
constexpr Bits rPR{1001, 0, 8};             // target, 0 = open to 255 = closed. 3 and less is fully open, 230 and more is closed
constexpr uint16_t SPEED_FORCE = 1002;
constexpr Bits rSP{1002, 8, 8};             // speed of each finger, 0 = 10 mm/s to 255 = 125 mm/s
constexpr Bits rFR{1002, 0, 8};             // force on each finger, 0 = 5 N and do not close again if the part is lost, to 255 = 100 N
constexpr Value MOVE_OPENING{1100, 0.1f, false, 0, 1500, 0, "MOVE_OPENING"};      // mm: opening between the pads. 0 = close until something stops the fingers. More than 1400 only on OLGA Iris
constexpr Value MOVE_SPEED{1101, 1.0f, false, 10, 125, 10, "MOVE_SPEED"};      // mm/s: speed of each finger, the opening changes twice as fast
constexpr Value MOVE_FORCE{1102, 0.1f, false, 50, 1000, 50, "MOVE_FORCE"};      // N: force on each finger
constexpr Value MOVE_PART_WIDTH{1103, 0.1f, false, 0, 1500, 0, "MOVE_PART_WIDTH"};      // mm: expected width of the part, for this move only: the fingers go fast and slow down just before it. 0 = not known
constexpr Value HOME_KEY{1200, 1.0f, false, 4663, 4663, 4663, "HOME_KEY"};      // always 4663 (HOME on a phone keypad)
constexpr Value HOME_TYPE{1201, 1.0f, false, 1, 3, 1, "HOME_TYPE"};      // which gripper this is: 1 = rail, 2 = link, 3 = iris
constexpr uint16_t GRIPPER_STATUS = 2000;
constexpr Bits gACT{2000, 8, 1};            // echo of rACT. Homing sets it too
constexpr Bits gGTO{2000, 11, 1};           // 1 = a go to command is active
constexpr Bits gSTA{2000, 12, 2};           // 0 off or fault, 1 activating or homing, 3 ready
constexpr Bits gOBJ{2000, 14, 2};           // 0 moving, 1 stopped while opening, 2 holds a part, 3 at the target
constexpr uint16_t FAULT_ECHO = 2001;
constexpr Bits gFLT{2001, 8, 4};            // fault, see the table
constexpr Bits gPR{2001, 0, 8};             // echo of the target, rPR
constexpr uint16_t POSITION_CURRENT = 2002;
constexpr Bits gPO{2002, 8, 8};             // position now, 3 = open to 230 = closed, 0 = not known
constexpr Bits gCU{2002, 0, 8};             // motor current without sign, 10 mA steps, ends at 2.55 A
constexpr Value OPENING{2003, 0.1f, false, 0, 1600, 0, "OPENING"};      // mm: opening between the pads, on OLGA Iris the diameter of a round part between its fingers: closed it reads about 26. 65535 = not known, activate first
constexpr Value FORCE{2004, 0.1f, false, 0, 2000, 0, "FORCE"};      // N: force on each finger, calculated from the motor current. 0 without a grip
constexpr Value STOP_REASON{2005, 1.0f, false, 0, 9, 0, "STOP_REASON"};      // why the fingers stopped last
constexpr Value DETAIL{2006, 1.0f, false, 0, 27, 0, "DETAIL"};      // why there is a fault
constexpr uint16_t FLAGS = 2007;
constexpr Bits HOMING_NEEDED{2007, 0, 1};   // home it before anything else works
constexpr Bits HOLDING{2007, 1, 1};         // holds a part. Unlike gOBJ also right after an activation
constexpr Bits PART_LOST{2007, 2, 1};       // the part slipped away since the last command
constexpr Bits LIMITED{2007, 3, 1};         // less force than asked: this opening, the supply or the temperature allow no more
constexpr Bits PARKED{2007, 4, 1};          // stands fully open without power, only the link gripper can do that. It stays open when the power goes
constexpr Bits HEAT_WARNING{2007, 5, 1};    // the motor is nearly as warm as it may get: a strong grip slowly gets weaker, see register 2100
constexpr Bits LONG_HOLD{2007, 7, 1};       // holds for more than 30 minutes with more force than the printed parts or the motor take for hours: hold softer. Always right: 60 N on rail, 45 N on link up to 100 mm and 35 N above, 20 N on iris. Only a warning
constexpr Bits SWITCH_OFF_24V{2007, 6, 1};  // switch the 24 V off at once, the brake on the board is broken and gets very hot. Comes with detail 15
constexpr Value TIP_SHIFT{2008, 0.1f, true, -400, 400, -400, "TIP_SHIFT"};      // mm: how much farther from the robot flange the fingertips are than when closed, below 0 = nearer. Always 0 on the rail gripper and on OLGA Iris. Counts only when the opening is known
constexpr Value STATE{2009, 1.0f, false, 0, 6, 0, "STATE"};      // state, finer than gSTA
constexpr Value SPEED{2010, 1.0f, true, -300, 300, -300, "SPEED"};      // mm/s: speed of each finger, below 0 = closing
constexpr Value SUPPLY{2011, 0.1f, false, 0, 600, 0, "SUPPLY"};      // V: supply voltage at the board
constexpr Value MOTOR_CURRENT{2012, 0.01f, true, -6000, 6000, -6000, "MOTOR_CURRENT"};      // A: motor current, below 0 = pushes to close. Not the current from the robot
constexpr Value DRIVER_TEMPERATURE{2013, 1.0f, true, -40, 200, -40, "DRIVER_TEMPERATURE"};      // C: motor driver, not the winding
constexpr Value GRIPPER_TYPE{2014, 1.0f, false, 0, 3, 0, "GRIPPER_TYPE"};      // stored by the last good homing
constexpr Value VERSION{2015, 1.0f, false, 200, 299, 200, "VERSION"};      // firmware version x 100. The hundreds are the version of this register map
constexpr Value HEAT_USED{2100, 1.0f, false, 0, 200, 0, "HEAT_USED"};      // %: how much of the heat that the motor may take is in it, calculated. Above 90 a strong grip gets weaker, by about 1 N in 0.1 s at most
constexpr Value WAIT_OPENING{2101, 0.1f, false, 0, 1500, 0, "WAIT_OPENING"};      // mm: up to this opening the motor stays cool while the fingers stand open. Farther open the motor gets warm, but the link gripper may also stay fully open, where it parks. 65535 = not known, home it first
constexpr Value POSSIBLE_FORCE{2102, 0.1f, false, 0, 2000, 0, "POSSIBLE_FORCE"};      // N: most force on each finger that this opening and the heat allow now. 65535 = not known, activate first
constexpr Value BRAKE_CURRENT{2103, 0.01f, false, 0, 1000, 0, "BRAKE_CURRENT"};      // A: current through the brake on the board. Not 0 only for moments: while the springs close the fingers
constexpr Value SET_SLAVE_ID{4000, 1.0f, false, 1, 247, 9, "SET_SLAVE_ID"};      // Modbus id on RS485, works after the next power on. On USB the id is always 9
constexpr Value SET_SILENCE{4001, 1.0f, false, 0, 60000, 1250, "SET_SILENCE"};      // ms: without a message for this long the gripper stops. 0 = never
constexpr Value SET_PEAK_CURRENT{4002, 0.1f, false, 5, 20, 10, "SET_PEAK_CURRENT"};      // A: most current from the robot, for a moment. CR3: leave it at 1.0 A, its limit is not published
constexpr Value SET_FORCE_SCALE{4003, 1.0f, false, 50, 200, 100, "SET_FORCE_SCALE"};      // %: 100 x force on your gauge / force shown in 2004

constexpr const Value* SETTING[] = {&SET_SLAVE_ID, &SET_SILENCE, &SET_PEAK_CURRENT, &SET_FORCE_SCALE};

inline uint16_t Value::pack(float x) const {
  if (!std::isfinite(x)) return address == 2003 || address == 2101 || address == 2102 ? NOT_KNOWN : uint16_t{0};
  const float n = x / scale;
  return static_cast<uint16_t>(n <= static_cast<float>(low) ? low : n >= static_cast<float>(high) ? high : static_cast<int32_t>(std::lround(n)));
}

// ---- the bytes of 1000 to 1002 to real values and back ---------------------------------------------------------------
inline float mmFromCount(unsigned count) {
  const float c = static_cast<float>(count);
  return c <= COUNT_OPEN ? STROKE : c >= COUNT_CLOSED ? 0.0f : (COUNT_CLOSED - c) * STROKE / (COUNT_CLOSED - COUNT_OPEN);
}
inline uint8_t countFromMm(float mm) {               // 3 to 230. 0 is left for "not known"
  const float c = COUNT_CLOSED - mm * (COUNT_CLOSED - COUNT_OPEN) / STROKE;
  return static_cast<uint8_t>(std::lround(!(c > COUNT_OPEN) ? COUNT_OPEN : c > COUNT_CLOSED ? COUNT_CLOSED : c));
}
inline float speedFromByte(unsigned b) { return SPEED_MIN + (SPEED_MAX - SPEED_MIN) * static_cast<float>(b) / 255.0f; }
inline float forceFromByte(unsigned b) { return FORCE_MIN + (FORCE_MAX - FORCE_MIN) * static_cast<float>(b) / 255.0f; }

// How much farther from the robot the fingertips of the arm gripper are than when closed, in mm. Calculated from the drawing.
constexpr float TIP_STEP = 10.0f;               // mm of opening from one number to the next
constexpr int TIP_COUNT = 15;
constexpr float TIP_SHIFT_LINK[TIP_COUNT] = {0.0f, 0.9f, 1.5f, 1.7f, 1.6f, 1.2f, 0.5f, -0.5f, -2.0f, -3.7f, -5.9f, -8.6f, -11.7f, -15.4f, -19.7f};
inline float tipShift(GripperType type, float mm) {
  if (type != GripperType::LINK || !(mm > 0.0f)) return 0.0f;
  const float x = mm / TIP_STEP;
  if (x >= static_cast<float>(TIP_COUNT - 1)) return TIP_SHIFT_LINK[TIP_COUNT - 1];
  const int i = static_cast<int>(x);
  return TIP_SHIFT_LINK[i] + (TIP_SHIFT_LINK[i + 1] - TIP_SHIFT_LINK[i]) * (x - static_cast<float>(i));
}

}  // namespace regs
