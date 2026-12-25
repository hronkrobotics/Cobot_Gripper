// Test vectors for the AK V3 frames. "Manual" = printed in the maker's manual V1.0.1, "by hand" = worked out from its formulas.
#include <cstring>

#include "ak45_can.h"
#include "check.h"

using namespace ak;

namespace {
constexpr Motor AK10_9{"AK10-9", 12.56f, 28.0f, 54.0f, 500.0f, 5.0f, 1.3137f, 9.0f, 21.0f};      // the manual uses this one in its examples
bool same(const Frame& f, uint32_t id, std::initializer_list<int> bytes) {
  if (f.id != id || !f.extended || f.length != bytes.size()) return false;
  int i = 0;
  for (int b : bytes)
    if (f.data[i++] != b) return false;
  return true;
}
Frame status(std::initializer_list<int> bytes, uint32_t id = 0x2901) {
  Frame f;
  f.id = id;
  for (int b : bytes) f.data[f.length++] = static_cast<uint8_t>(b);
  return f;
}
}  // namespace

TEST(can_servo_frames_match_the_manual) {           // manual pages 44 and 45, motor id 0x68
  CHECK(same(encodeDuty(0x68, 0.2f), 0x068, {0x00, 0x00, 0x4E, 0x20}));
  CHECK(same(encodeDuty(0x68, -0.2f), 0x068, {0xFF, 0xFF, 0xB1, 0xE0}));
  CHECK(same(encodeCurrent(0x68, -4.0f), 0x168, {0xFF, 0xFF, 0xF0, 0x60}));
  CHECK(same(encodeCurrent(0x68, 4.0f), 0x168, {0x00, 0x00, 0x0F, 0xA0}));
  CHECK(same(encodeBrake(0x68, 4.0f), 0x268, {0x00, 0x00, 0x0F, 0xA0}));
  CHECK(same(encodeSpeed(0x68, 5000.0f), 0x368, {0x00, 0x00, 0x13, 0x88}));
  CHECK(same(encodeSpeed(0x68, -5000.0f), 0x368, {0xFF, 0xFF, 0xEC, 0x78}));
  CHECK(same(encodePosition(0x68, 600.0f), 0x468, {0x00, 0x5B, 0x8D, 0x80}));
  CHECK(same(encodePosition(0x68, -600.0f), 0x468, {0xFF, 0xA4, 0x72, 0x80}));
  CHECK(same(encodePositionSpeed(0x68, 1000.0f, 10000.0f, 10000.0f), 0x668, {0x00, 0x98, 0x96, 0x80, 0x03, 0xE8, 0x03, 0xE8}));
}

TEST(can_mit_frames_match_the_manual) {
  // Torque 2 N m: (2 + 54) x 4095 / 108 = 2123.3 -> 0x84B. Speed 0: 2047.5 -> 0x7FF. Position 0: 32767.5 -> 0x7FFF.
  CHECK(same(encodeMit(AK10_9, 0x68, {0, 0, 0, 0, 2.0f}), 0x868, {0x00, 0x00, 0x00, 0x7F, 0xFF, 0x7F, 0xF8, 0x4B}));
  CHECK(same(encodeMit(AK10_9, 0x68, {0, 0, 0, 0, 4.0f}), 0x868, {0x00, 0x00, 0x00, 0x7F, 0xFF, 0x7F, 0xF8, 0x97}));
  // Kd 2: 2 x 4095 / 5 = 1638 = 0x666. Speed -6: 22 x 4095 / 56 = 1608.75 -> 0x648.
  CHECK(same(encodeMit(AK10_9, 0x68, {0, -6.0f, 0, 2.0f, 0}), 0x868, {0x00, 0x06, 0x66, 0x7F, 0xFF, 0x64, 0x87, 0xFF}));
  // Speed +6: 34 x 4095 / 56 = 2486.25 -> 0x9B6. The manual prints 98 6: one wrong digit there.
  CHECK(same(encodeMit(AK10_9, 0x68, {0, 6.0f, 0, 2.0f, 0}), 0x868, {0x00, 0x06, 0x66, 0x7F, 0xFF, 0x9B, 0x67, 0xFF}));
}

TEST(can_manual_contradicts_itself_on_the_position_range) {
  // Table and code say +/-12.56 rad, but the two position examples (BD 70 and 42 8F for +/-6 rad) only fit +/-12.5 rad.
  // 0.5 % of the angle. Which one the motor uses must be measured, see CONTROL.md.
  Motor other = AK10_9;
  other.positionMax = 12.5f;
  Mit c;
  CHECK(decodeMit(other, status({0x01, 0x06, 0x66, 0xBD, 0x70, 0x7F, 0xF7, 0xFF}, 0x868), c));
  CHECK_NEAR(c.position, 6.0, 0.0002);
  CHECK_NEAR(c.kp, 2.0, 0.07);
  CHECK_NEAR(c.kd, 2.0, 0.001);
  CHECK(decodeMit(other, status({0x01, 0x06, 0x66, 0x42, 0x8F, 0x7F, 0xF7, 0xFF}, 0x868), c));
  CHECK_NEAR(c.position, -6.0, 0.0002);
  CHECK(decodeMit(AK10_9, status({0x01, 0x06, 0x66, 0xBD, 0x70, 0x7F, 0xF7, 0xFF}, 0x868), c));
  CHECK_NEAR(c.position, 6.0288, 0.0002);
}

