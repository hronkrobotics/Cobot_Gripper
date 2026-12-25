"""Pictures and a short film of simulated runs, written to results/<gripper>/media/.

  python make_media.py --gripper link               film and pictures of a typical run, one picture from every other bin
  python make_media.py --gripper link --stills      pictures only
  python make_media.py --gripper link --seed 330    another run
"""
import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

import mujoco
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

import common
import pick_place
from common import MM, ROOT
from grasping import PARK
from render import EXTRA, LOOK, Camera, Painter
from scene_model import compile_scene

FPS, DARK = 30, (20, 22, 25, 205)
PICK = dict(grip_part=['carton', 'cube', 'print', 'block'], carry_part=['ring', 'bottle', 'tube'], wrist_part=['slug', 'pin', 'roller'])      # for the close-ups: the first one of the list that was picked
media = lambda: ROOT / 'results' / common.GRIPPER / 'media'
STATE = {'PLAN': 'plan', 'APPROACH': 'move to the part', 'CLOSE': 'grip', 'CARRY': 'carry', 'RELEASE': 'let go', 'PUSH': 'push a part free', 'RETRY': 'try again', 'DONE': 'done'}


def font(size, bold=False):
    import matplotlib
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / 'fonts/ttf' / ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')), size)


class Replay:
    """a recorded run, drawn with the good looking scene"""
    def __init__(self, seed, w, h):
        with tempfile.TemporaryDirectory() as t:
            self.S, picks = pick_place.run(seed, save=Path(t), record_hz=50)
            z = np.load(Path(t) / f'replay_seed{seed:03d}.npz')
            self.q, self.t, self.start = z['qpos'], z['t'], z['start']
            z.close()
            self.log = pd.read_csv(Path(t) / f'log_seed{seed:03d}.csv.gz')
        self.picks = pd.DataFrame(picks)
        f = common.RESULTS / 'runs.csv'
        old = pd.read_csv(f, keep_default_na=False) if f.exists() else pd.DataFrame(columns=['seed'])
        old = old[old.seed == seed]
        if len(old) and int(old.steps.iloc[0]) != self.S['steps']:
            print(f'CAREFUL: seed {seed} runs differently than in the results. The gripper, the planner or the scene has changed since, so do the runs again', flush=True)
        self.m, self.info = compile_scene(seed, look=LOOK, extra=EXTRA)
        self.d = mujoco.MjData(self.m)
        self.paint = Painter(self.m, w, h)
        self.w, self.h, self.end = w, h, self.t[-1]
        self.wrist = any(self.m.camera(i).name == 'wrist' for i in range(self.m.ncam))
        self.lt = self.log.t_s.to_numpy()

    def set(self, t):
        x = np.interp(t, self.t, np.arange(len(self.t)))
        i, f = int(x), x % 1
        j = min(i + 1, len(self.t) - 1)
        self.d.qpos[:] = self.q[i] * (1 - f) + self.q[j] * f
        mujoco.mj_normalizeQuat(self.m, self.d.qpos)
        mujoco.mj_forward(self.m, self.d)

    def row(self, t):
        return self.log.iloc[min(np.searchsorted(self.lt, t), len(self.lt) - 1)]

    def shot(self, t, cam):
        self.set(t)
        return Image.fromarray(self.paint.shot(self.d, cam))

    def facing(self, t, dist=.50, el=-36, side=16):
        """camera that looks at the open side of the gripper at time t, so that both fingers and the part between them can be seen"""
        self.set(t)
        y = self.d.site('tcp').xmat.reshape(3, 3)[:2, 1]
        az = math.degrees(math.atan2(y[1], y[0]))
        az = min((az + k * 180 for k in range(-3, 4)), key=lambda a: abs(a - 100))        # from the front of the cell
        return Camera(self.d.site('tcp').xpos + [0, 0, .03], dist, az + (side if az < 100 else -side), el, 32)


def plate(d, x, y, text, f, s, right=False, height=54):
    """text on a dark plate, x is the left edge or the right edge"""
    w, h, gap = d.textlength(text, font=f), round(height * s), round(20 * s)
    x0 = x - w - 2 * gap if right else x
    d.rounded_rectangle((x0, y, x0 + w + 2 * gap, y + h), round(12 * s), fill=DARK)
    d.text((x0 + gap, y + h / 2), text, font=f, fill='white', anchor='lm')


def label(im, r, t, speed, note=''):
    """panel with the values the gripper reports, the speed of the film, and a note"""
    s = im.height / 1080
    d = ImageDraw.Draw(im, 'RGBA')
    b, n = font(round(32 * s), True), font(round(22 * s))
    x0, y0, w, h = round(40 * s), im.height - round(150 * s), round(790 * s), round(110 * s)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), round(14 * s), fill=DARK)
    row = r.row(t)
    for k, v, x in (('opening', f'{row.opening_mm:.0f} mm', 28), ('force per pad', f'{(row.pad_r_N + row.pad_l_N) / 2:.0f} N', 220), ('step', STATE.get(row.state, ''), 440)):
        d.text((x0 + round(x * s), y0 + round(18 * s)), k, font=n, fill=(178, 183, 190, 255))
        d.text((x0 + round(x * s), y0 + round(52 * s)), v, font=b, fill='white')
    plate(d, x0 + w + round(20 * s), y0 + h - round(54 * s), 'Simulation, part positions are known', n, s)
    plate(d, im.width - round(40 * s), round(40 * s), f'{speed:g} x speed', font(round(28 * s), True), s, right=True)
    if note:
        plate(d, round(40 * s), round(40 * s), note, font(round(28 * s), True), s)
    return im


