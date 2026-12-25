// The whole core on the simulated gripper: homing, grips, faults.
#include <random>

#include "geometry.h"
#include "rig.h"

using namespace cg;

static constexpr double MM_PER_BYTE = 140.0 / 227.0;
static double openingFor(int position) { return (230 - clamp(position, 3, 230)) * MM_PER_BYTE; }

// ---- power-up ----

TEST(boot_never_moves) {
  std::mt19937 rng(1);
  for (int run = 0; run < 30; run++) {
    SimConfig c;
    c.objectWidth = run % 3 ? 50.0 : -1.0;
    Rig r(c, static_cast<uint32_t>(run));
    for (const char* key : {"settings", "last", "direction"}) {        // anything may be in the flash
      Bytes junk(rng() % 90);
      for (auto& b : junk) b = static_cast<uint8_t>(rng());
      if (run % 2) r.memory.data[key] = junk;
    }
    if (run % 5 == 0) {                                                 // a valid record that says: was holding a part
      Bytes last = hex("88 13 D2 C4 1E 00");
      r.memory.data["last"] = withCrc(last);
    }
    r.boot();
    r.sim.motion = 0.0;
    r.polling = run % 4 == 0;
    r.ms(3000);
    CHECK(!r.everEnabled);
    CHECK_EQ(r.sim.steps(), 0);
    CHECK_EQ(r.sim.motion, 0.0);
    CHECK_EQ(static_cast<int>(r.g().state()), 0);
    const Status s = r.status();
    CHECK(!s.activated && !s.going && s.state == 0 && s.fault == 0);
  }
}

// A master that keeps sending its last command must not make the gripper open by itself after a power cut.
TEST(needs_clear_before_activation) {
  Rig r;
  r.ms(20);
  for (int i = 0; i < 100; i++) {
    r.go(200);
    r.ms(10);
  }
  Status s = r.status();
  CHECK(!r.everEnabled);
  CHECK_EQ(s.activated, false);
  CHECK_EQ(s.state, 0);
  CHECK_EQ(s.fault, 7);
  r.write(0);
  CHECK_EQ(r.status().fault, 0);
  r.write(8);                                       // go without activation
  CHECK_EQ(r.status().fault, 7);
  CHECK(!r.everEnabled);
  r.write(1);
  s = r.status();
  CHECK_EQ(s.state, 1);
  CHECK_EQ(s.fault, 0);
  r.go(3);                                          // go while activating: warning, done afterwards
  CHECK_EQ(r.status().fault, 5);
  r.finish();
  s = r.status();
  CHECK_EQ(s.state, 3);
  CHECK_EQ(s.fault, 0);
  CHECK_EQ(s.contact, 3);
  CHECK_NEAR(r.sim.opening(), 140.0, 0.3);
}

// ---- homing ----

static SimConfig randomGripper(std::mt19937& rng) {
  const auto pick = [&rng](double lo, double hi) { return std::uniform_real_distribution<double>(lo, hi)(rng); };
  SimConfig c;
  c.microsteps = rng() % 2 ? 16 : 32;
  c.motorReversed = rng() % 2;
  c.padExtra = rng() % 3 ? 0.0 : pick(-1.0, 8.0);
  c.stopError = pick(-0.2, 0.2);
  c.start = pick(-0.3, 141.0 - c.padExtra);
  c.ecc1 = pick(0.0, 1.5);
  c.ecc1Phase = pick(0.0, 6.28);
  c.ecc2 = pick(0.0, 0.5);
  c.ecc2Phase = pick(0.0, 6.28);
  c.noise = pick(0.4, 1.0);
  c.readDelay = pick(0.0002, 0.0006);
  c.drag = pick(0.008, 0.025);
  c.dragRipple = pick(0.0, 0.006);
  c.detent = pick(0.004, 0.025);
  c.stepRipple = pick(0.0, 0.10);
  c.stiction = pick(1.0, 1.45);
  c.weight = pick(0.0, 6.0);
  c.encoderOffset = pick(0.0, 4096.0);
  return c;
}

