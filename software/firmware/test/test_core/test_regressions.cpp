// One test for each defect that a review of the firmware found. Every one of them failed before the fix.
#include <random>

#include "geometry.h"
#include "rig.h"

using namespace cg;

static double pick(std::mt19937& rng, double lo, double hi) { return std::uniform_real_distribution<double>(lo, hi)(rng); }

// Motor, screw and encoder anywhere between good and bad.
static SimConfig anyGripper(std::mt19937& rng) {
  SimConfig c;
  c.microsteps = rng() % 2 ? 16 : 32;
  c.motorReversed = rng() % 2;
  c.start = pick(rng, 0.0, 140.0);
  c.ecc1 = pick(rng, 0.0, 1.5);
  c.ecc1Phase = pick(rng, 0.0, 6.28);
  c.ecc2 = pick(rng, 0.0, 0.5);
  c.ecc2Phase = pick(rng, 0.0, 6.28);
  c.noise = pick(rng, 0.4, 1.0);
  c.readDelay = pick(rng, 0.0002, 0.0006);
  c.drag = pick(rng, 0.008, 0.025);
  c.dragRipple = pick(rng, 0.0, 0.006);
  c.detent = pick(rng, 0.004, 0.025);
  c.stepRipple = pick(rng, 0.0, 0.10);
  c.stiction = pick(rng, 1.0, 1.4);
  c.weight = pick(rng, 0.0, 6.0);
  c.encoderOffset = pick(rng, 0.0, 4096.0);
  return c;
}

static void start(Rig& r) {
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
}

static void grip(Rig& r, double width, double stiffness, int speed, int force) {
  start(r);
  r.sim.c.objectWidth = width;
  r.sim.c.objectStiffness = stiffness;
  r.moveTo(255, speed, force);
  CHECK_EQ(r.status().contact, 2);
}

// A robot program that sends its command again and again.
static void repeat(Rig& r, int position, int speed, int ms) {
  for (int t = 0; t < ms; t += 10) {
    r.go(position, speed);
    r.ms(10);
  }
}

// ---- motion that nobody asked for ----

// After a power cut the robot program goes on. Whatever it writes first, the fingers must not open by themselves.
TEST(power_cut_and_partial_writes) {
  const Bytes go = withCrc(hex("09 06 03 E8 09 00"));
  for (const char* first : {"09 06 03 E9 00 FF", "09 06 03 EA FF FF", "09 10 03 E9 00 02 04 00 FF FF FF", "09 10 03 EB 00 01 02 00 00"}) {
    Rig r;
    grip(r, 50.0, 1000.0, 128, 200);
    r.ms(1000);
    r.boot();
    r.ms(20);
    r.everEnabled = false;
    const double before = r.sim.opening();
    for (int i = 0; i < 100; i++) {
      r.ask(withCrc(hex(first)));
      r.ask(go);
      r.ms(10);
    }
    CHECK(!r.everEnabled);
    CHECK_NEAR(r.sim.opening(), before, 0.01);
    CHECK_EQ(r.status().fault, 7);
  }
}

// Somebody stops the gripper by hand while a robot program repeats its command.
TEST(stop_by_hand_against_a_repeating_master) {
  enum { HOLDING, HOMING, MOVING };
  for (const char* word : {"stop", "off"})
    for (int when : {HOLDING, HOMING, MOVING}) {
      Rig r;
      if (when == HOLDING) grip(r, 50.0, 1000.0, 0, 255);
      else start(r);
      if (when == HOMING) r.write(0);
      repeat(r, 230, 0, 700);
      r.type(word);
      r.ms(100);
      const double at = r.sim.opening();
      repeat(r, 230, 0, 1500);
      CHECK_NEAR(r.sim.opening(), at, 0.05);
      CHECK(!r.enabled);
      const bool off = word[0] == 'o' || when == HOMING;
      CHECK_EQ(r.status().fault, off ? 7 : 0);
      if (when != MOVING) continue;
      r.go(200, 0);                                 // another command counts, but after "off" only an activation does
      r.ms(500);
      CHECK_EQ(r.sim.opening() < at - 3.0, !off);
      if (off) continue;
      r.type("stop");
      r.ms(700);
      r.go(200, 0);                                 // so does the same one, if the master did not send it all the time
      r.ms(300);
      CHECK(r.enabled);
    }
}

