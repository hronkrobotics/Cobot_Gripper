// The whole firmware without the board: simulated gripper, registers behind real Modbus frames, text commands, fake flash.
#pragma once
#include <cstring>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "check.h"
#include "console.h"
#include "panel.h"
#include "plant.h"

using Bytes = std::vector<uint8_t>;

struct FakeBoard : app::Platform {
  std::map<std::string, Bytes> flash;
  int locked = 0, saves = 0;
  bool broken = false;                         // the flash refuses everything
  void lock() override { CHECK(locked == 0); locked++; }
  void unlock() override { locked--; CHECK(locked == 0); }
  size_t load(const char* key, void* data, size_t size) override {
    const auto it = flash.find(key);
    if (it == flash.end()) return 0;
    std::memcpy(data, it->second.data(), std::min(size, it->second.size()));
    return it->second.size();
  }
  bool save(const char* key, const void* data, size_t size) override {
    CHECK(locked == 0);                        // the control task would wait for the flash
    saves++;
    if (broken) return false;
    flash[key].assign(static_cast<const uint8_t*>(data), static_cast<const uint8_t*>(data) + size);
    return true;
  }
  bool erase(const char* key) override {
    CHECK(locked == 0);
    if (broken) return false;
    flash.erase(key);
    return true;
  }
};

struct Screen : app::Port {
  std::vector<std::string> lines;
  Bytes sent;
  void print(const char* line) override { lines.push_back(line); }
  void send(const uint8_t* data, size_t size) override { sent.insert(sent.end(), data, data + size); }
  bool shows(const char* text) const {
    for (const auto& l : lines) if (l.find(text) != std::string::npos) return true;
    return false;
  }
};

inline Bytes withCrc(Bytes b) {
  const uint16_t crc = app::crc16(b.data(), b.size());
  b.push_back(static_cast<uint8_t>(crc));
  b.push_back(static_cast<uint8_t>(crc >> 8));
  return b;
}
inline Bytes readFrame(uint16_t first, uint16_t count, uint8_t function = 3, uint8_t id = 9) {
  return withCrc({id, function, uint8_t(first >> 8), uint8_t(first), uint8_t(count >> 8), uint8_t(count)});
}
inline Bytes writeFrame(uint16_t first, const std::vector<uint16_t>& v, uint8_t id = 9) {
  Bytes b{id, 16, uint8_t(first >> 8), uint8_t(first), 0, uint8_t(v.size()), uint8_t(2 * v.size())};
  for (uint16_t x : v) { b.push_back(uint8_t(x >> 8)); b.push_back(uint8_t(x)); }
  return withCrc(b);
}

inline int restartsForFlash = 0;               // how often the board would have restarted to wait for new firmware

// Everything that is gone after a reset. The Machine and the flash stay.
struct Brain {
  app::App app;
  app::RtuPort bus;
  Screen screen;
  app::Console console;
  app::ButtonLed button;
  Brain(app::Platform& p, float brakeWatts, bool needsCommand = true) : app(p, brakeWatts), bus(app), console(app, screen, nullptr, needsCommand ? +[] { restartsForFlash++; } : nullptr), button(app) { app.begin(); }
};

class Rig : public app::CanBus {
 public:
  sim::Machine m;
  FakeBoard board;
  std::unique_ptr<Brain> brain;
  bool pressed = false, light = false;
  float brakeWatts = 0;
  bool needsCommand = true;                    // the ESP32-S3 does, the ESP32-C3 does not
  // It knows already which way its motor turns, as after the command "direction"
  explicit Rig(const sim::World& w = {}, double opening = 1, double zero = 0.7) : m(w, opening, zero) {
    m.w.steps = 20;
    reset();
    app().learnDirection(w.clockwise);
    board.saves = 0;
  }
  app::App& app() { return brain->app; }
  Screen& screen() { return brain->screen; }
  void reset() { brain = std::make_unique<Brain>(board, brakeWatts, needsCommand); }
  void forgetAll() { board.flash.clear(); reset(); }                                       // a new board

  void step() {
    m.before();
    app().control(m.now, m.volts(), *this, m.brakeAmps());
    light = brain->button.tick(!pressed);
    m.after();
    app().serve();
    brain->console.tick(m.now);
    us_ += 1000;
  }
  void run(int ms) { for (int i = 0; i < ms; i++) step(); }
  // Runs like run(), while the robot reads the status ten times a second.
  void busy(int ms) { for (int i = 0; i < ms; i++) { if (i % 100 == 0) exchange(readFrame(2000, 4)); step(); } }

  Bytes exchange(const Bytes& request) {       // over RS485
    for (uint8_t b : request) brain->bus.receive(b, us_);
    us_ += 1800;
    Bytes reply(app::RTU_MAX);
    reply.resize(brain->bus.poll(us_, reply.data()));
    return reply;
  }
  // 0 = accepted, else the error reply. -1 = no reply
  int write(uint16_t first, const std::vector<uint16_t>& v) {
    const Bytes r = exchange(writeFrame(first, v));
    return r.size() == 8 ? 0 : r.size() == 5 ? r[2] : -1;
  }
  std::vector<uint16_t> read(uint16_t first, uint16_t count) {
    const Bytes r = exchange(readFrame(first, count));
    std::vector<uint16_t> v;
    if (r.size() == 5u + 2 * count) for (int i = 0; i < count; i++) v.push_back(static_cast<uint16_t>(r[3 + 2 * i] << 8 | r[4 + 2 * i]));
    return v;
  }
  uint16_t get(uint16_t address) { const auto v = read(address, 1); return v.empty() ? 0 : v[0]; }
  unsigned bits(const regs::Bits& b) { return b.get(get(b.address)); }
  int state() { return get(regs::STATE.address); }
  int detail() { return get(regs::DETAIL.address); }
  int reason() { return get(regs::STOP_REASON.address); }
  int fault() { return static_cast<int>(bits(regs::gFLT)); }
  double opening() { return get(regs::OPENING.address) * 0.1; }

  bool home(int type) {
    run(50);                                   // until the motor has been heard
    write(1000, {0});
    if (write(1200, {4663, static_cast<uint16_t>(type)}) != 0) return false;
    for (int i = 0; i < 250 && bits(regs::gSTA) == 1; i++) busy(100);
    return state() == 2;
  }
  void activate() { write(1000, {0}); write(1000, {256}); busy(300); }
  int move(double mm, int speed, double force, double width = 0) {
    return write(1100, {static_cast<uint16_t>(mm * 10), static_cast<uint16_t>(speed), static_cast<uint16_t>(force * 10), static_cast<uint16_t>(width * 10)});
  }
  // A part between the fingers. A hand that stands too far closed opens first, as a robot has to do it.
  void put(double width) {
    if (m.opening() < width + 3) { move(std::fmin(width + 20, m.g().gearing.maxOpening()), 125, 60); wait(); }
    m.w.part = width;
  }
  void wait(int limit = 100) { for (int i = 0; i < limit && bits(regs::gGTO) == 1 && bits(regs::gOBJ) == 0; i++) busy(100); busy(500); }
  void type(const char* text) { for (const char* p = text; *p; p++) brain->console.receive(static_cast<uint8_t>(*p)); brain->console.receive('\n'); }

 private:
  uint32_t us_ = 0;
  bool receive(ak::Frame& f) override { return m.next(f); }
  void send(const ak::Frame& f) override { m.command(f); }
};

inline sim::World worldOf(int link) { return link == 2 ? sim::irisWorld() : link ? sim::linkWorld() : sim::World{}; }
