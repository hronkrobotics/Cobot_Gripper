"""Writes tube_cards.pdf: paper cards for T25 that show where a tube stands.

    python tube_cards.py               writes rigs/tube_cards.pdf and rigs/read_a_card.png, the picture of protocols/8_standing_tubes.md

One card for each tube. Two scales count millimeters from the middle, one along and one across. 0 is the edge of a tube that stands in the middle of its card.
The card is 25 mm wider than the tube, so cards that lie edge to edge make a row with 25 mm between the tubes.
"""
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                        # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages                   # noqa: E402
from matplotlib.patches import Circle, Rectangle                       # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = 210, 279                                                        # mm, fits on A4 and on Letter
GAP = 25                                                               # mm between two tubes of a row, as in dev/simulation/mujoco/TUBES.md
LOW, HIGH = -8, 12                                                     # mm: the scales go from LOW to HIGH
LINES = {False: (-9, 14), True: (-11.5, 16.5)}                         # mm: ends of the 1 mm and the 5 mm lines. They are longer to the front and to the right, a tube that started 12 mm off reaches that far
# what stands on a page: (text, [(tube, left edge, top edge)])
PAGES = [('Page 1: print it once', [(100, 15, 34), (20, 145, 34), (80, 10, 164), (60, 117, 164)]),
         ('Page 2: print it twice', [(55, 15, 34), (55, 100, 34), (40, 15, 119), (40, 85, 119), (25, 15, 189), (25, 70, 189)])]
ALONG, ACROSS, INK = '#1f5fa8', '#c8560f', '#222222'


def card(ax, d, left, top):
    """y counts downward: the lower edge of the card points to the person in front of the hand"""
    r, half = d / 2, (d + GAP) / 2
    cx, cy = left + half, top + half
    ax.add_patch(Rectangle((left, top), 2 * half, 2 * half, fill=False, lw=.6, ec=INK))
    ax.add_patch(Circle((cx, cy), r, fill=False, lw=.7, ec=INK, ls=(0, (6, 3))))
    ax.plot([cx - 3, cx + 3], [cy, cy], color=INK, lw=.5)
    ax.plot([cx, cx], [cy - 3, cy + 3], color=INK, lw=.5)
    for s in (-1, 1):                                                  # marks for the pencil cross on the board
        ax.plot([cx + s * half, cx + s * (half - 4)], [cy, cy], color=INK, lw=.8)
        ax.plot([cx, cx], [cy + s * half, cy + s * (half - 4)], color=INK, lw=.8)
    for k in range(LOW, HIGH + 1):
        five = k % 5 == 0
        p, q = LINES[five]
        for color, line in ((ALONG, ([cx + r + k] * 2, [cy + p, cy + q])), (ACROSS, ([cx + p, cx + q], [cy + r + k] * 2))):
            ax.plot(*line, color=color, lw=.6 if k == 0 else .45 if five else .22, zorder=2)
        for s in [p - 1.5] * five + [q + 1.5] * (five and k >= 0 and r >= 20):      # no numbers at the inner end on the small cards, they would stand on lines
            ax.text(cx + r + k, cy + s, f'{k}', color=ALONG, fontsize=5, ha='center', va='center')
            ax.text(cx + s, cy + r + k, f'{k}', color=ACROSS, fontsize=5, ha='center', va='center')
    ax.text(left + 2, top + 2, f'{d} mm', color=INK, fontsize=8 if d > 30 else 6.5, ha='left', va='top', weight='bold')
    y = cy - half + 3.4                                                # arrow of the direction that the sheet calls "along"
    ax.annotate('', xy=(cx + half - 2, y), xytext=(cx + half - 13, y), arrowprops=dict(arrowstyle='-|>', color=ALONG, lw=1.1, mutation_scale=7, shrinkA=0, shrinkB=0))
    ax.text(cx + half - 14, y, 'along', color=ALONG, fontsize=5.5, ha='right', va='center')
    x = left + 3.4
    ax.annotate('', xy=(x, cy + half - 2), xytext=(x, cy + half - 11), arrowprops=dict(arrowstyle='-|>', color=ACROSS, lw=1.1, mutation_scale=7, shrinkA=0, shrinkB=0))
    ax.text(left + 2, cy + half - 12, 'across', color=ACROSS, fontsize=5.5, ha='left', va='bottom')


def page(text, cards):
    fig = plt.figure(figsize=(PAGE[0] / 25.4, PAGE[1] / 25.4))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, PAGE[0]), ylim=(PAGE[1], 0))
    ax.axis('off')
    ax.text(15, 13, f'Cards for the standing tubes, test T25. {text}, at 100 %, then cut out the cards', fontsize=8.5, color=INK, va='center')
    ax.plot([15, 115], [22, 22], color=INK, lw=.8)
    for x in (15, 115):
        ax.plot([x, x], [20, 24], color=INK, lw=.8)
    ax.text(119, 22, 'This line must be 100 mm long. Check it with a ruler', fontsize=7, color=INK, va='center')
    for q in cards:
        card(ax, *q)
    return fig


def example(d=40, along=5, across=2):
    """a tube on its card, seen from above"""
    half, r = (d + GAP) / 2, d / 2
    fig = plt.figure(figsize=(2 * half / 25.4 + .1, 2 * half / 25.4 + .1))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(-1.3, 2 * half + 1.3), ylim=(2 * half + 1.3, -1.3))
    ax.axis('off')
    card(ax, d, 0, 0)
    x, y = half + along, half + across
    ax.add_patch(Circle((x, y), r, fc='#d9dadc', ec=INK, lw=.8, zorder=5))
    ax.add_patch(Circle((x, y), r - 3, fc='#ededee', ec=INK, lw=.5, zorder=5))
    for color, text, end, start in ((ALONG, f'{along} along', (x + r, y), (x + 1, y - 5)), (ACROSS, f'{across} across', (x, y + r), (x - 5, y + 5))):
        ax.annotate(text, xy=end, xytext=start, fontsize=6.5, color=color, ha='center', va='center', zorder=6, arrowprops=dict(arrowstyle='-|>', color=color, lw=.8, mutation_scale=6, shrinkA=1, shrinkB=0))
    return fig


def main():
    with PdfPages(os.path.join(HERE, 'tube_cards.pdf'), metadata={'Title': 'Cards for the standing tubes, OLGA bench test T25', 'CreationDate': None, 'Creator': None, 'Producer': None}) as pdf:
        for p in PAGES:
            pdf.savefig(page(*p))
    example().savefig(os.path.join(HERE, 'read_a_card.png'), dpi=300, metadata={'Software': None})


if __name__ == '__main__':
    main()