// The gripper watches the port that the last command came from. Somebody who only reads on the other port does not
// keep it running.
TEST(each_port_has_its_own_watchdog) {
  for (bool usb : {false, true}) {
    Rig r;
    start(r);
    r.polling = false;
    const auto send = [&r](bool toUsb, const Bytes& request) {
      if (!toUsb) return (void)r.ask(request);
      for (uint8_t b : request) r.fw->console.receive(b);
    };
    send(usb, withCrc(hex("09 10 03 E8 00 03 06 09 00 00 E6 00 FF")));           // close, takes 14 s
    for (int t = 0; t < 2000; t += 100) {
      send(!usb, hex("09 03 07 D0 00 03 04 0E"));
      r.ms(100);
    }
    CHECK(!r.enabled);
    CHECK(r.sim.opening() > 120.0);
    CHECK_EQ(r.status().fault, 9);
  }
}

// ---- grips ----

// Fingers that closed on nothing press on each other. A gentle opening move must still come loose.
TEST(opens_after_closing_on_nothing) {
  std::mt19937 rng(5);
  for (int i = 0; i < 8; i++) {
    Rig r(anyGripper(rng), rng());
    start(r);
    r.moveTo(255, 255, 0);
    CHECK_EQ(r.status().contact, 3);
    r.ms(static_cast<int>(rng() % 1000));
    r.moveTo(0, 255, 0);
    CHECK_EQ(r.status().contact, 3);
    CHECK_NEAR(r.sim.opening(), 140.0, 0.4);
  }
}

// The target lies just inside a part, so the fingers arrive while they press on it. The screw holds this load, the
// lead no longer shows it. A gentle move back must still come loose.
TEST(lets_go_after_a_target_inside_a_part) {
  std::mt19937 rng(8);
  int pressed = 0;
  for (int i = 0; i < 24; i++) {
    const bool inside = i % 2;
    const double surface = pick(rng, 30.0, 110.0), deeper = pick(rng, 0.4, 1.0);
    const int away = inside ? 226 : 0;
    Rig r(anyGripper(rng), rng());
    start(r);
    r.moveTo(away);
    (inside ? r.sim.c.ringWidth : r.sim.c.objectWidth) = surface;
    r.sim.c.objectStiffness = 1000.0;
    const double goal = inside ? surface + deeper : surface - deeper;
    r.moveTo(static_cast<int>(lround(230.0 - goal * 227.0 / 140.0)), 60, 255);
    r.ms(i % 4 < 2 ? 50 : 700);
    if (r.status().contact == 3 && r.sim.padForce() > 8.0) pressed++;
    r.moveTo(away, 128, 0);
    CHECK_EQ(r.status().contact, 3);
    CHECK_EQ(r.status().fault, 0);
    CHECK_NEAR(r.sim.opening(), inside ? 2.5 : 140.0, 0.5);
  }
  CHECK(pressed >= 5);
}

