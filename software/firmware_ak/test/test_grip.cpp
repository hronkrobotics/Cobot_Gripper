// The real controller, through real CAN frames, against the simulated gripper of sim/plant.h.
#include <cstdlib>

#include "check.h"
#include "plant.h"

using namespace grip;
using sim::Plant;
using sim::World;

namespace {

World world(int link) { return link == 2 ? sim::irisWorld() : link ? sim::linkWorld() : World{}; }
const char* name(int link) { return link == 2 ? "iris" : link ? "link" : "rail"; }

void homed(Plant& p) {                        // homed and ready: link parked, rail about 90 mm open
  p.run(60);
  CHECK(p.c().home());
  for (int i = 0; i < 25000 && p.c().state() == State::HOMING; i++) p.step();
  CHECK(p.c().state() == State::READY);
  if (p.c().state() != State::READY) note("homing: detail %d", static_cast<int>(p.c().detail()));
  p.run(100);
  p.peakForce = 0;
}
Goal goal(float opening, float speed, float force, float expected = -1.0f, bool regrip = true) { return {opening, speed, force, expected, regrip}; }
void waitStill(Plant& p, int limit = 8000) {
  for (int i = 0; i < limit && (p.c().motion() == Motion::MOVING || p.c().motion() == Motion::PRESSING); i++) p.step();
  p.run(500);
}
void gripped(Plant& p, double width, float force) {
  p.put(width);
  CHECK(p.c().goTo(goal(0, 100, force)));
  waitStill(p);
  CHECK(p.c().holding() && p.c().motion() == Motion::GRIPPING);
}

}  // namespace

TEST(boot_is_silent_and_still) {
  for (int link : {0, 1, 2}) {
    Plant p(world(link), {}, 40);
    p.w.springScale = 0;                      // nothing else moves it either
    p.calibrate();
    p.run(3000);
    CHECK_EQ(p.sent, 0u);
    CHECK_NEAR(p.opening(), 40, 1e-3);
    CHECK(!p.c().goTo(goal(0, 50, 20)));      // a command before the activation does nothing
    p.run(500);
    CHECK_EQ(p.sent, 0u);
    CHECK_EQ(static_cast<int>(p.c().fault()), 7);
  }
}

TEST(activation_does_not_move_and_does_not_home) {
  Plant p(world(true), {}, 40);
  p.w.springScale = 0;                        // else they would have closed it long ago
  p.run(100);
  CHECK(!p.c().activate());                   // never homed: refused, still no motion
  CHECK(p.c().detail() == Detail::NOT_HOMED);
  p.run(500);
  CHECK_EQ(p.sent, 0u);
  p.c().reset();
  p.calibrate();
  CHECK(p.c().activate());
  p.run(1000);
  CHECK(p.c().state() == State::READY);
  CHECK_NEAR(p.opening(), 40, 0.1);
  CHECK(p.sent > 400);
}

TEST(activation_checks_the_angle_and_the_feedback_rate) {
  {
    Plant p(world(true), {}, 40, 0.7 + 4.3 * LINK.direction);          // the motor was mounted anew, the stored zero is wrong
    p.w.springScale = 0;
    Calibration k;
    k.valid = true;
    k.zero = 0.7f;
    k.friction = LINK.friction;
    CHECK(p.c().load(k));
    p.run(100);
    p.c().activate();
    p.run(200);
    CHECK(p.c().state() == State::FAULT && p.c().detail() == Detail::ANGLE);
    CHECK_EQ(p.sent, 0u);
  }
  World w = world(false);
  w.feedbackEvery = 10;                       // 100 Hz, as in the maker's screenshot
  Plant p(w, {}, 1);
  p.calibrate();
  p.run(100);
  CHECK(!p.c().activate());
  CHECK(p.c().detail() == Detail::SLOW_FEEDBACK);
}

TEST(homing_finds_zero_pads_friction_and_springs) {
  for (int link : {0, 1, 2})
    for (double pads : {-1.5, 0.0, 1.5}) {
      World w = world(link);
      w.padsMeet = w.gripper->meetAt + pads;
      w.springScale = 1.15;
      w.rotorFriction *= 1.3;
      Plant p(w, {}, w.padsMeet + 0.5);
      homed(p);
      const Calibration& k = p.c().calibration();
      CHECK_NEAR(k.zero, 0.7, 0.01);
      // The jaws of the rail gripper stand on their rubber stop before pads that thin can meet. Then the drawing counts.
      CHECK_NEAR(k.padsMeet, link == 0 && pads < 0 ? 0 : pads, 0.35);
      const double friction = w.rotorFriction + w.jawDrag * static_cast<double>(p.g().gearing.slope(1) * p.g().gearing.pairs()) * 0.001;
      CHECK_NEAR(k.friction / friction, 1, 0.15);
      if (link != 1) CHECK_NEAR(k.springScale, 1.15, 0.03);
      CHECK(p.c().takeSave() && !p.c().takeSave());
      if (pads == 0.0) note("%s: pads found at %.2f mm, friction %.3f of %.3f N m", name(link), static_cast<double>(k.padsMeet), static_cast<double>(k.friction), friction);
    }
}

