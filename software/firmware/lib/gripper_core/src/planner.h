// Trapezoid speed profile, computed one time step at a time so target and speed may change at any moment.
#pragma once

namespace cg {

class Planner {
 public:
  void reset(float pos, float vel = 0.0f) {
    pos_ = pos;
    vel_ = vel;
  }
  // Moves pos one step toward target. |vel| stays below vmax and changes by at most acc * dt.
  float step(float target, float vmax, float acc, float dt);
  float pos() const { return pos_; }
  float vel() const { return vel_; }

 private:
  float pos_ = 0.0f, vel_ = 0.0f;
};

}  // namespace cg