// Open a little and close again at once.
TEST(grips_again_at_once) {
  struct Case {
    bool inside;
    double stiffness;
    int speed, force;
  };
  for (const Case& c : {Case{false, 1000.0, 255, 0}, Case{false, 5.0, 0, 128}, Case{true, 1000.0, 255, 0}}) {
    Rig r(SimConfig(), 9);
    r.ms(20);
    CHECK(r.activate());
    const int away = c.inside ? 230 : 0, onto = 230 - away;
    r.moveTo(away);
    (c.inside ? r.sim.c.ringWidth : r.sim.c.objectWidth) = c.inside ? 60.0 : 50.0;
    r.sim.c.objectStiffness = c.stiffness;
    r.moveTo(onto, c.speed, c.force);
    const double usual = r.sim.padForce();
    for (int ms : {10, 13, 16, 19, 22, 49, 55, 61, 67}) {
      r.moveTo(onto, c.speed, c.force);
      r.ms(10);
      r.go(away, c.speed, c.force);
      r.ms(ms);
      r.moveTo(onto, c.speed, c.force);
      const Status s = r.status();
      if (s.contact != (c.inside ? 1 : 2) || s.fault != 0 || r.sim.padForce() > usual + 5.0)
        failed(__FILE__, __LINE__, "after " + std::to_string(ms) + " ms: contact " + std::to_string(s.contact) + " fault " +
                                       std::to_string(s.fault) + " force " + std::to_string(r.sim.padForce()));
      r.moveTo(away);
    }
  }
}

// Some robot programs send a new target every few ms instead of one for the whole way.
TEST(targets_in_a_stream) {
  for (double stiffness : {1000.0, 5.0}) {
    Rig r;
    start(r);
    r.sim.c.objectWidth = 50.0;
    r.sim.c.objectStiffness = stiffness;
    int seen = 0;
    for (int t = 0; t < 3000; t += 20) {            // the last target comes after 3 s, the part after 1.9 s
      r.go(3 + t * 227 / 3000, 255, 0);
      r.ms(20);
      if (seen == 0 && r.status().contact == 2) seen = t;
    }
    CHECK(seen > 1500 && seen < 2700);
  }
  for (double stiffness : {1000.0, 5.0, 1.5}) {     // and open again, gently
    Rig r(SimConfig(), 9);
    grip(r, 50.0, stiffness, 128, 255);
    r.ms(700);
    int inside = 0;
    const int every = stiffness > 100.0 ? 50 : 20;
    for (int t = 0; t < 3000; t += every) {
      r.go(std::max(3, 150 - t * 147 / 2000), 255, 0);
      r.ms(every);
      inside += r.status().contact == 1;
    }
    CHECK_EQ(inside, 0);
    CHECK_EQ(r.status().contact, 3);
    CHECK_NEAR(r.sim.opening(), 140.0, 0.4);
  }
}

// A part is pressed again every second to see that it is still there. That must not squeeze it more and more.
TEST(checks_do_not_add_force) {
  std::string line;
  for (double finger : {50.0, 15.0})
    for (double width : {20.0, 110.0}) {
      SimConfig c;
      c.finger = finger;
      Rig r(c, 3);
      grip(r, width, 1000.0, 0, 0);
      const double first = r.sim.padForce();
      r.ms(60000);
      const double later = r.sim.padForce();
      CHECK(later < first + 2.0);
      CHECK_EQ(r.status().contact, 2);
      char buf[40];
      snprintf(buf, sizeof buf, "  %.1f to %.1f", first, later);
      line += buf;
    }
  note("gentlest grip, force in N at once and after 60 checks:%s", line.c_str());
}

// With little force the motor can creep on into a soft part for seconds, a bit further with every tremble.
TEST(gentle_grips_do_not_creep) {
  std::vector<double> held;
  for (int i = 0; i < 48; i++) {
    SimConfig c;
    c.ecc1Phase = i * 0.7;
    c.start = 20.0 + i * 1.3;
    Rig r(c, static_cast<uint32_t>(i));
    grip(r, 15.0 + i * 2.1, i % 2 ? 5.0 : 1.5, 0, 0);
    r.ms(600);
    held.push_back(r.sim.padForce());
  }
  std::sort(held.begin(), held.end());
  CHECK(held[24] < 7.5);
  CHECK(held.back() < 10.0);
  note("gentlest grip on 48 soft parts: mostly below %.1f N, at most %.1f N", held[24], held.back());
}

// ---- homing ----

