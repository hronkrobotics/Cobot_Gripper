// A simulated gripper: rotor, gearbox with play, cam or pinion, fingers, rubber stops, part, springs, the brake circuit of the board,
// and an AK motor that talks in real CAN frames. Calculated from the maker's figures or assumed (marked). Nothing was measured.
//
//   rotor (inertia at the output, friction) -- play 18 arcmin, tooth stiffness -- cam or pinion, fingers -- finger spring -- part
//
// Opening, slope and spring over the motor angle come from every row of motion.json (gripper_curves.h). The firmware has fewer rows.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstring>
#include <deque>
#include <random>

#include "drive.h"
#include "gripper_curves.h"
#include "grippers.h"

namespace sim {

// The mechanics as the CAD wrote them down.
class Real {
 public:
  explicit Real(const char* name) : m(std::strcmp(name, "link") == 0 ? LINK : std::strcmp(name, "iris") == 0 ? IRIS : RAIL) {}
  const Mechanics& m;
  struct Point { double opening, slope, spring; };
  Point at(double angle) const {
    const RealRow &a = m.rows[0], &z = m.rows[m.count - 1];
    if (angle <= a.angle) return {a.opening + a.slope * (angle - a.angle), a.slope, a.spring};
    if (angle >= z.angle) return {z.opening + z.slope * (angle - z.angle), z.slope, z.spring};
    while (angle < m.rows[near_].angle) near_--;
    while (angle > m.rows[near_ + 1].angle) near_++;
    const RealRow &p = m.rows[near_], &q = m.rows[near_ + 1];
    const double h = q.angle - p.angle, t = (angle - p.angle) / h, u = 1 - t;
    return {u * u * ((1 + 2 * t) * p.opening + t * h * p.slope) + t * t * ((3 - 2 * t) * q.opening - u * h * q.slope),
            6 * t * u * (q.opening - p.opening) / h + u * (1 - 3 * t) * p.slope + t * (3 * t - 2) * q.slope, p.spring + (q.spring - p.spring) * t};
  }
  double full() const { return m.rows[m.count - 1].opening; }
  bool parks() const { return m.parkTo > 0; }
  double angle(double opening) const {        // more than fully open = on the parking place
    if (opening > full() && parks()) return m.parkAt;
    double low = m.rows[0].angle - 1, high = m.rows[m.count - 1].angle + (parks() ? 0 : 1);
    for (int i = 0; i < 60; i++) (at((low + high) / 2).opening < opening ? low : high) = (low + high) / 2;
    return (low + high) / 2;
  }
  double most(double opening, bool opens) const {       // N m, what the motion file allows there
    const auto value = [&](int i) { return opens ? m.limits[i].open : m.limits[i].close; };
    if (opening <= m.limits[0].opening) return value(0);
    for (int i = 1; i < m.limitCount; i++)
      if (opening <= m.limits[i].opening)
        return value(i - 1) + (value(i) - value(i - 1)) * (opening - m.limits[i - 1].opening) / (m.limits[i].opening - m.limits[i - 1].opening);
    return value(m.limitCount - 1);
  }