TEST(can_mit_frames_of_the_ak45_10_by_hand) {
  // kp 40: 40 x 4095 / 500 = 327.6 -> 0x147          kd 0.5: 0.5 x 819 = 409.5 -> 0x199
  // position 1: 13.56 x 65535 / 25.12 = 35376.4 -> 0x8A30
  // speed 2: 22 x 4095 / 40 = 2252.25 -> 0x8CC       torque 1: 9 x 4095 / 16 = 2303.4 -> 0x8FF
  CHECK(same(encodeMit(AK45_10, 1, {1.0f, 2.0f, 40.0f, 0.5f, 1.0f}), 0x801, {0x14, 0x71, 0x99, 0x8A, 0x30, 0x8C, 0xC8, 0xFF}));
  // position -2: 10.56 x 2608.877 = 27549.7 -> 0x6B9D, speed -5: 15 x 102.375 = 1535.6 -> 0x5FF,
  // torque -1.5: 6.5 x 255.9375 = 1663.6 -> 0x67F, kd 1 -> 0x333
  CHECK(same(encodeMit(AK45_10, 1, {-2.0f, -5.0f, 0.0f, 1.0f, -1.5f}), 0x801, {0x00, 0x03, 0x33, 0x6B, 0x9D, 0x5F, 0xF6, 0x7F}));
  // AK45-36: torque 8 = 42 x 4095 / 68 = 2529.3 -> 0x9E1, speed 3 = 9 x 4095 / 12 = 3071.25 -> 0xBFF
  CHECK(same(encodeMit(AK45_36, 2, {0.0f, 3.0f, 0.0f, 0.0f, 8.0f}), 0x802, {0x00, 0x00, 0x00, 0x7F, 0xFF, 0xBF, 0xF9, 0xE1}));
}

TEST(can_mit_values_survive_the_round_trip_and_stay_in_range) {
  for (const Motor& m : {AK45_10, AK45_36})
    for (int i = -12; i <= 12; i++) {
      const float x = static_cast<float>(i) / 10.0f;          // up to 1.2 times the range
      Mit in{x * m.positionMax, x * m.speedMax, std::fabs(x) * m.kpMax, std::fabs(x) * m.kdMax, x * m.torqueMax}, out;
      CHECK(decodeMit(m, encodeMit(m, 7, in), out));
      const float y = x > 1 ? 1.0f : x < -1 ? -1.0f : x, a = std::fabs(y);
      CHECK_NEAR(out.position, y * m.positionMax, 2 * m.positionMax / 65535 * 1.1);
      CHECK_NEAR(out.speed, y * m.speedMax, 2 * m.speedMax / 4095 * 1.1);
      CHECK_NEAR(out.torque, y * m.torqueMax, 2 * m.torqueMax / 4095 * 1.1);
      CHECK_NEAR(out.kp, a * m.kpMax, m.kpMax / 4095 * 1.1);
      CHECK_NEAR(out.kd, a * m.kdMax, m.kdMax / 4095 * 1.1);
    }
  Mit out;
  const float nan = std::nanf("");
  CHECK(decodeMit(AK45_10, encodeMit(AK45_10, 1, {nan, nan, nan, nan, nan}), out));
  CHECK_NEAR(out.torque, 0, 0.004);                           // broken numbers give no torque, not full torque
  CHECK_NEAR(out.kp, 0, 0.001);
}

TEST(can_other_commands_by_hand) {
  CHECK(same(encodeOrigin(1, false), 0x501, {0x00}));
  CHECK(same(encodeOrigin(1, true), 0x501, {0x01}));
  CHECK(same(encodeDisable(1), 0xF01, {}));
  CHECK(same(encodeFeedbackSetup(1, true, false), 0x1001, {0, 0, 0, 0, 0, 0, 0x80, 0x00}));       // 0x8000, page 29
  CHECK(same(encodeFeedbackSetup(1, true, true), 0x1001, {0, 0, 0, 0, 0, 0, 0xC0, 0x00}));
  CHECK(same(encodeCurrent(1, 1e9f), 0x101, {0x00, 0x00, 0xEA, 0x60}));                            // stops at 60 A
}

