"""Last step before publishing. Reads the costs from bom/olga.json and the sizes for the two line drawings from the CAD, writes names and
numbers into index.html, so that search engines, link previews and readers without JavaScript see them too, makes the web pictures and
checks the page. Run python tools/text_numbers.py first, it fills the other numbers of facts.json.

    python site/tools/stamp.py            write and check
    python site/tools/stamp.py --check    only check
The page also works without this step, it fills itself in the browser.
"""
import html
import importlib.util
import json
import math
import os
import re
import sys

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SITE)
C, F = (json.load(open(os.path.join(SITE, 'data', f), encoding='utf8')) for f in ('config.json', 'facts.json'))
bad = []


def number(n, v):
    """the same rules as number() in page.js: 1.26 kg, C$1,062"""
    t = f"{v:,.{n['digits']}f}" if 'digits' in n else f'{v:,}'
    return n['unit'] + t if n['unit'].endswith('$') else f"{t} {n['unit']}".strip()


def value(path):
    """the same rules as value() in page.js"""
    at = path.split('.')
    n = F['numbers'].get(at[0])
    if n and len(at) == 2 and at[1] in ('rail', 'link'):
        return number(n, n[at[1]])
    for d in (C, F):
        for k in at:
            d = d.get(k) if isinstance(d, dict) else None
        if d is not None:
            return fill(d) if isinstance(d, str) else str(d)
    bad.append(f'no value for "{path}"')
    return ''


def fill(s):
    return re.sub(r'\{([\w.]+)\}', lambda m: value(m[1]), s)


def strings(d, path=''):
    if isinstance(d, dict):
        for k, v in d.items():
            yield from strings(v, f'{path}.{k}')
    elif isinstance(d, list):
        for k, v in enumerate(d):
            yield from strings(v, f'{path}.{k}')
    elif isinstance(d, str):
        yield path[1:], d


# ---- costs: the rows of the table from the parts list ------------------------------------------------------
def costs():
    """every row of facts.json names items, groups or delivery of bom/olga.json. True if a number is new"""
    B = json.load(open(os.path.join(ROOT, 'bom', 'olga.json'), encoding='utf8'))
    group, rate, rows, new = {i['id']: i['group'] for i in B['items']}, B['exchange_rate']['usd_cad'], F['cost']['rows'], False
    single = {i for r in rows for i in r.get('items', [])}
    for g in ('link', 'rail'):
        c = next(c for c in B['cost_cases'] if (c['gripper'], c['id']) == (g, F['cost']['case']))
        left = {l['id']: l['cost'] * (rate if l['currency'] == 'USD' else 1) for l in c['lines']}
        for r in rows:
            ids = [i for i in left if i in r.get('items', []) or (group[i] in r.get('groups', []) and i not in single)]
            v = round(sum(left.pop(i) for i in ids) + (sum(s['delivery'] or 0 for s in c['suppliers'].values()) if r.get('delivery') else 0))
            new, r[g] = new or r.get(g) != v, v
        if left:
            bad.append(f'facts.json, cost: no row for {", ".join(left)}')
        k = F['numbers']['cost_all'][g]                                  # filled by text_numbers.py
        if abs(k - c['total_cad']) > 1:
            bad.append(f"facts.json, cost_all.{g}: {k}, the parts list says {c['total_cad']:.0f}. Run python tools/text_numbers.py")
    return new


# ---- sizes for the line drawings of mechanisms.js, read from params.py of both grippers -----------------------
def rounded(pts):
    """outline [(x, z, radius)] as a list of points, every corner in short pieces"""
    out = []
    for i, (x, z, r) in enumerate(pts):
        a, c = pts[i - 1], pts[(i + 1) % len(pts)]
        u, v = [(q[0] - x, q[1] - z) for q in (a, c)]
        lu, lv = math.hypot(*u), math.hypot(*v)
        u, v = (u[0] / lu, u[1] / lu), (v[0] / lv, v[1] / lv)
        half = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))) / 2
        if r < 0.5 or half > 1.55:
            out.append((x, z)); continue
        t = min(r / math.tan(half), 0.499 * lu, 0.499 * lv)
        r, m = t * math.tan(half), math.hypot(u[0] + v[0], u[1] + v[1])
        cx, cz = (q + (k + l) / m * r / math.sin(half) for q, k, l in ((x, u[0], v[0]), (z, u[1], v[1])))
        a0, a1 = (math.atan2(z + q[1] * t - cz, x + q[0] * t - cx) for q in (u, v))
        d = math.atan2(math.sin(a1 - a0), math.cos(a1 - a0))
        n = max(2, round(abs(d) / 0.15))
        out += [(cx + r * math.cos(a0 + d * k / n), cz + r * math.sin(a0 + d * k / n)) for k in range(n + 1)]
    return out


