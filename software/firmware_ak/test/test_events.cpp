// Tries to make the gripper move, squeeze or let go when it should not: every kind of trouble in every state.
#include "rig.h"

namespace {

struct Seen { double force = 0, closing = 0, widest = -100; };
Seen watch(Rig& r, int ms, bool talk = true) {
  Seen s;
  for (int i = 0; i < ms; i++) {
    if (talk && i % 100 == 0) r.exchange(readFrame(2000, 4));
    r.step();
    s.force = std::max(s.force, r.m.padForce);
    s.closing = std::max(s.closing, -r.m.fingerSpeed());
    s.widest = std::max(s.widest, r.m.opening());
  }
  return s;
}

enum Phase { NEVER_ON, OFF, STARTING, HOME_SHUT, HOME_OPENS, HOME_STOP, HOME_CLOSES, HOME_BACK, CLOSES, OPENS, PRESSES, GRIPS, GRIPS_WIDE, STANDS, WIDE_OPEN, CLOSED, RELEASES, FAULT, TOOK_OVER, PHASES };
constexpr const char* PHASE[] = {"never on", "off", "starting", "homing, shuts", "homing, opens", "homing, open stop", "homing, closes", "homing, opens again", "closes", "opens", "presses", "grips", "grips a wide part", "stands", "fully open", "closed", "releases", "fault", "took a part over"};
enum Trouble { CAN_50, CAN_500, CAN_3000, MOTOR_RESTARTS, BOARD_RESTARTS, POWER_CUT, SUPPLY_DIP, ROBOT_SILENT, MOTOR_FAULT, LET_GO, RESTART, BRAKE_BROKEN, NOISE, DEAF, REPEAT, TROUBLES };
constexpr const char* TROUBLE[] = {"CAN gone 50 ms", "CAN gone 500 ms", "CAN gone 3 s", "motor restarts", "board restarts", "power cut", "supply dip", "robot silent", "motor fault", "0", "0, 256", "brake broken", "noise", "motor deaf", "same command again"};

bool holds(int phase) { return phase == PRESSES || phase == GRIPS || phase == GRIPS_WIDE || phase == TOOK_OVER; }
bool homes(int phase) { return phase >= HOME_SHUT && phase <= HOME_BACK; }

void bring(Rig& r, int link, int phase) {
  const uint16_t type = link + 1;
  if (phase == NEVER_ON) return r.run(100);
  if (homes(phase)) {
    r.run(100);
    CHECK_EQ(r.write(1200, {4663, type}), 0);
    const auto until = [&r](double low, double high) { for (int i = 0; i < 25000 && (r.m.opening() < low || r.m.opening() > high); i++) r.busy(1); };
    r.busy(200);
    if (phase >= HOME_OPENS) until(60, 200);
    if (phase >= HOME_STOP) { until(r.m.g().gearing.maxOpening() - 0.4, 200); r.busy(100); }
    if (phase >= HOME_CLOSES) until(-9, 90);
    if (phase >= HOME_BACK) { until(-9, r.m.g().meetAt + 0.5); until(40, 200); }
    CHECK_EQ(r.state(), 3);
    return;
  }
  CHECK(r.home(type));
  if (holds(phase)) r.put(phase == GRIPS_WIDE ? 130 : 60);
  switch (phase) {
    case OFF: r.write(1000, {0}); r.busy(300); break;
    case STARTING: r.write(1000, {0}); r.busy(100); r.write(1000, {256}); r.busy(30); break;
    case CLOSES:
      if (link == 2) { r.move(100, 100, 30); r.wait(); }               // it stands almost closed after its homing
      r.move(0, 40, 30);
      r.busy(500);
      break;
    case OPENS: case RELEASES:
      r.move(0, 100, 30);
      r.wait();
      if (phase == OPENS) r.move(140, 40, 30); else r.write(1000, {0x3100});
      r.busy(600);
      break;
    case PRESSES: r.move(0, 100, 60); for (int i = 0; i < 4000 && r.m.padForce < 20; i++) r.busy(1); break;
    case GRIPS: case GRIPS_WIDE: case TOOK_OVER:
      r.move(0, 100, 60);
      r.wait();
      if (phase != TOOK_OVER) break;
      r.write(1000, {0});
      r.busy(100);
      r.write(1000, {256});
      r.busy(500);
      break;
    case STANDS: r.move(100, 100, 30); r.wait(); break;
    case WIDE_OPEN: r.move(140, 100, 30); r.wait(); break;
    case CLOSED: r.move(0, 100, 30); r.wait(); break;
    case FAULT: r.m.motorFault = 2; r.busy(4); r.m.motorFault = 0; break;
    default: break;
  }
}

Seen happen(Rig& r, int trouble) {
  Seen s;
  switch (trouble) {
    case CAN_50: case CAN_500: case CAN_3000: r.m.canUp = false; s = watch(r, trouble == CAN_50 ? 50 : trouble == CAN_500 ? 500 : 3000); r.m.canUp = true; break;
    case MOTOR_RESTARTS: r.m.cutPower(); r.m.restorePower(); break;
    case BOARD_RESTARTS: r.reset(); r.m.sent = 0; break;
    case POWER_CUT: r.m.cutPower(); r.run(100); r.m.restorePower(); r.reset(); r.m.sent = 0; break;
    case SUPPLY_DIP: r.m.w.volts = 16; r.run(20); r.m.w.volts = 24; break;
    case ROBOT_SILENT: s = watch(r, 2000, false); break;
    case MOTOR_FAULT: r.m.motorFault = 2; r.run(4); r.m.motorFault = 0; break;
    case LET_GO: r.write(1000, {0}); break;
    case RESTART: r.write(1000, {0}); r.write(1000, {256}); break;
    case BRAKE_BROKEN:
      r.m.w.brakeBroken = true;
      s = watch(r, 500);
      CHECK(r.fault() == 12 && r.detail() == static_cast<int>(regs::Detail::BRAKE_ON) && r.bits(regs::SWITCH_OFF_24V));
      r.m.w.brakeBroken = false;
      break;
    case NOISE: for (int i = 0; i < 500; i++) r.brain->bus.receive(static_cast<uint8_t>(i * 37 + 9), 0); break;
    case DEAF: r.m.deaf = true; s = watch(r, 500); r.m.deaf = false; break;
    default: r.write(1000, r.read(1000, 3)); break;
  }
  return s;
}

}  // namespace