static void homeMany(uint32_t seed) {
  std::mt19937 rng(seed);
  double worst = 0.0;
  int longest = 0;
  for (int run = 0; run < 60; run++) {
    const SimConfig c = randomGripper(rng);
    Rig r(c, rng());
    r.ms(50);
    r.write(0);
    r.write(1);
    const int t = r.finish();
    const Gripper& g = r.g();
    longest = std::max(longest, t);
    if (!g.ready() || lroundf(g.axis().ratio) != c.microsteps || g.axis().direction != (c.motorReversed ? -1 : 1) || t < 0 || t > 12000) {
      failed(__FILE__, __LINE__, "homing " + std::to_string(run) + " start " + std::to_string(c.start) + " fault " +
                                     std::to_string(static_cast<int>(g.fault())) + " detail " + std::to_string(static_cast<int>(g.detail())) +
                                     " ratio " + std::to_string(g.axis().ratio) + " ms " + std::to_string(t));
      continue;
    }
    // Position is measured from the first touch of the pads. The stop error shifts the angle a little on top.
    worst = std::max(worst, fabs(static_cast<double>(g.opening()) - r.sim.opening()));
  }
  CHECK(worst < 0.25);
  note("60 random grippers: opening within %.2f mm after homing, longest %.1f s", worst, longest / 1000.0);
}
TEST(homing_from_any_start_1) { homeMany(11); }
TEST(homing_from_any_start_2) { homeMany(12); }
TEST(homing_from_any_start_3) { homeMany(13); }
TEST(homing_from_any_start_4) { homeMany(14); }

TEST(finds_microsteps_and_direction) {
  for (int microsteps : {8, 16, 32, 64})
    for (bool reversed : {false, true}) {
      SimConfig c;
      c.microsteps = microsteps;
      c.motorReversed = reversed;
      Rig r(c);
      r.ms(20);
      CHECK(r.activate());
      CHECK_EQ(lroundf(r.g().axis().ratio), long{microsteps});
      CHECK_EQ(r.g().axis().direction, reversed ? -1 : 1);
      r.moveTo(100);
      CHECK_NEAR(r.sim.opening(), openingFor(100), 0.4);
    }
}

// Soft fingers bend a lot at the first touch. 0 mm must still be where the pads begin to touch.
TEST(homing_with_soft_fingers) {
  for (double stiffness : {4.0, 6.0, 15.0})
    for (double thicker : {0.0, 6.0}) {
      SimConfig c;
      c.finger = stiffness;
      c.padExtra = thicker;
      Rig r(c);
      r.ms(20);
      CHECK(r.activate());
      r.moveTo(150);
      CHECK_NEAR(r.g().opening(), r.sim.opening(), 0.6);
      r.moveTo(255);
      CHECK_EQ(r.status().contact, 3);                // pressed together is not a part
      r.moveTo(0);
      r.sim.c.objectWidth = 40.0;
      r.moveTo(255, 64, 128);
      CHECK_EQ(r.status().contact, 2);
    }
}

// Loose gears and link pins. The encoder cannot see this play. What counts is that the fingers stop at the right
// place when they close, and that nothing else gets confused.
TEST(play_in_the_gears) {
  SimConfig c;
  c.play = 3.0;
  Rig r(c);
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  for (double mm : {100.0, 60.0, 20.0}) {
    r.g().moveTo(static_cast<float>(mm), 255, 128);
    CHECK(r.finish() > 0);
    CHECK_NEAR(r.sim.padOpening(), mm, 0.35);
  }
  r.g().moveTo(80.0f, 255, 128);
  CHECK(r.finish() > 0);
  CHECK_NEAR(r.sim.padOpening(), 80.0 - c.play, 0.35);                // opening: the pads stay behind by the play
  r.moveTo(0);
  r.sim.c.objectWidth = 40.0;
  r.moveTo(255, 0, 128);
  CHECK_EQ(r.status().contact, 2);
  r.ms(3000);
  CHECK_EQ(r.status().contact, 2);
  CHECK_NEAR(r.g().opening(), 40.0, 0.5);
  CHECK_NEAR(r.sim.padForce(), r.g().forceSetting(), 4.0);
}