def cameras(info):
    a, b = info['bins']['source'], info['bins']['target']
    m = (a + b) / 2
    return dict(wide=Camera((.48, .27, .69), 2.35, 118, -23, 34), bins=Camera(m + [-.02, 0, .14], 1.0, 132, -22, 34), source=Camera(a + [0, 0, .06], .62, 125, -24, 32),
                target=Camera(b + [0, 0, .06], .62, 140, -26, 32), side=Camera(m + [0, 0, .13], .86, 148, -24, 34), after=Camera(m + [0, 0, .04], .85, 150, -45, 32), wrist=Camera(name='wrist'))


def typical():
    """seed of the run whose time is closest to the middle value, of the runs that emptied the bin"""
    runs = pd.read_csv(common.RESULTS / 'runs.csv', keep_default_na=False)
    full = runs[runs.own_grip == runs.parts]
    full = full if len(full) else runs
    return int(full.seed.loc[(full.time_s - runs.time_s.median()).abs().idxmin()])


def stills(r):
    """the pictures for the README"""
    C, pk = cameras(r.info), r.picks[r.picks.result == 'ok'].reset_index(drop=True)
    media().mkdir(parents=True, exist_ok=True)
    cfg = PICK

    def first(names):
        """the first part of the list that was picked in this run"""
        return next((pk[pk.part == n].iloc[0] for n in names if (pk.part == n).any()), pk.iloc[0])
    g, c, w = first(cfg['grip_part']), first(cfg['carry_part']), first(cfg['wrist_part'])
    grip = g.lift_t - .02
    jobs = [('overview', c.lift_t + .30 * (c.t_end - c.lift_t), C['wide']), ('grip', grip, r.facing(grip)), ('carry', c.lift_t + .42 * (c.t_end - c.lift_t), C['bins']),
            ('wrist_view', w.lift_t - w.close_s - .35, C['wrist']), ('done', r.end, C['after'])]
    jobs = [j for j in jobs if r.wrist or j[0] != 'wrist_view']
    for name, t, cam in jobs:
        r.shot(t, cam).save(media() / f'{name}.jpg', quality=90, optimize=True)
    print('pictures:', ', '.join(j[0] for j in jobs), flush=True)


def worst():
    """the bin from above at the end of the run that left the most parts behind"""
    runs = pd.read_csv(common.RESULTS / 'runs.csv', keep_default_na=False)
    if not runs.left.max():
        (media() / 'left_over.jpg').unlink(missing_ok=True)
        return
    r = Replay(int(runs.seed[runs.left.idxmax()]), 1280, 800)
    r.set(r.end)
    r.d.qpos[:6] = PARK                                               # arm out of the picture
    mujoco.mj_forward(r.m, r.d)
    Image.fromarray(r.paint.shot(r.d, Camera(r.info['bins']['source'] + [0, 0, .03], .40, 90, -78, 34))).save(media() / 'left_over.jpg', quality=90, optimize=True)
    print(f"picture: left_over, seed {runs.seed[runs.left.idxmax()]}, {runs.left.max()} parts left", flush=True)


