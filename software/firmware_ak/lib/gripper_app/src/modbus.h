// Modbus RTU slave: functions 03, 04, 06, 16 and 23, with error replies. The rules are in software/registers/README.md.
#pragma once
#include <stddef.h>
#include <stdint.h>

#include "gripper_registers.h"

namespace app {

// The registers behind the slave.
class RegisterBank {
 public:
  virtual ~RegisterBank() = default;
  virtual regs::Reply read(uint16_t first, uint16_t count, uint16_t* out) = 0;
  virtual regs::Reply write(uint16_t first, uint16_t count, const uint16_t* in) = 0;
  virtual void heard() = 0;                        // a good message came in: the robot is still there
};

constexpr size_t RTU_MAX = 256;

uint16_t crc16(const uint8_t* data, size_t n);

// Length of a request, once enough bytes are there to know it. 0: need more bytes, -1: not a request.
int requestLength(const uint8_t* p, size_t n);

// One complete request with a good check sum in, reply out. Returns the length of the reply.
size_t answer(const uint8_t* request, RegisterBank& bank, uint8_t* reply);

// Finds requests in a byte stream and keeps the bus timing. For the RS485 side.
class RtuPort {
 public:
  explicit RtuPort(RegisterBank& bank) : bank_(bank) {}
  void setId(uint8_t id) { id_ = id; }
  void receive(uint8_t byte, uint32_t nowUs);
  // Call often. Returns the number of bytes to send now, 0 = nothing.
  size_t poll(uint32_t nowUs, uint8_t* reply);

  uint32_t frames() const { return frames_; }      // good requests for this slave
  uint32_t errors() const { return errors_; }      // requests for this slave with a bad check sum or cut short

 private:
  static constexpr uint32_t SILENCE = 1750;        // us before a reply, the value of the Modbus standard above 19200 baud
  RegisterBank& bank_;
  uint8_t id_ = regs::SLAVE_ID;
  uint8_t buf_[RTU_MAX], out_[RTU_MAX];
  size_t n_ = 0, reply_ = 0;
  uint32_t last_ = 0, frames_ = 0, errors_ = 0;
};

}  // namespace app
