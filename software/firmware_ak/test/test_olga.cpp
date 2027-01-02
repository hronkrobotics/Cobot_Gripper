// What the drives of OLGA Link and OLGA Rail need: parking, torque limits over the opening, heat, soft pads, the brake of the board.
// The simulated gripper follows every row of motion.json and watches the torque limits itself.
#include "check.h"
#include "plant.h"

using namespace grip;
using sim::Plant;
using sim::World;

namespace {

constexpr double ROOM = 0.06;                 // N m that a limit may be passed by: the motor answers between two of our commands

World world(int link) { return link == 2 ? sim::irisWorld() : link ? sim::linkWorld() : World{}; }
const char* name(int link) { return link == 2 ? "iris" : link ? "link" : "rail"; }
Goal goal(float opening, float speed, float force, float expected = -1.0f, bool regrip = true) { return {opening, speed, force, expected, regrip}; }

bool finish(Plant& p) {
  for (int i = 0; i < 25000 && p.c().state() == State::HOMING; i++) p.step();
  return p.c().state() == State::READY;
}
void homed(Plant& p) {
  p.run(60);
  CHECK(p.c().home());
  CHECK(finish(p));
  if (p.c().state() != State::READY) note("homing: detail %d", static_cast<int>(p.c().detail()));
  p.run(500);
  p.peakForce = 0;
  p.overLimit = -9;
}
// Homes a hand that somebody holds where it is until the motor has it. Else the springs would have closed it before.
bool homeFrom(Plant& p, const Gripper& as) {
  const double springs = p.w.springScale;
  p.w.springScale = 0;
  p.run(60);
  const bool started = p.c().home(as);
  p.run(20);
  p.w.springScale = springs;
  CHECK(started);
  return finish(p);
}
void waitStill(Plant& p, int limit = 9000) {
  for (int i = 0; i < limit && (p.c().motion() == Motion::MOVING || p.c().motion() == Motion::PRESSING); i++) p.step();
  p.run(500);
}
double mostTorque(Plant& p, int ms) {
  double most = 0;
  for (int i = 0; i < ms; i++) { p.step(); most = std::fmax(most, std::fabs(p.torque)); }
  return most;
}

}  // namespace

// ---- parking -------------------------------------------------------------------------------------------------------
TEST(link_parks_and_lets_go) {
  Plant p(world(true), {}, 1);
  homed(p);
  CHECK(p.c().parked());                      // a homing ends there
  CHECK(p.c().possibleForce() > 40);          // the springs alone would hold a part here with that
  p.c().goTo(goal(50, 100, 30));
  waitStill(p);
  CHECK(!p.c().parked());
  p.c().goTo(goal(140, 100, 30));
  waitStill(p);
  CHECK(p.c().parked() && p.c().stopReason() == StopReason::TARGET);
  CHECK(p.angle() > p.real.m.parkFrom && p.angle() < p.real.m.parkTo);
  p.ampSeconds = 0;
  CHECK(mostTorque(p, 60000) < 0.02);         // a minute without any torque
  CHECK(p.c().parked());
  CHECK_NEAR(p.opening(), 140, 0.01);
  CHECK(p.overLimit < ROOM);
  note("parked at %.1f deg, %.3f A from the 24 V", p.angle() * 180 / M_PI, p.ampSeconds / 60);
  p.c().goTo(goal(0, 100, 30, 0));            // and out again
  waitStill(p);
  CHECK(p.c().stopReason() == StopReason::CLOSED_EMPTY && p.overLimit < ROOM);
}

TEST(rail_never_parks_and_holds_itself_open) {
  Plant p(world(false), {}, 1);
  homed(p);
  p.c().goTo(goal(140, 100, 30));
  waitStill(p);
  p.run(5000);
  CHECK(!p.c().parked());
  CHECK_NEAR(p.opening(), 140, 0.4);
  CHECK(std::fabs(p.torque) > 1.0);
  note("rail stands open at 140 mm with %.2f N m, for ever are %.2f", p.torque, static_cast<double>(RAIL.heatForEver));
}