TEST(homing_finds_out_the_position_range_of_the_motor) {
  for (int link : {0, 1, 2}) {
    World w = world(link);
    w.positionScale = 12.5 / 12.56;
    Plant p(w, {}, 1);
    homed(p);
    CHECK_NEAR(p.c().calibration().positionScale, 12.5 / 12.56, 1e-5);
    p.c().goTo(goal(50, 50, 30));
    waitStill(p);
    CHECK_NEAR(p.c().opening(), 50, 0.3);
  }
  Plant normal(world(false), {}, 1);
  homed(normal);
  CHECK_NEAR(normal.c().calibration().positionScale, 1, 0);
}

TEST(homing_notices_a_part_between_the_fingers) {
  for (int link : {0, 1, 2}) {
    World w = world(link);
    w.part = 30;
    Plant p(w, {}, 40);
    p.run(100);
    CHECK(p.c().home());
    p.run(20500);
    CHECK(p.c().state() == State::FAULT && p.c().detail() == Detail::PADS_NOT_FOUND);
    CHECK(!p.c().calibration().valid);
  }
}

TEST(motor_can_turn_the_other_way) {
  Gripper mirrored = RAIL;
  mirrored.direction = -1.0f;
  World w;
  w.gripper = &mirrored;
  Plant p(w, {}, 1);
  homed(p);
  gripped(p, 60, 40);
  CHECK_NEAR(p.padForce, 40, 2.5);
  p.c().goTo(goal(120, 100, 20));
  waitStill(p);
  CHECK_NEAR(p.opening(), 120, 0.5);
}

TEST(grip_force_is_what_was_asked) {
  for (int link : {0, 1})
    for (double width : {10.0, 60.0, 130.0})
      for (float force : {10.0f, 25.0f, 50.0f, 70.0f}) {
        Plant p(world(link), {}, 1);
        homed(p);
        p.c().goTo(goal(138, 100, 30));
        waitStill(p);
        gripped(p, width, force);
        CHECK_NEAR(p.padForce, force, 1.0 + 0.06 * force + ((link == 1) ? 1.5 : 0.0));
        CHECK_NEAR(p.c().force(), force, 1.0 + 0.06 * force);
        CHECK_NEAR(p.c().opening(), width - 2 * force / 20, 0.6);
      }
}

TEST(contact_peak_at_three_speeds) {
  Tuning t;
  t.peakPerSpeed = 1e-4f;                     // switch the gentle-speed rule off to see the bare peak
  t.supply.brakeWatts = 1000.0f;              // and the limit for springs that push the motor
  for (int link : {0, 1, 2})
    for (float speed : {25.0f, 50.0f, 100.0f}) {
      Plant p(world(link), t, 1);
      homed(p);
      p.put(40);
      p.c().goTo(goal(0, speed, 10));
      waitStill(p);
      CHECK(p.c().holding());
      CHECK(p.peakForce < 0.30 * speed + 7);
      CHECK_NEAR(p.padForce, 10, (link == 1) ? 3.0 : 2.0);            // what the impact squeezed too much is let out again
      note("%s, asked 10 N, touched at %3.0f mm/s: peak %.1f N, then %.1f N", name(link), static_cast<double>(speed), p.peakForce, p.padForce);
    }
}

TEST(gentle_grips_are_slow_by_themselves) {
  Plant p(world(false), {}, 1);
  homed(p);
  p.w.part = 40;
  double fastest = 0;
  p.c().goTo(goal(0, 125, 10));
  for (int i = 0; i < 4000; i++) { p.step(); fastest = std::fmax(fastest, -p.fingerSpeed()); }
  CHECK_NEAR(fastest, 10 / 0.30, 3);
  CHECK(p.peakForce < 13);
}

TEST(known_width_closes_fast_then_slow) {
  double times[2], peaks[2];
  Tuning t;
  t.supply.brakeWatts = 1000.0f;              // with a brake resistor on the board
  for (int known : {0, 1}) {
    Plant p(world(false), t, 1);
    homed(p);
    p.c().goTo(goal(140, 125, 20));
    waitStill(p);
    p.w.part = 30;
    const uint32_t start = p.now;
    double fastest = 0;
    p.c().goTo(goal(0, 125, 10, known ? 30.0f : -1.0f));
    while (p.padForce == 0 && p.now - start < 8000) { p.step(); fastest = std::fmax(fastest, -p.fingerSpeed()); }
    times[known] = (p.now - start) / 1000.0;
    waitStill(p);
    peaks[known] = p.peakForce;
    if (known) CHECK(fastest > 115);
  }
  CHECK(times[1] < 0.5 * times[0]);
  CHECK(peaks[1] < 13);
  note("110 mm to the part at 10 N: %.2f s if the width is not known, %.2f s if it is. Peaks %.1f and %.1f N", times[0], times[1], peaks[0], peaks[1]);
}

