// Registers, homing with a type, stored data, power cuts, robot silent, text commands, button: the whole firmware in a simulation.
#include <random>

#include "rig.h"

using regs::Detail;

namespace {
const char* const HAND[] = {"rail", "link", "iris"};
int d(Detail x) { return static_cast<int>(x); }
std::string hexText(const Bytes& b) {
  std::string s;
  char t[4];
  for (uint8_t x : b) { snprintf(t, sizeof t, "%02X ", x); s += t; }
  if (!s.empty()) s.pop_back();
  return s;
}
Bytes hex(const char* text) {
  Bytes b;
  for (const char* p = text; *p;) { b.push_back(static_cast<uint8_t>(strtoul(p, const_cast<char**>(&p), 16))); while (*p == ' ') p++; }
  return b;
}
}  // namespace

// ---- Modbus --------------------------------------------------------------------------------------------------------
TEST(modbus_published_frames_on_the_real_registers) {
  CHECK_EQ(app::crc16(reinterpret_cast<const uint8_t*>("123456789"), 9), 0x4B37);
  Rig r;
  CHECK(r.home(1));
  const auto x = [&r](const char* request) { return hexText(r.exchange(hex(request))); };
  // The bytes that drivers for common two-finger grippers send, and the replies that were published for them
  CHECK_EQ(x("09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30"), "09 10 03 E8 00 03 01 30");
  r.run(20);
  CHECK_EQ(x("09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1"), "09 10 03 E8 00 03 01 30");
  CHECK_EQ(x("09 04 07 D0 00 01 30 0F"), "09 04 02 11 00 54 A1");                          // activating
  r.busy(9000);
  CHECK_EQ(x("09 04 07 D0 00 01 30 0F"), "09 04 02 31 00 4D 61");                          // activated
  CHECK_EQ(x("09 10 03 E8 00 03 06 09 00 00 00 FF FF 72 19"), "09 10 03 E8 00 03 01 30");  // open
  CHECK_EQ(x("09 03 07 D0 00 01 85 CF").substr(0, 14), "09 03 02 39 00");
  r.wait();
  CHECK_EQ(r.get(2000), 0xF900);
  CHECK_EQ(r.get(2002) >> 8, 3);
  r.m.w.part = 60;
  CHECK_EQ(x("09 10 03 E8 00 03 06 09 00 00 FF FF FF 42 29"), "09 10 03 E8 00 03 01 30");  // close
  CHECK_EQ(r.get(2000), 0x3900);
  r.wait();
  CHECK_EQ(r.get(2000), 0xB900);
  CHECK_EQ(x("09 10 03 E9 00 02 04 60 E6 3C C8 EC 7C"), "09 10 03 E9 00 02 91 30");        // position, speed, force
  CHECK_EQ(r.get(1002), 0x3CC8);
}

TEST(modbus_error_replies) {
  Rig r;
  const auto error = [&r](const Bytes& request) {
    const Bytes a = r.exchange(request);
    CHECK(a.empty() || app::crc16(a.data(), a.size()) == 0);
    return a.size() == 5 && a[1] == (request[1] | 0x80) ? static_cast<int>(a[2]) : a.empty() ? -1 : 0;
  };
  CHECK_EQ(error(readFrame(2000, 16)), 0);
  CHECK_EQ(error(readFrame(2000, 17)), 2);
  CHECK_EQ(error(readFrame(1999, 1)), 2);
  CHECK_EQ(error(readFrame(65535, 2)), 2);
  CHECK_EQ(error(readFrame(2000, 0)), 3);
  CHECK_EQ(error(readFrame(2000, 126)), 3);
  CHECK_EQ(error(writeFrame(2000, {1})), 2);                          // status cannot be written
  CHECK_EQ(error(writeFrame(1100, {500, 60, 300})), 3);               // not the whole block
  CHECK_EQ(error(writeFrame(1100, {1501, 60, 300, 0})), 3);
  CHECK_EQ(error(writeFrame(1100, {500, 60, 300, 0})), 6);            // not active
  CHECK_EQ(error(writeFrame(1200, {4663})), 3);
  CHECK_EQ(error(writeFrame(1200, {4662, 1})), 3);
  CHECK_EQ(error(writeFrame(1200, {4663, 4})), 3);
  CHECK_EQ(error(writeFrame(4000, {9, 1250, 10, 201})), 3);
  CHECK_EQ(error(writeFrame(4003, {100, 1})), 2);
  CHECK_EQ(error(withCrc({9, 6, 0x03, 0xE8, 0, 0})), 0);
  CHECK_EQ(error(withCrc({9, 5, 0x03, 0xE8, 0, 0})), -1);             // unknown function: no reply
  CHECK_EQ(error(readFrame(2000, 1, 3, 8)), -1);                      // another slave
  CHECK_EQ(error(readFrame(2000, 1, 3, 0)), -1);
  Bytes damaged = readFrame(2000, 1);
  damaged[4] ^= 1;
  CHECK_EQ(error(damaged), -1);
  // Function 23: neither half happens if one is not possible
  CHECK_EQ(error(withCrc({9, 23, 0x07, 0xCF, 0, 1, 0x0F, 0xA1, 0, 1, 2, 0x03, 0xE8})), 2);
  CHECK_EQ(r.get(4001), 1250);
  CHECK_EQ(error(withCrc({9, 23, 0x0F, 0xA1, 0, 1, 0x0F, 0xA1, 0, 1, 2, 0x03, 0xE8})), 0);
  CHECK_EQ(r.get(4001), 1000);
  CHECK_EQ(r.state(), 0);
  CHECK_EQ(r.m.sent, 0u);
}

TEST(modbus_same_on_usb_and_mixed_with_text) {
  Rig r;
  for (uint8_t b : readFrame(2000, 16)) r.brain->console.receive(b);
  CHECK_EQ(hexText(r.screen().sent), hexText(r.exchange(readFrame(2000, 16))));
  r.screen().sent.clear();
  for (const char* p = "half a li"; *p; p++) r.brain->console.receive(static_cast<uint8_t>(*p));
  for (uint8_t b : readFrame(2015, 1)) r.brain->console.receive(b);
  CHECK_EQ(r.screen().sent.size(), 7u);
  CHECK(r.screen().lines.empty());
  r.type("status");
  CHECK(r.screen().shows("state") && r.screen().shows("needs homing"));
}

