// AS5600 angle to screw position. 4096 counts per turn = 200 full steps = 2 mm of rack.
#pragma once
#include <stdint.h>

namespace cg {

constexpr float COUNTS_PER_TURN = 4096.0f;
constexpr float STEPS_PER_TURN = 200.0f;                               // motor full steps
constexpr float COUNTS_PER_STEP = COUNTS_PER_TURN / STEPS_PER_TURN;    // 20.48

// Once per turn error of the sensor (magnet off centre or tilted), as a sum of four harmonics, in full steps.
struct TurnError {
  static constexpr int N = 4;
  float cosine[N] = {}, sine[N] = {};
  float at(uint16_t raw) const;
};

// Counts turns and applies the error table. Positive steps open the fingers.
class Encoder {
 public:
  void start(uint16_t raw);
  // ms: time since the last good reading. False: the screw cannot have turned like that, a bit error on the cable.
  // The reading is ignored then.
  bool update(uint16_t raw, int ms = 1);
  void setSign(int sign) { sign_ = sign < 0 ? -1.0f : 1.0f; }
  float sign() const { return sign_; }
  void setError(const TurnError& e);
  void clearError();

  uint16_t raw() const { return raw_; }
  int32_t counts() const { return counts_; }
  float steps() const;  // full steps since start(), corrected

 private:
  static constexpr int CELLS = 64;
  static constexpr float JUMP = 50.0f;     // counts per ms. The motor can change its speed by 15, a hard stop by 40
  static constexpr int GAP = 20;           // ms, after a longer gap the old speed says nothing
  uint16_t raw_ = 0;
  int32_t counts_ = 0;     // unwrapped, continues the raw angle
  int32_t origin_ = 0;
  float sign_ = 1.0f;
  float table_[CELLS + 1] = {};
  float speed_ = 0.0f;     // counts per ms
};

// Fits TurnError from one full turn at constant speed.
// Feed it encoder minus motor field; the integral runs over the angle, so uneven sampling does no harm.
class TurnFit {
 public:
  void start(int32_t counts, float value);
  bool add(int32_t counts, float value);  // true when the turn is complete
  bool done() const { return done_; }
  float mean() const { return first_ + mean_; }
  const TurnError& error() const { return error_; }

 private:
  TurnError error_;
  int32_t last_ = 0;
  float first_ = 0.0f, lastValue_ = 0.0f, turned_ = 0.0f, mean_ = 0.0f;
  bool done_ = false;
};

}  // namespace cg