TEST(a_parked_hand_stays_and_is_recognised_after_a_power_cut) {
  Plant p(world(true), {}, 1);
  homed(p);
  const Calibration kept = p.c().calibration();
  p.cutPower();
  const double at = p.angle();
  p.run(5000);
  CHECK_NEAR(p.angle(), at, 0.006);           // the play of the gearbox
  Plant q(world(true), {}, 141);              // the board starts again too
  q.c().load(kept);
  q.cutPower();
  q.restorePower();
  q.run(100);
  CHECK_EQ(q.sent, 0u);
  const double before = q.angle();
  CHECK(q.c().activate());
  CHECK(mostTorque(q, 3000) < 0.02);
  CHECK(q.c().state() == State::READY && q.c().parked() && !q.c().holding());
  CHECK_NEAR(q.angle(), before, 0.002);
  CHECK(q.c().goTo(goal(140, 100, 30)));      // it is open already
  CHECK(mostTorque(q, 1000) < 0.02);
  CHECK(q.c().parked() && q.c().contact() == Contact::ARRIVED);
  CHECK(q.c().goTo(goal(60, 100, 30)));
  waitStill(q);
  CHECK_NEAR(q.opening(), 60, 0.3);
}

TEST(rest_with_0_leaves_a_parked_hand_open) {
  Plant p(world(true), {}, 1);
  homed(p);
  p.c().reset();
  p.run(5000);
  CHECK_NEAR(p.opening(), 140, 0.01);
  p.c().activate();
  p.run(500);
  CHECK(p.c().parked());
  p.c().release(true);
  p.run(3000);
  CHECK(p.c().state() == State::RELEASED && p.opening() > 139.9 && std::fabs(p.torque) < 0.02);
}

TEST(leaving_the_park_needs_little_torque) {
  for (float speed : {10.0f, 50.0f, 125.0f})
    for (float force : {5.0f, 100.0f}) {
      Plant p(world(true), {}, 1);
      homed(p);
      p.c().goTo(goal(0, speed, force, 0));
      double most = 0;
      while (p.opening() > 139.9 && p.now < 60000) { p.step(); most = std::fmax(most, std::fabs(p.torque)); }
      CHECK(most < p.real.most(140, false) + ROOM);
      waitStill(p, 16000);
      CHECK(p.c().stopReason() == StopReason::CLOSED_EMPTY);
      CHECK(p.overLimit < ROOM);
    }
}

TEST(a_hand_that_is_pushed_off_its_park_goes_back_and_then_holds_itself) {
  Plant p(world(true), {}, 1);
  homed(p);
  for (int i = 0; i < 6; i++) {
    const double way = p.real.m.parkFrom - p.angle() - 0.15;   // somebody or a crash turned the cam by 11 deg
    for (int k = 0; k < 50; k++) { p.turnBy(way / 50); p.step(); }
    p.run(4000);
    CHECK_NEAR(p.opening(), 140, 0.7);
    CHECK(p.c().parked() == (i < 3));
    CHECK(p.c().state() == State::READY);
  }
  p.c().goTo(goal(140, 50, 30));              // a new command tries again
  waitStill(p);
  CHECK(p.c().parked());
}

TEST(a_hand_that_parks_can_be_told_something_else_on_the_way) {
  for (double at : {60.0, 120.0, 136.0, 139.0, 139.9, 139.999})
    for (float then : {0.0f, 100.0f, 137.0f, 139.5f, 140.0f}) {
      Plant p(world(true), {}, 1);
      homed(p);
      p.c().goTo(goal(40, 100, 30));
      waitStill(p);
      p.c().goTo(goal(140, 100, 30));
      for (int i = 0; i < 9000 && p.opening() < at; i++) p.step();
      p.c().goTo(goal(then, 100, 30, 0));
      waitStill(p);
      if (then > 0) CHECK_NEAR(p.c().opening(), then, 0.35);
      if (then > 0) CHECK(p.c().stopReason() == StopReason::TARGET);
      else CHECK(p.c().stopReason() == StopReason::CLOSED_EMPTY);
      CHECK(p.c().parked() == (then == 140.0f));
      CHECK(p.overLimit < ROOM);
    }
}

TEST(openings_close_to_the_end_are_reached) {
  for (int link : {0, 1, 2})
    for (float mm : {130.0f, 134.0f, 136.0f, 138.0f, 139.0f, 139.5f}) {
      Plant p(world(link), {}, 1);
      homed(p);
      p.c().goTo(goal(60, 100, 30));
      waitStill(p);
      p.c().goTo(goal(mm, 100, 30));
      waitStill(p);
      CHECK_NEAR(p.opening(), mm, 0.35);
      CHECK(p.c().stopReason() == StopReason::TARGET && !p.c().parked());
      p.run(3000);
      CHECK_NEAR(p.opening(), mm, 0.35);
      CHECK(p.overLimit < ROOM);
    }
}