// ---- the rules of common two-finger grippers with Modbus RTU --------------------------------------------------------
TEST(registers_after_power_on_a_robot_that_just_goes_on_talking_starts_nothing) {
  Rig r;
  CHECK(r.home(1));
  r.m.cutPower();
  r.run(500);
  r.m.restorePower();
  r.reset();
  r.m.sent = 0;
  for (int i = 0; i < 30; i++) { CHECK_EQ(r.write(1000, {0x0900, 255, 0xFFFF}), 0); r.run(100); }
  CHECK_EQ(r.m.sent, 0u);
  CHECK_EQ(r.fault(), 7);
  CHECK_EQ(r.bits(regs::gSTA), 0u);
  CHECK_EQ(r.get(2003), 65535);
  r.write(1000, {0, 0, 0});
  CHECK_EQ(r.fault(), 0);
  r.write(1000, {0x0900, 0, 0xFF80});          // go is kept until it is active
  CHECK_EQ(r.fault(), 5);
  CHECK_EQ(r.get(2000), 0x1100);
  r.busy(9000);
  CHECK_EQ(r.get(2000), 0xF900);
  CHECK_NEAR(r.m.opening(), 140, 1);
}

TEST(registers_both_ways_to_move_agree) {
  for (int link : {0, 1}) {
    Rig r(worldOf(link));
    CHECK(r.home(link + 1));
    CHECK_EQ(r.get(2014), link + 1);
    CHECK_EQ(r.move(50, 60, 30), 0);
    CHECK_EQ(r.bits(regs::gOBJ), 0u);
    CHECK_EQ(r.get(1000), 0x0900);
    CHECK_NEAR(r.get(1001), 149, 1);
    r.wait();
    CHECK_NEAR(r.opening(), 50, 0.3);
    CHECK_EQ(r.reason(), 1);
    CHECK_EQ(r.bits(regs::gOBJ), 3u);
    CHECK_NEAR(static_cast<int16_t>(r.get(2008)) * 0.1, regs::tipShift(static_cast<regs::GripperType>(link + 1), 50), 0.11);
    r.write(1001, {3});                        // only the position, as a byte
    r.wait();
    CHECK_NEAR(r.opening(), 140, 0.5);
    CHECK_EQ(r.get(1100), 1400);
    r.m.w.part = 40;
    CHECK_EQ(r.move(0, 60, 30, 40), 0);
    r.wait();
    CHECK_EQ(r.bits(regs::gOBJ), 2u);
    CHECK_EQ(r.reason(), 2);
    CHECK_NEAR(r.get(2004) * 0.1, 30, 3);
    CHECK_NEAR(r.m.padForce, 30, 4);
    CHECK_EQ(r.move(0, 60, 60, 40), 0);        // more force
    r.busy(100);
    CHECK_EQ(r.bits(regs::gOBJ), 2u);
    r.busy(1000);
    CHECK_NEAR(r.m.padForce, 60, 6);
    r.write(1000, {0x1000 | 0x0100 | 0x2000}); // automatic release, open
    CHECK_EQ(r.fault(), 11);
    CHECK_EQ(r.bits(regs::gSTA), 0u);
    r.busy(9000);
    CHECK_EQ(r.fault(), 15);
    CHECK_NEAR(r.m.opening(), 140, 1);
  }
}

TEST(registers_stop_only_when_told) {
  Rig r;
  CHECK(r.home(1));
  r.move(0, 20, 30);
  r.busy(500);
  r.write(1000, {256});
  CHECK_EQ(r.reason(), 5);
  CHECK_EQ(r.bits(regs::gGTO), 0u);
  const double at = r.m.opening();
  r.busy(2000);
  CHECK_NEAR(r.m.opening(), at, 1);
}

TEST(force_scale_corrects_what_is_asked_and_shown) {
  Rig r;
  CHECK(r.home(1));
  CHECK_EQ(r.write(4003, {80}), 6);            // active: not now
  r.write(1000, {0});
  CHECK_EQ(r.write(4003, {80}), 0);
  r.m.w.torqueScale = 0.8;                     // the motor is weaker than its data sheet
  r.m.w.part = 60;
  r.write(1000, {256});
  r.busy(9000);
  r.move(140, 100, 30);
  r.wait();
  r.move(0, 100, 50);
  r.wait();
  CHECK_NEAR(r.get(2004) * 0.1, 50, 4);
  note("motor 20 %% weaker, scale 80 %%: asked 50 N, real %.1f N, shown %.1f N", r.m.padForce, r.get(2004) * 0.1);
}

// ---- type and homing -----------------------------------------------------------------------------------------------
TEST(type_is_set_only_by_a_good_homing) {
  for (int link : {0, 1, 2}) {
    Rig r(worldOf(link));
    CHECK_EQ(r.get(2014), 0);
    r.run(100);
    r.write(1000, {0});
    r.write(1000, {256});
    CHECK_EQ(r.fault(), 13);
    CHECK_EQ(r.detail(), d(Detail::NOT_HOMED));
    CHECK_EQ(r.write(1200, {4663, 1}), 6);     // rACT is still 1
    for (int other : {0, 1, 2}) {                     // the wrong ones
      if (other == link) continue;
      CHECK(!r.home(other + 1));
      CHECK_EQ(r.fault(), 13);
      CHECK(sim::saysWrongHand(static_cast<grip::Detail>(r.detail()), r.m.g(), *worldOf(other).gripper));
      CHECK_EQ(r.get(2014), 0);
      CHECK(r.board.flash.count("homing") == 0);
    }
    CHECK(r.home(link + 1));
    CHECK_EQ(r.get(2014), link + 1);
    CHECK_EQ(r.bits(regs::HOMING_NEEDED), 0u);
    r.reset();                                 // the board starts again: type and homing are still there
    CHECK_EQ(r.get(2014), link + 1);
    r.busy(300);
    r.activate();
    r.busy(8000);
    CHECK_EQ(r.state(), 2);
    CHECK_NEAR(r.opening(), (link == 1) ? 140 : r.m.g().meetAt, 0.6);            // link was parked. The springs have closed rail
    CHECK_EQ(r.write(1200, {4663, 1}), 6);     // not while it is active
    r.write(1000, {0});
    r.write(1200, {4663, static_cast<uint16_t>(link + 1)});
    r.busy(1000);
    r.write(1000, {0});                        // canceled: the old one is gone too
    r.reset();
    CHECK_EQ(r.get(2014), 0);
  }
}

TEST(homing_with_a_part_between_the_fingers_is_refused) {
  for (int link : {0, 1, 2})
    for (double part : {8.0, 25.0, 60.0, 120.0}) {
      sim::World w = worldOf(link);
      w.part = part;
      Rig r(w, part + 1);
      CHECK(!r.home(link + 1));
      CHECK_EQ(r.fault(), 13);
      // The start is made for closed fingers. On a wide part the springs pull harder, then the hand does not open at all.
      CHECK(r.detail() == d(Detail::PADS_NOT_FOUND) || (part > 50 && r.detail() == d(Detail::WRONG_WAY)));
      CHECK_EQ(r.get(2014), 0);
      CHECK_EQ(r.get(2003), 65535);
    }
}