TEST(full_stroke_time_and_supply) {
  for (int link : {0, 1, 2}) {
    Tuning t;
    t.supply.peakAmps = 1.0f;                 // what we allow on a CR3
    Plant p(world(link), t, 1);
    homed(p);
    p.c().goTo(goal(0, 125, 40, 0));
    waitStill(p);
    CHECK(p.c().contact() == Contact::ARRIVED);
    p.peakAmps = 0;
    uint32_t start = p.now;
    p.c().goTo(goal(p.g().gearing.maxOpening(), 125, 40));
    while (p.c().motion() == Motion::MOVING) p.step();
    const double open = (p.now - start) / 1000.0;
    p.run(300);
    start = p.now;
    p.c().goTo(goal(0, 125, 40, 0));
    while (p.c().motion() == Motion::MOVING) p.step();
    const double close = (p.now - start) / 1000.0;
    CHECK(open < (link == 2 ? 1.2 : 1.0) && close < 1.5);      // the springs of OLGA Rail slow the closing down. The motor of OLGA Iris turns slower
    CHECK(p.peakAmps < 1.05);
    CHECK(p.c().contact() == Contact::ARRIVED);
    note("%s: opens in %.2f s, closes in %.2f s, peak %.2f A", name(link), open, close, p.peakAmps);
  }
}

TEST(empty_grip_is_no_part_and_a_thin_part_is) {
  for (int link : {0, 1, 2}) {
    Plant p(world(link), {}, 1);
    homed(p);
    p.c().goTo(goal(0, 50, 20));
    waitStill(p);
    CHECK(p.c().contact() == Contact::ARRIVED && !p.c().holding());
    CHECK(std::fabs(p.c().opening() - p.g().meetAt + 1.35) < 1.85);           // the motor lets go, the springs press the soft pads together
    p.c().goTo(goal(60, 50, 20));
    waitStill(p);
    gripped(p, p.g().meetAt + 3, 15);
  }
}

TEST(holding_takes_little_current) {
  for (int link : {0, 1, 2})
    for (float force : {25.0f, 50.0f, 100.0f}) {
      Plant p(world(link), {}, 1);
      homed(p);
      gripped(p, 60, force);
      p.run(2000);
      p.ampSeconds = 0;
      const double before = p.padForce;
      p.run(20000);
      CHECK(p.ampSeconds / 20 < 0.6);
      CHECK_NEAR(p.padForce, before, 0.5);
      note("%s holds %.0f N with %.2f A at 24 V, motor %.2f N m", name(link), p.padForce, p.ampSeconds / 20, std::fabs(p.torque));
    }
}

TEST(force_can_change_while_gripping) {
  for (int link : {0, 1}) {
    Plant p(world(link), {}, 1);
    homed(p);
    gripped(p, 60, 30);
    for (float force : {60.0f, 25.0f, 80.0f, 40.0f}) {
      CHECK(p.c().goTo(goal(0, 50, force)));
      waitStill(p);
      CHECK_NEAR(p.padForce, force, 1.0 + 0.06 * force + ((link == 1) ? 2.0 : 0.0));
    }
    CHECK_NEAR(static_cast<double>(p.c().regrips()), 0, 0);
  }
}

TEST(lost_part_is_noticed) {
  for (int link : {0, 1, 2})
    for (bool again : {false, true}) {
      Plant p(world(link), {}, 1);
      homed(p);
      p.put(60);
      const float force = link == 2 ? 25 : 40;
      p.c().goTo(goal(0, 100, force, -1, again));
      waitStill(p);
      CHECK(p.c().holding());
      p.w.part = 50;                          // it slipped, and is thinner here
      p.run(3000);
      CHECK(p.c().partLost() || again);
      CHECK(p.c().holding() == again);
      if (again) CHECK_NEAR(p.padForce, force, 4);
      if (!again) continue;
      p.w.part = -1;                          // gone
      p.peakForce = 0;
      p.run(6000);
      CHECK(!p.c().holding() && p.c().contact() == Contact::ARRIVED);
      CHECK(p.peakForce < 60);                // the empty fingers do not slam
    }
}

