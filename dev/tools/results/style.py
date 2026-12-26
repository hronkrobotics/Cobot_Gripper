"""One look for all charts: a card with its own background, made twice, for the light and the dark look of GitHub.

A chart function gets a Theme T and gives back a figure. All sizes are points on a card that is 440 wide. On a phone the card is about 350 wide,
so 14 points become 11 pixels: never use smaller text than T.SMALL. The text under the title has two lines at most.

    def draw(T):
        fig, ax = T.card('What the chart shows, as a sentence', 'unit, load, what the dots are', plot=260, left=60, bottom=46)
        T.line(ax, x, y, T.rail, 'OLGA Rail')
        T.limit(ax, 100, 'limit 100 N')
        return fig

    T.dot_rows(...)  one line per row, a dot per value, the lowest one big, against a limit       margins, checks
    T.bar_rows(...)  one bar per row, the value at its end                                        amounts, effects (also below zero)
    T.card(...)      an empty card for everything else                                            curves, maps, ranges

Colors: T.link, T.rail for the two hands, T.same for a third thing, T.gray for "the others", T.limit_ink for limits. The first three were checked with a
color blindness program on both backgrounds. A hand never changes its color. Text is T.ink or T.soft, never the color of a hand.
"""
import contextlib
import io
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                        # noqa: E402
import numpy as np                                                     # noqa: E402
from matplotlib.font_manager import FontProperties                     # noqa: E402
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle    # noqa: E402
from matplotlib.path import Path                                       # noqa: E402
from matplotlib.textpath import TextPath                               # noqa: E402

LOOK = {                                                               # from dev/site/css/site.css. The font is the one of the other plots in the repository
    'light': dict(surface='#f6f4ef', edge='#dcd8ce', ink='#1b1d1f', soft='#514e47', grid='#e3dfd6', rule='#b3aea3', link='#b8410f', rail='#1c62b8', same='#067a50', gray='#a39e93', zone='#e9e5dc'),
    'dark': dict(surface='#1d1c1a', edge='#3a3833', ink='#ebe8e1', soft='#b9b4a9', grid='#33312d', rule='#5d5951', link='#d9682c', rail='#4f8fe0', same='#3fa386', gray='#7b766c', zone='#2b2926'),
}
W, PAD = 440.0, 18.0


def width(t, size, bold=False):
    return TextPath((0, 0), t, size=size, prop=FontProperties(family='DejaVu Sans', weight='bold' if bold else 'normal')).get_extents().width if t.strip() else 0.0


def wrap(t, size, room, bold=False):
    out = []
    t = re.sub(r'(\d) (?=(mm|N|MPa|A|V|W|s|ms|kg|g|°C|%)\b)', '\\1\u00a0', t)       # a number stays with its unit
    t = t.replace('N m', 'N\u00a0m')
    for w in t.split(' '):
        if out and width(out[-1] + ' ' + w, size, bold) <= room:
            out[-1] += ' ' + w
        else:
            out.append(w)
    return out


