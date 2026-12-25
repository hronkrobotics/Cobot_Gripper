// The firmware core wired to the simulated gripper, with a Modbus master on the bus and a terminal on USB.
#pragma once
#include <functional>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "button.h"
#include "console.h"
#include "modbus.h"
#include "registers.h"
#include "sim.h"
#include "test.h"

using Bytes = std::vector<uint8_t>;

inline Bytes hex(const char* text) {
  Bytes out;
  int value = 0, digits = 0;
  for (; *text != 0; text++) {
    if (*text == ' ') continue;
    value = value * 16 + (*text <= '9' ? *text - '0' : (*text | 32) - 'a' + 10);
    if (++digits % 2 == 0) {
      out.push_back(static_cast<uint8_t>(value));
      value = 0;
    }
  }
  return out;
}

inline std::string text(const Bytes& data) {
  std::string out;
  char buf[4];
  for (uint8_t b : data) {
    snprintf(buf, sizeof buf, "%02X ", b);
    out += buf;
  }
  if (!out.empty()) out.pop_back();
  return out;
}

inline Bytes withCrc(Bytes data) {
  const uint16_t crc = cg::crc16(data.data(), data.size());
  data.push_back(static_cast<uint8_t>(crc));
  data.push_back(static_cast<uint8_t>(crc >> 8));
  return data;
}

class Memory : public cg::Storage {
 public:
  std::map<std::string, Bytes> data;
  int writes = 0;
  bool busy = false;               // the bus is talking, a write has to wait
  bool ready() override { return !busy; }
  size_t load(const char* key, void* out, size_t size) override {
    const auto it = data.find(key);
    if (it == data.end() || it->second.size() > size) return 0;
    std::copy(it->second.begin(), it->second.end(), static_cast<uint8_t*>(out));
    return it->second.size();
  }
  bool save(const char* key, const void* in, size_t size) override {
    const uint8_t* p = static_cast<const uint8_t*>(in);
    data[key].assign(p, p + size);
    writes++;
    return true;
  }
};

class Terminal : public cg::Port {
 public:
  std::vector<std::string> lines;
  Bytes sent;
  void print(const char* line) override { lines.push_back(line); }
  void send(const uint8_t* data, size_t size) override { sent.insert(sent.end(), data, data + size); }
  bool has(const std::string& part) const {
    for (const auto& l : lines)
      if (l.find(part) != std::string::npos) return true;
    return false;
  }
};

struct Status {
  bool activated = false, going = false;
  int state = 0, contact = 0, fault = 0, echo = 0, position = 0, milliamps = 0;
};

class Rig {
 public:
  Memory memory;
  Sim sim;
  Terminal usb;
  struct Firmware {
    cg::Settings settings;
    cg::Gripper gripper;
    cg::Registers registers;
    cg::RtuPort bus;
    cg::Console console;
    cg::ButtonLed button;
    Firmware(Memory& m, Terminal& t)
        : gripper(settings, m), registers(gripper, settings), bus(registers), console(gripper, settings, registers, t),
          button(gripper, settings) {
      gripper.begin();
    }
  };
  std::unique_ptr<Firmware> fw;
  bool polling = true;             // the master reads the status every 20 ms
  bool ledOn = false;
  std::function<void(cg::Sensors&)> spoil;        // disturbs what the board reads
  std::function<int()> lose;                      // ms that the control loop loses before this cycle
  int writesWithMotorOn = 0;       // to the flash, that would stop the step pulses

  explicit Rig(const SimConfig& c = SimConfig(), uint32_t seed = 1) : sim(c, seed) { boot(); }

  cg::Gripper& g() { return fw->gripper; }
  void boot() {
    fw.reset(new Firmware(memory, usb));
    sim.restart();
  }

  void ms(int n) {
    while (n-- > 0) {
      const int lost = lose ? lose() : 0;
      sim.run(lost * 0.001);
      time_ += static_cast<uint64_t>(1 + lost);
      cg::Sensors s = sim.sensors();
      s.late = static_cast<uint8_t>(lost);
      if (spoil) spoil(s);
      cg::MotorCmd m;
      const int writes = memory.writes;
      fw->gripper.tick(s, m);
      if (enabled && memory.writes != writes) writesWithMotorOn++;
      fw->console.tick();
      ledOn = fw->button.tick(!(ledOn || sim.button));
      sim.run(sim.c.loopDelay);
      sim.command(m);
      sim.run(0.001 - sim.c.loopDelay);
      enabled = m.enable;
      everEnabled |= m.enable;
      if (polling && time_ % 20 == 0) (void)status();
    }
  }
  bool enabled = false, everEnabled = false;

  // ---- Modbus master ----
  Bytes ask(const Bytes& request) {
    const uint32_t us = static_cast<uint32_t>(time_ * 1000);
    for (uint8_t b : request) fw->bus.receive(b, us);
    uint8_t reply[cg::RTU_MAX];
    const size_t n = fw->bus.poll(us + 1750, reply);
    return Bytes(reply, reply + n);
  }
  std::string ask(const char* request) { return text(ask(hex(request))); }

  void write(int action, int position = 0, int speed = 255, int force = 255) {
    const Bytes request{9, 16, 3, 0xE8, 0, 3, 6, static_cast<uint8_t>(action), 0, 0, static_cast<uint8_t>(position),
                        static_cast<uint8_t>(speed), static_cast<uint8_t>(force)};
    CHECK_EQ(text(ask(withCrc(request))), "09 10 03 E8 00 03 01 30");
  }
  void go(int position, int speed = 255, int force = 255) { write(9, position, speed, force); }
  int reg(int address) {
    const Bytes r = ask(withCrc({9, 3, static_cast<uint8_t>(address >> 8), static_cast<uint8_t>(address), 0, 1}));
    return r.size() == 7 ? r[3] << 8 | r[4] : -1;
  }
  Status status() {
    const Bytes r = ask(hex("09 03 07 D0 00 03 04 0E"));
    Status s;
    if (r.size() != 11) {
      failed(__FILE__, __LINE__, "no status reply");
      return s;
    }
    s.activated = r[3] & 1;
    s.going = r[3] >> 3 & 1;
    s.state = r[3] >> 4 & 3;
    s.contact = r[3] >> 6;
    s.fault = r[5];
    s.echo = r[6];
    s.position = r[7];
    s.milliamps = 10 * r[8];
    return s;
  }

  // ---- longer steps ----
  // Runs until the fingers stop, returns the time in ms, or -1.
  int finish(int limit = 30000) {
    for (int t = 0; t < limit; t++) {
      const Status s = status();
      if (s.state != 1 && (!s.going || s.contact != 0)) return t;
      ms(1);
    }
    return -1;
  }
  bool activate() {
    write(0);
    write(1);
    finish();
    const Status s = status();
    return s.state == 3 && s.fault == 0;
  }
  int moveTo(int position, int speed = 255, int force = 255) {
    go(position, speed, force);
    return finish();
  }
  void type(const char* line) {
    for (; *line != 0; line++) fw->console.receive(static_cast<uint8_t>(*line));
    fw->console.receive('\n');
  }

 private:
  uint64_t time_ = 0;
};