TEST(trouble_in_every_state_never_moves_or_squeezes) {
  for (int link : {0, 1, 2})
    for (int phase = 0; phase < PHASES; phase++)
      for (int trouble = 0; trouble < TROUBLES; trouble++) {
        Rig r(worldOf(link));
        bring(r, link, phase);
        const double at = r.m.opening();
        Seen s = happen(r, trouble);
        const Seen after = watch(r, 3000);
        s = {std::max(s.force, after.force), std::max(s.closing, after.closing), std::max(s.widest, after.widest)};
        // Without a motor that hears the board, the springs do what they want
        const bool limp = trouble == CAN_3000 || trouble == MOTOR_RESTARTS || trouble == BOARD_RESTARTS || trouble == POWER_CUT || trouble == DEAF;
        const bool opens = homes(phase) || phase == OPENS || phase == RELEASES, parked = link == 1 && phase == WIDE_OPEN;
        const double springs = link == 2 ? 5 : 20;                                             // N that they still hold a part with
        bool good = true;
        if (trouble == BOARD_RESTARTS || trouble == POWER_CUT) good = good && r.m.sent == 0;
        // A motor with a fault pushes nothing for some ms, and the springs give the fingers a start
        if (!limp) good = good && s.force < (holds(phase) ? 66 : 48) && s.closing < (trouble == MOTOR_FAULT ? 110 : 80);
        if (holds(phase)) good = good && r.m.padForce > springs;                                // the part is still there
        else if (!opens) good = good && s.widest < at + 3;
        if (parked) good = good && s.closing < 1 && r.m.opening() > 139.9;                     // whatever happens, it stays open
        // Activating again takes over what is there and starts nothing
        if (r.m.now > 0 && trouble != ROBOT_SILENT) {
          const double before = r.m.opening();
          r.write(1000, {0});
          r.write(1000, {256});
          const Seen again = watch(r, link == 2 ? 15000 : 9000);                               // its springs need 11 s from fully open
          good = good && again.closing < 50 && again.widest < before + (holds(phase) ? 3.5 : 2) && again.force < 66;
          good = good && (r.state() == 2 || r.detail() == static_cast<int>(regs::Detail::NOT_HOMED));
          if (holds(phase)) good = good && r.m.padForce > springs && r.bits(regs::HOLDING);
          if (parked) good = good && r.m.opening() > 139.9 && r.bits(regs::PARKED);
        }
        CHECK(good);
        if (!good) note("%s, %s, %s: %.0f N, closing %.0f mm/s, from %.1f to %.1f mm, now %.1f mm, state %d, fault %d, detail %d",
                        link == 2 ? "iris" : link ? "link" : "rail", PHASE[phase], TROUBLE[trouble], s.force, s.closing, at, s.widest, r.m.opening(), r.state(), r.fault(), r.detail());
      }
  note("%d cases for each gripper", PHASES * TROUBLES);
}

