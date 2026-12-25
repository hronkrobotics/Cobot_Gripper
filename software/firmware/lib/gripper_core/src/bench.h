// Test runs for characterization. They print CSV, one stream for samples and moves:
//   s,...  a sample every 10 ms while the fingers move
//   m,...  one line at the end of every move
//   # ...  remarks
// The columns and test plans are the same as in the host tool, so its plots work with this data.
#pragma once
#include "gripper.h"
#include "text.h"

namespace cg {

class Bench {
 public:
  Bench(Gripper& gripper, Settings& settings, Port& out) : gripper_(gripper), settings_(settings), out_(out) {}

  bool start(const char* plan, long number);   // false: unknown plan
  void stop(const char* why);
  bool running() const { return plan_ != Plan::NONE; }
  void answer(const char* text);               // what the user measured, or an empty line to go on
  void tick();

  // Log without a test run. 0 = off.
  void log(int everyMs);
  bool logging() const { return logMs_ > 0; }

 private:
  enum class Plan : uint8_t { NONE, SPEED, POSITION, GRIP, CYCLE, HEAT };
  enum class Phase : uint8_t { START, PLACE, MOVE, ASK, HEAT };
  struct Move {
    float mm;
    int speed, force;      // percent
    bool ask;
  };
  Gripper& gripper_;
  Settings& settings_;
  Port& out_;
  Plan plan_ = Plan::NONE;
  Phase phase_ = Phase::START;
  Move move_{};
  int index_ = 0, logMs_ = 0, speed_ = 50;
  long number_ = 0;
  uint32_t started_ = 0, stopped_ = 0, next_ = 0, commands_ = 0;
  float from_ = 0.0f, seconds_ = 0.0f, leadMax_ = 0.0f;
  bool finished_ = false;

  bool plan(int index, Move& m) const;
  void go(float mm, int speed, int force);
  void nextMove();
  void header(bool moves);
  void sample();
  void summary(const char* reading);
};

}  // namespace cg
