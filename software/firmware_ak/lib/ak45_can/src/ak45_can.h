// CAN frames of the CubeMars AK motors with the V3 driver board (AK45-10 V3.0 and AK45-36 V3.0).
//
// Source: "V3 Drive Software User Manual" V1.0.1. Page numbers below are the printed page numbers of that manual.
//   1 Mbit/s, 29-bit identifiers, classic frames of up to 8 bytes. Identifier = mode << 8 | motor id.
//
// The byte order of the MIT frame is NOT the one of older AK motors and of the Mini Cheetah: here the gains come first.
// This library only builds and reads frames. Sending them is the job of the CAN driver of the board.
#pragma once
#include <cstdint>

namespace ak {

struct Frame {
  uint32_t id = 0;
  bool extended = true;
  uint8_t length = 0;
  uint8_t data[8] = {};
};

// One motor type: ranges of the MIT frame (table on page 31) and what is needed to turn counts into SI units.
struct Motor {
  const char* name;
  float positionMax;        // rad, both directions
  float speedMax;           // rad/s at the output
  float torqueMax;          // N m at the output. This is the RANGE of the frame, not a safe torque
  float kpMax, kdMax;       // N m/rad, N m s/rad
  float torquePerAmp;       // N m at the output per A of Iq
  float ratio;
  float polePairs;          // product page
  float fieldPerNm = 1.0f;  // torque field of the MIT frame for 1 N m: 1 = it is in N m, 1 / torquePerAmp = it is the Iq current in A. Test T04 tells
};
constexpr Motor AK45_10{"AK45-10", 12.56f, 20.0f, 8.0f, 500.0f, 5.0f, 1.1286f, 10.0f, 14.0f};
constexpr Motor AK45_36{"AK45-36", 12.56f, 6.0f, 34.0f, 500.0f, 5.0f, 3.9790f, 36.0f, 14.0f};

// Bits 8 to 28 of the identifier.
enum class Mode : uint32_t {
  DUTY = 0, CURRENT = 1, BRAKE = 2, SPEED = 3, POSITION = 4, ORIGIN = 5, POSITION_SPEED = 6, MIT = 8, DISABLE = 15,
  FEEDBACK_SETUP = 16,
  STATUS = 0x29, FINE_POSITION = 0x2A, BOOT = 0x2C          // sent by the motor
};
constexpr uint32_t identifier(Mode mode, uint8_t motorId) { return static_cast<uint32_t>(mode) << 8 | motorId; }

// Fault byte of the status frame (page 35). SWITCHED_OFF is not a fault: the motor answers so to a disable command (page 29).
enum class Fault : uint8_t {
  NONE = 0, MOTOR_HOT = 1, OVER_CURRENT = 2, OVER_VOLTAGE = 3, UNDER_VOLTAGE = 4, ENCODER = 5, BOARD_HOT = 6, STALL = 7,
  SWITCHED_OFF = 0x77
};
const char* faultText(uint8_t code);

// ---- commands ----------------------------------------------------------------------------------------------------
// The motor makes  torque = kp (position - actual) + kd (speed - actual) + torque.  All at the output shaft.
struct Mit {
  float position = 0.0f, speed = 0.0f, kp = 0.0f, kd = 0.0f, torque = 0.0f;
};
Frame encodeMit(const Motor& m, uint8_t id, const Mit& c);
bool decodeMit(const Motor& m, const Frame& f, Mit& c);           // for tests and simulators

Frame encodeDuty(uint8_t id, float duty);                         // -1 to 1
Frame encodeCurrent(uint8_t id, float amps);                      // +/-60 A range, clamp it yourself with torqueToAmps
Frame encodeBrake(uint8_t id, float amps);                        // resists motion, 0 to 60 A
Frame encodeSpeed(uint8_t id, float erpm);                        // electrical rpm
Frame encodePosition(uint8_t id, float degrees);                  // DANGER: goes there with the full speed of the motor
Frame encodePositionSpeed(uint8_t id, float degrees, float erpm, float erpmPerSecond);
Frame encodeOrigin(uint8_t id, bool store);                       // this angle becomes 0. store = also after power off
Frame encodeDisable(uint8_t id);                                  // no data. The motor goes limp
// Written to the flash of the motor: send it once in a setup step, never in a loop (page 29).
Frame encodeFeedbackSetup(uint8_t id, bool finePosition, bool singleTurn);

float radPerSecond(const Motor& m, float erpm);
float erpm(const Motor& m, float radPerSecond);
float torqueToAmps(const Motor& m, float torque);

// Keeps the SUM of the three MIT terms inside +/-limit for the last measured position and speed. A limit on the torque
// field alone is not enough, because kp and kd add to it.
Mit limitTorque(const Mit& c, float position, float speed, float limit);
float commandedTorque(const Mit& c, float position, float speed);

// ---- feedback ----------------------------------------------------------------------------------------------------
enum class Kind : uint8_t { STATUS, FINE_POSITION, BOOT, OTHER, BAD };

struct Status {
  float position = 0.0f;        // rad, 0.1 deg steps, or 0.01 deg steps when the extra frame is switched on
  float speed = 0.0f;           // rad/s at the output
  float torque = 0.0f;          // N m at the output, from the measured Iq
  float amps = 0.0f;            // Iq
  float boardCelsius = 0.0f;    // driver board, not the winding
  uint8_t fault = 0;
  bool disabled = false;
};
// Reads one frame. Only the fields that are in the frame change.
Kind decode(const Motor& m, uint8_t id, const Frame& f, Status& s);
inline bool isStatus(const Frame& f) { return f.extended && f.length == 8 && f.id >> 8 == static_cast<uint32_t>(Mode::STATUS); }       // of any motor

// The motor as seen from the bus: last values, and a watchdog. Call receive() for every frame, times in ms.
class Link {
 public:
  Link(const Motor& motor, uint8_t id, uint32_t silentAfter = 20) : motor_(motor), id_(id), silentAfter_(silentAfter) {}
  Kind receive(const Frame& f, uint32_t now);
  const Status& status() const { return status_; }
  const Motor& motor() const { return motor_; }
  uint8_t id() const { return id_; }
  void adopt(uint8_t id) { id_ = id; heard_ = hasFine_ = false; }         // another motor
  bool fine(uint32_t now) const { return hasFine_ && now - fineAt_ < 100; }               // sends the extra frame with the fine angle
  bool heard() const { return heard_; }                           // at least one status frame since the start
  bool silent(uint32_t now) const { return !heard_ || now - last_ > silentAfter_; }
  void watch(uint32_t now) { if (silent(now)) heard_ = false; }           // call it always: after 49 days ms start again at 0
  bool takeFresh() { return take(fresh_); }                       // a new status frame since the last call
  bool takeReboot() { return take(reboot_); }                     // the motor started again: it lost its last command
  uint32_t frames() const { return frames_; }
  uint32_t badFrames() const { return bad_; }

 private:
  static bool take(bool& flag) { const bool was = flag; flag = false; return was; }
  Motor motor_;
  uint8_t id_;
  uint32_t silentAfter_, last_ = 0, fineAt_ = 0, frames_ = 0, bad_ = 0;
  float fine_ = 0.0f;
  Status status_;
  bool heard_ = false, fresh_ = false, reboot_ = false, hasFine_ = false;
};

}  // namespace ak
