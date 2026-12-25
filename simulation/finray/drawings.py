"""Dimensioned drawings of the soft finger, its shell and the hard finger. Called by make_geometry.py."""
import math
import os
import numpy as np
from shapely.affinity import rotate, scale as mirror, translate
from shapely.geometry import box
import doe_hard as H
import parts as P
from style import *

FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')


def sheet(panels, title, gap=0.3, head=0.5):
    """drawing sheet with one axes per panel, panel = (x0, x1, y0, y1, inch per mm), all lined up at the top.
    A panel with a sixth entry 'under' goes below the one before it"""
    cols = []
    for p in panels:
        if len(p) > 5:
            cols[-1].append(p)
        else:
            cols.append([p])
    cw = [max((p[1] - p[0]) * p[4] for p in c) for c in cols]
    wide = sum(cw) + gap * (len(cols) - 1)
    high = max(sum((p[3] - p[2]) * p[4] for p in c) + gap * (len(c) - 1) for c in cols) + head
    fig = plt.figure(figsize=(wide, high))
    out, x = [], 0.0
    for c, w in zip(cols, cw):
        y = high - head
        for p in c:
            h = (p[3] - p[2]) * p[4]
            a = fig.add_axes([x / wide, (y - h) / high, (p[1] - p[0]) * p[4] / wide, h / high])
            a.set_xlim(p[0], p[1])
            a.set_ylim(p[2], p[3])
            a.axis('off')
            out.append(a)
            y -= h + gap
        x += w + gap
    fig.text(0.0, 1.0, title, ha='left', va='top', fontsize=13)
    return fig, out


def centre(ax, x, z0, z1):
    ax.plot([x, x], [z0, z1], color=SOFT_INK, lw=0.7, ls=(0, (10, 3, 2, 3)), zorder=5)


def plane(ax, z0, z1):
    ax.plot([0, 0], [z0, z1], color=ORANGE, lw=1.1, zorder=1)
    ax.text(-0.8, z1, 'pad plane x = 0', fontsize=9, color=INK, ha='right', va='center')


