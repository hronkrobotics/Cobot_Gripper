// The USB port: short text commands for people, and Modbus requests for programs, on the same line.
// A Modbus request starts with the slave id and a function code. Function codes are control characters that never
// appear in typed text, so both can share the port.
#pragma once
#include "bench.h"
#include "registers.h"
#include "text.h"

namespace cg {

class Console {
 public:
  Console(Gripper& gripper, Settings& settings, Registers& registers, Port& port)
      : gripper_(gripper), settings_(settings), registers_(registers), port_(port), bench_(gripper, settings, port) {}

  void setId(uint8_t id) { id_ = id; }
  void receive(uint8_t byte);
  void tick();                          // every ms
  void run(char* line);                 // one text command
  uint32_t requests() const { return requests_; }
  const Bench& bench() const { return bench_; }

 private:
  Gripper& gripper_;
  Settings& settings_;
  Registers& registers_;
  Port& port_;
  Bench bench_;
  uint8_t id_ = 9, last_ = 0;
  uint8_t in_[RTU_MAX];
  size_t n_ = 0;
  int idle_ = 0;
  bool binary_ = false, talk_ = false, tooLong_ = false;
  uint32_t requests_ = 0;
  State state_ = State::RESET;
  Contact contact_ = Contact::MOVING;
  Fault fault_ = Fault::NONE;

  void endRequest();
  void help();
  void status();
  void set(const char* name, const char* value);
  void move(float mm);
  void percent(SettingId id, const char* value);
  void report();
  void say(const Line& line);
};

uint8_t byteFromPercent(int percent);

}  // namespace cg
