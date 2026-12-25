// Closed loop stepper axis, called every millisecond.
//
// Positions are in motor full steps, positive opens the fingers. 1 full step = 0.01 mm of rack.
//   field: where the driver points the motor, known from the steps sent
//   rotor: where the screw really is, known from the encoder
//   lead = field - rotor. It sets the torque, so limiting the lead limits the force.
#pragma once
#include <math.h>

#include "encoder.h"
#include "gripper_params.h"
#include "hardware.h"
#include "planner.h"

// Most step pulses per second that the board can send. platformio.ini sets less for the slower ESP32-C3.
#ifndef GRIPPER_STEP_RATE
#define GRIPPER_STEP_RATE 80000
#endif

namespace cg {

constexpr float MM_PER_STEP = params::SCREW_LEAD / STEPS_PER_TURN;     // 0.01 mm of rack travel per full step

class Axis {
 public:
  static constexpr float DT = 0.001f;
  static constexpr float MAX_LEAD = 0.9f;        // 99 % of the hold torque, with some room before the peak
  static constexpr float MAX_STEP_RATE = GRIPPER_STEP_RATE;

  // Found by homing.
  float ratio = 32.0f;        // microsteps per full step
  int direction = 1;          // +1: counting up opens the fingers
  float delay = 0.0004f;      // s, age of the encoder reading
  float friction = 0.1f;      // lead while running free
  float needed = 0.2f;        // lead that keeps it moving at any place, even slowly, with uneven microsteps
  Encoder encoder;

  void start(const Sensors& in);
  void measure(const Sensors& in);
  void command(MotorCmd& out);

  void setEnabled(bool on);
  bool enabled() const { return enabled_; }

  // Closed loop motion. Targets in full steps, speed in full steps/s.
  // Nothing counts as contact until the rotor has moved blind steps, used to let go of a part.
  void moveTo(float target, float speed, float acceleration, float blind = 0.0f);
  // Another target further on the same way. What is known about contact stays, so targets may come in a stream.
  void retarget(float target, float speed, float acceleration);
  void setSpeed(float speed);                // at most what the step pulses can do
  void setLimits(float opening, float closing, bool strict = false);   // strict: also before anything is touched
  void halt();                               // brake, then hold
  void freeze();                             // hold the field where it is now
  // Open loop, only used to find the microstep ratio.
  void jog(int32_t microsteps, float hz);
  bool jogging() const { return jogging_; }
  int32_t stepPos() const { return stepPos_; }

  void setDrive(float microsteps, int dir);  // result of the probe, zero lead is here
  void setTravel(float mm);                  // the rack is here now
  void shiftTravel(float mm);                // everything moves by this much
  void calibrate(const TurnError& e, float zero);   // new encoder table, and the lead that means no torque
  void shiftLead(float by);                  // redefine zero lead
  void zeroLead() { shiftLead(field_ - rotorNow_); }
  void track(bool on) { tracking_ = on; }    // let zero lead follow slowly, used before the encoder is calibrated
  void openLoop(bool on) { openLoop_ = on; } // no lead limits, used to calibrate the encoder
  void rewrap();                             // the torque repeats every 4 full steps, use the nearest zero

  float rotor() const { return rotorNow_; }
  float field() const { return field_; }
  float target() const { return target_; }
  float velocity() const { return velocity_; }          // of the rotor
  float plannedSpeed() const { return planner_.vel(); }
  float travel() const { return rotorNow_ * MM_PER_STEP; }   // mm
  float lead() const { return lead_; }                  // filtered, 0 with the driver off
  float rawLead() const { return field_ - rotorNow_; }
  float meanLead() const { return leadMean_; }          // without the ripple of steps and ringing
  float damping() const { return damp_; }
  float limitOpening() const { return limitOpening_; }
  float limitClosing() const { return limitClosing_; }
  bool touching() const { return touching_; }           // more load than friction, moving slowly on
  bool touched() const { return touching_ || sameTouch(); }        // the same, also just after a stop
  float touchedAt() const { return touched() ? touchedAt_ : rotorNow_; }   // where that began
  bool pushing() const { return pushing_ > 0.8f; }      // the lead sits at its limit
  bool still() const { return still_; }                 // no rotor motion for 64 ms
  bool creeping() const { return touching_ && slow_; }  // hardly moves on against something, at the limit of the lead
  bool arrived() const { return arrived_ >= 10; }       // the field is at the target and the rotor follows
  int slips() const { return slips_; }                  // since the last moveTo()
  uint32_t totalSlips() const { return totalSlips_; }
  int missedReads() const { return missed_; }           // ms since the last good encoder reading

 private:
  static constexpr int HISTORY = 16;                    // 16 samples, 4 ms apart
  static constexpr int RING = 6;                        // ms, one period of the rotor ringing in the field
  static constexpr int WINDOW = 40;                     // ms, longest mean of the lead
  static constexpr int RESERVE = 3;                     // ms that the pulses run on if the loop is late
  Planner planner_;
  float target_ = 0.0f, speed_ = 0.0f, acceleration_ = 1.0f, blind_ = 0.0f, startAt_ = 0.0f;
  float limitOpening_ = MAX_LEAD, limitClosing_ = MAX_LEAD;
  float rotorRef_ = 0.0f, fieldRef_ = 0.0f;
  int32_t stepRef_ = 0, stepPos_ = 0;
  float r0_ = 0.0f, r1_ = 0.0f, r2_ = 0.0f;             // last three rotor readings
  float rotorNow_ = 0.0f, smooth_ = 0.0f, velocity_ = 0.0f;
  float field_ = 0.0f, fieldBefore_ = 0.0f, lead_ = 0.0f, leadBefore_ = 0.0f, pushing_ = 0.0f;
  float leads_[WINDOW] = {}, leadMean_ = 0.0f;
  float damp_ = 0.0f, away_ = 0.0f, base_ = 0.0f, touchedAt_ = 0.0f, freeAt_ = 0.0f;
  int leadAt_ = 0;
  float history_[HISTORY] = {};
  int historyAt_ = 0, historyFill_ = 0;
  int arrived_ = 0, slips_ = 0, missed_ = 0, late_ = 0, loaded_ = 0, touchMs_ = 0;
  uint32_t totalSlips_ = 0, tick_ = 0;
  int32_t jogTarget_ = 0;
  float jogHz_ = 0.0f;
  bool enabled_ = false, jogging_ = false, tracking_ = false, openLoop_ = false, still_ = false, slow_ = false,
       touching_ = false, strict_ = false, apart_ = false;

  float place(float rotor, float before);
  void restartHistory();
  void restartLead();
  void averageLead(float lead);
  void lookForContact(float limit, bool opening);
  bool sameTouch() const { return fabsf(rotorNow_ - freeAt_) < 10.0f; }   // the load only dipped for a moment
  void damp();
};

}  // namespace cg
