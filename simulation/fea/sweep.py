"""Runs one calculation for a table of numbers. Rows that are already in the csv file are not calculated again, so a long
sweep can be done in pieces of under a minute: start the same command until it says "complete".

    from sweep import sweep, grid
    def one(T, R):                                                 # names = columns of the table
        m = Model(f'Plate {T} mm, corner radius {R}')
        m.add('plate', 'rail/parts.py:Spine Plate', '6061', params={'params.PLATE_T': T, 'params.CORNER_R': R})
        ...
        return m.run(quiet=True)                                   # or a dict of numbers

    sweep('spine_thickness', one, grid(T=(6, 8, 10), R=(3, 6)), chart=dict(x='T', lines='R', y=['stress_MPa', 'stiffness_grip', 'mass_g'], limit={'stress_MPa': 130}))

Every row of the csv: the table columns, then Result.row(): mass_g, stress_MPa (judged stress away from supports and sharp corners), allowed_MPa,
margin, moves_mm, stiffness_<load name>, u_<probe name>, mesh_change_percent, ...
"""
import csv
import itertools
import os
import sys
import time
import traceback

from fea import OUT

LINES = ['#257de0', '#f47230', '#00b894', '#6a4ce2']                 # checked for colour blindness as neighbours, in this order
DASH = ['-', (0, (6, 2)), (0, (2, 1.5)), (0, (8, 2, 2, 2))]
MARK = ['o', 's', '^', 'D']
LABEL = dict(stress_MPa='largest stress, MPa', von_mises_MPa='von Mises stress, MPa', margin='margin (allowed / found)', mass_g='mass, g', moves_mm='largest movement, mm', energy_mJ='strain energy, mJ')


def grid(**k):
    """every combination: grid(T=(6, 8), R=(3, 5)) -> 4 rows"""
    return [dict(zip(k, v)) for v in itertools.product(*k.values())]


def one_at_a_time(base, **k):
    """the base row, then every value alone with the others as in base"""
    return [dict(base)] + [dict(base, **{n: v}) for n, vs in k.items() for v in vs if v != base[n]]


def _read(f):
    if not os.path.exists(f):
        return []
    with open(f, encoding='utf8', newline='') as h:
        return [dict(r) for r in csv.DictReader(h)]


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _same(a, b):
    x, y = _num(a), _num(b)
    return x == y if x is not None and y is not None else str(a) == str(b)


def sweep(name, fn, rows, chart=None, limit_s=50, folder=OUT, again=False):
    """returns the rows as dicts. limit_s: no new row is started after this time. again=True: forget old rows (do that after the part changed)"""
    os.makedirs(folder, exist_ok=True)
    f = os.path.join(folder, name + '.csv')
    if again and os.path.exists(f):
        os.remove(f)
    have, t0, left = _read(f), time.time(), 0
    keys = list(dict.fromkeys(k for r in rows for k in r))
    out = []
    longest = 0.0
    for r in rows:
        old = next((h for h in have if all(_same(h.get(k), r.get(k)) for k in keys) and not h.get('error')), None)
        if old:
            out.append(old)
            continue
        if time.time() - t0 + longest > limit_s and longest:
            left += 1
            continue
        t = time.time()
        try:
            q = fn(**r)
            q = dict(q) if isinstance(q, dict) else q.row()
        except Exception as e:                                        # a shape that cannot be built must not stop the others
            q = dict(error=' '.join(f'{type(e).__name__}: {e}'.split())[:120])
            if os.environ.get('FEA_DEBUG'):
                traceback.print_exc()
        longest = max(longest, time.time() - t)
        q = {**r, **q, 'seconds': round(time.time() - t, 1)}
        out.append(q)
        have = [h for h in have if not all(_same(h.get(k), r.get(k)) for k in keys)] + [q]
        cols = keys + list(dict.fromkeys(k for h in have for k in h if k not in keys))
        with open(f + '.tmp', 'w', encoding='utf8', newline='') as h:
            w = csv.DictWriter(h, cols)
            w.writeheader()
            w.writerows(have)
        os.replace(f + '.tmp', f)
        print('   ' + '  '.join(f'{k} {v:g}' if isinstance(v, float) else f'{k} {v}' for k, v in q.items() if v is not None), flush=True)
    show(out, keys)
    if left:
        print(f'{left} of {len(rows)} rows left: start the same command again')
    else:
        print(f'complete: {f}')
        if chart:
            print(plot([r for r in out if not r.get('error')], os.path.join(folder, name + '.png'), title=chart.get('title', name.replace('_', ' ')), **{k: v for k, v in chart.items() if k != 'title'}))
    return out