// The table that corrects the encoder, compared with the error that the simulated magnet has.
TEST(encoder_table_fits) {
  std::mt19937 rng(5);
  double worst = 0.0;
  for (int k = 0; k < 10; k++) {
    const SimConfig c = anyGripper(rng);
    Rig r(c, rng());
    r.ms(20);
    CHECK(r.activate());
    Encoder e = r.g().axis().encoder;
    std::vector<double> error;
    double mean = 0.0;
    for (int i = 0; i < 1600; i++) {
      const double angle = i * 2.0 * M_PI / 1600.0;
      const double off = c.ecc1 * sin(angle + c.ecc1Phase) + c.ecc2 * sin(2.0 * angle + c.ecc2Phase);     // degrees
      const double counts = 40960.0 + c.encoderOffset - (angle * 180.0 / M_PI + off) / 360.0 * 4096.0;
      e.start(static_cast<uint16_t>(static_cast<int>(floor(counts)) & 4095));       // steps() counts from here, so what is
      error.push_back(static_cast<double>(e.steps()) + off / 360.0 * 200.0);        // left of it is minus the correction
      mean += error.back() / 1600.0;
    }
    for (double v : error) worst = std::max(worst, fabs(v - mean));
  }
  CHECK(worst < 0.045);
  note("encoder table: within %.3f full steps of the true error", worst);
}

// Friction changes along every turn of the screw. What counts is the mean, wherever the turn begins.
TEST(friction_is_the_mean_of_a_turn) {
  double low = 1.0, high = 0.0;
  for (double where : {0.0, 0.5, 1.0, 1.5}) {       // mm of rack, a quarter turn each
    SimConfig c;
    c.dragRipple = 0.006;
    c.stopError = where;
    Rig r(c);
    r.ms(20);
    CHECK(r.activate());
    low = std::min(low, static_cast<double>(r.g().axis().friction));
    high = std::max(high, static_cast<double>(r.g().axis().friction));
  }
  CHECK(high - low < 0.02);
  note("friction measured at four places: %.3f to %.3f full steps", low, high);
}

TEST(slow_homing) {
  for (int speed : {10, 100}) {
    Rig r;
    r.fw->settings.set(S_HSPEED, speed);
    r.ms(20);
    r.write(0);
    r.write(1);
    const int t = r.finish(60000);
    CHECK_EQ(r.status().fault, 0);
    CHECK_EQ(r.status().state, 3);
    note("homing with hspeed %d: %.1f s", speed, t * 0.001);
  }
}

// ---- disturbances ----

// The bus of the encoder has no check sum, so a wrong bit gives a wrong angle.
TEST(wrong_encoder_readings) {
  for (int kind = 0; kind < 3; kind++) {
    std::mt19937 rng(7);
    Rig r;
    r.spoil = [&rng, kind](Sensors& s) {
      if (rng() % 500 != 0) return;                 // two in a second
      const int off = (rng() % 2 ? 1 : -1) * (60 + static_cast<int>(rng() % 330));
      if (kind == 0) s.encoderRaw = static_cast<uint16_t>(rng() & 4095);
      if (kind == 1) s.encoderRaw = static_cast<uint16_t>(s.encoderRaw ^ 1u << rng() % 12);
      if (kind == 2) s.encoderRaw = static_cast<uint16_t>((s.encoderRaw + off) & 4095);
    };
    r.ms(20);
    CHECK(r.activate());
    for (int k = 0; k < 12; k++) {
      r.moveTo(k % 2 ? 225 : 0, 255, 0);
      CHECK_EQ(r.status().contact, 3);
      CHECK_EQ(r.status().fault, 0);
    }
    CHECK_NEAR(r.g().opening(), r.sim.opening(), 0.3);
  }
}

// A loose plug: no reading for some ms again and again, also at full speed.
TEST(gaps_in_the_encoder_signal) {
  for (int gap : {6, 19}) {
    Rig r;
    start(r);
    int t = 0;
    r.spoil = [&t, gap](Sensors& s) { s.encoderOk = ++t % 400 >= gap; };
    for (int k = 0; k < 12; k++) {
      r.moveTo(k % 2 ? 0 : 225, 255, 0);
      CHECK_EQ(r.status().contact, 3);
      CHECK_EQ(r.status().fault, 0);
    }
    CHECK_EQ(r.g().axis().totalSlips(), 0u);
    CHECK_NEAR(r.g().opening(), r.sim.opening(), 0.3);
  }
}

