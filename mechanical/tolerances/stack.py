"""stack.py: adds up the errors of a chain of parts.

    from stack import Stack
    s = Stack('Gap beside the gear', need=(0.1, 0.6))
    s.add('Room in the shell', 12.4, 'pocket_print')                                  # id of a row in process.json
    s.add('Gear', 12.0, (-0.05, 0.0, 'uniform', 'maker drawing'), gain=-1)            # or limits by hand, with a source
    print(s.markdown())
    s.save('folder')                                                                  # picture, page and csv

An error is always "real size minus drawn size". Lengths in mm, angles in degrees.
How it works in words: README.md. Checks against hand calculations: test_stack.py.
"""
import csv
import difflib
import json
import math
import os
import re
import zlib
from types import SimpleNamespace
from typing import NamedTuple, Optional

import numpy as np
from scipy import special

SAMPLES = 200_000
SEED = 20251225
PROCESS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'process.json')
OURS = 'our estimate'


class ToleranceError(ValueError):
    """something in the input is wrong, the message says what"""


# ---------------------------------------------------------------- one tolerance

class Tol(NamedTuple):
    """limits of an error. The first four fields are the short form (lo, hi, dist, source)"""
    lo: float
    hi: float
    dist: str = 'normal'            # normal, uniform or skewed
    source: str = ''
    mean: Optional[float] = None    # None = the middle of the limits
    sigmas: float = 3.0             # the limits stand this many standard deviations from the middle
    unit: Optional[str] = None      # None = the unit of the stack
    id: str = ''


_rows = {}


def load_process(path=None):
    """the rows of process.json as a dict"""
    path = path or PROCESS
    if path not in _rows:
        if not os.path.exists(path):
            raise ToleranceError(f'{path} is not there yet. Use Stack(..., process="your file.json") or limits by hand.')
        with open(path, encoding='utf-8-sig') as f:
            _rows[path] = json.load(f)['rows']
    return _rows[path]


def process(id, path=None):
    """one row of process.json as a Tol. A wrong id stops and lists similar ones"""
    rows = path if isinstance(path, dict) else load_process(path)
    if id not in rows:
        words = [w for w in re.split(r'[^a-z0-9]+', id.lower()) if len(w) > 2]
        near = difflib.get_close_matches(id, rows, 6, 0.5)
        near += [k for k in rows if k not in near and any(w in k.lower() for w in words)]
        raise ToleranceError(f'No row "{id}" in the process table. '
                             + ('Similar: ' + ', '.join(near[:10]) if near else 'It has: ' + ', '.join(sorted(rows)[:40])))
    r = rows[id]
    if r.get('lo') is None or r.get('hi') is None:
        raise ToleranceError(f'Row "{id}" of the process table has no limits lo and hi.')
    mean = r.get('mean')
    return Tol(float(r['lo']), float(r['hi']), r.get('dist') or 'normal', r.get('source') or '',
               None if mean is None else float(mean), float(r.get('sigmas') or 3), r.get('unit') or None, id)


