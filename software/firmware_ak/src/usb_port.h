// The USB port. Everything goes through a buffer here, so nothing ever waits for the computer.
#pragma once
#include "console.h"

class UsbPort : public app::Port {
 public:
  void begin();
  int read();                                                  // next byte, or -1
  void tick();                                                 // sends what waits in the buffer
  void print(const char* line) override;
  void send(const uint8_t* data, size_t size) override;
  static const app::Console::Loader LOADER;                    // starts the chip so that it waits for new firmware. nullptr = not needed

 private:
  static constexpr size_t SIZE = 8192;
  uint8_t buffer_[SIZE];
  size_t head_ = 0, count_ = 0;

  bool fits(size_t size) const { return SIZE - count_ >= size; }
  void put(const uint8_t* data, size_t size);
};