// ---- torque limits over the opening --------------------------------------------------------------------------------
TEST(one_finger_alone_never_gets_more_than_the_parts_stand) {
  for (int link : {0, 1, 2}) {
    double worst = -9, at = 0, peak = 0;
    for (double width : {3.0, 30.0, 70.0, 110.0, 125.0, 131.0, 135.0, 137.0, 138.5, 139.5})
      for (float speed : {20.0f, 125.0f})
        for (float expected : {-1.0f, 0.0f}) {                 // 0: the robot expects nothing, so it comes in fast
          Plant p(world(link), {}, 1);
          homed(p);
          p.c().goTo(goal(140, 125, 100));
          waitStill(p);
          p.w.part = std::fmax(width, p.g().meetAt + 3);
          p.w.oneFinger = true;
          p.c().goTo(goal(0, speed, 100, expected));
          waitStill(p);
          CHECK(p.c().holding());
          if (p.overLimit > worst) { worst = p.overLimit; at = width; }
          peak = std::fmax(peak, p.peakForce);
        }
    CHECK(worst < ROOM);
    note("%s, one finger alone meets a part: at most %+.2f N m from the limit (at %.0f mm), hardest hit %.0f N", name(link), worst, at, peak);
  }
}

TEST(a_part_in_the_way_of_the_opening_fingers) {
  for (int link : {0, 1, 2})
    for (bool one : {false, true})
      for (double wall : {40.0, 100.0, 132.0, 137.0, 139.0, 139.7})
        for (float speed : {20.0f, 125.0f}) {
          Plant p(world(link), {}, 1);
          homed(p);
          p.c().goTo(goal(0, 100, 30, 0));
          waitStill(p);
          p.w.wall = wall;
          p.w.oneFinger = one;
          p.c().goTo(goal(140, speed, 100));
          double most = 0;
          for (int i = 0; i < 16000 && p.c().motion() == Motion::MOVING; i++) { p.step(); most = std::fmax(most, p.wallForce); }
          p.run(1000);
          CHECK(p.overLimit < ROOM);
          CHECK(p.c().motion() == Motion::STANDING);
          // Close to the end the fingers bend a little and the hand still parks.
          CHECK(p.c().contact() == Contact::OPENING || p.c().parked() || std::fabs(p.opening() - 140) < 0.5);
          if (wall < 135 && p.c().contact() != Contact::OPENING) note("%s, wall %.0f, one %d, %.0f mm/s: at %.1f mm, reason %d, wall force %.0f", name(link), wall, one, static_cast<double>(speed), p.opening(), static_cast<int>(p.c().stopReason()), most);
          if (wall < 135) CHECK(p.c().contact() == Contact::OPENING && p.c().stopReason() == StopReason::BLOCKED_OPENING);
          CHECK(most < 0.32 * static_cast<double>(speed) * (one ? 2 : 1) + 45);
          CHECK(p.c().goTo(goal(20, 100, 30, 0)));             // and it comes out again
          waitStill(p);
          CHECK_NEAR(p.c().opening(), 20, 0.4);
        }
}

TEST(a_wide_part_gets_what_the_opening_allows) {
  for (int link : {0, 1, 2})
    for (double width : {120.0, 130.0, 134.0, 137.0, 139.0, 139.6}) {
      Plant p(world(link), {}, 1);
      homed(p);
      p.c().goTo(goal(140, 100, 30));
      waitStill(p);
      p.w.part = width;
      CHECK(p.c().goTo(goal(0, 100, 100)));
      waitStill(p);
      CHECK(p.c().holding() && p.c().motion() == Motion::GRIPPING);
      const double at = p.opening(), possible = p.real.at(p.angle()).spring + p.real.most(at, false) * 1000 / std::fmax((p.real.m.fingers / 2.0) * p.real.at(p.angle()).slope, 1);
      CHECK_NEAR(p.padForce, std::fmin(100, possible), 8);     // the numbers of the CAD decide if 100 N are possible there
      if (possible > 108) CHECK(!p.c().limited());
      if (p.padForce < 88) CHECK(p.c().limited());             // never less than asked without saying so
      CHECK(p.padForce > (link == 2 ? 35 : 45));                                  // at least what the springs do
      CHECK(p.overLimit < ROOM);
      note("%s, %.0f mm part, asked 100 N: %.0f N, shown %.0f N, possible %.0f N%s", name(link), width, p.padForce, static_cast<double>(p.c().force()),
           possible, p.c().limited() ? ", limited" : "");
      p.w.part = width - 5;                                    // it slips
      p.run(3000);
      CHECK(p.c().holding() && p.c().regrips() == 1);
      p.w.part = -1;
      p.run(9000);
      CHECK(!p.c().holding() && p.c().stopReason() == StopReason::CLOSED_EMPTY);
      p.c().goTo(goal(140, 100, 30));
      waitStill(p);
      CHECK(p.c().parked() == (link == 1));
    }
}

