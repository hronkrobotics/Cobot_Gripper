#include "console.h"

#include <stdlib.h>
#include <string.h>

namespace app {

using regs::Reply;

namespace {

constexpr uint32_t RTU_GAP = 50, ANSWER_TIME = 20000, LISTEN = 500, LOOK = 20, LAST_WORDS = 300;              // ms
constexpr uint32_t TURN_TIME = 30000, TURN_STILL = 600, TURN_GAVE_UP = 3000;                                   // ms: for the whole turn, at its end, after too little
constexpr float DEG = 57.29578f;
constexpr float TURN_ENOUGH = 45.0f / DEG, TURN_BACK = 15.0f / DEG, TURN_NONE = 3.0f / DEG, TURN_STEP = 1.0f / DEG;       // rad
constexpr uint16_t ON = regs::rACT.mask();
constexpr const char* NO_MOTOR = "nothing from the motor. Check its plug (24 V and data together), the 24 V and the periodic feedback in its PC tool";
constexpr const char* NO_DIRECTION = "error: the board does not know yet which way its motor turns. Type direction first";

bool isFunction(uint8_t b) { return b == 3 || b == 4 || b == 6 || b == 16 || b == 23; }

bool number(const char* text, float& value) {
  char* end = nullptr;
  if (text == nullptr || *text == 0) return false;
  value = strtof(text, &end);
  return *end == 0 && value > -1e6f && value < 1e6f;       // also false for nan
}

uint16_t from(const uint16_t (&s)[regs::STATUS.count], uint16_t address) { return s[address - regs::STATUS.start]; }
float real(const uint16_t (&s)[regs::STATUS.count], const regs::Value& v) { return v.real(from(s, v.address)); }

struct Entry {
  const char *command, *help;
};
constexpr Entry COMMANDS[] = {
    {"help", "this list"},
    {"version", "firmware, last start, timing"},
    {"status", "what the gripper does and measures"},
    {"listen", "shows what the motor says. Sends nothing. Any other line ends it"},
    {"motor setup", "once for a new motor: switches its fine angle on. Asks twice, writes to the motor's flash"},
    {"direction", "once for a new motor: you turn it by hand, and the board learns which way its angle counts"},
    {"direction <hand>", "the same in a finished hand, rail, link or iris: its springs turn the motor while they close it"},
    {"type", "which gripper this is. Homing sets it"},
    {"home <hand>", "rail, link or iris: learns both ends. THE FINGERS MOVE. Nothing may be between them"},
    {"trial <hand>", "rail, link or iris: first run of a new hand WITHOUT springs. Once to each end, very gently"},
    {"silent <ms>", "a test: no command to the motor for 200 to 3000 ms. During a trial, or on foam. Says what the motor did"},
    {"on", "activate. Does not move the fingers"},
    {"off", "motor off, clears faults. The springs close the fingers slowly"},
    {"goto <mm> [mm/s] [N]", "move to this opening, 0 to 140, iris to 150. Standard 30 mm/s and 30 N"},
    {"grip <N> [mm/s] [mm]", "close until something stops the fingers. The last number is the width of the part, if known"},
    {"stop", "stop and stand. A grip stays a grip"},
    {"log <ms>", "prints a CSV line every so many ms, 0 = off"},
    {"set [name value]", "shows or changes the four settings. Only while it is off"},
    {"flash", "before an upload of new firmware. Only while it is off and the hand is closed and empty, or parked"},
};

// rail, link, iris. NOT_SET = no such word
regs::GripperType handOf(const char* word) {
  constexpr struct { const char* name; regs::GripperType type; } HANDS[] = {{"rail", regs::GripperType::RAIL}, {"link", regs::GripperType::LINK}, {"iris", regs::GripperType::IRIS}};
  for (const auto& h : HANDS)
    if (word != nullptr && strcmp(word, h.name) == 0) return h.type;
  return regs::GripperType::NOT_SET;
}

constexpr const char* SETTING_NAMES[] = {"id", "silence", "current", "scale"};
constexpr const char* SETTING_HELP[] = {"Modbus id on RS485, used after the next power on", "ms without a Modbus message until it stops, 0 = never",
                                        "0.1 A, most current from the robot, for a moment", "%, 100 x force on your gauge / force shown here"};

}  // namespace

// ---- bytes in ------------------------------------------------------------------------------------------------------
void Console::endRequest() {
  n_ = 0;
  last_ = 0;                       // no slave id
  binary_ = false;
}

void Console::receive(uint8_t byte) {
  const uint8_t before = last_;
  last_ = byte;
  byteAt_ = now_;
  if (!binary_) {
    if (before == regs::SLAVE_ID && isFunction(byte)) {    // a request begins, whatever somebody typed before without Enter
      in_[0] = regs::SLAVE_ID;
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
      logEvery_ = 0;                          // no text between the replies
      talk_ = listen_ = turn_.on = false;
      questions_ = 0;
      port_.send(reply, answer(in_, app_, reply));
    }
    endRequest();
  }
}

// ---- every millisecond ---------------------------------------------------------------------------------------------
void Console::tick(uint32_t now) {
  now_ = now;
  if (binary_ && now - byteAt_ > RTU_GAP) endRequest();
  if (questions_ > 0 && now - askedAt_ > ANSWER_TIME) {
    questions_ = 0;
    port_.print("no answer, nothing was done");
  }
  if (flashAt_ != 0 && static_cast<int32_t>(now - flashAt_) >= 0) restart();
  if (listen_ && now - listenAt_ >= LISTEN) listenLine();
  if (logEvery_ > 0 && now - logAt_ >= logEvery_) logLine();
  if (now - lookAt_ < LOOK) return;
  report();
  if (turn_.on) watchTurn();
}

// Tells a person what happened. Quiet while a program talks Modbus on this port.
void Console::report() {
  lookAt_ = now_;
  uint16_t s[regs::STATUS.count];
  readStatus(s);
  const auto changed = [&](uint16_t address) { return from(s, address) != from(seen_, address); };
  const auto fault = regs::gFLT.get(from(s, regs::FAULT_ECHO));
  const bool newFault = fault != regs::gFLT.get(from(seen_, regs::FAULT_ECHO)), newState = changed(regs::STATE.address);
  const bool newWarning = regs::HEAT_WARNING.get(from(s, regs::FLAGS)) && !regs::HEAT_WARNING.get(from(seen_, regs::FLAGS));
  const bool newStop = changed(regs::STOP_REASON.address), lost = regs::PART_LOST.get(from(s, regs::FLAGS)) && !regs::PART_LOST.get(from(seen_, regs::FLAGS));
  memcpy(seen_, s, sizeof seen_);
  if (!talk_) return;
  const char* mark = logEvery_ > 0 ? "# " : "";
  if (const grip::Silence q = app_.silenceResult(); q.count != silences_) {
    silences_ = q.count;
    silentResult(q, mark);
  }
  if (newFault && fault != 0) {
    Line l(mark);
    l.s("fault ").n(static_cast<long>(fault)).s(": ").s(regs::text(static_cast<regs::Fault>(fault)));
    if (from(s, regs::DETAIL.address) != 0) l.s(". ").s(regs::text(static_cast<regs::Detail>(from(s, regs::DETAIL.address))));
    port_.print(l.str());
  }
  if (newState && from(s, regs::STATE.address) == static_cast<uint16_t>(regs::State::READY))
    port_.print(Line(mark).s("ready, ").s(regs::text(static_cast<regs::GripperType>(from(s, regs::GRIPPER_TYPE.address)))).str());
  if (const grip::Trial t = app_.trialResult(); t.count != trials_) {
    trials_ = t.count;
    const float turned = t.turn * DEG, drawn = t.drawn * DEG;
    port_.print(Line(mark).s("turned ").f(turned, 0).s(" deg from end to end, the drawing says ").f(drawn, 0).str());
    port_.print(Line(mark).s("tightest place: ").f(t.closing, 2).s(" N m closing, ").f(t.opening, 2).s(" N m opening").str());
    port_.print(Line(mark).s(std::fabs(turned - drawn) < 8.0f ? "good, it runs over the whole way. The motor is off" : turned < drawn
                             ? "NOT GOOD: something stops it on the way, springs are in, or it is not the hand that you named. The motor is off"
                             : "NOT GOOD: it turns too far. Is it the hand that you named? The motor is off").str());
  }
  if (lost) port_.print(Line(mark).s("the part slipped away").str());
  if (newWarning) port_.print(Line(mark).s("the motor is warm, a strong grip slowly gets weaker").str());
  const auto why = static_cast<regs::StopReason>(from(s, regs::STOP_REASON.address));
  if (newStop && why != regs::StopReason::NONE && why != regs::StopReason::FAULT) {
    Line l(mark);
    l.s(regs::text(why)).s(", ").f(real(s, regs::OPENING), 1).s(" mm");
    if (why == regs::StopReason::PART) l.s(". The force follows, type status");
    port_.print(l.str());
  }
}

void Console::listenLine() {
  const App::Look k = app_.look();
  const float rate = static_cast<float>(k.frames - frames_) * 1000.0f / static_cast<float>(now_ - listenAt_);
  listenAt_ = now_;
  frames_ = k.frames;
  if (k.silent) return port_.print(NO_MOTOR);
  Line l("motor id ");
  l.n(k.motorId).s(": ").f(k.motor.position * DEG, 2).s(k.fine ? " deg (fine), " : " deg (coarse), ").f(k.motor.speed, 2).s(" rad/s, ");
  l.f(k.motor.amps, 2).s(" A, ").f(k.motor.boardCelsius, 0).s(" C, fault ").s(ak::faultText(k.motor.fault)).s(", ").f(rate, 0).s(" messages/s");
  port_.print(l.str());
}

// ---- which way the angle of the motor counts -----------------------------------------------------------------------
// A new motor: nobody knows if its angle grows or falls when its face turns clockwise. So a person turns it clockwise, the motor itself is off.
// In a finished hand nobody can reach its face. There the springs close the hand, and it is known which way that turns the motor.
void Console::direction(const char* hand) {
  const regs::GripperType type = handOf(hand);
  if (hand != nullptr && type == regs::GripperType::NOT_SET)
    return port_.print("error: direction alone, or for a finished hand direction rail, direction link or direction iris");
  const App::Look k = app_.look();
  if ((app_.get(regs::ACTION) & ON) || app_.get(regs::STATE.address) != static_cast<uint16_t>(regs::State::OFF)) return port_.print("error: type off first");
  if (k.silent) return port_.print(Line("error: ").s(NO_MOTOR).str());
  if (hand != nullptr && app_.brake() != Reply::OK) return port_.print("error: type off first");
  turn_ = Turn{};
  turn_.on = true;
  turn_.hand = type;
  turn_.from = turn_.stillSince = now_;
  turn_.last = turn_.low = turn_.high = k.motor.position;
  port_.print(hand != nullptr ? "Pull the block out by its far end and keep your hands away. The springs close the fingers slowly. You have 30 s"
                              : "Turn the metal disc of the motor CLOCKWISE by hand, about a quarter turn, as you look at its face. You have 30 s");
}

void Console::endTurn(const char* text) {
  turn_.on = false;
  port_.print(text);
}

void Console::watchTurn() {
  const App::Look k = app_.look();
  if (k.silent) return endTurn(Line("error: ").s(NO_MOTOR).str());
  if (app_.get(regs::STATE.address) != static_cast<uint16_t>(regs::State::OFF)) return endTurn("error: somebody has switched the hand on. Nothing was stored. Type off, then direction");
  const float now = k.motor.position;
  if (std::fabs(now - turn_.last) > TURN_STEP) {
    turn_.last = now;
    turn_.stillSince = now_;
  }
  turn_.low = std::fmin(turn_.low, now);
  turn_.high = std::fmax(turn_.high, now);
  turn_.up = std::fmax(turn_.up, now - turn_.low);
  turn_.down = std::fmax(turn_.down, turn_.high - now);
  const float way = std::fmax(turn_.up, turn_.down), back = std::fmin(turn_.up, turn_.down);
  const uint32_t still = now_ - turn_.stillSince;
  if (now_ - turn_.from < TURN_TIME && (way < TURN_NONE || still < (way < TURN_ENOUGH ? TURN_GAVE_UP : TURN_STILL))) return;       // not done yet
  const bool hand = turn_.hand != regs::GripperType::NOT_SET;
  if (way < TURN_NONE)
    return endTurn(hand ? "error: the fingers did not move. Nothing was stored. Put a block of 50 to 80 mm between them, then type it again"
                        : "error: the disc did not turn. Nothing was stored. Type direction to try again");
  if (back > TURN_BACK)
    return endTurn(hand ? "error: the fingers moved both ways. Nothing was stored. Put the block in, then type it again"
                        : "error: the disc turned both ways. Nothing was stored. Type direction, then turn it clockwise only");
  if (way < TURN_ENOUGH)
    return endTurn(Line(hand ? "error: the motor turned only " : "error: the disc turned only ").f(way * DEG, 0)
                       .s(hand ? " deg. Nothing was stored. Take a block of 50 to 80 mm, then type it again" : " deg. Nothing was stored. Type direction, then turn it about 90 deg").str());
  const int grew = turn_.up > turn_.down ? 1 : -1, clockwise = hand ? grew * App::closesClockwise(turn_.hand) : grew;
  const bool known = k.clockwise != 0, same = k.clockwise == clockwise, homed = app_.get(regs::GRIPPER_TYPE.address) != 0;
  if (app_.learnDirection(clockwise) != Reply::OK) return endTurn("error: the flash of the board did not take it. Type direction again");
  endTurn(Line(same ? "ok, the same as before: " : "ok, stored: ").s("clockwise, the angle of this motor ").s(clockwise > 0 ? "grows" : "falls").s(same ? "" : ". Once for each motor is enough").str());
  if (known && !same)
    port_.print(homed ? "It was the other way round before, so the old homing is gone. Home the hand again" : "It was the other way round before. Do it once more, to be sure");
}

void Console::logLine() {
  logAt_ = now_;
  uint16_t s[regs::STATUS.count];
  readStatus(s);
  const App::Look k = app_.look();
  Line l;
  l.n(static_cast<long>(now_)).s(",").n(from(s, regs::STATE.address)).s(",");
  if (from(s, regs::OPENING.address) != regs::NOT_KNOWN) l.f(real(s, regs::OPENING), 1);
  l.s(",").n(static_cast<int16_t>(from(s, regs::SPEED.address))).s(",").f(real(s, regs::FORCE), 1).s(",").f(k.sign * k.motor.position, 4).s(",");   // plus = opens the hand
  l.f(k.sign * k.motor.speed, 3).s(",").f(k.sign * k.motor.amps, 2).s(",").f(k.supplyAmps, 2).s(",").f(k.volts, 1).s(",").f(k.motor.boardCelsius, 0);
  port_.print(l.str());
}

// ---- text commands -------------------------------------------------------------------------------------------------
void Console::reply(Reply r) {
  port_.print(r == Reply::OK ? "ok" : r == Reply::BAD_VALUE ? "error: a value is out of range, type help" : "error: not now, type status to see why");
}

void Console::help() {
  for (const Entry& e : COMMANDS) port_.print(Line("  ").s(e.command).pad(26).s(e.help).str());
  port_.print("Not a safety device. The fingers can pinch.");
}

void Console::version() {
  const uint16_t v = app_.get(regs::VERSION.address);
  port_.print(Line("  firmware  ").n(v / 100).s(v % 100 < 10 ? ".0" : ".").n(v % 100).s(", built " __DATE__).str());
  if (health_) health_(port_);
}

void Console::status() {
  uint16_t s[regs::STATUS.count];
  readStatus(s);
  const App::Look k = app_.look();
  const auto flag = [&s](const regs::Bits& b) { return b.get(from(s, regs::FLAGS)) != 0; };
  const auto line = [this](const char* name) { return Line("  ").s(name).pad(12); };
  port_.print(line("type").s(regs::text(static_cast<regs::GripperType>(from(s, regs::GRIPPER_TYPE.address)))).str());
  port_.print(line("direction").s(k.clockwise == 0 ? "not known yet, type direction" : k.clockwise > 0 ? "clockwise, the angle of the motor grows" : "clockwise, the angle of the motor falls").str());
  Line a = line("state");
  a.s(regs::text(static_cast<regs::State>(from(s, regs::STATE.address)))).s(flag(regs::HOMING_NEEDED) ? ", needs homing" : "");
  a.s(flag(regs::HOLDING) ? ", holds a part" : "").s(flag(regs::PARKED) ? ", parked: stays open without power" : "");
  port_.print(a.s(flag(regs::LIMITED) ? ", less force than asked" : "").str());
  Line b = line("opening");
  if (from(s, regs::OPENING.address) == regs::NOT_KNOWN) b.s("not known");
  else b.f(real(s, regs::OPENING), 1).s(" mm, tips ").f(real(s, regs::TIP_SHIFT), 1).s(" mm further out than closed");
  port_.print(b.str());
  port_.print(line("force").s("about ").f(real(s, regs::FORCE), 0).s(" N on each finger, from the motor current").str());
  uint16_t reserve[regs::RESERVE.count];
  app_.read(regs::RESERVE.start, regs::RESERVE.count, reserve);
  const auto spare = [&reserve](const regs::Value& v) { return reserve[v.address - regs::RESERVE.start]; };
  Line h = line("heat");
  h.n(spare(regs::HEAT_USED)).s(" % used").s(flag(regs::HEAT_WARNING) ? ", a strong grip gets weaker" : "").s(flag(regs::LONG_HOLD) ? ", too much force for hours, hold softer" : "");
  if (spare(regs::WAIT_OPENING) != regs::NOT_KNOWN) h.s(", may stand for ever up to ").f(regs::WAIT_OPENING.real(spare(regs::WAIT_OPENING)), 0).s(" mm");
  if (k.waitEmpty > 0) h.s(", empty only up to ").f(k.waitEmpty, 0).s(" mm");
  port_.print(h.str());
  if (spare(regs::POSSIBLE_FORCE) != regs::NOT_KNOWN)
    port_.print(line("can grip").s("with about ").f(regs::POSSIBLE_FORCE.real(spare(regs::POSSIBLE_FORCE)), 0).s(" N at this opening").str());
  port_.print(line("last stop").s(regs::text(static_cast<regs::StopReason>(from(s, regs::STOP_REASON.address)))).str());
  const auto fault = regs::gFLT.get(from(s, regs::FAULT_ECHO));
  Line c = line("fault");
  c.n(static_cast<long>(fault)).s(", ").s(regs::text(static_cast<regs::Fault>(fault)));
  if (from(s, regs::DETAIL.address) != 0) c.s(". ").s(regs::text(static_cast<regs::Detail>(from(s, regs::DETAIL.address))));
  port_.print(c.str());
  Line d = line("motor");
  if (k.silent) d.s("silent");
  else d.s("id ").n(k.motorId).s(", ").f(k.sign * k.motor.amps, 2).s(" A, driver ").f(k.motor.boardCelsius, 0).s(" C, a message every ").f(k.gap, 1).s(" ms");
  port_.print(d.str());
  port_.print(line("supply").f(k.volts, 1).s(" V, about ").f(k.supplyAmps, 2).s(" A (calculated), brake ").f(regs::BRAKE_CURRENT.real(spare(regs::BRAKE_CURRENT)), 2).s(" A").str());
  if (!flag(regs::HOMING_NEEDED))
    port_.print(line("homing").s("friction ").f(k.friction, 3).s(" N m, springs ").f(k.springs, 2).s(" x drawing, pads meet at ").f(k.padsMeet, 2).s(" mm, position range ").f(k.positionRange, 2).s(" rad").str());
  if (k.damaged) port_.print("  the flash held a damaged record. Look at set and at direction, and home again");
}

void Console::set(const char* name, const char* value) {
  for (uint16_t i = 0; i < regs::SETTINGS.count; i++) {
    const regs::Value& v = *regs::SETTING[i];
    if (name != nullptr && strcmp(name, SETTING_NAMES[i]) != 0) continue;
    if (value != nullptr) {
      float x = 0.0f;
      if (!number(value, x) || !(x >= static_cast<float>(v.low) && x <= static_cast<float>(v.high)))
        return port_.print(Line("error: ").s(name).s(" takes ").n(v.low).s(" to ").n(v.high).str());
      return reply(app_.byHand(v.address, {static_cast<uint16_t>(x)}));
    }
    port_.print(Line("  ").s(SETTING_NAMES[i]).pad(12).n(app_.get(v.address)).pad(20).s(SETTING_HELP[i]).str());
    if (name != nullptr) return;
  }
  if (name != nullptr) port_.print("error: id, silence, current or scale");
}

// The setting goes to the flash of the motor, so it needs two answers and is sent exactly once.
void Console::motorSetup(bool yes) {
  if (!yes) {
    questions_ = 2;
    ask_ = Ask::MOTOR_SETUP;
    port_.print("This switches the fine angle of the motor on (0.01 deg instead of 0.1). It writes to the flash of the MOTOR.");
    port_.print("Once for each motor is enough. Go on? Type yes");
  } else if (questions_ == 0) {
    return port_.print("error: yes to what?");
  } else if (--questions_ > 0) {
    port_.print("Leave the 24 V on for the next 5 s. Really write? Type yes once more");
  } else {
    port_.print(app_.setUpMotor() ? "sent. Type listen: it must say fine now. Then switch the 24 V off and on, and check again"
                                  : "error: nothing sent. Type off first, and listen to see if the motor talks");
  }
  askedAt_ = now_;
}

// With springs in the hand the fingers may snap shut, so it asks first. The trial runs without springs, there it starts at once.
void Console::silent(const char* ms) {
  float x = 0.0f;
  if (!number(ms, x) || x < 200.0f || x > 3000.0f) return port_.print("error: silent 200 to silent 3000, in ms");
  if (app_.inTrial())
    return port_.print(app_.silence(static_cast<int>(x)) == Reply::OK ? "ok, the motor gets no command as soon as the hand opens evenly. off cancels it" : "error: not now, one test runs already");
  silentMs_ = static_cast<int>(x);
  ask_ = Ask::SILENT;
  questions_ = 1;
  askedAt_ = now_;
  port_.print("The hand closes with 50 mm/s and 30 N, and on the way the motor gets no command. THE FINGERS MAY SNAP SHUT.");
  port_.print("Foam between the fingers, glasses on, hands away, no robot near? Type yes");
}

void Console::silentResult(const grip::Silence& q, const char* mark) {
  using grip::Alone;
  if (q.ms == 0) return port_.print(Line(mark).s("silent: canceled, it says nothing about the motor").str());
  const bool trial = q.motor == Alone::GOES_ON || q.motor == Alone::STOPPED;
  Line l(mark);
  l.s("silent for ").n(q.ms).s(" ms: ");
  if (q.motor == Alone::NOT_HEARD) return port_.print(l.s("the motor stopped talking too and did not come back. Check its plug").str());
  l.s("the motor ").s(q.motor == Alone::GOES_ON ? "WENT ON" : q.motor == Alone::STOPPED ? "STOPPED" : q.motor == Alone::STANDS ? "HELD" : "LET GO");
  if (q.motor == Alone::STOPPED || q.motor == Alone::LETS_GO) l.s(" after ").n(q.after).s(" ms");
  port_.print(l.s(", it moved ").f(q.way, 1).s(trial ? " deg" : " mm on each finger").str());
  port_.print(Line(mark).s(q.motor == Alone::GOES_ON ? "It obeys its last command. Set its CAN timeout in the PC tool, then test again"
                           : q.motor == Alone::STOPPED ? "Without springs nobody can see if it holds or lets go. Test again on foam, with springs"
                           : q.motor == Alone::STANDS ? "It holds against the springs. If it WENT ON in the trial, it only obeys its last command"
                                                      : "The springs took the fingers, then the board braked them").str());
  port_.print(Line(mark).s("The fault is the same as after a broken cable. off clears it").str());
}

// New firmware starts the chip again, and then the motor hears nothing for some seconds: an open hand would snap shut, a part would
// only have the springs. So it asks App first, and once more right before the restart, because a robot may have sent a command since.
void Console::flash(bool sure) {
  const App::Rest r = app_.rest();
  if (r == App::Rest::BUSY) return port_.print("error: not now. Take the part out, type off, and wait until the fingers stand still");
  if (r == App::Rest::OPEN) return port_.print("error: the hand is open, or a part is in it. Take the part out and let the springs close the hand. Then flash again");
  if (r == App::Rest::UNKNOWN && !sure) {
    ask_ = Ask::FLASH;
    questions_ = 1;
    askedAt_ = now_;
    return port_.print("Nobody knows where the fingers are, and AN OPEN HAND SNAPS SHUT now. Is it closed and empty? Type yes");
  }
  if (loader_ == nullptr) return port_.print("ok, this chip needs no command. Click Upload now");
  port_.print("ok, the board restarts and waits for new firmware. Close this monitor, wait 5 s, then click Upload");
  port_.print("Changed your mind? Button RESET, or power off and on");
  flashAt_ = now_ + LAST_WORDS;
  if (flashAt_ == 0) flashAt_ = 1;
  sure_ = sure;
}

void Console::restart() {
  flashAt_ = 0;
  const App::Rest r = app_.rest();
  if (r == App::Rest::YES || (r == App::Rest::UNKNOWN && sure_)) loader_();
  else port_.print("error: somebody has just moved the hand, no restart");
}

void Console::run(char* line) {
  for (char* p = line; *p; p++)
    if (*p >= 'A' && *p <= 'Z') *p = static_cast<char>(*p + 32);
  char* word[5] = {};
  int words = 0;
  for (char* p = strtok(line, " \t"); p != nullptr && words < 5; p = strtok(nullptr, " \t")) word[words++] = p;
  if (words == 0) return;
  talk_ = true;
  listen_ = false;
  if (turn_.on) endTurn("direction: canceled, nothing was stored");
  const auto is = [&word](const char* name) { return strcmp(word[0], name) == 0; };
  const auto second = [&word](const char* name) { return word[1] != nullptr && strcmp(word[1], name) == 0; };

  flashAt_ = 0;                                              // any other line stops the restart
  if (is("yes") && questions_ > 0 && ask_ == Ask::FLASH) {
    questions_ = 0;
    return flash(true);
  }
  if (is("yes") && questions_ > 0 && ask_ == Ask::SILENT) {
    questions_ = 0;
    return port_.print(app_.silence(silentMs_) == Reply::OK ? "ok, it closes" : "error: not now. Home it, type on, and open it to 80 mm or more. It must hold nothing");
  }
  if (is("yes")) return motorSetup(true);
  questions_ = 0;
  if (is("silent")) return silent(word[1]);
  if (is("flash")) return flash(false);
  if (is("motor") && second("setup")) return motorSetup(false);
  if (is("direction")) return direction(word[1]);
  if (is("help") || is("?")) return help();
  if (is("version")) return version();
  if (is("status")) return status();
  if (is("set")) return set(word[1], word[2]);
  if (is("listen")) {
    listen_ = true;
    frames_ = app_.look().frames;
    listenAt_ = now_;
    return;
  }
  if (is("log")) {
    float ms = 0.0f;
    if (!number(word[1], ms) || ms < 0.0f || ms > 60000.0f) return port_.print("error: log <ms>, 0 = off");
    logEvery_ = static_cast<uint32_t>(ms);
    if (logEvery_ > 0) port_.print("ms,state,opening_mm,speed_mm_s,force_N,angle_rad,motor_rad_s,motor_A,supply_A,supply_V,driver_C");
    return;
  }
  if (is("type"))
    return port_.print(Line("type: ").s(regs::text(static_cast<regs::GripperType>(app_.get(regs::GRIPPER_TYPE.address))))
                           .s(". It can only be set by homing: home rail, home link or home iris").str());
  if (is("home")) {
    const regs::GripperType hand = handOf(word[1]);
    if (hand == regs::GripperType::NOT_SET) return port_.print("error: home rail (jaws on rails), home link (arms) or home iris (three fingers)");
    if (app_.look().clockwise == 0) return port_.print(NO_DIRECTION);
    const Reply r = app_.byHand(regs::HOME.start, {static_cast<uint16_t>(regs::HOME_KEY.standard), static_cast<uint16_t>(hand)});
    return port_.print(r == Reply::OK ? "ok, the fingers close, open slowly, close until the pads meet, and open again. off cancels it" : "error: type off first");
  }
  if (is("trial")) {
    const regs::GripperType hand = handOf(word[1]);
    if (hand == regs::GripperType::NOT_SET) return port_.print("error: trial rail, trial link or trial iris, only without the springs");
    if (app_.look().clockwise == 0) return port_.print(NO_DIRECTION);
    const Reply r = app_.trial(hand);
    return port_.print(r == Reply::OK ? "ok, it closes, then it opens, with at most 0.3 N m. Springs must not be in yet. off cancels it" : "error: type off first");
  }
  const auto state = static_cast<regs::State>(app_.get(regs::STATE.address));
  if (is("on")) {
    if (state != regs::State::READY) app_.byHand(regs::ACTION, {0});
    return reply(app_.byHand(regs::ACTION, {ON}));
  }
  if (is("off")) return reply(app_.byHand(regs::ACTION, {0}));
  if (is("stop")) return reply(app_.byHand(regs::ACTION, {state == regs::State::READY ? ON : uint16_t{0}}));             // a homing is canceled
  if (is("goto") || is("grip")) {
    const bool grip = is("grip");
    float x[3] = {0.0f, 30.0f, grip ? 0.0f : 30.0f};
    for (int i = 0; i < 3; i++)
      if ((i == 0 || word[i + 1] != nullptr) && !number(word[i + 1], x[i])) return port_.print("error: a number is missing or wrong, type help");
    const float opening = grip ? 0.0f : x[0], force = grip ? x[0] : x[2], width = grip ? x[2] : 0.0f;
    const float widest = regs::strokeOf(static_cast<regs::GripperType>(app_.get(regs::GRIPPER_TYPE.address)));
    if (!(opening >= 0.0f && opening <= widest && x[1] >= regs::SPEED_MIN && x[1] <= regs::SPEED_MAX && force >= regs::FORCE_MIN &&
          force <= regs::FORCE_MAX && width >= 0.0f && width <= widest))
      return port_.print(Line("error: 0 to ").f(widest, 0).s(" mm, 10 to 125 mm/s, 5 to 100 N").str());
    seen_[regs::STOP_REASON.address - regs::STATUS.start] = 0;                 // so that the end of this move is reported
    return reply(app_.byHand(regs::MOVE.start, {regs::MOVE_OPENING.pack(opening), regs::MOVE_SPEED.pack(x[1]), regs::MOVE_FORCE.pack(force),
                                                regs::MOVE_PART_WIDTH.pack(width)}));
  }
  port_.print("error: unknown command, type help");
}

}  // namespace app
