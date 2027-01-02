// The gripper as robots and people see it: the registers of software/registers/README.md on top of the motor control.
// It needs no hardware, so the same code runs in the tests on a PC.
//
// Two tasks use it. control() is called every millisecond by one of them and never waits for flash, Modbus or USB.
// Everything else belongs to the other one. They share a lock that is only held for a few small sums, never while the flash
// is written.
#pragma once
#include <initializer_list>

#include "drive.h"
#include "grippers.h"
#include "modbus.h"

namespace app {

constexpr int FIRMWARE = 11;            // 0 to 99. VERSION register = 100 x regs::MAP_VERSION + this

// What the board gives.
class Platform {
 public:
  virtual ~Platform() = default;
  virtual void lock() = 0;
  virtual void unlock() = 0;
  // Flash. These may take a while, up to some 100 ms.
  virtual size_t load(const char* key, void* data, size_t size) = 0;                 // returns the size, 0 = nothing there
  virtual bool save(const char* key, const void* data, size_t size) = 0;
  virtual bool erase(const char* key) = 0;                                           // true also if there was nothing
};

class CanBus {
 public:
  virtual ~CanBus() = default;
  virtual bool receive(ak::Frame& f) = 0;                  // false = nothing there. Both return at once
  virtual void send(const ak::Frame& f) = 0;
};

class App : public RegisterBank {
 public:
  explicit App(Platform& platform, float brakeWatts = 0.0f);                         // what the brake of the board may take for ever, 0 = little
  void begin();                         // reads the flash. Before the first control()

  // ---- control task, every millisecond ----
  // volts of the robot, amps through the brake of the board
  void control(uint32_t now, float volts, CanBus& bus, float brakeAmps = 0.0f);

  // ---- the other task ----
  void serve();                         // often: stores a new homing
  regs::Reply read(uint16_t first, uint16_t count, uint16_t* out) override;
  regs::Reply write(uint16_t first, uint16_t count, const uint16_t* in) override { return write(first, count, in, true); }
  void heard() override;
  // The same registers, written by a person at the USB port or the button. Then nobody has to keep talking.
  regs::Reply byHand(uint16_t first, std::initializer_list<uint16_t> values);
  uint16_t get(uint16_t address);
  uint8_t slaveId() const { return static_cast<uint8_t>(setting_[0]); }

  struct Look {                         // for the text commands
    ak::Status motor;
    uint32_t frames;
    float gap, volts, supplyAmps, friction, springs, padsMeet, positionRange;
    uint8_t motorId;
    bool silent, fine, damaged;
    int clockwise;                      // what a clockwise turn of its face does to the angle of the motor: 1 = grows, -1 = falls, 0 = not known
    float sign;                         // 1 = the angle of the motor grows when the hand opens, -1 = it falls
    float waitEmpty;                    // mm: no farther open may the empty hand wait, because its springs snap it shut without power. 0 = no such rule
  };
  Look look();
  // Stores that. The motor has just turned, and somebody knows which way, see Console::direction(). Only while the hand is off. Another
  // direction than before erases the homing.
  regs::Reply learnDirection(int clockwise);
  regs::Reply brake();                                     // the springs may close an open hand slowly. Only while it is off
  static int closesClockwise(regs::GripperType type);      // how the face of the motor turns while this hand closes: 1 = clockwise, -1 = counterclockwise
  regs::Reply trial(regs::GripperType type);               // first run without springs, see Controller::trial()
  grip::Trial trialResult();
  // What does the motor do when its data line goes silent? See Controller::silence(). Only for a person at the USB port, no register
  // starts it. While a trial turns, or it closes the hand by itself first.
  regs::Reply silence(int ms);
  grip::Silence silenceResult();
  bool inTrial();
  bool setUpMotor();                    // writes to the flash of the MOTOR. false = not now
  // May the board stop talking to the motor now, for new firmware? Only YES if the hand is off, empty and closed, or parked
  enum class Rest : uint8_t { YES, UNKNOWN, OPEN, BUSY };
  Rest rest();

 private:
  static constexpr int SETTINGS = regs::SETTINGS.count;
  Platform& platform_;
  const float brakeWatts_;
  grip::Drive drive_;
  grip::Controller& c_;
  uint16_t setting_[SETTINGS];
  uint16_t move_[4] = {1400, 10, 50, 0};                   // the goal in force, as in 1100 to 1103. Must fit to the zeros below
  uint16_t action_ = 0;                                    // 1000
  uint8_t pr_ = 0, sp_ = 0, fr_ = 0;                       // 1001 and 1002
  bool regrip_ = false;
  bool cleared_ = false;                                   // rACT must be 0 once after power on
  bool waiting_ = false;                                   // a command came while it was activating
  bool saving_ = false;                                    // a new homing is not in the flash yet
  bool trial_ = false;                                     // a trial runs. It ends switched off
  bool damaged_ = false;                                   // something in the flash was unreadable
  bool setUpMotor_ = false;
  uint32_t now_ = 0;
  float volts_ = 0.0f, brakeAmps_ = 0.0f;
  uint32_t poweredAt_ = 0;                                 // when the 24 V were there last

  regs::Reply write(uint16_t first, uint16_t count, const uint16_t* in, bool host);
  regs::Reply command(uint16_t first, uint16_t count, const uint16_t* in, bool host);
  regs::Reply move(const uint16_t* in, bool host);
  regs::Reply home(const uint16_t* in, bool host, bool trial = false);
  regs::Reply set(uint16_t first, uint16_t count, const uint16_t* in);
  void act();
  void settle();
  void applySettings();
  grip::Goal goal() const;
  float forceScale() const { return static_cast<float>(setting_[3]) * 0.01f; }
  regs::GripperType type() const;
  void readStatus(uint16_t (&out)[regs::STATUS.count]) const;
  void readReserve(uint16_t* out) const;
};

}  // namespace app