def sizes(g):
    """what mechanisms.js needs of one gripper. Lists of points are (x, z) seen from the front, or (x, y) seen from above, in mm"""
    M = {}
    for name in ('params', 'params_body'):
        spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'mechanical', g, name + '.py'))
        M[name] = importlib.util.module_from_spec(spec)
        sys.modules[name] = M[name]                                      # params_body imports params
        spec.loader.exec_module(M[name])
    P, B = M['params'], M['params_body']
    q = [(x, max(z, 0.0), r) for x, z, r in B.outline()]
    d = {'body': rounded(q)}
    if g == 'link':
        end = P.PHI + P.PARK                                             # the middle of the parking place is before this
        d |= dict(axis=P.MZ, disc=P.CAM_R, groove=P.GROOVE_W, roller=P.ROLL_R, a=P.A, off=P.OFF, arm=P.R, pad=P.T_PAD, seat=P.H_SEAT, eye=P.EYE, lever=(P.LEV_R, P.LEV_G),
                  spring=(P.SPR_IN, P.SPR_OUT), turn=[(end * k / 60, P.opening(end * k / 60)) for k in range(61)], grooves=[P.groove(s, 61) for s in (1, -1)], tip=P.TIP_Z - P.SEAT_Z)
    else:
        d |= dict(half=(B.W, B.YO), slot=P.SLOT_Y, gear=P.RP, rack=(P.RACK_X, P.RACK_L, P.RACK_Y, P.RACK_BACK), rail=(P.RAIL_L, P.RAIL_FRONT, P.RAIL_Y), block=(P.BLK_X, P.BLOCK_Y, P.RAIL_Y - 2.2),
                  jaw=[(P.JAW_X[0], P.JAW_Y[0]), (P.JAW_X[0], P.JAW_Y[1]), (P.NECK_X0, P.JAW_Y[1]), (P.NECK_X0, P.NECK_Y1), (P.JAW_X[1], P.NECK_Y1), (P.JAW_X[1], -P.SEAT_Y), (P.SEAT_X0, -P.SEAT_Y), (P.SEAT_X0, P.JAW_Y[0])],
                  seat=P.SEAT_Z, tip=P.TIP_Z - P.SEAT_Z, end=P.motor_deg(P.STROKE))
    short = lambda v: [short(i) for i in v] if isinstance(v, (list, tuple)) else round(float(v), 2)
    return {k: short(v) for k, v in d.items()}


def drops():
    """the point of the force chart where the motor of OLGA Link stops to help, from tools/numbers.json. True if it is new"""
    K, new = json.load(open(os.path.join(ROOT, 'tools', 'numbers.json'), encoding='utf8')), False
    for c in F['charts']:
        for g in c.get('drop', {}):
            v = [K[f'{g}.{k}']['value'] for k in ('grip_wide_mm', 'grip_always_wide_N')]
            new, c['drop'][g] = new or v != c['drop'][g], v
    return new


def drawings():
    """text of data/mechanisms.json, or the old text when the CAD cannot be read right now"""
    f = os.path.join(SITE, 'data', 'mechanisms.json')
    old = open(f, encoding='utf8').read() if os.path.exists(f) else ''
    sys.dont_write_bytecode = True
    try:
        t = json.dumps({'about': 'sizes for mechanisms.js, written by site/tools/stamp.py from params.py of both grippers, do not edit'} | {g: sizes(g) for g in ('link', 'rail')}, separators=(',', ':'))
    except Exception as e:                                               # a name in params.py has changed
        bad.append(f'line drawings: the sizes cannot be read from the CAD, {type(e).__name__}: {e}. See sizes() in stamp.py')
        return f, old, old
    return f, old, t + '\n'


def pictures():
    from PIL import Image
    for k, p in F['pictures'].items():
        src, out = os.path.join(ROOT, p.get('from', '')), os.path.join(ROOT, p['src'])
        if p.get('from') and os.path.exists(src) and (not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src)):
            im = Image.open(src).convert('RGBA')
            im.thumbnail((1400, 1400))
            im.save(out, quality=82)
            print(f'picture {k}: {os.path.getsize(out) / 1e3:.0f} kB')


def link(to):
    return C['repo'] if to == 'repo' else C['author']['url'] if to == 'author' else f"{C['repo']}/{'blob' if re.search(r'[.]\w+$', to) else 'tree'}/{C['branch']}/{to}"