def soft_drawing(s, soft):
    L = s.L
    fig, ax = sheet([(-17, 58, -9, L + 9, 0.112), (-3, 41, -9, 27, 0.17)],
                    'Soft finger, PEBA 90A or TPU 95A. Section x-z, 27 mm wide. All sizes in mm. Designed, not built.')
    a = ax[0]
    patch(a, soft, SOFT_FILL)
    plane(a, -4, L + 6)
    centre(a, P.SCREW_X, -3, 18)
    dim(a, (0, L), (0, 0), f'{L:g}', off=-12.5, side='v')
    if s.R:
        dim(a, (0, s.zc), (0, 0), f'{s.zc:g} flat', off=-6.5, side='v')
        dim(a, (0, s.ze), (0, s.zc), f'hollow {s.scoop:g} deep, R {s.R:.1f}', off=-6.5, side='v')
        dim(a, (0, L), (0, s.ze), f'{s.ht:g}', off=-6.5, side='v')
    dim(a, (0, L), (s.wt, L), f'{s.wt:g}', off=L + 4, side='h')
    dim(a, (0, 0), (s.wb, 0), f'{s.wb:g}', off=-5.5, side='h')
    dim(a, (s.wb, s.z0), (s.wb, 0), f'{s.z0:g}', off=s.wb + 5, side='v')
    dim(a, (s.wb, s.zk), (s.wb, 0), f'{s.zk:g}', off=s.wb + 10, side='v')
    note(a, (s.tf, 30), (5.5, 30), f'front wall {s.tf:g}')
    note(a, (s.wb - s.tb, 23), (s.wb - s.tb - 3.5, 23), f'back wall {s.tb:g}', ha='right')
    zb = s.zk + 0.62 * (L - s.zk)
    note(a, (float(s.back_x(zb)) + s.tb / 2 / math.cos(s.tilt), zb), (31, L - 2), f'back leans {math.degrees(s.tilt):.1f} deg, same wall\nas below, solid tip {s.ht:g} high')
    for p, q in s.ribs:
        a.plot([p[0], q[0]], [p[1], q[1]], color=ORANGE, lw=1.1, ls=(0, (8, 3, 2, 3)), zorder=5)
    if s.ribs:
        p, q = np.array(s.ribs[0])
        up = 'up to the back' if s.ang > 0 else 'down to the back' if s.ang < 0 else 'to the back, level'
        note(a, tuple(p + 0.8 * (q - p)), (31, L - 13), f'{len(s.ribs)} rib{"s" * (len(s.ribs) > 1)} {s.tr:g} thick,\n{abs(s.ang):g} deg {up},\ncorner fillets R {s.rf:g}')
        rows = '\n'.join(f'({p[0]:.2f}, {p[1]:.2f}) to ({q[0]:.2f}, {q[1]:.2f})' for p, q in s.ribs)
        a.text(40, 30, 'rib centre line, x and z\n' + rows, fontsize=9, va='top')
    b = ax[1]
    patch(b, soft.intersection(box(-1, -1, s.wb + 5, 21)), SOFT_FILL)
    x0, x1 = P.SCREW_X - P.HOLE / 2, P.SCREW_X + P.HOLE / 2
    patch(b, box(x0, P.HEAD_Z, x1, s.z0), 'white', ec=SOFT_INK, lw=0.7)
    b.text(P.SCREW_X, (P.HEAD_Z + s.z0) / 2, f'hole D {P.HOLE:g}\nalong z', fontsize=9, ha='center', va='center', zorder=8, bbox=dict(fc='white', ec='none', pad=1))
    centre(b, P.SCREW_X, -2, 20)
    toe, slot, t = P.LIP['stem'] - P.GAP, P.LIP['x0'] - P.GAP, P.TONGUE
    dim(b, (0, 0), (toe, 0), f'{toe:g}', off=-2.2, side='h')
    dim(b, (0, 0), (P.SCREW_X, 0), f'{P.SCREW_X:g}', off=-4.7, side='h')
    dim(b, (0, 0), (s.wb, 0), f'{s.wb:g}', off=-7.2, side='h')
    dim(b, (0, 7), (slot, 7), f'{slot:g}', off=7, side='h', ext=False)
    high = P.LIP['z'] + P.SQUEEZE
    dim(b, (toe, 0), (toe, high), f'{high:g}', off=11.2, side='v')
    dim(b, (s.wb, 0), (s.wb, P.HEAD_Z), f'{P.HEAD_Z:g}', off=s.wb + 2.5, side='v')
    dim(b, (s.wb, P.HEAD_Z), (s.wb, s.z0), f'{s.z0 - P.HEAD_Z:g}', off=s.wb + 2.5, side='v')
    note(b, (s.wb - 0.3, (t['z0'] + t['z1']) / 2), (s.wb + 4.5, 16.5), f"groove {t['d'] + P.GAP:g} deep,\nz {t['z0'] - P.GAP / 2:g} to {t['z1'] + P.GAP / 2:g}")
    note(b, (s.tf + 0.6, s.z0 + 0.6), (6.5, 17), 'R 2')
    b.text(0, 23, 'Foot. It slides onto the shell along y,\nthe screw head in the hole locks it.', fontsize=10, va='bottom')
    save(fig, os.path.join(FIG, 'drawing_soft_finger.png'))