// The control loop loses some ms now and then. The motor must not lose steps.
TEST(late_control_loop) {
  std::mt19937 rng(3);
  Rig r;
  start(r);
  r.lose = [&rng]() { return rng() % 100 == 0 ? 1 + static_cast<int>(rng() % 3) : 0; };
  for (int k = 0; k < 24; k++) {
    r.moveTo(k % 2 ? 0 : 225, 255, 0);
    CHECK_EQ(r.status().contact, 3);
    CHECK_EQ(r.status().fault, 0);
  }
  CHECK_EQ(r.g().axis().totalSlips(), 0u);
}

// ---- requests ----

// Some masters do not wait for the answer to a write before they ask for the status.
TEST(two_requests_before_the_reply) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  Bytes both = withCrc(hex("09 10 03 E8 00 03 06 09 00 00 64 FF FF"));
  for (uint8_t b : hex("09 03 07 D0 00 03 04 0E")) both.push_back(b);
  const Bytes reply = r.ask(both);
  CHECK_EQ(reply.size(), size_t{11});               // to the second one
  CHECK_EQ(reply.size() == 11 ? reply[6] : 0, 0x64);                // that already shows the new command
  CHECK_EQ(r.finish() > 0, true);
  CHECK_NEAR(r.sim.opening(), 80.2, 0.4);
}

// Function 23 stays silent if the read part is wrong. Then the write part must not count either.
TEST(function_23_all_or_nothing) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  CHECK(r.ask(withCrc(hex("09 17 12 34 00 03 03 E8 00 03 06 09 00 00 FF FF FF"))).empty());
  CHECK_EQ(r.g().lastCommand().action, 1);
  r.ms(20);
  CHECK(!r.enabled);
}

// Modbus on USB works whatever somebody typed before, and with every slave id.
TEST(usb_requests_after_typed_text) {
  for (int id : {8, 9, 10, 13, 127}) {
    Rig r;
    r.fw->console.setId(static_cast<uint8_t>(id));
    r.ms(5);
    for (char c : std::string("stat")) r.fw->console.receive(static_cast<uint8_t>(c));      // no Enter
    const Bytes request = withCrc({static_cast<uint8_t>(id), 4, 7, 0xD0, 0, 1});
    for (int i = 0; i < 2; i++) {
      r.usb.sent.clear();
      for (uint8_t b : request) r.fw->console.receive(b);
      CHECK_EQ(text(r.usb.sent), text(withCrc({static_cast<uint8_t>(id), 4, 2, 0, 0})));
    }
  }
}

// ---- the rest ----

// A flash write stops the step pulses, and it delays the end of a reply on the bus.
TEST(flash_writes_wait) {
  SimConfig c;
  c.motorReversed = true;                           // so that homing has a direction to remember
  Rig r(c);
  start(r);
  r.type("save");
  r.ms(1000);
  const int before = r.memory.writes;
  CHECK(before > 0);
  r.memory.busy = true;
  r.type("save");
  r.ms(100);
  CHECK_EQ(r.memory.writes, before);
  r.memory.busy = false;
  r.ms(2);
  CHECK_EQ(r.memory.writes, before + 1);
  r.go(100);
  r.ms(300);
  r.type("save");
  r.type("reboot");
  r.ms(50);
  CHECK(!r.fw->registers.restartNow());             // not before it is saved
  r.finish();
  r.ms(1000);
  CHECK(r.fw->registers.restartNow());
  CHECK_EQ(r.memory.writes, before + 2);
  r.go(3);
  r.ms(300);
  r.memory.busy = true;
  r.sim.c.supply = 0.0;                             // no time to wait now, but the driver goes off first
  r.ms(12);
  CHECK(r.memory.writes > before + 2);
  CHECK_EQ(r.writesWithMotorOn, 0);
}

