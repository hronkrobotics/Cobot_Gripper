// Which way does the motor turn? motion.json knows how the hand opens, as you look at the face of the motor. Which way the angle of a real
// motor counts the board learns once, with the command "direction". Everything is simulated, nothing was measured.
#include "rig.h"
using namespace grip;
using sim::Plant;
using sim::World;

namespace {
constexpr double DEG = M_PI / 180;
constexpr const char* HAND[] = {"rail", "link", "iris"};
int number(Detail x) { return static_cast<int>(x); }

// A new board on a hand without springs, half open, so that somebody can turn the motor both ways. The motor is heard already.
Rig newBoard(int hand, int clockwise) {
  World w = worldOf(hand);
  w.springScale = 0;
  w.clockwise = clockwise;
  Rig r(w, 70);
  r.forgetAll();
  r.run(100);
  return r;
}
void turn(Rig& r, double degrees, int ms = 400) {        // somebody turns the face of the motor, clockwise = plus
  for (int i = 0; i < ms; i++) { r.m.turnFace(degrees * DEG / ms); r.step(); }
}
bool knows(Rig& r) { return r.app().look().clockwise != 0; }
bool lines(Rig& r, const char* a, const char* b = "") { const bool both = r.screen().shows(a) && r.screen().shows(b); r.screen().lines.clear(); return both; }
}  // namespace

TEST(a_new_board_moves_nothing_before_it_knows_the_direction) {
  for (int hand : {0, 1, 2}) {
    Rig r = newBoard(hand, 1);
    for (const char* command : {"home ", "trial "}) {
      r.type((std::string(command) + HAND[hand]).c_str());
      CHECK(lines(r, "error: the board does not know yet which way its motor turns. Type direction first"));
      r.run(200);
      CHECK(r.state() == 0 && r.fault() == 0);
    }
    r.type("status");
    CHECK(lines(r, "direction", "not known yet, type direction"));
    // A robot gets a fault with the reason, and no command reaches the motor
    CHECK_EQ(r.write(1200, {4663, static_cast<uint16_t>(hand + 1)}), 0);
    r.run(200);
    CHECK(r.fault() == 13 && r.detail() == number(Detail::NO_DIRECTION));
    r.write(1000, {0});
    r.write(1000, {256});
    CHECK(r.fault() == 13 && r.detail() == number(Detail::NO_DIRECTION));
    r.write(1000, {0});
    CHECK_EQ(r.m.sent, 0u);
  }
}

TEST(the_board_learns_the_direction_and_each_hand_homes_and_grips) {
  for (int hand : {0, 1, 2}) {
    double force[2] = {0, 0}, at[2] = {0, 0};
    for (int clockwise : {1, -1}) {
      Rig r = newBoard(hand, clockwise);
      r.type("direction");
      CHECK(lines(r, "Turn the metal disc of the motor CLOCKWISE by hand, about a quarter turn, as you look at its face"));
      r.run(2000);
      turn(r, 90);
      r.run(500);
      CHECK(!knows(r));                                    // it may go on turning
      r.run(200);
      CHECK_EQ(r.app().look().clockwise, clockwise);
      CHECK(lines(r, "ok, stored: clockwise, the angle of this motor ", clockwise > 0 ? "grows" : "falls"));
      CHECK_EQ(r.m.sent, 0u);
      r.reset();                                           // it stays in the flash
      r.run(100);
      CHECK_EQ(r.app().look().clockwise, clockwise);
      r.type("status");
      CHECK(lines(r, "direction", clockwise > 0 ? "clockwise, the angle of the motor grows" : "clockwise, the angle of the motor falls"));
      r.m.w.springScale = 1;
      CHECK(r.home(hand + 1));
      CHECK_EQ(r.move(70, 50, 20), 0);
      r.wait();
      r.m.w.part = 40;
      CHECK_EQ(r.move(0, 50, 20), 0);
      r.wait();
      CHECK(r.bits(regs::HOLDING) == 1 && r.reason() == 2);
      force[clockwise < 0] = r.m.padForce;
      at[clockwise < 0] = r.opening();
      CHECK_NEAR(r.m.padForce, 20, 2);
      CHECK_NEAR(r.opening(), r.m.opening(), 0.3);
      const double amps = static_cast<int16_t>(r.get(regs::MOTOR_CURRENT.address)) * 0.01;
      CHECK_NEAR(amps * r.m.w.motor.torquePerAmp, r.m.torque, 0.05);                         // opening is plus, whatever the motor itself says
    }
    note("%s: 20 N on a part of 40 mm, %.1f N at %.1f mm if the angle grows clockwise, %.1f N at %.1f mm if it falls", HAND[hand], force[0], at[0], force[1], at[1]);
    CHECK_NEAR(force[0], force[1], 1.0);
  }
}