TEST(can_loss_while_gripping_keeps_the_grip) {
  for (int link : {0, 1, 2}) {
    Plant p(world(link), {}, 1);
    homed(p);
    const float force = link == 2 ? 25 : 50;
    gripped(p, 60, force);
    p.canUp = false;
    p.run(100);                               // a short gap: nothing happens at all
    CHECK(p.c().state() == State::READY);
    p.canUp = true;
    p.run(300);
    CHECK_NEAR(p.padForce, force, 5);
    CHECK_EQ(static_cast<int>(p.c().fault()), 0);
    p.canUp = false;
    p.run(700);
    CHECK(p.c().state() == State::FAULT && p.c().detail() == Detail::MOTOR_SILENT);
    CHECK_NEAR(p.padForce, force, 5);            // the motor repeats its last command until its own timeout
    p.canUp = true;
    p.run(2000);
    CHECK_NEAR(p.padForce, force, 5);            // still held, and the fault stays until somebody acts
    CHECK(p.c().state() == State::FAULT);
    p.c().reset();
    p.c().activate();
    p.run(500);
    CHECK(p.c().state() == State::READY);
  }
}

TEST(can_loss_while_moving_stops) {
  for (int link : {0, 1, 2}) {
    Plant p(world(link), {}, 1);
    homed(p);
    p.c().goTo(goal(100, 125, 30));
    waitStill(p);
    p.c().goTo(goal(0, 50, 30));
    p.run(400);
    const double at = p.opening();
    p.canUp = false;
    p.run(900);
    const double coasted = at - p.opening();
    CHECK(coasted < 25);
    CHECK(std::fabs(p.fingerSpeed()) < 1);
    p.canUp = true;
    p.run(1500);
    CHECK(p.c().state() == State::FAULT);
    CHECK(std::fabs(p.fingerSpeed()) < 25);
    note("%s: closes %.1f mm further after the cable breaks at 50 mm/s", name(link), coasted);
  }
}

TEST(master_goes_silent) {
  Tuning t;
  Plant p(world(false), t, 1);
  homed(p);
  p.c().goTo(goal(0, 10, 30));
  p.c().hostAlive();
  p.run(1240);
  CHECK(p.c().motion() == Motion::MOVING);
  p.run(60);
  CHECK(p.c().motion() == Motion::STANDING && p.c().fault() == Fault::NO_HOST);
  const double at = p.opening();
  p.run(3000);
  CHECK_NEAR(p.opening(), at, 0.3);
  p.c().hostAlive();
  CHECK(p.c().fault() == Fault::NONE);
  gripped(p, 40, 30);
  p.c().hostAlive();
  p.run(5000);
  CHECK(p.c().fault() == Fault::NO_HOST);
  CHECK_NEAR(p.padForce, 30, 3);              // a grip outlives the master
}

TEST(power_loss_springs_keep_the_part_and_nothing_moves_after) {
  Plant p(world(false), {}, 1);
  homed(p);
  gripped(p, 60, 70);
  p.cutPower();
  p.run(300);
  const double left = p.padForce;
  CHECK(left > 25);
  CHECK(p.c().state() == State::FAULT && p.c().fault() == Fault::LOW_VOLTAGE);
  p.restorePower();
  p.run(120);                                 // the motor started again: it is asked to brake for 0.1 s
  p.sent = 0;
  p.run(3000);
  CHECK(p.sent <= 1);                         // then silence until somebody activates
  CHECK_NEAR(p.padForce, left, 0.5);
  const double at = p.opening();
  p.c().reset();
  p.run(200);
  CHECK(p.sent <= 1);
  CHECK(p.c().activate());
  p.run(1000);
  CHECK(p.c().state() == State::READY && p.c().holding());                  // takes the grip over as it finds it
  CHECK_NEAR(p.opening(), at, 0.2);
  CHECK(p.c().goTo(goal(0, 50, 60)));
  waitStill(p);
  CHECK_NEAR(p.padForce, 60, 5);
  note("rail, 60 mm part, 70 N, power cut: %.0f N on each finger left by the springs", left);
}

TEST(power_loss_with_the_board_starting_again) {
  Plant p(world(false), {}, 1);
  homed(p);
  gripped(p, 60, 50);
  const Calibration kept = p.c().calibration();
  p.cutPower();
  p.run(100);
  Plant after(world(false), {}, p.opening());                               // a fresh controller, same mechanics
  after.w.part = 60;
  after.c().load(kept);
  after.run(3000);
  CHECK_EQ(after.sent, 0u);
  CHECK(after.padForce > 25);
  CHECK(after.c().state() == State::OFF);
}