TEST(too_hot_to_activate) {
  Rig r;
  r.fw->settings.set(S_HOT, 40);
  r.fw->settings.set(S_AMBIENT, 60);
  r.ms(20);
  r.write(0);
  r.write(1);
  r.ms(5);
  CHECK_EQ(r.status().fault, 8);
  r.fw->settings.set(S_AMBIENT, 20);
  r.ms(5);
  CHECK_EQ(r.status().fault, 7);                    // it does not go on by itself, so it must not say "wait"
  CHECK(r.activate());
}

// More steps than the timer can send would leave the motor behind its plan.
TEST(speed_limit_of_the_step_pulses) {
  SimConfig c;
  c.microsteps = 64;
  Rig r(c);
  r.fw->settings.set(S_VMAX, 150);
  start(r);
  float fastest = 0.0f;
  r.go(225);
  for (int t = 0; t < 1500; t++) {
    r.ms(1);
    fastest = std::max(fastest, -r.g().axis().plannedSpeed() * r.g().axis().ratio);
  }
  CHECK(fastest > 0.9f * Axis::MAX_STEP_RATE && fastest < Axis::MAX_STEP_RATE);
  r.finish();
  CHECK_EQ(r.status().contact, 3);
  CHECK_EQ(r.g().axis().totalSlips(), 0u);
}

TEST(slowest_speed_above_the_fastest) {
  Rig r;
  r.fw->settings.set(S_VMIN, 100);
  r.fw->settings.set(S_VMAX, 50);
  CHECK_NEAR(r.g().speedOf(0), 50.0, 0.01);
  CHECK_NEAR(r.g().speedOf(255), 50.0, 0.01);
}

// Any gripper, part, speed and force: every move ends, with a contact exactly when there is a part.
TEST(random_grips) {
  std::mt19937 rng(77);
  int grips = 0;
  double hardest = 0.0;
  for (int run = 0; run < 8; run++) {
    SimConfig c = anyGripper(rng);
    c.finger = pick(rng, 10.0, 60.0);
    Rig r(c, rng());
    r.ms(20);
    CHECK(r.activate());
    for (int k = 0; k < 5; k++, grips++) {
      const bool inside = rng() % 3 == 0;
      const int away = inside ? 254 : 1, onto = 255 - away, speed = static_cast<int>(rng() % 256), force = static_cast<int>(rng() % 256);
      const double width = pick(rng, 45.0, 95.0);
      r.moveTo(away, 255, k % 2 ? 0 : 255);
      CHECK_EQ(r.status().contact, 3);
      (inside ? r.sim.c.ringWidth : r.sim.c.objectWidth) = width;
      r.sim.c.objectStiffness = exp(pick(rng, log(1.0), log(3000.0)));
      const int t = r.moveTo(onto, speed, force);
      r.ms(static_cast<int>(rng() % 1500));
      const Status s = r.status();
      const double set = static_cast<double>(r.g().forceSetting()), real = r.sim.padForce();
      if (t < 0 || s.contact != (inside ? 1 : 2) || s.fault != 0 || (speed < 60 && fabs(real - set) > 8.0))
        failed(__FILE__, __LINE__, "gripper " + std::to_string(run) + " grip " + std::to_string(k) + ": contact " + std::to_string(s.contact) +
                                       " fault " + std::to_string(s.fault) + " force " + std::to_string(real) + " set " + std::to_string(set));
      if (speed < 60) hardest = std::max(hardest, real - set);
      r.moveTo(away, speed, 0);
      CHECK_EQ(r.status().contact, 3);
      CHECK_EQ(r.status().fault, 0);
      r.sim.c.ringWidth = r.sim.c.objectWidth = -1.0;
    }
  }
  note("%d random grips, at low speed at most %.1f N over the set force", grips, hardest);
}
