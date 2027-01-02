// Hard use of both grippers: one finger blocked at every opening, a thousand times parked, power cuts at any moment, a day of picks.
#include <algorithm>
#include <random>

#include "rig.h"

using namespace grip;
using sim::Plant;
using sim::World;

namespace {

constexpr double MOST_PUSH = 0.011;           // N m s above the limit: the rotor has 0.017 in a normal move, so the parts do not feel it

const char* name(int link) { return link == 2 ? "iris" : link ? "link" : "rail"; }
Goal goal(float opening, float speed, float force, float expected = -1.0f) { return {opening, speed, force, expected, true}; }
void waitStill(Plant& p, int limit = 9000) {
  for (int i = 0; i < limit && (p.c().motion() == Motion::MOVING || p.c().motion() == Motion::PRESSING); i++) p.step();
  p.run(300);
}
void ready(Plant& p) {                        // homed before, now activated
  p.run(60);
  p.calibrate();
  CHECK(p.c().activate());
  p.run(1500);
  CHECK(p.c().state() == State::READY);
}

}  // namespace

// Every millimetre, closing and opening, soft and stiff fingers: the whole motor on one finger.
TEST(one_finger_blocked_at_every_opening) {
  for (int link : {0, 1, 2})
    for (bool opens : {false, true}) {
      double worst = -9, at = 0, push = 0;
      for (int mm = 1; mm < 140; mm++) {
        World w = worldOf(link);
        w.steps = 20;
        w.oneFinger = true;
        w.fingerStiffness = mm % 2 ? 20 : 60;
        w.rotorFriction *= mm % 3 == 0 ? 0.5 : 1.0;
        Plant p(w, {}, opens ? 1 : std::min(140.0, mm + 1.0 + 30 * (mm % 5)));
        p.calibrate();
        if (!opens) p.w.part = mm;            // else the springs shut the fingers before anybody activates
        ready(p);
        if (!opens) {                         // open first, then come back to the part
          p.c().goTo(goal(140, 125, 100));
          waitStill(p);
        } else {
          p.w.wall = mm;
        }
        p.overLimit = -9;
        p.overPush = 0;
        p.c().goTo(goal(opens ? 140.0f : 0.0f, mm % 4 < 2 ? 125.0f : 30.0f, 100, 0));
        waitStill(p);
        for (int i = 0; i < 3; i++) {         // and change the force
          p.c().goTo(goal(opens ? 140.0f : 0.0f, 125, i % 2 ? 100.0f : 10.0f, 0));
          waitStill(p, 3000);
        }
        CHECK(p.c().state() == State::READY);
        if (p.overLimit > worst) { worst = p.overLimit; at = mm; }
        push = std::fmax(push, p.overPush);
      }
      CHECK(worst < (link == 2 ? 0.35 : 0.25));                   // for a ms or two, when the fingers bounce. The push counts
      CHECK(push < 0.001);
      note("%s, %s: at most %+.3f N m from the limit, at %.0f mm", name(link), opens ? "opening" : "closing", worst, at);
    }
}

// The cam has to turn on for some degrees without the help of anything. Dry it needs more torque, greased nothing brakes it. Homed as
// it is, then the grease gets worse or better by up to 40 % and the springs by 5 %.
TEST(a_thousand_times_parked_dry_and_greased) {
  std::mt19937 random(5);
  const auto any = [&random](double a, double b) { return a + (b - a) * (random() / 4294967296.0); };
  int parked = 0, slid = 0, never = 0;
  double worst = -9, slowest = 0, push = 0;
  for (int i = 0; i < 20; i++) {
    World w = worldOf(true);
    w.steps = 20;
    const bool dry = i % 2;
    w.rotorFriction *= dry ? any(1.0, 1.3) : any(0.2, 0.5);
    w.jawDrag *= dry ? any(1.0, 1.5) : any(0.1, 0.5);
    w.springScale = any(0.8, 1.2);
    Plant p(w, {}, 1);
    p.run(60);
    CHECK(p.c().home(grip::LINK));
    for (int ms = 0; ms < 40000 && p.c().state() == State::HOMING; ms++) p.step();
    CHECK(p.c().state() == State::READY);
    const double grease = any(0.71, 1.4);
    p.w.rotorFriction *= grease;
    p.w.jawDrag *= grease;
    p.w.springScale *= any(0.95, 1.05);
    p.overLimit = -9;
    p.overPush = 0;
    for (int k = 0; k < 50; k++) {
      p.c().goTo(goal(static_cast<float>(any(0, 139.6)), static_cast<float>(any(10, 125)), static_cast<float>(any(5, 100)), 0));
      for (int ms = 0; ms < 200 + static_cast<int>(random() % 6000) && p.c().motion() != Motion::STANDING; ms++) p.step();
      never += p.c().holding();               // there is no part
      p.c().goTo(goal(140, static_cast<float>(any(10, 125)), static_cast<float>(any(5, 100))));
      int ms = 0;
      while (!p.c().parked() && ms < 16000) { p.step(); ms++; }
      slowest = std::fmax(slowest, ms * 0.001);
      parked += p.c().parked();
      const double at = p.angle();
      p.run(1000);
      slid += std::fabs(p.angle() - at) > 0.01 || std::fabs(p.torque) > 0.02;
    }
    worst = std::fmax(worst, p.overLimit);
    push = std::fmax(push, p.overPush);
  }
  CHECK_EQ(parked, 1000);
  CHECK_EQ(slid, 0);
  CHECK(never <= 5);
  CHECK(worst < 0.30 && push < 0.002);        // the limit drops from 1.7 to 0.3 N m within some ms when it runs onto the parking place
  note("parked %d of 1000 times, moved afterwards %d times, %+.3f N m from the limit, slowest %.1f s, %d times a part that was not there", parked, slid,
       worst, slowest, never);
}