TEST(more_force_than_the_opening_allows_is_called_limited) {
  static constexpr Limit WEAK[] = {{0, 2.4f, 2.4f}, {100, 2.4f, 2.4f}, {120, 0.9f, 2.4f}, {134, 0.9f, 2.4f}, {138, 0.8f, 1.7f}, {140, 0.3f, 0.3f}};
  Gripper weak = LINK;
  weak.limits = WEAK;
  weak.limitCount = 6;
  World w = world(true);
  w.gripper = &weak;
  for (double width : {60.0, 125.0}) {
    Plant p(w, {}, 1);
    homed(p);
    p.w.part = width;
    p.c().goTo(goal(0, 100, 90));
    waitStill(p);
    CHECK(p.c().holding() && p.c().motion() == Motion::GRIPPING);
    CHECK(p.c().limited() == (width > 100));
    if (width > 100) CHECK(std::fabs(p.torque) < 1.1 && p.padForce < 80 && p.padForce > 45);
    if (width > 100) CHECK_NEAR(p.c().possibleForce(), p.padForce, 6);
    note("limit %.2f N m at %.0f mm, asked 90 N: %.0f N", static_cast<double>(weak.limit(static_cast<float>(width)).close), width, p.padForce);
  }
}

TEST(an_easy_grip_is_not_called_limited) {
  for (int link : {0, 1, 2})
    for (float force : {10.0f, 40.0f, 80.0f}) {
      Plant p(world(link), {}, 1);
      homed(p);
      p.put(60);
      p.c().goTo(goal(0, 100, link == 2 ? 0.3f * force : force));
      waitStill(p);
      p.run(3000);
      CHECK(!p.c().limited());
      CHECK(p.c().possibleForce() > (link == 2 ? 20 : 90));
    }
}

// ---- homing --------------------------------------------------------------------------------------------------------
TEST(homing_from_everywhere_against_the_rubber_stops) {
  for (int link : {0, 1, 2}) {
    double worst = -9, longest = 0, push = 0;
    for (double from : {-0.4, 0.0, 5.0, 70.0, 130.0, 137.0, 139.5, 141.0})
      for (double rubber : {15.0, 100.0, 600.0}) {
        World w = world(link);
        w.stopStiffness = rubber;
        Plant p(w, {}, from < 1 ? w.padsMeet + from : from);
        const uint32_t start = p.now;
        CHECK(homeFrom(p, *w.gripper));
        longest = std::fmax(longest, (p.now - start) / 1000.0);
        if (p.c().state() != State::READY) { note("%s from %.1f mm, rubber %.0f: detail %d at %.1f mm", name(link), from, rubber, static_cast<int>(p.c().detail()), p.opening()); continue; }
        p.run(500);
        worst = std::fmax(worst, p.overLimit);
        push = std::fmax(push, p.peakForce);
        CHECK_NEAR(p.c().calibration().zero, 0.7, rubber < 20 ? 0.04 : 0.02);
        CHECK_NEAR(p.c().calibration().padsMeet, 0, 0.8);
        CHECK(p.c().parked() == (link == 1));
      }
    CHECK(worst < ROOM && longest < 20);
    note("%s: at most %.1f s, %+.2f N m from the limit, %.0f N on the pads", name(link), longest, worst, push);
  }
}

TEST(homing_with_one_finger_blocked_stays_gentle) {
  for (int link : {0, 1, 2})
    for (double at : {20.0, 80.0, 120.0, 134.0, 138.0}) {
      for (bool closing : {false, true}) {
        World w = world(link);
        w.oneFinger = true;
        if (closing) w.part = at; else w.wall = at;
        Plant p(w, {}, closing ? at + 1 : 1);
        const bool done = homeFrom(p, *w.gripper);
        CHECK(!done || (!closing && at > 130));                // the fingers bend by a mm, then it may still reach the stop
        CHECK(p.overLimit < ROOM);
        CHECK(p.peakForce < 150 && p.wallForce < 90);            // one finger alone carries the springs of both
        if (p.overLimit >= ROOM || p.peakForce > 150) note("%s %s at %.0f: %.2f over at %.1f mm, pads %.0f N, ready %d, detail %d", name(link), closing ? "part" : "wall", at, p.overLimit, p.overAt, p.peakForce, done, static_cast<int>(p.c().detail()));
      }
    }
}

