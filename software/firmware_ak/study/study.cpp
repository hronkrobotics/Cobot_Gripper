// Simulated grasps with the real controller code, to choose the gains. Prints CSV blocks, study.py builds, runs and draws.
#include <cstdio>
#include <cstring>
#include <string>

#include "plant.h"

namespace {

double part = 60;                               // mm. Small changes move the touch moment against the 2 ms messages

struct Result {
  double peak = 0, reached = 0, first = 0;      // N, mm/s of one finger at the first touch, ms from touch to the controller seeing it
  double settled = 0, ripple = 0, settleMs = 0; // N, N, ms from touch until within 10 % of the goal for good
  bool found = false, falseStop = false;
};

// Opens, then closes on a hard part 60 mm wide at a fixed speed. The gentle-speed rule is switched off to see the bare effect.
Result grasp(sim::World w, grip::Tuning t, float speed, float force, FILE* trace = nullptr) {
  t.peakPerSpeed = 1e-4f;
  t.supply.brakeWatts = 1000.0f;                // nor the speed limit for springs that push the motor
  Result r;
  w.part = -1;
  sim::Plant p(w, t, 0.5);
  p.run(50);
  p.c().home();                                 // measures friction and springs, ends 100 mm open
  p.run(20000);
  if (p.c().state() != grip::State::READY) {
    fprintf(stderr, "homing failed: detail %s\n", std::to_string(static_cast<int>(p.c().detail())).c_str());
    r.falseStop = true;
    return r;
  }
  p.c().goTo({130.0f, 50.0f, 60.0f, -1.0f, true});
  p.run(1500);
  if (p.c().opening() < 129) {
    fprintf(stderr, "stopped while opening at %.1f, outside %.1f N\n", p.opening(), p.c().outsideForce());
    r.falseStop = true;
    return r;
  }
  p.w.part = part;
  p.peakForce = 0;
  p.c().goTo({0.0f, speed, force, -1.0f, true});
  double touch = -1, seen = -1, low = 1e9, high = 0, late = 0;
  for (int i = 0; i < 6000; i++) {
    const double v = p.fingerSpeed();
    p.step();
    if (touch < 0 && p.padForce > 0) { touch = i; r.reached = -v; }
    if (touch >= 0 && seen < 0 && p.c().motion() != grip::Motion::MOVING) seen = i;
    if (touch < 0 && p.c().motion() != grip::Motion::MOVING) { fprintf(stderr, "stopped while closing at %.1f after %d ms, outside %.1f N\n", p.opening(), i, p.c().outsideForce()); r.falseStop = true; return r; }
    if (touch >= 0 && std::fabs(p.padForce - force) > 0.1 * force) late = i;
    if (i > 5000) { low = std::min(low, p.padForce); high = std::max(high, p.padForce); }
    if (trace && touch >= 0 && i - touch < 400) fprintf(trace, "%g,%.0f,%.3f,%.3f,%.3f,%.3f\n", speed, i - touch, p.padForce, -p.fingerSpeed(), p.opening(), -p.torque);
  }
  r.peak = p.peakForce;
  r.first = seen - touch;
  r.settled = (low + high) / 2;
  r.ripple = high - low;
  r.settleMs = late > 5900 ? -1 : late - touch;
  r.found = p.c().contact() == grip::Contact::CLOSING;
  return r;
}

// Peak if nothing reacts and the motor pushes on with nothing: speed x sqrt(stiffness x mass) of one finger.
double passive(const sim::World& w, double speed) {
  const double arm = w.gripper->gearing.slope(w.gripper->gearing.angle(60)) / 2000.0;
  const double mass = w.gripper->inertia / (2 * arm * arm) + w.gripper->fingerMass;
  return speed / 1000 * std::sqrt(w.fingerStiffness * 1000 * mass);
}

// The worst peak of twelve touch moments. A single run can be lucky by several N.
Result worst(const sim::World& w, const grip::Tuning& t, float speed, float force, FILE* trace) {
  Result r = grasp(w, t, speed, force, trace);
  for (int i = 1; i < 12; i++) {
    part = 60 + 0.043 * i;
    const Result x = grasp(w, t, speed, force);
    if (x.falseStop || x.peak > r.peak) r = x;
  }
  part = 60;
  return r;
}

void row(const char* what, const Result& r) {
  printf("%s,%.1f,%.1f,%.0f,%.1f,%.2f,%.0f,%d,%d\n", what, r.reached, r.peak, r.first, r.settled, r.ripple, r.settleMs, r.found, r.falseStop);
}

}  // namespace

