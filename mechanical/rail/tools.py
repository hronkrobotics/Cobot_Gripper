"""Printed bench tools for OLGA Rail. They are NOT parts of the hand. Designed, not built. All PET-CF, own frames, bed at the bottom.
Print plates: python ../cadkit/printing.py <this folder>/bench        (bench/table.py lists them)

    Rack Gauge         packing of 2.95 under the far end of the jaw while the rack is screwed on. The print comes out 3.0: rub it on sandpaper until a caliper says 2.95
    Spring Stretcher   holds the thick spring as long as the thin one, so that a spring plug can be turned into both at once
    Length Bar         140.0 long like the distance of the outer rail screws. Print it before the two shells and measure it: it shows how much the plastic shrinks"""
from fx import *
import params as P
import params_body as B

GAUGE = (34.0, 14.0, P.RACK_GAUGE)
BAR = (140.0, 10.0, 3.0)                                                # lies on the bed in the direction of the long side of a shell
_c = P.SPR['K17']
FACES = _c['active'] + 6 * P.PLUG['p2'] + 2 * P.PLUG['l1']                 # 95.7 between the faces of the two plugs when the thin spring is just closed
HOOK = 7.4                                                                # the lip stands behind the fifth coil: three on the plug and two free ones


def rack_gauge():
    p = Part('Rack Gauge')
    x, y, z = GAUGE
    p.ext('xy', rect(0, 0, x, y, 1.5), 0, z, NEW, name='Plate')
    p.text('xy', [(f'{z:.2f}', x / 2, y / 2)], z, .4, 1, 7.0, 'Height')
    return p.done()


def length_bar():
    p = Part('Length Bar')
    x, y, z = BAR
    p.ext('xy', rect(-x / 2, -y / 2, x / 2, y / 2), 0, z, NEW, name='Bar')
    p.chamfer(p.rim('z', 0), .8, 'Keeps the squeezed first layer away from the caliper')
    p.text('xy', [('140.0', 0, 0)], z, .4, 1, 7.0, 'Length')
    return p.done()


def spring_stretcher():
    """a bar with an open channel. Two thin lips reach between two coils of the thick spring. Lay the spring in from above, take the bar off downward when both plugs are in"""
    p = Part('Spring Stretcher')
    s = P.SPR['K44']
    a = FACES / 2 - HOOK                                                  # outer face of each lip, the coils pull against it
    e, w, zc, r = a + 2.4, 10.0, 11.0, s['od'] / 2 + .35
    p.ext('xy', rect(-e, -w, e, w, 2.0), 0, zc, NEW, name='Bar')
    p.cut('yz', hull([(0, zc, r), (0, zc + 20, r)]), -e - 1, e + 1, name='Channel')
    for k in (1, -1):
        p.ext('yz', [('M', (-w + 2, zc)), ('L', (-w + 2, 3.0)), ('L', (w - 2, 3.0)), ('L', (w - 2, zc)), ('L', (5.6, zc)), ('A', (0, zc - 5.6), (-5.6, zc)), ('L', (-w + 2, zc))], *sorted((k * a, k * (a - 1.3))), JOIN, name='Lip between two coils')
    p.chamfer(p.rim('z', 0), .6, 'Soft edge', must=False)
    p.text('xz', [('5 COILS OUTSIDE', 0, zc / 2)], -w, .5, -1, 5.0, 'How to use it')
    return p.done()


ALL = (rack_gauge, spring_stretcher, length_bar)
if __name__ == '__main__':
    for f in ALL:
        f()
