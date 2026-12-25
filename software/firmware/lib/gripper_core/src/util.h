// Small helpers. The core uses float only, the ESP32-C3 has no floating point unit.
#pragma once
#include <math.h>
#include <stddef.h>
#include <stdint.h>

namespace cg {

constexpr float PI_F = 3.14159265f;

template <class T>
constexpr T clamp(T v, T lo, T hi) {
  return v < lo ? lo : (v > hi ? hi : v);
}
template <class T>
constexpr T min2(T a, T b) {
  return b < a ? b : a;
}
template <class T>
constexpr T max2(T a, T b) {
  return a < b ? b : a;
}
inline float signOf(float v) { return v < 0.0f ? -1.0f : 1.0f; }

// First order low-pass. k = dt / time constant.
inline void lowPass(float& state, float value, float k) { state += (value - state) * k; }

uint16_t crc16(const uint8_t* data, size_t n);  // Modbus CRC, low byte goes first on the wire

}  // namespace cg
