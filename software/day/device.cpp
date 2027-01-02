// The real firmware (firmware_ak/lib) with its simulated motor and fingers (firmware_ak/test), as a library for device.py.
// Bytes go in and out one by one, with the times of a 115200 baud line and in the order of loop() in firmware_ak/src/main.cpp.
#include "rig.h"

static int problems = 0;
void failed(const char* file, int line, const std::string& what) { problems++; std::fprintf(stderr, "CHECK %s:%d %s\n", file, line, what.c_str()); }
std::vector<TestCase>& allTests() { static std::vector<TestCase> none; return none; }
void note(const char*, ...) {}

constexpr double BYTE = 10.0 / 115.2;                      // ms
constexpr int RS485 = 0, USB = 1;

struct Line {                                              // one cable: bytes with the ms at which they arrive
  struct Byte { double at; uint8_t value; };
  std::deque<Byte> in, out;
  double inEnd = 0, outEnd = 0;
};

struct Device {
  Rig rig;
  Line line[2];
  uint32_t ms = 0, bootAt = 0;
  bool on = true;
  int bootMs = 300, motorBootMs = 300;                     // from 24 V until they talk, assumed
  uint32_t sentAtBoot = 0;
  Device(int kind, double part, double opening) : rig(world(kind, part), opening) { power(true); }               // kind: 0 rail, 1 link, 2 iris
  static sim::World world(int kind, double part) { sim::World w = kind == 2 ? sim::irisWorld() : worldOf(kind == 1); w.part = part; return w; }

  void power(bool now) {
    on = now;
    if (!on) rig.m.cutPower();
    else {
      rig.m.restorePower();
      rig.reset();
      bootAt = ms + bootMs;
      rig.m.canUp = false;
      sentAtBoot = rig.m.sent;
    }
    for (Line& l : line) l = Line{};
  }
  void print() {                                           // the USB port: text and Modbus replies share one stream
    Screen& s = rig.screen();
    for (const auto& t : s.lines) { for (char c : t + "\r\n") if (c) put(line[USB], static_cast<uint8_t>(c), 0); }
    for (uint8_t b : s.sent) put(line[USB], b, 0);
    s.lines.clear();
    s.sent.clear();
  }
  void put(Line& l, uint8_t b, double time) { l.outEnd = std::max(l.outEnd, double(ms)) + time; l.out.push_back({l.outEnd, b}); }
  bool cable = true;                                       // the data line of the motor
  void step() {
    ms++;
    rig.m.canUp = cable && on && ms >= bootAt - bootMs + motorBootMs;
    if (!on || ms < bootAt) {                              // nobody controls anything
      rig.m.before();
      ak::Frame f;
      while (rig.m.next(f)) {}
      rig.m.after();
      for (Line& l : line) l.in.clear();
      return;
    }
    rig.step();
    print();
    const uint32_t us = ms * 1000;
    Line &bus = line[RS485], &usb = line[USB];
    while (!bus.in.empty() && bus.in.front().at <= ms) { rig.brain->bus.receive(bus.in.front().value, us); bus.in.pop_front(); }
    uint8_t reply[app::RTU_MAX];
    const size_t n = rig.brain->bus.poll(us, reply);
    for (size_t i = 0; i < n; i++) put(bus, reply[i], BYTE);
    while (!usb.in.empty() && usb.in.front().at <= ms) { rig.brain->console.receive(usb.in.front().value); usb.in.pop_front(); print(); }
  }
};

#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C"
#endif
API Device* device_new(int kind, double part, double opening) { return new Device(kind, part, opening); }
API void device_free(Device* d) { delete d; }
API void device_run(Device* d, int ms) { while (ms-- > 0) d->step(); }
API void device_send(Device* d, int port, const uint8_t* bytes, int n) {
  Line& l = d->line[port];
  for (int i = 0; i < n; i++) { l.inEnd = std::max(l.inEnd, double(d->ms)) + (port == RS485 ? BYTE : 0.0); l.in.push_back({l.inEnd, bytes[i]}); }
}
API int device_receive(Device* d, int port, uint8_t* bytes, int most) {
  Line& l = d->line[port];
  int n = 0;
  while (n < most && !l.out.empty() && l.out.front().at <= d->ms) { bytes[n++] = l.out.front().value; l.out.pop_front(); }
  return n;
}
API void device_power(Device* d, int on) { d->power(on); }
API void device_set(Device* d, int what, double x) {
  sim::Machine& m = d->rig.m;
  switch (what) {
    case 0: m.w.part = x; break;
    case 1: d->cable = x != 0; break;
    case 2: m.w.volts = x; break;
    case 3: m.w.boardCelsius = x; break;
    case 4: m.motorFault = static_cast<uint8_t>(x); break;
    case 5: d->motorBootMs = static_cast<int>(x); break;
    case 6: m.peakForce = x; break;
    case 7: m.hand = x; break;
    default: m.w.brakeBroken = x != 0;
  }
}
API double device_get(Device* d, int what) {
  const sim::Machine& m = d->rig.m;
  switch (what) {
    case 0: return m.opening();
    case 1: return m.padForce;
    case 2: return m.peakForce;
    case 3: return m.fingerSpeed();
    case 4: return m.sent - d->sentAtBoot;                 // commands to the motor since the last power on
    case 5: return problems;
    default: return m.peakAmps;
  }
}