class _Error:
    """one error: turns a number u between 0 and 1 into an error (u = 0.5 is the median)"""

    def __init__(self, tol, name):
        lo, hi, mid = tol.lo, tol.hi, (tol.lo + tol.hi) / 2
        if not (math.isfinite(lo) and math.isfinite(hi)) or lo > hi:
            raise ToleranceError(f'{name}: the limits {lo} to {hi} are not in order (lo first, then hi).')
        if tol.dist not in ('normal', 'uniform', 'skewed'):
            raise ToleranceError(f'{name}: dist "{tol.dist}" is not normal, uniform or skewed.')
        if not tol.sigmas > 0:
            raise ToleranceError(f'{name}: sigmas must be more than 0.')
        self.lo, self.hi, self.note = lo, hi, ''
        w = hi - lo
        mean = mid if tol.mean is None else tol.mean
        off = abs(mean - mid) > 0.01 * w + 1e-12
        if w == 0:
            self.kind, self.mean, self.sd = 'fixed', lo, 0.0
        elif tol.dist == 'uniform':
            self.kind, self.mean, self.sd = 'uniform', mid, w / math.sqrt(12)
            if off:
                self.note = f'{name}: uniform always has its mean in the middle ({mid:g}), the given mean {mean:g} is not used.'
        elif tol.dist == 'normal' and not off:
            self.kind, self.mean, self.sd = 'normal', mid, w / (2 * tol.sigmas)
        else:
            m = (mean - lo) / w
            if not 0 < m < 1:
                raise ToleranceError(f'{name}: the mean {mean:g} must lie between the limits {lo:g} and {hi:g}, not on them. '
                                     'Leave it out for the middle.')
            # beta curve: stays inside the limits, has exactly this mean, and its highest point is not outside
            n = max(m * (1 - m) * (2 * tol.sigmas) ** 2 - 1, 1 / m, 1 / (1 - m))
            self.a, self.b = m * n, (1 - m) * n
            self.kind, self.mean, self.sd = 'skewed', mean, w * math.sqrt(m * (1 - m) / (n + 1))
            if tol.dist == 'normal':
                self.note = f'{name}: the mean {mean:g} is not in the middle of the limits, so a skewed curve is used.'

    def at(self, u):
        if self.kind == 'fixed':
            return np.full(np.shape(u), self.lo)
        if self.kind == 'uniform':
            return self.lo + (self.hi - self.lo) * u
        if self.kind == 'normal':
            return self.mean + self.sd * special.ndtri(u)
        grid = np.sin(np.linspace(0, math.pi / 2, 20001)) ** 2       # a table is 10 times faster and exact enough
        return self.lo + (self.hi - self.lo) * np.interp(u, grid, special.betaincinv(self.a, self.b, grid))


RATIO = {'%': 0.01, 'mm/mm': 1.0, 'mm/m': 1e-3, 'um/m': 1e-6}
SAME = {'um': ('mm', 1e-3), 'µm': ('mm', 1e-3), 'μm': ('mm', 1e-3), 'degree': ('deg', 1.0), 'degrees': ('deg', 1.0),
        '°': ('deg', 1.0), 'arcmin': ('deg', 1 / 60), 'rad': ('deg', 180 / math.pi)}


# ---------------------------------------------------------------- the stack

