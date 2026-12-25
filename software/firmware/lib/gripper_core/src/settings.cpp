#include "settings.h"

#include <string.h>

#include "util.h"

namespace cg {

const SettingInfo SETTINGS[S_COUNT] = {
    {"id", 9, 1, 247, "Modbus slave id, used after save and restart"},
    {"baud", 1152, 96, 2304, "RS485 speed in 100 baud, used after save and restart"},
    {"parity", 0, 0, 2, "RS485 parity: 0 none, 1 even, 2 odd, used after save and restart"},
    {"timeout", 1250, 0, 60000, "ms without a Modbus message before the gripper stops and holds, 0 = never"},
    {"vmin", 10, 2, 100, "mm/s of finger speed (both together) at speed 0"},
    {"vmax", 100, 10, 150, "mm/s at speed 255"},
    {"accel", 1000, 100, 3000, "mm/s2"},
    {"fmin", 50, 20, 500, "0.1 N of pad force at force 0"},
    {"fmax", 0, 0, 500, "0.1 N at force 255, 0 = all the motor can give"},
    {"fscale", 100, 20, 300, "% real force over estimated force, from your own force test"},
    {"impact", 0, 0, 200, "N measured on a hard block at 100 mm/s and force 0; slows down gentle grips, 0 = off"},
    {"amps", 1200, 100, 3000, "mA peak, as set on the driver"},
    {"rated", 1700, 200, 5000, "mA per phase, motor data sheet"},
    {"torque", 350, 50, 1500, "mN m holding torque, motor data sheet"},
    {"ohms", 20, 2, 500, "0.1 ohm per phase, motor data sheet"},
    {"hold", 400, 100, 60000, "ms the motor stays on after a stop, then the screw holds alone"},
    {"check", 1000, 0, 60000, "ms between short presses that find a lost part, 0 = off"},
    {"empty", 100, 10, 1000, "0.01 mm, a closing stop below this opening counts as closed, not as a part"},
    {"hot", 65, 40, 100, "C, estimated motor temperature that stops the gripper"},
    {"ambient", 30, 0, 60, "C around the motor, start of the estimate"},
    {"encdir", 0, 0, 1, "1 = encoder counts rise while the fingers open"},
    {"magnet", 1, 0, 1, "1 = a too weak or too strong magnet is a fault"},
    {"lowvolt", 180, 80, 300, "0.1 V, below this the 24 V counts as lost"},
    {"vscale", 1100, 500, 2000, "0.01, ratio of the voltage divider"},
    {"hspeed", 60, 10, 100, "mm/s while homing"},
    {"hforce", 60, 20, 200, "0.1 N of the first press while homing"},
    {"hmax", 300, 10, 1200, "0.1 mm, the pads must meet below this opening of standard fingers"},
    {"tmc", 0, 0, 1, "1 = set the current of a TMC2209 over its UART pin"},
    {"speed", 50, 0, 100, "% for moves from text commands and the button"},
    {"force", 50, 0, 100, "% for moves from text commands and the button"},
};

struct Header {
  uint16_t magic, count;
};
constexpr uint16_t MAGIC = 0x4753;

void Settings::reset() {
  for (int i = 0; i < S_COUNT; i++) value_[i] = SETTINGS[i].standard;
}

bool Settings::set(int id, long value) {
  if (id < 0 || id >= S_COUNT || value < SETTINGS[id].min || value > SETTINGS[id].max) return false;
  value_[id] = static_cast<uint16_t>(value);
  return true;
}

int Settings::find(const char* name) {
  for (int i = 0; i < S_COUNT; i++)
    if (strcmp(name, SETTINGS[i].name) == 0) return i;
  return -1;
}

// Stored as header, values, CRC. An older, shorter list loads fine, the rest keeps its standard value.
bool Settings::save(Storage& s) const {
  uint8_t buf[sizeof(Header) + sizeof(value_) + 2];
  const Header h{MAGIC, S_COUNT};
  memcpy(buf, &h, sizeof h);
  memcpy(buf + sizeof h, value_, sizeof value_);
  const uint16_t crc = crc16(buf, sizeof buf - 2);
  memcpy(buf + sizeof buf - 2, &crc, 2);
  return s.save("settings", buf, sizeof buf);
}

bool Settings::load(Storage& s) {
  reset();
  uint8_t buf[sizeof(Header) + 2 * 128 + 2];
  const size_t n = s.load("settings", buf, sizeof buf);
  Header h{0, 0};
  if (n < sizeof h + 2) return false;
  memcpy(&h, buf, sizeof h);
  if (h.magic != MAGIC || n != sizeof h + 2u * h.count + 2u || crc16(buf, n) != 0) return false;
  for (int i = 0; i < S_COUNT && i < h.count; i++) {
    uint16_t v;
    memcpy(&v, buf + sizeof h + 2 * i, 2);
    set(i, v);                  // values out of range are ignored
  }
  return true;
}

}  // namespace cg
