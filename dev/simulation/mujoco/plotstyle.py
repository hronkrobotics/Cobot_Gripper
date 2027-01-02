"""Shared look of all plots."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import common

BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
INK, SOFT, GRID, RULE = '#191919', '#666666', '#e8e8e8', '#b8b8b8'
HAND = dict(first_design='#767676', link='#B8410F', rail='#1C62B8', iris='#842375')      # one color for each hand, the same as in docs/results
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT, 'axes.edgecolor': RULE, 'axes.titlecolor': INK, 'axes.titlesize': 11,
    'axes.titlelocation': 'left', 'axes.titlepad': 10, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
    'grid.color': GRID, 'grid.linewidth': .8, 'axes.axisbelow': True, 'lines.linewidth': 2, 'lines.solid_capstyle': 'round', 'lines.solid_joinstyle': 'round',
    'legend.frameon': False, 'legend.fontsize': 9, 'figure.facecolor': 'white', 'savefig.dpi': 130})


def dots(ax, x, y, c, s=52, **k):
    """markers with a white ring, so they stay readable where they overlap"""
    return ax.scatter(x, y, s=s, color=c, edgecolor='white', linewidth=1.4, zorder=4, **k)


def limit(ax, v, text, axis='y', at=None, ha='right', va='bottom'):
    """dashed reference line with its name and number"""
    if axis == 'y':
        ax.axhline(v, color=SOFT, lw=1.2, ls=(0, (6, 4)), zorder=1.5)
        ax.annotate(text, (1 if at is None else at, v), xycoords=('axes fraction' if at is None else 'data', 'data'), xytext=(-2 if ha == 'right' else 2, 3 if va == 'bottom' else -3),
                    textcoords='offset points', ha=ha, va=va, color=SOFT, fontsize=9)
    else:
        ax.axvline(v, color=SOFT, lw=1.2, ls=(0, (6, 4)), zorder=1.5)
        ax.annotate(text, (v, 1 if at is None else at), xycoords=('data', 'axes fraction' if at is None else 'data'), xytext=(4 if ha == 'left' else -4, -4), textcoords='offset points',
                    ha=ha, va='top', color=SOFT, fontsize=9)


def save(fig, name):
    (common.RESULTS / 'plots').mkdir(parents=True, exist_ok=True)
    fig.savefig(common.RESULTS / 'plots' / name, bbox_inches='tight', pad_inches=.15)
    plt.close(fig)
