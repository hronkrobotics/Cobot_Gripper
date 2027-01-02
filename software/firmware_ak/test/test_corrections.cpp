// The unit of the torque field, the position range near angle 0, and a part so thin that the drive stands on its closed stop.
#include <cstring>

#include "rig.h"

using sim::World;

TEST(torque_field_can_be_an_ampere) {
  ak::Motor amp = ak::AK45_10;
  amp.fieldPerNm = 1.0f / amp.torquePerAmp;
  for (float torque : {-2.4f, -0.3f, 0.0f, 0.3f, 2.4f}) {
    ak::Mit c, a;
    c.position = a.position = 1.0f;
    c.torque = torque, c.kp = 20, c.kd = 0.5f;
    a.torque = torque / amp.torquePerAmp, a.kp = 20 / amp.torquePerAmp, a.kd = 0.5f / amp.torquePerAmp;
    ak::Mit x, y;
    CHECK(ak::decodeMit(ak::AK45_10, ak::encodeMit(amp, 1, c), x) && ak::decodeMit(ak::AK45_10, ak::encodeMit(ak::AK45_10, 1, a), y));
    CHECK_NEAR(x.torque, y.torque, 0.005);
    CHECK_NEAR(x.kp, y.kp, 0.13);
    CHECK_NEAR(x.kd, y.kd, 0.0013);
    CHECK_NEAR(x.position, 1.0, 0.0005);
  }
}

TEST(homing_works_at_every_motor_angle_in_both_directions) {
  struct Case { const char* name; World w; const grip::Gripper& g; double open; } cases[] = {
      {"rail", worldOf(false), grip::RAIL, 135}, {"link", worldOf(true), grip::LINK, 141}, {"iris", sim::irisWorld(), grip::IRIS, 145}};
  for (auto& c : cases)
    for (float direction : {1.0f, -1.0f})
      for (double range : {1.0, 12.5 / 12.56}) {
        static grip::Gripper hand = c.g;
        hand = c.g;
        hand.direction = direction;
        int refused = 0;
        for (double zero = 0.0; zero < 2 * M_PI; zero += 0.1) {
          World w = c.w;
          w.gripper = &hand;
          w.steps = 20;
          w.positionScale = range;
          sim::Plant p(w, {}, c.open, zero);
          p.restorePower();
          p.run(300);
          CHECK(p.c().home(hand));
          for (int ms = 0; ms < 26000 && p.c().state() == grip::State::HOMING; ms++) p.step();
          refused += p.c().state() != grip::State::READY;
        }
        CHECK_EQ(refused, 0);
        if (refused) note("%s, direction %+.0f, range %.2f rad: %d of 63 refused", c.name, direction, range * 12.56, refused);
      }
}

TEST(a_thin_part_says_that_it_gets_less_force) {
  for (bool link : {false, true}) {
    Rig r(worldOf(link));
    CHECK(r.home(link ? 2 : 1));
    for (double part : {3.0, 30.0}) {
      CHECK_EQ(r.move(60, 60, 30), 0);
      r.wait();
      r.m.w.part = part;
      CHECK_EQ(r.move(0, 60, 60), 0);
      r.wait();
      r.run(1000);
      const bool less = r.m.padForce < 60 - 5;
      note("%s, %.0f mm: 60 N asked, real %.1f, shown %.1f, LIMITED %d", link ? "link" : "rail", part, r.m.padForce, r.get(2004) * 0.1, static_cast<int>(r.bits(regs::LIMITED)));
      CHECK(!less || r.bits(regs::LIMITED));
      if (part > 20) CHECK_EQ(r.bits(regs::LIMITED), 0u);
      CHECK_EQ(r.move(60, 60, 30), 0);
      r.wait();
      r.m.w.part = -1;
    }
  }
}

TEST(status_shows_the_position_range) {
  for (double range : {1.0, 12.5 / 12.56}) {
    World w;
    w.positionScale = range;
    Rig r(w, 60, 3.0);
    CHECK(r.home(1));
    r.type("status");
    CHECK(r.screen().shows(range == 1.0 ? "position range 12.56 rad" : "position range 12.50 rad"));
  }
}
