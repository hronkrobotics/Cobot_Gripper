"""Writes the 3D model and the data file of each gripper for the project page.

    python dev/site/tools/export_site_data.py                       all: mechanical/link, mechanical/rail and mechanical/iris
    python dev/site/tools/export_site_data.py rail                  only one
    python dev/site/tools/export_site_data.py rail=C:/some/folder   the table.py in that folder, shown on the page as "rail" and marked as a sample
Options: --frames 21   --max-mb 3   --steps (only the texts, no new model)

Out:  dev/site/models/<id>.glb   one node per part, equal parts share one mesh, meshopt compression
      dev/site/data/<id>.json    groups with their path over the opening, parts, items, build steps
Step texts come from  <table folder>/steps.json  or  dev/site/content/steps_<id>.json   (format: dev/site/README.md)
Plain names come from dev/site/content/part_names.json, the sentence about every part from dev/site/content/part_info.json,
prices and shop links from bom/olga.json. It also makes small web copies of the step pictures: dev/site/img/steps/<id>_<picture>.webp
Needs the CAD kit (mechanical/cadkit) and Node 18 or newer. Nothing else in the repo is changed.
"""
import fnmatch
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(SITE))
MECH = os.path.join(ROOT, 'mechanical')
sys.path[:0] = [os.path.join(MECH, 'cadkit'), SITE]
import build as site                                                 # the list of the pages with text
from asm import Asm
from build_guide import Guide, match, parts_of
MAT = {'petcf': 'PET-CF, printed', 'asagf': 'ASA-GF, printed', 'tpu': 'TPU, printed, soft', 'peba': 'PEBA, printed, soft', '6061': 'Aluminum 6061', 'steel': 'Steel', 'stainless': 'Stainless steel',
       'brass': 'Brass', 'pom': 'POM plastic', 'copper': 'Copper', 'pcb': 'Circuit board', 'rubber': 'Rubber'}
METAL = ('6061', 'steel', 'stainless', 'brass', 'copper')
NB = '\u00a0'                                                         # space that does not break a line
MIXED = re.compile(r'motor(?! plate)|cable$|lead$|board', re.I)          # bought things made of many materials: the page names none
FASTENER = re.compile(r'^(m\d|screw|dowel|insert|nut|washer)', re.I)


def r(v, n=3):
    """short number: 12.0 becomes 12, -0.0 becomes 0"""
    q = round(float(v), n)
    return int(q) if q == int(q) else q


def load(path, default=None):
    return json.load(open(path, encoding='utf8')) if os.path.exists(path) else default


def save(path, data):
    """one line per top-level entry, one line per part, item, step"""
    out = []
    for k, v in data.items():
        if isinstance(v, list) and v and isinstance(v[0], (dict, list)):
            t = '[\n' + ',\n'.join('  ' + json.dumps(q, ensure_ascii=False, separators=(',', ':')) for q in v) + '\n ]'
        else:
            t = json.dumps(v, ensure_ascii=False, separators=(',', ':'))
        out.append(f' {json.dumps(k)}: {t}')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write('{\n' + ',\n'.join(out) + '\n}\n')


# ---- names -----------------------------------------------------------------
def plain_name(part, d, names):
    for pat, text in names.items():
        if fnmatch.fnmatchcase(part, pat):
            return text
    if d.get('label'):
        return d['label']
    s = part.replace('_', ' ')
    m = re.match(r'^(?:screw )?m([\d.]+) ?x ?([\d.]+)(.*)$', s, re.I)
    if m:
        kind = {'cap': 'socket head', 'csk': 'countersunk', 'low': 'low head', 'button': 'button head', 'set': 'set screw'}
        rest = ' '.join(kind.get(w, w) for w in m[3].split())
        return f'Screw M{m[1]}{NB}x{NB}{m[2]}' + (f', {rest}' if rest else '')
    m = re.match(r'^m([\d.]+) (insert|washer|nyloc|nut)(.*)$', s, re.I) or re.match(r'^(insert|washer|nut) m([\d.]+)(.*)$', s, re.I)
    if m:
        a, b = (m[2], m[1]) if m[1][0].isdigit() else (m[1], m[2])
        return {'insert': 'Threaded insert', 'washer': 'Washer', 'nyloc': 'Locknut', 'nut': 'Nut'}[a.lower()] + f' M{b}{m[3]}'
    m = re.match(r'^dowel ?([\d.]+) ?x ?([\d.]+)', s, re.I)
    if m:
        return f'Dowel pin {m[1]}{NB}x{NB}{m[2]}'
    m = re.match(r'^b(\d{3,4})(.*)$', s)
    if m:
        return f'Ball bearing {m[1]}{m[2]}'
    if s != part or s[:1].islower():                                    # a file name, not a name for people
        return s[:1].upper() + s[1:]
    return s