TEST(can_feedback_by_hand) {
  // 123.4 deg = 1234 = 04D2. -8400 erpm = -840 = FCB8. 1.50 A = 150 = 0096. 41 C = 29. No fault.
  Status s;
  CHECK(decode(AK45_10, 1, status({0x04, 0xD2, 0xFC, 0xB8, 0x00, 0x96, 0x29, 0x00}), s) == Kind::STATUS);
  CHECK_NEAR(s.position, 2.15374, 1e-4);                      // 123.4 x pi / 180
  CHECK_NEAR(s.speed, -6.28319, 1e-4);                        // 8400 / 14 pole pairs / 10 = 60 rpm
  CHECK_NEAR(s.amps, 1.5, 1e-5);
  CHECK_NEAR(s.torque, 1.6929, 1e-4);                         // 1.5 x 1.1286
  CHECK_NEAR(s.boardCelsius, 41, 1e-5);
  CHECK_EQ(s.fault, 0);
  // -90 deg = -900 = FC7C, -0.25 A = FFE7, -5 C = FB, fault 4 = supply too low
  CHECK(decode(AK45_10, 1, status({0xFC, 0x7C, 0, 0, 0xFF, 0xE7, 0xFB, 0x04}), s) == Kind::STATUS);
  CHECK_NEAR(s.position, -1.570796, 1e-4);
  CHECK_NEAR(s.torque, -0.28215, 1e-4);
  CHECK_NEAR(s.boardCelsius, -5, 1e-5);
  CHECK_EQ(std::string(faultText(s.fault)), std::string("supply voltage too low"));
  // Extra frame: 123.45 deg = 12345 = 00003039
  CHECK(decode(AK45_10, 1, status({0x00, 0x00, 0x30, 0x39}, 0x2A01), s) == Kind::FINE_POSITION);
  CHECK_NEAR(s.position, 2.154609, 1e-5);
  CHECK(decode(AK45_10, 1, status({0, 0, 0, 0, 0, 0, 0, 0x77}), s) == Kind::STATUS);
  CHECK(s.disabled && s.fault == 0);
}

TEST(can_foreign_and_broken_frames_change_nothing) {
  Status s;
  s.position = 5.0f;
  CHECK(decode(AK45_10, 1, status({1, 2, 3, 4, 5, 6, 7, 8}, 0x2902), s) == Kind::OTHER);          // other motor
  CHECK(decode(AK45_10, 1, status({1, 2, 3, 4, 5, 6, 7}), s) == Kind::BAD);                       // too short
  Frame f = status({1, 2, 3, 4, 5, 6, 7, 8});
  f.extended = false;
  CHECK(decode(AK45_10, 1, f, s) == Kind::OTHER);
  CHECK(decode(AK45_10, 1, encodeMit(AK45_10, 1, {}), s) == Kind::OTHER);                         // our own command
  CHECK_NEAR(s.position, 5.0, 0);
}

TEST(can_torque_limit_counts_all_three_terms) {
  Mit c{1.0f, 0.0f, 10.0f, 0.5f, 1.0f};                       // at position 0, speed -2: 10 + 1 + 1 = 12 N m
  CHECK_NEAR(commandedTorque(c, 0.0f, -2.0f), 12.0, 1e-5);
  CHECK_NEAR(commandedTorque(limitTorque(c, 0.0f, -2.0f, 3.0f), 0.0f, -2.0f), 3.0, 1e-5);
  CHECK_NEAR(limitTorque(c, 0.95f, 0.0f, 3.0f).torque, 1.0, 1e-5);                                // inside: unchanged
  CHECK_NEAR(commandedTorque(limitTorque(c, 2.0f, 0.0f, 3.0f), 2.0f, 0.0f), -3.0, 1e-5);
  c.torque = std::nanf("");
  CHECK_NEAR(commandedTorque(limitTorque(c, 0.0f, 0.0f, 3.0f), 0.0f, 0.0f), 0.0, 0);
}

TEST(can_link_watchdog) {
  Link link(AK45_10, 1, 20);
  const Frame f = status({0, 100, 0, 0, 0, 0, 25, 0});
  CHECK(link.silent(0) && !link.heard());
  link.receive(f, 1000);
  CHECK(!link.silent(1020) && link.silent(1021));
  CHECK(link.takeFresh() && !link.takeFresh());
  link.receive(status({1, 2, 3}), 1100);                      // a broken frame does not feed the watchdog
  CHECK(link.silent(1100));
  CHECK_EQ(link.badFrames(), 1u);
  link.receive(f, 0xFFFFFFF0u);                               // the millisecond counter starts over after 49 days
  CHECK(!link.silent(4));
  CHECK(link.silent(5));
  CHECK(!link.takeReboot());
  link.receive(status({0xFA, 0xFB, 0xFC, 0xFD}, 0x2C01), 5);
  CHECK(link.takeReboot() && !link.takeReboot());
}

TEST(can_link_uses_the_fine_angle) {
  Link link(AK45_10, 1, 20);
  link.receive(status({0, 100, 0, 0, 0, 0, 25, 0}), 0);                       // 10.0 deg
  link.receive(status({0x00, 0x00, 0x03, 0xEB}, 0x2A01), 0);                  // 10.03 deg
  CHECK_NEAR(link.status().position, 0.175057, 1e-5);
  link.receive(status({0, 100, 0, 0, 0, 0, 25, 0}), 2);
  CHECK_NEAR(link.status().position, 0.175057, 1e-5);
  link.receive(status({0, 110, 0, 0, 0, 0, 25, 0}), 4);                       // moved on: the coarse one is newer
  CHECK_NEAR(link.status().position, 0.191986, 1e-5);
}
