// Messages for the UART pin of a TMC2209 driver. Optional: only used with the setting tmc = 1.
// It sets the motor current by software and switches to spreadCycle, which holds the current at standstill.
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace cg {
namespace tmc {

constexpr uint8_t GCONF = 0x00, IFCNT = 0x02, IHOLD_IRUN = 0x10, CHOPCONF = 0x6C;

uint8_t crc(const uint8_t* data, size_t n);
void writeMessage(uint8_t address, uint8_t reg, uint32_t value, uint8_t out[8]);
void readMessage(uint8_t address, uint8_t reg, uint8_t out[4]);
bool parseReply(const uint8_t in[8], uint8_t reg, uint32_t& value);

struct Config {
  uint32_t gconf, chopconf, iholdIrun;
};
Config config(float peakAmps);        // for 0.11 ohm sense resistors, 1/16 microsteps

}  // namespace tmc
}  // namespace cg