// The second activation starts in the direction that opened the fingers the first time.
TEST(remembers_the_direction) {
  SimConfig c;
  c.motorReversed = true;
  Rig r(c);
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(150);
  r.boot();
  r.ms(20);
  const double before = r.sim.opening();
  r.write(0);
  r.write(1);
  double lowest = before;
  while (r.status().state == 1 && r.sim.opening() < 130.0) {
    r.ms(1);
    lowest = std::min(lowest, r.sim.opening());
  }
  CHECK(lowest > before - 0.4);
}

TEST(homing_reports_what_is_wrong) {
  struct Case {
    const char* name;
    Detail detail;
    int fault;
  };
  const auto detailOf = [](HomingError e) { return static_cast<Detail>(static_cast<int>(Detail::HOMING) + static_cast<int>(e)); };
  const auto run = [](Rig& r, Detail detail, int fault, const char* name) {
    r.ms(400);
    r.write(0);
    r.write(1);
    r.finish(25000);
    const Status s = r.status();
    if (s.fault != fault || r.g().detail() != detail || r.enabled)
      failed(__FILE__, __LINE__, std::string(name) + ": fault " + std::to_string(s.fault) + " detail " +
                                     std::to_string(static_cast<int>(r.g().detail())));
    CHECK_EQ(s.state, 0);
    CHECK_EQ(s.activated, true);
    CHECK(*detailText(r.g().detail()) != 0);
  };
  {
    SimConfig c;
    c.holdTorque = 0.0;                             // motor cable open
    Rig r(c);
    run(r, detailOf(HomingError::NO_MOTION), 13, "no motor");
  }
  {
    SimConfig c;
    c.stopStiffness = 0.0;                          // the rack does not move with the screw
    c.finger = 0.0;
    Rig r(c);
    run(r, detailOf(HomingError::NO_STOP), 13, "no stop");
  }
  {
    Rig r;
    r.ms(100);
    r.write(0);
    r.write(1);
    while (r.sim.opening() < 135.0) r.ms(1);
    r.sim.c.objectWidth = 60.0;                     // a part between the fingers while it closes
    r.finish();
    CHECK_EQ(r.status().fault, 13);
    CHECK(r.g().detail() == detailOf(HomingError::CLOSED_EARLY));
  }
  {
    Rig r;
    r.sim.encoderPresent = false;
    run(r, Detail::ENCODER_MISSING, 12, "no encoder");
    r.sim.encoderPresent = true;                    // wire fixed: works without a restart
    r.ms(20);
    CHECK(r.activate());
  }
  {
    Rig r;
    r.sim.magnetStatus = 0x00;
    run(r, Detail::MAGNET_MISSING, 12, "no magnet");
    r.sim.magnetStatus = 0x30;
    run(r, Detail::MAGNET_WEAK, 12, "magnet weak");
    r.sim.magnetStatus = 0x28;
    run(r, Detail::MAGNET_STRONG, 12, "magnet strong");
    r.fw->settings.set(S_MAGNET, 0);                // only a warning now
    CHECK(r.activate());
  }
  {
    SimConfig c;
    c.supply = 0.0;
    Rig r(c);
    run(r, Detail::SUPPLY, 10, "no 24 V");
    r.sim.c.supply = 24.0;
    r.ms(50);
    CHECK_EQ(r.status().fault, 10);                 // stays until the next activation
    CHECK(r.activate());
  }
}

// ---- moving ----

