"""Strength and give of the two printed housings of OLGA Iris under the forces of the bearings. Calculated, not tested. Uses dev/simulation/fea.

    python fem_house.py crown [opening]      held at its three round noses. Nothing else of the seam helps: the worst case, screws loose
    python fem_house.py seam [opening]       crown held on the whole seam, as long as the screws are tight
    python fem_house.py body [opening]       stands on the robot plate
Cases: all three fingers press with 100 N each, or one alone with 100 N. The forces at the bearings come from calc.bearings(). Results: shots/fem_crown_*.json, shots/fem_body_*.json"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../dev/simulation/fea'), os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import params as D                                                     # noqa: E402
import params_body as P                                                # noqa: E402
import calc                                                            # noqa: E402
OUT = os.path.join(HERE, 'shots')
NO_WORD = {'params_body.WORD': dict(h=0, z=0, r=0)}


def world(p, v):
    """a force in the frame of the arm (x toward the middle of the hand) at the pivot in direction p"""
    c, s = math.cos(math.radians(p)), math.sin(math.radians(p))
    return (-c * v[0] + s * v[1], -s * v[0] - c * v[1], 0.0)


def run(what, o=80.0, max_dof=170000):
    from fea import Cyl, Model, Plane
    up, low = calc.bearings(o, 100.0)
    tight, what = what == 'seam', 'crown' if what == 'seam' else what
    m = Model(f'{what.title()} of OLGA Iris, opening {o:g} mm')
    m.add(what.title(), f'iris/parts_body.py:{what.title()}', 'petcf', layers='z', params=NO_WORD, holes=3.3)
    noses = [P.polar(P.SCREW_R, a) for a in P.SCREW_A]
    cases = {'three fingers, 100 N each': D.PIVOTS, 'one finger, 100 N': D.PIVOTS[:1]}
    if what == 'crown':
        if tight:
            m.fix(Plane(z=P.SEAM), name='seam')
        for i, u in enumerate(noses, 1):
            m.fix(Cyl('z', at=u, r=P.SPIGOT[0], span=(P.SEAM - P.SPIGOT[1] + .4, P.SEAM)), name=f'nose {i}')
        for case, who in cases.items():
            for p in who:
                m.bearing(Cyl('z', at=P.polar(D.R, p), r=P.TOP_SEAT, span=D.TOP_BRG), world(p, up), case=case, name=f'{case}, bearing {p:.0f}')
        for p in D.PIVOTS:
            m.probe_face(f'seat {p:.0f}', Cyl('z', at=P.polar(D.R, p), r=P.TOP_SEAT, span=D.TOP_BRG))
    else:
        m.fix(Plane(z=P.FOOT_Z), name='robot plate')
        for case, who in cases.items():
            for p in who:
                m.bearing(Cyl('z', at=P.polar(D.R, p), r=P.LOW_SEAT, span=D.LOW_BRG), world(p, low), case=case, name=f'{case}, bearing {p:.0f}')
            s = [sum(world(p, up)[i] for p in who) / 3 for i in (0, 1)]        # the crown hands its push and its torque on through the three noses
            twist = -len(who) * D.R * up[1] / 3 / P.SCREW_R
            for i, (u, a) in enumerate(zip(noses, P.SCREW_A), 1):
                t = P.polar(twist, a + 90)
                m.bearing(Cyl('z', at=u, r=P.SPIGOT[0] + P.SPIGOT_PLAY, span=(P.SEAM - P.SPIGOT[1], P.SEAM)), (s[0] + t[0], s[1] + t[1], 0), case=case, name=f'{case}, nose {i}')
        for i, u in enumerate(noses, 1):
            m.probe_face(f'nose {i}', Cyl('z', at=u, r=P.SPIGOT[0] + P.SPIGOT_PLAY, span=(P.SEAM - P.SPIGOT[1], P.SEAM)))
        for p in D.PIVOTS:
            m.probe_face(f'seat {p:.0f}', Cyl('z', at=P.polar(D.R, p), r=P.LOW_SEAT, span=D.LOW_BRG))
    r = m.run(size=4.0, meshes=1, max_dof=max_dof, smallest=1.2, curvature=6)
    n = f'fem_{"seam" if tight else what}_{o:g}'
    r.save(n, folder=OUT)
    d = json.load(open(os.path.join(OUT, n + '.json'), encoding='utf8'))
    print(f'== {what}, opening {o:g}, forces on the bearings in the frame of the arm: upper {[round(x) for x in up]}, lower {[round(x) for x in low]} N')
    for case, v in d['cases'].items():
        print('CASE', case, {k: [round(x, 3) for x in q['u_mm']] for k, q in v['probes'].items()})
        for kind, z in v['used'].items():
            for place in ('free', 'support', 'corner'):
                if z.get(place):
                    print('   ', kind, place, [(round(e['MPa'], 1), [round(x, 1) for x in e['at']]) for e in z[place][:3]])


if __name__ == '__main__':
    run(sys.argv[1], *[float(x) for x in sys.argv[2:3]])