TEST(a_bad_turn_teaches_nothing) {
  struct Try { const char* name; std::vector<double> turns; const char* answer; };
  const Try TRIES[] = {
      {"nothing", {}, "error: the disc did not turn. Nothing was stored. Type direction to try again"},
      {"a little", {20}, "error: the disc turned only 20 deg. Nothing was stored. Type direction, then turn it about 90 deg"},
      {"there and back", {90, -90}, "error: the disc turned both ways"},
      {"first the other way", {-30, 90}, "error: the disc turned both ways"},
      {"too far and back", {100, -30}, "error: the disc turned both ways"},
      {"small and back", {30, -30}, "error: the disc turned both ways"},
      {"many times", {50, -50, 50, -50, 50}, "error: the disc turned both ways"},
  };
  for (int hand : {0, 1, 2})
    for (const Try& t : TRIES) {
      Rig r = newBoard(hand, 1);
      r.type("direction");
      for (double angle : t.turns) turn(r, angle);
      r.run(t.turns.empty() ? 31000 : 4000);
      const bool said = r.screen().shows(t.answer);
      CHECK(said && !knows(r) && r.board.flash.count("direction") == 0);
      if (!said) note("%s, %s: %s", HAND[hand], t.name, r.screen().lines.empty() ? "no answer" : r.screen().lines.back().c_str());
      r.type("direction");                                 // the next try works
      turn(r, 60);
      r.run(1000);
      CHECK(knows(r));
    }
}

TEST(a_good_turn_may_be_slow_or_in_steps) {
  const auto learned = [](const std::vector<double>& turns, int ms, int pause, bool fine = true) {
    Rig r = newBoard(0, 1);
    r.m.w.fine = fine;
    r.type("direction");
    for (double angle : turns) { turn(r, angle, ms); r.run(pause); }
    r.run(1000);
    return r.app().look().clockwise;
  };
  CHECK_EQ(learned({90}, 100, 0), 1);
  CHECK_EQ(learned({50}, 10000, 0), 1);
  CHECK_EQ(learned({30, 30, 30}, 300, 1500), 1);           // three times with a new grip
  CHECK_EQ(learned({100, -10}, 300, 0), 1);                // the disc springs back a little
  CHECK_EQ(learned({-90}, 300, 0), -1);                    // turned the wrong way round: nobody can see that here, the homing finds it
  CHECK_EQ(learned({90}, 300, 0, false), 1);               // 0.1 deg is enough, before motor setup
}

// A new board or a new motor in a finished hand: nobody can reach the disc. A block holds the fingers open, somebody pulls it out, and the
// springs turn the motor. It only brakes, so that the fingers do not snap shut: without that they would come with 280 to 430 mm/s.
TEST(the_springs_of_a_finished_hand_teach_the_direction) {
  for (int hand : {0, 1, 2}) {
    double fast = 0, slow = 0;
    for (int clockwise : {1, -1})
      for (double block : {50.0, 80.0})
        for (double springs : {0.85, 1.0, 1.15}) {
          World w = worldOf(hand);
          w.part = block;
          w.clockwise = clockwise;
          w.springScale = springs;
          Rig r(w, block + 0.5);
          r.forgetAll();
          r.run(100);
          r.type((std::string("direction ") + HAND[hand]).c_str());
          CHECK(lines(r, "Pull the block out by its far end and keep your hands away. The springs close the fingers slowly. You have 30 s"));
          r.run(1500);
          CHECK(!knows(r) && r.m.opening() > block - 8);   // the block still holds it, and the fingers bend around it
          r.m.w.part = -1;
          int ms = 0;
          bool brakes = r.m.sent > 0;
          for (; ms < 25000 && !knows(r); ms++) {
            r.step();
            fast = std::fmax(fast, std::fabs(r.m.fingerSpeed()));
            const ak::Mit& c = r.m.last();                 // a pure brake: no torque, no place, no speed to go to
            brakes = brakes && c.kp == 0 && std::fabs(c.torque) < 0.02 && std::fabs(c.speed) < 0.02;
          }
          slow = std::fmax(slow, ms / 1000.0);
          CHECK(brakes);
          CHECK_EQ(r.app().look().clockwise, clockwise);
          CHECK(r.m.opening() < w.gripper->meetAt + 1 && r.state() == 0 && r.fault() == 0);
          CHECK(lines(r, "ok, stored: clockwise, the angle of this motor ", clockwise > 0 ? "grows" : "falls"));
          r.m.w.springScale = 1;
          if (springs == 1.0) CHECK(r.home(hand + 1));
        }
    CHECK(fast < 130);
    note("%s: answer after at most %.1f s, a finger comes with at most %.0f mm/s", HAND[hand], slow, fast);
  }
}