# ---- what a part does, what it costs, where it comes from -----------------------
def info(gid, order, note):
    """{part: {does, cad, pack, shop, buy, files}}. cad: Canadian dollars for one piece, files: paths in the repository"""
    text = {k: v for k, v in load(os.path.join(SITE, 'content', 'part_info.json'), {}).items() if not k.startswith('_')}
    B = load(os.path.join(ROOT, 'bom', 'olga.json'))
    rate, shop = B['exchange_rate']['usd_cad'], {}
    for i in B['items']:
        if i['status'] != 'required' or not i.get('qty_' + gid):
            continue
        for n in re.split(r', ?', re.sub(r' [(](Link|Rail|Iris)[)]$', '', i['cad'])):
            p = i['primary']
            shop.setdefault(n, {'cad': r(p['price'] * (rate if p['currency'] == 'USD' else 1) / (p['pack'] or 1), 2), 'pack': p['pack'], 'shop': p['supplier'], 'buy': p['link']}
                            | ({'mat': 'Aluminum ' + m[0]} if (m := re.match(r'\d{4}( or \d{4})?(?=,)', i['spec'])) and i['id'].startswith('CU') else {}))
    out = {}
    for n in order:
        d = next((v for k, v in text.items() if fnmatch.fnmatchcase(f'{n}@{gid}', k if '@' in k else k + '@*')), None)
        if d is None:
            note.append(f'no sentence for {n} in part_info.json')
        q = ({'does': d} if isinstance(d, str) else d or {'does': ''}) | shop.get(n, {})
        if n == 'Board':                                                # the shop line is only the bare board, the price of the full one stands in the parts list
            q = {'does': q['does'], 'files': {'page': 'electrical/olga_board/README.md'}}
        u, low = n.replace(' ', '_'), n.replace(' ', '_').lower()
        F = {'stl': f'mechanical/{gid}/print/stl/{u}.stl', 'drawing': f'mechanical/{gid}/drawings/{low}.pdf', 'step': f'mechanical/{gid}/drawings/{low}.step'}
        F = {k: v for k, v in F.items() if os.path.exists(os.path.join(ROOT, v))}
        if F:
            q['files'] = q.get('files', {}) | F
        out[n] = q
    return out


def step_pictures(gid, folder):
    """{step number in steps.json: [names]}: web copies of mechanical/<id>/guide/step_*.jpg"""
    from PIL import Image
    src, dst, out = os.path.join(folder, 'guide'), os.path.join(SITE, 'img', 'steps'), {}
    if not os.path.isdir(src):
        return out
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        m = re.fullmatch(r'step_(\d+)([a-z]?)\.jpg', f)
        if not m:
            continue
        a, b = os.path.join(src, f), os.path.join(dst, f'{gid}_{m[1]}{m[2]}.webp')
        if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a):
            im = Image.open(a).convert('RGB')
            im.thumbnail((1200, 1200))
            im.save(b, quality=80)
        w, h = Image.open(b).size
        out.setdefault(int(m[1]), []).append([os.path.basename(b), w, h])
    return out


# ---- motion ----------------------------------------------------------------
def quat(R):
    """rotation matrix (numpy 3x3) to x, y, z, w"""
    from scipy.spatial.transform import Rotation
    q = Rotation.from_matrix(R).as_quat()
    return -q if q[3] < 0 else q