TEST(position_accuracy) {
  double worst = 0.0, worstRequest = 0.0;
  for (int variant = 0; variant < 4; variant++) {
    SimConfig c;
    c.microsteps = variant % 2 ? 16 : 32;
    c.ecc1 = 1.5;                                   // about 0.3 mm of magnet offset, 0.02 mm of rack
    c.ecc2 = 0.5;
    c.ecc1Phase = variant * 1.7;
    c.noise = 1.0;
    c.stopError = variant == 3 ? 0.2 : 0.0;
    c.padExtra = variant == 2 ? 6.0 : 0.0;          // thicker fingertips: 0 mm is where they touch
    Rig r(c, static_cast<uint32_t>(variant));
    r.ms(20);
    CHECK(r.activate());
    std::mt19937 rng(static_cast<uint32_t>(variant));
    for (int i = 0; i < 24; i++) {
      const double mm = i < 8 ? 5.0 + i * 16.0 : (i < 16 ? 133.0 - (i - 8) * 16.0 : 5.0 + rng() % 125);
      r.g().moveTo(static_cast<float>(mm), 255, 128);
      CHECK(r.finish() > 0);
      CHECK_EQ(r.status().contact, 3);
      r.ms(500);                                    // motor off
      CHECK(!r.enabled);
      worst = std::max(worst, fabs(static_cast<double>(r.g().opening()) - r.sim.opening()));
      worstRequest = std::max(worstRequest, fabs(mm - r.sim.opening()));
    }
  }
  CHECK(worst < 0.25);
  CHECK(worstRequest < 0.35);
  note("96 stops: reported opening within %.2f mm, requested within %.2f mm of the true one", worst, worstRequest);
}

TEST(position_bytes) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  for (int position : {0, 3, 60, 128, 200, 229, 230, 255}) {
    r.moveTo(position);
    const Status s = r.status();
    CHECK_EQ(s.echo, position);
    CHECK_EQ(s.contact, 3);
    CHECK_NEAR(s.position, clamp(position, 3, 230), 1);
    const double bent = r.sim.padForce() / r.sim.c.finger;       // the pads meet at 0 mm and the fingers bend on
    CHECK_NEAR(r.sim.opening() + bent, openingFor(position), 0.3);
  }
  r.moveTo(255);
  CHECK_EQ(r.status().position, 230);
  CHECK(r.sim.padForce() > 5.0);                    // closed on itself with the set force, thin parts are held too
}

TEST(speed_follows_the_request) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  for (int speed : {0, 64, 128, 255}) {
    const double want = 10.0 + 90.0 * speed / 255.0;
    r.go(230, speed, 128);
    while (r.sim.opening() > 125.0) r.ms(1);
    const double t0 = r.sim.time;
    double fastest = 0.0, slowest = 1e9;
    while (r.sim.opening() > 15.0) {
      const double before = r.sim.opening();
      r.ms(20);
      const double v = (before - r.sim.opening()) / 0.020;
      fastest = std::max(fastest, v);
      slowest = std::min(slowest, v);
    }
    const double mean = 110.0 / (r.sim.time - t0);
    CHECK_NEAR(mean, want, 0.04 * want);
    CHECK(fastest < 1.1 * want + 1.0 && slowest > 0.9 * want - 1.0);     // the same all along the stroke
    note("speed %3d: %.1f mm/s set, %.1f mm/s mean, %.1f to %.1f over the stroke", speed, want, mean, slowest, fastest);
    r.finish();
    r.moveTo(0);
  }
}

TEST(new_target_on_the_way) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  r.go(230, 128);
  r.ms(400);
  r.go(230, 255);                                   // faster on the way
  r.ms(200);
  CHECK_NEAR(-r.sim.openingSpeed(), 100.0, 10.0);
  r.go(3, 255);                                     // and back
  Status s = r.status();
  CHECK_EQ(s.contact, 0);
  CHECK_EQ(s.echo, 3);
  r.finish();
  CHECK_NEAR(r.sim.opening(), 140.0, 0.3);
  r.go(200);
  r.ms(300);
  r.write(1, 200);                                  // rGTO = 0: stop
  r.ms(200);
  const double here = r.sim.opening();
  CHECK(here > openingFor(200) + 10.0);
  r.ms(600);
  CHECK_NEAR(r.sim.opening(), here, 0.02);
  CHECK(!r.enabled);
  s = r.status();
  CHECK_EQ(s.going, false);
  CHECK_EQ(s.state, 3);
  r.go(200);
  r.finish();
  CHECK_NEAR(r.sim.opening(), openingFor(200), 0.4);
}

// ---- gripping ----