TEST(homing_needs_the_motor) {
  Rig r;
  CHECK(r.home(1));
  r.m.canUp = false;
  r.run(500);
  r.write(1000, {0});
  CHECK_EQ(r.write(1200, {4663, 1}), 0);
  CHECK_EQ(r.fault(), 13);
  CHECK_EQ(r.detail(), d(Detail::MOTOR_SILENT));
  CHECK(r.board.flash.count("homing") == 1);   // it never started, so the old one is still good
}

TEST(any_motor_id_works) {
  sim::World w;
  w.id = 104;
  Rig r(w);
  CHECK(r.home(1));
  CHECK_EQ(static_cast<int>(r.app().look().motorId), 104);
}

// ---- flash ---------------------------------------------------------------------------------------------------------
TEST(corrupted_flash_is_never_used) {
  Rig r;
  CHECK_EQ(r.write(4000, {9, 2000, 12, 110}), 0);
  CHECK(r.home(1));
  r.write(1000, {0});
  const auto good = r.board.flash;
  int cases = 0;
  for (const char* key : {"settings", "homing"})
    for (size_t bit = 0; bit < 8 * good.at(key).size(); bit++) {
      r.board.flash = good;
      r.board.flash[key][bit / 8] ^= static_cast<uint8_t>(1 << (bit % 8));
      r.reset();
      CHECK_EQ(r.get(2014), std::string(key) == "homing" ? 0 : 1);
      CHECK_EQ(r.get(4001), std::string(key) == "settings" ? 1250 : 2000);
      CHECK(r.app().look().damaged);
      cases++;
    }
  std::mt19937 random(3);
  for (int i = 0; i < 5000; i++) {             // rubbish of any length
    r.board.flash["homing"].resize(random() % 60);
    r.board.flash["settings"].resize(random() % 30);
    for (auto& f : r.board.flash) for (uint8_t& b : f.second) b = static_cast<uint8_t>(random());
    r.reset();
    CHECK_EQ(r.get(2014), 0);
    CHECK_EQ(r.get(4001), 1250);
    cases++;
  }
  note("%d kinds of damage, none was used", cases);
}

TEST(flash_that_refuses_to_store) {
  Rig r;
  r.board.broken = true;
  CHECK_EQ(r.write(4001, {500}), 6);
  CHECK_EQ(r.get(4001), 1250);
  r.run(100);
  CHECK_EQ(r.write(1200, {4663, 1}), 6);       // the old homing cannot be deleted
  r.board.broken = false;
  r.write(1000, {0});
  r.run(100);
  CHECK_EQ(r.write(1200, {4663, 1}), 0);
  r.busy(1000);
  r.board.broken = true;
  for (int i = 0; i < 200 && r.bits(regs::gSTA) == 1; i++) r.busy(100);
  CHECK_EQ(r.fault(), 13);                     // a homing that is gone after power off does not count
  CHECK_EQ(r.get(2014), 0);
}

TEST(settings_are_stored_at_once) {
  Rig r;
  CHECK_EQ(r.write(4000, {17, 0, 20, 90}), 0);
  CHECK(!r.exchange(readFrame(2000, 1)).empty());                     // the new id waits for the next power on
  r.reset();
  CHECK(r.read(4000, 4) == (std::vector<uint16_t>{17, 0, 20, 90}));
  CHECK_EQ(static_cast<int>(r.app().slaveId()), 17);
}

// ---- things that go wrong ------------------------------------------------------------------------------------------
TEST(power_cut_while_holding) {
  for (int link : {0, 1, 2}) {
    Rig r(worldOf(link));
    CHECK(r.home(link + 1));
    r.put(60);
    r.move(0, 60, 60);
    r.wait();
    CHECK_EQ(r.bits(regs::HOLDING), 1u);
    r.m.cutPower();
    r.run(200);
    const double left = r.m.padForce;
    CHECK(left > (link == 2 ? 5 : 25));
    CHECK_EQ(r.fault(), 10);
    r.reset();                                 // the board has lost its power too
    r.m.restorePower();
    r.m.sent = 0;
    for (int i = 0; i < 30; i++) { r.write(1000, {0x0900, 0, 0xFFFF}); r.run(100); }          // the robot still says "open"
    CHECK_EQ(r.m.sent, 0u);
    CHECK_NEAR(r.m.padForce, left, 0.5);
    r.write(1000, {0});
    r.write(1000, {256});
    r.busy(500);
    CHECK_EQ(r.state(), 2);
    CHECK_EQ(r.bits(regs::HOLDING), 1u);       // takes the grip over
    CHECK_EQ(r.bits(regs::gGTO), 0u);
    CHECK_NEAR(r.m.padForce, left, 3);
    note("%s: %.0f N on each finger after the power cut", HAND[link], left);
  }
}

TEST(robot_silent) {
  Rig r;
  CHECK(r.home(1));
  r.move(135, 100, 30);
  r.wait();
  r.move(0, 10, 30);
  r.busy(3000);                                // only reading keeps it going
  CHECK_EQ(r.bits(regs::gGTO), 1u);
  r.run(1500);
  CHECK_EQ(r.fault(), 9);                      // this read does not hide it
  CHECK_EQ(r.fault(), 9);
  CHECK_EQ(r.reason(), 7);
  CHECK_EQ(r.bits(regs::gGTO), 0u);
  CHECK_EQ(r.bits(regs::gOBJ), 0u);
  const double at = r.m.opening();
  r.run(3000);
  CHECK_NEAR(r.m.opening(), at, 0.5);
  CHECK(at > 42);                              // else the part below would appear inside the fingers
  r.m.w.part = 40;
  r.write(1000, {0x0900});                     // the next command goes on
  CHECK_EQ(r.fault(), 0);
  r.wait();
  CHECK_EQ(r.bits(regs::gOBJ), 2u);
  r.run(5000);
  CHECK_EQ(r.fault(), 9);
  CHECK_EQ(r.bits(regs::gOBJ), 2u);            // a grip stays a grip
  CHECK_NEAR(r.m.padForce, 30, 4);
  // Silent while homing: it ends with a fault
  r.m.w.part = -1;
  r.write(1000, {0});
  r.write(1200, {4663, 1});
  r.run(2500);
  CHECK_EQ(r.fault(), 9);
  CHECK_EQ(r.state(), 6);
}

