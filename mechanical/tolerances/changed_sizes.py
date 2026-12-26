"""changed_sizes.py: the sizes that this tolerance work changed in the CAD, with the value before and after.

    python changed_sizes.py          shows for each size which of the two values the CAD holds now
The pages compare "as drawn" (before) with "with the changes" (after). The other scripts ask here for the value before,
so they give the same result with the old and with the new CAD. Reasons and results: README.md."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NUM = r'(-?[\d.]+)'
# file below mechanical/, what it is, where the number stands, before, after
SIZES = [
    ('common/olga_shared.py', 'lower edge of the skirt over the robot flange', rf'^FOOT_Z0, FOOT_Z1, FOOT_Y = {NUM}', .2, .4),
    ('common/olga_shared.py', 'air at the ends of a foot strip', rf'^STRIP = dict\(.*?gap={NUM}', .1, .2),
    ('common/olga_shared.py', 'room for the glue under a foot strip', rf'^STRIP = dict\(.*?glue={NUM}', .05, .15),
    ('common/olga_shared.py', 'seat of the M8 heads in the UR Adapter', rf'^UR_SEAT, UR_T = {NUM}', 5.4, 5.6),
    ('link/params.py', 'front face of the cam', rf'^CAM_Y = \([\d.]+, {NUM}\)', 22.4, 22.2),
    ('link/params.py', 'floor of the grooves in the cam', rf'^GROOVE_Y = {NUM}', 17.8, 17.5),
    ('link/params.py', 'flat side of the knuckle', rf'^KN_BED = {NUM}', 13.0, 12.9),
    ('link/params.py', 'pocket of the hex sleeves', rf'^SLEEVE_AF, PIN_D, TIP_D = {NUM}', 7.25, 7.35),
    ('link/params_body.py', 'seats of the 688 bearings, depth', rf'^BRG_D = {NUM}', 5.05, 4.9),
    ('link/params_body.py', 'front of the soft rim guard', rf'^GUARD_Y = \([\d.]+, {NUM}', 22.5, 22.1),
    ('link/parts_arm.py', 'wall beside the lever plate', r'rounded\(\[\(-([\d.]+), -30\), \(20, -30\)', 7.25, 7.4),
    ('link/parts_body.py', 'room behind the inner rear bearings', r"P\.CB - P\.BRG_D - ([\d.]+), yi \+ 1", .2, .55),
    ('link/parts_body.py', 'hole for the inserts of the door', r"'-x' if s > 0 else '\+x', (4\.\d), x1 - x0", 4.0, 4.1),
    ('rail/params.py', 'closed rubber stop, in front of the closed jaw', rf'^STOP_CLOSED_X = JAW_X\[0\] - {NUM}', .7, .8),
    ('rail/params_body.py', 'thick corner of the closed end wall', rf'^CORNER_X = \({NUM}', -72.2, -72.8),
    ('rail/params_body.py', 'hole for the tip of the motor plate screws', rf'^MP_TIP = {NUM}', 8.9, 9.3),
]


def before(file, value, old):
    """old, when value is what this list changed old into. Any other value comes back as it is"""
    return old if any(f == file and abs(a - old) < 1e-9 and abs(b - value) < 1e-9 for f, _, _, a, b in SIZES) else value


def look(mech):
    """[(file, what, before, after, value in the CAD or None)]"""
    out = []
    for f, what, pattern, old, new in SIZES:
        with open(os.path.join(mech, f), encoding='utf8') as h:
            m = re.search(pattern, h.read(), re.M | re.S)
        out.append((f, what, old, new, float(m[1]) if m else None))
    return out


def main():
    mech = os.environ.get('OLGA_CAD', os.path.dirname(HERE))
    for f, what, old, new, now in look(mech):
        word = 'line not found' if now is None else 'changed' if abs(now - new) < 1e-9 else 'as before' if abs(now - old) < 1e-9 else 'ANOTHER VALUE'
        print(f'{f:24} {what:48} before {old:<7} after {new:<7} CAD {now!s:<7} {word}')


if __name__ == '__main__':
    main()
