// The small parts of the core, one by one.
#include <random>

#include "encoder.h"
#include "geometry.h"
#include "motor.h"
#include "planner.h"
#include "pulses.h"
#include "rig.h"
#include "tmc2209.h"

using namespace cg;

TEST(linkage) {
  CHECK_NEAR(geo::openingFromTravel(0.0f), 0.0, 0.001);
  CHECK_NEAR(geo::openingFromTravel(params::RACK_TRAVEL), 140.0, 0.001);
  for (float s = -1.0f; s <= 23.5f; s += 0.25f) {
    const float mm = geo::openingFromTravel(s);
    CHECK_NEAR(geo::travelFromOpening(mm), s, 0.0005);
    const float slope = (geo::openingFromTravel(s + 0.05f) - geo::openingFromTravel(s - 0.05f)) / 0.1f;
    CHECK_NEAR(geo::gain(s), slope, 0.005);
    CHECK_NEAR(geo::thrustForPad(geo::padForce(100.0f, s), s), 100.0, 0.001);
  }
  // a straight line between the ends would be wrong by this much
  float worst = 0.0f;
  for (float s = 0.0f; s < params::RACK_TRAVEL; s += 0.1f)
    worst = max2(worst, fabsf(geo::openingFromTravel(s) - s * params::STROKE / params::RACK_TRAVEL));
  CHECK(worst > 2.0f);
  note("linkage equation against a straight line: up to %.1f mm difference", static_cast<double>(worst));
}

TEST(planner_limits) {
  std::mt19937 rng(1);
  std::uniform_real_distribution<float> place(-3000.0f, 3000.0f), pace(50.0f, 2000.0f);
  constexpr float ACC = 17000.0f, DT = 0.001f;
  for (int run = 0; run < 300; run++) {
    Planner p;
    p.reset(place(rng));
    float target = place(rng), speed = pace(rng), before = 0.0f, last = p.pos(), allowed = speed;
    const int change = static_cast<int>(rng() % 400);
    for (int t = 0; t < 200000; t++) {
      if (t == change) {                          // another target and speed on the way
        target = place(rng);
        speed = pace(rng);
      }
      allowed = max2(speed, allowed - ACC * DT);
      p.step(target, speed, ACC, DT);
      const float now = (p.pos() - last) / DT;    // what the motor sees. 0.5 for float rounding
      const bool landed = p.pos() == target;      // the last millisecond may brake a little harder
      if (fabsf(now) > allowed + 0.5f || fabsf(now - before) > ACC * DT * (landed ? 1.2f : 1.0f) + 0.5f) {
        failed(__FILE__, __LINE__, "speed or acceleration above the limit");
        return;
      }
      before = now;
      last = p.pos();
      if (t > change && p.vel() == 0.0f && p.pos() == target) break;
    }
    CHECK_EQ(p.pos(), target);                    // exactly there
  }
}

TEST(planner_never_overshoots) {
  for (float way : {0.01f, 0.5f, 3.0f, 40.0f, 900.0f}) {
    Planner p;
    p.reset(0.0f);
    float most = 0.0f;
    for (int t = 0; t < 20000 && p.pos() != way; t++) most = max2(most, p.step(way, 1500.0f, 17000.0f, 0.001f));
    CHECK_EQ(p.pos(), way);
    CHECK_NEAR(most, way, 0.0005);
  }
}

// Runs the pulse logic like the timer interrupt does. The interrupt comes up to `late` timer counts late.
struct Pulser {
  StepPulses pulses;
  uint64_t now = 0, alarm = 0, lastStep = 0, lastDir = 0, shortest = UINT64_MAX, longest = 0;
  uint64_t setup = UINT64_MAX;            // shortest time from DIR to STEP
  int steps = 0;
  std::mt19937 rng{5};

  void run(uint64_t until, uint32_t late) {
    while (pulses.waiting() && alarm < until) {
      now = max2(now, alarm + (late ? rng() % late : 0));
      const int32_t before = pulses.position();
      const StepPulses::Pin pin = pulses.fire(now, alarm);
      if (pin == StepPulses::Pin::DIR) lastDir = now;
      if (pin != StepPulses::Pin::STEP) continue;
      CHECK_EQ(abs(pulses.position() - before), 1);
      CHECK_EQ(pulses.position() > before, pulses.up());
      if (steps++ > 0) {
        shortest = std::min(shortest, now - lastStep);
        longest = std::max(longest, now - lastStep);
      }
      if (lastDir > 0) setup = std::min(setup, now - lastDir);
      lastStep = now;
    }
    now = max2(now, until);
  }
};

TEST(step_pulses_are_even) {
  for (uint32_t hz : {640u, 3200u, 30500u, 61000u}) {
    Pulser p;
    double goal = 0.0;
    for (int ms = 0; ms < 500; ms++) {                       // the control loop: a new goal every millisecond
      goal += hz * 0.001;
      p.pulses.aim(static_cast<int32_t>(goal + hz * 0.0005) + 1, hz, p.now, p.alarm);
      p.run(20000u * static_cast<uint64_t>(ms + 1), 40);     // interrupts up to 2 us late
    }
    const double period = StepPulses::TICKS_HZ / static_cast<double>(hz);
    CHECK_NEAR(p.pulses.position(), 0.5 * hz, 2.0 + hz * 0.0006);
    CHECK_NEAR(p.shortest, period, 100.0);                   // 5 us, 4 % of a full step at 100 mm/s
    CHECK_NEAR(p.longest, period, 100.0);
  }
}

