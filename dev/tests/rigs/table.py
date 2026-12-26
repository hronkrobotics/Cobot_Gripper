"""Printed test helpers, as a table for mechanical/cadkit/asm.py. Designed, not printed yet.

    python mechanical/cadkit/asm.py C:/full/path/to/tests/rigs check
    python mechanical/cadkit/asm.py C:/full/path/to/tests/rigs part "Force Base"
Environment RIG = holder (default: indicator holder under the robot plate) or block (force block with stand-in pads) or samples
"""
import os

import cadkit_local                                                    # noqa: F401  (lets rig_parts run without Fusion)
import rig_parts as R
from frames import I, YM, YP, ZM, ZP, at, frame

RIG = os.environ.get('RIG', 'holder')
NAME = 'Test helpers: ' + RIG
OPENINGS = {'holder': (0, 10, 70, 130, 140), 'block': (40, 75, 120), 'samples': (0,)}[RIG]
CLAMP = 35.5                                                           # stem clamp to the outside of the fingertip, stylus pressed in 3 mm
TIP_BACK = 9.0                                                         # pad face to the outside of the finger near its tip


def _p(fn, mat='petcf', kind='printed', **k):
    return dict(make='rig_parts.' + fn, kind=kind, mat=mat, **k)


def _s(f, mat='steel'):
    return dict(step=f + '.step', kind='bought', mat=mat, bom=f)


STEEL = (.70, .72, .75)
if RIG == 'holder':
    H = 200.0                                                          # height of the stem above the robot face
    PARTS = {'Robot Plate': dict(make='olga_shared_parts.robot_plate', kind='machined', mat='6061'), 'Indicator Post': _p('indicator_post'), 'Indicator Arm': _p('indicator_arm', col=(.94, .50, .16)),
             'Dial Indicator': _p('dial_indicator', 'steel', 'bought', col=STEEL, g=160, bom='dial indicator, 8 mm stem'),
             'm5x20_cap': _s('m5x20_cap'), 'm5_washer': _s('m5_washer'), 'm5_nyloc': _s('m5_nyloc'), 'm3x20_cap': _s('m3x20_cap'), 'm3_nyloc': _s('m3_nyloc')}
    CH = [('body', 'Robot Plate', I, 1), ('body', 'Indicator Post', I, 2)]
    CH += [('body', 'm5_washer', frame((0, R.ARM_Y1, H - R.ARM_UP), YP), 5), ('body', 'm5x20_cap', frame((0, R.ARM_Y1 + 1.0, H - R.ARM_UP), YM), 5), ('body', 'm5_nyloc', frame((0, R.POST_Y1 - 5.0, H - R.ARM_UP), YM), 5)]
    _yb = R.STEM_Y - R.STEM_D / 2 - 14 + 6
    CH += [('arm', 'Indicator Arm', I, 4), ('arm', 'Dial Indicator', at(0, R.STEM_Y, 0), 6), ('arm', 'm3x20_cap', frame((0, _yb, 10), ZM), 6), ('arm', 'm3_nyloc', frame((0, _yb, -9.5), ZM), 6)]
    FITS = [('m5x20_cap', 'm5_nyloc', 'thread'), ('m3x20_cap', 'm3_nyloc', 'thread'), ('m5_*', 'Indicator*', 'clamped, slides in the slot when loose'),
            ('m5x20_cap', 'Indicator Arm', 'clamped, slides in the slot when loose')]

    def groups(o):
        return {'body': I, 'arm': at(o / 2 + TIP_BACK + 27.0, 0, H)}
elif RIG == 'block':
    PARTS = {'Force Base': _p('force_base'), 'Force Lever': _p('force_lever', col=(.94, .50, .16)), 'Spacer 35': _p('spacer_35', col=(.35, .37, .40)), 'Spacer 80': _p('spacer_80', col=(.35, .37, .40)),
             'b625': _s('b625'), 'm5x45_cap': _s('m5x45_cap'), 'm5x35_cap': _s('m5x35_cap'), 'm5_nyloc': _s('m5_nyloc')}
    _e = R.LEVER_Y + R.GAP + R.CHEEK
    CH = [('body', 'Force Base', I, 1), ('body', 'Force Lever', I, 2)]
    CH += [('body', 'b625', frame((0, s * (R.LEVER_Y - 2.5), R.PIVOT_Z), YP), 2) for s in (-1, 1)]
    CH += [('body', 'm5x45_cap', frame((0, _e, R.PIVOT_Z), YM), 3), ('body', 'm5_nyloc', frame((0, -_e, R.PIVOT_Z), YM), 3)]
    CH += [('body', 'm5x35_cap', frame((R.FOOT_X, 0, R.PIVOT_Z - 12.0), ZP), 4), ('body', 'm5_nyloc', frame((R.FOOT_X, 0, R.PIVOT_Z - 5.0), ZM), 4), ('body', 'm5_nyloc', frame((R.FOOT_X, 0, R.PIVOT_Z + 5.0), ZP), 4)]
    CH += [('s35', 'Spacer 35', I, 5), ('s80', 'Spacer 80', I, 5)]
    FITS = [('m5*', 'm5*', 'thread'), ('m5x45_cap', 'b625', 'axle in the bearings'), ('b625', 'Force Lever', 'seat 0.1 wide, pushed in'), ('Spacer*', 'Force Base', 'hangs over the wall'), ('b625', 'Force Base', 'bosses touch the inner rings')]

    def groups(o):
        away = at(0, 0, 400)
        return {'body': I, 's35': I if o == 75 else away, 's80': I if o == 120 else at(0, 0, 600)}
else:
    PARTS = {n: _p(f) for n, f in (('Torque Lever', 'torque_lever'), ('Bending Bar', 'bending_bar'), ('Insert Block', 'insert_block'), ('Bearing Coupon', 'bearing_coupon'))}
    CH = [('body', 'Torque Lever', at(-40, 45, 0), 1), ('body', 'Bending Bar', at(0, 0, 0), 1), ('body', 'Insert Block', at(80, 0, 0), 1), ('body', 'Bearing Coupon', at(20, -40, 0), 1)]
    FITS = []

    def groups(o):
        return {'body': I}
