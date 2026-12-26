"""Shared maths for the drive study, so that every drive is calculated the same way. Units: mm, N, N m, W, A, degrees.

Everything here is a calculation. Nothing was measured on a real gripper.
Run: python common.py   prints a sanity check of every function. Needs numpy (and params.py, backlash.py one folder up).
"""
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import params as p          # noqa: E402  present linkage geometry
import backlash as bl       # noqa: E402  fingertip gain of every joint of the linkage

# ---- the job, the same for every concept ---------------------------------
STROKE = 140.0              # pad to pad
TRAVEL_JAW = STROKE / 2     # travel of each finger
F_REF = 50.0                # pad force used to compare power and deflection
H_TIP_RAIL = 85.0           # fingertip above the rail ball centres on a linear rail gripper (62 mm finger, jaw, half block)
H_TIP_PIN = bl.TIP          # fingertip above the link tip pins on the linkage (81 mm)
SUPPLY_V = 24.0
PORT_AVG_A = 0.6            # lowest average limit of the robots we support (UR3e, UR CB3)
PORT_PEAK_A = 2.0           # UR e-Series, 1 s, 10 % duty. The CR3 limit is not published
R_LINK = p.R                # 84 mm
G = 9.81
rad, deg = math.radians, math.degrees


# ---- free play at one fingertip ------------------------------------------
def wobble(parts, n=200000, seed=1):
    """parts = [(name, low, typical, high, gain)], play in mm (full movement side to side) and its gain at the fingertip.
    Returns the 5, 50 and 95 % points of the sum (triangular spread) and the typical share of each part."""
    g = np.random.default_rng(seed)
    t = np.zeros(n)
    for _, lo, ty, hi, k in parts:
        t += abs(k) * (g.triangular(lo, ty, hi, n) if hi > lo else np.full(n, float(ty)))
    a, b, c = np.percentile(t, (5, 50, 95))
    return dict(p5=round(float(a), 3), p50=round(float(b), 3), p95=round(float(c), 3),
                typical={nm: round(abs(k) * ty, 3) for nm, _, ty, _, k in parts})


def pitch_gain(h=H_TIP_RAIL, span=1.0):
    """fingertip mm (full movement side to side) per mm of total clearance of a guide with two bearing points `span` apart
    along the travel, tip h above the guide. One rail block: span = steel length L1. Two blocks: span = centre distance."""
    return 2 * h / span


def link_gain(th, r_drive):
    """linkage: fingertip mm per mm of play at the drive radius r_drive of the driver link"""
    return bl.gains(th)['drive'] * p.RP / r_drive


def link_pivot_gain(th):
    """linkage: summed fingertip mm per mm of radial play, when all four pivots of one finger have the same play"""
    g = bl.gains(th)
    return sum(g[k] for k in ('eA', 'eB', 'eC', 'eD'))


ANG = dict(closed=p.TH_C, half=p.theta(70.0), open=p.TH_O)


# ---- actuators -----------------------------------------------------------
AK45 = dict(rated=2.5, peak=7.0, rated_rpm=120.0, noload_rpm=150.0, km=0.0858, kt=0.127, ratio=10.0, backlash_arcmin=18.0,
            backdrive=0.1, J_rotor=157.33e-7, mass=262.0, D=53.0, L=45.2, price=155.90, standby_w=1.5)     # maker page; standby is assumed


HOT, DRV = 1.236, 0.95      # copper at 80 C, efficiency of the motor driver


def ak45_hold(T, eff_gear=0.9, standby=AK45['standby_w']):
    """supply power and current to hold T N m still at the output. eff_gear < 1 means the motor carries more than T / 10"""
    tm = T / AK45['ratio'] / eff_gear
    cu = (tm / AK45['km']) ** 2 * HOT
    w = cu / DRV + standby
    return dict(copper_w=round(cu, 2), watt=round(w, 2), amp=round(w / SUPPLY_V, 3))


def ak45_torque_at_port(amp=PORT_AVG_A, eff_gear=0.9):
    """largest torque that can be held for ever inside a supply current limit, also capped at the rated torque"""
    w = max(amp * SUPPLY_V - AK45['standby_w'], 0) * DRV / HOT
    return min(AK45['rated'], math.sqrt(w) * AK45['km'] * AK45['ratio'] * eff_gear)