TEST(power_loss_wide_open_without_a_brake_slams_the_springs_shut) {           // the brake of the board: test_olga.cpp
  double fastest = 0;
  for (double clamp : {0.0, 28.0}) {
    Plant p(world(false), {}, 1);
    p.w.brake = false;
    p.w.clampVolts = clamp;
    homed(p);
    p.c().goTo(goal(140, 100, 20));
    waitStill(p);
    p.cutPower();
    fastest = 0;
    const uint32_t start = p.now;
    while (p.padForce == 0 && p.now - start < 3000) { p.step(); fastest = std::fmax(fastest, -p.fingerSpeed()); }
    const uint32_t took = p.now - start;
    p.run(500);
    if (clamp == 0.0) CHECK(fastest > 500);   // a warning, not a wish: see CONTROL.md
    note("rail, 140 mm open, power cut, %s: shut after %u ms, %.0f mm/s for each finger, peak %.0f N",
         clamp > 0 ? "24 V side clamped at 28 V" : "motor does not brake at all", static_cast<unsigned>(took), fastest, p.peakForce);
  }
  Plant soft(world(false), {}, 1);            // the same with the motor alive and rACT cleared
  homed(soft);
  soft.c().goTo(goal(140, 100, 20));
  waitStill(soft);
  soft.c().reset();
  soft.peakForce = 0;
  fastest = 0;
  for (int i = 0; i < 12000; i++) { soft.step(); fastest = std::fmax(fastest, -soft.fingerSpeed()); }
  note("the same with rACT cleared: %.0f mm/s", fastest);
  CHECK(fastest < 20);
  CHECK(soft.peakForce < 35);
}

TEST(short_supply_dip_lets_go_of_the_motor_only) {
  Plant p(world(false), {}, 1);
  homed(p);
  gripped(p, 60, 60);
  p.w.volts = 16;
  p.run(20);
  p.w.volts = 24;
  p.run(1000);
  CHECK(p.c().fault() == Fault::LOW_VOLTAGE);
  CHECK(p.padForce > 25 && p.padForce < 60);
  CHECK(std::fabs(p.torque) < 0.05);
}

TEST(motor_restart_alone_is_noticed) {
  Plant p(world(true), {}, 1);
  homed(p);
  gripped(p, 60, 40);
  p.cutPower();
  p.w.volts = 24;
  p.restorePower();                           // so quick that the board never saw the supply drop
  p.run(20);
  CHECK(p.c().detail() == Detail::MOTOR_RESTARTED);
  CHECK(p.last().kp == 0.0f && p.last().torque < 0.01f && p.last().torque > -0.01f);       // only a brake, see test_long.cpp
  p.run(100);
  p.sent = 0;
  p.run(1000);
  CHECK_EQ(p.sent, 0u);
}

TEST(motor_faults_stop_everything) {
  const struct { uint8_t motor; Fault expected; } list[] = {{1, Fault::HOT}, {2, Fault::OVERLOAD}, {3, Fault::INTERNAL}, {4, Fault::LOW_VOLTAGE},
                                                            {5, Fault::INTERNAL}, {6, Fault::HOT}, {7, Fault::OVERLOAD}, {99, Fault::INTERNAL}};
  for (const auto& f : list) {
    Plant p(world(false), {}, 1);
    p.calibrate();
    p.run(60);
    p.c().activate();
    p.run(500);
    p.c().goTo(goal(100, 50, 20));
    p.run(300);
    p.motorFault = f.motor;
    p.run(10);
    CHECK(p.c().state() == State::FAULT && p.c().fault() == f.expected);
    CHECK_EQ(static_cast<int>(p.c().detail()), f.motor == 99 ? static_cast<int>(Detail::MOTOR_FAULT) : 20 + f.motor);
    p.motorFault = 0;
    p.run(3000);
    CHECK(p.c().state() == State::FAULT);     // no motion comes back by itself
  }
}

TEST(hot_driver_pushes_less_then_refuses) {
  Plant p(world(false), {}, 1);
  homed(p);
  gripped(p, 60, 100);
  p.w.boardCelsius = 80;
  p.run(1000);
  CHECK(p.c().warm() && p.padForce > 90);     // never at once: at most 0.2 N m less every second
  p.run(12000);
  CHECK(p.c().limited() && p.c().holding());
  CHECK(std::fabs(p.torque) < 0.72 * static_cast<double>(RAIL.heatForEver) + 0.05);
  CHECK(p.padForce > 40);                     // less, but it does not drop the part
  p.w.boardCelsius = 86;
  p.run(100);
  CHECK(p.c().fault() == Fault::HOT);
  CHECK(p.c().goTo(goal(100, 50, 20)));       // letting go works
  waitStill(p);
  CHECK_NEAR(p.opening(), 100, 0.5);
  CHECK(!p.c().goTo(goal(0, 50, 20)));        // closing again does not
  p.w.boardCelsius = 60;
  p.run(50);
  CHECK(p.c().goTo(goal(0, 50, 20)));
}

TEST(supply_limit_holds_for_a_minute_of_work) {
  for (int link : {0, 1, 2}) {
    Plant p(world(link), {}, 1);
    homed(p);
    p.put(30);
    p.peakAmps = p.busiestSecond = p.ampSeconds = 0;
    const uint32_t start = p.now;
    while (p.now - start < 60000) {           // non-stop picking with full force
      p.c().goTo(goal(0, 125, 100));
      p.run(1200);
      p.c().goTo(goal(140, 125, 100));
      p.run(800);
    }
    CHECK(p.ampSeconds / 60 < 0.6);
    CHECK(p.peakAmps < 2.0);
    CHECK(p.busiestSecond < 2.0);
    note("%s, 30 picks a minute at 100 N: %.2f A on average, busiest second %.2f A, peak %.2f A", name(link), p.ampSeconds / 60, p.busiestSecond, p.peakAmps);
  }
}

