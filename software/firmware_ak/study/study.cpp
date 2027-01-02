// Simulated grasps with the real controller code: the gains, the first touch, the stroke and holding for hours. Prints CSV blocks, study.py
// builds, runs and draws.   study.exe NAME = only the block with this name.   study.exe peak trace.csv = with the curves for the picture
#include <cstdio>
#include <cstring>
#include <string>

#include "plant.h"

namespace {

struct Hand { const char* name; sim::World (*world)(); };
const Hand HANDS[] = {{"rail", [] { return sim::World{}; }}, {"link", sim::linkWorld}, {"iris", sim::irisWorld}};
constexpr double RPM = 30 / M_PI;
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
  p.c().home();                                 // measures friction and springs
  p.run(22000);
  if (p.c().state() != grip::State::READY) {
    fprintf(stderr, "homing failed: detail %s\n", std::to_string(static_cast<int>(p.c().detail())).c_str());
    r.falseStop = true;
    return r;
  }
  p.c().goTo({130.0f, 50.0f, 60.0f, -1.0f, true});
  p.run(2500);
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
  const double mass = w.gripper->inertia / (2.0 * w.gripper->gearing.pairs() * arm * arm) + w.gripper->fingerMass;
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

// A hand that was homed before, activated and standing at this opening.
void stand(sim::Plant& p, double open) {
  p.calibrate();
  p.run(50);
  p.c().activate();
  for (int i = 0; i < 20000 && p.c().state() != grip::State::READY; i++) p.step();
  p.c().goTo({static_cast<float>(std::min(open, p.real.full())), 50.0f, 60.0f, -1.0f, true});
  p.run(50);
  for (int i = 0; i < 9000 && p.c().motion() == grip::Motion::MOVING; i++) p.step();
  p.run(500);
}

// Peak of the first touch divided by the speed that was asked for, 10 N asked. This is peakPerSpeed: with it the controller chooses the
// speed that is gentle enough for a force. Only hits harder than the 10 N that were asked count.
double hardest(const sim::World& world, double& at, float& fast) {
  double most = 0;
  grip::Tuning t;
  t.peakPerSpeed = 1e-4f;
  t.supply.brakeWatts = 1000.0f;
  for (double wide : {5.0, 20.0, 40.0, 60.0, 100.0, static_cast<double>(world.gripper->gearing.maxOpening()) - 10})
    for (float speed : {25.0f, 50.0f, 100.0f})
      for (int i = 0; i < 12; i++) {
        sim::World w = world;
        w.part = -1;
        sim::Plant p(w, t, 30);
        stand(p, wide + 45);
        p.w.part = wide + 0.043 * i;
        p.peakForce = 0;
        p.c().goTo({0.0f, speed, 10.0f, -1.0f, true});
        for (int ms = 0, touched = 0; ms < 8000 && touched < 300; ms++) { p.step(); touched += p.peakForce > 0; }
        if (p.peakForce > 11 && p.peakForce / static_cast<double>(speed) > most) { most = p.peakForce / static_cast<double>(speed); at = wide; fast = speed; }
      }
  return most;
}

// One full stroke each way at full speed: how fast a finger and the motor are at some openings, and the current from the 24 V.
void stroke(const Hand& h) {
  sim::Plant p(h.world(), grip::Tuning{}, 30);
  const double shut = p.g().meetAt, full = p.real.full(), places[] = {shut + 2, 10, 40, 80, 120, full - 7, full - 2};
  stand(p, 0);
  for (bool opens : {true, false}) {
    p.peakAmps = 0;
    p.c().goTo({opens ? static_cast<float>(full) : 0.0f, 125.0f, 30.0f, opens ? -1.0f : 0.0f, true});
    double before = p.opening(), most = 0, motor = 0, at = 0;
    std::string there;
    int ms = 0;
    char text[60];
    for (; ms < 9000 && p.c().motion() == grip::Motion::MOVING; ms++) {
      p.step();
      const double now = p.opening(), v = std::fabs(p.fingerSpeed()), rpm = std::fabs(p.rotorSpeed()) * RPM;
      for (double x : places)
        if ((before < x) != (now < x)) { snprintf(text, sizeof text, "; %.0f mm: %.0f mm/s and %.0f rpm", x, v, rpm); there += text; }
      if (v > most) { most = v; motor = rpm; at = now; }
      before = now;
    }
    printf("%s,%s,%.2f,%.2f,%.0f mm/s at %.0f mm with %.0f rpm%s\n", h.name, opens ? "opens" : "closes", ms / 1000.0, p.peakAmps, most, at, motor, there.c_str());
    p.run(500);
  }
}

// A part held for hours. The heat model of the firmware and of the CAD: the plastic at the motor gets 35 degrees warmer than the room with the
// torque that may stay for ever, and the warmth goes with torque x torque.
void hold(const Hand& h, double wide, float force) {
  const auto start = [&](sim::Plant& p) {
    stand(p, wide < 0 ? -wide : wide + 20);
    p.w.part = wide;
    if (wide >= 0) p.c().goTo({0.0f, 50.0f, force, -1.0f, true});
    p.run(3000);
  };
  sim::World w = h.world();
  sim::Plant first(w, grip::Tuning{}, 30);
  start(first);
  first.ampSeconds = 0;
  first.run(1000);
  grip::Gripper quick = *w.gripper;
  quick.heatTime /= 50;                         // the clock of the heat runs 50 times faster
  w.gripper = &quick;
  sim::Plant p(w, grip::Tuning{}, 30);
  start(p);
  int warned = -1;
  for (int minute = 3; minute < 180; minute++) {
    if (warned < 0 && p.c().warm()) warned = minute;
    p.run(60000 / 50);
  }
  const double torque = std::fabs(p.torque), share = torque / static_cast<double>(p.g().heatForEver);
  printf("%s,%s,%.0f,%.0f,%.1f,%.2f,%.1f,%.2f,%.0f,%.0f,%s\n", h.name, wide < 0 ? "stands open" : "holds", std::fabs(wide), static_cast<double>(wide < 0 ? 0 : force), first.padForce, first.ampSeconds, p.padForce, torque,
         static_cast<double>(p.c().heatUsed()) * 100, 25 + 35 * share * share, warned < 0 ? "never" : warned < 4 ? "3 min or less" : (std::to_string(warned) + " min").c_str());
}

}  // namespace

