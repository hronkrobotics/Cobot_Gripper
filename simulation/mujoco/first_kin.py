"""Movement and forces of the first gripper design (NEMA 17, screw, rack, parallel links) from mechanical/design/params.py.
SI units here, millimetres in params.py. The two OLGA grippers do not use this file."""
import math
import sys

from common import MM, RAD, REPO

sys.path.insert(0, str(REPO / 'mechanical' / 'design'))
import params as P                                  # noqa: E402  the single source of the gripper geometry
import gears                                        # noqa: E402, F401

TRAVEL = P.TRAVEL * MM
STROKE = P.STROKE * MM


def theta_of_rack(s):
    """link angle (rad from +Z) from the rack lift s (m above closed)"""
    return P.TH_C * RAD + s / (P.RP * MM)


def opening_of_rack(s):
    """pad to pad distance (m) from the rack lift"""
    return P.opening(theta_of_rack(s) / RAD) * MM


def rack_of_opening(w):
    """rack lift (m) for a pad to pad distance (m)"""
    return P.rack_z(P.theta(min(max(w / MM, 0.0), P.STROKE))) * MM


def tip_z(w):
    """height of the fingertips above the flange (m) at opening w (m)"""
    return (P.seat_z(P.theta(min(max(w / MM, 0.0), P.STROKE))) + P.FINGER_L) * MM


def pad_force_spec(Fs, w):
    """pad force (N) from screw thrust Fs (N) at opening w (m), the equation in DESIGN_SPEC.md"""
    th = P.theta(w / MM) * RAD
    return 0.9 * Fs * P.RP / (2 * P.R * math.cos(th))


# ---- Tr8x2 screw ----------------------------------------------------------------------------
def screw_factors(mu):
    """(lead angle tan, torque arm raising, torque arm lowering) with torque = arm (m) x thrust (N)"""
    d2, lead = P.SCREW['d2'] * MM, P.SCREW['lead'] * MM
    lam = math.atan(lead / (math.pi * d2))
    rho = math.atan(mu / math.cos(15 * RAD))
    return math.tan(lam), d2 / 2 * math.tan(rho + lam), d2 / 2 * math.tan(rho - lam)


def torque_of_thrust(Fs, mu):
    """motor torque (N m) needed to build thrust Fs (N), collar and bearing friction left out"""
    return Fs * screw_factors(mu)[1]


def thrust_of_torque(T, mu):
    return T / screw_factors(mu)[1]
