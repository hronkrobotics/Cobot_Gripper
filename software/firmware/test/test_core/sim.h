// Simulated gripper for the native tests: stepper, screw, linkage, fingers, object, encoder and 24 V supply.
// One time step is 20 us. It is a model with assumed values, not a measurement.
#pragma once
#include <math.h>
#include <stdint.h>

#include <algorithm>
#include <random>

#include "geometry.h"
#include "hardware.h"
#include "pulses.h"

struct SimConfig {
  // driver and wiring
  int microsteps = 32;
  bool motorReversed = false;      // coils swapped: counting up closes the fingers
  double supply = 24.0;            // V
  // motor: 0.35 N m at 1.7 A, run at 1.2 A peak
  double holdTorque = 0.175;       // N m
  double amps = 1.2;
  double ohms = 2.0, henry = 2.6e-3, emf = 0.146;   // per phase, V s/rad
  double inertia = 7.5e-6;         // kg m2, rotor, coupler and screw
  double detent = 0.015;           // N m, one cycle per full step
  double stepRipple = 0.05;        // full steps, microsteps are not perfectly even
  // friction
  double drag = 0.015;             // N m, bearings and rack guide
  double dragRipple = 0.004;       // N m, once per screw turn
  double viscous = 1.5e-4;         // N m s, magnetic drag of the rotor
  double stiction = 1.2;           // static over sliding friction
  double mu = 0.18;                // nut on screw
  double weight = 3.0;             // N, constant axial load on the rack toward closed
  // encoder
  double ecc1 = 1.5, ecc1Phase = 0.7;    // degrees, once per turn
  double ecc2 = 0.5, ecc2Phase = 2.1;    // degrees, twice per turn
  double noise = 0.6;              // counts, standard deviation
  double readDelay = 0.0003;       // s, age of the angle when it arrives
  double loopDelay = 0.0003;       // s, from the reading to the new step command
  double encoderOffset = 1234.0;   // counts
  // mechanics
  double start = 60.0;             // mm of opening
  double stopStiffness = 3000.0;   // N/mm at the rack ends
  double finger = 50.0;            // N/mm, both fingers in series, measured at the pads
  double play = 0.0;               // mm at the pads, both fingers together: gears, nut and link pins
  double padExtra = 0.0;           // mm, extra thickness of both fingertips together
  double stopError = 0.0;          // mm, the open stop sits further out than designed
  // object between the pads
  double objectWidth = -1.0;       // mm, below 0 = nothing there
  double objectStiffness = 1000.0; // N/mm
  double ringWidth = -1.0;         // mm, inner width of a part gripped from inside
};

class Sim {
 public:
  static constexpr double DT = 20e-6;
  SimConfig c;
  explicit Sim(const SimConfig& cfg = SimConfig(), uint32_t seed = 1) : c(cfg), rng_(seed) {
    rotor_ = static_cast<double>(cg::geo::travelFromOpening(static_cast<float>(c.start + c.padExtra))) / 0.01;
    electricalOffset_ = std::uniform_real_distribution<double>(0, 4)(rng_);
    for (double& a : delay_) a = rotor_;
  }

  // ---- what the board reads ----
  cg::Sensors sensors() {
    cg::Sensors s;
    s.encoderOk = encoderPresent;
    s.encoderRaw = encoderRaw();
    s.encoderStatus = magnetStatus;
    s.encoderGain = 64;
    s.supply = static_cast<float>(c.supply);
    s.stepPos = pulses_.position();
    s.button = button;
    return s;
  }
  uint16_t encoderRaw() {
    const int age = static_cast<int>(c.readDelay / DT);
    const double angle = delay_[(at_ + DELAY - age) % DELAY] * 2.0 * M_PI / 200.0;     // rad of the screw
    double deg = c.ecc1 * sin(angle + c.ecc1Phase) + c.ecc2 * sin(2 * angle + c.ecc2Phase);
    double counts = -(angle * 180 / M_PI + deg) / 360.0 * 4096.0 + c.encoderOffset;   // counts fall while opening
    counts += std::normal_distribution<double>(0, c.noise)(rng_);
    const int64_t n = static_cast<int64_t>(floor(counts));
    return static_cast<uint16_t>(((n % 4096) + 4096) % 4096);
  }

  // ---- step generator, the same code as in the interrupt on the ESP32 ----
  void command(const cg::MotorCmd& m) {
    cmd_ = m;
    pulses_.aim(m.enable ? m.target : pulses_.position(), m.hz, clock_, alarm_);
  }

  void run(double seconds) {
    const int n = static_cast<int>(seconds / DT + 0.5);
    for (int i = 0; i < n; i++) stepOnce();
  }

  // The board restarts: driver off, step count from 0, and the driver begins at another place in its cycle.
  void restart() {
    cmd_ = cg::MotorCmd();
    pulses_ = cg::StepPulses();
    clock_ = alarm_ = 0;
    electricalOffset_ = std::uniform_real_distribution<double>(0, 4)(rng_);
  }

