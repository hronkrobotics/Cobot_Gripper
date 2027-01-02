#include "app.h"

#include <cmath>
#include <cstring>

namespace app {

using grip::Controller;
using grip::State;
using regs::GripperType;
using regs::Reply;

namespace {

constexpr uint16_t ACT = regs::rACT.mask(), GTO = regs::rGTO.mask(), ATR = regs::rATR.mask(), ARD = regs::rARD.mask();
constexpr float LOW_VOLTS = 18.0f;
constexpr uint32_t DYING_MS = 1000;                        // no 24 V for longer than this and still alive: the USB cable feeds the board
constexpr int SILENCE_MIN = 200, SILENCE_MAX = 3000;        // ms
constexpr float SILENCE_ROOM = 80.0f;                      // mm, less gives no even motion before the fingers meet the foam
constexpr float CLOSED_ROOM = 3.0f, STILL_SPEED = 1.0f;     // mm, and mm/s: the pads touch each other, or nearly
constexpr float STANDBY_WATTS = 2.0f;                      // what our own electronics take from the 24 V side

class Guard {
 public:
  explicit Guard(Platform& p) : p_(p) { p_.lock(); }
  ~Guard() { p_.unlock(); }
  Guard(const Guard&) = delete;
  Guard& operator=(const Guard&) = delete;

