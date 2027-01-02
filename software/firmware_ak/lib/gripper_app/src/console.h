// The USB port: short text commands for people, and Modbus requests for programs, on the same line.
// A Modbus request starts with the slave id 9 and a function code. Function codes are control characters that never
// appear in typed text, so both can share the port.
#pragma once
#include "app.h"
#include "text.h"

namespace app {

class Console {
 public:
  using Health = void (*)(Port&);       // prints what only the board knows
  using Loader = void (*)();            // restarts the chip so that it waits for new firmware
  Console(App& app, Port& port, Health health = nullptr, Loader loader = nullptr) : app_(app), port_(port), health_(health), loader_(loader) {}
  void receive(uint8_t byte);
  void tick(uint32_t now);              // every ms
  void run(char* line);                 // one text command

 private:
  App& app_;
  Port& port_;
  Health health_;
  Loader loader_;
  uint8_t in_[RTU_MAX], last_ = 0;
  size_t n_ = 0;
  uint32_t now_ = 0, byteAt_ = 0, askedAt_ = 0, lookAt_ = 0, logAt_ = 0, listenAt_ = 0, frames_ = 0;
  int trials_ = 0, silences_ = 0;
  uint32_t logEvery_ = 0;               // ms, 0 = off
  int questions_ = 0;                   // answers still needed before the motor setup or the silent line
  enum class Ask : uint8_t { MOTOR_SETUP, SILENT, FLASH } ask_ = Ask::MOTOR_SETUP;       // what the question is about
  int silentMs_ = 0;                    // for so many ms
  bool sure_ = false;                   // somebody has looked that the hand is closed
  uint32_t flashAt_ = 0;                // 0 = no, else the restart for new firmware comes then
  bool binary_ = false, tooLong_ = false, talk_ = false, listen_ = false;
  struct Turn {                         // the command direction: somebody, or the springs of a finished hand, turn the motor, and the board watches its angle
    bool on = false;
    regs::GripperType hand = regs::GripperType::NOT_SET;                      // the finished hand, NOT_SET = a person turns the disc
    uint32_t from = 0, stillSince = 0;  // ms
    float last = 0.0f, low = 0.0f, high = 0.0f, up = 0.0f, down = 0.0f;       // rad. up and down: the longest way in each direction
  } turn_;
  uint16_t seen_[regs::STATUS.count] = {};

  void endRequest();
  void help();
  void status();
  void version();
  void set(const char* name, const char* value);
  void motorSetup(bool yes);
  void silent(const char* ms);
  void flash(bool sure);
  void restart();
  void silentResult(const grip::Silence& s, const char* mark);
  void listenLine();
  void direction(const char* hand);
  void watchTurn();
  void endTurn(const char* text);
  void logLine();
  void report();
  void reply(regs::Reply r);
  void readStatus(uint16_t (&s)[regs::STATUS.count]) { app_.read(regs::STATUS.start, regs::STATUS.count, s); }
};

}  // namespace app
