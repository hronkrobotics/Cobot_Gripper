#include "registers.h"

#include "util.h"

namespace cg {

static uint16_t scaled(float value, float scale) {
  return static_cast<uint16_t>(static_cast<int16_t>(lroundf(clamp(value * scale, -32768.0f, 32767.0f))));
}

static uint16_t join(uint8_t high, uint8_t low) { return static_cast<uint16_t>(high << 8 | low); }

uint16_t Registers::diagnostic(int id) const {
  const Gripper& g = gripper_;
  const Axis& a = g.axis();
  switch (id) {
    case D_OPENING: return scaled(max2(g.opening(), 0.0f), 100.0f);
    case D_LEAD: return scaled(a.lead(), 100.0f);
    case D_SUPPLY: return scaled(g.supply(), 100.0f);
    case D_ENCODER: return a.encoder.raw();
    case D_STATE: return static_cast<uint16_t>(g.state());
    case D_DETAIL: return static_cast<uint16_t>(g.detail());
    case D_TARGET: return scaled(g.targetOpening(), 100.0f);
    case D_SPEED: return scaled(g.openingSpeed(), 10.0f);
    case D_FORCE: return scaled(g.force(), 10.0f);
    case D_FORCE_SET: return scaled(g.forceSetting(), 10.0f);
    case D_FORCE_MAX: return scaled(g.maxForce(), 10.0f);
    case D_TEMPERATURE: return scaled(g.motorTemperature(), 10.0f);
    case D_GAIN: return g.magnetGain();
    case D_FLAGS:
      return static_cast<uint16_t>(a.enabled() | g.homed() << 1 | g.heldAtPowerOff() << 2 | g.lost() << 3 | g.hot() << 4 |
                                   g.magnetStatus() << 8);
    case D_MICROSTEPS: return scaled(a.ratio * static_cast<float>(a.direction), 1.0f);
    case D_FRICTION: return scaled(a.friction, 1000.0f);
    case D_ENCODER_ERROR: return scaled(g.homing().result().encoderError * 1.8f, 100.0f);
    case D_TABLE_SPREAD: return scaled(g.homing().result().tableSpread, 1000.0f);
    case D_CLOSED: return scaled(g.closedOffset(), 100.0f);
    case D_GRIPS: return static_cast<uint16_t>(g.counters().grips);
    case D_REGRIPS: return static_cast<uint16_t>(g.counters().regrips);
    case D_SLIPS: return static_cast<uint16_t>(a.totalSlips());
    case D_REQUESTS: return static_cast<uint16_t>(good_);
    case D_BAD_REQUESTS: return static_cast<uint16_t>(bad_);
    case D_UPTIME: return static_cast<uint16_t>(min2<uint32_t>(g.milliseconds() / 1000, 65535));
    case D_LOOP: return static_cast<uint16_t>(min2<uint32_t>(loop_, 65535));
    default: return 0;
  }
}

bool Registers::read(uint16_t address, uint16_t& value) const {
  const Command& c = gripper_.lastCommand();
  value = 0;
  if (address >= REG_STATUS && address < REG_STATUS + 8) {
    const uint8_t milliamps10 = static_cast<uint8_t>(min2(lroundf(gripper_.current() * 100.0f), 255L));
    if (address == REG_STATUS) value = join(gripper_.actionStatus(), 0);
    if (address == REG_STATUS + 1) value = join(static_cast<uint8_t>(gripper_.fault()), c.position);
    if (address == REG_STATUS + 2) value = join(gripper_.positionCount(), milliamps10);
    return true;
  }
  if (address >= REG_COMMAND && address < REG_COMMAND + 8) {
    if (address == REG_COMMAND) value = join(c.action, 0);
    if (address == REG_COMMAND + 1) value = c.position;
    if (address == REG_COMMAND + 2) value = join(c.speed, c.force);
    return true;
  }
  if (address >= REG_DIAG && address < REG_DIAG + D_COUNT) {
    value = diagnostic(address - REG_DIAG);
    return true;
  }
  if (address >= REG_SETTINGS && address < REG_SETTINGS + S_COUNT) {
    value = settings_[static_cast<SettingId>(address - REG_SETTINGS)];
    return true;
  }
  if (address >= REG_TEXT && address < REG_TEXT + 3) {
    static const uint8_t TEXT[7] = "CG1.00";
    const int i = 2 * (address - REG_TEXT);
    value = join(TEXT[i], TEXT[i + 1]);
    return true;
  }
  if (address >= REG_SERIAL && address < REG_SERIAL + 4) {
    const auto digit = [this](int i) { return static_cast<uint8_t>("0123456789ABCDEF"[serial_ >> (28 - 4 * i) & 15]); };
    const int i = 2 * (address - REG_SERIAL);
    value = join(digit(i), digit(i + 1));
    return true;
  }
  return address == REG_SYSTEM;
}

bool Registers::readRegisters(uint16_t first, uint16_t count, uint16_t* out) {
  gripper_.heard(source_);
  if (first + count > 65536) return false;
  for (uint16_t i = 0; i < count; i++)
    if (!read(static_cast<uint16_t>(first + i), out[i])) return false;
  return true;
}

bool Registers::writeRegisters(uint16_t first, uint16_t count, const uint16_t* in) {
  gripper_.heard(source_);
  if (first >= REG_COMMAND && first + count <= REG_COMMAND + 8) {
    Command c = gripper_.lastCommand();                 // registers that are not written keep their value
    uint8_t written = 0;
    for (int i = 0; i < count; i++) {
      const uint8_t high = static_cast<uint8_t>(in[i] >> 8), low = static_cast<uint8_t>(in[i]);
      switch (first + i - REG_COMMAND) {
        case 0:
          c.action = high & (ACT | GTO | ATR | ARD);
          written |= HAS_ACTION;
          break;
        case 1:
          c.position = low;
          written |= HAS_POSITION;
          break;
        case 2:
          c.speed = high;
          c.force = low;
          written |= HAS_SPEED;
          break;
        default: break;                                 // reserved
      }
    }
    if (written != 0) gripper_.command(c, source_, written);
    return true;
  }
  if (first >= REG_SETTINGS && first + count <= REG_SETTINGS + S_COUNT) {
    Settings changed = settings_;
    for (int i = 0; i < count; i++)
      if (!changed.set(first + i - REG_SETTINGS, in[i])) return false;       // out of range: nothing is changed
    settings_ = changed;
    gripper_.applySettings();
    return true;
  }
  if (first == REG_SYSTEM && count == 1) {
    if (in[0] == 1) {
      gripper_.saveSettings();
    } else if (in[0] == 2) {
      settings_.reset();
      gripper_.applySettings();
    } else if (in[0] == 3) {
      requestRestart();
    } else {
      return false;
    }
    return true;
  }
  return false;
}

}  // namespace cg
