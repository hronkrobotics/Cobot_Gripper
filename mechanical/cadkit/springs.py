"""What Fusion needs so that a hand moves as a whole when you drag it: springs that get longer and shorter, and the cam.

    python springs.py link            writes link/step/<spring>_start, _turn, _end.step and link/fusion_motion.json, prints how good it is
    python springs.py rail

Springs: Fusion can only move stiff parts. So every spring is cut into short pieces, all the same, that slide along the spring. asm_fusion.py ties each slide to one joint of the
hand (FOLLOW), a piece in the middle moves half as far as the end. On the screen the coil gets longer and shorter.
Cam (OLGA Link): the grooves are no fixed ratio, and Fusion can only tie two joints together with a fixed ratio. Two hidden bars do the rest. They hang on the two ends of the right spring and
meet at a corner; the angle there changes like the angle of the cam, only slower. HELPER holds their sizes, found by a fit; this script prints how far the rollers are off.
What the joint solver of Fusion takes, tried 2026-12-26: many ties on one arm joint and one tie on a joint inside a loop. Two ties on joints inside loops lock the whole hand without a message.
Run it again when a spring, its seat or the grooves change.
"""
import importlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HALF_TURNS = 21                                                # pieces between the two ends of a wound spring
RINGS = 5                                                      # rings of one piece of a spring that is drawn as a stack of rings
START = 101.8449                                               # angle of the hidden triangle in the closed hand, degrees
FOLLOW = {'link': 'inR turn'}                                  # joint that all pieces follow; without an entry: the slide that is the length of the spring
HELPER = {'link': dict(cam='cam turn', slide='sprBR to sprAR', arm='inR turn', gear=2.49617, short=14.76739, long=12.42329, lever=26.85)}


def scales(f):
    """length of the three axes of a frame, 1 for a part that keeps its shape"""
    return [math.sqrt(sum(c * c for c in a)) for a in f[1:]]


def square(f):
    return (f[0],) + tuple(tuple(c / s for c in a) for a, s in zip(f[1:], scales(f)))


def stretched(T):
    """names of the groups that stretch their part"""
    return {g for o in T.OPENINGS for g, f in T.groups(o).items() if max(abs(s - 1) for s in scales(f)) > 1e-6}


def piece(part, which):
    return f'{part} {which}'


def data(folder):
    p = os.path.join(folder, 'fusion_motion.json')
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) else None


def helper_angle(h, slide):
    """angle of the hidden triangle for a slide of the spring, degrees"""
    side = h['length'] - slide
    return math.degrees(math.acos(max(-1.0, min(1.0, (h['short'] ** 2 + h['long'] ** 2 - side ** 2) / (2 * h['short'] * h['long'])))))


def helper_cam(h, slide):
    return (h['start'] - helper_angle(h, slide)) * h['gear']


# ---------------------------------------------------------------- the pieces, needs build123d
def wound(part, L0, L1):
    """a compression spring with closed, ground ends: shapes and [(piece, height at length L, turn)]"""
    import bought_drive as B
    from build123d import Box, Pos, Rot
    s = {'spring_9657k517': B.S9657}[part]
    d, R, active = s['wire'], (s['od'] - s['wire']) / 2, s['active']
    end, pd, soft = .02 * d, 1.012 * d, .3                     # as in bought_drive.compression_spring
    a0, mid = 1 + soft, active - 2 * soft
    pitch = lambda L: (L - 2 * end - 2 * pd - soft * pd) / (active - soft)
    top = lambda L: end + pd + soft * (pd + pitch(L)) / 2      # height where the coils with the full pitch begin
    step, p = mid / HALF_TURNS, pitch((L0 + L1) / 2)
    q = [((0, end, pd), (1, end + pd, pd)), ((1, end + pd, pd), (a0, top((L0 + L1) / 2), p))]
    cut = Pos(0, 0, -5) * Box(60, 60, 10)
    start = B.one(B._sweep(B._on_cylinder(R, q), d) - cut)
    turn = B._sweep(B._on_cylinder(R, B._helix(R, -step / 2, -step * p / 2, step / 2, step * p / 2)), d)
    last = Rot(180, 0, 0) * start                              # turned over: the same hand of the coil
    shapes = {'start': start, 'turn': turn, 'end': last}
    n = active + 2
    where = [('start', lambda L: 0.0, 0.0)] + [('turn', lambda L, k=k: top(L) + pitch(L) * step * (k + .5), a0 + step * (k + .5)) for k in range(HALF_TURNS)] + [('end', lambda L: L, n)]
    return shapes, where, B.STEEL


def rings(part, L0, L1):
    """an extension spring as a stack of rings. The pieces are drawn at the longest length and slide into each other when the spring is short"""
    import bought_rail as B
    kind, per = {'spring_k44': ('K44', 2.1), 'spring_k17': ('K17', 1.4)}[part]
    n = max(2, round(L0 / per / RINGS))
    one = B.spring(kind, L1 / n, L1 / n / RINGS)
    return {'turn': one}, [('turn', lambda L, k=k: (k + .5) * L / n - L1 / n / 2, 0.0) for k in range(n)], B.bm.STEEL


MAKE = {'spring_9657k517': (wound, lambda P: P.SPR['step_len']), 'spring_k44': (rings, lambda P: P.SPR_L), 'spring_k17': (rings, lambda P: P.SPR_L - 2 * P.PLUG['l1'])}