TEST(can_cable_cut_while_moving_and_while_holding) {
  for (bool holding : {false, true}) {
    Rig r;
    CHECK(r.home(1));
    if (holding) r.m.w.part = 60;
    r.move(0, 40, 40);
    if (holding) r.wait(); else r.busy(300);
    r.m.canUp = false;
    r.busy(500);
    CHECK_EQ(r.fault(), 12);
    CHECK_EQ(r.detail(), d(Detail::MOTOR_SILENT));
    CHECK_EQ(r.get(2003), 65535);
    CHECK_EQ(r.bits(regs::HOLDING), 0u);       // the springs hold it, but nobody measures that any more
    CHECK_EQ(r.get(2004), 0);
    r.m.canUp = true;
    r.busy(3000);
    CHECK_EQ(r.fault(), 12);                   // stays until somebody acts
    if (holding) CHECK_NEAR(r.m.padForce, 40, 5);
    r.write(1000, {0});
    r.write(1000, {256});
    r.busy(9000);
    CHECK_EQ(r.state(), 2);
  }
}

// The four below were found by software/day, where the robot programs drive this firmware.
TEST(motor_that_starts_later_than_the_board) {
  for (int late : {10, 500, 2500, 6000}) {
    Rig r;
    CHECK(r.home(1));
    r.m.cutPower();
    r.run(2000);                               // the fingers snap shut
    r.m.restorePower();
    r.m.canUp = false;
    r.reset();
    r.run(5);
    r.write(1000, {0});
    r.write(1000, {256});
    CHECK_EQ(r.bits(regs::gSTA), 1u);          // waits for it
    r.busy(late);
    r.m.canUp = true;
    r.busy(500);
    CHECK_EQ(r.state(), late < 3000 ? 2 : 6);
    if (late > 3000) CHECK_EQ(r.detail(), d(Detail::MOTOR_SILENT));
  }
}

TEST(slow_feedback_of_a_late_motor_is_noticed) {
  Rig r;
  CHECK(r.home(1));
  r.m.canUp = false;
  r.m.w.feedbackEvery = 10;
  r.run(9000);                                 // the springs close the fingers
  r.reset();
  r.write(1000, {0});
  r.write(1000, {256});
  r.m.canUp = true;
  r.busy(1000);
  CHECK_EQ(r.detail(), d(Detail::SLOW_FEEDBACK));
}

TEST(lost_part_after_an_activation_or_a_stop_shows_as_a_move) {
  for (bool stop : {false, true}) {
    Rig r;
    CHECK(r.home(1));
    r.m.w.part = 60;
    r.move(0, 40, 40);
    r.wait();
    if (stop) r.write(1000, {256}); else r.activate();
    CHECK_EQ(r.bits(regs::HOLDING), 1u);
    CHECK_EQ(r.bits(regs::gGTO), 0u);
    r.m.w.part = -1;
    r.busy(300);
    CHECK_EQ(r.bits(regs::gGTO), 1u);
    CHECK_EQ(r.bits(regs::gOBJ), 0u);
    CHECK_EQ(r.bits(regs::PART_LOST), 1u);
    r.busy(3000);
    CHECK_EQ(r.bits(regs::gOBJ), 3u);
    CHECK_EQ(r.get(1100), 0);
    r.write(1000, {256});                      // and a stop stays a stop
    r.busy(500);
    CHECK_EQ(r.bits(regs::gGTO), 0u);
  }
}

TEST(release_that_is_done_says_so_also_after_a_silence) {
  Rig r;
  CHECK(r.home(1));
  r.write(1000, {0x3100});
  r.busy(6000);
  CHECK_EQ(r.fault(), 15);
  r.run(3000);
  CHECK_EQ(r.fault(), 15);
}

TEST(hot_driver_refuses_to_close) {
  Rig r;
  CHECK(r.home(1));
  r.m.w.boardCelsius = 86;
  r.busy(50);
  CHECK_EQ(r.fault(), 8);
  CHECK_EQ(r.move(20, 50, 30), 6);
  CHECK_EQ(r.move(120, 50, 30), 0);
  r.wait();
  CHECK_NEAR(r.opening(), 120, 0.5);
  r.write(1000, {0x0900, 255, 0x80FF});
  r.run(2);
  CHECK_EQ(r.bits(regs::gGTO), 0u);
  CHECK_EQ(r.reason(), 9);
}

TEST(clock_overflow_after_49_days) {
  // The board has been on for 49.7 days, and millis() starts again at 0 in the middle of a homing.
  Rig old;
  old.m.now = 0xFFFFFFFFu - 4000;
  CHECK(old.home(1));
  CHECK(old.m.now < 60000);
  for (uint32_t before : {1000u, 300u, 50u, 1u}) {
    Rig q;
    q.m.now = 0xFFFFFFFFu - 60000 - before;
    CHECK(q.home(1));
    while (q.m.now > 1000000 && q.m.now < 0xFFFFFFFFu - before) q.busy(1);
    q.move(0, 20, 30);
    q.busy(1500);
    CHECK_EQ(q.bits(regs::gGTO), 1u);
    CHECK_EQ(q.fault(), 0);
    q.run(1400);                               // silence is still noticed
    CHECK_EQ(q.fault(), 9);
  }
  // A motor that was silent for 49.7 days must not look alive for a moment.
  Rig s;
  s.run(100);
  CHECK(!s.app().look().silent);
  s.m.canUp = false;
  s.run(100);
  s.m.now += 0xFFFFFFFFu - 100;
  for (int i = 0; i < 200; i++) { s.step(); CHECK(s.app().look().silent); }
}

// ---- people --------------------------------------------------------------------------------------------------------
TEST(text_commands_from_first_start_to_a_grip) {
  Rig r(worldOf(true));
  r.run(100);
  r.type("help");
  r.type("version");
  CHECK(r.screen().shows("motor setup") && r.screen().shows("firmware  2.11"));
  r.type("goto 50");
  CHECK(r.screen().shows("not now"));
  r.type("home");
  CHECK(r.screen().shows("home rail (jaws"));
  r.type("type link");
  CHECK(r.screen().shows("only be set by homing"));
  r.type("home link");
  r.run(20000);
  CHECK(r.screen().shows("ready, ") && r.state() == 2);
  r.screen().lines.clear();
  r.type("goto 60 80");
  r.run(4000);                                 // nobody has to keep talking
  CHECK(r.screen().shows("reached the target, 60."));
  r.m.w.part = 30;
  r.type("GRIP 40 50 30");
  r.run(5000);
  CHECK(r.screen().shows("touched a part"));
  CHECK_NEAR(r.m.padForce, 40, 5);
  r.type("status");
  CHECK(r.screen().shows("holds a part"));
  for (const char* wrong : {"goto", "goto x", "goto 500", "goto nan", "grip 5000", "goto 50 1e9", "goto -1", "hello", "set id 0", "set foo 1", "set current x", "log -5", "yes"}) {
    r.screen().lines.clear();
    r.type(wrong);
    CHECK(r.screen().lines.size() == 1 && r.screen().shows("error"));
  }
  CHECK_NEAR(r.m.padForce, 40, 5);
  r.type("off");
  CHECK_EQ(r.state(), 0);
  r.type("stop");                              // stop must never switch it on
  CHECK_EQ(r.state(), 0);
  r.type("set silence 900");
  CHECK_EQ(r.get(4001), 900);
  r.screen().lines.clear();
  r.type("log 100");
  r.run(1000);
  CHECK_NEAR(r.screen().lines.size(), 11, 1);
  r.type("log 0");
}

