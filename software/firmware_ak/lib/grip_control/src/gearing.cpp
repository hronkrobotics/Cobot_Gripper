#include "gearing.h"

namespace grip {

Gearing::Point Gearing::at(float angle) const {
  const Row &first = rows_[0], &last = rows_[count_ - 1];
  if (!(angle > first.angle)) return {first.opening + first.slope * (angle - first.angle), first.slope, first.spring};
  if (angle >= last.angle) return {last.opening + last.slope * (angle - last.angle), last.slope, last.spring};
  int i = 0;
  while (i < count_ - 2 && angle > rows_[i + 1].angle) i++;
  const Row &a = rows_[i], &b = rows_[i + 1];
  const float h = b.angle - a.angle, t = (angle - a.angle) / h, u = 1.0f - t, way = b.opening - a.opening;
  const float bend = u * (a.slope * h - way) - t * (b.slope * h - way);             // the cubic = straight line + t u bend
  Point p;
  p.opening = a.opening + t * way + t * u * bend;
  p.slope = (way + (u - t) * bend - t * u * (a.slope * h + b.slope * h - 2.0f * way)) / h;
  p.spring = a.spring + (b.spring - a.spring) * t;
  return p;
}

float Gearing::angle(float wanted) const {
  const Row &first = rows_[0], &last = rows_[count_ - 1];
  if (wanted <= first.opening) return first.angle + (wanted - first.opening) / first.slope;
  if (wanted >= last.opening) return last.slope > 0.0f ? last.angle + (wanted - last.opening) / last.slope : last.angle;
  int i = 0;
  while (i < count_ - 2 && wanted > rows_[i + 1].opening) i++;
  float low = rows_[i].angle, high = rows_[i + 1].angle;
  float x = low + (high - low) * (wanted - rows_[i].opening) / (rows_[i + 1].opening - rows_[i].opening);
  for (int k = 0; k < 16; k++) {                // Newton, kept inside the segment. Usually two rounds, more on a flat end
    const Point p = at(x);
    const float miss = p.opening - wanted;
    if (miss < 1e-4f && miss > -1e-4f) break;   // the ESP32-C3 calculates float in software
    (miss > 0.0f ? high : low) = x;
    x -= miss / p.slope;
    if (!(x >= low && x <= high)) x = 0.5f * (low + high);
  }
  return x;
}

float Gearing::steepest() const {
  float most = 0.0f;
  for (int i = 0; i < count_; i++) most = rows_[i].slope > most ? rows_[i].slope : most;
  return most;
}

float Gearing::strongestPull() const {
  float most = 0.0f;
  for (int i = 0; i < count_; i++) most = pull(i) > most ? pull(i) : most;
  return most;
}

bool Gearing::good() const {
  if (count_ < 2 || !(pairs_ >= 1.0f && pairs_ <= 1.5f) || !(efficiency_ > 0.0f && efficiency_ <= 1.0f) || !(maxAngle() - rows_[0].angle < 5.93f)) return false;           // 340 deg
  for (int i = 0; i < count_; i++) {
    if (!(rows_[i].spring >= 0.0f) || !(rows_[i].slope > 0.0f || (i == count_ - 1 && rows_[i].slope >= 0.0f))) return false;       // flat only at the end
    if (i > 0 && !(rows_[i].angle > rows_[i - 1].angle && rows_[i].opening > rows_[i - 1].opening)) return false;
  }
  for (int i = 0; i < 100; i++)
    if (!(slope(rows_[0].angle + (maxAngle() - rows_[0].angle) * static_cast<float>(i) / 100.0f) > 0.0f)) return false;
  return true;
}

}  // namespace grip
