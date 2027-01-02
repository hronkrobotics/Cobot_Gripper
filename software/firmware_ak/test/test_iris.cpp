// OLGA Iris, three fingers on one motor: what the two-finger hands do not test. Everything is simulated, nothing was measured.
#include "rig.h"
#include "check.h"
#include "plant.h"
using namespace grip;
using sim::Plant;
using sim::World;

namespace {
constexpr double RPM = 60 / (2 * M_PI);
constexpr const Gripper* ALL[] = {&RAIL, &LINK, &IRIS};
World worldFor(const Gripper& g) { return &g == &LINK ? sim::linkWorld() : &g == &IRIS ? sim::irisWorld() : World{}; }
const sim::Mechanics& drawn(const Gripper& g) { return &g == &LINK ? sim::LINK : &g == &IRIS ? sim::IRIS : sim::RAIL; }

bool stands(Plant& p, double open) {             // homed before, activated, opened to this place
  p.calibrate();
  p.run(20);
  if (!p.c().activate()) return false;
  for (int i = 0; i < 15000 && p.c().state() != State::READY; i++) p.step();
  p.run(400);
  Goal g;
  g.opening = static_cast<float>(open); g.speed = 40; g.force = 15;
  if (!p.c().goTo(g)) return false;
  for (int i = 0; i < 15000 && p.c().motion() != Motion::STANDING; i++) p.step();
  p.run(500);
  p.peakForce = 0; p.overLimit = -9; p.overMs = 0;
  return p.c().motion() == Motion::STANDING;
}
}  // namespace

// Work in = work out, for every hand with its own number of fingers. This is the test that finds a forgotten factor.
TEST(torque_and_force_fit_to_the_number_of_fingers) {
  for (const Gripper* g : ALL) {
    const sim::Mechanics& m = drawn(*g);
    for (int i = 1; i < m.count - 6; i++) {
      const sim::RealRow& r = m.rows[i];
      const double perRad = m.fingers * 50.0 * (r.slope / 2) / 1000;                       // J/rad: 50 N on every finger, each moves half of the opening
      CHECK_NEAR(g->gearing.torque(50.0f, static_cast<float>(r.angle)) * g->gearing.efficiency(), perRad, 0.003 * perRad + 0.002);
      CHECK_NEAR(g->gearing.force(1.0f, static_cast<float>(r.angle)) * perRad / 50, g->gearing.efficiency(), 0.004);
    }
    for (int i = 0; i < g->gearing.count(); i++) {
      const Row& r = g->gearing.row(i);
      CHECK_NEAR(g->gearing.pull(i), m.fingers * r.spring * (r.slope / 2) / 1000, 1e-5);
    }
  }
}

TEST(iris_homes_from_anywhere) {
  int n = 0, bad = 0;
  double longest = 0, pads[2] = {9, -9}, scale[2] = {9, -9}, over = -9, rpm = 0;
  for (double zero : {0.1, 2.6, 5.2})
    for (double start : {2.63, 20.0, 80.0, 145.0})
      for (double springs : {0.9, 1.0, 1.1})
        for (double friction : {0.05, 0.10, 0.2}) {
          World w = sim::irisWorld();
          w.springScale = springs; w.rotorFriction = friction;
          Plant p(w, Tuning{}, start, zero);
          p.run(50);
          CHECK(p.c().home());
          const uint32_t from = p.now;
          for (int i = 0; i < 40000 && p.c().state() == State::HOMING; i++) {
            p.step();
            if (p.now - from > 1500) rpm = std::max(rpm, std::fabs(p.rotorSpeed()) * RPM);       // an open hand that got no command until now still falls shut
          }
          n++;
          if (p.c().state() != State::READY) { bad++; continue; }
          const Calibration& k = p.c().calibration();
          longest = std::max(longest, (p.now - from) / 1000.0);
          pads[0] = std::min<double>(pads[0], k.padsMeet); pads[1] = std::max<double>(pads[1], k.padsMeet);
          scale[0] = std::min(scale[0], k.springScale / springs); scale[1] = std::max(scale[1], k.springScale / springs);
          over = std::max(over, p.overLimit);
        }
  CHECK_EQ(bad, 0);
  CHECK(longest < 20 && over < 0.05 && pads[0] > -0.5 && pads[1] < 0.3 && scale[0] > 0.95 && scale[1] < 1.05 && rpm < 20);
  note("%d homings, longest %.1f s, pads %+.2f to %+.2f mm from the drawing, springs %.2f to %.2f x the real ones, %.0f rpm, %+.2f N m above the limit", n, longest, pads[0], pads[1], scale[0], scale[1], rpm, over);
}