TEST(every_wrong_type_is_found) {
  for (int link : {0, 1, 2})
    for (bool learnedRight : {true, false})     // one that opens the other way round is found by that. With the direction learned wrong it looks right
      for (double from : {0.0, 70.0, 141.0})
        for (double part : {-1.0, 15.0, 40.0, 60.0}) {
          if (part > from) continue;
          World w = world(link);
          w.part = part;
          Plant p(w, {}, std::fmax(from, w.gripper->meetAt));
          p.c().setClockwise(learnedRight ? 1 : -1);
          const Gripper& named = link == 1 ? RAIL : LINK;
          CHECK(!homeFrom(p, named));
          CHECK(sim::saysWrongHand(p.c().detail(), *w.gripper, named, learnedRight));
          CHECK(!p.c().calibration().valid);
          // The other gripper bounces off its stop faster. And the springs of OLGA Link need more than closed fingers of OLGA Iris may get: named
          // link it presses them together with that, each with a third of it.
          CHECK(p.overLimit < (link == 2 && learnedRight ? 0.5 : 2.5 * ROOM));
          if (p.overLimit >= 2.5 * ROOM)
            note("%s as %s from %.0f, part %.0f, direction %s: %.2f over at %.1f mm, detail %d", name(link), named.name, from, part, learnedRight ? "right" : "wrong", p.overLimit, p.overAt, static_cast<int>(p.c().detail()));
        }
  // How far the motor turns from stop to stop
  note("rail %.0f deg, link %.0f deg", (RAIL.stopOpen - RAIL.stopClosed) * 180 / M_PI, (LINK.stopOpen - LINK.stopClosed) * 180 / M_PI);
}

// ---- closing on nothing --------------------------------------------------------------------------------------------
TEST(closed_on_nothing_rests_quietly_on_the_pads) {
  for (int link : {0, 1, 2})
    for (double pads : {8.0, 20.0, 60.0}) {   // N/mm: soft pads, normal, hard fingers
      World w = world(link);
      w.fingerStiffness = pads;
      Plant p(w, {}, 1);
      homed(p);
      p.c().goTo(goal(60, 100, 30));
      waitStill(p);
      p.peakForce = 0;
      p.c().goTo(goal(0, 100, 100, 0));
      waitStill(p);
      CHECK(p.c().stopReason() == StopReason::CLOSED_EMPTY && !p.c().holding());
      p.run(300);                             // the motor lets go within a second
      const double at = p.angle();
      const double torque = mostTorque(p, 10000);
      CHECK(torque < 0.03);                   // the springs do it, the motor has nothing to do
      if (torque >= 0.03) note("%s, pads %.0f N/mm: %.3f N m", name(link), pads, torque);
      CHECK_NEAR(p.angle(), at, 0.01);
      CHECK(p.c().opening() < p.g().meetAt + 0.5);
      CHECK(p.peakForce < 55);
      CHECK(p.c().goTo(goal(0, 100, 100, 0)) && p.c().contact() == Contact::ARRIVED);          // again: nothing happens
      p.run(100);
      CHECK(p.c().motion() == Motion::STANDING);
      CHECK(p.overLimit < ROOM);
      if (pads == 8.0) note("%s with soft pads rests at %.1f mm, %.0f N, hardest %.0f N", name(link), p.opening(), p.padForce, p.peakForce);
    }
}

// ---- heat ----------------------------------------------------------------------------------------------------------
// Twice the noise that the other tests assume: homing must still find the right place, or refuse.
TEST(homing_with_noise) {
  for (int link : {0, 1, 2})
    for (int seed = 0; seed < 12; seed++) {
      World w = world(link);
      w.currentNoise = 0.1;
      w.speedNoise = 0.04;
      w.cogging = 0.03;
      w.springScale = 0.85 + 0.15 * (seed % 3);
      w.rotorFriction *= 0.7 + 0.3 * (seed / 3 % 3);
      Plant p(w, {}, seed % 2 ? 1 : 70);
      p.run(1500);
      p.overLimit = -9;
      CHECK(p.c().home());
      CHECK(finish(p));
      CHECK_NEAR(p.c().opening(), p.opening(), 0.7);                    // of 432 such homings 8 in 10 were within 0.2 mm, the worst 0.7
      CHECK(p.overLimit < ROOM);
    }
}

