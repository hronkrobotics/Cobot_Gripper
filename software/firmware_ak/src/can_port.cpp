#include "can_port.h"

#include <string.h>

bool CanPort::begin(int txPin, int rxPin) {
  twai_general_config_t general = TWAI_GENERAL_CONFIG_DEFAULT(static_cast<gpio_num_t>(txPin), static_cast<gpio_num_t>(rxPin), TWAI_MODE_NORMAL);
  general.tx_queue_len = 0;
  general.rx_queue_len = 32;                     // 1000 frames per second, so this is 32 ms
  const twai_timing_config_t timing = TWAI_TIMING_CONFIG_1MBITS();
  const twai_filter_config_t filter = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  if (twai_driver_install(&general, &timing, &filter) != ESP_OK) return false;
  running_ = twai_start() == ESP_OK;
  return running_;
}

void CanPort::tick() {
  twai_status_info_t s;
  if (twai_get_status_info(&s) != ESP_OK) return;
  if (s.state == TWAI_STATE_BUS_OFF) {
    // Too many errors: the chip has left the bus. Coming back takes 128 quiet moments on the bus, about 1.4 ms.
    if (running_) failures_++;
    running_ = false;
    twai_initiate_recovery();
  } else if (s.state == TWAI_STATE_STOPPED) {    // recovered
    running_ = twai_start() == ESP_OK;
  }
}

bool CanPort::receive(ak::Frame& f) {
  twai_message_t m;
  if (twai_receive(&m, 0) != ESP_OK) return false;
  f = ak::Frame{};
  f.id = m.identifier;
  f.extended = m.extd;
  f.length = m.rtr || m.data_length_code > 8 ? 0 : m.data_length_code;
  memcpy(f.data, m.data, f.length);
  return true;
}

void CanPort::send(const ak::Frame& f) {
  if (!running_) return;
  twai_message_t m = {};
  m.extd = f.extended;
  m.ss = 1;                                      // single shot: no repeats
  m.identifier = f.id;
  m.data_length_code = f.length;
  memcpy(m.data, f.data, f.length);
  twai_transmit(&m, 0);                          // fails if the last frame is still going out. Then this one is dropped
}