def ak45_speed(T):
    """output rpm at torque T, straight line between the no-load and the rated point of the maker"""
    return max(0.0, AK45['noload_rpm'] - (AK45['noload_rpm'] - AK45['rated_rpm']) * T / AK45['rated'])


STEPPER = dict(cons=0.25, good=0.35, rpm_max=600.0, J_rotor=68e-7, mass=280.0, hold_w=6.0)
# cons: what a StepStick at about 1.2 A gives below 300 rpm; good: closed-loop driver at 1.7 to 2 A. hold_w: both coils at 1.2 A and 2 ohm


# ---- screws --------------------------------------------------------------
def screw(T, lead, d2=7.0, mu=0.15, half_angle=15.0, eff=None):
    """thrust of a lead screw at torque T, or of a ball screw when eff is given. Returns thrust N, efficiency, holds without power"""
    if eff is None:
        lam = math.atan(lead / math.pi / d2)
        m = mu / math.cos(rad(half_angle))
        eff = math.tan(lam) * (1 - m * math.tan(lam)) / (math.tan(lam) + m)
        lock = m > math.tan(lam)
    else:
        lock = False
    return dict(thrust=2 * math.pi * T * 1000 * eff / lead, eff=round(eff, 3), self_locking=lock)


def worm(T_motor, ratio, eff=0.40):
    """wheel torque of a single-start worm stage (lead angle about 3.6 deg, holds without power, about 40 % efficient)"""
    return T_motor * ratio * eff


# ---- rail blocks, HIWIN GW-11-5-EN 2023 (the lower stiffness of the two catalogues) ----
# size mm (H height over rail base, W, L), L1 steel length, k N/mm for Z0 and Z1, static moments N m, mass g, rail g/mm
BLOCK = {
    'MGN7C':  dict(H=8, W=17, L=22.5, L1=13.5, k=(26e3, 40e3), C0=1245, M=2.8, m=10, rail=0.22),
    'MGN9C':  dict(H=10, W=20, L=28.9, L1=18.9, k=(37e3, 48e3), C0=2550, M=7.4, m=20, rail=0.38),
    'MGN9H':  dict(H=10, W=20, L=39.9, L1=29.9, k=(56e3, 73e3), C0=4020, M=18.6, m=30, rail=0.38),
    'MGN12C': dict(H=13, W=27, L=34.7, L1=21.7, k=(44e3, 56e3), C0=3920, M=13.7, m=30, rail=0.65),
    'MGN12H': dict(H=13, W=27, L=45.4, L1=32.4, k=(63e3, 81e3), C0=5880, M=36.3, m=50, rail=0.65),
}   # MGN7C stiffness is scaled down from the other catalogue


def block_tip(F, name, n=1, s=0.0, h=H_TIP_RAIL, z1=False):
    """springy movement of the fingertip from the guide alone. n = 1 block, or n = 2 blocks whose centres sit s mm apart
    ALONG THE TRAVEL. Two rails stacked along the finger direction do not form a couple (a block slides freely along X, so it
    can only push sideways): for blocks at the same X use n = 2 with s = 0."""
    b = BLOCK[name]
    k = b['k'][1 if z1 else 0]
    kt = n * k * b['L1'] ** 2 / 12 + (k * s ** 2 / 2 if n == 2 else 0)     # couple from the spacing along the travel
    return F * h ** 2 / kt + F / (n * k)


def move_time(dist, v, a):
    """time for a move of dist mm with top speed v mm/s and acceleration a mm/s2, start and end at rest"""
    return dist / v + v / a if dist > v * v / a else 2 * math.sqrt(dist / a)


# ---- pad force -----------------------------------------------------------
def rack_force(T, r, eff=0.95):
    """one pinion of pitch radius r drives two opposed racks or belt runs: force per jaw"""
    return T * 1000 * eff / (2 * r)


def link_force(T_driver, th, eff=0.95):
    """T_driver = torque on ONE driver link in N m"""
    return T_driver * 1000 * eff / (p.R * math.cos(rad(th)))


def twin_screw_force(T, lead, **k):
    """left/right-hand screw that moves both jaws: every jaw gets the thrust of half the torque"""
    return screw(T / 2, lead, **k)['thrust']


