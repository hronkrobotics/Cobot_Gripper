// Pins of the carrier board. D0 to D10 are printed on both XIAO boards, so this one table fits the ESP32-S3 and
// the ESP32-C3.
#pragma once
#include <Arduino.h>
#include <hal/uart_ll.h>

constexpr uint8_t PIN_ENABLE = D0;               // EN of the driver, low = motor on. 10 k pull-up on the board
constexpr uint8_t PIN_SUPPLY = D1;               // 24 V through 100 k and 10 k
constexpr uint8_t PIN_BUS_SEND = D2;             // DE and /RE of the RS485 chip, high = send. 10 k pull-down
constexpr uint8_t PIN_STEP = D3;
constexpr uint8_t PIN_SDA = D4, PIN_SCL = D5;    // AS5600
constexpr uint8_t PIN_BUS_TX = D6, PIN_BUS_RX = D7;
constexpr uint8_t PIN_DIR = D8;
constexpr uint8_t PIN_BUTTON = D9;               // push button to GND, and LED with 1 k to 3V3
constexpr uint8_t PIN_DRIVER_UART = D10;         // UART pin of a TMC2209, through a jumper

// False while a reply is on its way out on Serial1. An interrupt right after the last stop bit switches the RS485
// chip back to listening. Anything that blocks interrupts for long has to wait for that.
inline bool busQuiet() { return uart_ll_is_tx_idle(UART_LL_GET_HW(1)); }
