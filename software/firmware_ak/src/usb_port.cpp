#include "usb_port.h"

#include <Arduino.h>

void UsbPort::begin() {
  Serial.setRxBufferSize(1024);
  Serial.setTxBufferSize(1024);
  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);
}

int UsbPort::read() { return Serial.available() > 0 ? Serial.read() : -1; }

void UsbPort::put(const uint8_t* data, size_t size) {
  while (size-- > 0) {
    buffer_[(head_ + count_) % SIZE] = *data++;
    count_++;
  }
}

// If the computer does not read, whole lines are left out, never parts of one.
void UsbPort::print(const char* line) {
  const size_t size = strlen(line);
  if (!fits(size + 2)) return;
  put(reinterpret_cast<const uint8_t*>(line), size);
  put(reinterpret_cast<const uint8_t*>("\r\n"), 2);
}

void UsbPort::send(const uint8_t* data, size_t size) {
  if (fits(size)) put(data, size);
}

void UsbPort::tick() {
  if (count_ == 0) return;
  const size_t room = static_cast<size_t>(Serial.availableForWrite());
  size_t n = min(count_, min(SIZE - head_, room));
  if (n == 0) return;
  n = Serial.write(buffer_ + head_, n);
  head_ = (head_ + n) % SIZE;
  count_ -= n;
}