// Power off at any moment, with any angle of the motor on its shaft. The motor may come back a turn further.
TEST(power_cuts_at_any_moment) {
  std::mt19937 random(6);
  const auto any = [&random](double a, double b) { return a + (b - a) * (random() / 4294967296.0); };
  double worst = -9, wrong = 0, push = 0, moved = 0;
  int kept = 0, parts = 0, stayed = 0, parks = 0;
  for (int i = 0; i < 400; i++) {
    const int link = i % 3; const bool usb = i % 3 == 0;                          // usb: the board lives on
    World w = worldOf(link);
    Rig r(w, 1, any(0, 6.28));
    r.m.w.steps = 20;
    if (!r.home(link + 1)) { CHECK(false); continue; }
    r.move(any(10, 140), 100, 30);
    r.wait();
    const bool part = i % 4 < 2;
    if (part) r.m.w.part = any(5, r.m.opening() > 139 ? 100 : std::max(6.0, r.m.opening() - 1));
    if (part && r.m.w.part > r.m.opening()) r.m.w.part = r.m.opening() - 1;
    r.move(i % 5 == 0 ? 140 : any(0, 60), 10 + static_cast<int>(any(0, 115)), any(10, 100), 0);
    r.busy(static_cast<int>(any(0, 2500)));
    const bool held = r.bits(regs::HOLDING), parked = r.bits(regs::PARKED);
    const double before = r.m.opening();
    r.m.cutPower();
    const int off = static_cast<int>(i % 7 == 0 ? any(1, 30) : any(30, 4000));
    r.run(off);
    if (!usb) r.reset();
    r.m.restorePower();
    const double start = r.m.opening();
    const uint32_t sent = r.m.sent;
    r.run(300);
    if (!usb) CHECK_EQ(r.m.sent, sent);                                 // nothing by itself
    if (held) { parts++; kept += std::fabs(r.m.opening() - r.m.w.part) < 6 && r.m.padForce > (link == 2 ? 4 : 15); }
    if (parked) { parks++; stayed += std::fabs(r.m.opening() - before) < 0.02; }
    r.m.overLimit = -9;
    r.m.overPush = 0;
    r.activate();
    for (int k = 0; k < 100 && r.state() == 1; k++) r.busy(100);
    CHECK_EQ(r.state(), 2);
    if (r.state() != 2) note("case %d: state %d, fault %d, detail %d at %.1f mm", i, r.state(), r.fault(), r.detail(), r.m.opening());
    if (off > 3000 && !part && !parked) CHECK(r.m.opening() < r.m.g().meetAt + 1);
    wrong = std::fmax(wrong, std::fabs(r.opening() - std::fmax(0, r.m.opening())));
    if (parked) CHECK(r.bits(regs::PARKED) == 1);
    if (off > 3000) moved = std::fmax(moved, std::fabs(r.m.opening() - start));                    // the activation moves nothing
    r.m.w.part = -1;
    r.busy(500);                               // it notices that the part is gone
    r.move(70, 100, 50);
    r.run(5);
    r.wait();
    CHECK_NEAR(r.m.opening(), 70, 0.6);
    worst = std::fmax(worst, r.m.overLimit);
    push = std::fmax(push, r.m.overPush);
  }
  CHECK_EQ(kept, parts);
  CHECK_EQ(stayed, parks);
  CHECK(wrong < 0.6 && moved < 0.6 && push < MOST_PUSH);
  note("400 cuts: %d of %d parts kept, %d of %d parked hands stayed open, opening wrong by at most %.2f mm, %.4f N m s above the limit (%.2f N m)", kept,
       parts, stayed, parks, wrong, push, worst);
}