def motion(T, ops):
    """[{name, q, pos, axis, deg, x, y, z, sx, sy, sz}]: the turn is given as one angle about one axis, counted on over full turns.
    sx, sy, sz: a table may stretch a group along its own axes, that is how springs are shown"""
    import numpy as np
    from frames import matrix4
    from scipy.spatial.transform import Rotation
    FINE = 24                                                           # steps between two exported frames, so that fast parts are followed over full turns
    fine = [ops[0] + (ops[-1] - ops[0]) * k / (FINE * (len(ops) - 1)) for k in range(FINE * (len(ops) - 1) + 1)]
    G = [T.groups(o) for o in fine]
    out = []
    for name in G[0]:
        M = np.array([matrix4(g[name]) for g in G], float)
        size = np.linalg.norm(M[:, :3, :3], axis=1)
        M[:, :3, :3] /= size[:, None, :]
        R0, P = M[0, :3, :3], M[:, :3, 3]
        if np.linalg.det(R0) < 0:
            raise ValueError(f'group {name} is mirrored, use a turned frame')
        d = {'name': name}
        vec = Rotation.from_matrix(M[1:, :3, :3] @ np.transpose(M[:-1, :3, :3], (0, 2, 1))).as_rotvec()      # small turns in the world
        turn = np.linalg.norm(vec, axis=1)
        if turn.max() > 1e-6:
            axis = vec[turn.argmax()] / turn.max()
            k = int(np.abs(axis).argmax())
            axis = axis * (1 if axis[k] > 0 else -1)
            along = vec @ axis
            if np.linalg.norm(vec - along[:, None] * axis, axis=1).max() > 1e-4:
                raise ValueError(f'group {name} turns about more than one axis, the page cannot show that')
            deg = np.degrees(np.concatenate([[0], np.cumsum(along)]))[::FINE]
            d['axis'] = [r(v, 5) for v in axis]
            d['deg'] = [r(v) for v in deg]
        d['q'] = [r(v, 6) for v in quat(R0)]
        P = P[::FINE]
        d['pos'] = [r(v) for v in P[0]]
        for i, c in enumerate('xyz'):                                   # only what moves
            if np.ptp(P[:, i]) > 5e-4:
                d[c] = [r(v) for v in P[:, i]]
            if np.abs(size[:, i] - 1).max() > 1e-4:
                d['s' + c] = [r(v, 4) for v in size[::FINE, i]]
        out.append(d)
    return out


