// USB text commands, Modbus on the same port, bench tests, push button and LED.
#include <algorithm>
#include <random>

#include "rig.h"

using namespace cg;

static std::vector<std::string> split(const std::string& line) {
  std::vector<std::string> out(1);
  for (char c : line) {
    if (c == ',') out.emplace_back();
    else out.back() += c;
  }
  return out;
}

static bool finishMove(Rig& r) {
  for (int t = 0; t < 30000; t++) {
    r.ms(1);
    if (r.g().ready() && r.g().contact() != Contact::MOVING) return true;
  }
  return false;
}

TEST(text_commands) {
  Rig r;
  r.polling = false;
  r.ms(20);
  r.type("status");
  CHECK(r.usb.has("not active, type home"));
  CHECK(r.usb.has("24.0 V"));
  r.type("open");
  CHECK(r.usb.has("error: not ready, type home first"));
  CHECK(!r.everEnabled);
  r.usb.lines.clear();
  r.type("  HOME ");                                         // spaces and capitals do not matter
  while (!r.g().ready()) r.ms(1);
  r.ms(2);
  CHECK(r.usb.has("ready, 1/32 microsteps"));
  r.type("goto 45.5\r");                                     // \r\n line ends
  CHECK(finishMove(r));
  r.ms(2);
  CHECK_NEAR(r.sim.opening(), 45.5, 0.3);                    // finer than the 0.62 mm of the position byte
  CHECK(r.usb.has("stopped at 45."));
  r.usb.lines.clear();
  for (const char* bad : {"goto", "goto 141", "goto -1", "goto abc", "goto 5x", "goto nan", "speed 101", "force -1",
                          "set nothing 1", "set id 0", "set id 5.5", "jump", "log", "log -5", "bench", "bench nothing", "r 5"}) {
    const size_t before = r.usb.lines.size();
    r.type(bad);
    if (r.usb.lines.size() != before + 1 || r.usb.lines.back().rfind("error", 0) != 0)
      failed(__FILE__, __LINE__, std::string("no error for: ") + bad);
  }
  r.ms(500);
  CHECK_NEAR(r.sim.opening(), 45.5, 0.3);
  r.type("speed 100");
  CHECK(r.usb.lines.back() == "speed 100 %, 100 mm/s");
  r.type("force 0");
  CHECK_EQ(r.fw->settings[S_FORCE], 0);
  r.type("force 60");
  r.type("open");
  CHECK_EQ(r.g().lastCommand().speed, 255);
  CHECK_EQ(r.g().lastCommand().force, 153);
  finishMove(r);
  r.sim.c.objectWidth = 70.0;
  r.type("close");
  finishMove(r);
  r.ms(2);
  CHECK(r.usb.has("holding a part at 69."));
  r.type("off");
  r.ms(5);
  CHECK(!r.enabled);
  CHECK(!r.g().ready());
  r.usb.lines.clear();
  r.type("help");
  CHECK(r.usb.lines.size() > 15);
  for (const auto& l : r.usb.lines) CHECK(l.size() < 110);
  r.type("version");
  CHECK(r.usb.has(VERSION));
}

TEST(typing_mistakes) {
  Rig r;
  r.ms(5);
  r.type("statxx\b\bus");                                    // backspace
  CHECK(r.usb.has("supply"));
  r.usb.lines.clear();
  r.type(std::string(400, 'x').c_str());
  CHECK_EQ(r.usb.lines.size(), size_t{1});
  CHECK(r.usb.has("line too long"));
  r.type("version");
  CHECK(r.usb.has(VERSION));
  r.type("");
  CHECK_EQ(r.usb.lines.size(), size_t{2});
}

TEST(set_and_save) {
  Rig r;
  r.ms(5);
  r.type("set");
  CHECK_EQ(r.usb.lines.size(), static_cast<size_t>(S_COUNT));
  const float before = r.g().maxForce();
  r.type("set amps 1700");
  CHECK_EQ(r.fw->settings[S_AMPS], 1700);
  CHECK_NEAR(r.g().maxForce() / before, 1.7 / 1.2, 0.01);    // more current, more force
  r.type("save");
  r.ms(5);
  r.boot();
  CHECK_EQ(r.fw->settings[S_AMPS], 1700);
  r.type("defaults");
  CHECK_EQ(r.fw->settings[S_AMPS], 1200);
  r.type("reboot");
  r.ms(1);
  CHECK(r.fw->registers.restartNow());
}