 private:
  mutable int near_ = 0;
};

enum class Quiet { LETS_GO, HOLDS, GOES_ON };  // what a motor does that hears nothing for longer than motorTimeout. Nobody knows, so test all

struct World {
  const grip::Gripper* gripper = &grip::RAIL;
  ak::Motor motor = ak::AK45_10;
  double play = 18.0 / 60.0 * M_PI / 180.0;   // rad, full gearbox play at the output
  double toothStiffness = 300.0;              // N m/rad, assumed
  double rotorFriction = 0.10;                // N m at the output
  double jawDrag = 1.5;                       // N on each finger, assumed
  double meshLoss = 0.05;                     // part of the pad torque lost on the way
  double stopStiffness = 100.0;               // N m/rad of the rubber stops, assumed
  double part = -1.0;                         // mm, width of a hard part, below 0 = nothing there
  double wall = 1e9;                          // mm, something outside that stops the opening fingers here
  bool oneFinger = false;                     // only one finger meets part or wall: it alone carries the whole motor
  double fingerStiffness = 20.0;              // N/mm of each finger
  double fingerDamping = 0.02;                // N s/mm of each finger, assumed
  double padsMeet = 0.0;                      // mm of opening where the pads touch
  double springScale = 1.0;
  double torqueScale = 1.0;                   // real torque / torque that the motor reports
  double positionScale = 1.0;                 // real MIT position range / the one we assume (12.5 / 12.56 = 0.9952)
  double phaseTorque = 2.6;                   // N m, phase current limit set in the PC tool (2.3 A)
  double noLoadSpeed = 15.7;                  // rad/s
  bool outputEncoder = true;                  // the angle comes from the output side of the gearbox
  int busDelay = 1;                           // ms from sending to acting, both directions
  int feedbackEvery = 2;                      // ms
  int motorTimeout = 1000;                    // ms
  Quiet quiet = Quiet::LETS_GO;               // ASSUMED: the manual does not say what it does
  double volts = 24.0;
  double clampVolts = 0.0;                    // unpowered: the driver's diodes brake once the motor makes more than this. 0 = leave it out
  bool brake = true;                          // the brake transistor of the board. The motor feeds it through its driver, ASSUMED
  double brakeVolts = 2.2;                    // it conducts so far above the robot voltage. 1.2 to 4 by its data sheet
  bool brakeBroken = false;                   // a short circuit in it
  double boardCelsius = 35.0;
  double currentNoise = 0.0;                  // A rms on the reported Iq
  double speedNoise = 0.0;                    // rad/s rms at the output, reported and inside the motor's own loop
  double cogging = 0.0;                       // N m amplitude at the output, 84 times per rotor turn. Not in the reported current
  double lossScale = 1.0;                     // 0.8 = cold copper, takes up less of the energy that comes back
  int clockwise = 1;                          // the angle of the motor while its face turns clockwise: 1 = grows, -1 = falls
  bool mirrored = false;                      // the hand opens with the other turn than motion.json says: its opens_clockwise is wrong
  uint8_t id = 1;                             // CAN id of the motor
  bool fine = true;                           // the extra frame with the fine angle is switched on
  int steps = 100;                            // of the calculation in each ms. 20 is five times faster and still stable
};

// The gripper alone. Whoever controls it calls before(), next(), command(), after() once for each millisecond.
class Machine {
 public:
  World w;
  uint32_t now = 0;
  bool canUp = true, powered = true;
  bool deaf = false;                          // the motor talks but does not hear
  double hand = 0;                            // N that somebody pulls each finger open, below 0 = pushes it closed
  uint8_t motorFault = 0;
  // recorded
  double padForce = 0, peakForce = 0, peakAmps = 0, amps = 0, busEnergy = 0, busiestSecond = 0;    // busEnergy: most energy that piled up on the 24 V side, J
  double torque = 0;                          // of the motor, opening = plus
  double overLimit = -9, overAt = 0;          // N m, how far the motor ever went over the torque limit of the motion file, and at which opening
  uint32_t overMs = 0;                        // for how many ms it was more than 0.15 N m
  double overPush = 0;                        // N m s, the most that one stay above the limit added to the rotor. A move at full speed gives it 0.017.
                                              // Not while the CAN cable is broken: then the motor goes on alone, with at most phaseTorque
  double wallForce = 0;                       // N on the finger that meets the wall
  static inline int impossible = 0;           // how often a part or a wall appeared so far inside the fingers that no grip bends them that much
  Real real;