def shell_drawing(s, shell, pocket):
    top = shell.bounds[3]
    w = P.W / 2
    fig, ax = sheet([(-14, 57, -18, top + 7, 0.13), (-w - 19, w + 17, -18, top + 7, 0.11)],
                    'Hard shell, PET-CF or PETG. All sizes in mm. Designed, not built.')
    a = ax[0]
    patch(a, shell, HARD_FILL)
    patch(a, pocket, 'white', lw=0.8)
    centre(a, P.SCREW_X, -3, 14)
    c = P.SCREW['clear'] / 2
    patch(a, box(P.SCREW_X - c, 0, P.SCREW_X + c, P.HEAD_Z), 'white', ec=SOFT_INK, lw=0.7, alpha=0.75)
    x0 = s.wb + P.WEB
    px0, pz0, px1, pz1 = pocket.bounds
    plane(a, -16, top + 3)
    dim(a, (0, 0), (P.SCREW_X, 0), f'{P.SCREW_X:g}', off=-4.5, side='h')
    dim(a, (P.SCREW_X, 0), (P.RIDGE['x'], -P.RIDGE['h']), f"{P.RIDGE['x'] - P.SCREW_X:g}", off=-4.5, side='h')
    dim(a, (P.LIP['stem'], 0), (P.FOOT_X, 0), f"{P.FOOT_X - P.LIP['stem']:g}", off=-8, side='h')
    dim(a, (0, 0), (x0, 0), f'{x0:g}', off=-11.5, side='h')
    dim(a, (0, 0), (P.FOOT_X, 0), f'{P.FOOT_X:g}', off=-15, side='h')
    dim(a, (P.FOOT_X, pz1), (P.FOOT_X, pz0), f'pocket {pz1 - pz0:g}', off=P.FOOT_X + 4.5, side='v')
    dim(a, (P.FOOT_X, pz0), (P.FOOT_X, 0), f'{pz0:.3g}', off=P.FOOT_X + 4.5, side='v')
    dim(a, (P.FOOT_X - 4, top), (P.FOOT_X, 0), f'{top:.3g}', off=P.FOOT_X + (14.5 if top > s.zk else 9.5), side='v')
    if top > s.zk:
        xt, rear = P.shell_top(s)
        dim(a, (P.FOOT_X, s.zk), (P.FOOT_X, 0), f'{s.zk:g}', off=P.FOOT_X + 9.5, side='v')
        dim(a, (0, top), (xt, top), f'{xt:.1f}', off=top + 2.5, side='h')
        dim(a, (xt, top), (rear, top), f'{rear - xt:.1f}', off=top + 2.5, side='h')
        note(a, (xt + 0.35 * (x0 - xt), top - 0.35 * (top - s.zk)), (3, top - 7), f'follows the finger,\nleans {math.degrees(s.tilt):.1f} deg', ha='left')
        note(a, (rear - 0.5, top - 0.4), (rear + 4, top + 1.5), f'R {P.TOP:g}, sizes run to\nthe sharp corners', ha='left')
    dim(a, (P.LIP['x0'], P.HEAD_Z), (P.LIP['stem'], 0), f'{P.HEAD_Z:g}', off=-3.5, side='v')
    dim(a, (px0, 0), (px1, 0), f'{px1 - px0:.2g}', off=pz1 - 5, side='h', ext=False, shift=(0, 1.5))
    dim(a, (x0, 0), (px0, 0), f'{px0 - x0:.2g}', off=pz1 - 10, side='h', ext=False, shift=(-2.6, 0))
    dim(a, (px1, 0), (P.FOOT_X, 0), f'{P.FOOT_X - px1:.2g}', off=pz1 - 10, side='h', ext=False, shift=(2.6, 0))
    a.text(P.RIDGE['x'], 2.6, f"cross key\n{P.RIDGE['w']:g} x {P.RIDGE['h']:g}", fontsize=9, ha='center', va='center', zorder=8)
    note(a, (P.LIP['x0'], 7.2), (1.2, 16), f"lip {P.HEAD_Z - P.LIP['z']:g} thick, {P.LIP['stem'] - P.LIP['x0']:g} long,\nholds the soft toe", ha='left')
    t = P.TONGUE
    note(a, (x0 - t['d'], (t['z0'] + t['z1']) / 2), (9, 27), f"tongue {t['d']:g} deep, z {t['z0']:g} to {t['z1']:g},\nholds the soft back wall down", ha='left')
    note(a, (P.LIP['stem'] - 0.3, P.LIP['z'] - 0.3), (3.4, -2.6), f'R {P.FILLET:g}', ha='right')
    note(a, (x0 - 0.3 * P.ROOT, P.HEAD_Z + 0.3 * P.ROOT), (x0 - 4.6, P.HEAD_Z + 6.0), f'R {P.ROOT:g}', ha='right')
    a.text(P.SCREW_X, 4.2, f"D {P.SCREW['clear']:g}", fontsize=9, ha='center', va='center', zorder=8)
    b = ax[1]                                                              # seen from behind: y to the right, z up
    f = P.POCKET['floor']
    patch(b, box(-w, 0, w, top), HARD_FILL)
    patch(b, box(-w + f, pz0, w, pz1), 'white', ec=SOFT_INK, lw=0.8)
    bd = box(-w + f + 1.5, pz0 + 0.5, -w + f + 21.5, pz0 + 29.5)
    patch(b, bd, 'none', ec=AQUA, lw=1.4)
    b.text(bd.centroid.x, bd.centroid.y + 4, 'room for a later\n20 x 29 board', ha='center', va='center', fontsize=10)
    n = P.NOTCH
    patch(b, box(w - n['d'], n['z'], w, n['z'] + n['w']), 'white', ec=INK, lw=0.8)
    note(b, (w - 1, n['z'] + n['w'] / 2), (w + 3, n['z'] + 8), f"wire notch {n['w']:g} x {n['d']:g}\nin the rear wall")
    patch(b, box(-w, -P.RIDGE['h'], w, 0), HARD_FILL, lw=0.7)
    dim(b, (-w, 0), (w, 0), f'{P.W:g}', off=-4.5, side='h')
    dim(b, (-w, pz1), (-w + f, pz1), f'{f:g}', off=top + 2, side='h', shift=(-3, 0))
    note(b, (-w + 0.5 * f, pz1 - 8), (-w - 3, pz1 - 8), 'closed side,\nlies on the\nprint bed', ha='right')
    b.text(-w + 4, top + 5, 'Seen from behind, rear wall cut away', fontsize=10, va='center')
    save(fig, os.path.join(FIG, 'drawing_shell.png'))


