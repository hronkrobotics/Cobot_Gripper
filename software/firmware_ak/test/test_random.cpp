// Rubbish on both ports, and a million random commands.
#include <random>

#include "rig.h"

namespace {
std::mt19937 random_;                           // every test and every round sets its own start, so that each of them can run alone
int pick(int n) { return static_cast<int>(random_() % static_cast<unsigned>(n)); }
}  // namespace

TEST(random_garbage_on_both_ports_does_nothing) {
  random_.seed(11);
  Rig r;
  r.run(100);
  const auto before = r.read(4000, 4);
  for (int i = 0; i < 2000000; i++) {
    // Pure noise finds no request at all, so many bytes are ones that a request could begin with.
    static const uint8_t LIKELY[] = {9, 3, 4, 6, 16, 23, 0, 1, 2, 4, 0x03, 0xE8, 0x04, 0x4C, 0xB0, 0x12, 0x37, 0x0F, 0xA0};
    const uint8_t b = pick(2) ? LIKELY[pick(sizeof LIKELY)] : static_cast<uint8_t>(random_());
    if (i % 2) r.brain->bus.receive(b, static_cast<uint32_t>(i) * 87);
    else r.brain->console.receive(b);
    if (i % 16 == 0) { uint8_t reply[app::RTU_MAX]; r.brain->bus.poll(static_cast<uint32_t>(i) * 87, reply); }
    if (i % 1000 == 0) { r.step(); r.screen().lines.clear(); r.screen().sent.clear(); }
  }
  r.run(100);
  CHECK_EQ(r.m.sent, 0u);
  CHECK(r.board.saves == 0);
  CHECK(r.read(2009, 1).empty() || r.state() == 0);                   // the first request may drown in the noise before it
  CHECK_EQ(r.read(2000, 16).size(), 16u);
  CHECK(r.read(4000, 4) == before);
  r.type("");
  r.type("status");
  CHECK(r.screen().shows("needs homing"));
}

TEST(random_damage_of_good_messages_is_always_noticed) {
  random_.seed(12);
  Rig r;
  int answered = 0;
  for (const Bytes& good : {writeFrame(1000, {0x0900, 255, 0xFFFF}), writeFrame(1200, {4663, 1}), writeFrame(4000, {5, 0, 20, 50})})
    for (int i = 0; i < 100000; i++) {
      Bytes b = good;
      const int from = pick(static_cast<int>(8 * b.size())), length = 1 + pick(16);            // a burst of up to 16 bits
      bool changed = false;
      for (int k = from; k < from + length && k < static_cast<int>(8 * b.size()); k++)
        if (k == from || pick(2)) { b[k / 8] ^= static_cast<uint8_t>(1 << (k % 8)); changed = true; }
      if (changed) answered += !r.exchange(b).empty();
      r.exchange(Bytes(3, 0));                                         // a gap
      r.exchange({});
      r.exchange(Bytes{});
      if (i % 50 == 0) r.step();
    }
  CHECK_EQ(answered, 0);
  CHECK_EQ(r.m.sent, 0u);
  CHECK_EQ(r.board.saves, 0);
}