// Wide open its springs would break the printed teeth if the motor let go. So homing opens it, measures friction and springs, and closes it again.
TEST(an_empty_iris_waits_almost_closed_after_homing) {
  for (double springs : {0.85, 1.0, 1.15}) {
    World w = sim::irisWorld();
    w.springScale = springs;
    Plant p(w, Tuning{}, 30);
    p.run(50);
    CHECK(p.c().home());
    double widest = 0, last = 0;
    for (int i = 0; i < 40000 && p.c().state() == State::HOMING; i++) { p.step(); widest = std::max(widest, p.opening()); }
    CHECK(p.c().state() == State::READY && p.c().stopReason() == StopReason::TARGET && widest > 149);
    CHECK_NEAR(p.opening(), 12, 0.6);
    CHECK_NEAR(p.c().opening(), 12, 0.3);
    for (int i = 0; i < 60000; i++) { p.step(); last = std::max(last, std::fabs(p.opening() - 12)); }
    CHECK(last < 0.8 && p.c().state() == State::READY);
    note("springs %.2f x the drawing: stands at %.1f mm", springs, p.opening());
  }
  // Somebody puts a part in while it closes for the last time. Nothing is stored, and it only brakes.
  Plant p(sim::irisWorld(), Tuning{}, 30);
  p.run(50);
  CHECK(p.c().home());
  int seen = 0;                                             // 1 = it was wide open, 2 = its pads have met, 3 = half open again
  for (int i = 0; i < 40000 && p.c().state() == State::HOMING; i++) {
    p.step();
    if (p.opening() > 149 && seen == 0) seen = 1;
    if (p.opening() < 3 && seen == 1) seen = 2;
    if (p.opening() > 99 && seen == 2) seen = 3;
    if (p.opening() < 90 && seen == 3) p.w.part = 60;
  }
  CHECK(p.w.part == 60 && p.c().state() == State::FAULT && p.c().detail() == Detail::TOO_LONG && !p.c().calibration().valid);
}

TEST(iris_grips_with_the_force_that_is_asked) {
  for (double part : {5.0, 10.0, 20.0, 40.0, 80.0, 120.0, 140.0, 148.0})
    for (double want : {10.0, 20.0, 25.0, 55.0, 100.0}) {
      World w = sim::irisWorld();
      w.part = part;
      Plant p(w, Tuning{}, part + 1);
      CHECK(stands(p, std::min(150.0, part + 25)));
      Goal g;
      g.opening = 0; g.force = static_cast<float>(want); g.speed = 50;
      CHECK(p.c().goTo(g));
      p.run(5000);
      CHECK_EQ(static_cast<int>(p.c().contact()), static_cast<int>(Contact::CLOSING));
      CHECK_NEAR(p.c().opening(), part - 2 * p.padForce / IRIS.fingerStiffness, 0.6);             // the fingers bend, the motor goes on
      CHECK_NEAR(p.c().force(), p.padForce, 5.0);
      if (!p.c().limited() && want <= 25) CHECK_NEAR(p.padForce, want, 1.5);      // also where the springs alone press harder: the motor holds them back
      CHECK(p.overLimit < 0.05);
      if (want == 20 || want == 100)
        note("%3.0f mm, %3.0f N asked: real %5.1f N, shown %5.1f, possible %5.1f%s, highest %5.1f N, motor %.2f N m", part, want, p.padForce, p.c().force(), p.c().possibleForce(), p.c().limited() ? " LIMITED" : "", p.peakForce, std::fabs(p.torque));
    }
}