def hard_drawing(hard, pad):
    p, dv = H.PICK, H.DOVE
    fig, ax = sheet([(-17, 60, -13, H.L + 8, 0.125), (-8, 36, -21, 24, 0.15)],
                    'Hard finger, PET-CF, with a 3 mm TPU pad. All sizes in mm. Designed, not built.')
    a = ax[0]
    patch(a, hard, HARD_FILL)
    patch(a, box(0, H.PAD_Z0, H.PAD, H.L), PAD_FILL)
    x = P.SCREW_X
    dash = dict(color=SOFT_INK, lw=0.8, ls=(0, (4, 2)), zorder=5)
    zz = np.linspace(H.FOOT_T, H.L, 800)
    for e in (x - H.HOLE / 2, x + H.HOLE / 2):
        inside = zz[H.back(zz, **p) > e]
        if len(inside):
            a.plot([e, e], [H.FOOT_T, inside.max()], **dash)
    a.plot([x - H.HOLE / 2, x + H.HOLE / 2], [H.FOOT_T] * 2, **dash)
    for d in (-2.75, 2.75):
        a.plot([x + d] * 2, [0, H.FOOT_T], **dash)
    xs = H.PAD + dv['d']
    a.plot([xs, xs, H.PAD], [0, dv['top'], dv['top']], **dash)
    centre(a, x, -3, 50)
    plane(a, -10, H.L + 5)
    dim(a, (0, H.L), (0, 0), f'{H.L:g}', off=-13, side='v')
    dim(a, (0, dv['top']), (0, 0), f"pad slot {dv['top']:g}", off=-7, side='v')
    dim(a, (0, 0), (x, 0), f'{x:g}', off=-4.5, side='h')
    dim(a, (x, 0), (P.RIDGE['x'], -P.RIDGE['h']), f"{P.RIDGE['x'] - x:g}", off=-4.5, side='h')
    dim(a, (0, 0), (P.FOOT_X, 0), f'{P.FOOT_X:g}', off=-9, side='h')
    dim(a, (P.FOOT_X, H.FOOT_T), (P.FOOT_X, 0), f'{H.FOOT_T:g}', off=P.FOOT_X + 4, side='v')
    dim(a, (H.PAD, H.L), (H.PAD + p['t_tip'], H.L), f"{p['t_tip']:g}", off=H.L + 4, side='h')
    xm = H.PAD + p['t_mid']
    dim(a, (H.PAD, p['hg']), (xm, p['hg']), f"{p['t_mid']:g}", off=p['hg'], side='h', ext=False, shift=(0.6, 1.7))
    dim(a, (xm, p['hg']), (P.FOOT_X, 0), f"{p['hg']:g}", off=P.FOOT_X + 9, side='v')
    xc = H.PAD + p['depth']
    a.plot([xc], [H.FOOT_T], '+', ms=9, color=INK, mew=1.0, zorder=8)
    note(a, (xc, H.FOOT_T), (28, 15), f'gusset line meets the\nfoot at x = {xc:g}')
    zc = 0.5 * (p['hg'] + H.FOOT_T)
    note(a, (float(H.back(zc, **p)), zc), (28, 27), 'straight gusset,\ninside corners R 4')
    note(a, (x + 0.6, H.L - 13), (18, H.L - 13), f'hole D {H.HOLE:g} for washer, head and\nstraight key, open toward the tip')
    note(a, (H.PAD / 2, H.L - 3), (18, H.L - 1), 'TPU 95A pad, 3 mm. It slides up the slot\nfrom below, the knuckle keeps it in')
    a.text(P.RIDGE['x'], 3.4, f"cross key\n{P.RIDGE['w']:g} x {P.RIDGE['h']:g}", fontsize=9, ha='center', va='center', zorder=8)
    b, zs, w = ax[1], 20.0, P.W / 2
    from shapely.geometry import Point, Polygon
    body = box(H.PAD, -w, float(H.back(zs, **p)), w).difference(Point(x, 0).buffer(H.HOLE / 2, 48)).difference(Polygon(H.slot_profile()))
    patch(b, body, HARD_FILL)
    patch(b, box(0, -w, H.PAD, w).union(Polygon(H.slot_profile(H.PLAY)).buffer(1e-6, join_style=2)), PAD_FILL)
    f, d = dv['face'], dv['d']
    dim(b, (H.PAD, -f), (H.PAD, f), f'{2 * f:g}', off=-2.5, side='v')
    dim(b, (H.PAD + d, -f - d), (H.PAD + d, f + d), f'{2 * (f + d):g}', off=-5.5, side='v')
    dim(b, (float(H.back(zs, **p)), -w), (float(H.back(zs, **p)), w), f'{P.W:g}', off=24, side='v')
    dim(b, (0, w), (H.PAD, w), f'{H.PAD:g}', off=w + 2, side='h', shift=(-2.2, 0))
    dim(b, (H.PAD, -w), (H.PAD + d, -f - d), f'{d:g}', off=-w - 2, side='h', shift=(-2.6, 0))
    note(b, (x + 3.6, 3.6), (27, 7), f'hole D {H.HOLE:g}\nat x = {x:g}')
    b.text(-6, w + 6, f'Section at z = {zs:g}, seen from the tip (x to the right, y up).\nSlot sides lean 45 deg, the pad rib has {H.PLAY:g} play all round.', fontsize=10, va='bottom')
    save(fig, os.path.join(FIG, 'drawing_hard_finger.png'))


