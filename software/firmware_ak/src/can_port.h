// CAN bus at 1 Mbit/s. Nothing here waits.
//
// Every frame is tried exactly once and there is no send queue. So a repaired cable never delivers an old command.
#pragma once
#include <driver/twai.h>

#include "app.h"

class CanPort : public app::CanBus {
 public:
  bool begin(int txPin, int rxPin);
  void tick();                                   // every ms: brings the bus back after a failure
  bool receive(ak::Frame& f) override;
  void send(const ak::Frame& f) override;
  uint32_t failures() const { return failures_; }          // times the bus was off

 private:
  bool running_ = false;
  uint32_t failures_ = 0;
};