TEST(springs_do_not_pump_up_the_24_volts) {
  for (int link : {0, 1, 2})
    for (float watts : {2.0f, 1000.0f}) {     // 1000: as if a large brake resistor were there
      Tuning t;
      t.supply.brakeWatts = watts;
      Plant p(world(link), t, 1);
      homed(p);
      p.c().goTo(goal(140, 125, 50));
      waitStill(p);
      p.busEnergy = 0;
      const uint32_t start = p.now;
      p.c().goTo(goal(0, 125, 50, 0));
      while (p.c().motion() == Motion::MOVING) p.step();
      const double took = (p.now - start) / 1000.0, volts = std::sqrt(24 * 24 + 2 * p.busEnergy / 1e-3);
      if (watts < 100) CHECK(volts < 28);
      note("%s, %s: closes in %.2f s, %.3f J come back, 1000 uF would rise to %.1f V", name(link), watts < 100 ? "limited" : "not limited", took, p.busEnergy, volts);
    }
}

TEST(teleoperation_stream_follows_and_can_grip) {
  for (int link : {0, 1, 2}) {
    Plant p(world(link), {}, 1);
    homed(p);
    p.c().goTo(goal(100, 125, 60));
    waitStill(p);
    double worst = 0;
    for (int i = 0; i < 6000; i++) {          // a new target every 20 ms, 0.5 Hz, 40 to 100 mm
      const double want = 70 + 30 * std::cos(2 * M_PI * 0.5 * i / 1000);
      if (i % 20 == 0) CHECK(p.c().goTo(goal(static_cast<float>(want), 125, 60)));
      p.step();
      if (i > 500) worst = std::fmax(worst, std::fabs(p.opening() - want));
    }
    CHECK(worst < 8);
    p.w.part = 60;
    p.peakForce = 0;
    for (int i = 0; i < 4000; i++) {
      if (i % 20 == 0) p.c().goTo(goal(static_cast<float>(std::fmax(20, 100 - i * 0.06)), 125, 60));
      p.step();
    }
    CHECK(p.c().holding());
    CHECK_NEAR(p.padForce, link == 2 ? 27.5 : 60, (link == 1) ? 7 : 5);         // more than one finger of OLGA Iris may get
    CHECK(p.peakForce < 70);
    for (int i = 0; i < 2000; i++) {
      if (i % 20 == 0) p.c().goTo(goal(static_cast<float>(std::fmin(100, 20 + i * 0.06)), 125, 60));
      p.step();
    }
    CHECK_NEAR(p.opening(), 100, 1);
    note("%s follows a hand at 0.5 Hz within %.1f mm of opening", name(link), worst);
  }
}

TEST(stop_and_release) {
  Plant p(world(false), {}, 1);
  homed(p);
  p.c().goTo(goal(0, 100, 40, 0));
  p.run(300);
  p.c().stop();
  const double at = p.opening();
  p.run(1000);
  CHECK(std::fabs(p.opening() - at) < 6);
  CHECK(p.c().motion() == Motion::STANDING);
  gripped(p, 40, 40);
  p.c().stop();
  p.run(500);
  CHECK(p.c().holding());                     // stop does not drop a part
  p.c().release(true);
  CHECK(p.c().fault() == Fault::RELEASING);
  p.run(8000);
  CHECK(p.c().state() == State::RELEASED && p.c().fault() == Fault::RELEASED);
  CHECK_NEAR(p.opening(), 140, 1);
  CHECK(!p.c().goTo(goal(0, 50, 20)));
}

TEST(can_comes_back_but_the_part_is_gone) {
  for (int link : {0, 1, 2}) {
    World w = world(link);
    w.motorTimeout = 100;                     // as in the tuning steps
    Plant p(w, {}, 1);
    homed(p);
    gripped(p, 80, 70);
    p.canUp = false;
    p.run(400);
    p.w.part = -1;
    p.peakForce = 0;
    p.canUp = true;
    p.run(1500);
    CHECK(p.c().state() == State::FAULT && p.c().partLost());
    CHECK(p.peakForce < 1);                   // the fingers must not run together
    CHECK(p.opening() > 20);
  }
}