def main(check):
    f = os.path.join(ROOT, 'index.html')
    s = old = open(f, encoding='utf8').read()
    e = lambda t: html.escape(t, quote=True)
    new, (df, dold, dnew) = [costs(), drops()], drawings()
    new = any(new)
    if new and check:
        bad.append('facts.json: the cost rows or the force chart are older than bom/olga.json and tools/numbers.json, run stamp.py')
    if dnew != dold and check:
        bad.append('data/mechanisms.json is older than the CAD, run stamp.py')
    if not check:
        if new:                                                          # the same format as tools/text_numbers.py
            json.dump(F, open(os.path.join(SITE, 'data', 'facts.json'), 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=2)
        if dnew != dold:
            open(df, 'w', encoding='utf8', newline='\n').write(dnew)
        pictures()
    text = f"Two low-cost robot grippers you can build at home: {value('link.name')} for bins, {value('rail.name')} for tables. Same motor, board, fingers and robot plate. Designed, not built, not tested."
    title = f"{C['title']}, {C['long']}"
    head = [f"<title>{e(title)}</title>", f'<meta name="description" content="{e(text)}">', f"<meta property=\"og:title\" content=\"{e(title)}\"><meta property=\"og:type\" content=\"website\">",
            f'<meta property="og:description" content="{e(text)}">', f"<meta property=\"og:image\" content=\"{e(C['page'])}site/img/share.jpg\"><meta name=\"twitter:card\" content=\"summary_large_image\">", f"<link rel=\"canonical\" href=\"{e(C['page'])}\">"]
    s = re.sub(r'(<!-- stamp:head.*?-->\n).*?(<!-- /stamp:head -->)', lambda m: m[1] + '\n'.join(head) + '\n' + m[2], s, flags=re.S)
    s = re.sub(r'(<(\w+)\b[^>]*\bdata-t="([^"]+)"[^>]*>)[^<]*(</\2>)', lambda m: m[1] + e(value(m[3])) + m[4], s)
    s = re.sub(r'<a data-to="([^"]+)"(?: href="[^"]*")?', lambda m: f'<a data-to="{m[1]}" href="{e(link(m[1]))}"', s)
    if not check:
        if s != old:
            open(f, 'w', encoding='utf8', newline='\n').write(s)
        share()
    elif s != old:
        bad.append('index.html is older than config.json or facts.json, run stamp.py')
    # ---- checks
    for name in ('config.json', 'facts.json', 'mechanisms.json', 'rail.json', 'link.json'):
        q = os.path.join(SITE, 'data', name)
        if not os.path.exists(q):
            bad.append(f'{name} is missing'); continue
        for path, t in strings(json.load(open(q, encoding='utf8'))):
            if '\u2014' in t or '\u2013' in t:
                bad.append(f'{name}, {path}: long dash in "{t[:60]}"')
            if name == 'facts.json' and path != 'about':
                fill(t)
    if '\u2014' in s:
        bad.append('index.html: long dash')
    for k in ('hero', 'table'):
        bad.extend(f'facts.json, {k}: no number called {n}' for n in F[k] if n not in F['numbers'])
    bad.extend(f'facts.json, chart {c["id"]}: no number called {n}' for c in F['charts'] for n in c.get('numbers', []) if n not in F['numbers'])
    bad.extend(f'facts.json, picture {k}: {p["from"]} is not there yet, the page leaves it out' for k, p in F['pictures'].items() if not os.path.exists(os.path.join(ROOT, p['src'])))
    want = [c['src'] for c in F['charts'] if c.get('src')] + ['site/img/still_rail.webp', 'site/img/still_link.webp', 'site/img/share.jpg'] + [q.get('path') or q.get('link') for k in ('files', 'software') for q in F[k] if not q.get('href')]
    bad.extend(f'not in the repository: {w}' for w in want if not os.path.exists(os.path.join(ROOT, w)))
    bad.extend(f'not in the repository: {w}' for w in re.findall(r'data-to="([^"]+)"', s) if w not in ('repo', 'author') and not os.path.exists(os.path.join(ROOT, w)))
    for g in ('rail', 'link'):
        q = os.path.join(SITE, 'data', g + '.json')
        d = json.load(open(q, encoding='utf8')) if os.path.exists(q) else {'sample': True}
        if d.get('sample'):
            bad.append(f'{g}: still the sample model')
            continue
        m, o = F['numbers']['mass'][g], F['numbers']['opening'][g]        # the page must say what the CAD says
        if abs(d['mass'] / 1000 - m) > 0.03 * m:
            bad.append(f"facts.json, mass.{g}: the page says {m} kg, the parts of the CAD add up to {d['mass'] / 1000:.2f} kg")
        if abs(d['open'][-1] - o) > 0.5:
            bad.append(f"facts.json, opening.{g}: the page says {o} mm, the CAD opens to {d['open'][-1]} mm")
    if F.get('draft'):
        bad.append('facts.json: "draft" is still true, set it to false when the numbers are final')
    print('\n'.join('TO DO  ' + b for b in dict.fromkeys(bad)) or 'all fine')
    return 1 if bad and check else 0


def share():
    """picture for link previews, 1200 x 630"""
    from PIL import Image
    A = [os.path.join(SITE, 'img', f'still_{g}.webp') for g in ('link', 'rail')]
    if all(map(os.path.exists, A)):
        im = Image.new('RGB', (1200, 630), '#d6d3cc')
        for k, a in enumerate(A):
            q = Image.open(a).convert('RGBA').resize((600, 600), Image.LANCZOS)
            im.paste(q, (600 * k, 15), q)
        im.save(os.path.join(SITE, 'img', 'share.jpg'), quality=86)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    sys.exit(main('--check' in sys.argv))
