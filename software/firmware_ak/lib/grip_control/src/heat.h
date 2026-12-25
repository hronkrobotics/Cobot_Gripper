// How warm the motor is, from its torque and from the temperature that its driver reports. The motor sits in a closed plastic body.
//
// A steady torque T warms the motor by an amount that grows with T x T. So "warm" is counted in (N m)^2: it creeps from where it is to
// T x T, with one time constant of about 40 minutes. The limit is the square of the torque that may stay for ever. The three numbers
// come from the motion file of the gripper, calculated, not measured.
//
// ASSUMED after power on: warm as after hours with heatWarm, 1.0 N m. A motor that is hotter shows it in the temperature of its driver.
#pragma once

namespace grip {

class Heat {
 public:
  void setup(float forEver, float warm, float time) {
    limit_ = forEver * forEver;
    time_ = time;
    warm_ = warm * warm;
  }
  // Once for every control tick of 1 ms. The sum is done once a second: smaller steps would drown in the rounding of a float.
  void tick(float torque) {
    sum_ += torque * torque;
    if (++count_ < 1000) return;
    add(sum_ * 0.001f, 1.0f);
    sum_ = 0.0f;
    count_ = 0;
  }
  void add(float squared, float seconds) {
    warm_ += (squared - warm_) * seconds / time_;
    warm_ = warm_ < 1.5f * limit_ ? warm_ : 1.5f * limit_;
  }
  // 0 = cold, 1 = as warm as it may get. The driver reports the start of its own hot range at 1.
  float used(float driverCelsius) const {
    const float own = warm_ / limit_, driver = (driverCelsius - ROOM) / (DRIVER_WARM - ROOM);
    return own > driver ? own : driver;
  }
  static constexpr float ROOM = 25.0f, DRIVER_WARM = 65.0f;      // C

 private:
  float limit_ = 1.0f, time_ = 1200.0f, warm_ = 0.0f, sum_ = 0.0f;
  int count_ = 0;
};

}  // namespace grip