  // more than 140 = parked, if the gripper can do that
  Machine(const World& world, double opening, double zero = 0.7) : w(world), real(world.gripper->name), zero_(zero) { rotor_ = pinion_ = real.angle(opening); }
  const grip::Gripper& g() const { return *w.gripper; }
  double opening() const { return real.at(pinion_).opening; }
  double fingerSpeed() const { return pinionSpeed_ * real.at(pinion_).slope / 2; }       // mm/s, opening = plus
  double rotorSpeed() const { return rotorSpeed_; }
  double angle() const { return pinion_; }                                               // rad of the cam or pinion, 0 = closed
  void turnBy(double angle) { rotor_ += angle; pinion_ += angle; }                       // somebody turned it, rad, opening = plus
  void turnFace(double clockwise) { turnBy(clockwise * g().direction * (w.mirrored ? -1 : 1)); }          // the same as you look at the face of the motor

  void losePlace(double angle) { turns_ += angle; }                                 // the encoder of the motor jumps, without a restart
  void cutPower() { powered = false; hasCommand_ = false; }
  void restorePower() {
    powered = true;
    boots_ = true;
    turns_ = -std::floor((sign() * rotor_ + zero_) / (2 * M_PI)) * 2 * M_PI;       // knows its angle only inside one turn
  }

  float volts() const { return static_cast<float>(powered ? w.volts : 0.0); }             // of the robot, measured before the diode of the board
  float brakeAmps() const { return static_cast<float>(w.brakeBroken && powered ? 3.3 : std::min(3.3, brakeAmps_)); }      // the board cannot show more

  void before() {
    now++;
    if (w.part != part_ || w.wall != wall_) impossible += std::max(w.part - opening(), opening() - w.wall) / 2 * w.fingerStiffness > 110;
    part_ = w.part;
    wall_ = w.wall;
    if (powered && canUp) {
      if (boots_) { toBoard_.push_back({now + w.busDelay, bootFrame()}); boots_ = false; }
      if (now % w.feedbackEvery == 0) {
        toBoard_.push_back({now + w.busDelay, statusFrame()});
        if (w.fine) toBoard_.push_back({now + w.busDelay, fineFrame()});
      }
    }
  }
  bool next(ak::Frame& f) {                   // a frame that has arrived at the board
    if (toBoard_.empty() || toBoard_.front().at > now) return false;
    f = toBoard_.front().frame;
    toBoard_.pop_front();
    return true;
  }
  void command(const ak::Frame& f) {          // the board sends
    sent++;
    if (canUp && powered && !deaf) toMotor_.push_back({now + w.busDelay, f});
  }
  void after() {
    while (!toMotor_.empty() && toMotor_.front().at <= now) {
      if (powered) {
        ak::Mit m;
        const ak::Frame& f = toMotor_.front().frame;
        if ((f.id & 0xFF) == w.id && ak::decodeMit(w.motor, f, m)) { command_ = m; hasCommand_ = true; commandAt_ = now; }
        if (f.id == ak::encodeFeedbackSetup(w.id, true, false).id) { flashWrites++; w.fine = f.data[6] & 0x80; }
      }
      toMotor_.pop_front();
    }
    if (hasCommand_ && static_cast<int>(now - commandAt_) == w.motorTimeout + 1) {
      if (w.quiet == Quiet::LETS_GO) hasCommand_ = false;
      if (w.quiet == Quiet::HOLDS) command_ = {static_cast<float>(seenAngle() / w.positionScale), 0.0f, 50.0f, 1.0f, 0.0f};
    }
    const int N = w.steps;
    double watts = 0;
    shake_ = noise(w.speedNoise);
    for (int i = 0; i < N; i++) watts += physics(0.001 / N) / N;
    if (powered) {                            // what comes back and is not used up lifts the motor side until the brake takes it
      const double back = -(watts + 3.0) / (w.volts + w.brakeVolts);
      brakeAmps_ += ((w.brake ? std::max(0.0, back) : 0.0) - brakeAmps_) * 0.2;
      const double at = opening(), over = !hasCommand_ ? -9 : std::fabs(torque) - real.most(at, torque > 0);
      if (over > overLimit) { overLimit = over; overAt = at; }
      overMs += over > 0.15;
      push_ = over > 0.05 && canUp ? push_ + over * 0.001 : 0.0;
      overPush = std::max(overPush, push_);
    }
    amps = std::max(0.0, watts + (powered ? 3.0 : 0.0)) / 24.0;
    piled_ = std::max(0.0, piled_ - (watts + (powered ? 3.0 : 0.0)) * 0.001);           // 3 W go into the electronics
    busEnergy = std::max(busEnergy, piled_);
    slowAmps_ += (amps - slowAmps_) * 0.1;    // 10 ms, what capacitors on the board smooth
    peakAmps = std::max(peakAmps, slowAmps_);
    second_.push_back(amps);
    sum_ += amps;
    if (second_.size() > 1000) { sum_ -= second_.front(); second_.pop_front(); }
    if (second_.size() == 1000) busiestSecond = std::max(busiestSecond, sum_ / 1000);
    ampSeconds += amps * 0.001;
  }
  uint32_t sent = 0, flashWrites = 0;
  const ak::Mit& last() const { return command_; }                                        // what the motor heard last
  double ampSeconds = 0;

