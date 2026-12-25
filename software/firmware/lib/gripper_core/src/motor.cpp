#include "motor.h"

#include "geometry.h"
#include "util.h"

namespace cg {

constexpr float SCREW_FRICTION = 0.18f;   // nut on screw, value of the design spec
constexpr float COS_FLANK = 0.96593f;     // 30 degree trapezoid thread
constexpr float HEAT_C = 130.0f;          // J/K of a 48 mm NEMA 17, calculated from its mass
constexpr float HEAT_R = 10.0f;           // K/W to air inside a plastic case, assumed

float screwArm() {
  const float slope = params::SCREW_LEAD / (PI_F * params::SCREW_D2);
  const float mu = SCREW_FRICTION / COS_FLANK;
  return 0.0005f * params::SCREW_D2 * (mu + slope) / (1.0f - mu * slope);
}

void MotorModel::setCurrent(float peakAmps, float ratedAmps, float ratedTorque) {
  amps = peakAmps;
  holdTorque = ratedTorque * peakAmps / (1.41421f * ratedAmps);
}

float MotorModel::torque(float lead) const { return holdTorque * sinf(0.5f * PI_F * clamp(lead, -2.0f, 2.0f)); }

float MotorModel::leadFor(float t) const { return asinf(clamp(t / holdTorque, 0.0f, 1.0f)) * (2.0f / PI_F); }

float MotorModel::forceAt(float lead, float s) const {
  const float t = fabsf(torque(lead)) - friction;
  return t <= 0.0f ? 0.0f : geo::padForce(t / screwArm(), s);
}

float MotorModel::leadForForce(float padForce, float s) const {
  return leadFor(friction + geo::thrustForPad(padForce, s) * screwArm());
}

float MotorModel::currentAt(float lead) const { return amps * fabsf(sinf(0.5f * PI_F * clamp(lead, -2.0f, 2.0f))); }

void MotorHeat::tick(bool on, float amps, float ohms) {
  onMs_ += on;
  if (++ms_ < 100) return;
  const float power = amps * amps * ohms * static_cast<float>(onMs_) * 0.01f;
  rise_ += 0.1f * (power - rise_ / HEAT_R) / HEAT_C;
  ms_ = onMs_ = 0;
}

}  // namespace cg