TEST(grips_hard_and_soft_parts) {
  for (double stiffness : {1000.0, 5.0})
    for (double width : {20.0, 60.0, 110.0}) {
      Rig r;
      r.ms(20);
      CHECK(r.activate());
      r.moveTo(0);
      r.sim.c.objectWidth = width;
      r.sim.c.objectStiffness = stiffness;
      double before = 0.0;
      std::string line;
      for (int force : {0, 128, 255}) {
        r.moveTo(255, 0, force);                    // slowly, so the set force and not the impact counts
        const Status s = r.status();
        CHECK_EQ(s.contact, 2);
        CHECK_EQ(s.fault, 0);
        r.ms(600);
        CHECK(!r.enabled);                          // the screw holds alone
        const double set = static_cast<double>(r.g().forceSetting()), real = r.sim.padForce();
        CHECK_NEAR(real, set, 0.1 * set + 4.5);     // friction, uneven microsteps and the reaction time decide at the low end
        CHECK(real > before + 3.0);
        CHECK_NEAR(r.g().opening(), r.sim.opening(), 0.3);
        CHECK(fabs(r.sim.opening() - width) < 1.0 + real / stiffness);
        before = real;
        char buf[60];
        snprintf(buf, sizeof buf, "  %.0f set %.1f real", set, real);
        line += buf;
        r.moveTo(0, 255, force);                    // the same small force must still be enough to let go
        CHECK_EQ(r.status().contact, 3);
        CHECK_EQ(r.status().fault, 0);
      }
      note("%3.0f mm part, %4.0f N/mm, force in N:%s", width, stiffness, line.c_str());
    }
}

// A soft part pushes on the fingers for several mm while they open. The small force that is set for the opening
// must not end the motion there, but it counts again as soon as the part is free.
TEST(lets_go_of_soft_parts) {
  for (double stiffness : {1000.0, 5.0, 1.5})
    for (int speed : {0, 255}) {
      Rig r;
      r.ms(20);
      CHECK(r.activate());
      r.moveTo(0);
      r.sim.c.objectWidth = 50.0;
      r.sim.c.objectStiffness = stiffness;
      for (bool narrow : {false, true}) {
        r.sim.c.ringWidth = -1.0;
        r.moveTo(255, 255, 255);
        CHECK_EQ(r.status().contact, 2);
        r.ms(600);
        r.sim.c.ringWidth = narrow ? 80.0 : -1.0;      // something else outside of the fingers
        r.moveTo(0, narrow ? 0 : speed, 0);
        CHECK_EQ(r.status().contact, narrow ? 1 : 3);
        CHECK_EQ(r.status().fault, 0);
        CHECK_NEAR(r.sim.opening(), narrow ? 80.0 : 140.0, 0.3);
        CHECK(r.sim.padForce() < 9.5);
      }
    }
}

TEST(grips_from_inside) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.sim.c.ringWidth = 70.0;
  r.moveTo(0, 64, 128);
  Status s = r.status();
  CHECK_EQ(s.contact, 1);
  CHECK_NEAR(r.sim.opening(), 70.0, 1.0);
  CHECK(r.sim.padForce() > 8.0);
  r.moveTo(230);
  CHECK_EQ(r.status().contact, 3);
}

TEST(misses_a_part) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  CHECK(r.moveTo(255) > 0);
  Status s = r.status();
  CHECK_EQ(s.contact, 3);
  CHECK_EQ(s.position, 230);
  r.sim.c.objectWidth = 30.0;                       // stops before the part: no contact either
  r.sim.c.objectWidth = -1.0;
  r.moveTo(0);
  r.sim.c.objectWidth = 30.0;
  r.moveTo(150);
  CHECK_EQ(r.status().contact, 3);
}

TEST(no_false_contact) {
  // Friction, noise and a badly placed magnet must not look like a part, at any speed and force.
  std::mt19937 rng(21);
  int moves = 0;
  for (int i = 0; i < 6; i++) {
    SimConfig c = randomGripper(rng);
    c.start = 60.0;
    c.padExtra = 0.0;
    Rig r(c, rng());
    r.ms(20);
    CHECK(r.activate());
    for (int k = 0; k < 12; k++, moves++) {
      const int force = k % 3 * 127, speed = static_cast<int>(rng() % 256);
      CHECK(r.moveTo(k % 2 ? 225 : 0, speed, force) > 0);
      if (r.status().contact != 3)
        failed(__FILE__, __LINE__, "gripper " + std::to_string(i) + " move " + std::to_string(k) + " stopped at " + std::to_string(r.sim.opening()));
    }
  }
  note("%d empty strokes without a false contact", moves);
}

