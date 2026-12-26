"""Shared look of all figures and small drawing helpers."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path

BLUE, ORANGE, AQUA, VIOLET = '#257de0', '#f47230', '#00b894', '#6a4ce2'
INK, SOFT_INK, GRID, RULE = '#191919', '#666666', '#e8e8e8', '#b8b8b8'
SOFT_FILL, HARD_FILL, PAD_FILL, STEEL = '#cce3fd', '#d9d9d9', '#fbd9c6', '#8f8f8f'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT_INK, 'axes.edgecolor': RULE,
    'axes.titlecolor': INK, 'axes.titlesize': 11, 'axes.titleweight': 'normal', 'axes.titlelocation': 'left',
    'xtick.color': SOFT_INK, 'ytick.color': SOFT_INK, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8, 'axes.axisbelow': True, 'lines.linewidth': 2.0,
    'lines.solid_capstyle': 'round', 'lines.solid_joinstyle': 'round', 'legend.frameon': False, 'figure.facecolor': 'white',
    'savefig.dpi': 150, 'savefig.facecolor': 'white'})


def patch(ax, poly, fc, ec=INK, lw=0.9, z=2, alpha=1.0, hatch=None):
    """fills a shapely polygon, holes stay open"""
    for g in getattr(poly, 'geoms', [poly]):
        v, k = [], []
        for r in [g.exterior] + list(g.interiors):
            q = np.array(r.coords)
            v += q.tolist()
            k += [Path.MOVETO] + [Path.LINETO] * (len(q) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(v, k), fc=fc, ec=ec, lw=lw, zorder=z, alpha=alpha, hatch=hatch))


def dim(ax, p, q, text, off=0.0, side='h', gap=0.0, size=9, ext=True, ha='center', shift=(0, 0)):
    """dimension line between p and q. side h = horizontal line at height off, v = vertical line at x = off,
    a = along p-q"""
    kw = dict(arrowstyle='<|-|>', color=SOFT_INK, lw=0.8, mutation_scale=7, shrinkA=0, shrinkB=0)
    p, q = np.array(p, float), np.array(q, float)
    if side == 'h':
        a, b = (p[0], off), (q[0], off)
    elif side == 'v':
        a, b = (off, p[1]), (off, q[1])
    else:
        a, b = p, q
    if ext and side in 'hv':
        for u, w in ((p, a), (q, b)):
            ax.plot([u[0], w[0]], [u[1], w[1]], color=RULE, lw=0.6, zorder=5)
    ax.annotate('', b, a, arrowprops=kw, zorder=6, annotation_clip=False)
    m = (np.array(a) + np.array(b)) / 2 + np.array(shift)
    ax.text(m[0], m[1], text, ha=ha, va='center', fontsize=size, color=INK, zorder=7, rotation=90 if side == 'v' and gap == 0 else 0,
            bbox=dict(fc='white', ec='none', pad=0.8))


def note(ax, at, to, text, size=9, ha='left', va='center'):
    """label with a thin leader line"""
    ax.annotate(text, at, to, fontsize=size, color=INK, ha=ha, va=va, zorder=8, annotation_clip=False,
                arrowprops=dict(arrowstyle='-|>', color=SOFT_INK, lw=0.8, mutation_scale=7, shrinkA=1, shrinkB=0))


def save(fig, path):
    fig.savefig(path, bbox_inches='tight', pad_inches=0.15)
    plt.close(fig)
