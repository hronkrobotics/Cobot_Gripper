// Modbus RTU slave: function codes 03, 04, 06, 16 and 23. Like common two-finger grippers it stays silent on anything
// it does not understand, there are no exception replies.
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace cg {

// The registers behind the slave.
class RegisterBank {
 public:
  virtual ~RegisterBank() = default;
  virtual bool readRegisters(uint16_t first, uint16_t count, uint16_t* out) = 0;     // false: unknown address
  virtual bool writeRegisters(uint16_t first, uint16_t count, const uint16_t* in) = 0;
};

constexpr size_t RTU_MAX = 256;

// Length of a request, once enough bytes are there to know it. 0: need more bytes, -1: not a request.
int requestLength(const uint8_t* p, size_t n);

// One complete request with a good CRC in, reply out. Returns the length of the reply, 0 = stay silent.
size_t answer(const uint8_t* request, size_t n, RegisterBank& bank, uint8_t* reply);

// Finds requests in a byte stream and keeps the bus timing.
class RtuPort {
 public:
  RtuPort(RegisterBank& bank, uint8_t id = 9) : bank_(bank), id_(id) {}
  void setId(uint8_t id) { id_ = id; }
  void setBaud(uint32_t baud);                     // for the silent time before a reply
  void receive(uint8_t byte, uint32_t nowUs);
  // Call often. Returns the number of bytes to send now, 0 = nothing.
  size_t poll(uint32_t nowUs, uint8_t* reply);

  uint32_t frames() const { return frames_; }      // good requests for this slave
  uint32_t errors() const { return errors_; }      // requests for this slave with a bad CRC or cut short

 private:
  RegisterBank& bank_;
  uint8_t id_;
  uint8_t buf_[RTU_MAX];
  size_t n_ = 0, reply_ = 0;
  uint32_t last_ = 0, silence_ = 1750, frames_ = 0, errors_ = 0;
  uint8_t out_[RTU_MAX];
};

}  // namespace cg
