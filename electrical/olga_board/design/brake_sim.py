"""Brake study: what happens when the robot power goes away with the jaws open and strong closing springs.

Calculated, not measured. python brake_sim.py prints the tables of README.md.
Motor numbers: CubeMars AK45-10 V3.0 KV75 page (Km, resistance, rotor inertia, 10:1). Spring numbers: 25 N per jaw closed and 60 N per jaw
open, a little above the strongest choice of mechanical/design/drive_study/hold.md (58 N), 70 mm travel, 12 mm pinion radius.
The motor is treated as one DC motor at the output shaft. Its driver is treated as six diodes (1.4 V in series). That the driver really
feeds its own supply plug like this when it is dead is an assumption that somebody has to test.
"""
import math

KM, RM, R_PINION, FRIC = 0.858, 2.2, 0.012, 0.10
KT = KM * math.sqrt(RM)                     # N m per A at the output, one resistance RM
J = 157.33e-7 * 100 + 0.5 * R_PINION ** 2   # rotor through 10:1, plus two jaws of 0.5 kg
STROKE, F0, F1 = 0.070, 25.0, 35.0          # m, N closed, N more when open
DIODES = 1.4
K_FET = 3.0                                 # A/V^2, soft start of a P-MOSFET above its threshold (cautious)


def fet(v_over, vds, rl):
    """Current through MOSFET + R11 for a gate drive v_over above threshold and a supply vds."""
    if v_over <= 0:
        return 0.0
    sat = K_FET * v_over ** 2
    return min(sat, vds / (rl + 0.1))


def power_cut(kind, rl=3.3, vth=2.2, clamp=30.0, dt=2e-5, v_robot=0.0, port=0.0):
    """Motor driver dead, jaws fully open, springs pull. v_robot = 0: robot power gone. v_robot = 24: robot power still on, so Q1 waits for 24 V and more.
    port = capacitor in the robot behind a plug that stays in: v_robot then falls through R1 + R2 only. Returns closing time, end speed per jaw, peak current, peak supply voltage, joules in switch and in R11."""
    x, w, t, ip, vp, es, er = STROKE, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    while x > 0 and t < 5:
        torque = 2 * (F0 + F1 * x / STROKE) * R_PINION - FRIC
        e = KT * w - DIODES
        lo, hi = 0.0, 25.0
        for _ in range(28):
            i = (lo + hi) / 2
            v = e - i * RM
            if v <= 0:
                cap = 0.0
            elif kind == "mosfet":
                cap = fet(min(v - v_robot, 15) - vth, v, rl) + max(0, (v - clamp) / 0.6)
            elif kind == "relay":
                cap = v / rl
            elif kind == "clamp":
                cap = max(0, (v - clamp) / 0.6)
            else:
                cap = 0.0
            lo, hi = (i, hi) if i < cap else (lo, i)
        v = max(e - i * RM, 0)
        w += (torque - KT * i) / J * dt
        x -= w * R_PINION * dt
        t += dt
        v_robot *= 1 - dt / (5170 * port) if port else 1
        ip, vp = max(ip, i), max(vp, v)
        er += i * i * rl * dt if kind in ("mosfet", "relay") else 0
        es += (i * v - i * i * rl) * dt if kind == "mosfet" else 0
    return t, w * R_PINION * 1000, ip, vp, es, er


def first_pulse(rl=1.0, cap=320e-6, v=23.6):
    """The moment the robot cable is pulled: Q1 opens fully and the capacitors on the 24 V copper empty through R11.
    cap = C1 100 uF + 220 uF for the motor (a guess, not published). Returns peak current, peak watts in R11, time constant, joules in R11."""
    r = rl + 0.1                            # with Q1 fully on
    return v / r, (v / r) ** 2 * rl, r * cap, 0.5 * cap * v * v * rl / r


