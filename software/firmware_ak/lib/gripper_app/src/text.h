// Builds one line of text without printf, which would pull in double precision math.
#pragma once
#include <stddef.h>
#include <stdint.h>

#include <cmath>

namespace app {

// The USB port. Both calls must return at once.
class Port {
 public:
  virtual ~Port() = default;
  virtual void print(const char* line) = 0;                    // one line of text, without line end
  virtual void send(const uint8_t* data, size_t size) = 0;     // a Modbus reply
};

class Line {
 public:
  Line() = default;
  explicit Line(const char* text) { s(text); }

  Line& s(const char* text) {
    while (*text) put(*text++);
    return *this;
  }
  Line& n(long v) {
    if (v < 0) put('-');
    digits(v < 0 ? 0ul - static_cast<unsigned long>(v) : static_cast<unsigned long>(v), 1);
    return *this;
  }
  Line& f(float v, int decimals) {               // fixed point, 0 to 3 decimals
    unsigned long scale = 1;
    for (int i = 0; i < decimals; i++) scale *= 10;
    const long all = std::lround((v > -99999.0f ? (v < 99999.0f ? v : 99999.0f) : -99999.0f) * static_cast<float>(scale));
    const unsigned long size = all < 0 ? 0ul - static_cast<unsigned long>(all) : static_cast<unsigned long>(all);
    if (all < 0) put('-');
    digits(size / scale, 1);
    if (decimals > 0) {
      put('.');
      digits(size % scale, decimals);
    }
    return *this;
  }
  Line& pad(size_t column) {
    while (n_ < column) put(' ');
    return *this;
  }
  const char* str() const { return text_; }

 private:
  char text_[200] = {};
  size_t n_ = 0;

  void put(char c) {
    if (n_ + 1 < sizeof text_) text_[n_++] = c;
  }
  void digits(unsigned long v, int least) {
    char buf[12];
    int k = 0;
    while (v > 0 || k < least) {
      buf[k++] = static_cast<char>('0' + v % 10);
      v /= 10;
    }
    while (k > 0) put(buf[--k]);
  }
};

}  // namespace app
