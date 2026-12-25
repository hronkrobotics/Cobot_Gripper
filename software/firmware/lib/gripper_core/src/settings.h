// Settings that survive power off. Every setting is one 16 bit number, the same one in the "set" command and in
// the Modbus registers from 4000 on. Append new settings at the end, their place is their register address.
#pragma once
#include "hardware.h"

namespace cg {

enum SettingId : uint8_t {
  S_ID, S_BAUD, S_PARITY, S_TIMEOUT, S_VMIN, S_VMAX, S_ACCEL, S_FMIN, S_FMAX, S_FSCALE, S_IMPACT, S_AMPS, S_RATED,
  S_TORQUE, S_OHMS, S_HOLD, S_CHECK, S_EMPTY, S_HOT, S_AMBIENT, S_ENCDIR, S_MAGNET, S_LOWVOLT, S_VSCALE, S_HSPEED,
  S_HFORCE, S_HMAX, S_TMC, S_SPEED, S_FORCE, S_COUNT
};

struct SettingInfo {
  const char* name;
  uint16_t standard, min, max;
  const char* help;
};

extern const SettingInfo SETTINGS[S_COUNT];

class Settings {
 public:
  Settings() { reset(); }
  void reset();
  uint16_t operator[](SettingId id) const { return value_[id]; }
  float real(SettingId id, float scale = 1.0f) const { return static_cast<float>(value_[id]) * scale; }
  bool set(int id, long value);               // false if out of range
  static int find(const char* name);          // -1 if unknown
  bool load(Storage& s);                      // false: nothing stored or damaged, standard values are in use
  bool save(Storage& s) const;

 private:
  uint16_t value_[S_COUNT];
};

}  // namespace cg