TEST(pads_that_meet_late_never_give_a_wrong_turn) {
  for (double pads : {-1.0, -2.5, -3.5, -5.0}) {
    World w = world(false);
    w.padsMeet = pads;
    Plant p(w, {}, 50);
    p.run(60);
    CHECK(p.c().home());
    for (int i = 0; i < 25000 && p.c().state() == State::HOMING; i++) p.step();
    CHECK(p.c().state() == State::READY);     // the rubber stop catches the jaws before the free part of the turn is used up
    p.cutPower();
    p.run(1500);                              // the springs press the pads together
    p.restorePower();
    p.run(300);
    p.c().reset();
    CHECK(p.c().activate());
    p.run(200);
    CHECK(p.c().opening() < 0.5 && p.c().opening() > -3.5);           // and not 150 mm open
  }
}

TEST(homing_works_with_a_softer_and_a_stiffer_position_loop) {        // the tuning list in CONTROL.md allows both
  for (int link : {0, 1, 2})
    for (float bandwidth : {60.0f, 150.0f}) {
      World w = world(link);
      w.springScale = 1.2;
      Tuning t;
      t.bandwidth = bandwidth;
      Plant p(w, t, 1);
      homed(p);
      CHECK_NEAR(p.c().calibration().springScale, 1.2, 0.1);
    }
}

TEST(noise_and_cogging_do_not_stop_it) {      // sizes ASSUMED, nothing was measured
  for (int link : {0, 1, 2}) {
    World w = world(link);
    w.currentNoise = 0.05;
    w.speedNoise = 0.02;
    w.cogging = 0.03;
    Plant p(w, {}, 1);
    homed(p);
    for (float speed : {12.0f, 50.0f, 125.0f}) {
      p.w.part = -1;
      p.c().goTo(goal(130, 125, 60));
      waitStill(p);
      CHECK_NEAR(p.opening(), 130, 1);
      p.w.part = 20;
      p.peakForce = 0;
      p.c().goTo(goal(0, speed, 60));
      waitStill(p, 12000);
      CHECK(p.c().motion() == Motion::GRIPPING);
      CHECK_NEAR(p.padForce, link == 2 ? 26 : 60, 7);
    }
  }
}

TEST(torque_never_leaves_its_limits) {
  std::srand(5);
  for (int round = 0; round < 12; round++) {
    const int link = round % 3;
    Plant p(world(link), {}, 1);
    p.calibrate();
    p.run(60);
    // The first command after a gap is a few ms old and brakes harder than it should, if the springs have the fingers moving meanwhile.
    // Only the current limit inside the motor stops that. These 10 ms do not count here.
    const auto back = [&p] { const double before = p.overLimit, push = p.overPush; p.run(10); p.overLimit = before; p.overPush = push; };
    for (int i = 0; i < 400; i++) {
      const auto pick = [](int n) { return std::rand() % n; };
      switch (pick(12)) {
        case 0: p.c().reset(); break;
        case 1: case 2: p.c().activate(); break;
        case 3: p.c().stop(); break;
        case 4: p.w.part = std::fmin(pick(140) - 20, p.opening()); break;       // a part never pushes the fingers apart
        case 5: { const bool was = p.canUp; p.canUp = pick(4) != 0; if (p.canUp && !was) back(); break; }
        case 6: if (pick(3) == 0) { p.cutPower(); p.run(pick(50)); p.restorePower(); back(); } break;
        case 7: if (pick(6) == 0) p.c().home(); break;
        case 8: p.motorFault = pick(5) == 0 ? static_cast<uint8_t>(pick(9)) : 0; break;
        default: p.c().goTo(goal(static_cast<float>(pick(160) - 10), static_cast<float>(pick(200)), static_cast<float>(pick(150)), static_cast<float>(pick(140) - 40)));
      }
      const int n = pick(400);
      for (int k = 0; k < n; k++) {
        p.step();
        if (!std::isfinite(p.opening())) { CHECK(false); return; }
      }
    }
    // The motor adds kp and kd to newer measurements than ours, so a little more can appear for a millisecond or two.
    CHECK(p.overLimit < (link == 2 ? 0.45 : 0.25) && p.overPush < 0.001);      // the fingers of iris are 2.5 times as stiff
    if (p.overLimit >= 0.1) note("%s: %.2f N m over the limit at %.1f mm, %.4f N m s", name(link), p.overLimit, p.overAt, p.overPush);
  }
}

TEST(power_loss_with_broken_springs_drops_the_part) {
  Plant p(world(true), {}, 1);
  homed(p);
  gripped(p, 60, 70);
  p.w.springScale = 0;
  p.cutPower();
  p.run(500);
  CHECK(p.padForce < 20);                     // only friction of the gearbox is left
  note("link with broken springs, 70 N, power cut: %.0f N on each finger left by friction", p.padForce);
}

TEST(springs_of_both_grippers_hold_after_a_power_cut) {
  for (int link : {0, 1, 2})
    for (double width : {5.0, 60.0, 130.0}) {
      Plant p(world(link), {}, 1);
      homed(p);
      p.c().goTo(goal(138, 100, 30));
      waitStill(p);
      gripped(p, width, 30);
      p.cutPower();
      p.run(1000);
      CHECK(p.padForce > (link == 2 ? 0.6 : 0.8) * p.g().gearing.spring(p.g().gearing.angle(static_cast<float>(width))));
      note("%s, %.0f mm part, 30 N, power cut: %.0f N on each finger", name(link), width, p.padForce);
    }
}

