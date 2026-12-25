#include "supply.h"

#include <cmath>

namespace grip {
namespace {
// Charge in A s used above the average limit. Up to FREE the full peak is allowed, at FULL only the average.
// 1.4 A too much for 0.5 s is 0.7 A s.
constexpr float FREE = 0.35f, FULL = 0.90f, MARGIN = 0.96f;
}

void Supply::step(float torque, float speed, float dt) {
  const float mechanical = torque * speed;                                        // below 0 = the motor brakes
  const float watts = limits_.standbyWatts + loss_ * torque * torque + (mechanical > 0.0f ? mechanical : 0.0f);
  amps_ = watts / limits_.volts;
  charge_ += (amps_ - MARGIN * limits_.averageAmps) * dt;
  if (!(charge_ > 0.0f)) charge_ = 0.0f;
}

float Supply::allowedAmps() const {
  const float share = charge_ <= FREE ? 1.0f : charge_ >= FULL ? 0.0f : (FULL - charge_) / (FULL - FREE);
  return MARGIN * (limits_.averageAmps + share * (limits_.peakAmps - limits_.averageAmps));
}

float Supply::torqueLimit(float speed) const {
  const float watts = allowedAmps() * limits_.volts - limits_.standbyWatts, w = std::fabs(speed);
  if (watts <= 0.0f) return 0.0f;
  return (std::sqrt(w * w + 4.0f * loss_ * watts) - w) / (2.0f * loss_);            // loss T^2 + w T = watts
}

}  // namespace grip