TEST(a_finished_hand_says_what_is_missing) {
  for (int hand : {0, 1, 2}) {
    const std::string command = std::string("direction ") + HAND[hand];
    const auto board = [hand](double block) {
      World w = worldOf(hand);
      w.part = block;
      Rig r(w, std::fmax(block + 0.5, w.gripper->meetAt));
      r.forgetAll();
      r.run(100);
      return r;
    };
    Rig closed = board(-1);                                // no block: nothing moves
    closed.type(command.c_str());
    closed.run(31000);
    CHECK(!knows(closed) && closed.screen().shows("error: the fingers did not move. Nothing was stored. Put a block of 50 to 80 mm between them, then type it again"));
    Rig thin = board(10);
    thin.type(command.c_str());
    thin.run(500);
    thin.m.w.part = -1;
    thin.run(8000);
    CHECK(!knows(thin) && thin.screen().shows("error: the motor turned only ") && thin.screen().shows("Take a block of 50 to 80 mm, then type it again"));
    Rig other = board(80);
    other.type("direction hand");
    CHECK(other.screen().shows("error: direction alone, or for a finished hand direction rail, direction link or direction iris"));
    other.run(200);
    CHECK_EQ(other.m.sent, 0u);
  }
  Rig r(worldOf(1), 1);
  CHECK(r.home(2));
  r.type("direction link");                                // it is on
  CHECK(lines(r, "error: type off first"));
  r.run(200);
  CHECK(r.state() == 2);
}

TEST(the_command_direction_ends_when_something_comes_in_between) {
  for (int what = 0; what < 5; what++) {
    Rig r = newBoard(0, 1);
    if (what == 0) {                                       // no motor at all
      r.m.canUp = false;
      r.run(500);
      r.type("direction");
      CHECK(lines(r, "error: nothing from the motor. Check its plug"));
    } else {
      r.type("direction");
      turn(r, 20);
      if (what == 1) { r.m.canUp = false; r.run(500); CHECK(lines(r, "error: nothing from the motor. Check its plug")); }
      if (what == 2) { r.type("version"); CHECK(lines(r, "direction: canceled, nothing was stored", "firmware")); }
      if (what == 3) { for (uint8_t b : readFrame(2000, 2)) r.brain->console.receive(b); r.screen().lines.clear(); }      // a program talks Modbus on this port
      if (what == 4) { r.write(1200, {4663, 1}); r.run(50); CHECK(lines(r, "error: somebody has switched the hand on. Nothing was stored")); }
    }
    r.m.canUp = true;
    turn(r, 90);
    r.run(4000);
    CHECK(!knows(r) && r.board.flash.count("direction") == 0);
    if (what == 3) CHECK(r.screen().lines.empty());
  }
  Rig r(worldOf(0), 1);
  CHECK(r.home(1));
  r.type("direction");                                     // it is on
  CHECK(lines(r, "error: type off first"));
}

TEST(another_direction_erases_the_homing) {
  for (int hand : {0, 1, 2}) {
    Rig r(worldOf(hand), 1);
    CHECK(r.home(hand + 1));
    CHECK_EQ(r.move(70, 50, 30), 0);
    r.wait();
    r.m.w.springScale = 0;                                 // it stays at 70 mm, so that the motor can be turned both ways
    r.type("off");
    r.screen().lines.clear();
    r.type("direction");
    turn(r, 90);
    r.run(1000);
    CHECK(lines(r, "ok, the same as before: clockwise, the angle of this motor grows"));
    CHECK(r.board.flash.count("homing") == 1 && r.get(2014) == hand + 1);
    r.type("direction");
    turn(r, -90);                                          // the other way round
    r.run(1000);
    CHECK_EQ(r.app().look().clockwise, -1);
    CHECK(lines(r, "ok, stored: clockwise, the angle of this motor falls", "It was the other way round before, so the old homing is gone. Home the hand again"));
    r.type("direction");                                   // now there is no homing that could be lost
    turn(r, 90);
    r.run(1000);
    CHECK(lines(r, "ok, stored: clockwise, the angle of this motor grows", "It was the other way round before. Do it once more, to be sure"));
    r.type("direction");
    turn(r, -90);
    r.run(1000);
    for (int again : {0, 1}) {
      if (again) { r.reset(); r.run(100); }                // after power off, too
      CHECK(r.board.flash.count("homing") == 0 && r.get(2014) == 0 && r.get(2003) == 65535);
      r.type("on");
      r.run(100);
      CHECK(r.fault() == 13 && r.detail() == number(Detail::NOT_HOMED));
      r.type("off");
    }
  }
}

