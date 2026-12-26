// A hand without fingers closes on nothing: how hard does OLGA Rail hit its closed rubber stops? The real controller code moves the simulated
// gripper of software/firmware_ak/test/plant.h. Prints CSV. "python experiments.py stop" builds and runs it. Nothing was measured.
#include <algorithm>
#include <cstdio>

#include "plant.h"

int main() {
  printf("rubber_Nm_per_rad,teeth_Nm_per_rad,play_arcmin,speed_mm_s,asked_N,arrives_mm_s,peak_N,later_N,still_pressing\n");
  // Rubber: 2.0 mm of TPU has about 260 N m/rad when it is just touched, 400 when pressed by a third. Not measured, so 600 too
  for (double rubber : {260.0, 400.0, 600.0}) for (double teeth : {300.0, 3000.0}) for (double play : {0.0, 18.0})
    for (float speed : {20.0f, 125.0f}) for (float force : {20.0f, 100.0f}) {
      sim::World w;
      w.stopStiffness = rubber;
      w.toothStiffness = teeth;
      w.play = play / 60 * M_PI / 180;
      w.padsMeet = -30;                                                 // no fingers
      sim::Plant p(w, grip::Tuning{}, 60);
      grip::Calibration k;                                              // homed with fingers, then somebody took them off
      k.valid = true;
      k.zero = 0.7f;
      k.friction = p.g().friction;
      p.c().load(k);
      p.run(50);
      p.c().activate();
      p.run(1000);
      if (p.c().state() != grip::State::READY) { fprintf(stderr, "not ready\n"); return 1; }
      p.c().goTo({100.0f, 60.0f, 60.0f, -1.0f, true});                  // until now the springs held it closed
      p.run(3000);
      if (p.opening() < 95) { fprintf(stderr, "did not open: %.1f mm\n", p.opening()); return 1; }
      p.c().goTo({0.0f, speed, force, -1.0f, true});
      double arrives = 0, peak = 0, later = 0, before = p.angle();
      for (int i = 0; i < 6000; i++) {
        const double v = p.fingerSpeed();
        p.step();
        const double deep = p.real.m.stopClosed - p.angle(), in = (before - p.angle()) * 1000;
        before = p.angle();
        const double N = deep > 0 ? std::max(0.0, rubber * deep + 0.1 * in) / (2 * p.real.at(p.angle()).slope / 2000) : 0.0;       // one jaw
        if (N > 0 && arrives == 0) arrives = -v;
        peak = std::max(peak, N);
        if (i >= 5000) later = std::max(later, N);
      }
      printf("%.0f,%.0f,%.0f,%.0f,%.0f,%.1f,%.1f,%.1f,%d\n", rubber, teeth, play, speed, force, arrives, peak, later, p.c().motion() != grip::Motion::STANDING);
    }
}
