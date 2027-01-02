// Modbus register map. The command and status blocks are laid out like on common two-finger grippers, so their robot
// drivers work. The other blocks are our own. Function codes 03 and 04 read the same registers.
//
//    500  6 characters of firmware text, 510  8 characters of serial number
//   1000  command    8 registers, only the first 3 are used
//   2000  status     8 registers, the last 5 are 0
//   3000  diagnostics, read only
//   4000  settings, in the order of settings.h
//   4100  write 1 = save the settings, 2 = standard settings, 3 = restart
#pragma once
#include "gripper.h"
#include "modbus.h"

namespace cg {

constexpr char VERSION[] = "1.0.0";
constexpr uint16_t REG_TEXT = 500, REG_SERIAL = 510, REG_COMMAND = 1000, REG_STATUS = 2000, REG_DIAG = 3000,
                   REG_SETTINGS = 4000, REG_SYSTEM = 4100;

enum DiagId : uint8_t {
  D_OPENING, D_LEAD, D_SUPPLY, D_ENCODER,          // the first four are also read by the host tool
  D_STATE, D_DETAIL, D_TARGET, D_SPEED, D_FORCE, D_FORCE_SET, D_FORCE_MAX, D_TEMPERATURE, D_GAIN, D_FLAGS, D_MICROSTEPS,
  D_FRICTION, D_ENCODER_ERROR, D_TABLE_SPREAD, D_CLOSED, D_GRIPS, D_REGRIPS, D_SLIPS, D_REQUESTS, D_BAD_REQUESTS,
  D_UPTIME, D_LOOP, D_COUNT
};

class Registers : public RegisterBank {
 public:
  Registers(Gripper& gripper, Settings& settings) : gripper_(gripper), settings_(settings) {}
  bool readRegisters(uint16_t first, uint16_t count, uint16_t* out) override;
  bool writeRegisters(uint16_t first, uint16_t count, const uint16_t* in) override;

  void setSource(Source port) { source_ = port; }        // where the next requests come from
  void setSerial(uint32_t serial) { serial_ = serial; }
  void setTraffic(uint32_t good, uint32_t bad) {
    good_ = good;
    bad_ = bad;
  }
  void setLoopTime(uint32_t us) { loop_ = us; }          // longest cycle of the control loop in the last second
  uint32_t loopTime() const { return loop_; }
  void requestRestart() { restart_ = true; }
  // The board may restart now: somebody asked for it, the motor is off and everything is saved.
  bool restartNow() const { return restart_ && !gripper_.axis().enabled() && !gripper_.savePending(); }

 private:
  Gripper& gripper_;
  Settings& settings_;
  uint32_t serial_ = 0, good_ = 0, bad_ = 0, loop_ = 0;
  bool restart_ = false;
  Source source_ = Source::BUS;

  bool read(uint16_t address, uint16_t& value) const;
  uint16_t diagnostic(int id) const;
};

}  // namespace cg