// Homing pushes gently, so it cannot tell the open stop from very stiff gears. Then it must say so, never find a wrong zero.
TEST(homing_with_stiff_gears) {
  for (int link : {0, 1, 2})
    for (double friction : {0.5, 1.0, 1.5, 2.0, 3.0, 4.0}) {
      World w = world(link);
      w.rotorFriction *= friction;
      w.jawDrag *= friction;
      Plant p(w, {}, 60);
      p.run(9000);
      CHECK(p.c().home());
      const bool done = finish(p);
      if (friction < 1.6 || (link == 0 && friction < 2.1)) CHECK(done);
      if (done) CHECK_NEAR(p.c().opening(), p.opening(), 0.4);
      else CHECK(p.c().detail() == Detail::TOO_LONG || p.c().detail() == Detail::PADS_NOT_FOUND || p.c().detail() == Detail::NO_OPEN_STOP || (friction > 2 && p.c().detail() == Detail::WRONG_WAY));
      // Friction that nobody knows looks like a spring. The motor may then give a little more, which this friction takes away again.
      CHECK(p.overLimit < ROOM + (friction > 2 ? 0.1 * friction : 0.0));
      if (friction >= 1.5) note("%s, friction x %.1f: %s, detail %d, %.2f N m from the limit at %.1f mm", name(link), friction, done ? "homed" : "refused", static_cast<int>(p.c().detail()), p.overLimit, p.overAt);
    }
}

// The heat model of mechanical/link/calc.py, written down once more: motor with plate, shell, room. Everything in it is assumed.
namespace {
struct ThreeBodies {
  double motor = 25, shell = 25;
  void run(double torque, double seconds) {
    const double watts = 1.9 * torque * torque + 0.8;
    for (double t = 0; t < seconds; t += 1) {
      const double out = 0.29 * (motor - shell), away = 0.33 * (shell - 25);
      motor += (watts - out) / 174;
      shell += (out - away) / 360;
    }
  }
};
}  // namespace

TEST(heat_account_alone) {
  for (const Gripper* g : {&RAIL, &LINK}) {
    Heat h;
    h.setup(g->heatForEver, g->heatWarm, g->heatTime);
    CHECK_NEAR(h.used(25), g->heatWarm * g->heatWarm / (g->heatForEver * g->heatForEver), 0.001);
    const float full = g->heatForEver * g->heatForEver;
    int seconds = 0;
    while (h.used(25) < 1 && seconds < 100000) { h.add(2.43f * 2.43f, 1); seconds++; }
    note("%s: from warm, 2.43 N m may stay %d s", g->name, seconds);
    CHECK(seconds > 30);                      // that long as "short" in the motion file says
    Heat e;
    e.setup(g->heatForEver, g->heatWarm, g->heatTime);
    for (int i = 0; i < 100000; i++) e.add(full, 1);
    CHECK_NEAR(e.used(25), 1, 0.01);
    for (int i = 0; i < 100000; i++) e.add(0, 1);
    CHECK_NEAR(e.used(25), 0, 0.01);
    CHECK_NEAR(e.used(45), 0.5, 0.001);       // the driver temperature counts too
    CHECK(e.used(65) > 0.999f);
    // The same numbers through tick(), every millisecond
    Heat t;
    t.setup(g->heatForEver, g->heatWarm, g->heatTime);
    for (int i = 0; i < 60000; i++) t.tick(2.0f);
    Heat s;
    s.setup(g->heatForEver, g->heatWarm, g->heatTime);
    for (int i = 0; i < 60; i++) s.add(4.0f, 1);
    CHECK_NEAR(t.used(25), s.used(25), 1e-3);
  }
}

TEST(a_long_strong_grip_gets_weaker_slowly_and_keeps_the_part) {
  for (int link : {0, 1, 2}) {
    Gripper quick = link == 2 ? IRIS : link ? LINK : RAIL;       // the clock of the heat runs faster, so that the test does not take an hour
    const double there = link == 2 ? 27.5 : 100;                 // more than one finger of OLGA Iris may get
    quick.heatTime *= 0.02f;
    World w = world(link);
    w.gripper = &quick;
    Plant p(w, {}, 1);
    homed(p);
    p.put(60);
    p.c().goTo(goal(0, 100, 100));
    waitStill(p);
    CHECK_NEAR(p.padForce, there, link == 2 ? 4 : 7);
    bool warned = false;
    double before = p.padForce, worst = 0, warnedAt = 0;
    for (int i = 0; i < 3000; i++) {
      p.run(100);
      if (p.c().warm() && !warned) { warned = true; warnedAt = p.padForce; }
      worst = std::fmax(worst, before - p.padForce);           // N in 0.1 s
      before = p.padForce;
    }
    CHECK(p.c().holding());
    CHECK(worst < 3);
    if (link == 2) CHECK(p.padForce > there - 3);                // less than its motor may hold for ever. The warning may come after hours
    else if (p.c().limited()) {
      CHECK(warned && warnedAt > 93);                          // the warning comes first
      CHECK(std::fabs(p.torque) < static_cast<double>(quick.heatForEver) + 0.05);
      CHECK(p.c().heatUsed() < 1.01f);
    }
    CHECK(p.padForce > 0.6 * there);
    note("%s, 100 N for ever: %.0f N at the end, motor %.2f N m, at most %.1f N less in 0.1 s", name(link), p.padForce, std::fabs(p.torque), worst);
    p.w.part = -1;                            // nothing to do any more: it cools down and is strong again
    p.run(400000);
    CHECK(!p.c().warm());
  }
}