TEST(iris_one_finger_alone_stays_below_its_limit) {
  double most = -9;
  for (double part : {5.0, 10.0, 20.0, 40.0, 80.0, 120.0, 140.0})
    for (double speed : {20.0, 125.0}) {
      World w = sim::irisWorld();
      w.part = part; w.oneFinger = true;
      Plant p(w, Tuning{}, part + 1);
      CHECK(stands(p, std::min(150.0, part + 25)));
      Goal g;
      g.opening = 0; g.force = 100; g.speed = static_cast<float>(speed);
      CHECK(p.c().goTo(g));
      double hit = 0, above = -9;
      for (int i = 0; i < 4000; i++) { p.step(); above = std::max(above, -p.torque - IRIS.limit(static_cast<float>(p.opening())).close); hit = std::max(hit, p.padForce); }
      most = std::max(most, above);
      note("one finger at %3.0f mm, %3.0f mm/s asked: motor %.2f N m, limit %.2f, at most %+.2f above it. %.0f N on the finger, at most %.0f", part, speed, -p.torque, IRIS.limit(static_cast<float>(part)).close, above, p.padForce, hit);
    }
  CHECK(most < 0.05);
}

TEST(iris_keeps_its_speed_limits) {
  World w = sim::irisWorld();
  Plant p(w, Tuning{}, 2.63);
  CHECK(stands(p, 2.63));
  for (bool open : {true, false}) {
    Goal q;
    q.opening = open ? 150 : 0; q.speed = 125; q.force = 20; q.expected = open ? -1 : 2.63f;
    CHECK(p.c().goTo(q));
    double most = 0, last = 0, tip = 0;
    int ms = 0;
    for (; ms < 8000 && p.c().motion() == Motion::MOVING; ms++) {
      p.step();
      const double rpm = std::fabs(p.rotorSpeed()) * RPM;
      most = std::max(most, rpm); tip = std::max(tip, std::fabs(p.fingerSpeed()));
      if (open ? p.opening() > 144 : p.opening() < 8.6) last = std::max(last, rpm);
    }
    CHECK(most < 48 * 1.15 && last < 30 * 1.15);
    CHECK_NEAR(p.opening(), open ? 150 : 2.63, 0.6);
    note("%s: %.2f s, at most %.1f rpm and %.0f mm/s, last 6 mm %.1f rpm, stands at %.2f mm, %+.2f N m above the limit", open ? "opens" : "closes", ms / 1000.0, most, tip, last, p.opening(), p.overLimit);
    p.run(500);
  }
}

TEST(iris_opens_fully_with_strong_springs_and_much_friction) {
  World w = sim::irisWorld();
  w.springScale = 1.1; w.rotorFriction = 0.2;
  Rig r(w, 2.63);
  CHECK(r.home(3));
  CHECK_EQ(r.move(150, 50, 30), 0);
  r.wait();
  CHECK_NEAR(r.opening(), 150, 0.6);
  note("stands at %.1f mm with %.2f N m, %+.2f N m above the limit", r.opening(), std::fabs(r.m.torque), r.m.overLimit);
}

TEST(iris_closed_is_not_zero) {
  Rig r(sim::irisWorld(), 30);
  CHECK(r.home(3));
  CHECK_EQ(r.move(0, 50, 30), 0);
  r.wait();
  CHECK_EQ(r.reason(), static_cast<int>(regs::StopReason::CLOSED_EMPTY));
  CHECK_EQ(r.bits(regs::gOBJ), 3u);
  CHECK_EQ(r.bits(regs::HOLDING), 0u);
  CHECK_NEAR(r.opening(), 2.6, 0.5);
  r.write(1000, {0});
  r.busy(3000);
  CHECK(r.app().rest() == app::App::Rest::YES);              // new firmware may come
  note("closed and empty it reads %.1f mm", r.opening());
}