def assembly(s, soft, shell, pocket, hard, pad):
    st = P.screw_stack()
    L, w, x = s.L, P.W / 2, P.SCREW_X
    fig, ax = sheet([(-4, 66, -13, L + 6, 0.105), (-34, 60, -w - 6, 50, 0.075), (-40, 122, -11, L + 10, 0.05, 'under')],
                    'Fit of both fingers: screw, hex key and pad plane. Designed, not built.')
    arm = P.KEY['af'] / 2
    knuckle = box(0.6, -10, 38, 0).difference(box(P.RIDGE['x'] - 3.1, -2.2, P.RIDGE['x'] + 3.1, 1))
    a = ax[0]
    patch(a, knuckle, '#f2f2f2', ec=RULE, lw=0.8, z=1)
    patch(a, shell, HARD_FILL)
    patch(a, pocket, 'white', lw=0.7)
    patch(a, soft, SOFT_FILL)
    patch(a, box(x - P.HOLE / 2, P.HEAD_Z, x + P.HOLE / 2, s.z0), 'white', ec=SOFT_INK, lw=0.6, z=3)
    for g in (box(x - 2.5, st['washer_top'] - 16, x + 2.5, st['washer_top']), box(x - 5, P.HEAD_Z, x + 5, st['washer_top']),
              box(x - 4.25, st['washer_top'], x + 4.25, st['head_top'])):
        patch(a, g, STEEL, lw=0.6, z=4)
    patch(a, box(x - arm, st['head_top'] - 2.5, x + arm, st['key_top']), ORANGE, lw=0.5, z=5, alpha=0.85)
    a.plot([0, 0], [-12, L + 3], color=ORANGE, lw=1.0)
    a.text(0.8, L + 4, 'pad plane x = 0', fontsize=9, va='center')
    note(a, (x + 2, 32), (31, 58), 'bent 4 mm hex key, its long\narm comes out sideways', ha='left')
    note(a, (0.5 * (pocket.bounds[0] + pocket.bounds[2]), 27), (41, 32), 'pocket for a later\nsensor board')
    note(a, (x + 4.2, 12), (41, 14), 'M5 x 16 with 10 mm washer')
    note(a, (31, -1), (41, 3), 'cross key in the slot of the knuckle')
    note(a, (30, -6), (41, -6), 'finger seat (knuckle)')
    b = ax[1]                                                              # key swing seen from above
    tot, (ang1, ang2) = P.key_swing(s)
    zz = 39.0
    for p, q in ((float(s.front_x(zz, 0)), float(s.front_x(zz, s.tf))), (float(s.back_x(zz)) - s.tb / 2, float(s.back_x(zz)) + s.tb / 2)):
        patch(b, box(p, -w, q, w), SOFT_FILL)
    if s.hs > zz:
        patch(b, box(s.wb + P.WEB, -w, P.FOOT_X, w), HARD_FILL, z=1)
        if pocket.bounds[3] > zz:
            patch(b, box(pocket.bounds[0], -w + P.POCKET['floor'], pocket.bounds[2], w), 'white', lw=0.7)
    key = box(x - arm, 0, x + arm, 45)
    for an, al in ((ang1, 0.85), (-ang2, 0.35)):
        patch(b, rotate(key, an, origin=(x, 0)), ORANGE, lw=0.5, z=5, alpha=al)
    b.add_patch(plt.Circle((x, 0), 4.25, fc=STEEL, ec=INK, lw=0.6, zorder=4))
    b.text(x, 47, f'the key swings {tot:.0f} deg between the walls (60 is needed for a hex socket)', ha='center', fontsize=10)
    b.text(x, -w - 3.5, 'section at z = 39, seen from the fingertip', ha='center', fontsize=10)
    c = ax[2]                                                             # closed pairs
    for dx, kind in ((0, 'soft'), (82, 'hard')):
        for sg in (1, -1):
            f = lambda q: translate(mirror(q, sg, 1, origin=(0, 0)), dx)
            patch(c, f(knuckle), '#f2f2f2', ec=RULE, lw=0.8, z=1)
            for g, col in (((shell, HARD_FILL), (pocket, 'white'), (soft, SOFT_FILL)) if kind == 'soft' else ((hard, HARD_FILL), (pad, PAD_FILL))):
                patch(c, f(g), col, lw=0.7)
        c.plot([dx, dx], [-10, L + 3], color=ORANGE, lw=1.0, zorder=7)
        c.text(dx, L + 7, f'{kind} pair, gripper position 0', ha='center', fontsize=10)
    save(fig, os.path.join(FIG, 'drawing_assembly.png'))


def all_drawings(s, soft, shell, pocket, hard, pad):
    os.makedirs(FIG, exist_ok=True)
    soft_drawing(s, soft)
    shell_drawing(s, shell, pocket)
    hard_drawing(hard, pad)
    assembly(s, soft, shell, pocket, hard, pad)
    print('drawings in', FIG)