TEST(homing_finds_out_that_the_type_is_wrong) {
  for (int link : {0, 1, 2})
    for (bool learnedRight : {true, false}) {   // two mistakes at once: the wrong name, and the wrong direction of the motor
      Plant p(world(link), {}, 50);
      p.c().setClockwise(learnedRight ? 1 : -1);
      p.run(60);
      const Gripper& named = link == 1 ? RAIL : LINK;
      CHECK(p.c().home(named));
      for (int i = 0; i < 25000 && p.c().state() == State::HOMING; i++) p.step();
      CHECK(p.c().state() == State::FAULT && sim::saysWrongHand(p.c().detail(), *p.w.gripper, named, learnedRight));
      CHECK(!p.c().calibration().valid);
      note("%s homed as %s, direction learned %s: noticed, detail %d, hardest push %.0f N", name(link), named.name, learnedRight ? "right" : "wrong", static_cast<int>(p.c().detail()), p.peakForce);
      p.c().reset();
      p.c().setClockwise(1);
      CHECK(p.c().home(*p.w.gripper));
      for (int i = 0; i < 25000 && p.c().state() == State::HOMING; i++) p.step();
      CHECK(p.c().state() == State::READY);
    }
}

// A part between the fingers used to hide the wrong type. Now the springs tell: the cam of the link gripper ends flat, there they
// pull at nothing, and on the rail gripper they still pull with all their force.
// The two open with different turns of the motor, so this needs a second mistake: the direction learned wrong too. Else that is found first.
TEST(a_part_between_the_fingers_does_not_hide_the_wrong_type) {
  for (int link : {0, 1, 2})
    for (bool learnedRight : {true, false})
      for (double part = link == 2 ? 4 : 2; part <= 60; part += 2) {
        World w = world(link);
        w.part = part;
        w.steps = 20;
        Plant p(w, {}, part + 1);
        p.c().setClockwise(learnedRight ? 1 : -1);
        p.run(60);
        const Gripper& named = link == 1 ? RAIL : LINK;
        p.c().home(named);
        for (int i = 0; i < 25000 && p.c().state() == State::HOMING; i++) p.step();
        CHECK(p.c().state() == State::FAULT && sim::saysWrongHand(p.c().detail(), *p.w.gripper, named, learnedRight));
        CHECK(p.peakForce < 90);               // the hands may press with 100
      }
}

TEST(a_move_right_after_the_activation_waits_for_the_motor) {
  for (int link : {0, 1, 2})
    for (int wait : {0, 60, 100, 200, 320}) {
      Plant p(world(link), {}, 1);
      homed(p);
      p.c().reset();
      p.run(9000);                            // the springs have closed the fingers
      p.c().activate();
      while (p.c().state() != State::READY) p.step();
      p.run(wait);
      CHECK(p.c().goTo(goal(140, 125, 50)));
      waitStill(p);
      CHECK_NEAR(p.c().opening(), 140, 0.5);
      CHECK(p.c().stopReason() == StopReason::TARGET);
    }
}

TEST(stop_reasons) {
  Plant p(world(true), {}, 1);
  homed(p);
  CHECK(p.c().stopReason() == StopReason::TARGET);
  p.c().goTo(goal(0, 100, 30));
  CHECK(p.c().stopReason() == StopReason::NONE);
  p.run(200);
  p.c().stop();
  CHECK(p.c().stopReason() == StopReason::STOPPED);
  p.c().goTo(goal(0, 100, 30, 0));
  waitStill(p);
  CHECK(p.c().stopReason() == StopReason::CLOSED_EMPTY);
  p.c().goTo(goal(100, 100, 30));
  waitStill(p);
  CHECK(p.c().stopReason() == StopReason::TARGET);
  p.w.part = 60;
  p.c().goTo(goal(0, 100, 30, -1, false));
  waitStill(p);
  CHECK(p.c().stopReason() == StopReason::PART);
  p.w.part = 40;
  p.run(3000);
  CHECK(p.c().stopReason() == StopReason::PART_LOST && p.c().partLost());
  p.cutPower();
  p.run(50);
  CHECK(p.c().stopReason() == StopReason::FAULT);
}

TEST(broken_calibrations_are_refused) {
  Controller c(RAIL, {});
  Calibration k;
  k.valid = true;
  k.friction = RAIL.friction;
  CHECK(c.load(k));
  k.zero = std::nanf("");
  CHECK(!c.load(k) && !c.calibration().valid);
  k.zero = 1;
  k.friction = 5;
  CHECK(!c.load(k));
  CHECK(!c.goTo(goal(std::nanf(""), 50, 20)));
}