# ---- moving mass felt at one jaw when both hit an object --------------------
def reflected_mass(J_rotor, rad_per_mm):
    """kg at one jaw (half of the total) for a rotor of J kg m2 that turns rad_per_mm for each mm of jaw travel"""
    return J_rotor * (rad_per_mm * 1000) ** 2 / 2


# ---- bending -------------------------------------------------------------
E_AL, E_ST, E_PETCF = 69000.0, 205000.0, 3500.0


def frame_tip(F, EI, h=H_TIP_RAIL, span=70.0):
    """fingertip movement of one jaw when the body bends between the two jaws, span = distance between the jaws (half open)"""
    return F * h / EI * span / 2 * h


def box_I(b, h, t=0.0):
    """second moment of a b x h section, hollow with wall t when t > 0; bending about the axis along b"""
    i = b * h ** 3 / 12
    return i if t <= 0 else i - (b - 2 * t) * (h - 2 * t) ** 3 / 12


def cantilever(F, L, E, I):
    return F * L ** 3 / (3 * E * I)


# ---- holding a part ------------------------------------------------------
def carry_kg(F_pad, mu=0.4, acc=0.0, safety=1.0):
    """mass two pads can carry by friction at pad force F_pad"""
    return 2 * mu * F_pad / (safety * (G + acc))


if __name__ == '__main__':
    print('linkage gain at the drive (r 26):', {k: round(link_gain(t, 26.0), 2) for k, t in ANG.items()})
    print('linkage gain at the drive (r 42):', {k: round(link_gain(t, 42.0), 2) for k, t in ANG.items()})
    print('linkage pivots, summed gain     :', {k: round(link_pivot_gain(t), 2) for k, t in ANG.items()})
    for T in (0.5, 1.0, 1.5, 2.0, 2.5, 7.0):
        print(f'AK45-10 holding {T} N m:', ak45_hold(T), 'rpm', round(ak45_speed(T)))
    print('AK45-10 torque for ever at 0.6 A:', round(ak45_torque_at_port(), 2), 'N m')
    for r in (10, 11, 12, 12.5):
        print(f'AK45-10, pinion r {r}: pad force rated {rack_force(2.5, r):.0f} N, peak {rack_force(7, r):.0f} N, turn for 70 mm {deg(70 / r):.0f} deg,',
              f'gearbox play at the jaw {rad(18 / 60) * r:.3f} mm, moving mass per jaw {reflected_mass(AK45["J_rotor"], 10 / r):.1f} kg, back-drive {0.1 * 1000 / 2 / r:.1f} N')
    for lead in (2, 4, 8):
        q = screw(0.25, lead)
        print(f'Tr8x{lead} at 0.25 N m: thrust {q["thrust"]:.0f} N, eff {q["eff"]}, holds {q["self_locking"]}; twin screw per jaw {twin_screw_force(0.25, lead):.0f} N,',
              f'turns per stroke {70 / lead:.1f}, moving mass per jaw {reflected_mass(STEPPER["J_rotor"], 2 * math.pi / lead):.0f} kg')
    print('ball screw lead 2 at 0.25 N m:', screw(0.25, 2, eff=0.85))
    print('frame bend at 100 N: 60 x 8 aluminium plate', round(frame_tip(100, E_AL * box_I(60, 8)), 3), 'mm; printed box 66 x 60, wall 4', round(frame_tip(100, E_PETCF * box_I(66, 60, 4)), 3), 'mm')
    for nm, n, sp in (('MGN9H', 1, 0), ('MGN12H', 1, 0), ('MGN9C', 2, 40)):
        span = sp or BLOCK[nm]['L1']
        print(f'{n} x {nm}: tip play at 2 / 8 um clearance {pitch_gain(span=span) * 0.002:.3f} / {pitch_gain(span=span) * 0.008:.3f} mm, tip bend at 50 N {block_tip(50, nm, n, sp):.3f} mm (Z0)')
    print('worm 20:1 at 0.25 N m:', worm(0.25, 20), 'N m; 70 mm at 150 mm/s, 1500 mm/s2:', round(move_time(70, 150, 1500), 2), 's')
    print('wobble example:', wobble([('mesh', 0.04, 0.08, 0.15, 1), ('gearbox', 0.02, 0.05, 0.055, 1)]))
    print('carry at 50 N, mu 0.4, 5 m/s2, safety 2:', round(carry_kg(50, 0.4, 5, 2), 2), 'kg')
