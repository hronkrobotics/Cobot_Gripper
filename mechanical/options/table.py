"""Optional parts of OLGA, laid out side by side. They fit OLGA Link and OLGA Rail alike.   python ../cadkit/asm.py options check
Fingers: 80 mm long hard pair, soft pair. Camera mount with all heads. Adapter disc for UR20 and UR30.
Print files: python ../cadkit/printing.py options     Drawing of the adapter: python ../cadkit/drawing.py options"""
import olga_camera as OC
import olga_shared as S
from fingers import finger_parts
from frames import I, at, frame, mul

NAME, DOC = 'options', 'OLGA options'
OPENINGS = (0,)
JOINTS, LINKS, DRIVE = [], [], None

PARTS, CH, FITS = {}, [], []
_G = {'body': I}


def _add(parts, ch, fits, moves, step):
    """moves = {group: frame}. Every set stands at its own place"""
    PARTS.update(parts)
    for g, n, f, _ in ch:
        CH.append(('body', n, mul(moves[g] if g in moves else moves['body'], f), step))
    FITS.extend(fits)


# two pairs of fingers, standing as on the gripper, opened a little
for _k, (_kind, _len, _x) in enumerate((('hard', 80, -95.0), ('soft', 62, 95.0))):
    _p, _c, _f = finger_parts(_kind, _len)
    _add(_p, _c, _f, {'finR': at(_x + 12, 0, 2.0), 'finL': at(_x - 12, 0, 2.0)}, 1 + _k)
# camera mount with the USB camera, and the four other heads beside it
_p, _c, _f = OC.olga_camera_parts('uvc', 'link', 62)
_add(_p, _c, _f, {'body': at(0, 20, 0)}, 3)
for _h, _x, _y in (('tripod', -75.0, 95.0), ('strap', 0.0, 135.0), ('gopro2', 75.0, 95.0)):
    _p, _c, _f = OC.olga_camera_parts(_h, 'link', 62)
    _n = OC.C.HEAD[_h][0]
    PARTS[_n] = _p[_n]
    CH += [('body', _n, mul(at(_x, _y, 0), f), 3) for g, n, f, _ in _c if n == _n]
# UR20 and UR30
_p, _c, _f = S.ur_adapter()
_add(_p, _c, _f, {'body': at(0, -130.0, 12.0)}, 4)
for _n, _b in (('m5x16_cap', 'McMaster 91290A232'), ('m5_washer', 'DigiKey H769-ND')):
    PARTS[_n] = PARTS[_n] | {'bom': _b}
DRAW = {'UR Adapter': S.DRAW['UR Adapter']}
TOGETHER = [('Hard Finger 80',), ('Finger Shell',)]                    # for printing.py: pairs on one plate, so that both shrink the same way


def groups(o):
    return _G
