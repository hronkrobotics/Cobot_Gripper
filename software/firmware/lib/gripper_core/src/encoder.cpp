#include "encoder.h"

#include "util.h"

namespace cg {

constexpr float RAD_PER_COUNT = 2.0f * PI_F / COUNTS_PER_TURN;

float TurnError::at(uint16_t raw) const {
  const float a = static_cast<float>(raw) * RAD_PER_COUNT;
  const float c1 = cosf(a), s1 = sinf(a);          // slow on the ESP32-C3, so only once for all harmonics
  float c = c1, s = s1, sum = 0.0f;
  for (int k = 0; k < N; k++) {
    sum += cosine[k] * c + sine[k] * s;
    const float next = c * c1 - s * s1;
    s = s * c1 + c * s1;
    c = next;
  }
  return sum;
}

void Encoder::start(uint16_t raw) {
  raw_ = raw & 4095u;
  counts_ = origin_ = raw_;
  speed_ = 0.0f;
}

// Compares the reading with the place where the last speed leads. That also counts the turns right after a gap.
bool Encoder::update(uint16_t raw, int ms) {
  raw &= 4095u;
  if (ms > GAP) speed_ = 0.0f;
  const float time = static_cast<float>(ms);
  const int expected = static_cast<int>(speed_ * time);
  int off = (static_cast<int>(raw) - static_cast<int>(raw_) - expected) % 4096;
  if (off > 2048) off -= 4096;
  if (off < -2048) off += 4096;
  if (fabsf(static_cast<float>(off)) > (JUMP + fabsf(speed_)) * time) return false;
  raw_ = raw;
  counts_ += expected + off;
  lowPass(speed_, static_cast<float>(expected + off) / time, 0.5f);
  return true;
}

void Encoder::clearError() {
  for (float& v : table_) v = 0.0f;
}

void Encoder::setError(const TurnError& e) {
  for (int i = 0; i <= CELLS; i++) table_[i] = e.at(static_cast<uint16_t>((i * 4096 / CELLS) & 4095));
}

float Encoder::steps() const {
  const int cell = raw_ >> 6;
  const float frac = static_cast<float>(raw_ & 63) * (1.0f / 64.0f);
  const float error = table_[cell] + (table_[cell + 1] - table_[cell]) * frac;
  return sign_ * static_cast<float>(counts_ - origin_) * (1.0f / COUNTS_PER_STEP) - error;
}

void TurnFit::start(int32_t counts, float value) {
  *this = TurnFit();
  last_ = counts;
  first_ = value;
}

bool TurnFit::add(int32_t counts, float value) {
  if (done_) return true;
  const float v = value - first_;
  float turn = static_cast<float>(counts > last_ ? counts - last_ : last_ - counts);
  if (turn > COUNTS_PER_TURN - turned_) turn = COUNTS_PER_TURN - turned_;
  const float a = 0.5f * static_cast<float>((counts & 4095) + (counts & 4095) + ((last_ - counts))) * RAD_PER_COUNT;
  const float area = 0.5f * (v + lastValue_) * turn / COUNTS_PER_TURN;
  const float c1 = cosf(a), s1 = sinf(a);
  float c = c1, s = s1;
  mean_ += area;
  for (int k = 0; k < TurnError::N; k++) {
    error_.cosine[k] += 2.0f * area * c;
    error_.sine[k] += 2.0f * area * s;
    const float next = c * c1 - s * s1;
    s = s * c1 + c * s1;
    c = next;
  }
  last_ = counts;
  lastValue_ = v;
  turned_ += turn;
  done_ = turned_ >= COUNTS_PER_TURN - 0.5f;
  return done_;
}

}  // namespace cg
