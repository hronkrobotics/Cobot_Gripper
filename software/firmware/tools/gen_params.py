"""Write gripper_params.h from mechanical/design/params.py, so mechanics and firmware cannot drift.

python tools/gen_params.py           write the header
python tools/gen_params.py --check   exit with an error if the header is out of date

PlatformIO runs this file before every build. If the mechanical folder is not there
(somebody copied only the firmware folder) the header that is already in place is used.
"""
import sys
from pathlib import Path

try:                                    # running as a PlatformIO pre-build script
    Import('env')                       # noqa: F821
    ROOT, IN_PIO = Path(env['PROJECT_DIR']), True   # noqa: F821
except NameError:
    ROOT, IN_PIO = Path(__file__).resolve().parents[1], False

SOURCE = ROOT.parents[1] / 'mechanical' / 'design' / 'params.py'
HEADER = ROOT / 'lib' / 'gripper_core' / 'src' / 'gripper_params.h'

TEMPLATE = '''// Generated from mechanical/design/params.py by tools/gen_params.py. Do not edit.
// Lengths in mm, angles in rad.
#pragma once

namespace cg {{
namespace params {{

constexpr float STROKE = {STROKE}f;            // pad to pad, fully open
constexpr float LINK = {LINK}f;               // driver link, pin to pin
constexpr float PAD_TO_PIN = {PAD}f;         // pad plane to driver tip pin
constexpr float SECTOR_RADIUS = {RP}f;      // pitch radius of the sector gear
constexpr float PIVOT_X = {AI}f;            // driver pivot from the centre line
constexpr float THETA_CLOSED = {THC}f;    // link angle from the tool axis
constexpr float THETA_OPEN = {THO}f;
constexpr float RACK_TRAVEL = {TRAVEL}f;      // closed to fully open
constexpr float OPEN_STOP_GAP = {STOP}f;      // fully open to the hard stop
constexpr float CLOSED_FREE = {FREE}f;        // free travel below closed before the rack touches bottom
constexpr float SCREW_LEAD = {LEAD}f;
constexpr float SCREW_D2 = {D2}f;           // pitch diameter of the thread

}}  // namespace params
}}  // namespace cg
'''


def render():
    sys.dont_write_bytecode = True      # leave no __pycache__ in the mechanical folder
    sys.path.insert(0, str(SOURCE.parent))
    import math
    import params as p

    def f(x):
        return repr(round(float(x), 6))

    return TEMPLATE.format(
        STROKE=f(p.STROKE), LINK=f(p.R), PAD=f(p.T_PAD), RP=f(p.RP), AI=f(p.AI), THC=f(math.radians(p.TH_C)),
        THO=f(math.radians(p.TH_O)), TRAVEL=f(p.TRAVEL), STOP=f(p.Z_STOP - p.RACK_TOP_HI),
        FREE=f(min(p.RACK_BOT_LO - p.Z_MPLATE_TOP, p.NUT_BOT_LO - p.Z_COUP1)), LEAD=f(p.SCREW['lead']), D2=f(p.SCREW['d2']))


def main(check):
    if not SOURCE.exists():
        print(f'gen_params: {SOURCE} not found, using the header as it is')
        return 0 if HEADER.exists() else 1
    new = render()
    old = HEADER.read_text(encoding='utf-8') if HEADER.exists() else ''
    if new == old:
        print('gen_params: header matches mechanical/design/params.py')
        return 0
    if check:
        print('gen_params: header is OUT OF DATE, run python tools/gen_params.py')
        return 1
    HEADER.write_text(new, encoding='utf-8', newline='\n')
    print(f'gen_params: wrote {HEADER}')
    return 0


if IN_PIO:
    if main(False):
        env.Exit(1)                     # noqa: F821
elif __name__ == '__main__':
    sys.exit(main('--check' in sys.argv))