int main(int argc, char** argv) {
  const grip::Tuning base;
  char name[200];
  FILE* trace = argc > 1 ? fopen(argv[1], "w") : nullptr;
  if (trace) fprintf(trace, "speed,ms,force,finger,opening,torque\n");
  const char* head = "speed,peak,seen_ms,force,ripple,settle_ms,found,false_stop";

  printf("#peak\ngripper,goal,wanted,passive,%s\n", head);
  for (int link = 0; link < 2; link++)
    for (float force : {10.0f, 30.0f, 70.0f})
      for (float speed : {25.0f, 50.0f, 100.0f}) {
        const sim::World w = link ? sim::linkWorld() : sim::World{};
        snprintf(name, sizeof name, "%s,%g,%g,%.1f", link ? "link" : "rail", force, speed, passive(w, speed));
        row(name, worst(w, base, speed, force, !link && force == 10.0f ? trace : nullptr));
      }

  printf("#gains\ngripper,bandwidth,observer,press,%s\n", head);
  for (int link = 0; link < 2; link++)
    for (float bandwidth : {60.0f, 100.0f, 150.0f, 200.0f})
      for (float observer : {120.0f, 250.0f, 400.0f})
        for (float press : {0.7f, 1.3f, 2.0f}) {
          grip::Tuning t = base;
          t.bandwidth = bandwidth;
          t.observer = observer;
          t.pressDamping = press;
          snprintf(name, sizeof name, "%s,%g,%g,%g", link ? "link" : "rail", bandwidth, observer, press);
          row(name, grasp(link ? sim::linkWorld() : sim::World{}, t, 100.0f, 10.0f));
        }

  printf("#robust\ngripper,change,%s\n", head);
  struct Change { const char* name; void (*apply)(sim::World&); };
  const Change changes[] = {
      {"as assumed", [](sim::World&) {}},
      {"friction x 0.5", [](sim::World& w) { w.rotorFriction *= 0.5; w.jawDrag *= 0.5; }},
      {"friction x 1.5", [](sim::World& w) { w.rotorFriction *= 1.5; w.jawDrag *= 1.5; }},
      {"friction x 2", [](sim::World& w) { w.rotorFriction *= 2; w.jawDrag *= 2; }},
      {"no play", [](sim::World& w) { w.play = 0; }},
      {"play x 2", [](sim::World& w) { w.play *= 2; }},
      {"angle from the rotor side", [](sim::World& w) { w.outputEncoder = false; }},
      {"fingers 10 N/mm", [](sim::World& w) { w.fingerStiffness = 10; }},
      {"fingers 100 N/mm", [](sim::World& w) { w.fingerStiffness = 100; }},
      {"torque 11 % low", [](sim::World& w) { w.torqueScale = 0.89; }},
      {"torque 11 % high", [](sim::World& w) { w.torqueScale = 1.11; }},
      {"CAN 2 ms late each way", [](sim::World& w) { w.busDelay = 2; }},
      {"feedback only every 10 ms", [](sim::World& w) { w.feedbackEvery = 10; }},
      {"position range 12.5 rad", [](sim::World& w) { w.positionScale = 12.5 / 12.56; }},
      {"soft teeth 100 N m/rad", [](sim::World& w) { w.toothStiffness /= 3; }},
      {"springs 20 % stronger", [](sim::World& w) { w.springScale = 1.2; }},
  };
  for (int link = 0; link < 2; link++)
    for (const Change& c : changes) {
      sim::World w = link ? sim::linkWorld() : sim::World{};
      c.apply(w);
      snprintf(name, sizeof name, "%s,%s", link ? "link" : "rail", c.name);
      row(name, grasp(w, base, 50.0f, 20.0f));
    }
  if (trace) fclose(trace);
  return 0;
}