class Theme:
    SMALL, TEXT, TITLE = 14.0, 14.5, 16.5
    W, PAD = W, PAD

    def __init__(self, mode, tag=''):
        self.mode, self.tag = mode, tag                                # tag = words over the title, for a result that is not final
        for k, v in LOOK[mode].items():
            setattr(self, k, v)
        self.limit_ink = self.ink
        self.hand = {'link': self.link, 'rail': self.rail, '': self.same}

    @contextlib.contextmanager
    def on(self):
        rc = {'font.family': 'DejaVu Sans', 'font.size': self.SMALL, 'text.color': self.ink, 'axes.labelcolor': self.soft, 'axes.edgecolor': self.rule, 'xtick.color': self.soft, 'ytick.color': self.soft, 'axes.facecolor': 'none',
              'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': self.grid, 'grid.linewidth': 1.0, 'axes.axisbelow': True, 'xtick.major.size': 0, 'ytick.major.size': 0, 'lines.linewidth': 2.0,
              'lines.solid_capstyle': 'round', 'lines.solid_joinstyle': 'round', 'legend.frameon': False, 'svg.fonttype': 'path', 'svg.hashsalt': 'olga', 'figure.dpi': 72, 'path.simplify': True}
        with plt.rc_context(rc):
            yield
        plt.close('all')

    # ---- the card
    def card(self, title, sub='', plot=240, left=PAD, right=PAD, bottom=PAD, top=14):
        """empty chart: plot = height of the plot, left and bottom = room for the numbers of the axes. Gives (fig, ax)"""
        a, b = wrap(title, self.TITLE, W - 2 * PAD, True), wrap(sub, self.SMALL, W - 2 * PAD)
        tag = self.tag
        if len(b) > 2:
            print(f'More than two lines under the title, make it shorter: "{title}": "{sub}"')
        head = PAD + 22 * len(a) + (4 + 19 * len(b) if b else 0) + (24 if tag else 0)
        H = head + top + plot + bottom
        fig = plt.figure(figsize=(W / 72, H / 72))
        fig.patch.set_alpha(0)
        fig.patches.append(FancyBboxPatch((1, 1), W - 2, H - 2, boxstyle='round,pad=0,rounding_size=10', fc=self.surface, ec=self.edge, lw=1, transform=None, figure=fig, zorder=-10))
        y = H - PAD - 13
        put = lambda t, y, **k: fig.text(PAD / W, y / H, t, ha='left', va='baseline', **k)
        if tag:
            put(tag, y, fontsize=self.SMALL, fontweight='bold', color=self.soft)
            y -= 24
        for t in a:
            put(t, y, fontsize=self.TITLE, fontweight='bold', color=self.ink)
            y -= 22
        y -= 2
        for t in b:
            put(t, y, fontsize=self.SMALL, color=self.soft)
            y -= 19
        ax = fig.add_axes([left / W, bottom / H, (W - left - right) / W, plot / H])
        return fig, ax

    def svg(self, fig):
        f = io.StringIO()
        fig.savefig(f, format='svg', metadata={'Date': None, 'Creator': None})
        t = f.getvalue()
        t = re.sub(r'<\?xml.*?\?>\s*|<!DOCTYPE.*?>\s*|<!--.*?-->\s*|<metadata>.*?</metadata>\s*', '', t, flags=re.S)
        t = re.sub(r'\n\s*', '\n', t)
        return re.sub(r'(scale\([^)]*\))|(\d+\.\d{2})\d+', lambda m: m[1] or m[2], t)       # two decimals are enough, but not for the scale of the letters

    # ---- marks
    def dots(self, ax, x, y, color, size=9, z=4, **k):
        """round marks with a ring in the color of the card, so they stay apart where they overlap"""
        return ax.scatter(x, y, s=(size + 2) ** 2, color=color, edgecolor=self.surface, linewidth=2, zorder=z, clip_on=False, **k)

    def line(self, ax, x, y, color, name='', at=-1, shift=(8, 0), ha='left', va='center', **k):
        """a line with its name beside point number at. The name is ink, a dot shows the color"""
        ax.plot(x, y, color=color, zorder=3, **k)
        if name:
            self.dots(ax, [x[at]], [y[at]], color)
            ax.annotate(name, (x[at], y[at]), xytext=shift, textcoords='offset points', ha=ha, va=va, color=self.ink, fontsize=self.SMALL, zorder=6, annotation_clip=False)

    def limit(self, ax, v, name, axis='y', at=1.0, ha='right', va='bottom'):
        """dashed line with its name and number. at = place along the line, 0 to 1"""
        k = dict(color=self.limit_ink, lw=1.5, ls=(0, (6, 4)), zorder=2.5)
        if axis == 'y':
            ax.axhline(v, **k)
            ax.annotate(name, (at, v), xycoords=('axes fraction', 'data'), xytext=(0, 5 if va == 'bottom' else -5), textcoords='offset points', ha=ha, va=va, fontsize=self.SMALL, color=self.ink, zorder=6)
        else:
            ax.axvline(v, **k)
            ax.annotate(name, (v, at), xycoords=('data', 'axes fraction'), xytext=(6 if ha == 'left' else -6, 0), textcoords='offset points', ha=ha, va=va, fontsize=self.SMALL, color=self.ink, zorder=6)

    def names(self, ax, y, name, right, x0=0.0):
        """the two texts over a row: name on the left, value on the right in bold"""
        ax.annotate(name, (x0, y), xycoords=('axes fraction', 'data'), xytext=(0, 0), textcoords='offset points', ha='left', va='baseline', fontsize=self.TEXT, color=self.ink, annotation_clip=False)
        if right:
            word, _, value = right.rpartition(' ')
            if width(name, self.TEXT) + width(word, self.SMALL) + width(value, self.TEXT, True) + 13 > W - 2 * PAD:
                print(f'Too long for one line, give it a shorter name: "{name}", "{word}"')
                word = ''
            ax.annotate(value, (1, y), xycoords=('axes fraction', 'data'), ha='right', va='baseline', fontsize=self.TEXT, fontweight='bold', color=self.ink, annotation_clip=False)
            ax.annotate(word, (1, y), xycoords=('axes fraction', 'data'), xytext=(-width(value, self.TEXT, True) - 7, 0), textcoords='offset points', ha='right', va='baseline', fontsize=self.SMALL, color=self.soft, annotation_clip=False)

    # ---- finished forms
    def dot_rows(self, title, sub, rows, color, limit=1.0, limit_name='1 = our limit', zone='over', xmax=4.0, ticks=None, worst=min, unit='', form='{:g}', axis_name='', side=''):
        """rows = [(name, [values], 'words value')]. The worst value is a big dot in the color of the hand, the others are small and gray. Values over xmax are not drawn, so say that in sub.
        zone = word on the bad side of the limit. side = 'right' puts the name of the limit to the right of it"""
        R, n = 46.0, len(rows)
        fig, ax = self.card(title, sub, plot=R * n, bottom=62 if axis_name else 42, top=36)
        ax.set_xlim(0, xmax)
        ax.set_ylim(n * R, 0)
        lo = worst is min
        ax.grid(False)
        ax.set_yticks([])
        ticks = np.arange(0, xmax + .01, 1) if ticks is None else ticks
        for i, (name, v, right) in enumerate(rows):
            y = i * R + 33
            self.names(ax, i * R + 18, name, right)
            ax.plot([0, xmax], [y, y], color=self.grid if self.mode == 'dark' else self.edge, lw=1, zorder=1)
            for t in ticks:                                            # lines only beside the dots, never through a name
                ax.plot([t, t], [y - 8, y + 8], color=self.grid if self.mode == 'dark' else self.edge, lw=1, zorder=1)
            if zone:                                                   # shade and limit stay beside the dots too
                ax.add_patch(Rectangle((0 if lo else limit, y - 10), limit if lo else xmax - limit, 20, fc=self.zone, ec='none', zorder=0))
            ax.plot([limit, limit], [y - 10, y + 10], color=self.limit_ink, lw=1.5, ls=(0, (4, 2.5)), solid_capstyle='butt', zorder=2)
            w = worst(v)
            rest = [q for q in v if q != w and q <= xmax]
            self.dots(ax, rest, [y] * len(rest), self.gray, size=6)
            self.dots(ax, [min(w, xmax)], [y], color, size=11, z=5)
        good, bad = dict(ha='left', xytext=(6, 8)), dict(ha='right', xytext=(-6, 8))
        k = dict(xycoords=('data', 'axes fraction'), textcoords='offset points', va='baseline', fontsize=self.SMALL, annotation_clip=False)
        if not lo and side != 'right' or lo and side == 'left':
            good, bad = bad, good
        ax.annotate(limit_name, (limit, 1), color=self.ink, **(good | k))
        if zone:
            ax.annotate(zone, (limit, 1), color=self.soft, **(bad | k))
        ax.set_xticks(ticks)
        ax.set_xticklabels([form.format(t) + unit for t in ax.get_xticks()])
        for q, t in zip(('left', 'right'), (ax.get_xticklabels()[0], ax.get_xticklabels()[-1])):
            t.set_ha(q)
        if axis_name:
            ax.set_xlabel(axis_name, fontsize=self.SMALL, labelpad=6)
        for s in ('left', 'bottom'):
            ax.spines[s].set_visible(False)
        return fig

    def bar_rows(self, title, sub, rows, xmax=None, xmin=0.0, limit=None, limit_name='', form='{:g}'):
        """rows = [(name, value, color)] or [(name, value, color, words for the end)]. name '' keeps the bar close to the one above it (two hands, one question).
        Values below zero go to the left when xmin is below zero"""
        hi = xmax or max([r[1] for r in rows] + [limit or 0]) * 1.02
        tall, y, Y = 0.0, [], []
        for r in rows:
            tall += 26 if r[0] else 0
            Y.append(tall - 8)
            y.append(tall + 9)
            tall += 24
        ends = [r[3] if len(r) > 3 else form.format(r[1]) for r in rows]
        room = max(width(t, self.SMALL) for t in ends) + 10
        fig, ax = self.card(title, sub, plot=tall, right=PAD + room, bottom=PAD, top=30 if limit is not None else 8)
        ax.set_xlim(xmin, hi)
        ax.set_ylim(tall, 0)
        ax.grid(False)
        ax.axis('off')
        per = (hi - xmin) / (W - 2 * PAD - room)                       # data for one point
        end = lambda r: max(min(max(r[1], xmin), hi), 0)
        column = limit is not None and any(end(r) - 3 * per < limit < end(r) + (width(t, self.SMALL) + 12) * per for r, t in zip(rows, ends))    # a number would stand on the limit: then all numbers go into one column at the right
        for r, a, b, t in zip(rows, y, Y, ends):
            if r[0]:
                ax.annotate(r[0], (0, b), xycoords=('axes fraction', 'data'), ha='left', va='baseline', fontsize=self.TEXT, color=self.ink, annotation_clip=False, zorder=6,
                            bbox=dict(fc=self.surface, ec='none', pad=1))      # no line may go through a name
            v = min(max(r[1], xmin), hi)
            if abs(v) > 0:
                self._bar(ax, 0, v if abs(v) >= 2 * per else (2 * per if v > 0 else -2 * per), a, 16, per, r[2])
            ax.annotate(t, (hi if column else max(v, 0) if v >= 0 else v, a), xytext=(7 if v >= 0 else -7, 0), textcoords='offset points', ha='left' if v >= 0 else 'right', va='center', fontsize=self.SMALL, color=self.ink, annotation_clip=False, zorder=6,
                        bbox=dict(fc=self.surface, ec='none', pad=1))
        ax.plot([0, 0], [0, tall], color=self.rule, lw=1, zorder=2)
        if limit is not None:
            for a in y:                                                # only beside the bars, never through a name
                ax.plot([limit, limit], [a - 12, a + 12], color=self.limit_ink, lw=1.5, ls=(0, (4, 2.5)), zorder=4)
            right = (limit - xmin) / (hi - xmin) < .5
            ax.annotate(limit_name, (limit, 0), xytext=(0, 8), textcoords='offset points', ha='left' if right else 'right', va='baseline', fontsize=self.SMALL, color=self.ink, annotation_clip=False)
        return fig

    def _bar(self, ax, x0, x1, y, h, per, color):
        """bar with a round end, straight at the zero line"""
        s = 1 if x1 > x0 else -1
        r, q = min(4 * per, abs(x1 - x0)), 4.0
        a, b = y - h / 2, y + h / 2
        P = [(x0, a), (x1 - s * r, a), (x1, a), (x1, a + q), (x1, b - q), (x1, b), (x1 - s * r, b), (x0, b), (x0, a)]
        C = [Path.MOVETO, Path.LINETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(P, C), fc=color, ec='none', zorder=3))