 protected:
  struct Timed { uint32_t at; ak::Frame frame; };
  std::deque<Timed> toBoard_, toMotor_;
  std::deque<double> second_;
  double sum_ = 0, slowAmps_ = 0, piled_ = 0;
  double rotor_ = 0, rotorSpeed_ = 0, pinion_ = 0, pinionSpeed_ = 0, zero_, turns_ = 0, seenSpeed_ = 0;
  ak::Mit command_;
  bool hasCommand_ = false, boots_ = false;
  uint32_t commandAt_ = 0;
  mutable std::mt19937 random_{7};
  double noise(double rms) const { return rms > 0 ? std::normal_distribution<double>(0.0, rms)(random_) : 0.0; }
  double shake_ = 0, brakeAmps_ = 0, push_ = 0, part_ = -1, wall_ = 1e9;

  double sign() const { return g().direction * w.clockwise * (w.mirrored ? -1 : 1); }    // 1 = the angle of the motor grows when the hand opens
  double seenAngle() const { return sign() * (w.outputEncoder ? pinion_ : rotor_) + zero_ + turns_; }

  ak::Frame make(ak::Mode mode, uint8_t length) const {
    ak::Frame f;
    f.id = ak::identifier(mode, w.id);
    f.length = length;
    return f;
  }
  ak::Frame bootFrame() const {
    ak::Frame f = make(ak::Mode::BOOT, 4);
    for (int i = 0; i < 4; i++) f.data[i] = static_cast<uint8_t>(0xFA + i);
    return f;
  }
  ak::Frame statusFrame() const {
    ak::Frame f = make(ak::Mode::STATUS, 8);
    const auto put = [&f](int at, double x) {
      const int v = static_cast<int>(std::lround(std::clamp(x, -32000.0, 32000.0)));
      f.data[at] = static_cast<uint8_t>(v >> 8);
      f.data[at + 1] = static_cast<uint8_t>(v);
    };
    put(0, seenAngle() * 180 / M_PI * 10);
    put(2, sign() * ak::erpm(w.motor, static_cast<float>(seenSpeed_ + shake_)) / 10);
    put(4, (sign() * torque / w.torqueScale / w.motor.torquePerAmp + noise(w.currentNoise)) * 100);
    f.data[6] = static_cast<uint8_t>(static_cast<int8_t>(w.boardCelsius));
    f.data[7] = motorFault;
    return f;
  }
  ak::Frame fineFrame() const {
    ak::Frame f = make(ak::Mode::FINE_POSITION, 4);
    const auto v = static_cast<uint32_t>(static_cast<int32_t>(std::lround(seenAngle() * 180 / M_PI * 100)));
    for (int i = 0; i < 4; i++) f.data[i] = static_cast<uint8_t>(v >> (24 - 8 * i));
    return f;
  }

