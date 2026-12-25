// Keeps the motor inside what a robot tool port can give, and out of trouble when it gets hot.
#pragma once

namespace grip {

struct SupplyLimits {
  float volts = 24.0f;
  float peakAmps = 1.0f;            // fits both robots: the limit of the CR3 is not published. UR e-Series alone: 2 A for 1 s
  float averageAmps = 0.6f;         // the smallest of the UR family
  float standbyWatts = 3.0f;        // driver 1.5 W and our board 1.5 W, both assumed
  float brakeWatts = 2.0f;          // power that the 24 V side may get back from the motor for longer than a moment: only what
                                    // our own electronics use up. With a brake resistor on the board add its power
};

class Supply {
 public:
  void setup(const SupplyLimits& limits, float lossPerTorque2) {
    limits_ = limits;
    loss_ = lossPerTorque2;
  }
  // Call once per tick with the measured torque and speed. dt in s.
  void step(float torque, float speed, float dt);
  // Largest torque that may be asked for at this speed.
  float torqueLimit(float speed) const;
  // Fastest speed at which the motor may hold back this torque (springs that push the fingers) without raising the 24 V.
  float brakeSpeed(float torque) const { return torque > 0.02f ? loss_ * torque + limits_.brakeWatts / torque : 1e3f; }
  float amps() const { return amps_; }              // calculated from torque and speed: the motor does not report it over CAN
  float allowedAmps() const;
  float usedCharge() const { return charge_; }

 private:
  SupplyLimits limits_;
  float loss_ = 2.2f;               // W of copper and driver heat per (N m)^2 at the output
  float amps_ = 0.0f, charge_ = 0.0f;
};

}  // namespace grip