class Stack:
    """a chain of sizes. need = (smallest, largest) allowed result, None for a side without a limit"""

    def __init__(self, name, need=(None, None), unit='mm', process=None, samples=SAMPLES, seed=SEED):
        self.name, self.unit, self.process, self.samples, self.seed = name, unit, process, int(samples), seed
        self.need = (-math.inf if need[0] is None else float(need[0]), math.inf if need[1] is None else float(need[1]))
        if self.need[0] > self.need[1]:
            raise ToleranceError(f'{name}: need {need} is not in order.')
        self.items, self.circles, self.f, self._result = [], [], None, None

    def add(self, name, nominal, tol, gain=1.0, share=None, length=None, mean=None, sigmas=None, unit=None):
        """one size with its error.

        tol     id of process.json, or (lo, hi, dist, source), or what a helper returns
        gain    how much the result moves per unit of this size: +1, -1, or a lever ratio (not for chain)
        share   errors with the same key are ONE error, for example the shrinkage of one print.
                '-key' = the same error the other way round (too much plastic: walls thicker, holes smaller)
        length  for errors in % or mm/m: the size they belong to (default: nominal). For an angle: the lever, result in mm
        mean, sigmas   replace the values of the row
        unit    unit of this size if it is not that of the stack, for example 'deg' in a chain
        """
        if any(c.name == name for c in self.items):
            raise ToleranceError(f'{self.name}: "{name}" is there twice. Give every size its own name.')
        if isinstance(tol, str):
            t = process(tol, self.process)
        elif isinstance(tol, (int, float)):
            t = Tol(-abs(tol), abs(tol))
        else:
            t = Tol(*tol)
        t = t._replace(**{k: v for k, v in (('mean', mean), ('sigmas', sigmas)) if v is not None})
        tu, factor = SAME.get(t.unit, (t.unit, 1.0))
        own = unit or self.unit
        if tu in RATIO:
            factor = RATIO[tu] * (nominal if length is None else length)
            if factor == 0:
                raise ToleranceError(f'{name}: the error is in {tu}, so give length=.')
        elif tu == 'deg' and length is not None:
            factor *= math.radians(length)
        elif tu and unit is None:
            own = tu
        elif tu and tu != own:
            raise ToleranceError(f'{name}: the error is in {tu}, the size in {own}.')
        key, flip = (name, False) if not share else (share.lstrip('-'), share.startswith('-'))
        self.items.append(SimpleNamespace(name=name, nominal=float(nominal), tol=t, err=_Error(t, name), factor=factor,
                                          gain=float(gain), share=key if share else None, key=('share ' if share else 'own ') + key,
                                          flip=flip, unit=own))
        self._result = None
        return self

    def add_position(self, name, t, source='', bonus=0.0):
        """true position with diameter t in both directions, for chain: the function finds the shift of the center in
        d['<name> x'] and d['<name> y']. The center stays inside the circle. bonus = extra from the M sign"""
        one = position(t, source, bonus)
        self.add(name + ' x', 0, one).add(name + ' y', 0, one)
        self.circles.append((name + ' x', name + ' y', one.hi))
        return self

    def chain(self, function):
        """for mechanisms: function(d) gets a dict name -> array of real sizes and returns the array of results.
        Write it with numpy (np.sin, np.where, no if). Where the mechanism does not close, return nan"""
        self.f, self._result = function, None
        return self

    # ---- the calculation

    def _value(self, sizes):
        if self.f is None:
            return sum(c.gain * sizes[c.name] for c in self.items)
        sizes = self._round(sizes)
        shape = np.shape(next(iter(sizes.values())))
        with np.errstate(all='ignore'):
            return np.broadcast_to(np.asarray(self.f(sizes), float), shape)

    def _round(self, sizes):
        """brings centers from add_position that lie outside their circle back onto it"""
        sizes = dict(sizes)
        for x, y, r in self.circles:
            k = np.minimum(1.0, r / np.maximum(np.hypot(sizes[x], sizes[y]), 1e-12))
            sizes[x], sizes[y] = sizes[x] * k, sizes[y] * k
        return sizes

    def _box(self, t, groups):
        """t (n rows, one column per independent error, 0 to 1): sizes between their limits"""
        d = {}
        for c in self.items:
            x = t[:, groups.index(c.key)]
            x = 1 - x if c.flip else x
            d[c.name] = c.nominal + c.factor * (c.err.lo + (c.err.hi - c.err.lo) * x)
        return d

    def _search(self, groups, sign, start):
        """largest value of sign * result inside the limits: corners, random points, then step by step uphill"""
        n = len(groups)
        rng = np.random.default_rng([self.seed, n])
        if n <= 12:
            pool = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(float)
        else:
            pool = rng.integers(0, 2, (8192, n)).astype(float)
        pool = np.vstack([np.full((1, n), 0.5), start[None], 1 - start[None], pool, rng.random((8192, n))])

        def val(t):
            v = sign * self._value(self._box(t, groups))
            return np.where(np.isfinite(v), v, -np.inf)
        v = val(pool)
        best_v, best_t = -np.inf, pool[0]
        for i in np.argsort(-v)[:6]:
            t, b, step = pool[i].copy(), v[i], 0.25
            for _ in range(300):
                tries = np.repeat(t[None], 4 * n, 0)
                for k in range(n):
                    tries[4 * k:4 * k + 4, k] = 0, 1, max(t[k] - step, 0), min(t[k] + step, 1)
                w = val(tries)
                j = int(np.argmax(w))
                if w[j] > b + 1e-12:
                    t, b = tries[j], w[j]
                elif step < 1e-4:
                    break
                else:
                    step /= 2
            if b > best_v:
                best_v, best_t = b, t
        return float(sign * best_v), best_t

    def run(self):
        """all results, see the list in result()"""
        if not self.items:
            raise ToleranceError(f'{self.name}: nothing added yet.')
        lin = self.f is None
        for c in self.items:
            if lin and c.unit != self.unit and c.gain == 1:
                raise ToleranceError(f'{self.name}: "{c.name}" is in {c.unit}, the result in {self.unit}. Give gain= or length=.')
            if not lin and c.gain != 1:
                raise ToleranceError(f'{self.name}: gain does not work together with chain, put it into the function ("{c.name}").')
        notes = [c.err.note for c in self.items if c.err.note]
        if lin and self.circles:
            notes.append('add_position without chain: x and y count as a square, the worst case is a little too large.')
        notes += [f'{c.name}: figure without a source.' for c in self.items if not c.tol.source]
        groups = list(dict.fromkeys(c.key for c in self.items))

        # nominal, mean and how much each size moves the result
        one = {c.name: np.array([c.nominal]) for c in self.items}
        nominal = float(self._value(one)[0])
        mid = {c.name: np.array([c.nominal + c.factor * c.err.mean]) for c in self.items}
        gains = {}
        for c in self.items:
            if lin:
                gains[c.name] = c.gain
            else:
                h = 0.5 * abs(c.factor) * c.err.sd or 1e-4
                up, down = (float(self._value({**mid, c.name: mid[c.name] + s * h})[0]) for s in (1, -1))
                gains[c.name] = (up - down) / (2 * h)
        slope = {g: 0.0 for g in groups}                # signed standard deviation each independent error gives the result
        for c in self.items:
            slope[c.key] += gains[c.name] * c.factor * c.err.sd * (-1 if c.flip else 1)
        r = SimpleNamespace(name=self.name, unit=self.unit, need=self.need, nominal=nominal, gains=gains)
        r.rss_mean = float(self._value(mid)[0])
        r.rss_sd = math.sqrt(sum(s * s for s in slope.values()))
        r.rss = (r.rss_mean - 3 * r.rss_sd, r.rss_mean + 3 * r.rss_sd)

        # worst case
        if lin:
            ends = {g: [0.0, 0.0] for g in groups}
            for c in self.items:
                a, b = c.gain * c.factor * c.err.lo, c.gain * c.factor * c.err.hi
                a, b = (b, a) if c.flip else (a, b)
                ends[c.key][0] += a
                ends[c.key][1] += b
            up = np.array([float(e[1] > e[0]) for e in ends.values()])
            r.worst = (nominal + sum(min(e) for e in ends.values()), nominal + sum(max(e) for e in ends.values()))
            t_lo, t_hi = 1 - up, up
        else:
            start = np.array([float(slope[g] > 0) for g in groups])
            lo, t_lo = self._search(groups, -1, 1 - start)
            hi, t_hi = self._search(groups, 1, start)
            r.worst = (lo, hi)
        r.worst_at = tuple({k: float(v[0]) for k, v in (self._box if lin else lambda *a: self._round(self._box(*a)))(t[None], groups).items()} for t in (t_lo, t_hi))

        # Monte Carlo. The same name gives the same random numbers in every stack, so two versions compare well
        u = {g: np.random.default_rng([self.seed, zlib.crc32(g.encode())]).random(self.samples) for g in groups}
        sizes = {}
        for c in self.items:
            q = np.clip(u[c.key], 1e-12, 1 - 1e-12)
            sizes[c.name] = c.nominal + c.factor * c.err.at(1 - q if c.flip else q)
        y = np.array(self._value(sizes), float)
        ok = np.isfinite(y)
        good = y[ok]
        if not good.size:
            raise ToleranceError(f'{self.name}: the function gives no number for any set of parts.')
        eps = 1e-9
        pc = 100.0 / self.samples
        r.samples, r.values = self.samples, good
        r.broken = pc * int((~ok).sum())
        r.below = pc * int((good < self.need[0] - eps).sum())
        r.above = pc * int((good > self.need[1] + eps).sum())
        r.outside = r.below + r.above + r.broken
        r.mean, r.sd = float(good.mean()), float(good.std())
        r.usual = tuple(float(q) for q in np.percentile(good, (0.135, 99.865)))
        if r.broken:
            notes.append(f'In {r.broken:.3g} % of the sets the mechanism does not close. They count as outside.')
        if not lin and r.sd > 0 and (abs(r.sd - r.rss_sd) > 0.1 * r.sd or abs(r.mean - r.rss_mean) > 0.2 * r.sd):
            notes.append('The mechanism is not linear here: use the Monte Carlo figures, not the root sum square.')

        # share of the variance
        r.sensitivity = []
        for g in groups:
            if lin:
                p = slope[g] ** 2 / r.rss_sd ** 2 if r.rss_sd else 0.0
            else:                                       # variance of the mean result over 50 slices of this error
                k = (u[g][ok] * 50).astype(int)
                n = np.bincount(k, minlength=50)
                m = np.bincount(k, good, 50) / np.maximum(n, 1)
                v = float((n * (m - r.mean) ** 2).sum() / n.sum()) - r.sd ** 2 * 49 / n.sum()
                p = max(v, 0.0) / r.sd ** 2 if r.sd > 0 else 0.0
            names = [c.name for c in self.items if c.key == g]
            r.sensitivity.append((g.split(' ', 1)[1], float(100 * p), names))
        r.sensitivity.sort(key=lambda s: -s[1])
        r.fits = (r.worst[0] >= self.need[0] - eps and r.worst[1] <= self.need[1] + eps and not r.broken)
        # a normal curve goes a little past its limits, so "fits at the worst case" can still show a few in 100,000
        r.verdict = ('fits, also at the worst case' if r.fits and r.outside <= 0.3 else
                     'fits in practice' if r.outside <= 0.3 else 'tight' if r.outside <= 5 else 'does not fit')
        if self.need == (-math.inf, math.inf):
            r.verdict = 'no limit given'
        r.notes = notes
        self._result = r
        return r

    @property
    def result(self):
        """.nominal .worst (lo, hi) .worst_at (sizes at lo, sizes at hi) .rss (lo, hi) .rss_sd .mean .sd
        .usual (lo, hi: 99.73 % of all sets) .outside .below .above .broken (percent) .sensitivity [(name, percent, members)]
        .gains {name: gain} .fits .verdict .notes .values (all samples)"""
        return self._result or self.run()

    # ---- pages, tables, picture

    def need_text(self):
        lo, hi = self.need
        if lo == -math.inf and hi == math.inf:
            return 'no limit'
        if hi == math.inf:
            return f'{lo:g} or more'
        return f'{hi:g} or less' if lo == -math.inf else f'{lo:g} to {hi:g}'

    def outside_text(self):
        p = self.result.outside
        return f'under {300 / self.samples:.2g} %' if p == 0 else f'{p:.2g} %' if p < 10 else f'{p:.0f} %'

    def csv_rows(self):
        """one dict per size, for write_csv"""
        r, rows = self.result, []
        part = {s[0]: s[1] for s in r.sensitivity}
        for c in self.items:
            key = c.key.split(' ', 1)[1]
            lo, hi = sorted((c.factor * c.err.lo, c.factor * c.err.hi))
            rows.append(dict(stack=self.name, size=c.name, nominal=c.nominal, unit=c.unit, error_lo=round(lo, 5), error_hi=round(hi, 5),
                             curve=c.err.kind, gain=round(r.gains[c.name], 5), shared=('-' if c.flip else '') + key if c.share else '',
                             share_of_spread_percent=round(part[key], 2), id=c.tol.id, source=c.tol.source or 'NO SOURCE'))
        return rows

    def summary(self):
        """the whole stack as one dict, for write_csv"""
        r = self.result
        d = dict(stack=self.name, unit=self.unit, need=self.need_text(), nominal=r.nominal, worst_lo=r.worst[0], worst_hi=r.worst[1],
                 rss_lo=r.rss[0], rss_hi=r.rss[1], usual_lo=r.usual[0], usual_hi=r.usual[1], outside_percent=r.outside,
                 verdict=r.verdict, biggest=r.sensitivity[0][0], biggest_percent=r.sensitivity[0][1])
        return {k: round(v, 4) if isinstance(v, float) else v for k, v in d.items()}

    def markdown(self, digits=3):
        r, n = self.result, lambda v: f'{v:.{digits}f}'
        span = lambda p: f'{n(p[0])} to {n(p[1])}'
        out = [f'### {self.name}', '',
               f'**{r.verdict[0].upper() + r.verdict[1:]}.** Needed: {self.need_text()} {self.unit}. Outside: {self.outside_text()} (calculated).', '',
               '| Result | ' + self.unit + ' |', '|---|---|', f'| As drawn | {n(r.nominal)} |', f'| Worst case | {span(r.worst)} |',
               f'| Root sum square, 3 sigma | {span(r.rss)} |', f'| Monte Carlo, 99.7 % of {self.samples:,} sets | {span(r.usual)} |', '',
               '| Size | Drawn | Error | Curve | Gain | Share of the spread | Source |', '|---|---|---|---|---|---|---|']
        part, seen = {s[0]: s[1] for s in r.sensitivity}, set()
        order = {s[0]: i for i, s in enumerate(r.sensitivity)}
        for c in sorted(self.items, key=lambda c: order[c.key.split(' ', 1)[1]]):
            key = c.key.split(' ', 1)[1]
            lo, hi = sorted((c.factor * c.err.lo, c.factor * c.err.hi))
            p = f'with the line above ({key})' if c.key in seen else f'{part[key]:.1f} %' + (f' (common error: {key})' if c.share else '')
            seen.add(c.key)
            src = ', '.join(x for x in (f'`{c.tol.id}`' if c.tol.id else '', c.tol.source or 'NO SOURCE') if x).replace('|', '/')
            out.append(f'| {c.name} | {c.nominal:g} {c.unit} | {lo:+.{digits}f} to {hi:+.{digits}f} | {c.err.kind} | {r.gains[c.name]:+.3g} | {p} | {src} |')
        if r.notes:
            out += [''] + [f'- {x}' for x in r.notes]
        return '\n'.join(out) + '\n'

    def picture(self, path):
        """histogram with the limits, PNG or SVG"""
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure
        r = self.result
        ink, grey, blue, red = '#191919', '#666666', '#257de0', '#dc3c3d'
        lim = [x for x in self.need if math.isfinite(x)]
        a, b = min([r.values.min()] + lim), max([r.values.max()] + lim)
        pad = 0.08 * (b - a) or 0.01
        a, b = a - pad, b + pad
        # edges start on a limit, so that no bar is half inside
        w = max((r.values.max() - r.values.min()) / 60, (b - a) / 400)
        first = (lim[0] if lim else a)
        edges = first + w * np.arange(math.floor((a - first) / w), math.ceil((b - first) / w) + 1)
        if len(lim) == 2 and edges[0] < lim[1] < edges[-1]:
            edges = np.unique(np.append(edges, lim[1]))
        h, _ = np.histogram(r.values, edges)
        mid = (edges[1:] + edges[:-1]) / 2
        h = h / np.diff(edges)                          # density, one bar can be narrower at the limit
        keep = h > 0
        out = (mid < self.need[0]) | (mid > self.need[1])
        fig = Figure(figsize=(8, 4.2), facecolor='white')
        FigureCanvasAgg(fig)
        ax = fig.add_axes([0.05, 0.15, 0.9, 0.6])
        ax.bar(mid[keep], h[keep], np.diff(edges)[keep], color=np.where(out, red, blue)[keep], edgecolor='white', linewidth=0.5)
        top = h.max()
        ax.set_ylim(0, top * 1.22)
        ax.set_xlim(a, b)
        for x, word in zip(self.need, ('at least', 'at most')):
            if math.isfinite(x):
                ax.plot([x, x], [0, top * 1.08], color=ink, lw=1.5)
                side = 'left' if (x - a) < 0.15 * (b - a) else 'right' if (b - x) < 0.15 * (b - a) else 'center'
                ax.text(x, top * 1.1, f'{word} {x:g}', ha=side, va='bottom', color=ink, fontsize=10)
        ax.set_yticks([])
        for s in ('left', 'right', 'top'):
            ax.spines[s].set_visible(False)
        ax.spines['bottom'].set_color('#c4c4c4')
        ax.tick_params(colors=grey, labelsize=10)
        ax.set_xlabel(f'Result in {self.unit}. Higher bar = more hands. Calculated, not measured', color=grey, fontsize=10)
        fig.text(0.05, 0.93, self.name, fontsize=13, fontweight='bold', color=ink, va='center')
        line = f'Drawn {r.nominal:.3f}. Usual {r.usual[0]:.3f} to {r.usual[1]:.3f} (99.7 %). Worst case {r.worst[0]:.3f} to {r.worst[1]:.3f}.'
        if lim:
            line += f' Outside the limits{" (red)" if r.below + r.above else ""}: {self.outside_text()}'
        fig.text(0.05, 0.86, line, fontsize=10, color=grey, va='center')
        fig.savefig(path, dpi=130)
        return path

    def save(self, folder, file=None):
        """writes <file>.md, <file>.csv and <file>.png, returns the result"""
        os.makedirs(folder, exist_ok=True)
        base = os.path.join(folder, file or re.sub(r'[^a-z0-9]+', '_', self.name.lower()).strip('_'))
        self.picture(base + '.png')
        with open(base + '.md', 'w', encoding='utf-8', newline='\n') as f:
            f.write(self.markdown() + f'\n![{self.name}]({os.path.basename(base)}.png)\n')
        write_csv(base + '.csv', self.csv_rows())
        return self.result