  static void move(double& speed, double net, double drag, double inertia, double dt) {       // friction that really stops
    const double before = speed;
    if (before == 0.0 && std::fabs(net) <= drag) return;
    const double sign = before != 0.0 ? (before > 0 ? 1 : -1) : (net > 0 ? 1 : -1);
    speed += (net - sign * drag) / inertia * dt;
    if (before != 0.0 && speed * before < 0.0) speed = 0.0;
  }

  static constexpr double ROTOR = 157.33e-7 * 100;               // kg m2 at the output, data sheet of the maker

  double physics(double dt) {
    const Real::Point here = real.at(pinion_);
    const double arm = here.slope / 1000.0;
    // motor: the MIT law runs inside the driver, current follows within half a millisecond, speed is filtered over 1 ms
    seenSpeed_ += (rotorSpeed_ - seenSpeed_) * dt / 0.001;
    double wanted = 0.0;
    if (powered && hasCommand_ && motorFault == 0)
      wanted = sign() * (command_.kp * (command_.position * w.positionScale - seenAngle()) + command_.kd * (command_.speed - sign() * (seenSpeed_ + shake_)) + command_.torque);
    wanted = std::clamp(wanted, -w.phaseTorque, w.phaseTorque);
    const double room = std::max(0.0, w.noLoadSpeed - std::fabs(rotorSpeed_)) / (w.noLoadSpeed * 0.2) * w.phaseTorque;      // back-EMF
    if (wanted * rotorSpeed_ > 0.0) wanted = std::clamp(wanted, -room, room);
    if (!powered && w.clampVolts > 0.0) {     // back-EMF against the clamp, 75 rpm/V, 10:1, 2.2 ohm, 0.127 N m/A
      const double emf = std::fabs(rotorSpeed_) * 10 * 30 / M_PI / 75;
      if (emf > w.clampVolts) wanted = -(rotorSpeed_ > 0 ? 1 : -1) * 10 * 0.127 * (emf - w.clampVolts) / 2.2;
    }
    // The same against the brake: diodes 1.4 V, transistor, winding 2.2 ohm and 1 ohm on the board. With the 24 V there it starts later.
    const bool alone = !(powered && hasCommand_ && motorFault == 0);
    if (alone && w.brake) {
      const double emf = std::fabs(rotorSpeed_) * 10 * 30 / M_PI / 75, by = std::max(0.0, (emf - 1.4 - w.brakeVolts - volts()) / 3.2);
      wanted = -(rotorSpeed_ > 0 ? 1 : -1) * 10 * 0.127 * by;
      if (!powered) brakeAmps_ = by;
    }
    torque += (wanted * w.torqueScale - torque) * (powered ? dt / 0.0005 : 1.0);
    // teeth with play
    const double twist = rotor_ - pinion_, half = w.play / 2;
    double teeth = 0.0;
    if (std::fabs(twist) > half) {
      teeth = w.toothStiffness * (twist - (twist > 0 ? half : -half)) + 0.05 * (rotorSpeed_ - pinionSpeed_);
      if (teeth * twist < 0.0) teeth = 0.0;
    }
    // fingers, all forces on the opening coordinate; + opens. One finger alone moves only half of the opening, so it counts half
    const double pairs = real.m.fingers / 2.0;              // the opening is twice the way of one finger, and the motor carries all of them
    const double at = here.opening, speed = pinionSpeed_ * here.slope, share = w.oneFinger ? 1.0 / real.m.fingers : 1.0;
    padForce = wallForce = 0.0;
    const auto press = [&](double deep, double in) { return deep > 0 ? std::max(0.0, w.fingerStiffness * deep / 2 + w.fingerDamping * in / 2) : 0.0; };
    const double pads = press(w.padsMeet - at, -speed), part = w.part >= 0 ? press(w.part - at, -speed) : 0.0;
    const double hold = part * share > pads ? part * share : pads;                       // on both fingers
    padForce = std::max(pads, part);
    wallForce = press(at - w.wall, speed);
    peakForce = std::max(peakForce, padForce);
    const auto rubber = [&](double deep, double in) { return deep > 0 ? std::max(0.0, w.stopStiffness * deep + 0.1 * in) : 0.0; };
    const double stop = rubber(real.m.stopClosed - pinion_, -pinionSpeed_) - rubber(pinion_ - real.m.stopOpen, pinionSpeed_);
    const double pull = w.springScale * here.spring;
    const double net = teeth + stop + (hold - pull - wallForce * share + hand) * arm * pairs;
    const double drag = (w.jawDrag + w.meshLoss * (hold + wallForce * share)) * arm * pairs;
    const double inside = std::max(1e-5, real.m.inertia - ROTOR);                         // cam and hub
    move(rotorSpeed_, torque - teeth + w.cogging * std::sin(84 * w.motor.ratio * rotor_), w.rotorFriction, ROTOR, dt);
    move(pinionSpeed_, net, drag, inside + real.m.fingers * real.m.fingerMass * (arm / 2) * (arm / 2), dt);
    rotor_ += rotorSpeed_ * dt;
    pinion_ += pinionSpeed_ * dt;
    return torque * rotorSpeed_ + w.lossScale * g().lossPerTorque2 * torque * torque;
  }
};

// The same with the motor control alone, no registers.
class Plant : public Machine {
 public:
  grip::Drive drive;
  Plant(const World& world, const grip::Tuning& tuning, double opening, double zero = 0.7)
      : Machine(world, opening, zero), drive(world.motor, world.id, *world.gripper, tuning) { c().setClockwise(world.clockwise); }
  grip::Controller& c() { return drive.control; }
  void calibrate() {                          // as if it had been homed before
    grip::Calibration k;
    k.valid = true;
    k.zero = static_cast<float>(zero_);
    k.padsMeet = static_cast<float>(w.padsMeet - real.m.meetAt);
    k.friction = g().friction;
    c().load(k);
  }
  void run(int ms) { for (int i = 0; i < ms; i++) step(); }
  // A part between the fingers. A hand that stands too far closed opens first, as a robot has to do it.
  void put(double width) {
    if (opening() < width + 3) {
      c().goTo({static_cast<float>(width) + 20, 125, 60, -1, true});
      for (int i = 0; i < 8000 && c().motion() == grip::Motion::MOVING; i++) step();
      run(500);
      peakForce = 0;
    }
    w.part = width;
  }
  void step() {                               // one millisecond
    before();
    ak::Frame f;
    while (next(f)) drive.receive(f, now);
    if (drive.tick(now, volts(), f, brakeAmps())) command(f);
    after();
  }
};

// Does a homing under the name of another hand end with a fitting detail? A hand that opens the other way round moves the wrong way. One that
// opens the same way is found by its springs or its travel, or it does not open: a start for the springs of OLGA Rail is too gentle for OLGA Link.
inline bool saysWrongHand(grip::Detail d, const grip::Gripper& real, const grip::Gripper& named, bool learnedRight = true) {
  if (d == grip::Detail::WRONG_WAY) return true;
  return (real.direction == named.direction) == learnedRight && (d == grip::Detail::WRONG_TYPE || d == grip::Detail::PADS_NOT_FOUND);
}

inline World linkWorld() {
  World w;
  w.gripper = &grip::LINK;
  w.meshLoss = 1 - LINK.efficiency;
  return w;
}

inline World irisWorld() {
  World w;
  w.gripper = &grip::IRIS;
  w.meshLoss = 1 - IRIS.efficiency;
  w.jawDrag = 0.33;                          // 15 N mm in the seals of each arm (calc.py), on a lever of 45 mm
  w.fingerStiffness = IRIS.fingerStiffness;
  w.padsMeet = IRIS.meetAt;
  w.phaseTorque = 1.58;                       // 1.4 A, set in the motor itself
  return w;
}

}  // namespace sim
