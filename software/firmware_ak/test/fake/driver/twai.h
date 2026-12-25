// A CAN controller as the ESP32 driver shows it, for test_can_port.cpp. Only what src/can_port.cpp uses.
#pragma once
#include <cstdint>
#include <deque>

using esp_err_t = int;
constexpr int ESP_OK = 0, ESP_FAIL = -1;
using gpio_num_t = int;
enum twai_mode_t { TWAI_MODE_NORMAL };
enum twai_state_t { TWAI_STATE_STOPPED, TWAI_STATE_RUNNING, TWAI_STATE_BUS_OFF, TWAI_STATE_RECOVERING };
struct twai_general_config_t { int tx, rx; twai_mode_t mode; uint32_t tx_queue_len, rx_queue_len; };
struct twai_timing_config_t { int bitrate; };
struct twai_filter_config_t { int all; };
#define TWAI_GENERAL_CONFIG_DEFAULT(tx, rx, mode) twai_general_config_t{tx, rx, mode, 5, 5}
#define TWAI_TIMING_CONFIG_1MBITS() twai_timing_config_t{1000000}
#define TWAI_FILTER_CONFIG_ACCEPT_ALL() twai_filter_config_t{1}
struct twai_message_t { uint32_t extd : 1, rtr : 1, ss : 1; uint32_t identifier; uint8_t data_length_code; uint8_t data[8]; };
struct twai_status_info_t { twai_state_t state; };

struct FakeCan {
  twai_general_config_t general{};
  int bitrate = 0;
  twai_state_t state = TWAI_STATE_STOPPED;
  std::deque<twai_message_t> sent, waiting;
  int recovery = 0;                    // ms that the bus needs to get well
};
inline FakeCan fakeCan;

inline int twai_driver_install(const twai_general_config_t* g, const twai_timing_config_t* t, const twai_filter_config_t*) { fakeCan = {}; fakeCan.general = *g; fakeCan.bitrate = t->bitrate; return ESP_OK; }
inline int twai_start() { if (fakeCan.state != TWAI_STATE_STOPPED) return ESP_FAIL; fakeCan.state = TWAI_STATE_RUNNING; return ESP_OK; }
inline int twai_initiate_recovery() { if (fakeCan.state != TWAI_STATE_BUS_OFF) return ESP_FAIL; fakeCan.state = TWAI_STATE_RECOVERING; fakeCan.recovery = 3; return ESP_OK; }
inline int twai_get_status_info(twai_status_info_t* s) {
  if (fakeCan.state == TWAI_STATE_RECOVERING && --fakeCan.recovery <= 0) fakeCan.state = TWAI_STATE_STOPPED;
  s->state = fakeCan.state;
  return ESP_OK;
}
inline int twai_transmit(const twai_message_t* m, int) { if (fakeCan.state != TWAI_STATE_RUNNING) return ESP_FAIL; fakeCan.sent.push_back(*m); return ESP_OK; }
inline int twai_receive(twai_message_t* m, int) { if (fakeCan.waiting.empty()) return ESP_FAIL; *m = fakeCan.waiting.front(); fakeCan.waiting.pop_front(); return ESP_OK; }