  // ---- truth ----
  double travel() const { return rotor_ * 0.01; }                       // mm of rack
  double opening() const { return static_cast<double>(cg::geo::openingFromTravel(static_cast<float>(travel()))) - c.padExtra; }
  double padOpening() const { return pads_; }                           // the same with the play of the gears
  double padForce() const { return padForce_; }                         // N on each pad
  double maxPadForce = 0.0;                                             // since reset by the test
  double speed() const { return omega_; }
  double openingSpeed() const { return omega_ / M_PI * static_cast<double>(cg::geo::gain(static_cast<float>(travel()))); }  // mm/s
  double field() const { return field_; }
  double rotorSteps() const { return rotor_; }
  bool powered() const { return cmd_.enable && c.supply > 8.0; }
  double maxOpeningSpeed = 0.0;
  double motion = 0.0;                                                  // full steps moved in total
  double time = 0.0;

  int32_t steps() const { return pulses_.position(); }
  double push = 0.0;                                                    // N on the rack toward open, set by a test

  bool encoderPresent = true;
  bool button = false;
  uint8_t magnetStatus = 0x20;

 private:
  static constexpr int DELAY = 64;
  std::mt19937 rng_;
  cg::MotorCmd cmd_;
  cg::StepPulses pulses_;
  uint64_t clock_ = 0, alarm_ = 0;      // counts of the step timer
  double electricalOffset_ = 0.0;
  double field_ = 0.0;             // full steps
  double rotor_ = 0.0;             // full steps, 0 = nominal closed
  double omega_ = 0.0;             // rad/s
  double padForce_ = 0.0;
  double pads_ = 0.0;              // mm, friction holds the loose fingers where they are until the teeth push them
  double delay_[DELAY] = {};
  int at_ = 0;

  void stepOnce() {
    clock_ += static_cast<uint64_t>(DT * cg::StepPulses::TICKS_HZ + 0.5);
    while (pulses_.waiting() && alarm_ <= clock_) pulses_.fire(alarm_, alarm_);
    const double sign = c.motorReversed ? -1.0 : 1.0;
    field_ = sign * pulses_.position() / c.microsteps + electricalOffset_;

    // forces on the rack, positive toward open
    const float s = static_cast<float>(travel());
    const double gain = static_cast<double>(cg::geo::gain(s));
    const double open = opening(), loose = 0.5 * c.play;
    pads_ = std::min(std::max(pads_, open - loose), open + loose);
    double axial = push - c.weight;
    padForce_ = 0.0;
    const double width = c.objectWidth >= 0.0 ? c.objectWidth : 0.0;
    const double k = c.objectWidth >= 0.0 ? 1.0 / (1.0 / c.finger + 1.0 / c.objectStiffness) : c.finger;
    if (open + loose < width) {
      padForce_ = k * (width - open - loose);
      axial += padForce_ * gain / 0.9;
    }
    if (c.ringWidth >= 0.0 && open - loose > c.ringWidth) {
      padForce_ = c.finger * (open - loose - c.ringWidth);
      axial -= padForce_ * gain / 0.9;
    }
    const double top = static_cast<double>(cg::params::RACK_TRAVEL + cg::params::OPEN_STOP_GAP) + c.stopError;
    const double bottom = static_cast<double>(-cg::params::CLOSED_FREE);
    if (travel() > top) axial -= c.stopStiffness * (travel() - top);
    if (travel() < bottom) axial += c.stopStiffness * (bottom - travel());
    if (padForce_ > maxPadForce) maxPadForce = padForce_;

    // torques on the rotor
    double torque = -c.viscous * omega_ - c.detent * sin(2 * M_PI * rotor_);
    if (powered()) {
      const double electrical = fabs(omega_) * 50.0;
      const double volts = hypot(c.amps * c.ohms + c.emf * fabs(omega_), electrical * c.henry * c.amps);
      const double fade = volts > c.supply ? c.supply / volts : 1.0;
      const double f = field_ + c.stepRipple * sin(2 * M_PI * field_);
      torque += c.holdTorque * fade * sin(0.5 * M_PI * (f - rotor_));
    }
    const double lambda = atan(2.0 / (M_PI * 7.0)), phi = atan(c.mu / cos(M_PI / 12));
    const double ideal = 2.0 / (2 * M_PI) * 1e-3;                                  // N m per N without friction
    torque += axial * ideal;
    const double rub = 0.0035 * tan(phi + lambda) - ideal;
    const double friction = c.drag + c.dragRipple * sin(rotor_ * 2 * M_PI / 200.0) + rub * fabs(axial);

    if (omega_ == 0.0) {
      if (fabs(torque) > friction * c.stiction)
        omega_ = (torque - copysign(friction, torque)) * DT / c.inertia;
    } else {
      const double next = omega_ + (torque - copysign(friction, omega_)) * DT / c.inertia;
      omega_ = (next * omega_ <= 0.0 && fabs(torque) < friction * c.stiction) ? 0.0 : next;
    }
    const double moved = omega_ * DT / (0.5 * M_PI) * 50.0;
    rotor_ += moved;
    motion += fabs(moved);
    const double v = fabs(openingSpeed());
    if (v > maxOpeningSpeed) maxOpeningSpeed = v;
    at_ = (at_ + 1) % DELAY;
    delay_[at_] = rotor_;
    time += DT;
  }
};