// The fingers turn around for a moment when the robot writes 0 and 256 while they open. That is not standing still.
TEST(activation_and_homing_wait_for_moving_fingers) {
  for (int link : {0, 1, 2})
    for (int wait = 0; wait < 100; wait += 7) {
      Rig r(worldOf(link));
      CHECK(r.home(link + 1));
      r.move(0, 100, 30);
      r.wait();
      r.move(140, 60, 30);
      r.busy(400);
      r.write(1000, {0});
      r.run(wait);
      r.write(1000, {256});
      CHECK(watch(r, 9000).closing < 40);      // 165 mm/s before this was fixed
      CHECK_EQ(r.state(), 2);
      CHECK(!r.bits(regs::HOLDING) && r.m.opening() < r.m.g().meetAt + 1);
      r.move(140, 100, 30);
      r.wait();
      r.write(1000, {0});
      r.busy(20 * wait);
      CHECK_EQ(r.write(1200, {4663, static_cast<uint16_t>(link + 1)}), 0);
      CHECK(watch(r, 2000).closing < 70);      // 243 mm/s before. Now 63 for some ms, until the brake has caught the fingers
    }
}

TEST(a_short_gap_on_the_can_bus_is_no_part) {
  for (int link : {0, 1, 2})
    for (int gap : {30, 100, 170}) {
      Rig r(worldOf(link));
      CHECK(r.home(link + 1));
      r.move(100, 100, 30);
      r.wait();
      r.move(0, 60, 40);
      r.busy(300);
      r.m.canUp = false;
      r.busy(gap);
      r.m.canUp = true;
      while (r.bits(regs::gGTO) && r.bits(regs::gOBJ) == 0) { r.busy(10); CHECK(r.m.now < 60000); if (r.m.now >= 60000) return; }
      CHECK_EQ(r.fault(), 0);
      CHECK_EQ(r.reason(), 4);                 // went on and closed on nothing
    }
}

// Two ways in which the motor could run away with its full 2.6 N m, although we never ask for that much.
TEST(motor_angle_that_does_not_fit_into_a_frame) {
  for (int link : {0, 1, 2})
    for (double zero : {-13.3, 8.7, 14.7, 30.7}) {             // turned by hand by some turns since power on. Plus = the way in which it opens
      const sim::World w = worldOf(link);
      Rig r(w, 1, zero * w.gripper->direction);
      CHECK(!r.home(link + 1));
      CHECK_EQ(r.detail(), static_cast<int>(regs::Detail::POSITION_RANGE));
      CHECK(watch(r, 1000).force < 48);
      CHECK_EQ(r.get(2014), 0);
    }
}

TEST(motor_that_loses_its_place_is_braked) {
  for (int link : {0, 1, 2})
    for (bool moving : {false, true})
      for (double jump : {-6.28, -1.0, -0.2, 0.2, 1.0, 6.28}) {
        Rig r(worldOf(link));
        CHECK(r.home(link + 1));
        r.move(140, 100, 30);
        r.wait();
        if (moving) { r.move(0, 60, 30); r.busy(300); }
        r.m.losePlace(jump);
        r.run(50);
        CHECK_EQ(r.fault(), 12);
        CHECK_EQ(r.detail(), static_cast<int>(regs::Detail::MOTOR_RESTARTED));
        CHECK_EQ(r.get(2003), 65535);
        const Seen s = watch(r, 9000);         // up to 1200 mm/s and 290 N when the board went silent instead
        CHECK(s.closing < 60 && s.force < 48);
      }
}

TEST(standing_fingers_that_are_pushed_away_do_not_jump_back) {
  for (int link : {0, 1, 2})
    for (double hand : {-50.0, 50.0}) {
      Rig r(worldOf(link));
      CHECK(r.home(link + 1));
      r.move(70, 100, 30);
      r.wait();
      r.m.hand = link < 2 ? hand : hand < 0 ? -25 : 40;
      for (int i = 0; i < 3000 && std::fabs(r.m.opening() - 70) < 30; i++) r.busy(1);
      const double at = r.m.opening();
      CHECK(std::fabs(at - 70) > 29);
      r.m.hand = 0;
      r.busy(2000);
      CHECK_NEAR(r.m.opening(), at, 6);
      CHECK_NEAR(r.opening(), r.m.opening(), 0.3);
    }
}

TEST(old_homing_is_not_kept_when_the_motor_comes_back_during_the_command) {
  Rig r;
  CHECK(r.home(1));
  r.write(1000, {0});
  r.m.canUp = false;
  r.run(300);
  struct Late : FakeBoard {                    // the motor is heard again exactly between the two halves of the command
    Rig* rig = nullptr;
    int at = 0, count = 0;
    void unlock() override { FakeBoard::unlock(); if (rig != nullptr && ++count == at) { Rig* q = rig; rig = nullptr; q->m.canUp = true; q->run(20); } }
  } late;
  late.flash = r.board.flash;
  Rig q;
  q.brain = std::make_unique<Brain>(late, 0.0f);
  q.run(100);
  q.write(1000, {0});
  q.m.canUp = false;
  q.run(300);
  late.rig = &q;
  late.at = 1;
  CHECK(q.app().byHand(1200, {4663, 1}) == regs::Reply::NOT_NOW);
  CHECK(late.flash.count("homing") == 1 && q.app().get(2014) == 1);
}