// Somebody pulls the fingers away just after the activation, while the motor is still getting stronger. The plan stood still then, the
// torque that made up for the distance did not fit into the CAN frame any more, and the motor pushed with all it had.
TEST(fingers_pulled_away_during_the_soft_start_meet_no_hard_push) {
  double worst = -9, push = 0;
  for (int link : {0, 1, 2})
    for (double pull : {40.0, 80.0, -40.0, -80.0})
      for (int from = 20; from <= 120; from += 20)
        for (bool one : {false, true}) {
          World w = worldOf(link);
          w.steps = 20;
          w.oneFinger = one;
          Plant p(w, {}, 1);
          ready(p);
          p.c().goTo(goal(static_cast<float>(from), 100, 50));
          waitStill(p);
          p.c().reset();                       // off and on again. Nobody waits until the springs have closed it
          p.run(100);
          p.c().activate();
          while (p.c().state() == State::STARTING) { p.hand = 30; p.step(); }
          p.overLimit = -9;
          p.overPush = 0;
          p.c().goTo(goal(static_cast<float>(from), 100, 50));
          p.hand = link == 2 ? 0.25 * pull : pull;          // 30 N on each finger already push OLGA Iris shut, with the motor on
          p.run(290);
          p.hand = 0;
          p.run(300);
          worst = std::fmax(worst, p.overLimit);
          push = std::fmax(push, p.overPush);
        }
  CHECK(worst < 0.80 && push < MOST_PUSH);
  note("at most %+.2f N m from the limit, %.4f N m s", worst, push);
}

// A dip that is too short for the board to see, but long enough for the motor to start again, a turn further. It hears one more old
// command. When the board then only went silent, the motor ran into the open stop at full speed.
TEST(a_motor_that_starts_again_unseen_does_not_run_away) {
  for (int link : {0, 1, 2})
    for (int turn = 0; turn < 12; turn++)
      for (int motion = 0; motion < 3; motion++) {                      // standing, closing, opening
        Rig r(worldOf(link), 1, 0.52 * turn);
        CHECK(r.home(link + 1));
        r.move(motion == 1 ? 120 : 60, 100, 50);
        r.run(5);
        r.wait();
        if (motion > 0) { r.move(motion == 1 ? 0 : 130, 60, 50); r.run(300); }
        const double before = r.m.opening();
        r.m.cutPower();
        r.run(3);
        r.m.restorePower();
        r.m.overPush = 0;
        double widest = 0;
        for (int i = 0; i < 900; i++) { r.step(); widest = std::fmax(widest, r.m.opening()); }
        CHECK(r.state() == 6 && (r.detail() == static_cast<int>(regs::Detail::MOTOR_RESTARTED) ||       // or the brake told of the cut first
                                 (motion > 0 && r.detail() == static_cast<int>(regs::Detail::SUPPLY))));
        CHECK(widest < before + (motion == 2 ? 4 : 2) && r.m.overPush < MOST_PUSH);
        const uint32_t sent = r.m.sent;
        r.run(1000);
        CHECK_EQ(r.m.sent, sent);              // from then on nothing, until somebody activates
      }
}

TEST(a_broken_brake_while_gripping_keeps_the_part_until_the_power_is_off) {
  for (int link : {0, 1, 2})
    for (double width : {10.0, 60.0, 130.0})
      for (double force : {10.0, 60.0, 100.0}) {
        Rig r(worldOf(link));
        CHECK(r.home(link + 1));
        r.move(140, 100, 30);
        r.wait();
        r.m.w.part = width;
        r.move(0, 60, force, width);
        r.wait();
        CHECK(r.bits(regs::HOLDING) == 1);
        const double held = r.m.padForce;
        r.m.w.brakeBroken = true;
        r.run(10);
        CHECK(r.state() == 6 && r.detail() == 15 && r.bits(regs::SWITCH_OFF_24V) == 1);
        r.busy(5000);                          // somebody is slow
        CHECK_NEAR(r.m.padForce, held, 5);
        CHECK(r.move(140, 100, 30) == 6);      // and opens nothing by mistake
        r.m.cutPower();
        double least = 1e9;
        int free = 0;
        for (int i = 0; i < 2000; i++) { r.step(); least = std::fmin(least, r.m.padForce); free += r.m.padForce < 1.5; }
        // The springs have it. Those of OLGA Iris hold much less than its motor pressed, so the bent fingers spring back: a strong grip on a thin
        // part lets go for some ms
        CHECK(link == 2 ? free < 20 && r.m.padForce > 8 : least > std::fmin(15, held - 1));
      }
}

