#include "tmc2209.h"

#include "util.h"

namespace cg {
namespace tmc {

constexpr float SENSE_OHMS = 0.11f + 0.02f;      // resistor on the module plus 20 mohm inside the chip

uint8_t crc(const uint8_t* data, size_t n) {
  uint8_t c = 0;
  while (n--) {
    uint8_t b = *data++;
    for (int i = 0; i < 8; i++, b = static_cast<uint8_t>(b >> 1))
      c = static_cast<uint8_t>(((c >> 7) ^ (b & 1)) ? (c << 1) ^ 0x07 : c << 1);
  }
  return c;
}

void writeMessage(uint8_t address, uint8_t reg, uint32_t value, uint8_t out[8]) {
  out[0] = 0x05;
  out[1] = address;
  out[2] = static_cast<uint8_t>(reg | 0x80);
  for (int i = 0; i < 4; i++) out[3 + i] = static_cast<uint8_t>(value >> (24 - 8 * i));
  out[7] = crc(out, 7);
}

void readMessage(uint8_t address, uint8_t reg, uint8_t out[4]) {
  out[0] = 0x05;
  out[1] = address;
  out[2] = reg;
  out[3] = crc(out, 3);
}

bool parseReply(const uint8_t in[8], uint8_t reg, uint32_t& value) {
  if (in[0] != 0x05 || in[1] != 0xFF || in[2] != reg || crc(in, 7) != in[7]) return false;
  value = 0;
  for (int i = 0; i < 4; i++) value = value << 8 | in[3 + i];
  return true;
}

Config config(float peakAmps) {
  Config c;
  // internal current reference, spreadCycle, UART instead of the PDN function, microsteps from CHOPCONF, step filter
  c.gconf = 1u << 2 | 1u << 6 | 1u << 7 | 1u << 8;
  // Current steps of 1/32 of full scale. The low range (0.18 V) is finer, use it if it is enough.
  const float low = 32.0f * peakAmps * SENSE_OHMS / 0.18f - 1.0f, high = 32.0f * peakAmps * SENSE_OHMS / 0.325f - 1.0f;
  const bool fine = low <= 31.0f;
  const uint32_t scale = static_cast<uint32_t>(lroundf(clamp(fine ? low : high, 0.0f, 31.0f)));
  c.iholdIrun = 1u << 16 | scale << 8 | scale;   // same current when standing still
  // toff 3, hstrt 5, tbl 2 (chip defaults), 1/16 microsteps, interpolated to 1/256
  c.chopconf = 0x10000000u | 4u << 24 | (fine ? 1u << 17 : 0u) | 2u << 15 | 0x53u;
  return c;
}

}  // namespace tmc
}  // namespace cg
