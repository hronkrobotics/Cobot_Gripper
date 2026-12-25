#include "bench.h"

#include <string.h>

#include "gripper_params.h"

namespace cg {

constexpr uint32_t SAMPLE_MS = 10;
constexpr uint32_t SETTLE_MS = 250;          // after a stop, the motor is still on: read the final lead
constexpr float STOPS[] = {120.0f, 90.0f, 60.0f, 30.0f, 10.0f, 30.0f, 60.0f, 90.0f, 120.0f, params::STROKE};

static uint8_t byteOf(int percent) { return static_cast<uint8_t>((percent * 255 + 50) / 100); }

// The moves of each plan. Every plan starts fully open.
bool Bench::plan(int i, Move& m) const {
  static const int LEVELS[] = {25, 50, 75, 100};
  switch (plan_) {
    case Plan::SPEED:                        // full strokes, nothing between the pads
      if (i >= 6) return false;
      m = Move{i % 2 ? params::STROKE : 0.0f, 25 << (i / 2), 50, false};
      return true;
    case Plan::POSITION:                     // five stops from both sides
      if (i >= 10) return false;
      m = Move{STOPS[i], 50, 50, i < 9};
      return true;
    case Plan::GRIP:                         // the same part or force gauge at four forces
      if (i >= 8) return false;
      m = Move{i % 2 ? params::STROKE : 0.0f, i % 2 ? 50 : speed_, LEVELS[i / 2], i % 2 == 0};
      return true;
    case Plan::CYCLE:
      if (i >= 2 * number_) return false;
      m = Move{i % 2 ? params::STROKE : 0.0f, 100, 50, false};
      return true;
    default:
      return false;
  }
}

bool Bench::start(const char* name, long number) {
  static const char* const NAMES[] = {"", "speed", "position", "grip", "cycle", "heat"};
  for (int i = 1; i < 6; i++) {
    if (strcmp(name, NAMES[i]) != 0) continue;
    plan_ = static_cast<Plan>(i);
    phase_ = Phase::START;
    logMs_ = 0;
    index_ = 0;
    speed_ = static_cast<int>(clamp(number, 1L, 100L));                    // grip: closing speed in percent
    if (plan_ == Plan::GRIP && number <= 0) speed_ = 50;
    number_ = number > 0 ? number : (plan_ == Plan::HEAT ? 30 : 100);       // minutes or cycles
    Line l("# bench ");
    out_.print(l.s(name).s(", motor ").n(settings_[S_AMPS]).s(" mA, supply ").f(gripper_.supply(), 1).s(" V").str());
    header(true);
    started_ = gripper_.milliseconds();
    if (plan_ == Plan::HEAT) {               // fully closed, motor on, one sample every second
      move_ = Move{0.0f, 50, 100, false};
      from_ = gripper_.opening();
      next_ = started_;
      gripper_.keepOn(true);
      out_.print("# the motor stays on. Measure its case now and then and type: r 41.5");
      phase_ = Phase::HEAT;
      go(0.0f, 50, 100);
    } else {
      go(params::STROKE, 50, 50);
    }
    return true;
  }
  return false;
}

void Bench::go(float mm, int speed, int force) {
  gripper_.moveTo(mm, byteOf(speed), byteOf(force));
  commands_ = gripper_.commandCount();
}

void Bench::stop(const char* why) {
  if (!running()) return;
  plan_ = Plan::NONE;
  gripper_.keepOn(false);
  if (gripper_.commandCount() == commands_) gripper_.stop();
  Line l("# bench ");
  out_.print(l.s(why).str());
}

void Bench::header(bool moves) {
  out_.print("s,t_s,move,target_mm,speed,force,opening_mm,lead_steps,current_ma,contact,fault,force_n,supply_v,temp_c");
  if (moves) out_.print("m,move,from_mm,target_mm,speed,force,seconds,end_mm,error_mm,lead_max,lead_end,contact,reading,note");
}

void Bench::log(int everyMs) {
  logMs_ = everyMs;
  if (everyMs <= 0) return;
  started_ = next_ = gripper_.milliseconds();
  header(false);
}

void Bench::sample() {
  const Gripper& g = gripper_;
  const bool move = running();
  const Command& c = g.lastCommand();
  Line l("s,");
  l.f(static_cast<float>(g.milliseconds() - started_) * 0.001f, 3).s(",").n(move ? index_ + 1 : 0).s(",");
  l.f(move ? move_.mm : g.targetOpening(), 1).s(",");
  l.n(move ? move_.speed : c.speed * 100 / 255).s(",").n(move ? move_.force : c.force * 100 / 255).s(",");
  l.f(g.opening(), 2).s(",").f(g.axis().lead(), 3).s(",").n(lroundf(g.current() * 1000.0f)).s(",");
  l.n(static_cast<long>(g.contact())).s(",").n(static_cast<long>(g.fault())).s(",").f(g.force(), 1).s(",");
  l.f(g.supply(), 2).s(",").f(g.motorTemperature(), 1);
  out_.print(l.str());
}

void Bench::summary(const char* reading) {
  const Gripper& g = gripper_;
  Line l("m,");
  l.n(index_ + 1).s(",").f(from_, 2).s(",").f(move_.mm, 1).s(",").n(move_.speed).s(",").n(move_.force).s(",");
  l.f(seconds_, 3).s(",").f(g.opening(), 2).s(",").f(g.opening() - move_.mm, 2).s(",").f(leadMax_, 3).s(",");
  l.f(g.axis().enabled() ? g.axis().lead() : g.heldLead(), 3).s(",").n(static_cast<long>(g.contact())).s(",");
  l.s(reading).s(",");
  out_.print(l.str());
}

void Bench::nextMove() {
  if (!plan(index_, move_)) {
    out_.print("# bench done");
    plan_ = Plan::NONE;
    return;
  }
  from_ = gripper_.opening();
  leadMax_ = 0.0f;
  finished_ = false;
  started_ = next_ = gripper_.milliseconds();
  go(move_.mm, move_.speed, move_.force);
  phase_ = Phase::MOVE;
}

void Bench::answer(const char* text) {
  if (phase_ == Phase::PLACE) {
    nextMove();
  } else if (phase_ == Phase::HEAT) {
    seconds_ = static_cast<float>(gripper_.milliseconds() - started_) * 0.001f;
    summary(text);
    index_++;
  } else if (phase_ == Phase::ASK) {
    summary(text);
    index_++;
    nextMove();
  }
}

void Bench::tick() {
  const uint32_t now = gripper_.milliseconds();
  if (!running()) {
    if (logMs_ > 0 && static_cast<int32_t>(now - next_) >= 0) {
      next_ += static_cast<uint32_t>(logMs_);
      sample();
    }
    return;
  }
  if (!gripper_.ready()) return stop("stopped, the gripper is not ready");
  if (gripper_.commandCount() != commands_) return stop("stopped by another command");

  const bool arrived = gripper_.contact() != Contact::MOVING;
  switch (phase_) {
    case Phase::START:
      if (!arrived || now - started_ < SETTLE_MS) break;
      if (plan_ == Plan::GRIP) {
        out_.print("# put the part or the force gauge between the pads, then type: r");
        phase_ = Phase::PLACE;
      } else {
        nextMove();
      }
      break;

    case Phase::MOVE:
      if (plan_ != Plan::CYCLE && static_cast<int32_t>(now - next_) >= 0) {
        next_ += SAMPLE_MS;
        sample();
      }
      leadMax_ = max2(leadMax_, fabsf(gripper_.axis().lead()));
      if (!arrived) {
        finished_ = false;
        break;
      }
      if (!finished_) {
        finished_ = true;
        stopped_ = now;
        seconds_ = static_cast<float>(now - started_) * 0.001f;
      }
      if (now - stopped_ < SETTLE_MS) break;
      if (move_.ask) {
        Line l("# move ");
        l.n(index_ + 1).s(": gripper says ").f(gripper_.opening(), 2).s(" mm and about ").f(gripper_.force(), 0);
        out_.print(l.s(" N. Type your reading: r 12.3").str());
        phase_ = Phase::ASK;
        break;
      }
      summary("");
      index_++;
      nextMove();
      break;

    case Phase::HEAT:
      if (static_cast<int32_t>(now - next_) >= 0) {
        next_ += 1000;
        sample();
      }
      if ((now - started_) / 60000u >= static_cast<uint32_t>(number_)) stop("done");
      break;

    case Phase::PLACE:
    case Phase::ASK:
      break;
  }
}

}  // namespace cg