TEST(iris_registers) {
  Rig r(sim::irisWorld(), 30);
  r.run(50);
  CHECK_EQ(r.write(1200, {4663, 4}), 3);
  CHECK_EQ(r.write(1100, {1500, 50, 300, 0}), 3);            // nobody knows yet that this hand opens to 150
  CHECK(r.home(3));
  CHECK_EQ(r.get(2014), 3);
  CHECK_EQ(r.write(1100, {1501, 50, 300, 0}), 3);
  CHECK_EQ(r.write(1100, {1500, 50, 300, 0}), 0);
  r.wait();
  CHECK_NEAR(r.opening(), 150, 0.6);
  CHECK_EQ(r.get(2002) >> 8, 3);                             // the byte ends at 140 mm
  CHECK(r.get(2101) >= 1490);
  CHECK_EQ(r.write(1100, {0, 50, 1000, 0}), 0);              // 100 N are more than this hand gives
  r.run(50);
  CHECK_EQ(r.bits(regs::LIMITED), 1u);
  r.wait();
  r.write(1000, {0}); r.write(1000, {256}); r.busy(300);
  r.write(1000, {2304, 0, 65280});                           // in bytes fully open is 140 mm on every hand
  r.wait();
  CHECK_NEAR(r.opening(), 140, 0.6);
  CHECK_EQ(r.get(2008), 0);
  r.reset();                                                 // the homing is in the flash
  r.run(100);
  CHECK_EQ(r.get(2014), 3);
  CHECK_EQ(r.bits(regs::HOMING_NEEDED), 0u);
  Rig rail;
  CHECK(rail.home(1));
  CHECK_EQ(rail.write(1100, {1401, 50, 300, 0}), 3);
  CHECK_EQ(rail.write(1100, {0, 50, 300, 1401}), 3);
  CHECK_EQ(rail.write(1100, {1400, 50, 300, 0}), 0);
}

// How stiff a finger with its arm is was calculated, 50 N/mm, and not measured. The firmware must work with much softer and much stiffer ones.
TEST(iris_works_with_fingers_of_40_to_130) {
  for (double real : {40.0, 50.0, 90.0, 130.0}) {
    World w = sim::irisWorld();
    w.fingerStiffness = real;
    Plant p(w, Tuning{}, 30);
    p.run(50);
    CHECK(p.c().home());
    for (int i = 0; i < 40000 && p.c().state() == State::HOMING; i++) p.step();
    CHECK(p.c().state() == State::READY);
    CHECK_NEAR(p.c().calibration().springScale, 1, 0.05);
    CHECK_NEAR(p.c().calibration().padsMeet, 0, 0.5);
    double hit = -99, worst = 0;
    const auto go = [&p](double open, double force, double speed = 125) {
      Goal g;
      g.opening = static_cast<float>(open); g.speed = static_cast<float>(speed); g.force = static_cast<float>(force);
      CHECK(p.c().goTo(g));
      for (int i = 0; i < 9000 && (p.c().motion() == Motion::MOVING || p.c().motion() == Motion::PRESSING); i++) p.step();
      p.run(1000);
    };
    for (double part : {5.0, 20.0, 60.0, 100.0, 140.0})
      for (double force : {10.0, 20.0, 100.0}) {
        p.w.part = -1;
        go(std::min(150.0, part + 25), 30);
        CHECK(p.c().stopReason() == StopReason::TARGET);
        p.w.part = part;
        p.peakForce = 0;
        go(0, force);                                       // nobody says how wide the part is, so it decides itself how fast it touches
        CHECK(p.c().holding() && p.c().stopReason() == StopReason::PART);
        CHECK_NEAR(p.c().opening(), part - 2 * p.padForce / real, 0.6);
        if (force < 30) { CHECK_NEAR(p.padForce, force, real > 50 ? 3.5 : 1.5); hit = std::max(hit, p.peakForce - force); }
        worst = std::max(worst, std::fabs(p.padForce - p.c().force()));
      }
    CHECK(hit < (real > 50 ? 12 : 1.5) && worst < 5);
    CHECK(p.overLimit < (real > 50 ? 0.6 : 0.05) && p.overMs < 30);      // stiff fingers bounce off a hard part, and the motor brakes them for 1 or 2 ms
    p.w.part = -1;                                          // somebody takes the last part away
    p.run(3000);
    CHECK(p.c().stopReason() != StopReason::PART && !p.c().holding());
    go(60, 30);
    go(0, 20);
    CHECK(p.c().stopReason() == StopReason::CLOSED_EMPTY);
    note("fingers of %.0f N/mm: the first touch is at most %.1f N harder than asked, the shown force is at most %.1f N off", real, std::max(0.0, hit), worst);
  }
}