# ---- exploded view -----------------------------------------------------------
def explode(T, place, meshes, vol, rules):
    """one shift in world mm for every item. Big parts move away from the middle, mostly along Y, the direction the grippers are stacked in.
    Screws and other small parts stay in line with the part they sit in and come out along their own axis.
    explode() in table.py is not used here (it moves only some parts). "explode" in steps.json changes single parts."""
    import numpy as np
    from frames import matrix4
    from scipy.spatial import cKDTree
    W, small, cen = [], [], []
    for i, g, part, f, step in place:
        v = meshes[part][0]
        m = np.array(matrix4(f))
        w = v @ m[:3, :3].T + m[:3, 3]
        W.append(w); cen.append((w.min(0) + w.max(0)) / 2)
        small.append(bool(FASTENER.match(part)) or (T.PARTS[part]['kind'] == 'bought' and np.linalg.norm(np.ptp(v, axis=0)) < 32))
    lo, hi = np.min([w.min(0) for w in W], 0), np.max([w.max(0) for w in W], 0)
    C = (lo + hi) / 2
    big = [i for i in range(len(W)) if not small[i]]
    S = [None] * len(W)
    for i in big:
        S[i] = (cen[i] - C) * (0.55, 1.7, 0.35)
    for i in big:                                                       # covers go past everything they were around
        a, b = W[i].min(0), W[i].max(0)
        inside = [j for j in big if j != i and np.all(cen[j] > a) and np.all(cen[j] < b)]
        if np.linalg.norm(b - a) > 120 and len(inside) > 3 and vol[place[i][2]] < 0.3 * np.prod(b - a):
            if cen[i][1] > np.mean([cen[j][1] for j in inside]):
                S[i][1] = max(S[i][1], max(W[j][:, 1].max() + S[j][1] for j in inside) - a[1] + 10)
            else:
                S[i][1] = min(S[i][1], min(W[j][:, 1].min() + S[j][1] for j in inside) - b[1] - 10)
    tree = {i: cKDTree(W[i]) for i in big}
    for i, (_, g, part, f, step) in enumerate(place):
        if S[i] is not None:
            continue
        o, z = np.array(f[0]), np.array(f[3])
        ext = np.ptp(meshes[part][0], axis=0)
        if FASTENER.match(part):
            ax = z
        else:                                                           # the odd one out of the three sizes is the axis of a round part
            k = max(range(3), key=lambda k: abs(ext[k] - (ext.sum() - ext[k]) / 2))
            ax = np.array(f[1 + k])
        probe = W[i] if len(W[i]) < 200 else W[i][::max(1, len(W[i]) // 200)]
        dist = [(np.min(tree[j].query(probe)[0]) + np.abs(tree[j].query(o)[0]) + (0 if place[j][1] == g else 3), j) for j in big]
        host = min(dist)[1] if dist else None
        base = S[host] if host is not None else np.zeros(3)
        if re.match(r'^(screw|m[\d.]+ ?x|dowel|insert|m[\d.]+_insert)', part, re.I):
            s = -1.0                                                    # +Z of a screw points to its tip
        else:
            ref = cen[host] if host is not None else C
            s = 1.0 if (cen[i] - ref) @ ax >= 0 else -1.0
        S[i] = base + ax * s * {True: 28.0, False: 18.0}[bool(FASTENER.match(part))]
    for i, (_, g, part, f, step) in enumerate(place):
        for pat, v in rules.items():
            if fnmatch.fnmatchcase(part, pat):
                S[i] = np.array(v, float)
    return S


# ---- steps -------------------------------------------------------------------
def address(link, folder, gid):
    """a link of steps.json as the page needs it: the page of this site with that text, or the file on GitHub"""
    path, _, place = link.partition('#')
    f = os.path.relpath(os.path.join(folder, path), ROOT).replace(os.sep, '/') if path else f'mechanical/{gid}/BUILD.md'
    if not os.path.exists(os.path.join(ROOT, f)):
        raise SystemExit(f'{gid}/steps.json: {link} leads to no file')
    page = next((n for _, n, _, q in site.DOCS if q == f), None)
    return (f'docs/{page}.html' if page else f'{site.GITHUB}/blob/main/{f}') + ('#' + place if place else '')


def rows(G, s, order):
    """what one step needs, with the numbers of the guide and its pictures: [number or letter, name or '', pieces, from or '', place in "parts" or None, link or '']"""
    out = []
    for k, (part, count) in enumerate(G.new(s['step'])):
        say = next((v for q, v in s.get('say', {}).items() if match(part, '', [q])), {})
        other = G.stand[s['step']].get(part) or {}                      # a printed trial part that stands in for the metal one
        out.append([str(k + 1), say.get('part') or other.get('name', ''), say.get('pieces', count), say.get('from') or ('printed' if other else ''), None if other else order.index(part), ''])
    for q in s.get('also', []):
        shop = (G.shop.get(q.get('id')) or {}).get('primary') or {}
        out.append([q.get('no', ''), q['part'], q.get('pieces', 1), q.get('from', 'bought'), None, shop.get('link', '')])
    return out


def read_steps(T, folder, gid, place, label, grams, middle):
    """(steps for the page, step number of every item, rules for the exploded view, notes)"""
    note = []
    src = load(os.path.join(folder, 'steps.json'))
    if src is None:
        q = os.path.join(SITE, 'content', f'steps_{gid}.json')
        src = load(q)
        if src and src.get('for') not in (None, T.NAME):
            note.append(f'steps_{gid}.json is written for "{src["for"]}", this table is "{T.NAME}": texts not used')
            src = None
    src = src or {}
    text = {s['step']: s for s in src.get('steps', [])}
    num = [p[4] for p in place]
    for s in src.get('steps', []):                                      # "parts" takes parts out of the step the table gave them
        for pat in s.get('parts', []):
            hit = [i for i, p in enumerate(place) if fnmatch.fnmatchcase(p[2], pat)]
            if not hit:
                note.append(f'step {s["step"]}: no part called {pat}')
            for i in hit:
                num[i] = s['step']
    order = sorted(set(num) | set(text))
    out = []
    for n in order:
        s = text.get(n)
        new = sorted((i for i in range(len(place)) if num[i] == n), key=lambda i: -grams[place[i][2]])
        got = list(dict.fromkeys(label[place[i][2]] for i in new))      # heaviest first
        if s is None:
            note.append(f'step {n} has no text yet: {", ".join(got[:4])}')
            s = {'title': 'Add: ' + (got[0] if got else 'parts'), 'text': 'Text comes later. New parts: ' + ', '.join(got) + '.'}
        elif not got:
            note.append(f'step {n} "{s["title"]}" has no parts in the table')
        d = {'n': n, 'title': s['title'], 'do': parts_of(s.get('text', ''))}      # [letter, title, actions], the same as in BUILD.md
        first = d['do'][0][0]
        d['notes'] = [(s.get('caption', ''), s.get('part', first)), *((q.get('text', ''), q.get('part', first)) for q in s.get('more', []))]      # words and letter for the pictures, the first one too
        if s.get('links'):
            d['links'] = [[w, address(q, folder, gid)] for w, q in s['links'].items()]
        for k in ('tools', 'torque', 'warn', 'check', 'minutes', 'view', 'open', 'from'):
            if s.get(k) not in (None, '', []):
                d[k] = s[k]
        w = sum(grams[place[i][2]] for i in new)
        if new and 'view' not in d and w and sum(grams[place[i][2]] * middle[i] for i in new) / w < -20:
            d['back'] = True                                            # the new parts sit on the rear side: the page turns the gripper
        out.append(d)
    at = {n: k + 1 for k, n in enumerate(order)}
    return out, [at[n] for n in num], src.get('explode', {}), note


# ---- one gripper ---------------------------------------------------------------
def one(gid, folder, frames, max_mb, texts_only):
    import numpy as np
    from frames import matrix4
    A = Asm(folder)
    T = A.T
    names = {k: v for k, v in load(os.path.join(SITE, 'content', 'part_names.json'), {}).items() if not k.startswith('_')}
    ops = [min(T.OPENINGS) + (max(T.OPENINGS) - min(T.OPENINGS)) * k / (frames - 1) for k in range(frames)]
    place, meshes, bad = [], {}, []
    for p in A.place(ops[0]):
        if p[2] in bad:
            continue
        if p[2] not in meshes:
            try:
                meshes[p[2]] = A.mesh(p[2])
            except Exception as e:                                      # one broken part must not stop the page
                bad.append(p[2]); print(f'   LEFT OUT {p[2]}: {type(e).__name__} {e}'); continue
        place.append(p)
    order = list(meshes)
    label = {n: plain_name(n, T.PARTS[n], names) for n in order}
    steps, num, rules, note = read_steps(T, folder, gid, place, label, {n: A.grams(n) for n in order}, [float(A.world_mesh(p[2], p[3])[0][:, 1].mean()) for p in place])
    about = info(gid, order, note)
    same = (load(os.path.join(folder, 'steps.json')) or {}).get('same', {})      # one bought thing that the model shows in two pieces, because its ends move apart
    pics = step_pictures(gid, folder)
    for s in steps:
        words = s.pop('notes')
        s['pics'] = [q + list(words[i] if i < len(words) else ('', s['do'][0][0])) for i, q in enumerate(pics.get(s['n'], []))]      # file, width, height, words, letter of the part
    if os.path.exists(os.path.join(folder, 'steps.json')):
        G = Guide(A)
        for s, q in zip(steps, G.steps, strict=True):
            s['rows'] = rows(G, q, order)
    G0 = T.groups(ops[0])
    gi = {g: k for k, g in enumerate(G0)}
    parts = []
    for n in order:
        v, t = meshes[n]
        d = T.PARTS[n]
        e = np.ptp(v, axis=0)
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1).sum() / 2
        sig = hashlib.sha1(f"{d['kind']} {e.round(1).tolist()} {float(area):.3g} {A.vol[n]:.3g} {len(t)}".replace('-0.0', '0.0').encode()).hexdigest()[:8]
        mat = '' if d['kind'] == 'bought' and MIXED.search(label[n]) else MAT.get(d.get('mat'), d.get('mat', ''))
        if d['kind'] == 'bought' and 'printed' in mat:                   # a bought part is never printed: rubber strips, cables with a soft jacket
            mat = 'Rubber' if 'Strip' in label[n] else ''
        parts.append({'id': n, 'name': label[n], 'made': d['kind'], 'mat': mat, 'g': r(A.grams(n), 2 if A.grams(n) < 10 else 1), 'n': 0 if n in same else sum(p[2] == n for p in place), 'sig': sig} | about[n])
    at = {p['id']: p for p in parts}
    for n, other in same.items():                                       # the page counts and names both pieces as one part
        at[n].update(sig=at[other]['sig'], of=other)
    shift = explode(T, place, meshes, A.vol, rules)
    items = []
    for i, p in enumerate(place):
        R = np.array(matrix4(G0[p[1]]))[:3, :3]
        items.append([order.index(p[2]), gi[p[1]], num[i]] + [r(q, 1) for q in shift[i] @ R])       # in the frame of its group
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)                          # room the gripper needs over the whole stroke
    for o in ops[::5] + [ops[-1]]:
        for q in A.place(o):
            if q[2] in meshes:
                v, _ = A.world_mesh(q[2], q[3])
                lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
    glb = os.path.join(SITE, 'models', gid + '.glb')
    if not texts_only or not os.path.exists(glb):
        pack(A, T, place, meshes, order, label, G0, gi, glb, max_mb)
    tot = sum(p['g'] * p['n'] for p in parts)
    real = os.path.normcase(os.path.abspath(folder)) == os.path.normcase(os.path.join(MECH, gid))       # any other table is only a stand-in
    save(os.path.join(SITE, 'data', gid + '.json'), {
        'about': 'written by dev/site/tools/export_site_data.py, do not edit', 'id': gid, 'name': T.NAME, 'sample': not real or None, 'model': f'models/{gid}.glb', 'bytes': os.path.getsize(glb),
        'version': hashlib.sha1(open(glb, 'rb').read()).hexdigest()[:8], 'mass': r(tot, 0), 'box': [[r(v, 1) for v in lo], [r(v, 1) for v in hi]], 'open': [r(o, 2) for o in ops],
        'groups': motion(T, ops), 'parts': parts, 'items': items, 'steps': steps})
    print(f'{gid}: {T.NAME}, {len(parts)} different parts, {len(items)} placed, {len(steps)} steps, {tot:.0f} g, model {os.path.getsize(glb) / 1e6:.2f} MB, data {os.path.getsize(os.path.join(SITE, "data", gid + ".json")) / 1e3:.0f} kB')
    for q in note:
        print('   note:', q)


