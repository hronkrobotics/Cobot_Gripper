#include "planner.h"

#include "util.h"

namespace cg {

float Planner::step(float target, float vmax, float acc, float dt) {
  const float dist = target - pos_;
  const float dir = signOf(dist);
  const float dv = acc * dt;
  // Fastest speed that can still stop at the target, exact for the discrete time step.
  const float stop = dv * (sqrtf(0.25f + 2.0f * fabsf(dist) / (dv * dt)) - 0.5f);
  const float want = dir * min2(vmax, stop);
  vel_ = clamp(want, vel_ - dv, vel_ + dv);
  if (fabsf(vel_) <= dv && fabsf(dist) <= fabsf(vel_) * dt + 1e-4f) {
    pos_ = target;
    vel_ = 0.0f;
  } else {
    pos_ += vel_ * dt;
  }
  return pos_;
}

}  // namespace cg
