// Joins the CAN frames and the controller. The board only has to move frames: every received frame into receive(), once per
// millisecond tick(), and the frame it returns onto the bus. lib/gripper_app does that.
#pragma once
#include "ak45_can.h"
#include "controller.h"

namespace grip {

class Drive {
 public:
  static constexpr uint32_t SEND_EVERY = 2;               // ms, 500 commands per second
  Drive(const ak::Motor& motor, uint8_t id, const Gripper& gripper, const Tuning& tuning) : link(motor, id), control(gripper, tuning) {}

  // There is one motor on the bus. Its id does not matter: the board takes it from the first status frame.
  ak::Kind receive(const ak::Frame& f, uint32_t now) {
    const bool waits = control.state() == State::OFF || control.state() == State::STARTING;
    if (ak::isStatus(f) && (f.id & 0xFF) != link.id() && link.silent(now) && waits) link.adopt(static_cast<uint8_t>(f.id));
    return link.receive(f, now);
  }
  // volts = measured 24 V of the robot, below 0 = not measured. brakeAmps = current through the brake of the board.
  // Returns true if `out` has to be sent.
  bool tick(uint32_t now, float volts, ak::Frame& out, float brakeAmps = 0.0f) {
    const ak::Status& s = link.status();
    Sense in;
    in.now = now;
    in.fresh = link.takeFresh();
    link.watch(now);
    in.silent = link.silent(now);
    in.rebooted = link.takeReboot();
    in.angle = s.position;
    in.speed = s.speed;
    in.torque = s.torque;
    in.boardCelsius = s.boardCelsius;
    in.motorFault = in.silent ? 0 : s.fault;
    in.volts = volts;
    in.brakeAmps = brakeAmps;
    const Output o = control.tick(in);
    // Answer one tick after each status frame, whatever the phase between the two clocks is. In the simulation a drifting phase
    // moves the contact peak at 100 mm/s between 22 and 32 N; this keeps it on the good side.
    if (in.fresh) freshAt_ = now;
    // A contact or a stop does not wait: at 100 mm/s every ms is worth 2 N and more.
    const uint32_t since = now - sentAt_;
    const bool turned = control.motion() != motion_;
    if (!o.send || since == 0 || (!turned && (since < SEND_EVERY || (now - freshAt_ != 1 && since == SEND_EVERY)))) return false;
    motion_ = control.motion();
    sentAt_ = now;
    out = ak::encodeMit(link.motor(), link.id(), o.command);
    return true;
  }

  ak::Link link;
  Controller control;

 private:
  uint32_t sentAt_ = 0, freshAt_ = 0;
  Motion motion_ = Motion::STANDING;
};

}  // namespace grip