TEST(modbus_and_text_on_one_port) {
  Rig r;
  r.polling = false;
  r.ms(5);
  const auto send = [&r](const Bytes& data) {
    r.usb.sent.clear();
    for (uint8_t b : data) r.fw->console.receive(b);
    return text(r.usb.sent);
  };
  const Bytes request = hex("09 04 07 D0 00 01 30 0F");
  const std::string good = text(withCrc(hex("09 04 02 00 00")));
  CHECK_EQ(send(request), good);                             // answered at once, no waiting on USB
  r.type("version");
  CHECK_EQ(r.usb.lines.size(), size_t{1});
  CHECK_EQ(send(request), good);
  send(Bytes(request.begin(), request.begin() + 4));         // half a request, then a person types
  r.ms(60);
  r.type("version");
  CHECK_EQ(r.usb.lines.size(), size_t{2});
  CHECK_EQ(send(withCrc(hex("09 10 03 E8 00 03 06 00 0A 0D 00 00 00"))), "09 10 03 E8 00 03 01 30");    // line ends inside
  r.usb.lines.clear();
  CHECK_EQ(send(hex("09 10 03 E8 00 03 06 01 00 00 00 00 00 72 E1")), "09 10 03 E8 00 03 01 30");
  CHECK_EQ(send(request), "09 04 02 11 00 54 A1");
  for (int i = 0; i < 1000 && !r.g().ready(); i++) {
    send(request);
    r.ms(20);
  }
  CHECK(r.g().ready());
  CHECK(r.usb.lines.empty());                                // a program does not want to read text
  CHECK_EQ(send(hex("09 04 07 D0 00 01 30 0E")), "");
  CHECK_EQ(send(request), "09 04 02 31 00 4D 61");
}

TEST(csv_log) {
  Rig r;
  r.ms(20);
  CHECK(r.activate());
  r.usb.lines.clear();
  r.type("log 20");
  CHECK_EQ(r.usb.lines.size(), size_t{1});
  const size_t columns = split(r.usb.lines[0]).size();
  r.ms(1000);
  CHECK_NEAR(r.usb.lines.size(), 51, 1);
  for (const auto& l : r.usb.lines) CHECK_EQ(split(l).size(), columns);
  r.type("goto 100");
  finishMove(r);
  r.ms(20);
  bool marked = false;                                       // remarks in between start with #
  for (const auto& l : r.usb.lines) marked |= l.rfind("# stopped at", 0) == 0;
  CHECK(marked);
  r.type("log 0");
  const size_t n = r.usb.lines.size();
  r.ms(200);
  CHECK_EQ(r.usb.lines.size(), n);
}

static std::vector<std::vector<std::string>> rows(const Rig& r, const char* kind) {
  std::vector<std::vector<std::string>> out;
  for (const auto& l : r.usb.lines)
    if (l.rfind(std::string(kind) + ",", 0) == 0) out.push_back(split(l));
  return out;
}

TEST(bench_tests) {
  Rig r;
  r.polling = false;
  r.ms(20);
  r.type("bench speed");
  CHECK(r.usb.has("error: not ready"));
  r.type("home");
  while (!r.g().ready()) r.ms(1);
  for (const char* plan : {"speed", "position", "grip"}) {
    r.sim.c.objectWidth = -1.0;
    r.usb.lines.clear();
    r.type((std::string("bench ") + plan).c_str());
    int asked = 0;
    for (int t = 0; t < 120000 && !r.usb.has("# bench done"); t++) {
      r.ms(1);
      const std::string last = r.usb.lines.back();
      if (last.find("put the part") != std::string::npos) {
        r.sim.c.objectWidth = 60.0;
        r.type("r");
      } else if (last.find("Type your reading") != std::string::npos) {
        char buf[40];                                        // the simulated caliper or force gauge
        snprintf(buf, sizeof buf, "r %.2f", strcmp(plan, "grip") == 0 ? r.sim.padForce() : r.sim.opening());
        r.type(buf);
        asked++;
      }
    }
    CHECK(r.usb.has("# bench done"));
    CHECK(!r.fw->console.bench().running());
    const auto moves = rows(r, "m"), samples = rows(r, "s");
    const size_t count = strcmp(plan, "speed") == 0 ? 6 : (strcmp(plan, "position") == 0 ? 10 : 8);
    CHECK_EQ(moves.size(), count + 1);                       // and the header
    CHECK(samples.size() > 200);
    CHECK_EQ(asked, strcmp(plan, "speed") == 0 ? 0 : (strcmp(plan, "position") == 0 ? 9 : 4));
    for (const auto& m : moves) CHECK_EQ(m.size(), moves[0].size());
    for (const auto& s : samples) CHECK_EQ(s.size(), samples[0].size());
    if (strcmp(plan, "position") == 0)
      for (size_t i = 1; i < moves.size() - 1; i++) CHECK_NEAR(std::stod(moves[i][12]), std::stod(moves[i][3]), 0.4);
    if (strcmp(plan, "grip") == 0)
      for (size_t i = 1; i < moves.size(); i++) CHECK_EQ(moves[i][11], i % 2 ? "2" : "3");
  }
  r.sim.c.objectWidth = -1.0;
  r.type("bench cycle 3");
  for (int t = 0; t < 60000 && r.fw->console.bench().running(); t++) r.ms(1);
  CHECK(r.usb.has("# bench done"));
  r.usb.lines.clear();
  r.type("bench heat 1");
  r.ms(30000);
  CHECK(r.enabled);                                          // the motor stays on
  r.type("r 41.5");
  CHECK_EQ(rows(r, "m").back()[12], "41.5");
  r.ms(35000);
  CHECK(!r.fw->console.bench().running());
  r.ms(1000);
  CHECK(!r.enabled);
  CHECK_NEAR(rows(r, "s").size(), 61, 2);
}