TEST(step_pulses_when_the_loop_is_late) {
  Pulser p;
  double goal = 0.0;
  for (int ms = 0; ms < 2000; ms += 1 + p.rng() % 4) {       // the loop misses up to 3 turns
    goal = 50.0 * ms;
    p.pulses.aim(static_cast<int32_t>(goal), 60000, p.now, p.alarm);
    p.run(20000u * static_cast<uint64_t>(ms + 1), 200);
    CHECK(p.pulses.position() <= static_cast<int32_t>(goal));                  // never past the last goal
    CHECK(!p.pulses.waiting() == (p.pulses.position() == static_cast<int32_t>(goal)));
  }
  CHECK(p.shortest >= StepPulses::MIN_GAP);
}

TEST(step_pulses_turn_around) {
  Pulser p;
  for (int ms = 0; ms < 3000; ms++) {
    p.pulses.aim(static_cast<int32_t>(p.rng() % 81) - 40, 20000 + p.rng() % 400000, p.now, p.alarm);
    p.run(20000u * static_cast<uint64_t>(ms + 1), 60);
  }
  CHECK(p.steps > 10000);
  CHECK(p.shortest >= StepPulses::MIN_GAP);
  CHECK(p.setup >= StepPulses::DIR_SETUP);
  const int32_t rest = p.pulses.position();
  p.pulses.aim(rest + 100, 0, p.now, p.alarm);               // speed 0 stops
  p.run(p.now + 2000000, 0);
  CHECK_EQ(p.pulses.position(), rest);
}

TEST(encoder_counts_turns) {
  std::mt19937 rng(2);
  std::normal_distribution<double> noise(0.0, 1.0);
  Encoder e;
  const double start = 4090.0;
  e.start(static_cast<uint16_t>(start));
  e.setSign(-1);                                  // counts fall while the fingers open
  double angle = start;
  const auto walk = [&](double to, double perMs) {
    while (fabs(angle - to) > 1e-6) {
      angle += to > angle ? fmin(perMs, to - angle) : -fmin(perMs, angle - to);
      const int64_t n = llround(angle + noise(rng));
      CHECK(e.update(static_cast<uint16_t>((n % 4096 + 4096) % 4096)));
    }
  };
  walk(start + 12 * 4096, 45);
  CHECK_NEAR(e.steps(), -12 * 200, 0.3);
  walk(start - 3 * 4096 - 1000, 45);
  CHECK_NEAR(e.steps(), 3 * 200 + 1000 / 20.48, 0.3);
  const float before = e.steps();
  CHECK(!e.update(static_cast<uint16_t>((e.raw() + 2000) % 4096)));      // a bit error on the I2C bus
  CHECK_EQ(e.steps(), before);
}

TEST(encoder_error_table) {
  // Encoder minus motor over one turn, with a known error, noise and uneven sampling.
  std::mt19937 rng(3);
  std::normal_distribution<float> noise(0.0f, 0.05f);
  TurnError truth;
  truth.cosine[0] = 0.6f;
  truth.sine[0] = -0.4f;
  truth.sine[1] = 0.2f;
  truth.cosine[3] = 0.05f;
  TurnFit fit;
  int32_t counts = 1000;
  const auto value = [&](int32_t n) { return truth.at(static_cast<uint16_t>(n & 4095)) - 0.15f + noise(rng); };
  fit.start(counts, value(counts));
  while (!fit.done()) {
    counts += static_cast<int32_t>(5 + rng() % 22);
    fit.add(counts, value(counts));
  }
  CHECK_NEAR(fit.mean(), -0.15, 0.02);
  for (int raw = 0; raw < 4096; raw += 64)
    CHECK_NEAR(fit.error().at(static_cast<uint16_t>(raw)), truth.at(static_cast<uint16_t>(raw)), 0.03);
}

TEST(motor_model) {
  MotorModel m;
  m.setCurrent(1.2f, 1.7f, 0.35f);
  CHECK_NEAR(m.holdTorque, 0.175, 0.001);         // 1.2 A peak is 0.85 A rms in a motor made for 1.7 A
  CHECK_NEAR(m.torque(1.0f), m.holdTorque, 1e-6);
  CHECK_NEAR(m.torque(0.5f), m.holdTorque * 0.7071f, 1e-5);
  CHECK_NEAR(m.torque(-0.5f), -m.torque(0.5f), 1e-6);
  for (float force : {2.0f, 5.0f, 10.0f, 20.0f})
    for (float s : {0.0f, 8.0f, 22.0f}) CHECK_NEAR(m.forceAt(m.leadForForce(force, s), s), force, 0.05);
  CHECK_NEAR(screwArm(), 0.987e-3, 0.002e-3);     // N m per N, mu 0.18
  // 100 N of thrust at closed gives 0.9 x 100 x 26 / (2 x 84 x cos 13.07) N on each pad
  CHECK_NEAR(geo::padForce(100.0f, 0.0f), 14.30, 0.01);
}