def one_picture(name, w=1600, h=1000):
    """a grip in the deep bin or on the tray, from the run with the most good picks"""
    runs = pd.read_csv(common.RESULTS / 'runs.csv', keep_default_na=False)
    if not runs.good.max():
        return
    r = Replay(int(runs.seed[runs.good.idxmax()]), w, h)
    ok = r.picks[r.picks.result == 'ok']
    show = ok[ok.part.isin(['bushing', 'dowel', 'cube8', 'slug', 'print', 'ring'])]      # parts that can be seen well between the fingers
    p = show.iloc[len(show) // 2] if len(show) else ok.iloc[len(ok) // 2]
    t = p.lift_t - .02
    cam = r.facing(t, .30 if name == 'tray' else .72, -20 if name == 'tray' else -46)
    r.shot(t, cam).save(media() / f'{name}.jpg', quality=90, optimize=True)
    print(f"picture: {name}, seed {r.S['seed']}, {p.part}", flush=True)


def storyboard(r, C, pk, cfg):
    """[start, end, speed, camera(t, share of the shot), note]. The first picks one by one, the rest of the run fast"""
    ok = pk[pk.result == 'ok'].reset_index(drop=True)
    early = list(ok.part[1:5])                                         # one of the first picks close up and slow, the next one from the wrist camera
    slow = next((1 + early.index(n) for n in cfg['grip_part'] if n in early), min(1, len(ok) - 1))
    wrist = min(slow + 1, len(ok) - 1)
    shots, t = [], 0.0
    if not r.wrist:
        wrist = -1
    for i in range(max(slow, wrist) + 1):
        p = ok.iloc[i]
        if i == wrist:
            shots.append((t, p.t_end, 1.5, lambda t, u: C['wrist'], 'wrist camera'))
        elif i == slow:
            near, g = r.facing(p.lift_t), p.lift_t - p.close_s
            shots += [(t, g - .35, 1.5, lambda t, u: C['target'].mix(near, min(1, u * 1.6)), ''), (g - .35, p.lift_t + .45, .4, lambda t, u: near, ''), (p.lift_t + .45, p.t_end, 1, lambda t, u: near.mix(C['target'], min(1, u * 1.8)), '')]
        elif i == 0:
            shots.append((t, p.t_end, 1, lambda t, u: C['wide'].mix(C['bins'], min(1, u * 1.5)), ''))
        else:
            shots.append((t, p.t_end, 1, lambda t, u: C['source'].mix(C['bins'], max(0, min(1, (u - .4) * 3))), ''))
        t = p.t_end
    return shots + [(t, r.end, 6, lambda t, u: C['side'].mix(C['after'], max(0, min(1, (u - .5) * 2))), '')]


def film(r, path, crf=29):
    """one run from start to end, then the numbers of all runs"""
    import imageio_ffmpeg
    C = cameras(r.info)
    S = json.loads((common.RESULTS / 'summary.json').read_text(encoding='utf-8')) if (common.RESULTS / 'summary.json').exists() else None
    shots = storyboard(r, C, r.picks, PICK)
    w, h = r.w, r.h
    enc = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                            '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-threads', '4', str(path)], stdin=subprocess.PIPE)
    n = 0
    for t0, t1, speed, cam, note in shots:
        k = max(2, int((t1 - t0) / speed * FPS))
        for i in range(k):
            t = t0 + (t1 - t0) * i / (k - 1)
            im = label(r.shot(t, cam(t, i / (k - 1))), r, t, speed, note)
            enc.stdin.write(im.tobytes())
            n += 1
    if S:                                                             # last picture with the numbers of all runs
        base = r.shot(r.end, C['after'])
        end = card(base.copy(), S)
        for i in range(int(4.5 * FPS)):
            enc.stdin.write(Image.blend(base, end, min(1, i / 15)).tobytes())
            n += 1
    enc.stdin.close()
    enc.wait()
    print(f'film: {path.name}, {n / FPS:.0f} s, {path.stat().st_size / 1e6:.1f} MB', flush=True)


def card(im, S):
    """end card"""
    s = im.height / 1080
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle((0, 0, im.width, im.height), fill=(20, 22, 25, 175))
    pm, pa, pb = S['parts_moved'], S['pick_attempts'], S['bins_emptied']
    x = round(150 * s)
    d.text((x, round(236 * s)), f"{S['gripper']}: {S['runs']} simulated runs", font=font(round(62 * s), True), fill='white')
    d.text((x, round(326 * s)), S['status'][:1].upper() + S['status'][1:], font=font(round(36 * s)), fill=(255, 190, 120, 255))
    rows = [(f"{pm['good']} of {pm['of']}", 'parts moved to the second bin'), (f"{pa['good']} of {pa['of']}", 'grips worked'), (f"{pb['good']} of {pb['of']}", 'bins emptied'),
            (f"{S['cycle_s']['median']:.1f} s", 'middle value for one pick and place')]
    for i, (a, b) in enumerate(rows):
        y = round((400 + 88 * i) * s)
        d.text((x, y), a, font=font(round(46 * s), True), fill='white')
        d.text((x + round(420 * s), y + round(8 * s)), b, font=font(round(36 * s)), fill=(215, 219, 224, 255))
    d.text((x, round(800 * s)), 'The gripper and the robot cell are designed, not built. Friction values are from tables, nothing was measured.', font=font(round(27 * s)), fill=(185, 190, 197, 255))
    return im


def main(bins=('shallow',), film_too=True, seed=None):
    media().mkdir(parents=True, exist_ok=True)
    for b in bins:
        if b != 'shallow':
            common.select(None, b)
            one_picture(b)
    common.select(None, 'shallow')
    seed = typical() if seed is None else seed
    r = Replay(seed, 1920, 1080)
    print(f"seed {seed}: {r.S['own_grip']} of {r.S['parts']} parts in {r.S['time_s']:.0f} s, {r.S['pushes']} pushes", flush=True)
    stills(r)
    worst()
    if film_too:
        film(r, media() / 'picking.mp4')


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--gripper', default=common.GRIPPER)
    a.add_argument('--bins', default='shallow,deep')
    a.add_argument('--stills', action='store_true')
    a.add_argument('--seed', type=int)
    a = a.parse_args()
    common.select(a.gripper, 'shallow')
    main(a.bins.split(','), not a.stills, a.seed)