TEST(standing_open_too_wide_warns_and_never_moves) {
  Gripper quick = RAIL;
  quick.heatTime *= 0.02f;
  World w = world(false);
  w.gripper = &quick;
  Plant p(w, {}, 1);
  homed(p);
  const float wait = p.c().waitOpening();
  p.c().goTo(goal(140, 100, 30));
  waitStill(p);
  p.run(300000);
  CHECK(p.c().warm());
  CHECK_NEAR(p.opening(), 140, 0.4);          // a warning, but no motion that nobody asked for
  p.c().goTo(goal(wait, 100, 30));
  waitStill(p);
  p.run(300000);
  CHECK(p.c().heatUsed() < 1.0f);
  p.w.boardCelsius = 75;                      // the driver reports heat
  p.run(3000);
  CHECK(p.c().warm());
  CHECK_NEAR(p.opening(), wait, 0.4);
  note("rail may stand open for ever up to %.0f mm", static_cast<double>(wait));
}

TEST(waiting_opening) {
  for (int link : {0, 1, 2}) {
    Plant p(world(link), {}, 1);
    homed(p);
    const double mm = p.c().waitOpening();
    p.c().goTo(goal(static_cast<float>(mm), 100, 30));
    waitStill(p);
    p.run(5000);
    CHECK(std::fabs(p.torque) <= static_cast<double>(p.g().heatForEver) + 0.02);
    CHECK(mm > ((link == 1) ? 50 : 90) && mm <= (link == 2 ? 150 : 139));
    note("%s: up to %.0f mm, there the motor gives %.2f N m", name(link), mm, p.torque);
  }
}

// ---- brake and power cut -------------------------------------------------------------------------------------------
TEST(power_cut_with_an_open_hand_closes_gently) {
  for (int link : {0, 1, 2})
    for (double volts : {1.2, 2.2, 4.0})
      for (double open : {60.0, 130.0, 138.0, 141.0}) {
        World w = world(link);
        w.brakeVolts = volts;
        Plant p(w, {}, 1);
        homed(p);
        p.c().goTo(goal(static_cast<float>(std::fmin(open, 140)), 100, 30));
        waitStill(p);
        p.peakForce = 0;
        p.cutPower();
        double fastest = 0;
        const uint32_t start = p.now;
        bool told = false;
        while (p.now - start < 4000 && p.padForce == 0) {
          p.step();
          fastest = std::fmax(fastest, -p.fingerSpeed());
          if (p.now - start == 3) told = p.c().state() == State::FAULT && p.c().fault() == Fault::LOW_VOLTAGE;
          CHECK(std::fabs(p.c().torqueAsked()) < 3);
        }
        p.run(500);
        CHECK(told || p.c().state() == State::FAULT);
        if (link == 1 && open > 140) { CHECK_NEAR(p.opening(), 140, 0.01); continue; }
        CHECK(p.opening() < p.g().meetAt + 1);
        CHECK(fastest < 160);
        CHECK(p.peakForce < 80);
        CHECK(p.c().detail() == Detail::SUPPLY);               // a working brake is no broken brake
        if (volts == 2.2 && open > 135) note("%s from %.0f mm: %.0f mm/s for each finger, peak %.0f N", name(link), open, fastest, p.peakForce);
      }
}

TEST(a_broken_brake_is_a_fault_in_every_state) {
  for (int link : {0, 1, 2})
    for (int state = 0; state < 6; state++) {
      Plant p(world(link), {}, 1);
      if (state > 0) homed(p);
      if (state == 1) p.c().reset();
      if (state == 2) { p.c().goTo(goal(80, 100, 30)); waitStill(p); }
      if (state == 3) { p.c().goTo(goal(0, 50, 30)); p.run(400); }
      if (state >= 4) { p.put(60); p.c().goTo(goal(0, 100, 60)); waitStill(p); }
      if (state == 5) { p.motorFault = 2; p.run(5); p.motorFault = 0; }
      const double held = p.padForce;
      p.w.brakeBroken = true;
      p.run(10);
      CHECK(p.c().state() == State::FAULT && p.c().detail() == Detail::BRAKE_ON && p.c().fault() == Fault::INTERNAL);
      p.run(3000);
      if (state == 4) CHECK_NEAR(p.padForce, held, 3);         // a grip stays until somebody has switched the 24 V off
      if (state != 4) CHECK(std::fabs(p.fingerSpeed()) < 25);
      p.c().reset();
      p.run(20);
      CHECK(p.c().detail() == Detail::BRAKE_ON);               // comes back as long as it is true
      p.w.brakeBroken = false;
      p.run(20);
      p.c().reset();
      p.run(500);
      CHECK(p.c().state() == State::OFF);
    }
}

