#include "console.h"

#include <stdlib.h>
#include <string.h>

#include "gripper_params.h"

namespace cg {

constexpr int RTU_GAP_MS = 50;       // a request that is still incomplete after this pause is dropped

uint8_t byteFromPercent(int percent) { return static_cast<uint8_t>((clamp(percent, 0, 100) * 255 + 50) / 100); }

static bool isFunction(uint8_t b) { return b == 3 || b == 4 || b == 6 || b == 16 || b == 23; }

// ---- bytes in ----

void Console::endRequest() {
  n_ = 0;
  last_ = 0;                       // no slave id
  binary_ = false;
}

void Console::receive(uint8_t byte) {
  const uint8_t before = last_;
  last_ = byte;
  idle_ = 0;
  if (!binary_) {
    if (before == id_ && isFunction(byte)) {       // a request begins, whatever somebody typed before without Enter
      in_[0] = id_;
      n_ = 1;
      binary_ = true;
      tooLong_ = false;
    } else if (byte == '\r' || byte == '\n') {
      char line[RTU_MAX + 1];
      memcpy(line, in_, n_);
      line[n_] = 0;
      const bool any = n_ > 0;
      n_ = 0;
      if (tooLong_) port_.print("error: line too long");
      else if (any) run(line);
      tooLong_ = false;
      return;
    } else if (byte == 8 || byte == 127) {
      if (n_ > 0) n_--;
      return;
    }
  }
  if (n_ == sizeof in_) {
    tooLong_ = true;               // text, a request is never that long
    return;
  }
  in_[n_++] = byte;
  if (!binary_) return;
  const int need = requestLength(in_, n_);
  if (need < 0 || (need > 0 && n_ >= static_cast<size_t>(need))) {
    uint8_t reply[RTU_MAX];
    if (need > 0 && crc16(in_, n_) == 0) {
      bench_.log(0);                          // no CSV lines between the replies
      talk_ = false;
      requests_++;
      registers_.setSource(Source::USB);
      const size_t size = answer(in_, n_, registers_, reply);
      registers_.setSource(Source::BUS);
      if (size > 0) port_.send(reply, size);
    }
    endRequest();
  }
}

// ---- every millisecond ----

void Console::tick() {
  if (binary_ && ++idle_ > RTU_GAP_MS) endRequest();
  bench_.tick();
  report();
}

void Console::say(const Line& line) {
  if (bench_.running() || bench_.logging()) {
    Line l("# ");
    port_.print(l.s(line.str()).str());
  } else {
    port_.print(line.str());
  }
}

// Tells a person at the terminal what happened. Quiet while a program talks Modbus on this port.
void Console::report() {
  const State state = gripper_.state();
  const Contact contact = gripper_.contact();
  const Fault fault = gripper_.fault();
  const bool newState = state != state_, newContact = contact != contact_, newFault = fault != fault_;
  const bool held = contact_ == Contact::CLOSING || contact_ == Contact::OPENING;
  state_ = state;
  contact_ = contact;
  fault_ = fault;
  if (!talk_) return;
  if (newFault && fault != Fault::NONE) {
    Line l("fault ");
    l.n(static_cast<long>(fault)).s(": ").s(faultText(fault));
    if (state == State::FAULT && *detailText(gripper_.detail())) l.s(". ").s(detailText(gripper_.detail()));
    say(l);
  }
  if (newState && state == State::READY) {
    Line l("ready, 1/");
    say(l.n(lroundf(gripper_.axis().ratio)).s(" microsteps, closed at ").f(gripper_.closedOffset(), 2).s(" mm"));
  }
  if (!newContact || newState || bench_.running()) return;
  Line l;
  if (contact == Contact::ARRIVED) {
    say(l.s(held ? "part lost, stopped at " : "stopped at ").f(gripper_.opening(), 1).s(" mm"));
  } else if (contact == Contact::CLOSING || contact == Contact::OPENING) {
    say(l.s("holding a part at ").f(gripper_.opening(), 1).s(" mm, about ").f(gripper_.force(), 0).s(" N"));
  } else if (held && gripper_.going()) {
    say(l.s("moving"));
  }
}

// ---- text commands ----

struct Entry {
  const char* name;
  const char* arguments;
  const char* help;
};
static const Entry COMMANDS[] = {
    {"help", "", "this list"},
    {"status", "", "what the gripper does and measures"},
    {"home", "", "activate: OPENS fully, then closes. Take your fingers and the part away"},
    {"open", "", "open fully"},
    {"close", "", "close until the pads touch a part or each other"},
    {"goto", "<mm>", "move to this opening, 0 to 140"},
    {"speed", "<%>", "speed of the next moves"},
    {"force", "<%>", "force limit of the next moves, 0 also turns re-grip off"},
    {"stop", "", "stop and hold"},
    {"off", "", "motor off, clears faults. The screw keeps holding"},
    {"release", "", "slow automatic release: opens, needs home afterwards"},
    {"set", "[name [value]]", "show or change settings"},
    {"save", "", "keep the settings after power off"},
    {"defaults", "", "standard settings, not saved yet"},
    {"log", "<ms>", "print a CSV line every so many ms, 0 = off"},
    {"bench", "<plan> [n]", "speed | position | grip [speed %] | cycle [n] | heat [min] | stop"},
    {"r", "[reading]", "your measured value for the running bench test"},
    {"version", "", "firmware version"},
    {"reboot", "", "restart the board"},
};

void Console::help() {
  for (const Entry& e : COMMANDS) {
    Line l("  ");
    port_.print(l.s(e.name).s(" ").s(e.arguments).pad(24).s(e.help).str());
  }
}

static bool number(const char* text, float& value) {
  char* end = nullptr;
  if (text == nullptr || *text == 0) return false;
  value = strtof(text, &end);
  return *end == 0 && value > -1e6f && value < 1e6f;      // also false for nan
}

static bool whole(const char* text, long& value) {
  char* end = nullptr;
  if (text == nullptr || *text == 0) return false;
  value = strtol(text, &end, 10);
  return *end == 0;
}

void Console::move(float mm) {
  if (!gripper_.ready()) return port_.print("error: not ready, type home first");
  if (gripper_.hot()) return port_.print("error: motor too hot, wait");
  gripper_.moveTo(mm, byteFromPercent(settings_[S_SPEED]), byteFromPercent(settings_[S_FORCE]));
  contact_ = Contact::MOVING;            // so that the end of this move is reported
  port_.print("ok");
}

void Console::percent(SettingId id, const char* value) {
  long v = 0;
  if (value != nullptr && (!whole(value, v) || !settings_.set(id, v))) return port_.print("error: 0 to 100");
  const uint8_t b = byteFromPercent(settings_[id]);
  Line l(SETTINGS[id].name);
  l.s(" ").n(settings_[id]).s(" %, ");
  if (id == S_SPEED) l.f(gripper_.speedOf(b), 0).s(" mm/s");
  else l.s("about ").f(gripper_.forceOf(b), 0).s(" N");
  port_.print(l.str());
}

void Console::set(const char* name, const char* value) {
  const int id = name != nullptr ? Settings::find(name) : -1;
  if (name != nullptr && id < 0) return port_.print("error: unknown setting, type set for a list");
  if (value != nullptr) {
    long v = 0;
    if (!whole(value, v) || !settings_.set(id, v)) {
      Line l("error: ");
      return port_.print(l.s(name).s(" takes ").n(SETTINGS[id].min).s(" to ").n(SETTINGS[id].max).str());
    }
    gripper_.applySettings();
  }
  for (int i = 0; i < S_COUNT; i++) {
    if (id >= 0 && i != id) continue;
    Line l("  ");
    l.s(SETTINGS[i].name).pad(11).n(settings_[static_cast<SettingId>(i)]).pad(18);
    port_.print(l.s(SETTINGS[i].help).str());
  }
}

void Console::status() {
  const Gripper& g = gripper_;
  static const char* const STATES[] = {"not active, type home", "homing", "ready", "releasing", "released, type home", "fault"};
  static const char* const CONTACTS[] = {"moving", "holding a part from inside", "holding a part", "at the target"};
  Line a("  state     ");
  a.s(STATES[static_cast<int>(g.state())]);
  if (g.state() == State::ACTIVATING) a.s(": ").s(g.homing().stepName());
  if (g.ready()) a.s(", ").s(g.going() ? CONTACTS[static_cast<int>(g.contact())] : "stopped");
  if (g.state() == State::RESET && g.heldAtPowerOff()) a.s(". Held a part when the power went off");
  port_.print(a.str());
  Line b("  opening   ");
  if (g.positionKnown()) b.f(g.opening(), 2).s(" mm"); else b.s("not known yet");
  if (g.going()) b.s(", target ").f(g.targetOpening(), 1).s(" mm");
  port_.print(b.str());
  Line c("  force     about ");
  c.f(g.force(), 0).s(" N, limit ").f(g.forceSetting(), 0).s(" N, most ").f(g.maxForce(), 0);
  port_.print(c.s(" N. Estimated from the motor load").str());
  Line d("  motor     ");
  d.s(g.axis().enabled() ? "on" : "off").s(", lead ").f(g.axis().lead(), 2).s(" steps, about ");
  port_.print(d.f(g.motorTemperature(), 0).s(" C, 1/").n(lroundf(g.axis().ratio)).s(" microsteps").str());
  Line e("  supply    ");
  port_.print(e.f(g.supply(), 1).s(" V").str());
  Line f("  encoder   ");
  const uint8_t m = g.magnetStatus();
  f.n(g.axis().encoder.raw()).s(g.axis().missedReads() > 20 ? ", NO ANSWER" : (!(m & 0x20) ? ", NO MAGNET" : ", magnet ok"));
  if (m & 0x10) f.s(" but far");
  if (m & 0x08) f.s(" but close");
  port_.print(f.s(", gain ").n(g.magnetGain()).s(" of 128").str());
  Line h("  fault     ");
  h.n(static_cast<long>(g.fault())).s(" ").s(faultText(g.fault()));
  if (g.state() == State::FAULT && *detailText(g.detail())) h.s(". ").s(detailText(g.detail()));
  port_.print(h.str());
}

void Console::run(char* line) {
  for (char* p = line; *p; p++)
    if (*p >= 'A' && *p <= 'Z') *p = static_cast<char>(*p + 32);
  char* word[4] = {};
  int words = 0;
  for (char* p = strtok(line, " \t"); p != nullptr && words < 4; p = strtok(nullptr, " \t")) word[words++] = p;
  if (words == 0) return;
  talk_ = true;
  const auto is = [&word](const char* name) { return strcmp(word[0], name) == 0; };

  if (is("r")) {
    if (!bench_.running()) return port_.print("error: no bench test is running");
    if (word[1] != nullptr && strchr(word[1], ',') != nullptr) return port_.print("error: use a point, not a comma");
    return bench_.answer(word[1] != nullptr ? word[1] : "");
  }
  if (is("help") || is("?")) return help();
  if (is("status")) return status();
  if (is("version")) {
    Line l("two-finger gripper firmware ");
    l.s(VERSION).s(", built " __DATE__ ", control loop ").n(static_cast<long>(registers_.loopTime()));
    return port_.print(l.s(" us of 1000 at most").str());
  }
  if (is("speed")) return percent(S_SPEED, word[1]);
  if (is("force")) return percent(S_FORCE, word[1]);
  if (is("set")) return set(word[1], word[2]);
  if (is("save")) {
    gripper_.saveSettings();
    return port_.print("ok, written as soon as the motor is off");
  }
  if (is("defaults")) {
    settings_.reset();
    gripper_.applySettings();
    return port_.print("ok, type save to keep them");
  }
  if (is("log")) {
    long ms = 0;
    if (!whole(word[1], ms) || ms < 0 || ms > 60000) return port_.print("error: log <ms>, 0 = off");
    bench_.log(static_cast<int>(ms));
    return;
  }

  // Everything below moves the fingers or stops them, so it also ends a running bench test.
  bench_.stop("stopped");
  if (is("bench")) {
    long n = 0;
    if (word[1] == nullptr) return port_.print("error: bench speed | position | grip | cycle | heat | stop");
    if (strcmp(word[1], "stop") == 0) return port_.print("ok");
    if (word[2] != nullptr && (!whole(word[2], n) || n < 1 || n > 100000)) return port_.print("error: number not understood");
    if (!gripper_.ready()) return port_.print("error: not ready, type home first");
    if (!bench_.start(word[1], n)) port_.print("error: unknown test");
    return;
  }
  if (is("home")) {
    gripper_.activate();
    return port_.print("ok, opens fully, then closes");
  }
  if (is("open")) return move(params::STROKE);
  if (is("close")) return move(0.0f);
  if (is("goto")) {
    float mm = 0.0f;
    if (!number(word[1], mm) || mm < 0.0f || mm > params::STROKE) return port_.print("error: goto <0 to 140 mm>");
    return move(mm);
  }
  if (is("stop")) {
    gripper_.stop();
    return port_.print("ok");
  }
  if (is("off")) {
    gripper_.command(Command{}, Source::LOCAL);
    return port_.print("ok");
  }
  if (is("release")) {
    if (!gripper_.ready() && gripper_.state() != State::ACTIVATING) return port_.print("error: not ready");
    Command c;
    c.action = ACT | ATR | ARD;
    gripper_.command(c, Source::LOCAL);
    return port_.print("ok");
  }
  if (is("reboot")) {
    registers_.requestRestart();
    return port_.print("ok");
  }
  port_.print("error: unknown command, type help");
}

}  // namespace cg