def pack(A, T, place, meshes, order, label, G0, gi, glb, max_mb):
    """hands the raw meshes to pack_glb.mjs, which thins, compresses and writes the model"""
    import numpy as np
    from frames import matrix4
    os.makedirs(os.path.dirname(glb), exist_ok=True)

    def trs(f):
        m = np.array(matrix4(f), float)
        size = np.linalg.norm(m[:3, :3], axis=0)
        m[:3, :3] /= size
        flip = np.linalg.det(m[:3, :3]) < 0                              # a mirrored part gets a negative scale
        R = m[:3, :3] * ((-1, 1, 1) if flip else (1, 1, 1))
        return {'t': [r(v, 4) for v in m[:3, 3]], 'q': [r(v, 7) for v in quat(R)], 'flip': bool(flip), 's': [r(v, 5) for v in size]}
    with tempfile.TemporaryDirectory() as tmp:
        raw, at = open(os.path.join(tmp, 'raw.bin'), 'wb'), 0
        P = []
        for n in order:
            v, t = meshes[n]
            v, t = v.astype('<f4'), t.astype('<u4')
            raw.write(v.tobytes()); raw.write(t.tobytes())
            P.append({'name': label[n], 'v': [at, len(v)], 't': [at + v.nbytes, len(t)], 'col': [r(c, 3) for c in A.colour(n)], 'metal': T.PARTS[n].get('mat') in METAL})
            at += v.nbytes + t.nbytes
        raw.close()
        J = {'name': T.NAME, 'max': max_mb * 1e6, 'raw': os.path.join(tmp, 'raw.bin'), 'out': glb, 'parts': P, 'groups': [{'name': g, **trs(f)} for g, f in G0.items()],
             'items': [{'part': order.index(p[2]), 'group': gi[p[1]], **trs(T.CH[p[0]][2])} for p in place]}
        json.dump(J, open(os.path.join(tmp, 'job.json'), 'w', encoding='utf8'))
        q = subprocess.run(['node', os.path.join(HERE, 'pack_glb.mjs'), os.path.join(tmp, 'job.json')], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8')
        print(q.stdout.rstrip())
        if q.returncode:
            raise SystemExit('pack_glb.mjs stopped:\n' + q.stderr)


def main(a):
    opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    frames, mb = opt('--frames', 21), opt('--max-mb', 3.0)
    if '--one' in a:
        k = a.index('--one')
        return one(a[k + 1], a[k + 2], frames, mb, '--steps' in a)
    skip = {a[a.index(k) + 1] for k in ('--frames', '--max-mb') if k in a}
    todo = [q for q in a if not q.startswith('--') and q not in skip] or ['link', 'rail', 'iris']
    fail = 0
    for q in todo:
        gid, _, folder = q.partition('=')
        folder = os.path.abspath(folder) if folder else os.path.join(MECH, gid)
        if not os.path.exists(os.path.join(folder, 'table.py')):
            print(f'{gid}: no table.py in {folder}'); fail = 1; continue
        # an own process for every gripper, because both have a module called "table"
        fail |= subprocess.run([sys.executable, os.path.abspath(__file__), '--one', gid, folder] + [x for x in a if x == '--steps'] + ['--frames', str(frames), '--max-mb', str(mb)], stdin=subprocess.DEVNULL).returncode
    return fail


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    sys.exit(main(sys.argv[1:]))
