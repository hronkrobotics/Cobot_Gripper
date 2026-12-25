// Settings and memory in the flash of the ESP32.
#pragma once
#include <Preferences.h>

#include "board.h"
#include "hardware.h"

class FlashStore : public cg::Storage {
 public:
  void begin() { nvs_.begin("gripper", false); }

  size_t load(const char* key, void* data, size_t size) override {
    const size_t n = nvs_.getBytesLength(key);
    return n == 0 || n > size ? 0 : nvs_.getBytes(key, data, size);
  }
  bool save(const char* key, const void* data, size_t size) override { return nvs_.putBytes(key, data, size) == size; }
  bool ready() override { return busQuiet(); }       // the end of a reply cannot be handled during a write

 private:
  Preferences nvs_;
};
