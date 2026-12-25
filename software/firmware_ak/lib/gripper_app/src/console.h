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
  Console(App& app, Port& port, Health health = nullptr) : app_(app), port_(port), health_(health) {}
  void receive(uint8_t byte);
  void tick(uint32_t now);              // every ms
  void run(char* line);                 // one text command

 private:
  App& app_;
  Port& port_;
  Health health_;
  uint8_t in_[RTU_MAX], last_ = 0;
  size_t n_ = 0;
  uint32_t now_ = 0, byteAt_ = 0, askedAt_ = 0, lookAt_ = 0, logAt_ = 0, listenAt_ = 0, frames_ = 0;
  int trials_ = 0, silences_ = 0;
  uint32_t logEvery_ = 0;               // ms, 0 = off
  int questions_ = 0;                   // answers still needed before the motor setup or the silent line
  int silentMs_ = 0;                    // the question is about a silent line of so many ms, 0 = about the motor setup
  bool binary_ = false, tooLong_ = false, talk_ = false, listen_ = false;
  uint16_t seen_[regs::STATUS.count] = {};

  void endRequest();
  void help();
  void status();
  void version();
  void set(const char* name, const char* value);
  void motorSetup(bool yes);
  void silent(const char* ms);
  void silentResult(const grip::Silence& s, const char* mark);
  void listenLine();
  void logLine();
  void report();
  void reply(regs::Reply r);
  void readStatus(uint16_t (&s)[regs::STATUS.count]) { app_.read(regs::STATUS.start, regs::STATUS.count, s); }
};

}  // namespace app