TEST(bench_ends_when_somebody_else_takes_over) {
  Rig r;
  r.polling = false;
  r.ms(20);
  r.type("home");
  while (!r.g().ready()) r.ms(1);
  r.type("bench speed");
  r.ms(3000);
  CHECK(r.fw->console.bench().running());
  r.go(100);
  r.ms(2);
  CHECK(!r.fw->console.bench().running());
  CHECK(r.g().moving());                                     // the new command goes on
  r.polling = true;
  r.finish();
  r.type("bench speed");
  r.ms(2000);
  r.type("stop");
  CHECK(!r.fw->console.bench().running());
  r.ms(500);
  CHECK_NEAR(r.sim.openingSpeed(), 0.0, 0.1);
}

// ---- push button and LED on one pin ----

static void hold(Rig& r, int ms) {
  r.sim.button = true;
  r.ms(ms);
  r.sim.button = false;
  r.ms(60);
}

TEST(button) {
  Rig r;
  r.sim.button = true;                                       // stuck, or held down while the power comes on
  r.boot();
  r.ms(5000);
  CHECK(!r.everEnabled);
  r.sim.button = false;
  r.ms(100);
  hold(r, 200);                                              // short press before homing: nothing
  r.ms(200);
  CHECK(!r.everEnabled);
  hold(r, 1700);                                             // long press: activate
  CHECK(r.g().state() == State::ACTIVATING);
  hold(r, 5);                                                // a spike is no press
  CHECK(r.g().state() == State::ACTIVATING);
  while (!r.g().ready()) r.ms(1);
  hold(r, 150);                                              // open
  CHECK(finishMove(r));
  CHECK_NEAR(r.sim.opening(), 140.0, 0.3);
  hold(r, 150);                                              // close
  r.ms(500);
  CHECK(r.sim.opening() < 130.0);
  hold(r, 100);                                              // stop on the way
  r.ms(700);
  CHECK(!r.enabled);
  CHECK(r.sim.opening() > 60.0);
  r.sim.c.objectWidth = 100.0;
  r.g().moveTo(140.0f, 255, 128);
  finishMove(r);
  hold(r, 150);
  finishMove(r);
  CHECK(r.g().holdingPart());
  hold(r, 150);                                              // holding a wide part: open, not close
  finishMove(r);
  CHECK_NEAR(r.sim.opening(), 140.0, 0.3);
}

TEST(status_led) {
  Rig r;
  const auto lit = [&r](int ms) {                            // share of the time the LED is on, and how often it starts
    int on = 0, starts = 0, off = 100;
    for (int i = 0; i < ms; i++) {
      r.ms(1);
      on += r.ledOn;
      if (r.ledOn && off > 10) starts++;
      off = r.ledOn ? 0 : off + 1;
    }
    return std::make_pair(100 * on / ms, starts);
  };
  auto l = lit(4000);
  CHECK_NEAR(l.first, 44, 4);                                // slow blinking, half the time on
  CHECK_NEAR(l.second, 2, 1);
  r.write(0);
  r.write(1);
  l = lit(4000);
  CHECK_NEAR(l.second, 16, 1);                               // fast blinking: 4 per second
  r.finish();
  r.ms(500);
  l = lit(4000);
  CHECK_NEAR(l.first, 87, 2);                                // on, with short pauses to read the button
  r.moveTo(0);
  r.sim.c.objectWidth = 60.0;
  r.moveTo(255);
  r.ms(600);
  CHECK_EQ(r.fw->button.pattern(), 0xFFF5);
  r.sim.encoderPresent = false;
  r.moveTo(0);
  r.ms(100);
  l = lit(4000);
  CHECK_NEAR(l.second, 6, 1);                                // three flashes every two seconds
}
