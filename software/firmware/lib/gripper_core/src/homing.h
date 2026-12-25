// Activation: learns everything the axis needs to know, one small step per millisecond.
//
//  1 probe       a few steps each way: microstep ratio and motor direction from the encoder
//  2 find stop   open slowly with a low lead limit until the hard stop, then pull the screw loose with full torque.
//                With a dry screw it can jam there
//  3 shuttle     one turn each way at constant speed: encoder error table, zero lead, friction
//  4 slow        the same turn slower, separates friction from the reading delay of the encoder. Then a few steps
//                each way at a crawl: the largest lead there is what the motor needs to get over its own uneven steps
//  5 close       until the pads touch, back off 2 mm, touch again very slowly and press twice as hard:
//                a straight line through both presses gives the point where the force starts
//  6 back off    1 mm open, done
#pragma once
#include "axis.h"
#include "motor.h"

namespace cg {

enum class HomingError : uint8_t {
  NONE = 0,
  NO_MOTION,      // steps sent, encoder does not move
  RATIO,          // steps and encoder do not fit any usable microstep setting
  NO_STOP,        // travelled further than the gripper is long
  BLOCKED,        // lost steps while calibrating
  CLOSED_EARLY,   // pads touch far from closed, something is between them
  TIMEOUT
};

class Homing {
 public:
  struct Setup {
    enum class Mode : uint8_t { ACTIVATE, OPEN_ONLY, CLOSE_ONLY };   // the last two stop at the end of the travel
    Mode mode = Mode::ACTIVATE;
    float speed = 60.0f;          // mm/s of opening. The way to the hard stop goes at 3/4 of it
    float force = 6.0f;           // N, first press when closing, the second press is twice that
    float closedMax = 30.0f;      // mm, closed contact must be below this opening of standard fingers
    int firstDirection = 1;       // direction that opened the fingers last time
  };
  struct Result {
    float closed = 0.0f;          // mm of rack where the pads start to touch
    float tableSpread = 0.0f;     // full steps, difference between the two calibration passes
    float encoderError = 0.0f;    // full steps, size of the encoder error that was removed
  };

  void start(Axis& axis, MotorModel& motor, const Setup& setup);
  bool tick(Axis& axis, MotorModel& motor);     // true while running
  HomingError error() const { return error_; }
  const Result& result() const { return result_; }
  const char* stepName() const;
  bool stopFound() const { return step_ >= Step::LOOSEN && setup_.mode == Setup::Mode::ACTIVATE; }

 private:
  enum class Step : uint8_t {
    SETTLE, WIGGLE, PROBE, RETURN, FIND_STOP, LOOSEN, SHUTTLE_CLOSE, SHUTTLE_OPEN, SLOW, CRAWL_CLOSE, CRAWL_OPEN,
    CLOSE, RETREAT, TOUCH, PRESS, BACK_OFF, DONE
  };
  Setup setup_;
  Result result_;
  HomingError error_ = HomingError::NONE;
  Step step_ = Step::DONE;
  int ms_ = 0, total_ = 0, limit_ = 0, tries_ = 0, direction_ = 1, samples_ = 0;
  int32_t count0_ = 0, step0_ = 0, half_ = 0;
  float stop_ = 0.0f, contact_ = 0.0f, gave_ = 0.0f, drag_ = 0.0f, sum_ = 0.0f, last_ = 0.0f, peak_ = 0.0f, acceleration_ = 0.0f;
  bool fitting_ = false;
  TurnFit closing_, opening_;

  void go(Step s) {
    step_ = s;
    ms_ = 0;
  }
  bool fail(HomingError e);
  void closeTo(Axis& axis, float speed);
  void openBy(Axis& axis, float mm);
  float rackSpeed(float opening, float s) const;
};

}  // namespace cg
