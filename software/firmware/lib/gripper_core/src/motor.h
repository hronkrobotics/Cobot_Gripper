// Stepper torque from step lead, screw friction, and a simple motor heat model.
//
// A stepper makes torque only when its field runs ahead of the rotor:
//     torque = hold torque x sin(90 deg x lead), lead in full steps.
// The lead is known (steps sent minus encoder), so the torque is known, and the pad force follows from it.
// This is an estimate. Nothing in this gripper measures force.
#pragma once

namespace cg {

struct MotorModel {
  float holdTorque = 0.175f;  // N m at the set current
  float friction = 0.015f;    // N m of the running mechanism with no load, measured at homing
  float amps = 1.2f;          // peak phase current

  // Rated torque and current are for two phases on at the rated current, the field is then sqrt(2) times larger.
  void setCurrent(float peakAmps, float ratedAmps, float ratedTorque);

  float torque(float lead) const;      // N m, signed like lead
  float leadFor(float torque) const;   // 0 to 1
  float forceAt(float lead, float s) const;                  // N on each pad while pushing, never negative
  float leadForForce(float padForce, float s) const;         // lead that ends at this pad force
  float currentAt(float lead) const;                         // torque making part of the current, A
};

float screwArm();  // N m of screw torque per N of thrust while pushing

// How much warmer the motor is than the air around it, in K.
class MotorHeat {
 public:
  void set(float rise) { rise_ = rise; }
  // Call every ms. The model itself runs every 100 ms, single steps would get lost in float rounding.
  void tick(bool on, float amps, float ohms);
  float rise() const { return rise_; }

 private:
  float rise_ = 0.0f;
  int ms_ = 0, onMs_ = 0;
};

}  // namespace cg