// Every hand told that it is another one, with and without a part between the fingers.
TEST(a_wrong_hand_is_refused) {
  for (const Gripper* hand : ALL)
    for (const Gripper* told : ALL) {
      int n = 0, taken = 0;
      std::string where;
      for (double springs : {0.9, 1.0, 1.1})
        for (double part = -1; part <= 120; part = part < 0 ? 4 : part < 24 ? part + 2 : part + 16) {
          if (hand == told && part >= 0) continue;
          World w = worldFor(*hand);
          w.springScale = springs; w.part = part;
          Plant p(w, Tuning{}, std::max(part, 0.0) + 3);
          p.run(50);
          if (!p.c().home(*told)) { n++; continue; }
          for (int i = 0; i < 40000 && p.c().state() == State::HOMING; i++) p.step();
          n++;
          if (p.c().state() == State::READY) {
            taken++;
            if (hand != told) where += " " + std::to_string(static_cast<int>(part)) + "mm/" + std::to_string(p.c().calibration().springScale).substr(0, 4);
          }
        }
      note("%s told it is %s: %d of %d accepted%s", hand->name, told->name, taken, n, where.substr(0, 400).c_str());
      CHECK_EQ(taken, hand == told ? n : 0);
    }
}

TEST(iris_finds_a_missing_spring) {
  for (const auto& [springs, good] : {std::pair<double, bool>{0.667, false}, {0.85, true}, {0.9, true}, {1.1, true}, {1.15, true}}) {
    World w = sim::irisWorld();
    w.springScale = springs;
    Plant p(w, Tuning{}, 30);
    p.run(50);
    CHECK(p.c().home());
    for (int i = 0; i < 40000 && p.c().state() == State::HOMING; i++) p.step();
    CHECK_EQ(p.c().state() == State::READY, good);
    if (!good) CHECK_EQ(static_cast<int>(p.c().detail()), static_cast<int>(Detail::WRONG_TYPE));
    note("springs %.2f x the drawing: %s, detail %d, found %.2f", springs, p.c().state() == State::READY ? "good" : "refused", static_cast<int>(p.c().detail()), p.c().calibration().springScale);
  }
}

// 24 V gone with the hand wide open and empty: the springs close it against the brake, the board stays alive on the USB cable.
TEST(iris_power_cut_wide_open) {
  for (bool usb : {false, true}) {
    Rig r(sim::irisWorld(), 30);
    CHECK(r.home(3));
    CHECK_EQ(r.move(150, 50, 30), 0);
    r.wait();
    r.m.cutPower();
    double tip = 0;
    int ms = 0;
    for (; ms < 8000 && r.m.opening() > 3.2; ms++) { r.step(); tip = std::max(tip, std::fabs(r.m.fingerSpeed())); }
    note("%s: closed after %.2f s, fingertip at most %.0f mm/s, gFLT %d detail %d", usb ? "board on USB" : "plug pulled", ms / 1000.0, tip, r.fault(), r.detail());
    CHECK(r.detail() != static_cast<int>(regs::Detail::BRAKE_ON));       // the brake works, it is not broken
    if (usb) { r.m.restorePower(); r.run(2000); note("   24 V back: state %d, gFLT %d detail %d, type %d", r.state(), r.fault(), r.detail(), r.get(2014)); }
  }
}