int main(int argc, char** argv) {
  const grip::Tuning base;
  char name[200];
  const auto wanted = [&](const char* block) { return argc < 2 || std::strcmp(argv[1], block) == 0; };
  FILE* trace = argc > 2 ? fopen(argv[2], "w") : nullptr;
  if (trace) fprintf(trace, "speed,ms,force,finger,opening,torque\n");
  const char* head = "speed,peak,seen_ms,force,ripple,settle_ms,found,false_stop";

  if (wanted("peak")) {
    printf("#peak\ngripper,goal,wanted,passive,%s\n", head);
    for (const Hand& h : HANDS)
      for (float force : {10.0f, 20.0f, 30.0f, 70.0f})
        for (float speed : {25.0f, 50.0f, 100.0f}) {
          const sim::World w = h.world();
          snprintf(name, sizeof name, "%s,%g,%g,%.1f", h.name, static_cast<double>(force), static_cast<double>(speed), passive(w, static_cast<double>(speed)));
          row(name, worst(w, base, speed, force, &h == HANDS && force == 10.0f ? trace : nullptr));
        }
  }

  if (wanted("peakPerSpeed")) {
    printf("#peakPerSpeed\ngripper,fingers N/mm,hardest hit in N for one mm/s,part,speed\n");
    for (const Hand& h : HANDS)
      for (double stiff : {20.0, 40.0, 50.0, 65.0, 90.0, 130.0}) {
        sim::World w = h.world();
        if ((w.gripper == &grip::IRIS) != (stiff > 30)) continue;     // nobody has measured the fingers of OLGA Iris
        w.fingerStiffness = stiff;
        double at = 0;
        float fast = 0;
        const double most = hardest(w, at, fast);
        printf("%s,%.0f,%.2f,%.0f,%.0f\n", h.name, stiff, most, at, static_cast<double>(fast));
      }
  }

  if (wanted("stroke")) {
    printf("#stroke\ngripper,way,s,peak A,fastest finger and on the way\n");
    for (const Hand& h : HANDS) stroke(h);
  }

  if (wanted("hours")) {
    printf("#hours\ngripper,what,mm,asked N,force N,A from 24 V,force after 3 h,motor N m,heat used %%,warmest plastic C,warning\n");
    for (const Hand& h : HANDS) {
      for (double open : {12.0, 90.0, 150.0}) if (open <= static_cast<double>(h.world().gripper->gearing.maxOpening())) hold(h, -open, 0);
      for (double wide : {5.0, 40.0, 60.0, 130.0})
        for (float force : {20.0f, 25.0f, 50.0f, 60.0f, 100.0f}) hold(h, wide, force);
    }
  }

  if (wanted("gains")) printf("#gains\ngripper,bandwidth,observer,press,%s\n", head);
  for (const Hand& h : HANDS)
    for (float bandwidth : {60.0f, 100.0f, 150.0f, 200.0f})
      for (float observer : {120.0f, 250.0f, 400.0f})
        for (float press : {0.7f, 1.3f, 2.0f}) {
          if (!wanted("gains")) continue;
          grip::Tuning t = base;
          t.bandwidth = bandwidth;
          t.observer = observer;
          t.pressDamping = press;
          snprintf(name, sizeof name, "%s,%g,%g,%g", h.name, static_cast<double>(bandwidth), static_cast<double>(observer), static_cast<double>(press));
          row(name, grasp(h.world(), t, 100.0f, 10.0f));
        }

  if (wanted("robust")) printf("#robust\ngripper,change,%s\n", head);
  struct Change { const char* name; void (*apply)(sim::World&); };
  const Change changes[] = {
      {"as assumed", [](sim::World&) {}},
      {"friction x 0.5", [](sim::World& w) { w.rotorFriction *= 0.5; w.jawDrag *= 0.5; }},
      {"friction x 1.5", [](sim::World& w) { w.rotorFriction *= 1.5; w.jawDrag *= 1.5; }},
      {"friction x 2", [](sim::World& w) { w.rotorFriction *= 2; w.jawDrag *= 2; }},
      {"no play", [](sim::World& w) { w.play = 0; }},
      {"play x 2", [](sim::World& w) { w.play *= 2; }},
      {"angle from the rotor side", [](sim::World& w) { w.outputEncoder = false; }},
      {"fingers half as stiff", [](sim::World& w) { w.fingerStiffness /= 2; }},
      {"fingers 5 x stiffer", [](sim::World& w) { w.fingerStiffness *= 5; }},
      {"torque 11 % low", [](sim::World& w) { w.torqueScale = 0.89; }},
      {"torque 11 % high", [](sim::World& w) { w.torqueScale = 1.11; }},
      {"CAN 2 ms late each way", [](sim::World& w) { w.busDelay = 2; }},
      {"feedback only every 10 ms", [](sim::World& w) { w.feedbackEvery = 10; }},
      {"position range 12.5 rad", [](sim::World& w) { w.positionScale = 12.5 / 12.56; }},
      {"soft teeth 100 N m/rad", [](sim::World& w) { w.toothStiffness /= 3; }},
      {"springs 20 % stronger", [](sim::World& w) { w.springScale = 1.2; }},
  };
  for (const Hand& h : HANDS)
    for (const Change& c : changes) {
      if (!wanted("robust")) continue;
      sim::World w = h.world();
      c.apply(w);
      snprintf(name, sizeof name, "%s,%s", h.name, c.name);
      row(name, grasp(w, base, 50.0f, 20.0f));
    }
  if (trace) fclose(trace);
  return 0;
}