def show(rows, keys):
    cols = keys + [c for c in dict.fromkeys(k for r in rows for k in r) if c not in keys and c not in ('seconds', 'von_mises_MPa', 'energy_mJ')]
    txt = [[c for c in cols]] + [[('%.4g' % _num(r.get(c))) if _num(r.get(c)) is not None else str(r.get(c) or '') for c in cols] for r in rows]
    w = [max(len(t[i]) for t in txt) for i in range(len(cols))]
    for t in txt:
        print('   ' + '  '.join(q.rjust(n) for q, n in zip(t, w)))


def _with(name, v):
    """('corner radius, mm', 4) -> 'corner radius 4 mm'"""
    if _num(v) is None:
        return v
    n, _, unit = name.partition(', ')
    return f'{n} {_num(v):g} {unit}'.strip()


def plot(rows, path, x, y, title='', lines=None, limit=None, labels=None):
    """small charts side by side, one per result. lines: column that makes separate lines (up to 4). limit: {result: value} draws the allowed value"""
    import picture                                                   # noqa: F401  shared look
    import matplotlib.pyplot as plt
    y = [y] if isinstance(y, str) else list(y)
    limit, name = limit or {}, {**LABEL, **(labels or {})}
    groups = list(dict.fromkeys(str(r[lines]) for r in rows)) if lines else [None]
    if len(groups) > 4:
        raise ValueError('more than 4 lines in one chart cannot be read, split the sweep')
    fig, axs = plt.subplots(1, len(y), figsize=(4.6 * len(y) + 0.4, 4.3), squeeze=False)
    for ax, c in zip(axs[0], y):
        for i, g in enumerate(groups):
            p = sorted((_num(r[x]), _num(r.get(c))) for r in rows if (g is None or str(r[lines]) == g) and _num(r.get(c)) is not None)
            if p:
                ax.plot(*zip(*p), color=LINES[i], ls=DASH[i], marker=MARK[i], ms=7, mec='white', mew=1, lw=2, label=None if g is None else _with(name.get(lines, lines), g))
        lo, hi = ax.get_ylim()
        if c in limit:
            hi = max(hi, limit[c] * 1.08)
            ax.axhline(limit[c], color='#666666', lw=1)
            ax.annotate(f'allowed {limit[c]:g}', (1, limit[c]), xycoords=('axes fraction', 'data'), xytext=(0, -4), textcoords='offset points', ha='right', va='top', fontsize=10, color='#666666')
        ax.set_ylim(0 if lo >= 0 else lo, hi + 0.04 * (hi - min(lo, 0)))
        ax.set_xlabel(name.get(x, x), color='#666666')
        ax.set_title(name.get(c, c.replace('_', ' ').replace('stiffness ', 'stiffness, N/mm: ')), loc='left', fontsize=11.5)
        ax.grid(axis='y', color='#eeeeee')
        ax.set_axisbelow(True)
        ax.tick_params(colors='#666666', length=3)
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        for s in ('left', 'bottom'):
            ax.spines[s].set_color('#b8b8b8')
    fig.tight_layout(rect=(0, 0.04, 1, 0.86))
    fig.text(0.012, 0.965, title, fontsize=14, va='center')
    if lines:
        h, l = axs[0][0].get_legend_handles_labels()
        fig.legend(h, l, loc='upper left', bbox_to_anchor=(0.004, 0.94), ncol=4, frameon=False, fontsize=10.5, handlelength=3)
    fig.text(0.995, 0.965, 'calculated', fontsize=10, color='#666666', va='center', ha='right')
    if any(c in ('stress_MPa', 'von_mises_MPa', 'margin') for c in y):
        fig.text(0.012, 0.012, 'Stress: largest value away from supports and sharp corners, see the csv file for those.', fontsize=9.5, color='#666666', va='bottom')
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


if __name__ == '__main__':
    print(__doc__)
    sys.exit()
