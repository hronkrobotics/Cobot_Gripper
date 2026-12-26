"""Which guide for the jaws: small rails or round rods? Prints the table of ../guides.md. All calculated, nothing measured.

Run: python docs/studies/scripts/guides_checked.py

Load: F at the fingertip along the travel, lever H from the drive line to the tip. The guide sees the pure moment M = F x H per jaw.
Counted: stiffness from the EU catalogue; play of a pair over the outermost balls; the bending of the base plate under the rails, as the rods have
their own bending; rods with free and with fixed ends; crash and side load.
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, '../../../mechanical/design')             # common.py and arms.py, the shared formulas of the studies
sys.path[:0] = [HERE, os.path.join(DESIGN, 'drive_study'), os.path.join(DESIGN, 'arm_study')]
from common import BLOCK, H_TIP_RAIL as H, TRAVEL_JAW, E_AL, box_I

E = 205000.0
B = dict(BLOCK)
B['MGN7C'] = dict(B['MGN7C'], k=(26e3, 33e3))
B['MGN7H'] = dict(H=8, W=17, L=30.8, L1=21.8, k=(39e3, 51e3), C0=1960, M=4.8, m=20, rail=0.22)
ROLL = dict(MGN7C=4.7, MGN7H=7.6, MGN9C=11.8, MGN9H=19.6, MGN12C=25.5, MGN12H=38.2)      # M0X, N m, HIWIN
CL = (0.002, 0.008, 0.015)       # total clearance, mm: asked for Z0 / unmarked typical / unmarked bad
F_FLAT, F_EDGE = E_AL * box_I(60, 8), E_AL * box_I(6, 40)     # 8 mm plate lying flat; 6 mm web standing on edge
R = []


def plate(F, EI, D):
    """tip movement of ONE jaw: moment F x H is constant between the jaw centres (distance D), each jaw turns by half of the angle"""
    return F * H / EI * D / 2 * H


def rail(name, n=1, s=0.0, shared=False):
    b = B[name]
    lc = b['L'] + s
    M100 = 100 * H                                                          # N mm
    L = (140 + 2 * lc + 10) if shared else TRAVEL_JAW + lc + 10
    L = 5 * math.ceil(L / 5)
    D = 140 + lc if shared else 155.0                                       # jaw centres when open; offset rails: 140 + about one finger
    kt = n * b['k'][0] * b['L1'] ** 2 / 12 + (b['k'][0] * s ** 2 / 2 if n == 2 else 0)
    guide = 50 * H ** 2 / kt + 50 / (n * b['k'][0])
    margin = b['M'] * 1000 / M100 if n == 1 else b['C0'] / (M100 / s)
    side = n * ROLL[name] * 1000 / M100                                     # 100 N sideways at the tip: roll on all blocks of the jaw
    span = b['L1'] + s                                                      # outermost balls
    mass = (L if shared else 2 * L) * b['rail'] + 2 * n * b['m']
    R.append((f'{n} x {name}' + (f' at {s:.0f}' if n == 2 else '') + (', one shared rail' if shared else ''), margin, side, guide,
              plate(50, F_FLAT, D), plate(50, F_EDGE, D), [2 * H / span * c for c in CL], mass, L, b['W'] if shared else 2 * b['W'] + 2))


def rods(d, bl, bm, C0, s, own=False, fixed=False, k=20e3, cl=(0.004, 0.012, 0.030)):
    """two rods, two bushings per rod and jaw. Shared: both jaws on the same two rods. Own: two rods for every jaw. Bushing stiffness k is a GUESS."""
    I = 2 * math.pi * d ** 4 / 64
    lc = s + bl
    M = 50 * H
    if own:                                                                 # ends held as pivots in the body, jaw couple at a from one end
        L = TRAVEL_JAW + lc + 20
        th = max(M * (L ** 2 - 3 * a * (L - a)) / (3 * E * I * L) for a in (lc / 2 + 10, L / 2, L - lc / 2 - 10))
        n_rod = 4
    else:
        L, n_rod = 140 + 2 * lc + 20, 2
        D = 140 + lc                                                        # jaw centres when open
        th = M * (D / 2 - s / 6) / (E * I)                                  # chord through the two bushings; free or pivoted ends
        if fixed:                                                           # ends clamped solid: end moment m opposes, total end-to-middle turn = 0
            m = M * D / L
            th = (M - m) * (D / 2 - s / 6) / (E * I)
    guide = M / (k * s ** 2) * H
    R.append((f'2 rods {d} mm, ' + ('own pair per jaw' if own else 'shared') + (', ends clamped solid' if fixed else ''), C0 / (100 * H / s / 2), None,
              guide + th * H, plate(50, F_FLAT, 155) if own else None, plate(50, F_EDGE, 155) if own else None, [2 * H / s * c for c in cl], n_rod * L * math.pi * d ** 2 / 4 * 7.85e-3 + 8 * bm, round(L), None))


for a in (('MGN7C',), ('MGN7H',), ('MGN7C', 2, 25), ('MGN7H', 2, 33), ('MGN9C',), ('MGN9H',), ('MGN9C', 2, 30), ('MGN9C', 2, 40), ('MGN12C',), ('MGN12H',),
          ('MGN12H', 1, 0, True), ('MGN9C', 2, 40, True)):
    rail(*a)
rods(8, 24, 15, 392, 30)
rods(10, 29, 29.5, 549, 35); rods(10, 29, 29.5, 549, 35, fixed=True); rods(10, 29, 29.5, 549, 35, own=True)
rods(12, 30, 31.5, 598, 35)

if __name__ == '__main__':
    print('columns: margin at 100 N | margin 100 N sideways | springy tip mm at 50 N, open: guide, + flat plate, + plate on edge | play Z0 / typ / bad | g | rail mm | depth mm')
    for n, mg, sd, g, pf, pe, pl, m, L, w in R:
        print(f'{n:38s} {mg:5.1f} {(f"{sd:5.1f}" if sd else "    -")}  {g:6.3f} {(f"{g+pf:6.3f} {g+pe:6.3f}" if pf else "   (rods are the frame)")}  '
              f'{pl[0]:.3f} / {pl[1]:.3f} / {pl[2]:.3f}  {m:4.0f}  {L}  {w or ""}')