// As over a whole day: 30 picks a minute until nothing changes any more, then a long hold. Run with 3 hours and one hour of holding too.
TEST(heat_over_a_day_of_picks) {
  for (int link : {0, 1})
    for (float force : {70.0f, 100.0f}) {
      Plant p(worldOf(link), {}, 1);
      p.w.steps = 10;
      ready(p);
      const float wait = (link == 1) ? 60.0f : 90.0f;
      double most = 0, square = 0, least = 1e9, start = 0;
      long count = 0;
      int warnedAt = -1, lost = 0;
      const int picks = 100 * 30;             // 100 minutes, three to ten times the time constant. After that every hour is the same
      for (int n = 0; n < picks; n++) {
        const uint32_t from = p.now;
        p.w.part = -1;
        p.c().goTo(goal(wait, 100, 30));
        while (p.now - from < 600) { p.step(); square += p.torque * p.torque; count++; }
        p.w.part = 40;
        p.c().goTo(goal(0, 100, force, 40));
        while (p.now - from < 1950) { p.step(); square += p.torque * p.torque; count++; }
        const double f = p.padForce;
        if (n == 0) start = f;
        if (n > picks / 2) least = std::fmin(least, f);
        lost += !p.c().holding();
        while (p.now - from < 2000) { p.step(); square += p.torque * p.torque; count++; }
        most = std::fmax(most, static_cast<double>(p.c().heatUsed()));
        if (p.c().warm() && warnedAt < 0) warnedAt = n / 30;
      }
      const double rms = std::sqrt(square / count);
      CHECK_EQ(lost, 0);
      CHECK(most < 1.02);
      CHECK_NEAR(start, force, 5 + 0.12 * force);
      CHECK(least > (force > 80 ? 60 : 62));
      note("%s, 30 picks a minute with %.0f N, waiting at %.0f mm: motor like %.2f N m all the time, heat at most %.0f %%, warning after %d min, first grip %.0f N, later at least %.0f N",
           name(link), static_cast<double>(force), static_cast<double>(wait), rms, most * 100, warnedAt, start, least);
      // and now it holds the part
      p.c().goTo(goal(wait, 100, 30));
      p.w.part = -1;
      waitStill(p);
      p.w.part = 40;
      p.c().goTo(goal(0, 100, force, 40));
      for (int i = 0; i < 1200; i++) { p.run(1000); CHECK(p.c().holding()); }
      CHECK(p.c().heatUsed() < 1.02f && p.padForce > 60);
      note("     then 20 minutes of holding: %.0f N, motor %.2f N m, heat %.0f %%", p.padForce, std::fabs(p.torque), static_cast<double>(p.c().heatUsed()) * 100);
    }
}

// The fingers arrive slowly at both ends, also when nobody asked for it: at full speed the plastic behind a stop could break. And homing,
// that does not know where the stops are, is slow all the way.
TEST(slowly_near_the_stops) {
  for (int link : {0, 1, 2}) {
    World w = worldOf(link);
    Plant p(w, {}, 1);
    p.run(400);
    CHECK(p.c().home(*(link == 2 ? &grip::IRIS : link ? &grip::LINK : &grip::RAIL)));
    double fastest = 0;
    while (p.c().state() == State::HOMING) {
      p.step();
      const bool open = (link == 1) ? p.angle() > p.g().nearOpen : p.opening() > 136;
      if ((open && p.rotorSpeed() > 0) || (p.opening() < 4 && p.rotorSpeed() < 0)) fastest = std::fmax(fastest, std::fabs(p.rotorSpeed()));
    }
    CHECK(p.c().state() == State::READY);
    CHECK(fastest < 1.35 * p.g().homeRate);
    double shut = 0, open = 0, push = 0;
    for (float to : {0.0f, 140.0f, 0.0f, 140.0f, 0.0f}) {
      p.c().goTo(goal(to, 125, 100, 0));
      for (int i = 0; i < 4000; i++) {
        p.step();
        if (p.opening() < p.g().nearClosed - 0.3 && p.fingerSpeed() < 0) shut = std::fmax(shut, std::fabs(p.angle() > 0 ? p.rotorSpeed() : 0));
        if (p.angle() > p.g().nearOpen + 0.01 && p.rotorSpeed() > 0) open = std::fmax(open, p.rotorSpeed());
        push = std::fmax(push, p.padForce);
      }
    }
    CHECK(shut < 1.15 * p.g().nearRate && open < 1.25 * p.g().nearRate);
    note("%s: closed end %.0f rpm, open end %.0f rpm, allowed %.0f. Homing %.0f rpm, allowed %.0f. At most %.0f N on the pads", name(link), shut * 30 / M_PI,
         open * 30 / M_PI, static_cast<double>(p.g().nearRate) * 30 / M_PI, fastest * 30 / M_PI, static_cast<double>(p.g().homeRate) * 30 / M_PI, push);
  }
}
