"""Springs for the Fusion model. The table shows a spring by stretching its part, Fusion cannot do that.
So every spring gets one STEP file per shown opening, drawn anew at the length it really has there.

    python springs.py link            writes link/step/<spring>_at_<opening>.step, prints the lengths
    python springs.py rail

asm_fusion.py places them and shows the one that fits the opening (SHOW). Run it again when a spring or its seat changes.
"""
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHOW = (0, 70, 140)                                            # openings with a spring of their own

# part: (module, function(module, length, drawn length), drawn length in the table's STEP file from the params of that gripper)
MAKE = {'spring_9657k517': ('bought_drive', lambda m, L, L0: m.spring_9657k517(L), lambda P: P.SPR['step_len']),
        'spring_k44': ('bought_rail', lambda m, L, L0: [m.spring('K44', L, 2.1 * L / L0)], lambda P: P.SPR_L),
        'spring_k17': ('bought_rail', lambda m, L, L0: [m.spring('K17', L, 1.4 * L / L0)], lambda P: P.SPR_L - 2 * P.PLUG['l1'])}


def scales(f):
    """length of the three axes of a frame, 1 for a part that keeps its shape"""
    return [math.sqrt(sum(c * c for c in a)) for a in f[1:]]


def square(f):
    return (f[0],) + tuple(tuple(c / s for c in a) for a, s in zip(f[1:], scales(f)))


def stretched(T):
    """names of the groups that stretch their part"""
    return {g for o in T.OPENINGS for g, f in T.groups(o).items() if max(abs(s - 1) for s in scales(f)) > 1e-6}


def name(part, opening):
    return f'{part} at {opening:g}'


def main(gripper):
    sys.path.insert(0, HERE)
    import asm
    from frames import mul
    A = asm.Asm(gripper)
    T, st, done = A.T, stretched(A.T), {}
    for o in SHOW:
        g = T.groups(o)
        for grp, part, f, _ in T.CH:
            if grp not in st:
                continue
            k = scales(mul(g[grp], f))
            if max(abs(k[0] - 1), abs(k[1] - 1)) > 1e-6:
                raise SystemExit(f'{part} is stretched across its axis')
            if part not in MAKE:
                raise SystemExit(f'{part}: tell springs.py how to draw it')
            done.setdefault((part, o), k[2])
            if abs(done[part, o] - k[2]) > 1e-6:
                raise SystemExit(f'{part} has two lengths at {o}')
    bm = importlib.import_module('bought_motion')
    out = os.path.join(os.path.dirname(HERE), gripper, 'step')
    for (part, o), k in done.items():
        mod, fn, drawn = MAKE[part]
        L0 = drawn(importlib.import_module('params'))
        s = fn(importlib.import_module(mod), L0 * k, L0)
        bm.save(f'{part}_at_{o}', s, out)
        print(f'{part} at {o} mm: {L0 * k:.1f} long (drawn {L0:.1f} in the table)')


if __name__ == '__main__':
    main(sys.argv[1])