// The motor goes on with the last command it heard. One that should only brake must not push anywhere when the fingers slow down.
TEST(a_braking_command_never_pushes) {
  double furthest = 0;
  for (int link : {0, 1, 2})
    for (bool homing : {false, true})
      for (int when : {300, 600, 900, 2200, 3200, 4200, 5200, 6200})
        for (int heard : {2, 4, 8, 20}) {
          Plant p(world(link), {}, 1);
          if (homing) {
            p.run(60);
            CHECK(p.c().home());
            p.run(when);
          } else {
            homed(p);
            p.c().goTo(goal(0, 125, 30, 0));
            waitStill(p);
            p.c().goTo(goal(140, 125, 100));
            p.run(when / 10);
          }
          p.c().reset();
          for (int i = 0; i < heard; i++) {
            p.step();
            if (i >= 2) CHECK(p.last().kp < 0.1f && std::fabs(p.last().speed) < 0.05f && std::fabs(p.last().torque) < 0.03f);
          }
          p.canUp = false;                    // and from now on the motor hears nothing any more
          const double at = p.opening();
          double most = 0;
          for (int i = 0; i < 1500; i++) { p.step(); most = std::fmax(most, p.opening() - at); }
          furthest = std::fmax(furthest, heard > 2 ? most : 0);
        }
  CHECK(furthest < 6);
  note("told to brake, then the CAN cable breaks: the fingers open at most %.1f mm further", furthest);
}

TEST(a_brake_that_works_is_no_fault) {
  Tuning t;
  t.supply.brakeWatts = 1000.0f;              // closes as fast as it can, the brake takes the energy
  for (int link : {0, 1, 2})
    for (double volts : {1.2, 4.0}) {
      World w = world(link);
      w.brakeVolts = volts;
      Plant p(w, t, 1);
      homed(p);
      double most = 0;
      for (int i = 0; i < 10; i++) {
        p.c().goTo(goal((link == 1) ? 139.0f : 140.0f, 125, 100));
        for (int k = 0; k < 1500; k++) { p.step(); most = std::fmax(most, static_cast<double>(p.brakeAmps())); }
        p.c().goTo(goal(0, 125, 100, 0));
        for (int k = 0; k < 1500; k++) { p.step(); most = std::fmax(most, static_cast<double>(p.brakeAmps())); }
      }
      CHECK(p.c().state() == State::READY);
      p.c().reset();                          // and with the motor only damping
      p.run(5000);
      CHECK(p.c().state() == State::OFF);
      if (volts > 2) note("%s: up to %.2f A through a good brake", name(link), most);
    }
}

TEST(a_power_cut_is_known_at_once_if_the_brake_works) {
  Plant p(world(false), {}, 1);
  homed(p);
  p.c().goTo(goal(140, 100, 30));
  waitStill(p);
  p.c().goTo(goal(0, 125, 30, 0));
  p.run(200);
  p.cutPower();
  int ms = 0;
  while (p.c().state() == State::READY && ms < 20) { p.step(); ms++; }
  CHECK(ms <= 5);
  p.run(10);
  CHECK(p.c().torqueAsked() >= -0.001f);      // the last commands push nothing closed
  note("noticed after %d ms", ms);
}

// ---- the tables ----------------------------------------------------------------------------------------------------
TEST(limits_and_places_of_the_tables) {
  for (int link : {0, 1, 2}) {
    const Gripper& g = *world(link).gripper;
    const sim::Real real(g.name);
    CHECK(g.gearing.good());
    CHECK(g.parks() == (link == 1));
    for (double o = -3; o < 145; o += 0.1) {
      const Limit l = g.limit(static_cast<float>(o));
      CHECK_NEAR(l.close, real.most(o, false), 0.002);
      CHECK_NEAR(l.open, real.most(o, true), 0.002);
    }
    CHECK(g.stopClosed < g.gearing.row(0).angle + 0.02f && g.stopOpen > g.gearing.maxAngle());
  }
}