TEST(the_direction_in_the_flash_is_checked) {
  Rig r(worldOf(1), 1);
  CHECK(r.home(2));
  const auto good = r.board.flash;
  CHECK_EQ(good.count("direction"), 1u);
  for (size_t bit = 0; bit < good.at("direction").size() * 8; bit++) {
    r.board.flash = good;
    r.board.flash["direction"][bit / 8] ^= static_cast<uint8_t>(1 << (bit % 8));
    r.reset();
    CHECK(!knows(r) && r.get(2014) == 0);                  // without the direction the homing is worth nothing
  }
  // An old homing together with the other direction: the power went away in the middle of something
  Rig q(worldOf(1), 70);
  q.forgetAll();
  CHECK(q.app().learnDirection(-1) == regs::Reply::OK);
  q.board.flash["homing"] = good.at("homing");
  q.reset();
  CHECK(q.app().look().clockwise == -1 && q.get(2014) == 0);
  // A flash that refuses
  Rig b(worldOf(0), 70);
  b.forgetAll();
  b.m.w.springScale = 0;
  b.run(100);
  b.board.broken = true;
  b.type("direction");
  turn(b, 90);
  b.run(1000);
  CHECK(b.screen().shows("error: the flash of the board did not take it. Type direction again") && !knows(b));
}

// The direction was learned the wrong way round, or opens_clockwise in the motion file is wrong. With all springs in, the homing must find
// that, from every place, and it must not press or slam anything.
TEST(homing_with_the_wrong_direction_stops_gently) {
  for (int hand : {0, 1, 2}) {
    double press = 0, late = 0, slam = 0, over = -9;
    for (bool file : {false, true})
      for (double from : {0.0, 30.0, 70.0, 110.0, 141.0})
        for (double springs : {0.8, 1.0, 1.2})
          for (double friction : {1.0, 1.5}) {
            World w = worldOf(hand);
            w.mirrored = file;
            w.rotorFriction *= friction;
            w.jawDrag *= friction;
            w.springScale = 0;                             // somebody holds it there until the motor does something
            Plant p(w, {}, std::fmax(from, w.gripper->meetAt));
            if (!file) p.c().setClockwise(-1);
            p.run(100);
            CHECK(p.c().home());
            p.run(20);
            p.w.springScale = springs;
            int ms = 0;
            for (; ms < 30000 && p.c().state() == State::HOMING; ms++) { p.step(); press = std::fmax(press, -p.torque); slam = std::fmax(slam, std::fabs(p.fingerSpeed())); }
            const Detail why = p.c().detail();
            CHECK(p.c().state() == State::FAULT && !p.c().calibration().valid);
            CHECK(why == Detail::WRONG_WAY || why == Detail::WRONG_TYPE);
            late = std::fmax(late, ms / 1000.0);
            // Then the springs close it against the brake. Weak springs and stiff gears take their time
            for (int i = 0; i < 60000 && p.opening() > w.gripper->meetAt + 1; i++) { p.step(); slam = std::fmax(slam, std::fabs(p.fingerSpeed())); }
            CHECK(p.opening() < w.gripper->meetAt + 1);
            over = std::fmax(over, p.overLimit);
            if (why != Detail::WRONG_WAY) note("%s from %.0f mm, springs %.1f, friction %.1f: detail %d after %.1f s", HAND[hand], from, springs, friction, number(why), ms / 1000.0);
          }
    CHECK(press < worldOf(hand).gripper->limits[0].close + 0.05 && late < 4 && slam < 250);
    note("%s: found after at most %.1f s, the motor presses the closed hand with at most %.2f N m, %.2f N m from the limit, fingers at most %.0f mm/s", HAND[hand], late, press, over, slam);
  }
}