def fast_close(kind, t_close, rl=3.3, vth=2.2, v0=24.0, cap=100e-6, clamp=30.0, dt=5e-6):
    """Robot power on, firmware closes along a smooth curve with the springs pulling. The motor pushes energy into the 24 V copper.
    Returns peak voltage, peak current, joules in Q1, in R11, in the clamp."""
    t, v, vp, ip, eq, er, ez = 0.0, v0 - 0.4, 0.0, 0.0, 0.0, 0.0, 0.0
    while t < t_close:
        s = t / t_close
        x = STROKE * (1 - s * s * (3 - 2 * s))
        vel = STROKE * 6 * s * (1 - s) / t_close
        acc = STROKE * 6 * (1 - 2 * s) / t_close ** 2
        w, a = vel / R_PINION, acc / R_PINION
        torque = 2 * (F0 + F1 * x / STROKE) * R_PINION - FRIC - J * a       # what the motor has to hold back
        p = torque * w * 0.9 - (torque / KM) ** 2 - 1.5                     # 10 % gear loss, copper loss, 1.5 W for the motor's own electronics
        i = fet(v - v0 - vth, v, rl) if kind == "mosfet" else 0.0
        iz = max(0, (v - clamp) / 0.6) if clamp else 0.0
        v = math.sqrt(max(v * v + 2 * (p - (i + iz) * v) * dt / cap, (v0 - 0.4) ** 2))
        eq += (i * v - i * i * rl) * dt
        er += i * i * rl * dt
        ez += iz * v * dt
        vp, ip = max(vp, v), max(ip, i)
        t += dt
    return vp, ip, eq, er, ez


if __name__ == "__main__":
    print("Power cut from fully open, springs of %.0f N open and %.0f N closed per jaw" % (F0 + F1, F0))
    print("%-44s %7s %9s %7s %7s %8s %8s" % ("", "time s", "end mm/s", "peak A", "peak V", "switch J", "R11 J"))
    for name, a in (("nothing", ("none",)), ("clamp diode only (30 V)", ("clamp",)),
                    ("MOSFET, 1 ohm, threshold 1.2 V", ("mosfet", 1.0, 1.2)), ("MOSFET, 1 ohm, threshold 2.2 V", ("mosfet", 1.0, 2.2)), ("MOSFET, 1 ohm, threshold 4.0 V", ("mosfet", 1.0, 4.0)),
                    ("relay contact, 3.3 ohm", ("relay", 3.3))):
        print("%-44s %7.2f %9.0f %7.2f %7.1f %8.2f %8.2f" % ((name,) + power_cut(*a)))
    print("\nSame springs, but the robot power stays on and only the motor driver is dead: the brake does NOT stop this")
    for name, a in (("MOSFET, 1 ohm, threshold 2.2 V", ("mosfet", 1.0, 2.2, 30.0, 2e-5, 24.0)), ("MOSFET, 1 ohm, threshold 4.0 V", ("mosfet", 1.0, 4.0, 30.0, 2e-5, 24.0))):
        print("%-44s %7.2f %9.0f %7.2f %7.1f %8.2f %8.2f" % ((name,) + power_cut(*a)))
    print("\nSame springs, the plug stays in and the robot switches off. Its capacitor holds the voltage in front of D1. The motor lets go at 10 V (guess)")
    for c in (10e-6, 100e-6, 1000e-6):
        print("%-44s %7.2f %9.0f %7.2f %7.1f %8.2f %8.2f" % (("%.0f uF in the robot" % (c * 1e6),) + power_cut("mosfet", 1.0, 2.2, 30.0, 2e-5, 10.0, c)))
    print("\nFirst current pulse when the robot cable is pulled")
    for name, c in (("C1 alone, 100 uF", 100e-6), ("C1 and 220 uF in the motor (guess)", 320e-6)):
        print("%-44s peak %.0f A, %.0f W in R11, time constant %.2f ms, %.0f mJ" % ((name,) + tuple(q * k for q, k in zip(first_pulse(cap=c), (1, 1, 1e3, 1e3)))))
    print("\nFast close with robot power on, 24.0 V")
    print("%-44s %7s %7s %7s %7s %7s" % ("", "peak V", "peak A", "Q1 J", "R11 J", "clamp J"))
    for tc in (0.4, 0.62, 1.0, 1.35):
        for name, kind, rl in (("MOSFET, 1 ohm", "mosfet", 1.0), ("relay (open while powered), clamp only", "none", 0)):
            print("%-44s %7.1f %7.2f %7.2f %7.2f %7.2f" % (("%.2f s, %s" % (tc, name),) + fast_close(kind, tc, rl)))