TEST(stop_cancels_a_homing) {
  for (bool button : {false, true}) {
    Rig r;
    r.run(100);
    r.type("home rail");
    r.run(1000);
    CHECK_EQ(r.state(), 3);
    if (button) { r.pressed = true; r.run(100); r.pressed = false; r.run(100); }
    else r.type("stop");
    CHECK_EQ(r.state(), 0);
  }
}

TEST(motor_setup_asks_twice_and_writes_once) {
  sim::World w;
  w.fine = false;
  Rig r(w);
  r.run(200);
  r.type("listen");
  r.run(1100);
  CHECK(r.screen().shows("coarse") && r.screen().shows("500 messages/s"));
  CHECK_EQ(r.m.sent, 0u);                      // listening sends nothing
  r.type("motor setup");
  r.run(100);
  r.type("yes");
  r.run(100);
  CHECK_EQ(r.m.flashWrites, 0u);
  r.type("status");                            // anything else ends it
  r.type("yes");
  r.type("yes");
  r.run(100);
  CHECK_EQ(r.m.flashWrites, 0u);
  r.type("motor setup");
  r.type("yes");
  r.run(21000);                                // too slow
  r.type("yes");
  r.run(100);
  CHECK_EQ(r.m.flashWrites, 0u);
  r.type("motor setup");
  r.type("yes");
  r.type("yes");
  r.run(3000);
  CHECK_EQ(r.m.flashWrites, 1u);
  CHECK_EQ(r.m.sent, 1u);
  r.screen().lines.clear();
  r.type("listen");
  r.run(1100);
  CHECK(r.screen().shows("(fine)"));
  CHECK(r.home(1));
  r.type("motor setup");
  r.type("yes");
  r.type("yes");
  r.run(100);
  CHECK_EQ(r.m.flashWrites, 1u);               // never while it is active
}

// The command before an upload. The motor hears nothing while new firmware is written, so the hand must be closed and empty, or parked.
TEST(flash_command_only_with_a_hand_that_is_off_and_empty) {
  for (int link : {0, 1, 2}) {
    Rig r(worldOf(link));
    const auto tries = [&r](const char* answer) {
      restartsForFlash = 0;
      r.screen().lines.clear();
      r.type("flash");
      CHECK(r.screen().shows(answer));
      r.run(1000);
      return restartsForFlash;
    };
    r.run(100);
    CHECK_EQ(tries("Nobody knows where the fingers are"), 0);        // new hand, not homed: a person has to look
    r.type("yes");
    CHECK(r.screen().shows("the board restarts"));
    r.run(1000);
    CHECK_EQ(restartsForFlash, 1);
    r.run(2000);
    CHECK_EQ(restartsForFlash, 1);                                    // once
    CHECK_EQ(tries("Type yes"), 0);
    r.run(20000);
    r.type("yes");                                                    // too late
    r.run(1000);
    CHECK_EQ(restartsForFlash, 0);
    CHECK(r.home(link + 1));
    CHECK_EQ(tries("not now"), 0);                                    // active
    r.move(100, 60, 30);
    CHECK_EQ(tries("not now"), 0);                                    // moves
    r.m.w.part = 60;
    r.move(0, 60, 40);
    r.wait();
    CHECK_EQ(tries("not now"), 0);                                    // holds a part
    CHECK_NEAR(r.m.padForce, link == 2 ? 27.5 : 40, 5);
    r.type("off");
    r.run(2000);
    CHECK_EQ(tries("a part is in it"), 0);                            // off, but the springs hold it
    r.m.w.part = -1;
    r.type("on");
    r.run(9000);
    r.type("goto 100 60");
    r.run(5000);
    r.type("off");
    CHECK_EQ(tries("error"), 0);                                      // the springs are closing it
    r.run(15000);
    CHECK_EQ(tries("the board restarts"), 1);                         // closed and empty
    r.type("flash");
    r.type("status");                                                 // another line stops it
    r.run(1000);
    CHECK_EQ(restartsForFlash, 1);
    r.type("flash");
    r.write(1000, {0});                                               // a robot is faster than the restart
    r.write(1000, {256});
    r.run(1000);
    CHECK_EQ(restartsForFlash, 1);
    CHECK(r.screen().shows("somebody has just moved the hand"));
    if (link == 1) {
      r.run(9000);
      r.type("goto 140 80");
      r.run(6000);
      r.type("off");
      r.run(500);
      CHECK_EQ(tries("the board restarts"), 1);                       // parked: it stays open without the motor
      CHECK(r.m.opening() > 139.5);
    }
    r.m.cutPower();                                                   // only the USB cable feeds the board
    r.run(1500);
    CHECK_EQ(tries("the board restarts"), 1);
  }
  Rig r;
  r.needsCommand = false;
  r.reset();
  CHECK(r.home(1));
  r.type("flash");
  CHECK(r.screen().shows("not now"));
  r.type("off");
  r.run(20000);
  r.screen().lines.clear();
  r.type("flash");
  CHECK(r.screen().shows("this chip needs no command"));
}

TEST(button_opens_closes_and_never_homes) {
  Rig r;
  const auto press = [&r](int ms) { r.pressed = true; r.run(ms); r.pressed = false; r.run(60); };
  r.pressed = true;                            // held down at power on: nothing
  r.run(3000);
  r.pressed = false;
  r.run(100);
  CHECK_EQ(r.state(), 0);
  press(2000);
  CHECK_EQ(r.fault(), 13);                     // not homed: refused
  CHECK(r.home(1));
  press(100);                                  // about 90 mm open: close
  r.m.w.part = 50;
  r.run(6000);
  CHECK_EQ(r.bits(regs::HOLDING), 1u);
  press(2000);                                 // a long press while active changes nothing
  CHECK_EQ(r.bits(regs::HOLDING), 1u);
  press(100);
  r.run(300);
  press(100);                                  // stop on the way
  CHECK_EQ(r.reason(), 5);
  CHECK(r.m.opening() > 50 && r.m.opening() < 135);
}

