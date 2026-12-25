// src/can_port.cpp against a pretended CAN controller, also when the bus fails.
#include "../src/can_port.cpp"

#include "check.h"

TEST(can_port_sends_each_frame_once_and_keeps_nothing) {
  CanPort can;
  CHECK(can.begin(8, 10));
  CHECK_EQ(fakeCan.bitrate, 1000000);
  CHECK_EQ(fakeCan.general.tx_queue_len, 0u);
  ak::Frame f = ak::encodeMit(ak::AK45_10, 10, {});
  can.send(f);
  CHECK(fakeCan.sent.size() == 1 && fakeCan.sent[0].ss && fakeCan.sent[0].extd && fakeCan.sent[0].identifier == f.id && fakeCan.sent[0].data_length_code == 8);
  twai_message_t m = {};
  m.extd = 1;
  m.identifier = 0x290A;
  m.data_length_code = 15;                      // broken length
  fakeCan.waiting.push_back(m);
  CHECK(can.receive(f) && f.length == 0 && f.id == 0x290A && f.extended);
  CHECK(!can.receive(f));
}

TEST(can_port_comes_back_after_bus_off) {
  CanPort can;
  can.begin(8, 10);
  const ak::Frame f = ak::encodeMit(ak::AK45_10, 10, {});
  for (int round = 1; round <= 3; round++) {
    fakeCan.sent.clear();
    fakeCan.state = TWAI_STATE_BUS_OFF;
    int ms = 0;
    while (ms < 100) {
      can.tick();
      can.send(f);
      ms++;
      if (fakeCan.state == TWAI_STATE_RUNNING) break;
      CHECK(fakeCan.sent.empty());              // nothing is kept for later
    }
    CHECK(ms < 10);
    CHECK_EQ(fakeCan.sent.size(), 1u);
    CHECK_EQ(can.failures(), static_cast<uint32_t>(round));
  }
}