TEST(finds_a_dropped_part) {
  for (int force : {128, 0}) {
    Rig r;
    r.ms(20);
    CHECK(r.activate());
    r.moveTo(0);
    r.sim.c.objectWidth = 50.0;
    r.moveTo(255, 128, force);
    r.ms(5000);
    CHECK_EQ(r.status().contact, 2);
    CHECK_EQ(r.g().counters().regrips, 0u);
    r.sim.c.objectWidth = -1.0;                     // the part falls out
    int t = 0;
    while (r.status().contact == 2 && t < 5000) {
      r.ms(1);
      t++;
    }
    CHECK(t < 1300);
    if (force > 0) {
      CHECK_EQ(r.status().contact, 0);              // re-grip: goes on closing
      r.finish();
      CHECK_EQ(r.status().contact, 3);
      CHECK_NEAR(r.sim.opening(), 0.0, 0.5);
    } else {
      CHECK_EQ(r.status().contact, 3);              // force 0: only says so
      r.ms(3000);
      CHECK(r.sim.opening() > 47.0);
    }
    note("force %3d: loss seen after %d ms", force, t);
  }
}

TEST(grips_again_when_a_part_slips) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  r.sim.c.objectWidth = 50.0;
  r.moveTo(255, 128, 128);
  r.ms(2000);
  r.sim.c.objectWidth = 42.0;                       // the part turned and is narrower now
  r.ms(3000);
  CHECK_EQ(r.status().contact, 2);
  CHECK_NEAR(r.sim.opening(), 42.0, 1.0);
  CHECK(r.sim.padForce() > 8.0);
  CHECK(r.g().counters().regrips >= 1u);
}

// After a stop, new speed and force wait for the next move, as on the common grippers.
TEST(speed_and_force_wait_for_the_next_move) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  r.sim.c.objectWidth = 50.0;
  r.moveTo(255, 0, 0);
  r.ms(100);
  const double low = r.sim.padForce();
  r.go(255, 0, 255);
  r.ms(3000);
  CHECK_EQ(r.status().contact, 2);
  CHECK_NEAR(r.sim.padForce(), low, 1.5);
  r.write(1, 255, 0, 255);                          // rGTO off and on again: now it counts
  r.go(255, 0, 255);
  r.finish();
  CHECK_EQ(r.status().contact, 2);
  CHECK(r.sim.padForce() > low + 8.0);
}

TEST(impact_setting_slows_gentle_grips) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  r.sim.c.objectWidth = 50.0;
  const auto peak = [&r]() {
    r.sim.maxPadForce = 0.0;
    r.moveTo(255, 255, 0);
    const double p = r.sim.maxPadForce;
    r.moveTo(0);
    return p;
  };
  const double fast = peak();
  r.fw->settings.set(S_IMPACT, lround(fast));
  const double slow = peak();
  CHECK(slow < 0.5 * fast);
  note("gentlest grip on a hard block at full speed: %.0f N peak, with the impact setting %.0f N", fast, slow);
}

// ---- things that go wrong ----

TEST(lost_master_while_moving) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  r.polling = false;
  r.go(230, 0);                                     // 14 s of motion
  r.ms(1150);
  const double early = r.sim.opening();
  r.ms(50);
  CHECK(r.sim.opening() < early - 0.3);             // a poll once per second is enough
  r.ms(200);
  CHECK_NEAR(r.sim.openingSpeed(), 0.0, 0.1);
  const double here = r.sim.opening();
  r.ms(5000);
  CHECK_NEAR(r.sim.opening(), here, 0.02);
  CHECK(!r.enabled);
  Status s = r.status();
  CHECK_EQ(s.fault, 9);
  CHECK_EQ(s.going, false);
  CHECK_EQ(s.state, 3);
  r.ms(3000);                                       // reading alone does not start it again
  CHECK_NEAR(r.sim.opening(), here, 0.02);
  r.polling = true;
  r.go(230, 255);                                   // a new command does
  CHECK_EQ(r.status().fault, 0);
  r.finish();
  CHECK_EQ(r.status().contact, 3);
}

