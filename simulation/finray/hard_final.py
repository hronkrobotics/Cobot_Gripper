"""Hard fingers and the shell of the soft finger with the finite element tool of ../fea (linear, printed PET-CF with its layers).

  python hard_final.py 62 | 80 | shell [src=file] [pictures]   -> results/hard_final.csv, one row per load
  python hard_final.py joint [torque in N m]    -> results/hard_final_joint.csv, screw, washer, thread and cross key
  python hard_final.py 62 old          the older part in mechanical/common/fingers.py, for comparison

Hard finger: 100 N square to the pad and 50 N sideways, both 5 mm below the tip on the pad face, spread over the top 12 mm of the body.
The TPU pad is not counted. Shell: 60 N from the back wall of the soft finger, 26 to 32 mm above the seat, and 20 N sideways there.
Supports: washer ring, seat face, sides of the cross key. The seat may slide but not lift. That is right while the screw is tight.
"joint" looks at the other end: the seat pushes only at the heel, x > 24. Then 100 N on the pad pulls the screw with about 280 N (62) or 370 N (80).
Allowed for PET-CF (docs/studies/assumptions.md): 16 MPa in the layers, 8 MPa across them, held for long 10 and 5."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'fea'))
from fea import Box, Model, Plane, Ring                               # noqa: E402
import pandas as pd                                                   # noqa: E402

OUT = os.path.join(HERE, 'results')
FILE = dict(old='common/fingers_v1.py', new='common/fingers.py')
GROOVE_Z = {62: (14.5, 56.0), 80: (14.5, 74.0)}                       # edges of the pad grooves get a finer mesh
EXIT = [(12.6, 5.3, 39.6), (11.2, 6.3, 41.5), (9.9, 7.7, 43.3), (9.3, 9.8, 44.3)]   # edge of the key channel where it leaves the back, finger 62. Finger 80: 17.3 higher


def supports(m):
    m.fix(Ring('z', at=(13.86, 0), on=8.5, r=(2.75, 5.0)), name='washer')
    m.slide(Plane(z=0.0), name='seat')
    m.slide(Plane(x=32.95) & Box(z=(None, 0)), name='cross key, back')
    m.slide(Plane(x=27.05) & Box(z=(None, 0)), name='cross key, front')


def run(L, which='new', src=None, max_dof=240000, **kw):
    src = src or FILE[which]
    if L == 'shell':
        m = Model('Shell of the soft finger, 60 N back and 20 N sideways')
        m.add('Shell', src + ':Finger Shell', 'petcf', layers='y')
        supports(m)
        face = Plane(x=26.6) & Box(z=(26, 32))
        m.remote(face, point=(26.6, 0, 29), F=(60, 0, 0), case='back 60 N')
        m.remote(face, point=(26.6, 0, 29), F=(0, 20, 0), case='side 20 N')
        return m.run(quiet=True, max_dof=max_dof)
    pad = 3.0 if which == 'old' else 2.0
    m = Model(f'Hard finger {L} {which}, 100 N on the pad and 50 N sideways')
    m.add('Finger', f'{src}:Hard Finger {L}', 'petcf', layers='y', **kw)
    supports(m)
    top = Plane(x=pad) & Box(z=(L - 12, None))
    m.remote(top, point=(0, 0, L - 5), F=(100, 0, 0), case='grip 100 N')
    m.remote(top, point=(0, 0, L - 5), F=(0, 50, 0), case='side 50 N')
    up = 0 if L == 62 else 17.3
    fine = [] if which == 'old' else ([((x, s * y, z + up), 2.5, 0.55) for x, y, z in EXIT for s in (1, -1)]
                                      + [((3.5, y, GROOVE_Z[L][1] - 2.5), 2.2, 0.6) for y in (-8, 0, 8, 13)])
    return m.run(quiet=True, max_dof=max_dof, refine=fine)


def table(r, part, which):
    """largest stress along (von Mises in the layer plane) and across the layers, free areas and sharp corners apart, and the margin of the worst"""
    out = []
    for c, q in r.data['cases'].items():
        d = dict(part=str(part), version=which, load=c, moves_at_load_mm=q['stiffness']['remote load']['moves_mm'], moves_max_mm=q['largest_displacement_mm']['value'])
        for k, v in q['used'].items():
            s = k.split()[0]
            d[s + '_MPa'] = max([w['MPa'] for w in v['free']] + [0])
            d[s + '_corner_MPa'] = max([w['MPa'] for w in v['corner'] + v['support']] + [0])
        d['margin'] = min((8 if 'across' in k else 16) / max(w['MPa'] for w in v[z]) for k, v in q['used'].items() for z in ('free', 'corner', 'support') if v[z])
        out.append(d)
    return out


def joint(Nm=0.55, mu=0.2):
    """screw M5 x 16, nut factor 0.2. Pull on the screw at 100 N from the FE model with the seat at the heel only, the rest by hand"""
    A_washer, A_key, A_shear = math.pi / 4 * (10 ** 2 - 5.5 ** 2), 1.4 * 27, 5.9 * 27              # mm2, key: 1.9 high minus its 0.5 round
    P, out = Nm / (0.2 * 0.005), []
    for L in (62, 80):
        m = Model(f'Hard finger {L}, seat at the heel only')
        m.add('Finger', f'{FILE["new"]}:Hard Finger {L}', 'petcf', layers='y')
        m.fix(Ring('z', at=(13.86, 0), on=8.5, r=(2.75, 5.0)), name='washer')
        m.slide(Plane(z=0.0) & Box(x=(24, None)), name='seat')
        m.slide(Plane(x=32.95) & Box(z=(None, 0)), name='cross key, back')
        top = Plane(x=2.0) & Box(z=(L - 12, None))
        m.remote(top, point=(0, 0, L - 5), F=(100, 0, 0), case='grip 100 N')
        r = m.run(quiet=True, max_dof=110000)
        q = r.data['cases']['grip 100 N']
        pull, M = -q['reactions']['supports']['washer']['F_N'][2], 100 * (L - 5)
        A, W1, e = 34 * 27, 27 * 34 ** 2 / 6, 19 - 13.86                      # seat face x 2 to 36, screw 5.14 mm in front of its middle
        out.append(dict(part=str(L), torque_Nm=Nm, preload_N=P, washer_MPa=P / A_washer, pull_on_screw_100N_heel_only_N=pull,
                        moves_heel_only_mm=q['stiffness']['remote load']['moves_mm'], gap_starts_below_preload_N=M / W1 / (1 / A + e / W1),
                        side_50N_needs_N=max(50 / mu, 50 * (L - 5) / 13.5), key_100N_pressure_MPa=100 / A_key, key_100N_shear_MPa=100 / A_shear,
                        insert_shear_MPa=P / (math.pi * 7.11 * 7.87)))
    d = pd.DataFrame(out).round(2)
    d.to_csv(os.path.join(OUT, 'hard_final_joint.csv'), index=False)
    print(d.T.to_string())


if __name__ == '__main__':
    if sys.argv[1] == 'joint':
        joint(*(float(a) for a in sys.argv[2:3]))
        sys.exit()
    part, which = sys.argv[1], 'old' if 'old' in sys.argv else 'new'
    src = next((a[4:] for a in sys.argv if a.startswith('src=')), None)
    r = run(int(part) if part != 'shell' else part, which, src)
    r.show()
    d, path = pd.DataFrame(table(r, part, which)), os.path.join(OUT, 'hard_final.csv')
    if os.path.exists(path):
        o = pd.read_csv(path, dtype=dict(part=str))
        d = pd.concat([o[~((o.part == part) & (o.version == which))], d], ignore_index=True)
    d.sort_values(['part', 'version']).round(3).to_csv(path, index=False)
    print(d.round(3).to_string())
    if 'pictures' in sys.argv:
        print(r.picture(folder=os.path.join(HERE, 'figures'), name=f'hard_final_{part}'))