// ---- what is new with the OLGA drives ------------------------------------------------------------------------------
TEST(registers_show_the_parking_place) {
  for (int link : {0, 1, 2}) {
    Rig r(worldOf(link));
    CHECK(r.home(link + 1));
    r.move(140, 100, 30);
    CHECK_EQ(r.bits(regs::PARKED), 0u);        // not before it is there
    r.wait();
    CHECK_EQ(r.reason(), 1);
    CHECK_EQ(r.bits(regs::gOBJ), 3u);
    CHECK_EQ(r.bits(regs::PARKED), (link == 1) ? 1u : 0u);
    CHECK_NEAR(r.opening(), 140, 0.4);
    CHECK((std::fabs(r.m.torque) < 0.02) == (link == 1));
    r.type("status");
    CHECK(r.screen().shows("parked") == (link == 1));
    r.write(1000, {0});                        // off: the bit goes, the hand stays open
    r.busy(500);
    CHECK_EQ(r.bits(regs::PARKED), 0u);
    if (link != 1) continue;
    CHECK(r.m.opening() > 139.9);
    r.m.cutPower();
    r.run(3000);
    r.m.restorePower();
    r.reset();
    r.busy(300);
    CHECK(r.m.opening() > 139.9);
    r.activate();
    CHECK_EQ(r.state(), 2);
    CHECK_EQ(r.bits(regs::PARKED), 1u);
    CHECK(r.m.opening() > 139.9);
    r.move(50, 80, 30);
    r.wait();
    CHECK_EQ(r.bits(regs::PARKED), 0u);
    CHECK_NEAR(r.opening(), 50, 0.3);
  }
}

TEST(registers_of_the_reserve) {
  for (int link : {0, 1, 2}) {
    Rig r(worldOf(link));
    r.run(50);
    auto s = r.read(2100, 4);
    CHECK(s.size() == 4 && s[1] == 65535 && s[2] == 65535 && s[3] == 0 && s[0] > 50 && s[0] < 95);
    CHECK_EQ(r.write(2100, {1}), 2);
    CHECK(r.read(2100, 5).empty() && r.read(2099, 1).empty());
    CHECK(r.home(link + 1));
    s = r.read(2100, 4);
    CHECK(s[1] > ((link == 1) ? 500 : 800) && s[1] <= (link == 2 ? 1500 : 1399));
    r.move(40, 100, 30);
    r.wait();
    const auto at = r.m.real.at(r.m.angle());                // the motion file decides how much is possible, losses take a part of it
    const double most = std::fmin(100, at.spring + r.m.real.most(r.m.opening(), false) * 1000 / ((r.m.real.m.fingers / 2.0) * at.slope)), told = r.get(2102) * 0.1;
    CHECK(told <= most + 1 && told >= (link == 2 ? 0.8 : 0.85) * most);
    note("type %d: heat %d %%, may stand up to %.0f mm, can give %.0f N at 40 mm, by the motion file %.0f N", link + 1, s[0], s[1] * 0.1, told, most);
    r.type("status");
    CHECK(r.screen().shows("may stand for ever up to") && r.screen().shows("can grip"));
    CHECK_EQ(r.screen().shows(", empty only up to 12 mm"), link == 2);          // without power the springs of OLGA Iris snap an empty hand shut
  }
}

TEST(registers_warn_before_a_strong_grip_gets_weaker) {
  Rig r(worldOf(true));
  CHECK(r.home(2));
  r.m.w.part = 60;
  r.type("status");
  r.move(0, 100, 85);                           // less than the opening allows, so only the heat can limit it
  r.wait();
  int warned = -1, weaker = -1;
  double least = 1000;
  for (int s = 0; s < 3 * 3600 && weaker < 0; s++) {
    r.busy(1000);
    if (warned < 0 && r.bits(regs::HEAT_WARNING)) warned = s;
    if (r.bits(regs::LIMITED)) weaker = s;
    least = std::min(least, r.m.padForce);
  }
  CHECK(warned >= 0 && weaker > warned);
  CHECK(least > 80);
  CHECK(r.screen().lines.size() > 0);
  note("85 N: warning after %d s, the force goes down after %d s", warned, weaker);
}

TEST(registers_warn_when_a_strong_grip_stays_for_long) {
  struct Case { int link; double width, calm, strong; };              // calm: N, the rule on all pages. strong: N that are there when 100 are asked
  for (const Case& c : {Case{0, 30, 60, 60}, Case{0, 120, 60, 60}, Case{1, 30, 45, 60}, Case{1, 120, 35, 60}, Case{2, 148, 20, 48}}) {      // OLGA Iris only from 140 mm on
    Rig r(worldOf(c.link));
    CHECK(r.home(c.link + 1));
    r.put(c.width);
    r.type("status");
    r.move(0, 60, c.calm);
    r.wait();
    for (int s = 0; s < 40 * 60; s++) r.busy(1000);
    CHECK_EQ(r.bits(regs::LONG_HOLD), 0u);
    r.move(0, 60, 100);
    int warned = -1;
    for (int s = 0; s < 40 * 60 && warned < 0; s++) { r.busy(1000); if (r.bits(regs::LONG_HOLD)) warned = s; }
    note("%s, %.0f mm: 100 N asked, %.0f N there, warning after %d s", HAND[c.link], c.width, r.m.padForce, warned);
    CHECK(warned > 29 * 60 && warned < 31 * 60);
    CHECK(r.bits(regs::HOLDING) && r.m.padForce > c.strong);            // only a warning
    r.move(0, 60, c.calm);
    for (int s = 0; s < 120; s++) r.busy(1000);
    CHECK_EQ(r.bits(regs::LONG_HOLD), 0u);
  }
}
// The rule that stands on all pages must fit to the tables, at every opening.
TEST(the_rule_for_hours_fits_to_every_part) {
  for (int mm = 0; mm <= 150; mm++) {
    const auto at = static_cast<float>(mm);
    if (mm <= 140) CHECK(grip::RAIL.holdForce(at) >= 60);
    if (mm <= 140) CHECK(grip::LINK.holdForce(at) >= (mm <= 100 ? 45 : 35));
    CHECK(grip::IRIS.holdForce(at) >= 20);
  }
}