def write_csv(path, rows):
    """rows = list of dicts, for example [s.summary() for s in stacks] or s.csv_rows()"""
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return path


# ---------------------------------------------------------------- helpers. Those that return a Tol go straight into add()

def layer_steps(height, layer=0.2, bottom=0.0, first=None):
    """a height above the print bed becomes whole layers: a layer is printed when its middle lies below the drawn top.
    Gives .printed (the real height, use it as nominal), .error (printed minus drawn) and .layers.
    bottom = lower face when the size is the distance of two faces, first = first layer when it is not as thick as the others"""
    first = layer if first is None else first

    def z(h):
        if h <= first / 2 + 1e-9:
            return 0.0, 0
        n = max(math.ceil((h - first) / layer - 0.5 - 1e-6), 0)
        return first + n * layer, n + 1
    (top, n), (low, m) = z(height), z(bottom)
    return SimpleNamespace(printed=round(top - low, 6), error=round(top - low - (height - bottom), 6), layers=n - m)


def layer_any(layer=0.2):
    """the rounding to whole layers when height, layer or position of the part are not fixed yet: half a layer up or down"""
    return Tol(-layer / 2, layer / 2, 'uniform', f'rounding to whole layers of {layer:g} mm')


def hole_offset(d, tol=None, segments=None, small=None, correction=0.0, process_file=None):
    """error of the diameter of a hole printed standing up (axis across the layers), a Tol.
    tol         row id of process.json or (lo, hi, dist, source). Without it: -0.15 to +0.05, as in our fit reports
    small       extra undersize of holes under 4 mm, per mm of diameter below 4. 0.02 without tol, else 0
    segments    number of straight sides when the hole comes from a coarse STL
    correction  X-Y hole compensation of the slicer. It works on each side, so the hole grows by twice the value"""
    if tol is None:
        t = Tol(-0.15, 0.05, 'normal', OURS + ', the limits used in bom/fit')
    else:
        t = process(tol, process_file) if isinstance(tol, str) else Tol(*tol)
    small = (0.02 if tol is None else 0.0) if small is None else small
    move = 2 * correction - small * max(0.0, 4.0 - d)
    if segments:
        move -= d * (1 - math.cos(math.pi / segments))
    return t._replace(lo=t.lo + move, hi=t.hi + move, mean=None if t.mean is None else t.mean + move)


