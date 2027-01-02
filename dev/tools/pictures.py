"""All pictures of the documents, made from the CAD in one go.

    python dev/tools/pictures.py                 all of them (about 15 s each)
    python dev/tools/pictures.py link_* board    only these names
    python dev/tools/pictures.py --check         changes nothing: which are missing, older than the CAD, or not used in any page

The lists are docs/img/pictures*.json, one for every part of the documents. Every entry has "name" (the file is docs/img/<name>.jpg), "alt" (one sentence for people who can not see it) and one of
    "g": "link", "view": "iso", "args": "open=60 hide=Front?Shell cut=y<0 zoom=1.2"    a render of the CAD, words as in mechanical/cadkit/photo.py
    "pair": ["link_hero", "rail_hero"]                                                  two pictures side by side
    "from": "dev/simulation/mujoco/results/link/bin.png"                                    a picture that another tool has written, made smaller
    "drawing": "setup"                                                                      no render: the function drawing_setup of mechanical/cadkit/build_guide.py
Optional: "w", "h" in pixels (1500 x 1125).
Needs the Python of the CAD kit, Pillow, and BPY_PYTHON for the renders (see mechanical/cadkit/photo.py)."""
import fnmatch
import glob
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'docs', 'img')
W, H = 1500, 1125


def cad_time(g):
    d = os.path.join(ROOT, 'mechanical', g)
    f = [os.path.join(d, n) for n in os.listdir(d) if n.endswith('.py')] + [os.path.join(ROOT, 'mechanical', 'common', n) for n in ('olga_shared.py', 'olga_shared_parts.py', 'fingers.py')]
    return max(os.path.getmtime(x) for x in f)


def save(im, name, w, h):
    from PIL import Image
    im = im.convert('RGB')
    im.thumbnail((w, h), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.jpg'), quality=87, optimize=True, progressive=True)


def main(argv):
    from PIL import Image
    L = [x for f in sorted(glob.glob(os.path.join(OUT, 'pictures*.json'))) for x in json.load(open(f, encoding='utf8'))]
    names = [x['name'] for x in L]
    assert len(set(names)) == len(names), 'a name stands twice: ' + ', '.join(sorted({n for n in names if names.count(n) > 1}))
    path = lambda n: os.path.join(OUT, n + '.jpg')
    if '--check' in argv:
        text = ''
        for d, dirs, files in os.walk(ROOT):
            dirs[:] = [q for q in dirs if q not in ('.git', '_media_in', 'node_modules', '__pycache__')]
            for f in files:
                if f.endswith(('.md', '.html')) or f == 'facts.json':
                    text += open(os.path.join(d, f), encoding='utf8', errors='replace').read()
        bad = 0
        for x in L:
            n = x['name']
            why = [] if os.path.exists(path(n)) else ['missing']
            if not why and 'g' in x and os.path.getmtime(path(n)) < cad_time(x['g']):
                why.append('older than the CAD')
            if n + '.jpg' not in text and not any(n in q.get('pair', []) for q in L):
                why.append('not used in any page')
            if not x.get('alt'):
                why.append('no alt text')
            bad += bool(why)
            if why:
                print(f"{n}: {', '.join(why)}")
        for f in sorted(os.listdir(OUT)):
            if f.endswith('.jpg') and f[:-4] not in names and not f.endswith('_parts.jpg'):      # <hand>_parts.jpg comes from renders.py
                print(f'{f}: not in any pictures*.json'); bad += 1
        print(f'{len(L)} pictures, {bad} to look at')
        return 1 if bad else 0
    pat = [a for a in argv if not a.startswith('-')]
    want = [x for x in L if not pat or any(fnmatch.fnmatch(x['name'], p) for p in pat)]
    by = {}
    for x in want:
        if 'g' in x:
            by.setdefault(x['g'], []).append(x)
    with tempfile.TemporaryDirectory() as tmp:
        for g, xs in by.items():
            cmd = []
            for x in xs:
                cmd += ([','] if cmd else []) + [os.path.join(tmp, x['name'] + '.png')] + x.get('view', 'iso').split() + x.get('args', '').split() + [f"w={x.get('w', W)}", f"h={x.get('h', H)}"]
            r = subprocess.run([sys.executable, os.path.join(ROOT, 'mechanical', 'cadkit', 'photo.py'), g if os.path.isdir(os.path.join(ROOT, 'mechanical', g)) else os.path.join(ROOT, g), *cmd], capture_output=True, text=True, encoding='utf8', errors='replace')
            for x in xs:
                f = os.path.join(tmp, x['name'] + '.png')
                if os.path.exists(f):
                    save(Image.open(f), x['name'], x.get('w', W), x.get('h', H)); print('made', x['name'])
                else:
                    print('NOT MADE', x['name'], (r.stdout + r.stderr)[-600:])
        for x in want:
            if 'drawing' in x:
                r = subprocess.run([sys.executable, os.path.join(ROOT, 'mechanical', 'cadkit', 'build_guide.py'), 'drawing', x['drawing'], x.get('hand', 'link'), path(x['name'])], capture_output=True, text=True, encoding='utf8', errors='replace')
                print('NOT MADE' if r.returncode else 'made', x['name'], r.stderr[-400:])
        for x in want:
            if 'from' in x:
                f = os.path.join(ROOT, x['from'])
                if os.path.exists(f):
                    save(Image.open(f), x['name'], x.get('w', W), x.get('h', H)); print('made', x['name'])
                else:
                    print('NOT MADE', x['name'], 'no file', x['from'])
        for x in want:
            if 'pair' in x:
                if not all(os.path.exists(path(n)) for n in x['pair']):
                    print('NOT MADE', x['name'], 'make its two pictures first'); continue
                a = [Image.open(path(n)) for n in x['pair']]
                h = min(i.height for i in a)
                a = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in a]
                im = Image.new('RGB', (sum(i.width for i in a), h))
                k = 0
                for i in a:
                    im.paste(i, (k, 0)); k += i.width
                save(im, x['name'], x.get('w', 2000), x.get('h', H)); print('made', x['name'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