TEST(trial_run_without_springs) {
  for (int link : {0, 1, 2}) for (double start : {1.0, 70.0, 138.0}) for (int fault : {0, 1, 2}) {      // fine, something in the way, springs forgotten
    if (fault && start > 2.0) continue;
    sim::World w = worldOf(link);
    if (fault != 2) w.springScale = 0.0;
    if (fault == 1) w.wall = 60;
    Rig r(w, start);
    r.run(100);
    r.type(link == 2 ? "trial iris" : link == 1 ? "trial link" : "trial rail");
    CHECK(r.screen().shows("at most 0.3 N m"));
    r.type("home rail");
    CHECK(r.screen().shows("type off first"));
    double most = 0;
    int ms = 0;
    for (; ms < 40000 && (ms < 100 || r.state() == 3); ms += 10) for (int i = 0; i < 10; i++) { r.step(); if (r.m.torque * r.m.fingerSpeed() > 0) most = std::max(most, std::fabs(r.m.torque)); }     // pushing, not braking
    r.run(300);
    CHECK_EQ(r.state(), 0);
    CHECK(most < 0.32);
    CHECK(r.screen().shows(fault ? "NOT GOOD" : "good, it runs over the whole way"));
    CHECK_EQ(r.bits(regs::HOMING_NEEDED), 1u);                          // it is no homing
    note("%s from %.0f mm, %s: %.1f s, at most %.2f N m. %s", HAND[link], start, fault == 1 ? "blocked" : fault ? "with springs" : "free", ms / 1000.0, most,
         r.screen().lines.size() > 2 ? r.screen().lines[r.screen().lines.size() - 2].c_str() : "");
    if (!fault) CHECK(r.home(link + 1) == false);                    // without springs a homing says so
  }
}

// Counts how long the motor gets no command, from now until the test has said what it saw.
static int silentTest(Rig& r) {
  int longest = 0, gap = 0;
  uint32_t sent = r.m.sent;
  for (int ms = 0; ms < 12000 && !r.screen().shows("The fault is the same"); ms++) {
    r.step();
    gap = r.m.sent == sent ? gap + 1 : 0;
    longest = std::max(longest, gap);
    sent = r.m.sent;
  }
  return longest;
}

TEST(silent_motor_line_in_a_trial) {
  for (int link : {0, 1, 2}) for (sim::Quiet quiet : {sim::Quiet::GOES_ON, sim::Quiet::HOLDS, sim::Quiet::LETS_GO}) for (int timeout : {100, 1000}) {
    sim::World w = worldOf(link);
    w.springScale = 0.0;
    w.quiet = quiet;
    w.motorTimeout = timeout;
    Rig r(w, 135);
    r.run(100);
    r.type(link == 2 ? "trial iris" : link == 1 ? "trial link" : "trial rail");
    r.run(600);
    r.type("silent 1500");
    CHECK(r.screen().shows("ok, the motor gets no command"));
    CHECK_NEAR(silentTest(r), 1500, 5);
    CHECK(r.screen().shows(quiet == sim::Quiet::GOES_ON ? "WENT ON" : timeout == 100 ? "STOPPED after 1" : "STOPPED after 10"));
    CHECK_EQ(r.fault(), 12);
    CHECK_EQ(r.detail(), d(Detail::MOTOR_SILENT));
    r.type("off");
    CHECK_EQ(r.fault(), 0);
    for (const auto& l : r.screen().lines) if (l.find("silent for") == 0) note("%s: %s", HAND[link], l.c_str());
  }
}

// Springs that somebody forgot: the trial brakes them, and the line is never cut without the question. Seen before: 940 mm/s.
TEST(trial_with_springs_in_never_snaps_and_never_goes_silent) {
  for (int link : {0, 1, 2}) for (double springs : {0.3, 0.6, 1.0}) for (double start : {1.0, 40.0, 100.0, 137.0, 141.0}) {
    if (link != 1 && start > 140) continue;
    sim::World w = worldOf(link);
    w.motorTimeout = 100;
    w.springScale = springs;
    Rig r(w, start);
    r.m.hand = start > 140 ? 0 : (link == 2 ? 30 : 70) * springs;  // a stick holds it open
    r.run(100);
    r.type(link == 2 ? "trial iris" : link == 1 ? "trial link" : "trial rail");
    r.type("silent 1500");
    r.m.hand = 0;
    double fast = 0;
    uint32_t sent = r.m.sent;
    int gap = 0;
    for (int ms = 0; ms < 20000 && r.state() != 0; ms++) {
      r.step();
      if (ms < 50) continue;                   // the stick is gone, the motor takes over
      fast = std::max(fast, -r.m.fingerSpeed());
      gap = r.m.sent == sent ? gap + 1 : 0;
      sent = r.m.sent;
      CHECK(gap < 20);
    }
    r.run(100);
    CHECK(fast < 50);
    CHECK_EQ(r.state(), 0);
    CHECK(r.screen().shows("silent: canceled") && r.screen().shows("NOT GOOD"));
  }
}

// Springs so weak that 0.3 N m opens them, as in the brake test with weak springs. The motor lets go: the board must brake at once.
TEST(trial_with_weak_springs_ends_the_silence_when_they_close) {
  for (int link : {0, 1, 2}) for (double springs : {0.1, 0.15}) {
    sim::World w = worldOf(link);
    w.quiet = sim::Quiet::LETS_GO;
    w.motorTimeout = 100;
    w.springScale = springs;
    w.rotorFriction = 0.02;
    w.jawDrag = 0.2;
    Rig r(w, 1);
    r.run(100);
    r.type(link == 2 ? "trial iris" : link == 1 ? "trial link" : "trial rail");
    r.type("silent 1500");
    double fast = 0;
    for (int ms = 0; ms < 20000 && r.state() != 0; ms++) {
      r.step();
      if (!r.screen().shows("silent:")) fast = std::max(fast, -r.m.fingerSpeed());
    }
    CHECK(r.screen().shows("silent: canceled"));
    CHECK(fast < 30);
  }
}

TEST(silent_motor_line_on_foam) {
  for (int link : {0, 1, 2}) for (sim::Quiet quiet : {sim::Quiet::GOES_ON, sim::Quiet::HOLDS, sim::Quiet::LETS_GO}) {
    sim::World w = worldOf(link);
    w.quiet = quiet;
    w.motorTimeout = 100;
    Rig r(w);
    CHECK(r.home(link + 1));
    r.move(120, 60, 30);
    r.wait();
    r.m.w.part = 30;
    r.m.w.fingerStiffness = 5;                 // N/mm, with the foam
    r.m.peakForce = 0;
    r.type("silent 1000");
    CHECK(r.screen().shows("THE FINGERS MAY SNAP SHUT"));
    r.run(1000);
    CHECK_NEAR(r.m.opening(), 120, 1);         // only a question so far
    r.type("yes");
    CHECK(r.screen().shows("ok, it closes"));
    const int gap = silentTest(r);
    CHECK(quiet == sim::Quiet::LETS_GO ? gap > 100 && gap < 300 : gap > 994 && gap < 1006);
    CHECK(r.screen().shows(quiet == sim::Quiet::LETS_GO ? "LET GO after" : "HELD"));
    CHECK_EQ(r.detail(), d(Detail::MOTOR_SILENT));
    const double fast = std::fabs(r.m.fingerSpeed());
    r.run(3000);
    CHECK(r.m.peakForce < 80);                 // braked, no snap
    for (const auto& l : r.screen().lines) if (l.find("silent for") == 0) note("%s: %s, then %.0f mm/s, peak %.0f N", HAND[link], l.c_str(), fast, r.m.peakForce);
    r.type("off");
    r.type("on");
    r.run(6000);
    CHECK_EQ(r.state(), 2);
  }
}

