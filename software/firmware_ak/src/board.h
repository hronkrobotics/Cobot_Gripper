// Everything that depends on the circuit board, from electrical/olga_board/README.md. If the wiring changes, change only this file.
// D0 to D10 are printed on both XIAO boards, so one table fits the ESP32-S3 and the ESP32-C3.
#pragma once
#include <Arduino.h>

constexpr uint8_t PIN_BRAKE = D0;                // current through the brake transistor. The brake works by itself, this pin only watches it
constexpr uint8_t PIN_SUPPLY = D1;               // 24 V of the robot through a divider, in front of the diode: drops at once
constexpr uint8_t PIN_BUS_SEND = D2;             // DE and /RE of the RS485 chip, high = send. 10 k to GND on the board
constexpr uint8_t PIN_BUS_TX = D6, PIN_BUS_RX = D7;
constexpr uint8_t PIN_CAN_TX = D8;               // the CAN chip has a pull-up, so the bus is quiet while the ESP32 starts
constexpr uint8_t PIN_CAN_RX = D10;              // JP3 only switches the 120 ohm at the end of the CAN line
constexpr uint8_t PIN_BUTTON = D9;               // push button to GND, and LED. Only pull it low or let it float
// D3, and D4 and D5 (I2C) are free for sensors. This firmware never touches them.

constexpr float SUPPLY_SCALE = (4.7f + 0.47f) / 0.47f;       // of the divider, 4.7 k and 470 ohm

constexpr float BRAKE_AMPS_PER_VOLT = 1.0f;      // the current makes its voltage on 1 ohm

// The springs push energy back while closing. The firmware closes so slowly that it needs no help. W that the brake may burn all
// the time, for faster closing. The board page allows up to 1, and only after its test step 7.
constexpr float BRAKE_WATTS = 0.0f;