 private:
  Platform& p_;
};

struct Hand {
  GripperType type;
  const grip::Gripper* gripper;
};
constexpr Hand HANDS[] = {{GripperType::RAIL, &grip::RAIL}, {GripperType::LINK, &grip::LINK}, {GripperType::IRIS, &grip::IRIS}};

const grip::Gripper& gripperOf(GripperType t) {
  for (const Hand& h : HANDS)
    if (h.type == t) return *h.gripper;
  return grip::RAIL;                                       // never, HOME_TYPE.allowed() comes first
}

GripperType typeOf(const grip::Gripper& g) {
  for (const Hand& h : HANDS)
    if (h.gripper == &g) return h.type;
  return GripperType::NOT_SET;
}

uint8_t nearestByte(float x, float low, float high) { return static_cast<uint8_t>(std::lround((x - low) / (high - low) * 255.0f)); }

// ---- records in the flash: a mark, numbers, a check sum. Anything that does not fit is ignored ----
struct SettingsRecord {
  uint16_t mark, value[regs::SETTINGS.count], crc;
};
struct HomingRecord {
  uint16_t mark, type, table, crc;                         // table = check sum of curve, stops, parking place and direction: new numbers need a new homing
  float zero, padsMeet, friction, springScale, positionScale;
};
struct DirectionRecord {
  uint16_t mark;
  int16_t clockwise;                                       // as in App::Look, 1 or -1
  uint16_t crc;
};
constexpr uint16_t SETTINGS_MARK = 0x5331, HOMING_MARK = 0x4831, DIRECTION_MARK = 0x4431;

template <class R>
uint16_t sumOf(R r) {
  r.crc = 0;
  uint8_t bytes[sizeof r];
  std::memcpy(bytes, &r, sizeof r);
  return crc16(bytes, sizeof r);
}

uint16_t tableOf(const grip::Gripper& g, int clockwise) {
  uint16_t sum = 0;
  for (int i = 0; i < g.gearing.count(); i++) {
    uint8_t bytes[sizeof(grip::Row)];
    std::memcpy(bytes, &g.gearing.row(i), sizeof bytes);
    sum = static_cast<uint16_t>(sum * 31u + crc16(bytes, sizeof bytes));
  }
  // The zero comes from the open stop, so a stop that moved makes the old homing wrong too.
  const float places[] = {g.stopClosed, g.stopOpen, g.parkFrom, g.parkAt, g.parkTo, g.direction * static_cast<float>(clockwise), g.gearing.pairs(), g.meetAt};
  uint8_t bytes[sizeof places];
  std::memcpy(bytes, places, sizeof bytes);
  return static_cast<uint16_t>(sum * 31u + crc16(bytes, sizeof bytes));
}

// 0 = nothing there, 1 = good, -1 = damaged
template <class R>
int loadRecord(Platform& p, const char* key, uint16_t mark, R& r) {
  uint8_t bytes[sizeof(R) + 1];
  const size_t n = p.load(key, bytes, sizeof bytes);
  if (n == 0) return 0;
  if (n != sizeof(R)) return -1;
  std::memcpy(&r, bytes, sizeof r);
  return r.mark == mark && r.crc == sumOf(r) ? 1 : -1;
}

}  // namespace

App::App(Platform& platform, float brakeWatts)
    : platform_(platform), brakeWatts_(brakeWatts), drive_(ak::AK45_10, 0, grip::RAIL, grip::Tuning{}), c_(drive_.control) {
  for (int i = 0; i < SETTINGS; i++) setting_[i] = static_cast<uint16_t>(regs::SETTING[i]->standard);
}

void App::begin() {
  SettingsRecord s;
  const int found = loadRecord(platform_, "settings", SETTINGS_MARK, s);
  for (int i = 0; found == 1 && i < SETTINGS; i++)
    if (regs::SETTING[i]->allowed(s.value[i])) setting_[i] = s.value[i];
  DirectionRecord d;
  const int direction = loadRecord(platform_, "direction", DIRECTION_MARK, d);
  HomingRecord h;
  const int homing = loadRecord(platform_, "homing", HOMING_MARK, h);
  damaged_ = found < 0 || direction < 0 || homing < 0;
  Guard g(platform_);
  applySettings();
  if (direction == 1 && (d.clockwise == 1 || d.clockwise == -1)) c_.setClockwise(d.clockwise);
  if (homing != 1 || c_.clockwise() == 0 || !regs::HOME_TYPE.allowed(h.type)) return;
  const grip::Gripper& gripper = gripperOf(static_cast<GripperType>(h.type));
  if (h.table != tableOf(gripper, c_.clockwise())) return;
  grip::Calibration k;
  k.valid = true;
  k.zero = h.zero;
  k.padsMeet = h.padsMeet;
  k.friction = h.friction;
  k.springScale = h.springScale;
  k.positionScale = h.positionScale;
  if (!c_.load(gripper, k)) damaged_ = true;
}

void App::applySettings() {
  grip::SupplyLimits s;
  s.peakAmps = regs::SET_PEAK_CURRENT.real(setting_[2]);
  if (s.averageAmps > s.peakAmps) s.averageAmps = s.peakAmps;
  s.brakeWatts = STANDBY_WATTS + brakeWatts_;
  c_.setLimits(setting_[1], s);
}

GripperType App::type() const {
  return !c_.calibration().valid || saving_ ? GripperType::NOT_SET : typeOf(c_.gripper());
}

// ---- control task --------------------------------------------------------------------------------------------------
void App::control(uint32_t now, float volts, CanBus& bus, float brakeAmps) {
  ak::Frame f;
  bool send;
  {
    Guard g(platform_);
    now_ = now;
    volts_ = volts;
    brakeAmps_ = brakeAmps;
    if (!(volts >= 0.0f && volts < LOW_VOLTS)) poweredAt_ = now;
    while (bus.receive(f)) drive_.receive(f, now);
    send = drive_.tick(now, volts, f, brakeAmps);
    if (!send && setUpMotor_) {
      setUpMotor_ = false;
      f = ak::encodeFeedbackSetup(drive_.link.id(), true, false);
      send = true;
    }
    if (c_.takeSave()) saving_ = true;
    settle();
  }
  if (send) bus.send(f);
}

// What the gripper decides by itself shows up in the command registers.
void App::settle() {
  const State s = c_.state();
  if (trial_ && s == State::OFF) action_ = 0;              // done, or canceled
  trial_ = trial_ && s == State::HOMING;
  if (waiting_ && (c_.fault() == grip::Fault::NO_HOST || s == State::OFF || s == State::FAULT)) {
    waiting_ = false;                                      // nobody is there any more: do not start late
    action_ = static_cast<uint16_t>(action_ & ~GTO);
  }
  if (waiting_ && s == State::READY && !saving_) act();
  // It closes again on a lost part, although the last command was a stop or an activation.
  if (s == State::READY && c_.partLost() && c_.motion() == grip::Motion::MOVING && !(action_ & GTO)) {
    action_ = static_cast<uint16_t>(action_ | GTO);
    move_[0] = move_[3] = 0;
    pr_ = regs::countFromMm(0.0f);
  }
  const grip::StopReason why = c_.stopReason();
  if ((why == grip::StopReason::ROBOT_SILENT || why == grip::StopReason::TOO_HOT) && !c_.holding())
    action_ = static_cast<uint16_t>(action_ & ~GTO);
}

// ---- the other task ------------------------------------------------------------------------------------------------
void App::serve() {
  if (!saving_) return;                                    // set by the control task, cleared only here
  // The power has just gone: do not begin to write in the last ms. A homing that is not stored is no homing, that is safe.
  if (now_ != poweredAt_ && now_ - poweredAt_ < DYING_MS) return;
  HomingRecord h{};
  h.table = tableOf(c_.gripper(), c_.clockwise());         // cannot change while saving_ is set
  {
    Guard g(platform_);
    const grip::Calibration& k = c_.calibration();
    const grip::Gripper& gripper = c_.gripper();
    h.mark = HOMING_MARK;
    h.type = static_cast<uint16_t>(typeOf(gripper));
    h.zero = k.zero;
    h.padsMeet = k.padsMeet;
    h.friction = k.friction;
    h.springScale = k.springScale;
    h.positionScale = k.positionScale;
  }
  h.crc = sumOf(h);
  const bool good = platform_.save("homing", &h, sizeof h);
  Guard g(platform_);
  saving_ = false;
  if (!good) c_.homingNotStored();
}

void App::heard() {
  Guard g(platform_);
  // After a real silence reading is not enough: gFLT 9 stays until the robot commands again.
  if ((action_ & ACT) && cleared_ && c_.fault() != grip::Fault::NO_HOST) c_.hostAlive();
}

Reply App::byHand(uint16_t first, std::initializer_list<uint16_t> values) {
  return write(first, static_cast<uint16_t>(values.size()), values.begin(), false);
}

uint16_t App::get(uint16_t address) {
  uint16_t x = 0;
  read(address, 1, &x);
  return x;
}

App::Look App::look() {
  Guard g(platform_);
  const ak::Link& l = drive_.link;
  const grip::Calibration& k = c_.calibration();
  return {l.status(), l.frames(), c_.messageGap(), volts_, c_.supply().amps(), k.friction, k.springScale, k.padsMeet, ak::AK45_10.positionMax * k.positionScale, l.id(), l.silent(now_), l.fine(now_), damaged_, c_.clockwise(), c_.sign(), type() == GripperType::IRIS ? c_.gripper().waitEmpty : 0.0f};
}

Reply App::learnDirection(int clockwise) {
  if (clockwise != 1 && clockwise != -1) return Reply::BAD_VALUE;
  {
    Guard g(platform_);
    if ((action_ & ACT) || saving_ || c_.state() != State::OFF) return Reply::NOT_NOW;
    if (c_.clockwise() == clockwise) return Reply::OK;
  }
  DirectionRecord d{DIRECTION_MARK, static_cast<int16_t>(clockwise), 0};
  d.crc = sumOf(d);
  // The homing goes first: it was made with the other direction. So nothing wrong stays behind if the power fails in between.
  const bool good = platform_.erase("homing") && platform_.save("direction", &d, sizeof d);
  Guard g(platform_);
  if (c_.state() != State::OFF) {                          // the button was pressed meanwhile
    c_.reset();
    action_ = 0;
  }
  c_.setClockwise(good ? clockwise : 0);
  return good ? Reply::OK : Reply::NOT_NOW;
}

Reply App::brake() {
  Guard g(platform_);
  return !(action_ & ACT) && !saving_ && c_.brake() ? Reply::OK : Reply::NOT_NOW;
}

int App::closesClockwise(GripperType type) { return gripperOf(type).direction > 0.0f ? -1 : 1; }

bool App::setUpMotor() {
  Guard g(platform_);
  if (c_.state() != State::OFF || drive_.link.silent(now_)) return false;
  setUpMotor_ = true;
  return true;
}

App::Rest App::rest() {
  Guard g(platform_);
  if (volts_ < LOW_VOLTS && now_ - poweredAt_ > DYING_MS) return Rest::YES;               // no 24 V: the board is not in charge of the motor
  if (saving_ || (action_ & ACT) || c_.state() != State::OFF) return Rest::BUSY;
  if (!c_.located()) return Rest::UNKNOWN;
  if (std::fabs(c_.speed()) > STILL_SPEED) return Rest::BUSY;
  const bool parked = c_.gripper().parks() && c_.opening() > regs::strokeOf(type()) - 0.5f;          // off, and it stands there without the motor
  return parked || c_.opening() < c_.gripper().meetAt + CLOSED_ROOM ? Rest::YES : Rest::OPEN;
}

// ---- writing -------------------------------------------------------------------------------------------------------
Reply App::write(uint16_t first, uint16_t count, const uint16_t* in, bool host) {
  const uint32_t last = uint32_t{first} + count - 1;
  const auto inside = [first, last](const regs::Block& b) { return b.has(first) && b.has(last); };
  if (count == 0) return Reply::BAD_VALUE;
  if (inside(regs::COMMAND)) return command(first, count, in, host);
  if (inside(regs::SETTINGS)) return set(first, count, in);
  for (const regs::Block* b : {&regs::MOVE, &regs::HOME})
    if (inside(*b)) return count != b->count ? Reply::BAD_VALUE : b == &regs::MOVE ? move(in, host) : home(in, host);
  return Reply::BAD_REGISTER;
}

grip::Goal App::goal() const {
  grip::Goal g;
  g.opening = regs::MOVE_OPENING.real(move_[0]);
  g.speed = regs::MOVE_SPEED.real(move_[1]);
  g.force = regs::MOVE_FORCE.real(move_[2]) / forceScale();
  g.expected = move_[3] > 0 ? regs::MOVE_PART_WIDTH.real(move_[3]) : -1.0f;
  g.regrip = regrip_;
  return g;
}

// Carries out rATR or rGTO. If the gripper is still activating, settle() does it as soon as it is ready.
void App::act() {
  const bool done = action_ & ATR ? c_.release(action_ & ARD) : c_.goTo(goal());
  waiting_ = !done && (saving_ || c_.state() == State::STARTING || c_.state() == State::HOMING);
}

// 1000 to 1002, the way of common two-finger grippers with Modbus RTU. Never refused.
Reply App::command(uint16_t first, uint16_t count, const uint16_t* in, bool host) {
  Guard g(platform_);
  const uint16_t before = action_;
  bool newGoal = false;
  for (int i = 0; i < count; i++) {
    const uint16_t x = in[i];
    switch (first + i) {
      case regs::ACTION:
        action_ = x & (ACT | GTO | ATR | ARD);
        break;
      case regs::POSITION:
        if (regs::rPR.get(x) == pr_) break;
        pr_ = static_cast<uint8_t>(regs::rPR.get(x));
        move_[0] = regs::MOVE_OPENING.pack(regs::mmFromCount(pr_));
        newGoal = true;
        break;
      case regs::SPEED_FORCE:
        if (regs::rSP.get(x) != sp_) {
          sp_ = static_cast<uint8_t>(regs::rSP.get(x));
          move_[1] = regs::MOVE_SPEED.pack(regs::speedFromByte(sp_));
        }
        if (regs::rFR.get(x) != fr_) {
          fr_ = static_cast<uint8_t>(regs::rFR.get(x));
          move_[2] = regs::MOVE_FORCE.pack(regs::forceFromByte(fr_));
          newGoal = true;
        }
        regrip_ = fr_ > 0;
        break;
      default:                                             // 1003 to 1007 are spare
        break;
    }
  }
  if (newGoal) move_[3] = 0;

  if (!(action_ & ACT)) {
    if (!cleared_ || (before & ACT) || c_.state() != State::OFF || c_.fault() != grip::Fault::NONE) c_.reset();
    cleared_ = true;
    waiting_ = false;
    return Reply::OK;
  }
  if (!cleared_) {                                         // a robot that just goes on talking after power on starts nothing
    c_.goTo(goal());                                       // refused, and shows gFLT 7
    return Reply::OK;
  }
  const bool on = !(before & ACT), back = c_.fault() == grip::Fault::NO_HOST;
  if (on) c_.activate();
  if (host) c_.hostAlive(); else c_.hostIgnore();
  if (action_ & ATR) {
    if (on || !(before & ATR)) act();
  } else if (!(action_ & GTO)) {
    if (before & GTO) c_.stop();
    waiting_ = false;
  } else if (on || newGoal || back || waiting_ || !(before & GTO)) {
    act();
  }
  settle();
  return Reply::OK;
}

// 1100 to 1103: one message, real units, starts at once.
Reply App::move(const uint16_t* in, bool host) {
  constexpr const regs::Value* VALUES[] = {&regs::MOVE_OPENING, &regs::MOVE_SPEED, &regs::MOVE_FORCE, &regs::MOVE_PART_WIDTH};
  for (int i = 0; i < 4; i++)
    if (!VALUES[i]->allowed(in[i])) return Reply::BAD_VALUE;
  Guard g(platform_);
  const float widest = regs::strokeOf(type()) + 0.01f;
  if (regs::MOVE_OPENING.real(in[0]) > widest || regs::MOVE_PART_WIDTH.real(in[3]) > widest) return Reply::BAD_VALUE;
  if (c_.state() != State::READY || saving_) return Reply::NOT_NOW;
  if (c_.hot() && !c_.holding() && regs::MOVE_OPENING.real(in[0]) <= c_.opening()) return Reply::NOT_NOW;
  std::memcpy(move_, in, sizeof move_);
  regrip_ = true;
  pr_ = regs::countFromMm(regs::MOVE_OPENING.real(in[0]));
  sp_ = nearestByte(regs::MOVE_SPEED.real(in[1]), regs::SPEED_MIN, regs::SPEED_MAX);
  fr_ = nearestByte(regs::MOVE_FORCE.real(in[2]), regs::FORCE_MIN, regs::FORCE_MAX);
  action_ = ACT | GTO;
  if (host) c_.hostAlive(); else c_.hostIgnore();
  act();
  return Reply::OK;
}

// 1200 and 1201: the only way to start a homing. It says which gripper this is.
Reply App::trial(GripperType type) {
  const uint16_t in[2] = {static_cast<uint16_t>(regs::HOME_KEY.standard), static_cast<uint16_t>(type)};
  return home(in, false, true);
}

grip::Trial App::trialResult() {
  Guard g(platform_);
  return c_.trialResult();
}

bool App::inTrial() {
  Guard g(platform_);
  return trial_;
}

Reply App::silence(int ms) {
  if (ms < SILENCE_MIN || ms > SILENCE_MAX) return Reply::BAD_VALUE;
  if (!inTrial()) {
    {
      Guard g(platform_);
      if (c_.state() != State::READY || c_.motion() != grip::Motion::STANDING || !c_.located() || c_.opening() < SILENCE_ROOM) return Reply::NOT_NOW;
    }
    const float force = Controller::SILENT_FORCE * std::fmin(1.0f, forceScale());
    const uint16_t in[4] = {0, regs::MOVE_SPEED.pack(Controller::SILENT_SPEED), regs::MOVE_FORCE.pack(force), 0};
    const Reply r = move(in, false);
    if (r != Reply::OK) return r;
  }
  Guard g(platform_);
  return c_.silence(ms) ? Reply::OK : Reply::NOT_NOW;
}

grip::Silence App::silenceResult() {
  Guard g(platform_);
  return c_.silenceResult();
}

Reply App::home(const uint16_t* in, bool host, bool trial) {
  if (!regs::HOME_KEY.allowed(in[0]) || !regs::HOME_TYPE.allowed(in[1])) return Reply::BAD_VALUE;
  const grip::Gripper& gripper = gripperOf(static_cast<GripperType>(in[1]));
  bool starts;
  {
    Guard g(platform_);
    if ((action_ & ACT) || saving_ || c_.state() != State::OFF || !c_.canHome()) return Reply::NOT_NOW;
    starts = c_.homingProblem(gripper) == grip::Detail::NONE;
  }
  if (starts && !platform_.erase("homing")) return Reply::NOT_NOW;             // a failed homing must not leave an old one behind
  Guard g(platform_);
  // Meanwhile the button was pressed, or the motor came back and the old homing is still stored.
  if (c_.state() != State::OFF || (!starts && c_.homingProblem(gripper) == grip::Detail::NONE)) return Reply::NOT_NOW;
  action_ = ACT;
  cleared_ = true;
  trial_ = trial;
  if (trial) c_.trial(gripper); else c_.home(gripper);
  if (host) c_.hostAlive(); else c_.hostIgnore();
  return Reply::OK;
}

Reply App::set(uint16_t first, uint16_t count, const uint16_t* in) {
  const int at = first - regs::SETTINGS.start;
  for (int i = 0; i < count; i++)
    if (!regs::SETTING[at + i]->allowed(in[i])) return Reply::BAD_VALUE;
  {
    Guard g(platform_);
    if (action_ & ACT) return Reply::NOT_NOW;              // the flash may hold up the motor control for a moment
  }
  SettingsRecord s{};
  s.mark = SETTINGS_MARK;
  std::memcpy(s.value, setting_, sizeof s.value);
  std::memcpy(s.value + at, in, count * sizeof *in);
  s.crc = sumOf(s);
  if (!platform_.save("settings", &s, sizeof s)) return Reply::NOT_NOW;
  Guard g(platform_);
  std::memcpy(setting_, s.value, sizeof setting_);
  applySettings();
  return Reply::OK;
}

// ---- reading -------------------------------------------------------------------------------------------------------
Reply App::read(uint16_t first, uint16_t count, uint16_t* out) {
  const uint32_t last = uint32_t{first} + count - 1;
  const auto inside = [first, last](const regs::Block& b) { return b.has(first) && b.has(last); };
  if (count == 0) return Reply::BAD_VALUE;
  uint16_t all[regs::STATUS.count] = {};                   // the largest block
  const regs::Block* block = nullptr;
  Guard g(platform_);
  if (inside(regs::STATUS)) {
    block = &regs::STATUS;
    readStatus(all);
  } else if (inside(regs::RESERVE)) {
    block = &regs::RESERVE;
    readReserve(all);
  } else if (inside(regs::COMMAND)) {
    block = &regs::COMMAND;
    all[0] = action_;
    all[1] = pr_;
    all[2] = static_cast<uint16_t>(sp_ << 8 | fr_);
  } else if (inside(regs::MOVE)) {
    block = &regs::MOVE;
    std::memcpy(all, move_, sizeof move_);
  } else if (inside(regs::HOME)) {
    block = &regs::HOME;
  } else if (inside(regs::SETTINGS)) {
    block = &regs::SETTINGS;
    std::memcpy(all, setting_, sizeof setting_);
  } else {
    return Reply::BAD_REGISTER;
  }
  std::memcpy(out, all + (first - block->start), count * sizeof *out);
  return Reply::OK;
}

void App::readStatus(uint16_t (&out)[regs::STATUS.count]) const {
  const State s = c_.state();
  const bool ready = s == State::READY && !saving_, busy = s == State::STARTING || s == State::HOMING || saving_;
  const bool going = ready && (action_ & GTO), known = c_.located() && !saving_;
  const bool holding = ready && c_.holding();              // after a fault nobody can tell, although the springs may hold it
  const ak::Status& m = drive_.link.status();
  const float opening = known ? c_.opening() : NAN, amps = c_.sign() * m.amps;
  const auto put = [&out](uint16_t address, uint16_t x) { out[address - regs::STATUS.start] |= x; };
  const auto bits = [&put](const regs::Bits& b, unsigned x) { put(b.address, b.put(0, x)); };
  const auto value = [&put](const regs::Value& v, float x) { put(v.address, v.pack(x)); };
  bits(regs::gACT, action_ & ACT ? 1 : 0);
  bits(regs::gGTO, going);
  bits(regs::gSTA, static_cast<unsigned>(ready ? regs::Activation::READY : busy ? regs::Activation::BUSY : regs::Activation::OFF));
  bits(regs::gOBJ, going ? static_cast<unsigned>(c_.contact()) : 0);
  bits(regs::gFLT, static_cast<unsigned>(c_.fault()));
  bits(regs::gPR, pr_);
  bits(regs::gPO, known ? regs::countFromMm(opening) : 0);
  bits(regs::gCU, static_cast<unsigned>(std::lround(std::fmin(std::fabs(amps) * 100.0f, 255.0f))));
  value(regs::OPENING, opening);
  value(regs::FORCE, holding ? c_.force() * forceScale() : 0.0f);
  value(regs::STOP_REASON, static_cast<float>(c_.stopReason()));
  value(regs::DETAIL, static_cast<float>(c_.detail()));
  bits(regs::HOMING_NEEDED, !c_.calibration().valid || saving_);
  bits(regs::HOLDING, holding);
  bits(regs::PART_LOST, c_.partLost());
  bits(regs::LIMITED, c_.limited() || (ready && goal().force > c_.gripper().gripMost + 0.5f));
  bits(regs::PARKED, known && ready && c_.parked());
  bits(regs::HEAT_WARNING, c_.warm());
  bits(regs::LONG_HOLD, c_.heldLong());
  bits(regs::SWITCH_OFF_24V, c_.detail() == grip::Detail::BRAKE_ON);
  value(regs::TIP_SHIFT, known ? regs::tipShift(type(), opening) : 0.0f);
  value(regs::STATE, static_cast<float>(saving_ ? State::HOMING : s));
  value(regs::SPEED, known ? c_.speed() : 0.0f);
  value(regs::SUPPLY, volts_);
  value(regs::MOTOR_CURRENT, amps);
  value(regs::DRIVER_TEMPERATURE, m.boardCelsius);
  value(regs::GRIPPER_TYPE, static_cast<float>(type()));
  put(regs::VERSION.address, regs::MAP_VERSION * 100 + FIRMWARE);
}

void App::readReserve(uint16_t* out) const {
  const auto value = [out](const regs::Value& v, float x) { out[v.address - regs::RESERVE.start] = v.pack(x); };
  const bool homed = c_.calibration().valid && !saving_;
  value(regs::HEAT_USED, c_.heatUsed() * 100.0f);
  value(regs::WAIT_OPENING, homed ? c_.waitOpening() : NAN);
  value(regs::POSSIBLE_FORCE, homed && c_.located() ? c_.possibleForce() * forceScale() : NAN);
  value(regs::BRAKE_CURRENT, brakeAmps_);
}

}  // namespace app