def position(t, source='', bonus=0.0):
    """true position with diameter t: error of the hole center in ONE direction, a Tol. bonus = extra from the M sign.
    For both directions in a mechanism use Stack.add_position"""
    r = (t + bonus) / 2
    return Tol(-r, r, 'normal', source or f'true position {t:g}')


def play(hole, pin, source='play'):
    """a pin or screw somewhere in its larger hole: shift of the middle in one direction, a Tol (0 if there is no air)"""
    c = max(hole - pin, 0.0) / 2
    return Tol(-c, c, 'uniform', source)


def angle_over(length, dev=None):
    """tilt in degrees from an error across a length. angle_over(60, 0.1) = 0.0955. Without dev: degrees per mm, use it as gain"""
    return math.degrees(1 / length) if dev is None else math.degrees(math.atan(dev / length))


# growth per K in millionths: (low, usual, high)
MATERIALS = {
    'aluminum': (23.6, 23.6, 23.6),         # _media_in/research/drive/frame.md, chapter 4
    'steel': (11.7, 11.7, 11.7),            # same
    'PET-CF flat': (20.0, 24.0, 27.0),      # in the layer. Stand-in: printed PETG with 30 % glass, Materials 2022, 15, 2764. None found for PET-CF
    'PET-CF up': (63.0, 70.0, 74.0),        # across the layers, same source, same warning
}


