#include "modbus.h"

#include <string.h>

#include "util.h"

namespace cg {

uint16_t crc16(const uint8_t* data, size_t n) {
  uint16_t crc = 0xFFFF;
  while (n--) {
    crc ^= *data++;
    for (int i = 0; i < 8; i++) crc = static_cast<uint16_t>(crc & 1 ? (crc >> 1) ^ 0xA001 : crc >> 1);
  }
  return crc;
}

static uint16_t word(const uint8_t* p) { return static_cast<uint16_t>(p[0] << 8 | p[1]); }

int requestLength(const uint8_t* p, size_t n) {
  if (n < 2) return 0;
  switch (p[1]) {
    case 3:
    case 4:
    case 6:
      return 8;
    case 16:
      if (n < 7) return 0;
      return p[6] == 2 * word(p + 4) && p[6] != 0 && p[6] <= 246 ? 9 + p[6] : -1;
    case 23:
      if (n < 11) return 0;
      return p[10] == 2 * word(p + 8) && p[10] != 0 && p[10] <= 242 ? 13 + p[10] : -1;
    default:
      return -1;
  }
}

static size_t finish(uint8_t* reply, size_t n) {
  const uint16_t crc = crc16(reply, n);
  reply[n] = static_cast<uint8_t>(crc);
  reply[n + 1] = static_cast<uint8_t>(crc >> 8);
  return n + 2;
}

static size_t readReply(const uint8_t* request, RegisterBank& bank, uint8_t* reply) {
  const uint16_t first = word(request + 2), count = word(request + 4);
  uint16_t values[125];
  if (count == 0 || count > 125 || !bank.readRegisters(first, count, values)) return 0;
  reply[0] = request[0];
  reply[1] = request[1];
  reply[2] = static_cast<uint8_t>(2 * count);
  for (int i = 0; i < count; i++) {
    reply[3 + 2 * i] = static_cast<uint8_t>(values[i] >> 8);
    reply[4 + 2 * i] = static_cast<uint8_t>(values[i]);
  }
  return finish(reply, 3u + 2u * count);
}

static bool writeValues(RegisterBank& bank, uint16_t first, uint16_t count, const uint8_t* data) {
  uint16_t values[123];
  for (int i = 0; i < count; i++) values[i] = word(data + 2 * i);
  return bank.writeRegisters(first, count, values);
}

size_t answer(const uint8_t* request, size_t n, RegisterBank& bank, uint8_t* reply) {
  if (requestLength(request, n) != static_cast<int>(n)) return 0;
  switch (request[1]) {
    case 3:
    case 4:
      return readReply(request, bank, reply);
    case 6:
      if (!writeValues(bank, word(request + 2), 1, request + 4)) return 0;
      memcpy(reply, request, 8);
      return 8;
    case 16:
      if (!writeValues(bank, word(request + 2), word(request + 4), request + 7)) return 0;
      memcpy(reply, request, 6);
      return finish(reply, 6);
    case 23:                  // write first, then read, so the reply already shows the new command
      if (readReply(request, bank, reply) == 0) return 0;                     // cannot be read: do not write either
      if (!writeValues(bank, word(request + 6), word(request + 8), request + 11)) return 0;
      return readReply(request, bank, reply);
    default:
      return 0;
  }
}

void RtuPort::setBaud(uint32_t baud) {
  // 3.5 characters of 11 bits, but never below 1.75 ms, as the Modbus standard says for fast links.
  silence_ = max2<uint32_t>(1750, 38500000u / (baud ? baud : 1));
}

void RtuPort::receive(uint8_t byte, uint32_t nowUs) {
  if (n_ == sizeof buf_) memmove(buf_, buf_ + 1, --n_);
  buf_[n_++] = byte;
  last_ = nowUs;
}

size_t RtuPort::poll(uint32_t nowUs, uint8_t* reply) {
  const uint32_t quiet = nowUs - last_;
  // Look for requests. Noise and messages of other slaves are skipped byte by byte. If the master sends the next
  // request before the reply, both are carried out, and the reply belongs to the last one.
  size_t at = 0;
  while (at < n_) {
    const uint8_t* p = buf_ + at;
    const int need = p[0] == id_ ? requestLength(p, n_ - at) : -1;
    if (need < 0) {
      at++;
      continue;
    }
    const size_t size = static_cast<size_t>(need);
    const bool complete = need > 0 && n_ - at >= size;
    if (!complete && quiet < 4 * silence_) break;            // more bytes may still come
    if (!complete || crc16(p, size) != 0) {
      errors_++;
      at++;
      continue;
    }
    frames_++;
    reply_ = answer(p, size, bank_, out_);
    at += size;
  }
  if (at > 0) memmove(buf_, buf_ + at, n_ -= at);
  if (reply_ == 0 || quiet < silence_) return 0;
  const size_t n = reply_;
  memcpy(reply, out_, n);
  reply_ = 0;
  n_ = 0;                                          // whatever came after the request is not for us
  return n;
}

}  // namespace cg
