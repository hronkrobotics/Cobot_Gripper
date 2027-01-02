// Gearing tables and the supply limit.
#include "check.h"
#include "grippers.h"
#include "plant.h"

using namespace grip;

// Against every row of the motion files, which hold five times more places than the firmware.
TEST(gearing_tables_against_the_drawing) {
  for (const Gripper* p : {&RAIL, &LINK}) {
    const sim::Real real(p->name);
    const Gearing& g = p->gearing;
    CHECK(g.good());
    double worst = 0, worstArm = 0, worstSpring = 0;
    for (int i = 0; i < real.m.count; i++) {
      const sim::RealRow& r = real.m.rows[i];
      const Gearing::Point at = g.at(static_cast<float>(r.angle));
      worst = std::fmax(worst, std::fabs(static_cast<double>(at.opening) - r.opening));
      worstArm = std::fmax(worstArm, std::fabs(static_cast<double>(at.slope) - r.slope));
      worstSpring = std::fmax(worstSpring, std::fabs(static_cast<double>(at.spring) - r.spring));
    }
    CHECK(worst < 0.02 && worstArm < 0.5 && worstSpring < 0.3);
    note("%s: %d rows for %d of the drawing, wrong by at most %.4f mm, %.2f mm/rad, %.2f N", p->name, g.count(), real.m.count, worst, worstArm, worstSpring);
  }
}

TEST(gearing_of_the_rail_gripper) {
  const Gearing& g = RAIL.gearing;
  CHECK_NEAR(g.opening(1.0f), 24.0, 1e-3);                    // the pinion: 24 teeth, module 1, two racks
  CHECK_NEAR(g.angle(70.0f), 70.0 / 24, 1e-4);
  CHECK_NEAR(g.torque(g.force(1.0f, 2.0f), 2.0f), 1.0, 1e-4);
}

TEST(gearing_at_the_flat_end_of_the_cam) {
  const Gearing& g = LINK.gearing;
  CHECK_NEAR(g.slope(g.maxAngle()), 0.0, 0.05);
  CHECK_NEAR(g.opening(LINK.parkAt), 140.0, 0.01);            // the parking place lies past the table
  CHECK_NEAR(g.opening(LINK.stopOpen), 140.0, 0.05);
  CHECK(g.angle(140.0f) <= g.maxAngle() && g.angle(200.0f) <= g.maxAngle());                 // never a wild angle from a flat curve
  for (float w = 134.0f; w < 139.9f; w += 0.1f) CHECK_NEAR(g.opening(g.angle(w)), w, 0.01);
}

TEST(gearing_there_and_back) {
  for (const Gripper* p : {&RAIL, &LINK})
    for (float w = -3.0f; w <= 139.9f; w += 0.37f) CHECK_NEAR(p->gearing.opening(p->gearing.angle(w)), w, 0.002);
}

TEST(gearing_refuses_bad_tables) {
  static constexpr Row tooFar[] = {{0, 0, 20, 30}, {7, 140, 20, 30}}, backwards[] = {{0, 0, 20, 30}, {1, 40, 20, 30}, {2, 30, 20, 30}},
                       wild[] = {{0, 0, 200, 30}, {1, 10, 200, 30}}, pushes[] = {{0, 0, 20, -5}, {1, 20, 20, 30}};
  CHECK(!Gearing(tooFar, 2, 0.9f, 2).good());                    // more than one turn: the angle is not known after power on
  CHECK(!Gearing(backwards, 3, 0.9f, 2).good());
  CHECK(!Gearing(wild, 2, 0.9f, 2).good());                      // the curve would run backwards between the rows
  CHECK(!Gearing(pushes, 2, 0.9f, 2).good());
  CHECK(!Gearing(RAIL_ROWS, 1, 0.9f, 2).good());
}

TEST(supply_torque_limit_matches_the_power) {
  Supply s;
  s.setup(SupplyLimits{24.0f, 2.0f}, 2.18f);                  // the 2 A of UR
  for (float speed : {0.0f, 3.0f, 10.0f}) {
    const float t = s.torqueLimit(speed);
    CHECK_NEAR((2.18f * t * t + t * speed + 3.0f) / 24.0f, 2.0 * 0.96, 0.001);
  }
  CHECK_NEAR(s.torqueLimit(0.0f), 4.45, 0.05);
}

TEST(supply_average_and_peak) {
  Supply s;
  s.setup(SupplyLimits{24.0f, 2.0f}, 2.18f);                  // the 2 A of UR
  double sum = 0, worst = 0, window[1000] = {}, inWindow = 0;
  for (int i = 0; i < 60000; i++) {                           // always takes all it may
    s.step(s.torqueLimit(0.0f), 0.0f, 0.001f);
    sum += s.amps();
    inWindow += s.amps() - window[i % 1000];
    window[i % 1000] = s.amps();
    worst = std::fmax(worst, inWindow / 1000);
    CHECK(s.amps() <= 2.0f);
  }
  CHECK(sum / 60000 < 0.61);
  CHECK(worst < 1.5);
  CHECK_NEAR(s.torqueLimit(0.0f), 2.23, 0.04);                // what is left for ever, with 3 W for the electronics
  note("greedy for a minute: %.2f A on average, busiest second %.2f A, then %.2f N m for ever", sum / 60000, worst, static_cast<double>(s.torqueLimit(0.0f)));
  for (int i = 0; i < 5000; i++) s.step(0.0f, 0.0f, 0.001f);
  CHECK_NEAR(s.allowedAmps(), 1.92, 0.001);                   // rested
}