def main(gripper):
    sys.path.insert(0, HERE)
    import asm
    from frames import inverse, mul
    from joints import Mechanism
    T, P = asm.Asm(gripper).T, importlib.import_module('params')
    st, bm = stretched(T), importlib.import_module('bought_motion')
    mech = Mechanism(groups=lambda o: {k: f for k, f in T.groups(o).items() if k not in st}, openings=T.OPENINGS, strict=False)
    J = {j.name: j for j in mech.joints}
    out, res = os.path.join(os.path.dirname(HERE), gripper, 'step'), {'springs': [], 'helper': HELPER.get(gripper)}
    if res['helper']:                                          # the side across from the angle follows from it: the triangle must close exactly in the closed hand
        h = res['helper']
        res['helper'] = dict(h, start=START, length=math.sqrt(h['short'] ** 2 + h['long'] ** 2 - 2 * h['short'] * h['long'] * math.cos(math.radians(START))))
    O, made = [T.OPENINGS[0] + (T.OPENINGS[-1] - T.OPENINGS[0]) * i / 20 for i in range(21)], {}
    near = lambda a, b: max(abs(x - y) for x, y in zip(a, b)) < 2e-3
    for grp, part, f, _ in T.CH:
        if grp not in st:
            continue
        F = [mul(T.groups(o)[grp], f) for o in O]
        L = [MAKE[part][1](P) * scales(w)[2] for w in F]
        F = [square(w) for w in F]
        ends = [(w[0], tuple(a + b * l for a, b in zip(w[0], w[3]))) for w, l in zip(F, L)]

        def holder(which):
            """the group in which this end of the spring stands still, and the spring keeps its direction"""
            for g in T.groups(O[0]):
                if g in st:
                    continue
                see = [(mul(inverse(T.groups(o)[g]), (e[which],) + w[1:])) for o, e, w in zip(O, ends, F)]
                if all(near(see[0][0], v[0]) and near(see[0][3], v[3]) for v in see):
                    return g
            raise SystemExit(f'{grp}: no group holds this end')
        base, far = holder(0), holder(1)
        master = next(n for _, n, a, b, *_ in T.JOINTS if {a, b} == {base, far})
        v = [J[master].value(o) for o in O]
        sign = 1 if (L[-1] - L[0]) * (v[-1] - v[0]) > 0 else -1
        off = max(abs((l - L[0]) - sign * (x - v[0])) for l, x in zip(L, v))
        if off > .01:
            raise SystemExit(f'{grp}: the slide {master} is not the length of the spring, {off:.3f} mm off')
        lead = FOLLOW.get(gripper, master)
        x = [J[lead].value(o) - J[lead].value(O[0]) for o in O]
        far_off = lambda k: max(abs(l - L[0] - k * q) for l, q in zip(L, x))
        lo, hi = sorted((L[-1] - L[0]) / x[-1] * q for q in (.9, 1.1))
        ratio = min((lo + (hi - lo) * i / 4000 for i in range(4001)), key=far_off)
        shapes, where, mat = MAKE[part][0](part, L[0], L[-1])
        for k, s in shapes.items():
            if (part, k) not in made:
                made[part, k] = sum(q.volume for q in (s if isinstance(s, list) else [s]))
                bm.save(f'{part}_{k}', [bm.tag(q, piece(part, k), mat) for q in (s if isinstance(s, list) else [s])], out)
        rows = []
        for k, z, t in where:
            c, s = math.cos(2 * math.pi * t), math.sin(2 * math.pi * t)
            z0 = z(L[0])
            local = ((0, 0, z0), (c, s, 0), (-s, c, 0), (0, 0, 1))
            rows.append([k, mul(F[0], local), round((z(L[-1]) - z0) / (L[-1] - L[0]), 6)])
        res['springs'].append(dict(group=grp, part=part, base=base, far=far, slide=master, follows=lead, ratio=round(ratio, 6), lengths=[round(L[0], 3), round(L[-1], 3)], sign=sign, pieces=rows))
        print(f'{grp}: {len(rows)} pieces between {base} and {far}, {L[0]:.1f} to {L[-1]:.1f} mm long, follow {lead}, at most {far_off(ratio):.2f} mm beside their true place')
    for (part, k), v in made.items():
        for s in res['springs']:
            if s['part'] == part:
                s.setdefault('volume', {})[k] = round(v, 3)
    h = res['helper']
    if h:
        # closed hand: both sides at the angle where the cam curve starts
        fine = [140 * i / 140 for i in range(141)]
        cam, arm, sl = ([J[h[k]].value(o) for o in fine] for k in ('cam', 'arm', 'slide'))
        # which arm angle does the triangle give at the true angle of the cam: how far the roller then is from the middle of its groove
        worst = 0
        for c, a, s in zip(cam, arm, sl):
            th = math.radians(h['start'] - c / h['gear'])
            s2 = h['length'] - math.sqrt(h['short'] ** 2 + h['long'] ** 2 - 2 * h['short'] * h['long'] * math.cos(th))
            i = min(range(1, 141), key=lambda i: abs(sl[i] - s2))
            worst = max(worst, abs(s2 - s) * abs((arm[i] - arm[i - 1]) / (sl[i] - sl[i - 1])))
        res['helper'] = dict(h, arm_open=round(arm[-1], 4), cam_open=round(helper_cam(h, sl[-1]), 3), slide_open=round(sl[-1], 4), roller_off_mm=round(math.radians(worst) * h['lever'], 3))
        print(f"hidden triangle: rollers at most {res['helper']['roller_off_mm']} mm from the middle of their groove, cam turns to {res['helper']['cam_open']} degrees")
    p = os.path.join(os.path.dirname(HERE), gripper, 'fusion_motion.json')
    json.dump(res, open(p, 'w', encoding='utf8', newline='\n'), indent=1)
    print(p)


if __name__ == '__main__':
    main(sys.argv[1])