TEST(silent_motor_line_only_when_a_person_asks_and_it_is_safe) {
  Rig r;
  r.run(100);
  const auto refused = [&r](const char* text, const char* answer) {
    r.screen().lines.clear();
    r.type(text);
    r.type("yes");
    CHECK(r.screen().shows(answer));
    const uint32_t before = r.m.sent;
    r.run(1000);
    CHECK(r.state() == 0 || r.m.sent - before > 300);
  };
  for (const char* wrong : {"silent", "silent 199", "silent 3001", "silent x", "silent nan"}) refused(wrong, "silent 200 to silent 3000");
  refused("silent 1000", "error: not now");    // off
  CHECK(r.home(1));
  r.move(50, 60, 30);
  r.wait();
  refused("silent 1000", "error: not now");    // too little way
  r.move(120, 60, 30);
  r.busy(300);
  refused("silent 1000", "error: not now");    // moves
  r.wait();
  r.screen().lines.clear();
  r.type("silent 1000");
  for (uint8_t b : readFrame(2000, 4)) r.brain->console.receive(b);      // a program talks on the same port: the question is gone
  r.type("yes");
  CHECK(r.screen().shows("yes to what"));
  r.type("silent 1000");
  r.run(21000);
  r.type("yes");                               // too late
  r.run(100);
  CHECK_EQ(r.reason(), 1);                     // it still stands where it was
  // A robot that commands before the motion is even: no silence at all.
  for (int how : {0, 1, 2}) for (int ms : {1, 30, 70}) {
    r.screen().lines.clear();
    r.type("silent 1000");
    r.type("yes");
    r.run(ms);
    if (how == 0) r.move(30, 125, 100); else if (how == 1) r.move(140, 125, 30); else r.write(1000, {0x1100});     // the last one opens and lets go
    CHECK(r.screen().shows("ok, it closes"));
    CHECK(silentTest(r) < 20);
    CHECK(r.screen().shows("silent: canceled"));
    r.activate();
    r.busy(8000);
    r.move(120, 60, 30);
    r.wait();
  }
  // A robot that commands in the middle of it ends it at once, and off ends it without a fault.
  for (bool robot : {true, false}) {
    r.type("silent 3000");
    r.type("yes");
    r.run(600);
    CHECK_EQ(r.fault(), 0);
    const uint32_t before = r.m.sent;
    r.run(20);
    CHECK_EQ(r.m.sent, before);
    r.screen().lines.clear();
    if (robot) r.move(120, 60, 30); else r.type("off");
    r.run(30);
    CHECK(r.m.sent > before);
    CHECK(r.screen().shows("silent: canceled"));
    CHECK_EQ(r.fault(), robot ? 12 : 0);
    r.activate();
    r.busy(8000);
    r.move(120, 60, 30);
    r.wait();
  }
  // The motor stops talking too: nobody sees what the springs do, so the board does not wait for the end.
  r.screen().lines.clear();
  r.type("silent 3000");
  r.type("yes");
  r.run(300);
  CHECK_EQ(r.fault(), 0);
  r.m.canUp = false;
  r.run(30);
  const uint32_t sent = r.m.sent;
  r.run(20);
  CHECK(r.m.sent > sent);
  r.m.canUp = true;
  r.run(100);
  CHECK(r.screen().shows("silent: canceled"));
  r.activate();
  r.busy(8000);
  r.move(120, 60, 30);
  r.wait();
  r.m.w.part = 110;                            // the part comes before the motion is even
  r.move(0, 40, 20);
  r.wait();
  refused("silent 1000", "error: not now");    // holds a part
}

TEST(broken_brake_tells_the_robot_to_switch_off) {
  for (bool grips : {false, true}) {
    Rig r;
    CHECK(r.home(1));
    if (grips) { r.m.w.part = 50; r.move(0, 80, 60); r.wait(); }
    r.type("status");
    r.m.w.brakeBroken = true;
    r.run(10);
    CHECK_EQ(r.fault(), 12);
    CHECK_EQ(r.detail(), d(Detail::BRAKE_ON));
    CHECK_EQ(r.bits(regs::SWITCH_OFF_24V), 1u);
    CHECK_EQ(r.bits(regs::gSTA), 0u);
    CHECK(r.get(2103) > 200);
    r.busy(1000);
    CHECK(r.screen().shows("switch the 24 V off now"));
    if (grips) CHECK(r.m.padForce > 50);
    r.activate();
    CHECK_EQ(r.detail(), d(Detail::BRAKE_ON));               // comes back as long as it is true
    r.m.w.brakeBroken = false;
    r.busy(100);
    CHECK_EQ(r.bits(regs::SWITCH_OFF_24V), 1u);              // stays until somebody has seen it
    r.write(1000, {0});
    CHECK_EQ(r.bits(regs::SWITCH_OFF_24V), 0u);
  }
}

TEST(nothing_is_written_to_the_flash_while_the_power_goes) {
  // The power is cut in every one of the last ms of a homing. The board lives on from its capacitors, or from the USB cable.
  int stored = 0, waited = 0;
  for (int before = 40; before >= 0; before -= 2) {
    Rig r;
    r.run(50);
    CHECK_EQ(r.write(1200, {4663, 1}), 0);
    int ms = 0;
    while (r.board.saves == 0 && ms < 30000) { r.busy(1); ms++; }
    Rig q;
    q.run(50);
    CHECK_EQ(q.write(1200, {4663, 1}), 0);
    for (int i = 0; i < ms - before; i++) q.busy(1);
    const int saves = q.board.saves;
    q.m.cutPower();
    q.run(900);
    CHECK_EQ(q.board.saves, saves);
    q.run(300);                                // still alive: so it is the USB cable that feeds it
    (q.board.saves > saves ? waited : stored)++;
    q.write(1000, {0});
    CHECK_EQ(q.state(), 0);
    CHECK_EQ(static_cast<int>(q.board.flash.count("homing")), q.get(2014) == 1 ? 1 : 0);
  }
  note("%d times it was stored before or never finished, %d times only after a second", stored, waited);
}