def expansion(length, pair, dT):
    """how much more the first material grows than the second, in mm. pair = ('PET-CF flat', 'steel'), or one material alone.
    A material is a name of MATERIALS or a number in millionths per K. dT = one number gives a number,
    dT = (coldest, warmest) minus the temperature of assembly gives a Tol with the spread of the materials"""
    def growth(m):
        if isinstance(m, str):
            if m not in MATERIALS:
                raise ToleranceError(f'No material "{m}". There are: {", ".join(MATERIALS)}. Or give millionths per K.')
            return MATERIALS[m]
        return (m, m, m)
    pair = (pair,) if isinstance(pair, (str, int, float)) else tuple(pair)
    a, b = growth(pair[0]), growth(pair[1]) if len(pair) > 1 else (0, 0, 0)
    if isinstance(dT, (int, float)):
        return length * (a[1] - b[1]) * 1e-6 * dT
    ends = [length * (i - j) * 1e-6 * t for i in a for j in b for t in dT]
    return Tol(min(ends), max(ends), 'uniform', f'heat, {" against ".join(map(str, pair))}, {dT[0]:g} to {dT[1]:g} K, see MATERIALS in stack.py')


def settle(ridges, pressed=(0.1, 0.5), source=''):
    """rough faces under a screw get flatter: the pack of parts becomes thinner, a Tol with values below 0.
    ridges = height from valley to peak of every face that is pressed, in mm. pressed = part of that height that is lost"""
    total = sum(ridges)
    return Tol(-total * pressed[1], -total * pressed[0], 'uniform', source or OURS + f', {pressed[0]:.0%} to {pressed[1]:.0%} of the ridges go flat')


def preload_loss(settled, k_screw, k_parts):
    """newton of clamp force lost when the pack gets thinner by settled (mm). Stiffness of screw and of the clamped parts in N/mm"""
    return abs(settled) / (1 / k_screw + 1 / k_parts)
