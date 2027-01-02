#include "ak45_can.h"

#include <cmath>

namespace ak {
namespace {

constexpr float DEGREE = 3.14159265f / 180.0f, RPM = 3.14159265f / 30.0f;

// A value that is not a number must never become a torque: it turns into "low", which is checked by finite() before.
float clamp(float x, float low, float high) { return x > low ? (x < high ? x : high) : low; }
float finite(float x) { return std::isfinite(x) ? x : 0.0f; }

// Same rounding as the maker's float_to_uint (page 34): it cuts off, so 0 lands half a step below 0.
uint32_t toBits(float x, float low, float high, int bits) {
  const float span = high - low;
  return static_cast<uint32_t>((clamp(x, low, high) - low) * (static_cast<float>((1 << bits) - 1) / span));
}
float fromBits(uint32_t v, float low, float high, int bits) {
  return static_cast<float>(v) * (high - low) / static_cast<float>((1 << bits) - 1) + low;
}

Frame frame(Mode mode, uint8_t id, uint8_t length) {
  Frame f;
  f.id = identifier(mode, id);
  f.length = length;
  return f;
}
void put(Frame& f, int at, int bytes, int32_t value) {
  const uint32_t v = static_cast<uint32_t>(value);
  for (int i = 0; i < bytes; i++) f.data[at + i] = static_cast<uint8_t>(v >> 8 * (bytes - 1 - i));
}
int32_t scaled(float x, float factor, float limit) { return static_cast<int32_t>(lroundf(clamp(finite(x) * factor, -limit, limit))); }
int16_t get16(const Frame& f, int at) { return static_cast<int16_t>(static_cast<uint16_t>(f.data[at] << 8 | f.data[at + 1])); }
int32_t get32(const Frame& f, int at) {
  return static_cast<int32_t>(static_cast<uint32_t>(f.data[at]) << 24 | static_cast<uint32_t>(f.data[at + 1]) << 16 |
                              static_cast<uint32_t>(f.data[at + 2]) << 8 | f.data[at + 3]);
}

}  // namespace

const char* faultText(uint8_t code) {
  switch (static_cast<Fault>(code)) {
    case Fault::NONE: return "none";
    case Fault::MOTOR_HOT: return "motor too hot";
    case Fault::OVER_CURRENT: return "current too high";
    case Fault::OVER_VOLTAGE: return "supply voltage too high";
    case Fault::UNDER_VOLTAGE: return "supply voltage too low";
    case Fault::ENCODER: return "encoder";
    case Fault::BOARD_HOT: return "driver board too hot";
    case Fault::STALL: return "motor blocked";
    case Fault::SWITCHED_OFF: return "switched off by command";
  }
  return "unknown";
}

Frame encodeMit(const Motor& m, uint8_t id, const Mit& c) {
  const uint32_t kp = toBits(finite(c.kp) * m.fieldPerNm, 0.0f, m.kpMax, 12), kd = toBits(finite(c.kd) * m.fieldPerNm, 0.0f, m.kdMax, 12);
  const uint32_t p = toBits(finite(c.position), -m.positionMax, m.positionMax, 16);
  const uint32_t v = toBits(finite(c.speed), -m.speedMax, m.speedMax, 12);
  const uint32_t t = toBits(finite(c.torque) * m.fieldPerNm, -m.torqueMax, m.torqueMax, 12);
  Frame f = frame(Mode::MIT, id, 8);
  put(f, 0, 3, static_cast<int32_t>(kp << 12 | kd));
  put(f, 3, 2, static_cast<int32_t>(p));
  put(f, 5, 3, static_cast<int32_t>(v << 12 | t));
  return f;
}

bool decodeMit(const Motor& m, const Frame& f, Mit& c) {
  if (!f.extended || f.length != 8 || f.id >> 8 != static_cast<uint32_t>(Mode::MIT)) return false;
  const uint32_t gains = static_cast<uint32_t>(f.data[0]) << 16 | static_cast<uint32_t>(f.data[1]) << 8 | f.data[2];
  const uint32_t rest = static_cast<uint32_t>(f.data[5]) << 16 | static_cast<uint32_t>(f.data[6]) << 8 | f.data[7];
  c.kp = fromBits(gains >> 12, 0.0f, m.kpMax, 12);
  c.kd = fromBits(gains & 0xFFF, 0.0f, m.kdMax, 12);
  c.position = fromBits(static_cast<uint32_t>(f.data[3]) << 8 | f.data[4], -m.positionMax, m.positionMax, 16);
  c.speed = fromBits(rest >> 12, -m.speedMax, m.speedMax, 12);
  c.torque = fromBits(rest & 0xFFF, -m.torqueMax, m.torqueMax, 12);
  return true;
}

Frame encodeDuty(uint8_t id, float duty) {
  Frame f = frame(Mode::DUTY, id, 4);
  put(f, 0, 4, scaled(duty, 100000.0f, 100000.0f));
  return f;
}
Frame encodeCurrent(uint8_t id, float amps) {
  Frame f = frame(Mode::CURRENT, id, 4);
  put(f, 0, 4, scaled(amps, 1000.0f, 60000.0f));
  return f;
}
Frame encodeBrake(uint8_t id, float amps) {
  Frame f = frame(Mode::BRAKE, id, 4);
  put(f, 0, 4, scaled(std::fabs(finite(amps)), 1000.0f, 60000.0f));
  return f;
}
Frame encodeSpeed(uint8_t id, float value) {
  Frame f = frame(Mode::SPEED, id, 4);
  put(f, 0, 4, scaled(value, 1.0f, 100000.0f));
  return f;
}
Frame encodePosition(uint8_t id, float degrees) {
  Frame f = frame(Mode::POSITION, id, 4);
  put(f, 0, 4, scaled(degrees, 10000.0f, 360000000.0f));
  return f;
}
Frame encodePositionSpeed(uint8_t id, float degrees, float speed, float acceleration) {
  Frame f = frame(Mode::POSITION_SPEED, id, 8);
  put(f, 0, 4, scaled(degrees, 10000.0f, 360000000.0f));
  put(f, 4, 2, scaled(speed, 0.1f, 32767.0f));
  put(f, 6, 2, scaled(std::fabs(finite(acceleration)), 0.1f, 32767.0f));
  return f;
}
Frame encodeOrigin(uint8_t id, bool store) {
  Frame f = frame(Mode::ORIGIN, id, 1);
  f.data[0] = store ? 1 : 0;
  return f;
}
Frame encodeDisable(uint8_t id) { return frame(Mode::DISABLE, id, 0); }
Frame encodeFeedbackSetup(uint8_t id, bool finePosition, bool singleTurn) {
  Frame f = frame(Mode::FEEDBACK_SETUP, id, 8);
  put(f, 6, 2, (finePosition ? 0x8000 : 0) | (singleTurn ? 0x4000 : 0));
  return f;
}

float radPerSecond(const Motor& m, float value) { return value / m.polePairs / m.ratio * RPM; }
float erpm(const Motor& m, float value) { return value / RPM * m.polePairs * m.ratio; }
float torqueToAmps(const Motor& m, float torque) { return torque / m.torquePerAmp; }

float commandedTorque(const Mit& c, float position, float speed) {
  return c.kp * (c.position - position) + c.kd * (c.speed - speed) + c.torque;
}
Mit limitTorque(const Mit& c, float position, float speed, float limit) {
  Mit r = c;
  const float sum = commandedTorque(c, position, speed);
  if (!std::isfinite(sum)) return Mit{};
  r.torque += clamp(sum, -limit, limit) - sum;
  return r;
}

Kind decode(const Motor& m, uint8_t id, const Frame& f, Status& s) {
  if (!f.extended || (f.id & 0xFF) != id) return Kind::OTHER;
  switch (static_cast<Mode>(f.id >> 8)) {
    case Mode::STATUS:
      if (f.length != 8) return Kind::BAD;
      s.position = static_cast<float>(get16(f, 0)) * 0.1f * DEGREE;
      s.speed = radPerSecond(m, static_cast<float>(get16(f, 2)) * 10.0f);
      s.amps = static_cast<float>(get16(f, 4)) * 0.01f;
      s.torque = s.amps * m.torquePerAmp;
      s.boardCelsius = static_cast<float>(static_cast<int8_t>(f.data[6]));
      s.disabled = f.data[7] == static_cast<uint8_t>(Fault::SWITCHED_OFF);
      s.fault = s.disabled ? 0 : f.data[7];
      return Kind::STATUS;
    case Mode::FINE_POSITION:
      if (f.length < 4) return Kind::BAD;
      s.position = static_cast<float>(get32(f, 0)) * 0.01f * DEGREE;
      return Kind::FINE_POSITION;
    case Mode::BOOT:
      return Kind::BOOT;
    default:
      return Kind::OTHER;
  }
}

Kind Link::receive(const Frame& f, uint32_t now) {
  Status s = status_;
  const Kind kind = decode(motor_, id_, f, s);
  switch (kind) {
    case Kind::STATUS:
      // Keep the fine angle while the coarse one says the same within its own step.
      if (hasFine_ && now - fineAt_ <= 5 && std::fabs(fine_ - s.position) < 0.0015f) s.position = fine_;
      status_ = s;
      last_ = now;
      heard_ = fresh_ = true;
      frames_++;
      break;
    case Kind::FINE_POSITION:
      fine_ = s.position;
      fineAt_ = now;
      hasFine_ = true;
      if (heard_ && std::fabs(fine_ - status_.position) < 0.05f) status_.position = fine_;
      break;
    case Kind::BOOT:
      reboot_ = true;
      hasFine_ = false;
      break;
    case Kind::BAD:
      bad_++;
      break;
    case Kind::OTHER:
      break;
  }
  return kind;
}

}  // namespace ak