TEST(lost_master_while_holding) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  r.sim.c.objectWidth = 50.0;
  r.moveTo(255);
  r.polling = false;
  const double force = r.sim.padForce();
  r.ms(2000);
  r.everEnabled = false;
  r.ms(20000);
  CHECK(!r.everEnabled);                            // without a master nothing moves, not even the short checks
  CHECK_NEAR(r.sim.padForce(), force, 1.0);
  const Status s = r.status();
  CHECK_EQ(s.fault, 9);
  CHECK_EQ(s.contact, 2);
  CHECK_EQ(s.going, true);
}

TEST(lost_master_while_homing) {
  Rig r;
  r.ms(20);
  r.polling = false;
  r.write(0);
  r.write(1);
  r.ms(1300);
  CHECK(!r.enabled);
  const Status s = r.status();
  CHECK_EQ(s.fault, 13);
  CHECK(r.g().detail() == Detail::COMMS);
  r.polling = true;
  CHECK(r.activate());
}

TEST(power_cut_while_holding) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  r.sim.c.objectWidth = 50.0;
  r.moveTo(255, 128, 200);
  const double force = r.sim.padForce(), width = r.sim.opening();
  r.sim.c.supply = 0.0;                             // 24 V gone, the board runs on for a moment
  r.ms(12);
  CHECK(!r.enabled);
  CHECK_EQ(r.status().fault, 10);
  CHECK(r.sim.padForce() > 0.9 * force);
  r.sim.command(MotorCmd());                        // then everything is off
  r.sim.run(2.0);
  CHECK(r.sim.padForce() > 0.9 * force);
  r.sim.c.supply = 24.0;                            // and back
  r.boot();
  r.everEnabled = false;
  r.sim.motion = 0.0;
  for (int i = 0; i < 200; i++) {                   // the robot program still sends its old command
    r.go(255);
    r.ms(10);
  }
  CHECK(!r.everEnabled);
  CHECK_NEAR(r.sim.motion, 0.0, 0.05);
  CHECK(r.sim.padForce() > 0.9 * force);
  CHECK(r.g().heldAtPowerOff());
  CHECK_NEAR(r.g().opening(), width, 0.3);          // the old position is still shown
  CHECK_EQ(r.status().state, 0);
  r.write(0);                                       // the activation opens, so somebody has to ask for it
  r.write(1);
  while (r.status().state == 1 && r.sim.opening() < 130.0) r.ms(1);
  r.sim.c.objectWidth = -1.0;
  r.finish();
  CHECK_EQ(r.status().state, 3);
  CHECK_EQ(r.status().fault, 0);
}

TEST(low_voltage) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.go(3, 64);
  r.ms(500);
  r.sim.c.supply = 16.0;
  r.ms(15);
  Status s = r.status();
  CHECK_EQ(s.fault, 10);
  CHECK_EQ(s.state, 0);
  CHECK(!r.enabled);
  r.sim.c.supply = 24.0;
  r.ms(200);
  r.go(3);
  r.ms(200);
  CHECK(!r.enabled);                                // needs a new activation
  CHECK_EQ(r.status().fault, 10);
  CHECK(r.activate());
  r.go(3, 64);                                      // a short dip does no harm
  r.sim.c.supply = 16.0;
  r.ms(2);
  r.sim.c.supply = 24.0;
  r.finish();
  CHECK_EQ(r.status().contact, 3);
}

TEST(encoder_fails_while_moving) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.go(3);
  r.ms(300);
  r.sim.encoderPresent = false;
  r.ms(5);
  r.sim.encoderPresent = true;                      // a few lost readings are bridged
  r.ms(100);
  CHECK_EQ(r.status().fault, 0);
  r.sim.encoderPresent = false;
  r.ms(25);
  CHECK(!r.enabled);
  CHECK_EQ(r.status().fault, 12);
  CHECK(r.g().detail() == Detail::ENCODER_MISSING);
  CHECK_EQ(r.status().position, 0);                 // position no longer known
}