TEST(motor_heat) {
  MotorHeat h;
  for (int i = 0; i < 1800 * 1000; i++) h.tick(true, 1.2f, 2.0f);
  CHECK_NEAR(h.rise(), 21.6, 0.3);                                // the heat test of CHARACTERIZATION.md
  for (int i = 0; i < 4 * 3600 * 1000; i++) h.tick(true, 1.2f, 2.0f);
  CHECK_NEAR(h.rise(), 1.2 * 1.2 * 2.0 * 10.0, 0.5);              // steady: power times thermal resistance
  for (int i = 0; i < 4 * 3600 * 1000; i++) h.tick(false, 1.2f, 2.0f);
  CHECK_NEAR(h.rise(), 0.0, 0.5);
}

TEST(settings_storage) {
  Memory m;
  Settings s;
  CHECK(!s.load(m));
  CHECK_EQ(s[S_ID], 9);
  CHECK(!s.set(S_ID, 0));
  CHECK(!s.set(S_ID, 248));
  CHECK(!s.set(S_COUNT, 1));
  CHECK(!s.set(-1, 1));
  CHECK(s.set(S_ID, 12));
  CHECK(s.set(S_AMPS, 1700));
  CHECK(s.save(m));
  Settings t;
  CHECK(t.load(m));
  CHECK_EQ(t[S_ID], 12);
  CHECK_EQ(t[S_AMPS], 1700);
  const Bytes good = m.data["settings"];
  for (size_t i = 0; i < good.size(); i++) {                // any damaged byte: standard settings
    m.data["settings"] = good;
    m.data["settings"][i] ^= 0x10;
    CHECK(!t.load(m));
    CHECK_EQ(t[S_ID], 9);
  }
  Bytes older(good.begin(), good.begin() + 4 + 2 * 5);      // written by an older firmware with 5 settings
  older[2] = 5;
  m.data["settings"] = withCrc(older);
  CHECK(t.load(m));
  CHECK_EQ(t[S_ID], 12);
  CHECK_EQ(t[S_AMPS], 1200);
  for (int i = 0; i < S_COUNT; i++) {
    CHECK(SETTINGS[i].standard >= SETTINGS[i].min && SETTINGS[i].standard <= SETTINGS[i].max);
    CHECK_EQ(Settings::find(SETTINGS[i].name), i);
  }
}

TEST(tmc2209_messages) {
  uint8_t out[8];
  tmc::readMessage(0, tmc::GCONF, out);
  CHECK_EQ(text(Bytes(out, out + 4)), "05 00 00 48");
  tmc::writeMessage(3, tmc::IHOLD_IRUN, 0x00011A1A, out);
  CHECK_EQ(text(Bytes(out, out + 7)), "05 03 90 00 01 1A 1A");
  CHECK_EQ(out[7], tmc::crc(out, 7));
  uint8_t reply[8] = {0x05, 0xFF, 0x02, 0, 0, 0, 7, 0};
  reply[7] = tmc::crc(reply, 7);
  uint32_t value = 0;
  CHECK(tmc::parseReply(reply, tmc::IFCNT, value));
  CHECK_EQ(value, 7u);
  reply[6] = 8;
  CHECK(!tmc::parseReply(reply, tmc::IFCNT, value));
  for (float amps : {0.5f, 1.2f, 1.7f, 2.4f}) {
    const tmc::Config c = tmc::config(amps);
    const float range = c.chopconf & 1u << 17 ? 0.18f : 0.325f;            // data sheet: I = (CS + 1) / 32 x V / (R + 0.02)
    const float peak = static_cast<float>((c.iholdIrun >> 8 & 31) + 1) / 32.0f * range / 0.13f;
    CHECK_NEAR(peak, amps, 0.04 * amps + 0.02);
    CHECK_EQ(c.iholdIrun >> 8 & 31, c.iholdIrun & 31);                     // no current drop at standstill
    CHECK_EQ(c.chopconf >> 24 & 15, 4u);                                   // 1/16
  }
}

TEST(text_numbers) {
  const auto f = [](float v, int decimals) {
    Line l;
    return std::string(l.f(v, decimals).str());
  };
  CHECK_EQ(f(12.345f, 2), "12.35");
  CHECK_EQ(f(-0.05f, 2), "-0.05");
  CHECK_EQ(f(0.004f, 2), "0.00");
  CHECK_EQ(f(3.0f, 0), "3");
  CHECK_EQ(f(-7.6f, 0), "-8");
  CHECK_EQ(f(99.995f, 1), "100.0");
  Line l;
  CHECK_EQ(std::string(l.n(-2147483647L).s(" ").n(0).pad(20).s("x").str()), "-2147483647 0       x");
  Line big;
  for (int i = 0; i < 100; i++) big.s("abcdef");
  CHECK(strlen(big.str()) < 200);
}