// The rules that must hold whatever anybody sends, checked after every command.
TEST(random_million_commands_without_a_wrong_state) {
  constexpr int COUNT = 1000000, ROUNDS = 20, FIRST_SEED = 100;
  double worst = 0, overMs = 0, allMs = 0, push = 0;
  int homings = 0, ready = 0, grips = 0, resets = 0, faults = 0, kinds[16] = {};
  for (int round = 0; round < ROUNDS; round++) {
    const int link = round % 3;
    random_.seed(FIRST_SEED + round);
    Rig r(worldOf(link));
    r.m.w.steps = 10;
    int last = 0, named = link + 1;
    // The first command after a gap is a few ms old: only the current limit in the motor counts in these ms, see test_grip.cpp.
    const auto comesBack = [&r] { const double before = r.m.overLimit, pushed = r.m.overPush; r.run(10); r.m.overLimit = before; r.m.overPush = pushed; };
    for (int i = 0; i < COUNT / ROUNDS; i++) {
      const auto any = [] { return static_cast<uint16_t>(pick(4) ? pick(300) : pick(65536)); };
      const auto byte = [] { return static_cast<uint16_t>(pick(256)); };
      bool homeSent = false, restarted = false;
      const double pushed = r.m.overPush;
      const uint32_t above = r.m.overMs;
      if (i % 250 == 0 && (round > 1 || i > 5000)) {                  // now and then somebody repairs everything
        r.m.canUp = true;
        r.m.motorFault = 0;
        comesBack();
        r.m.w.boardCelsius = 40;
        if (named != link + 1) { r.write(1000, {0}); r.run(50); r.m.overPush = pushed; r.m.overMs = above; }      // ends a homing under a wrong name, see below
        if (r.bits(regs::HOMING_NEEDED)) { r.m.w.part = -1; named = link + 1; r.home(named); homeSent = true; homings++; }
        else for (int k = 0; k < 90 && r.state() != 2; k++) { if (k % 30 == 0) r.activate(); else r.busy(100); }
      }
      switch (pick(4) ? 100 : pick(200)) {                             // three of four commands are moves
        case 0: r.write(1000, {0}); break;
        case 1: r.write(1000, {0}); r.write(1000, {256}); break;
        case 2: r.write(1000, {static_cast<uint16_t>(pick(65536))}); break;
        case 3: r.m.canUp = false; break;
        case 4: r.m.motorFault = static_cast<uint8_t>(pick(256)); break;
        case 5: r.m.motorFault = 0; break;
        case 6: if (pick(5) == 0) { r.m.cutPower(); r.run(pick(60)); r.m.restorePower(); comesBack(); } break;
        case 7: if (pick(10) == 0) { const int name = 1 + pick(3); homeSent = true; r.write(1000, {0}); if (r.write(1200, {4663, static_cast<uint16_t>(name)}) == 0) named = name; homings++; } break;
        case 8: if (pick(5) == 0) { r.reset(); restarted = true; resets++; } break;
        case 9: r.m.w.boardCelsius = 40 + pick(60); break;
        case 10: r.write(1000, {0x1900}); break;
        case 11: r.type("off"); break;
        default:
          switch (pick(20)) {
            case 0: r.write(1000, {256}); break;
            case 1: r.write(static_cast<uint16_t>(1001 + pick(7)), {any()}); break;
            case 2: { const uint16_t to = any(); if (to != 1000) r.write(to, {any(), any()}); break; }
            case 3: r.write(static_cast<uint16_t>(4000 + pick(4)), {any()}); break;
            case 4: r.read(static_cast<uint16_t>(pick(5000)), static_cast<uint16_t>(pick(30))); break;
            case 5: r.m.w.part = pick(3) ? std::min(static_cast<double>(pick(140)), r.m.opening()) : -1; break;      // a part never pushes the fingers apart
            case 6:                                                    // now and then wait until something is really gripped
              if (pick(4)) break;
              r.move(0, 100, 20 + pick(81), std::max(r.m.w.part, 0.0));
              r.busy(1000);
              break;
            case 7: { static const char* TEXT[] = {"on", "stop", "goto 30", "grip 40", "status", "goto 140 125 90", "log 0", "set current 10"}; r.type(TEXT[pick(8)]); break; }
            case 8: r.pressed = pick(2) != 0; break;
            case 9: case 10: case 11: case 12: r.write(1000, {0x0900, byte(), static_cast<uint16_t>(pick(65536))}); break;
            default: r.move(pick(141), 10 + pick(116), 5 + pick(96), pick(141));
          }
      }
      if (pick(60) == 0) r.busy(pick(1200)); else r.run(1 + pick(3));  // sometimes long enough to arrive somewhere
      r.screen().lines.clear();

      const auto s = r.read(2000, 16);
      if (s.size() != 16) { CHECK(s.size() == 16); return; }
      // Homed under a wrong name it may press the closed fingers for a second as the other hand allows it. All fingers share that, and the
      // limit here is the one of a single finger. test_direction.cpp and test_olga.cpp look at these cases.
      if (named != link + 1 && s[14] == 0) { r.m.overPush = pushed; r.m.overMs = above; }
      const auto bit = [&s](const regs::Bits& b) { return b.get(s[b.address - 2000]); };
      const int state = s[9], sta = static_cast<int>(bit(regs::gSTA)), obj = static_cast<int>(bit(regs::gOBJ)), fault = static_cast<int>(bit(regs::gFLT));
      CHECK(state <= 6);
      CHECK((state == 2) == (sta == 3));
      CHECK((state == 1 || state == 3) == (sta == 1));
      CHECK(obj == 0 || (sta == 3 && bit(regs::gGTO)));               // never "arrived" or "holds" without a command
      CHECK(obj != 2 || bit(regs::HOLDING));
      CHECK(state != 2 || !bit(regs::HOMING_NEEDED));                 // ready only after a homing,
      CHECK(state != 2 || s[14] == link + 1);                         // and never as another hand
      CHECK(state != 6 || fault != 0);
      CHECK((s[3] == 65535) == ((s[2] >> 8) == 0));
      CHECK(s[14] <= 3 && (s[14] == 0) == (bit(regs::HOMING_NEEDED) == 1));
      CHECK(!bit(regs::gGTO) || sta == 3);
      CHECK(s[3] == 65535 || s[3] <= 1500);
      CHECK(s[5] <= 9);
      if (state == 3 && last != 3) CHECK(homeSent);                    // a homing only after its own message
      if (restarted) CHECK(state == 0 && sta == 0);                    // nothing goes on by itself after a restart
      last = state;
      ready += state == 2;
      grips += obj == 2;
      faults += state == 6;
      kinds[fault & 15]++;
    }
    overMs += r.m.overMs;
    allMs += r.m.now;
    worst = std::fmax(worst, r.m.overLimit);
    push = std::fmax(push, r.m.overPush);
  }
  // Commands that turn around within a few ms, bent fingers that spring back, a motor fault that ends while the springs slam the fingers
  // shut: then a command that is 3 ms old does not fit any more, and the motor gives more than the limit until the next one.
  // What the parts feel of that is the push, N m x s: a move at full speed ends with 0.017 to 0.025 in the rotor alone.
  note("torque more than 0.15 N m over the limit: %.0f ms of %.0f s, at most %.2f N m, the longest push %.4f N m s", overMs, allMs / 1000, worst, push);
  // The peaks are pure braking for 1 to 3 ms. How high they stand over the limit depends on the limit of the drawing: the motor itself ends at 2.6 N m.
  CHECK(worst < 1.0 && push < 0.010 && overMs < allMs * 1e-4);
  CHECK(ready > COUNT / 3 && grips > COUNT / 100 && faults > COUNT / 50);
  note("%d commands: ready after %d, holding a part after %d, in a fault after %d, %d homings, %d restarts", COUNT, ready, grips, faults, homings, resets);
  note("fault 5: %d, 7: %d, 8: %d, 9: %d, 10: %d, 11: %d, 12: %d, 13: %d, 14: %d, 15: %d", kinds[5], kinds[7], kinds[8], kinds[9], kinds[10], kinds[11], kinds[12], kinds[13], kinds[14], kinds[15]);
}