TEST(hot_motor) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  const float warm = r.g().motorTemperature();
  r.fw->settings.set(S_AMBIENT, 20);
  CHECK_NEAR(r.g().motorTemperature(), warm - 10.0f, 0.1);        // counted from the air around the motor
  r.fw->settings.set(S_AMBIENT, 30);
  r.fw->settings.set(S_HOT, 40);
  r.fw->settings.set(S_OHMS, 250);                  // 36 W, to make it quick
  r.g().applySettings();
  int cycles = 0;
  while (r.status().fault == 0 && cycles < 60) r.moveTo(cycles++ % 2 ? 0 : 200);
  CHECK_EQ(r.status().fault, 8);
  r.ms(1000);
  CHECK(!r.enabled);
  CHECK_EQ(r.status().state, 3);                    // still activated
  r.go(100);
  r.ms(300);
  CHECK(!r.enabled);                                // no motion while hot
  CHECK_EQ(r.status().going, false);
  r.fw->settings.set(S_HOT, 65);
  r.ms(200);
  CHECK_EQ(r.status().fault, 0);
  CHECK(!r.enabled);                                // cold again: waits for a new request
  r.go(100);
  r.finish();
  CHECK_EQ(r.status().contact, 3);
}

// Full speed into steel, with fingers four times as stiff as assumed: the rotor stops faster than the control can
// react. It may lose steps, but the encoder still knows where the screw is, and the grip must open again.
TEST(hits_steel_at_full_speed) {
  SimConfig c;
  c.finger = 200.0;
  c.objectStiffness = 1e5;
  Rig r(c);
  r.ms(20);
  CHECK(r.activate());
  for (double width : {20.0, 50.0, 90.0}) {
    r.sim.c.objectWidth = -1.0;
    r.moveTo(0);
    r.sim.c.objectWidth = width;
    r.moveTo(255);
    CHECK_EQ(r.status().contact, 2);
    CHECK_EQ(r.status().fault, 0);
    CHECK_NEAR(r.g().opening(), r.sim.opening(), 0.3);
    CHECK_NEAR(r.sim.opening(), width, 0.5);
    r.ms(1000);
    note("%2.0f mm steel: %.0f N peak", width, r.sim.maxPadForce);
    r.moveTo(0);
    CHECK_EQ(r.status().contact, 3);
    CHECK_NEAR(r.sim.opening(), 140.0, 0.4);
  }
  note("lost pole pairs seen and corrected: %u", r.g().axis().totalSlips());
}

TEST(jammed_fingers) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.moveTo(0);
  r.sim.c.objectWidth = 50.0;
  r.moveTo(255);
  r.ms(1000);
  r.sim.c.ringWidth = r.sim.opening();              // cannot open either
  r.sim.c.finger = 500.0;
  r.go(0);
  r.finish();
  const Status s = r.status();
  CHECK_EQ(s.fault, 14);
  CHECK(!r.enabled);
  CHECK(r.g().detail() == Detail::NO_RELEASE);
}

TEST(automatic_release) {
  for (bool open : {true, false}) {
    Rig r;
    r.ms(20);
    CHECK(r.activate());
    r.moveTo(130);
    r.write(open ? 0x39 : 0x19, 130);
    CHECK_EQ(r.status().fault, 11);
    CHECK_EQ(r.status().state, 0);
    r.ms(500);
    CHECK(fabs(r.sim.openingSpeed()) < 35.0);       // slowly
    for (int t = 0; t < 15000 && r.status().fault == 11; t += 20) r.ms(20);
    CHECK_EQ(r.status().fault, 15);
    CHECK_NEAR(r.sim.opening(), open ? 140.0 : 0.0, 1.0);
    r.go(100);
    r.ms(300);
    CHECK_NEAR(r.sim.opening(), open ? 140.0 : 0.0, 1.0);           // needs a new activation
    CHECK(r.activate());
  }
  Rig r;                                            // also before the first activation
  r.ms(20);
  r.write(0);
  r.write(0x31);
  CHECK_EQ(r.status().fault, 11);
  for (int t = 0; t < 15000 && r.status().fault == 11; t += 20) r.ms(20);
  CHECK_EQ(r.status().fault, 15);
  CHECK(r.sim.opening() > 139.0);
}
