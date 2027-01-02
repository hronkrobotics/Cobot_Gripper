// Numbers for the tests that need the real control code: how the gripper stops, gives way, how long a stroke takes, contact peaks, currents, a power cut.
// Uses the simulated gripper of software/firmware_ak/test/plant.h. Simulated, nothing was measured.
// dev/tests/update_expected.py builds and runs it. Every line it prints: gripper,name,value
#include <cstdio>
#include <cstring>

#include "plant.h"

namespace {

const char* who = "";
void say(const char* name, double value) { printf("%s,%s,%.4f\n", who, name, value); }
void say(const char* name, double at, double value) { printf("%s,%s_%g,%.4f\n", who, name, at, value); }

struct Hand {                                 // a homed gripper
  grip::Tuning t;
  sim::Plant p;
  double homing = 0;                          // s
  Hand(const sim::World& w, double brakeWatts, bool gentle = true) : t(make(brakeWatts, gentle)), p(w, t, 0.5) {
    p.run(50);
    p.c().home();
    while (p.c().state() != grip::State::READY && homing < 40) { p.run(10); homing += 0.01; }
    if (p.c().state() != grip::State::READY) { printf("%s,failed,1\n", who); std::exit(1); }
    p.run(1500);
  }
  static grip::Tuning make(double watts, bool gentle) {
    grip::Tuning t;
    t.supply.brakeWatts = static_cast<float>(watts);
    if (!gentle) t.peakPerSpeed = 1e-4f;      // the firmware would drive slower when it does not know the width
    return t;
  }
  void go(double opening, double speed, double force = 60) { p.c().goTo({static_cast<float>(opening), static_cast<float>(speed), static_cast<float>(force), -1.0f, true}); }
  void go(double opening, double speed, double force, int ms) { go(opening, speed, force); p.run(ms); }
};

void run(sim::World w) {
  w.steps = 20;
  const grip::Tuning base;
  const double board = base.supply.brakeWatts;                          // 2 W go into the electronics, BRAKE_WATTS 0
  const double most = w.gripper->parks() ? 120 : 130, closed = w.gripper->meetAt, full = w.gripper->gearing.maxOpening();
  {
    Hand h(w, board);
    say("homing_s", h.homing);
    say("after_homing_mm", h.p.opening());
    say("friction_Nm", h.p.c().calibration().friction);
    double lost = 0, stop = 0;
    for (double friction : {1.0, 1.5}) {
      sim::World f = w;
      f.rotorFriction *= friction;
      f.jawDrag *= friction;
      Hand k(f, board);
      for (double at : {30.0, 60.0, 100.0}) {
        k.go(at + 30, 50, 60, 2500); k.go(at, 50, 60, 2500);
        const double closing = k.p.opening() - at;
        k.go(at - 30, 50, 60, 2500); k.go(at, 50, 60, 2500);
        lost += std::fabs(closing - (k.p.opening() - at)) / 6;
        stop = std::max({stop, std::fabs(closing), std::fabs(k.p.opening() - at)});
      }
    }
    say("lost_motion_mm", lost);
    say("stop_error_mm", stop);
    for (double at : {10.0, 70.0, 130.0}) {
      h.go(at, 50, 60, 3000);
      const double spring = w.gripper->gearing.spring(w.gripper->gearing.angle(static_cast<float>(at)));
      // a pull on one finger loads the motor like its share of it on all
      const auto pull = [&](double from, double to) { for (int i = 0; i <= 500; i++) { h.p.w.springScale = 1 + (from + (to - from) * i / 500) / (2 * w.gripper->gearing.pairs()) / spring; h.p.run(2); } };
      pull(0, 50); pull(50, 0);
      const double a = h.p.opening();
      pull(0, 50);
      say("gives_way_50N_mm", at, (a - h.p.opening()) / 2);
      pull(50, 0);
    }
  }
  for (int watts : {0, 1}) {                  // BRAKE_WATTS in board.h: 0 until the brake has passed its test, then 1
    Hand h(w, board + watts);
    const char* name = watts ? "_brake1" : "";
    char text[40];
    for (double pct : {25.0, 50.0, 100.0}) {
      const auto timed = [&](double to) {
        h.go(to, pct * 1.25, 50);
        int ms = 0;
        double peak = 0, brake = 0;
        while (std::fabs(h.p.opening() - std::max(to, closed)) > 0.7 && ms < 9000) { h.p.run(1); ms++; peak = std::max(peak, h.p.peakAmps); brake = std::max(brake, static_cast<double>(h.p.brakeAmps())); }
        h.p.run(1500);
        if (pct == 100) {
          snprintf(text, sizeof text, "%s_brake_A%s", to > 70 ? "open" : "close", name); say(text, brake);
          snprintf(text, sizeof text, "%s_peak_A%s", to > 70 ? "open" : "close", name); say(text, peak);
        }
        h.p.peakAmps = 0;
        return ms / 1000.0;
      };
      h.go(0, 100, 50, 3000);
      h.p.peakAmps = 0;
      { const double s = timed(full); snprintf(text, sizeof text, "open_s%s", name); say(text, pct, s); }
      { const double s = timed(0); snprintf(text, sizeof text, "close_s%s", name); say(text, pct, s); }
    }
  }
  for (double speed : {25.0, 50.0, 100.0}) {  // 10 N asked, hard block of 40 mm as in the Force Block. Six touch moments
    double worst = 0, mean = 0;
    for (int i = 0; i < 6; i++) {
      Hand h(w, 1000, false);
      h.go(100, 50, 60, 2500);
      h.p.w.part = 40 + 0.083 * i;
      h.p.peakForce = 0;
      h.go(0, speed, 10, 5000);
      worst = std::max(worst, h.p.peakForce);
      mean += h.p.peakForce / 6;
    }
    say("peak_worst_N", speed, worst);
    say("peak_mean_N", speed, mean);
  }
  {
    Hand h(w, board);
    h.go(80, 50, 60, 2500);
    h.p.w.part = 40;
    for (double force : {50.0, 70.0, 45.0}) {
      h.go(0, 50, force, 5000);
      double amps = 0;
      for (int i = 0; i < 500; i++) { h.p.run(1); amps += h.p.amps / 500; }
      say("hold_A", force, amps);
      say("hold_Nm", force, std::fabs(h.p.torque));
      h.go(80, 50, 60, 2500);
    }
  }
  if (w.gripper->gearing.pairs() > 1) {       // OLGA Iris is weaker, its tests hold 20 N on a part of 50 mm
    Hand h(w, board);
    h.go(80, 50, 60, 2500);
    h.p.w.part = 50;
    h.go(0, 50, 20, 5000);
    double amps = 0;
    for (int i = 0; i < 500; i++) { h.p.run(1); amps += h.p.amps / 500; }
    say("hold_A", 20, amps);
    say("hold_Nm", 20, std::fabs(h.p.torque));
    const double tries[2][2] = {{50, 15}, {10, 24}};                    // T16: part in mm, force asked in N. When the motor stops, its bent fingers spring open for a moment
    for (const auto& q : tries) {
      Hand k(w, board);
      k.go(q[0] + 40, 50, 60, 2500);
      k.p.w.part = q[0];
      k.go(0, 50, q[1], 4000);
      say("cut_before_N", q[0], k.p.padForce);
      k.p.cutPower();
      int loose = 0;
      double least = 1000;
      for (int ms = 0; ms < 1000; ms++) { k.p.run(1); loose += k.p.padForce < 0.5; least = std::min(least, k.p.padForce); }
      say("cut_loose_ms", q[0], loose);
      say("cut_least_N", q[0], least);
    }
  }
  for (double force : {15.0, 25.0, 45.0, 70.0}) {     // power cut with a part of 40 mm
    Hand h(w, board);
    h.go(80, 50, 60, 2500);
    h.p.w.part = 40;
    h.go(0, 50, force, 4000);
    h.p.cutPower();
    h.p.run(3000);
    say("after_cut_N", force, h.p.padForce);
  }
  {                                           // 100 N for ten minutes, right after power on
    Hand h(w, board);
    h.go(80, 50, 60, 2500);
    h.p.w.part = 40;
    h.go(0, 50, 100, 4000);
    int seconds = 4;
    while (h.p.c().heatUsed() < h.t.heatWarn && seconds < 600) { h.p.run(1000); seconds++; }
    say("heat_warning_min", seconds / 60.0);
    h.p.run(1000 * (600 - seconds));
    say("after_10min_N", h.p.padForce);
  }
  {                                           // the CAN plug comes out while the fingers close. What the motor does then is assumed: it lets go after 0.1 s
    sim::World b = w;
    b.motorTimeout = 100;
    Hand h(b, board);
    h.go(100, 50, 60, 2500);
    h.go(0, 50, 20, 600);
    h.p.canUp = false;
    const double from = h.p.opening();
    h.p.run(100);
    say("can_out_way_mm", (from - h.p.opening()) / 2);
    int ms = 0;
    double fast = 0;
    while (h.p.opening() > closed && ms < 5000) { h.p.run(1); ms++; fast = std::max(fast, -h.p.fingerSpeed()); }
    say("can_out_mm_s", fast);
  }
  for (double volts : {2.0, 3.0, 4.0}) {      // power cut with open fingers. The brake transistor conducts 2 to 4 V above the robot side
    sim::World b = w;
    b.brakeVolts = volts;
    Hand h(b, board);
    h.go(most, 50, 60, 5000);
    h.p.cutPower();
    int ms = 0;
    double fast = 0, amps = 0;
    while (h.p.opening() > closed && ms < 5000) { h.p.run(1); ms++; fast = std::max(fast, -h.p.fingerSpeed()); amps = std::max(amps, static_cast<double>(h.p.brakeAmps())); }
    say("cut_open_s", volts, ms / 1000.0);
    say("cut_open_mm_s", volts, fast);
    say("cut_open_A", volts, amps);
  }
  say("impossible", sim::Machine::impossible);  // must be 0: a part that appears where the fingers are already, as no real part can
}

}  // namespace

int main() {
  who = "rail";
  run(sim::World{});
  who = "link";
  run(sim::linkWorld());
  who = "iris";
  run(sim::irisWorld());
}
