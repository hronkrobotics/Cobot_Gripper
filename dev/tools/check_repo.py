"""Can this repository be made public? One command, about half a minute, changes nothing.

    python dev/tools/check_repo.py                 REPAIR = must be repaired first, LOOK = somebody has to decide, HINT = good to know
    python dev/tools/check_repo.py --areas         the same, sorted by the part of the project it belongs to
    python dev/tools/check_repo.py --all           no "and 12 more", every single line
    python dev/tools/check_repo.py --cad           only the list of all CAD, mesh and PDF files with the script that writes each of them
    python dev/tools/check_repo.py --numbers       also asks the CAD if the numbers in the texts are still right. Two minutes, needs the Python of the CAD kit
    python dev/tools/check_repo.py links mermaid   only these checks

Checks: links private makers size dashes words numbers mermaid basics left_over
Ends with 1 when a REPAIR is left, else with 0. Looks at the files that git has or would take (git ls-files, only reading). Standard library only, Python 3.10 or newer.

Words that must not go public, but would give something away if they stood here, belong into a file OUTSIDE the repository.
Every line is  name <TAB> regular expression, capitals do not matter. Give its path in the environment variable OLGA_PRIVATE_PATTERNS.
"""
import collections
import fnmatch
import gzip
import hashlib
import html.parser
import io
import json
import os
import posixpath
import re
import subprocess
import sys
import time
import urllib.parse
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PRIVATE_FOLDER = '_media_in'                                            # files of the makers, on the computer of the author only
CHECKS = ('basics', 'links', 'private', 'makers', 'size', 'dashes', 'words', 'numbers', 'mermaid', 'left_over')
LEVELS = ('REPAIR', 'LOOK', 'HINT')
BIG_FILE, BIG_FOLDER, BIG_ALL = 10e6, 50e6, 500e6                       # bytes
BIG_OK = [('mechanical/*/cad/*.f3d', 30e6)]                             # the whole hand for Autodesk Fusion, with all sketches. GitHub takes up to 100 MB
FUSION = 'mechanical/*/cad/*'                                           # the only files that Fusion may write, see shared_from_fusion()
MOTOR = ('_media_in/cad/cubemars_ak45_10/ak45_10_solid.step', 'mechanical/common/step/ak45_10.step')      # the motor of the maker, and the one that we drew
MOST = 6                                                               # lines of one kind in one file, more only with --all
TEXT = {'.md', '.tex', '.bib', '.html', '.htm', '.css', '.js', '.mjs', '.py', '.json', '.txt', '.csv', '.xml', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.h', '.hpp', '.c', '.cpp', '.lua', '.script', '.sh', '.urdf',
        '.svg', '.kicad_pcb', '.kicad_sch', '.kicad_pro', '.kicad_mod', '.kicad_sym', '.gitignore', ''}
CAD = {'.step', '.stp', '.stl', '.3mf', '.f3d', '.f3z', '.pdf', '.dxf', '.glb', '.iges', '.igs', '.sldprt', '.sldasm', '.x_t', '.ipt', '.iam'}

# ---------------------------------------------------------------- words that never belong into a public file. The brackets keep this file from finding itself
WORDS = [
    # name, level, pattern, what is fine, one of these pieces must be in the text in small letters (that makes it fast)
    ('e-mail address', 'REPAIR', r'\b[\w.+-]+@(?:[\w-]+\.)+[a-z]{2,}\b', r'@example\.(?:com|org)|noreply@|olga@\w+\.|dev/site/vendor/', '@'),
    ('folder of a private computer', 'REPAIR', r'(?i:\b[a-z]:[\\/]{1,2}users[\\/]|/c/[u]sers/)|(?<![\w.])/(?:home|Users)/[\w.]+/', r'/home/(?:user|pi|runner)/', 'users/ users\\ /home/'),
    ('temporary folder of a private computer', 'REPAIR', r'(?i)app[d]ata[\\/]|\bscratch[p]ad\b', None, 'app' + 'data scratch'),
    ('password or key', 'REPAIR', r'-----BEGIN [A-Z ]*PRIVATE[ ]KEY|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_[p]at_\w{20,}|\bAK[I]A[0-9A-Z]{16}\b|\bs[k]-[A-Za-z0-9_-]{24,}', None, 'private gh github akia sk-'),
    ('work notes', 'REPAIR', r'\bT[A]LK\.md\b', None, '.md'),
    ('word from the work behind the scenes', 'REPAIR', r'(?i)\bsub[a]gents?\b|\b[a]gents?\b|\bco-auth[o]red-by\b', r'(?i)<?/?cc:agent|user-agent|(?:mechanical|gripping|cleaning|release|bonding) [a]gent', 'gent co-auth'),
    ('word from the work behind the scenes', 'REPAIR', r'#+ LE[A]D\b|\bLE[A]D (?!if\b|else\b|for\b|in\b|and\b|or\b|is\b|mm\b)[a-z]{3,}|\b(?:by|from|of|the|ask) LE[A]D\b', None, 'lead'),
    ('old words for the state of the work. Say: CAD and design complete, initial prototyping underway', 'REPAIR',
     r'(?i)\bdesigned[,:]? (?:but )?n[o]t (?:yet )?(?:built|printed)|\bn[o]t built yet\b|\bn[o]body has (?:ever )?built|\bn[o] hand has been built|\bn[e]ver been built|\bn[o]thing (?:is|was|has been) built|\byou would be the f[i]rst\b', None, 'built printed first'),
    ('name of a helper program', 'REPAIR', r'\bC[l]aude\b|\bAnth[r]opic\b|\bcl[a]ude\.ai\b', None, 'ude anth'),
    ('name of a work group', 'LOOK', r'\b[Oo]wner[:,]? [A-Z]{4,}\b|\b(?:RAIL|LINK) (?:DRIVE|BODY)\b', None, 'owner drive body'),
    ('product name of another maker of grippers, a digit and a letter. Say: common two-finger grippers with Modbus RTU. The names themselves belong into the private list', 'REPAIR',
     r'(?<![0-9A-Fa-f]{2} )\b2[F]\b(?! [0-9A-Fa-f]{2}\b)', None, '2f'),
    ('names the private folder, readers do not have it', 'LOOK', r'_media[_]in\b', r'^(?:dev/tools/|\.gitignore)', '_media'),
]
NOTES = re.compile(r'(?:^|/)(?:T[A]LK|NOTES?|TODO|HANDOVER)(?:_\w+)?\.(?:md|txt)$', re.I)          # whole files, reported once

# ---------------------------------------------------------------- who writes which CAD file. Files in a step/ folder are looked up in the scripts, see writer()
WRITERS = [
    ('mechanical/*/drawings/*', 'mechanical/cadkit/drawing.py'),
    ('mechanical/*/print/*', 'mechanical/cadkit/printing.py'),
    ('mechanical/*/step/*_at_*.step', 'mechanical/cadkit/springs.py'),
    ('mechanical/common/step/olga_board.step', 'electrical/olga_board/3d/make_3d.py'),
    ('mechanical/common/step/motor_lead_*.step', 'mechanical/common/bought_extra.py'),
    ('dev/simulation/robots/*/meshes/*', 'mechanical/cadkit/export_robot.py'),
    ('mechanical/*/cad/*', 'mechanical/cadkit/export_fusion.py'),
    ('dev/simulation/mujoco/assets/link/*', 'dev/simulation/mujoco/from_cad.py'),
    ('dev/simulation/mujoco/assets/rail/*', 'dev/simulation/mujoco/from_cad.py'),
    ('dev/simulation/mujoco/assets/link_*', 'dev/simulation/mujoco/from_cad.py'),
    ('dev/simulation/mujoco/assets/rail_*', 'dev/simulation/mujoco/from_cad.py'),
    ('dev/simulation/mujoco/assets/gripper/*', 'dev/simulation/mujoco/first_model.py'),
    ('dev/simulation/mujoco/assets/*', 'dev/simulation/mujoco/make_assets.py'),
    ('dev/site/models/*.glb', 'dev/site/tools/export_site_data.py'),
    ('docs/report/fig/report_*', 'docs/report/fig/report_figures.py'),
    ('docs/report/*', 'dev/tools/report.py'),
    ('electrical/olga_board/3d/*', 'electrical/olga_board/3d/make_3d.py'),
    ('electrical/stepper_board/3d/*', 'electrical/stepper_board/3d/make_3d.py'),
    ('dev/tests/rigs/stl/*', 'dev/tests/rigs/*.py'),
    ('dev/tests/rigs/*.pdf', 'dev/tests/rigs/tube_cards.py'),
]
WRITES = re.compile(r'export_step|write_step|(?<!np\.)\bsave\(')
FASTENER = re.compile(r'(?:m[\d.]+x[\d.]+_(?:cap|csk|low|btn|set)|m[\d.]+_(?:nyloc|nut|washer)|(?:shim|dowel|tube)_[\dx.]+|standoff_m\d+_\d+|insert_m[\d.]+|disc_spring_\w+)$')
# A script that reads the private folder may put shapes of a maker into its file. These were looked at:
CLEARED = [
    # files, level (None = fine), why, a file that must be there
    ('dev/simulation/mujoco/assets/cr3/*', None, "Dobot's own meshes, MIT license", 'dev/simulation/mujoco/assets/cr3/LICENSE'),
    ('dev/simulation/mujoco/assets/parts/*', None, 'own bins and tray', None),
    ('dev/simulation/mujoco/assets/cell/*', None, 'made from the STEP file that is already public in the repository of the robot cell, same author', None),
    ('electrical/olga_board/3d/olga_board_light.step', None, 'own simple shapes', None),
    ('electrical/olga_board/3d/olga_board_light.glb', None, 'own simple shapes', None),
    ('mechanical/common/step/olga_board.step', None, 'copy of the light model', None),
]
AREAS = ('mechanical/link', 'mechanical/rail', 'mechanical/common', 'mechanical/cadkit', 'mechanical/options', 'mechanical/design', 'mechanical', 'electrical/olga_board', 'electrical/stepper_board', 'electrical',
         'software', 'dev/tests', 'dev/simulation/mujoco', 'dev/simulation/robots', 'dev/simulation/fea', 'dev/simulation/finray', 'dev/simulation', 'bom', 'dev/site', 'dev/tools', 'docs/how_it_works', 'docs', 'dev')

found = []                                                             # (level, check, file, line, text)
texts = {}


def say(level, check, file, line, text):
    found.append((level, check, file, line, text))


# ---------------------------------------------------------------- the files
def listed():
    """every file that git has or would take, without the ones that are deleted on the disk"""
    r = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True)
    if r.returncode:
        sys.exit('ERROR: git can not list the files: ' + r.stderr.decode(errors='replace'))
    return sorted(f for f in set(r.stdout.decode('utf8').split('\0')) if f and os.path.isfile(os.path.join(ROOT, f)))


def ext(f):
    b = posixpath.basename(f)
    return b if b.startswith('.') else posixpath.splitext(b)[1].lower()


def raw(f):
    with open(os.path.join(ROOT, f), 'rb') as h:
        return h.read()


def text(f):
    if f not in texts:
        texts[f] = raw(f).decode('utf8', 'replace').replace('\r\n', '\n')
    return texts[f]


def at(t, pos):
    return t.count('\n', 0, pos) + 1


def blank(m):
    """the same text as spaces, so that all line numbers stay"""
    return re.sub(r'[^\n]', ' ', m[0])


def mb(n):
    return f'{n / 1e6:.1f} MB' if n > 1e5 else f'{n / 1e3:.1f} kB'


def fits(f, pattern):
    return fnmatch.fnmatchcase(f, pattern)


# ---------------------------------------------------------------- 1 links
class Page(html.parser.HTMLParser):
    def __init__(self, t):
        super().__init__(convert_charrefs=True)
        self.links, self.ids = [], set()
        self.feed(t)

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if not v:
                continue
            if k in ('id', 'name'):
                self.ids.add(v)
            elif k in ('href', 'src', 'poster', 'data-src'):
                self.links.append((v, self.getpos()[0]))
            elif k == 'srcset':
                self.links += [(q.split()[0], self.getpos()[0]) for q in v.split(',') if q.strip()]
            elif k == 'data-to' and v not in ('repo', 'author'):
                self.links.append(('/' + v, self.getpos()[0]))

    handle_startendtag = handle_starttag


FENCE = re.compile(r'^([ >\t]*)(`{3,}|~{3,})[^\n]*\n.*?(?:^[ >\t]*\2[`~]*[ \t]*$|\Z)', re.S | re.M)


def bare(t):
    """markdown without code and without comments"""
    t = FENCE.sub(blank, t)
    t = re.sub(r'<!--.*?-->', blank, t, flags=re.S)
    return re.sub(r'(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)', blank, t)


def md_links(t):
    out = []
    for m in re.finditer(r'\]\(\s*', t):
        i = m.end()
        if t[i:i + 1] == '<':
            to = t[i + 1:t.find('>', i)]
        else:
            k, deep = i, 0
            while k < len(t) and not t[k].isspace() and not (t[k] == ')' and not deep):
                deep += (t[k] == '(') - (t[k] == ')')
                k += 1
            to = t[i:k]
        out.append((to, at(t, m.start())))
    out += [(m[1], at(t, m.start())) for m in re.finditer(r'^ {0,3}\[[^\]\n]+\]:\s+<?([^\s>]+)', t, re.M)]
    out += [(m[1], at(t, m.start())) for m in re.finditer(r'<(?:a|img|source)\b[^>]*?\b(?:href|src|srcset)\s*=\s*["\']([^"\']+)', t)]
    return out


def headings(t):
    """the names GitHub gives to the headings, and own <a name>"""
    names, seen = set(re.findall(r'<a\s+(?:name|id)="([^"]+)"', t)), collections.Counter()
    t = re.sub(r'<!--.*?-->', '', FENCE.sub(blank, t), flags=re.S)
    heads = [m[1] for m in re.finditer(r'^ {0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$', t, re.M)] + [m[1] for m in re.finditer(r'^([^\n#>|\-\s][^\n]*)\n(?:=+|-+)[ \t]*$', t, re.M)]
    for h in heads:
        h = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', h)
        h = re.sub(r'<[^>]+>|\*\*|(?<!\w)[*_]|[*_](?!\w)', '', h)
        s = re.sub(r'[^\w\- ]', '', h.strip().lower()).replace(' ', '-')
        names.add(s if not seen[s] else f'{s}-{seen[s]}')
        seen[s] += 1
    return names


def check_links(F):
    files, low = set(F), {}
    for f in F:
        low[f.lower()] = f
        while '/' in f:
            f = posixpath.dirname(f)
            files.add(f), low.setdefault(f.lower(), f)
    cfg = json.loads(text('dev/site/data/config.json')) if 'dev/site/data/config.json' in files else {}
    repo = (cfg.get('repo') or '').rstrip('/')
    heads, ids, way_to, count = {}, {}, collections.defaultdict(set), 0
    pictures = {m for f in F if fits(f, 'docs/img/pictures*.json') for m in re.findall(r'"name":\s*"([^"]+)"', text(f))}

    def test(f, to, line, root=False):
        nonlocal count
        to = to.strip()
        if repo and to.startswith(repo + '/'):                         # a full address into this repository
            m = re.match(r'/(?:blob|tree|raw)/[^/]+/(.+)', to[len(repo):])
            if not m:
                return
            to, root = '/' + m[1], True
        if not to or re.match(r'(?i)[a-z][a-z0-9+.\-]*:|//', to):
            return
        count += 1
        way, _, mark = to.partition('#')
        way, mark = urllib.parse.unquote(way.split('?')[0]), urllib.parse.unquote(mark)
        if way:
            q = posixpath.normpath(way.lstrip('/') if root or way.startswith('/') else posixpath.join(posixpath.dirname(f), way))
        else:
            q = f
        if q == '.':
            return
        way_to[f].add(q)
        if q.startswith('..'):
            return say('REPAIR', 'links', f, line, f'{to}: leads out of the repository')
        if q not in files:
            if q.lower() in low:
                return say('REPAIR', 'links', f, line, f'{to}: capital letters are different, the file is called {low[q.lower()]}')
            if os.path.exists(os.path.join(ROOT, q)):
                return say('REPAIR', 'links', f, line, f'{to}: is on this computer, but git does not take it (.gitignore, or an empty folder)')
            if posixpath.dirname(q) == 'docs/img' and posixpath.basename(q)[:-4] in pictures:
                return say('REPAIR', 'links', f, line, f'{to}: is in the picture list, but was not made yet (python dev/tools/pictures.py)')
            return say('REPAIR', 'links', f, line, f'{to}: does not exist')
        if mark and q.endswith('.md'):
            heads.setdefault(q, None)
            heads[q] = heads[q] or headings(text(q))
            if mark not in heads[q]:
                near = [h for h in heads[q] if h.replace('-', '') == mark.lower().replace('-', '')]
                say('REPAIR', 'links', f, line, f'{to}: {q} has no such heading' + (f', it is #{near[0]}' if near else ''))
        elif mark and q.endswith('.html') and '=' not in mark:
            ids.setdefault(q, None)
            ids[q] = ids[q] or Page(text(q)).ids
            if mark not in ids[q]:
                say('REPAIR', 'links', f, line, f'{to}: nothing in {q} has this id')

    for f in F:
        e = ext(f)
        if e == '.md' and not NOTES.search(f):
            for to, line in md_links(bare(text(f))):
                test(f, to, line)
        elif e == '.html':
            page = posixpath.dirname(f) == 'dev/site'                      # a page of the website: dev/site/build.py makes the pages under docs/ and copies the reports, its own check looks at those
            for to, line in Page(text(f)).links:
                if page and re.fullmatch(r'/?(?:\./)?(?:docs/[\w.-]+\.html|OLGA_\w+\.pdf)?(?:[?#].*)?', to):
                    continue
                test(f, '/dev/site' + to if page and to.startswith('/') else to, line)
        elif e == '.css':
            for m in re.finditer(r'url\(\s*["\']?([^)"\']+)', text(f)):
                test(f, m[1], at(text(f), m.start()))
        elif e in ('.js', '.mjs') and '/vendor/' not in f:
            for m in re.finditer(r'(?:\bfrom|\bimport)\s*\(?\s*["\'](\.[^"\']+)', re.sub(r'(?m)^\s*//.*$', '', text(f))):      # an example in a comment is no import
                test(f, m[1], at(text(f), m.start()))
        elif fits(f, 'dev/site/data/*.json'):
            tops = {q.split('/')[0] for q in F}
            for m in re.finditer(r'"([^"\s\\]+)"', text(f)):
                if '/' in m[1] and m[1].split('/')[0] in tops:
                    test(f, m[1], at(text(f), m.start()), root=True)
    seen, todo = set(), ['README.md', 'dev/site/index.html']                    # which pages can a visitor reach at all?
    while todo:
        f = todo.pop()
        if f in seen or f not in files:
            continue
        seen.add(f)
        todo += [q for q in way_to[f] if q.endswith(('.md', '.html'))] + [q + '/README.md' for q in way_to[f] if q in files]
    for f in F:
        if f.endswith('.md') and f not in seen and not NOTES.search(f):
            say('HINT', 'links', f, 0, 'no way of links leads from README.md to this page')
    return f'{count} links'


# ---------------------------------------------------------------- 2 private words
def patterns():
    L = [(n, lv, re.compile(p), ok and re.compile(ok), w.split()) for n, lv, p, ok, w in WORDS]
    p = os.environ.get('OLGA_PRIVATE_PATTERNS')
    if not p:
        say('LOOK', 'private', '', 0, 'OLGA_PRIVATE_PATTERNS is not set: only the general words were looked for, not the private ones')
    elif not os.path.isfile(p):
        say('REPAIR', 'private', '', 0, 'OLGA_PRIVATE_PATTERNS names a file that does not exist')
    else:
        if os.path.abspath(p).lower().startswith(ROOT.lower() + os.sep):
            say('REPAIR', 'private', os.path.relpath(p, ROOT).replace(os.sep, '/'), 0, 'the list of private words lies inside the repository, move it out')
        for k, line in enumerate(open(p, encoding='utf8'), 1):
            if line.strip() and not line.startswith('#'):
                name, _, q = line.rstrip('\n').rpartition('\t')
                try:
                    L.append((f'private list, {name.strip() or f"line {k}"}', 'REPAIR', re.compile(q, re.I), None, ()))
                except re.error as e:
                    say('REPAIR', 'private', '', 0, f'private list, line {k} is no regular expression: {e}')
    return L


PLACE = re.compile(rb'[A-Za-z]:[\\/]{1,2}[Uu]sers[\\/]+(?!x+[\\/])[^\\/\x00-\x1f]{1,40}')      # mechanical/cadkit/clean_f3d.py writes x in place of a name


def place(b):
    """does this hold the path of somebody's computer? The first question is the quick one"""
    return any(q in b for q in (b'sers\\', b'sers/')) and PLACE.search(b)


def inside(b, e):
    """(name, bytes) of what is packed in a file"""
    try:
        if e == '.gz':
            yield '', gzip.decompress(b)
        elif e in ('.zip', '.3mf', '.xlsx', '.docx', '.f3d', '.f3z'):
            z = zipfile.ZipFile(io.BytesIO(b))
            for n in z.namelist():
                d = z.read(n)
                yield n, d
                if e in ('.f3d', '.f3z'):
                    yield n, d.replace(b'\0', b'')                     # Fusion writes some texts with two bytes for each letter
    except NotImplementedError:                                        # Fusion packs with zstd, Python reads that from 3.14 on
        yield 'OLD PYTHON', b''
    except (OSError, EOFError, zipfile.BadZipFile) as x:
        yield 'BROKEN', str(x).encode()


def shop(f, word, line):
    """the address of a shop page stays, but only in the parts list"""
    return f.startswith('bom/') and re.search(r'https?://[^\s"<]*' + re.escape(word), line, re.I)


def check_private(F, P):
    n = 0
    for f in F:
        if NOTES.search(f):
            say('REPAIR', 'private', f, 0, 'work notes, delete the file. What is in it was not searched')
            continue
        for name, lv, p, _, _ in P:                                    # the name of the file itself
            if name.startswith('private list') and p.search(f):
                say(lv, 'private', f, 0, f'{name}, in the name of the file')
        e = ext(f)
        if e in TEXT and os.path.getsize(os.path.join(ROOT, f)) < (3e5 if e == '.csv' else 5e6):      # a longer table holds only numbers
            n += 1
            t = text(f)
            small, hits = t.lower(), collections.defaultdict(dict)
            for name, lv, p, ok, need in P:
                own = name.startswith('private list')
                if need and not any(q in small for q in need):
                    continue
                for m in p.finditer(t):
                    a, z = t.rfind('\n', 0, m.start()) + 1, t.find('\n', m.end())
                    line = t[a:z if z >= 0 else len(t)]
                    if ok and (ok.search(f) or any(q.start() < m.end() - a and q.end() > m.start() - a for q in ok.finditer(line))):
                        continue
                    if own and shop(f, m[0], line):
                        continue
                    hits[lv, at(t, m.start())].setdefault(name if own else f'{name}: {m[0][:60].strip()}')
            for lv in LEVELS:                                          # one line for each place, and one for each file when it is only LOOK
                L = {k: list(v) for (q, k), v in hits.items() if q == lv}
                if lv == 'REPAIR':
                    for k, v in sorted(L.items()):
                        say(lv, 'private', f, k, ' + '.join(v))
                else:
                    for v in dict.fromkeys(q for x in L.values() for q in x):
                        k = sorted(k for k, x in L.items() if v in x)
                        say(lv, 'private', f, k[0], v + (f' ({len(k)} lines)' if len(k) > 1 else ''))
        else:
            b = raw(f)
            if place(b):
                say('REPAIR', 'private', f, 0, 'folder of a private computer, inside the file')
            for q, d in inside(b, e):
                n += 1
                if q == 'BROKEN':
                    say('REPAIR', 'private', f, 0, 'can not be unpacked: ' + d.decode())
                elif q == 'OLD PYTHON':
                    say('HINT', 'private', f, 0, 'this Python is too old to look inside, take 3.14 or newer')
                elif place(d):
                    say('REPAIR', 'private', f, 0, f'folder of a private computer, inside {q or "the packed file"}')
                if ext(q or f[:-3]) in ('.xml', '.json', '.csv', '.txt', '.config', '.rels', '.model'):
                    s = d[:200000].decode('utf8', 'replace')               # author, title and settings stand at the beginning, the rest is numbers
                    for name, lv, p, _, need in P:
                        m = lv == 'REPAIR' and not name.startswith('folder') and (not need or any(w in s.lower() for w in need)) and p.search(s)
                        if m and not shop(f, m[0], s):
                            say(lv, 'private', f, 0, f'{name}, inside {q or "the packed file"}')
            if e in ('.jpg', '.jpeg') and b'Exif\0\0' in b[:4000]:
                x = b[b.index(b'Exif\0\0') + 6:][:65536]
                if (b'\x88\x25' if x[:2] == b'MM' else b'\x25\x88') in x[:2000]:
                    say('REPAIR', 'private', f, 0, 'the photo holds the place where it was taken (GPS)')
    return f'{n} texts and packed files'


# ---------------------------------------------------------------- 3 files of makers
def writer(f, F, code):
    """the script that writes this CAD file, or None"""
    for p, w in WRITERS:
        if fits(f, p):
            q = [x for x in F if fits(x, w)]
            return q[0] if len(q) == 1 else w if q else None
    m = re.match(r'(.+)/step/([^/]+)\.step$', f)
    if not m:
        return None
    folder, name = m.groups()
    near = [s for s in code if posixpath.dirname(s) == folder and posixpath.basename(s) not in ('table.py', 'table_drive.py', 'table_body.py')]
    near += [s for s in code if fits(s, 'mechanical/common/bought_*.py') and s not in near]
    word = re.compile(r'(?<![\w.])' + re.escape(name) + r'(?![\w.]*\w)')
    for s in near:
        if word.search(code[s]):
            return s
    if FASTENER.match(name) and 'mechanical/common/bought_fasteners.py' in code:
        return 'mechanical/common/bought_fasteners.py'
    parts = name.split('_')
    for k in range(len(parts) - 1, 0, -1):                             # mgn9_rail_105 is made by rail('mgn9', 105)
        w = re.compile(r'(?<![\w.])' + re.escape('_'.join(parts[:k])) + r'_?(?:\{|\d|<|[\'"])')
        for s in near:
            if w.search(code[s]):
                return s
    return None


def products(f):
    """names of the parts in a STEP file"""
    b = raw(f)
    return {x.decode('latin1') for q in re.findall(rb"=\s*PRODUCT\s*\(\s*'([^']*)'\s*,\s*'([^']*)'", b) for x in q}


def shared_from_fusion(f):
    """The CAD that we share is saved by Fusion from a copy that holds our own model of the motor. The shapes in a Fusion archive can not be read here, the STEP file beside it comes from the same copy"""
    if ext(f) in ('.f3d', '.f3z'):
        near = [f'{posixpath.dirname(f)}/{q}' for q in os.listdir(os.path.join(ROOT, posixpath.dirname(f))) if q.endswith('.step')]
        if not near:
            say('REPAIR', 'makers', f, 0, 'there is no STEP file of the same hand beside it, so nobody can see what is inside')
        elif abs(os.path.getmtime(os.path.join(ROOT, near[0])) - os.path.getmtime(os.path.join(ROOT, f))) > 3600:
            say('LOOK', 'makers', f, 0, 'its STEP file was made at another time, export both again')
        return
    n = products(f)
    if not n:
        say('REPAIR', 'makers', f, 0, 'no part names inside')
    if 'Maker body' in n or any(q.startswith('Maker ') for q in n):
        say('REPAIR', 'makers', f, 0, "holds the motor of its maker. Export it with USE_MAKER = False, see mechanical/cadkit/README.md")
    elif os.path.isfile(os.path.join(ROOT, MOTOR[0])):
        bad = sorted(n & (products(MOTOR[0]) - products(MOTOR[1])))
        if bad:
            say('REPAIR', 'makers', f, 0, "holds parts of the maker's file: " + ', '.join(bad[:4]))


def check_makers(F, full=False):
    code = {f: text(f) for f in F if f.endswith('.py')}
    code = {f: t for f, t in code.items() if WRITES.search(t)}
    table, cad = collections.defaultdict(list), [f for f in F if ext(f) in CAD]
    maker = {}                                                         # content of the files in the private folder
    for d, _, names in os.walk(os.path.join(ROOT, PRIVATE_FOLDER)):
        for n in names:
            p = os.path.join(d, n)
            if os.path.getsize(p) > 200:
                maker.setdefault(os.path.getsize(p), []).append(p)
    for f in F:
        for p in maker.get(os.path.getsize(os.path.join(ROOT, f)), ()):
            if hashlib.sha1(raw(f)).digest() == hashlib.sha1(open(p, 'rb').read()).digest():
                c = next((c for c in CLEARED if fits(f, c[0]) and c[1] is None and (not c[3] or c[3] in F)), None)
                if not c:
                    say('REPAIR', 'makers', f, 0, 'the same file lies in the private folder of the makers: it is not ours')
                break
    for f in cad:
        w = writer(f, F, code)
        table[w or 'NO SCRIPT FOUND'].append(f)
        if fits(f, FUSION) and w:
            shared_from_fusion(f)
            continue
        if ext(f) in ('.f3d', '.f3z'):
            say('REPAIR', 'makers', f, 0, "a Fusion archive can hold a maker's own CAD, see USE_MAKER in mechanical/cadkit/asm_fusion.py")
        elif not w:
            say('REPAIR', 'makers', f, 0, 'no script writes this file. Where does it come from?')
        elif PRIVATE_FOLDER in text(w) if w in F else False:
            c = next((c for c in CLEARED if fits(f, c[0])), None)
            if not c:
                say('REPAIR', 'makers', f, 0, f"{w} puts a maker's own model into it. Replace it by own simple shapes, or find a license that allows passing it on")
            elif c[3] and c[3] not in F:
                say('REPAIR', 'makers', f, 0, f'{c[2]}, but {c[3]} is missing')
            elif c[1]:
                say(c[1], 'makers', posixpath.dirname(c[0]) + '/', 0, c[2])
        if ext(f) in ('.step', '.stp'):
            with open(os.path.join(ROOT, f), 'rb') as h:
                head = re.sub(rb'\s+', b' ', h.read(2500)).split(b'FILE_SCHEMA')[0]
            # build123d writes its name, electrical/stepper_board/3d/cadio.py leaves author and program empty. A maker's file names a CAD program
            if b'build123d' not in head and b"(''),(''),'','',''" not in head:
                say('REPAIR', 'makers', f, 0, 'was not written by the CAD kit. The file says: ' + head[-160:].decode('latin1').strip())
    if full:
        for w in sorted(table):
            print(f'\n{w}: {len(table[w])} files')
            for f in table[w]:
                print(f'    {f}  {mb(os.path.getsize(os.path.join(ROOT, f)))}')
    m = re.search(r'^USE_MAKER = (\w+)', code.get('mechanical/cadkit/asm_fusion.py', '') or (text('mechanical/cadkit/asm_fusion.py') if 'mechanical/cadkit/asm_fusion.py' in F else ''), re.M)
    if m and m[1] == 'True':
        say('HINT', 'makers', 'mechanical/cadkit/asm_fusion.py', 0, 'USE_MAKER is True: a STEP or f3d file that Fusion writes now holds the CAD of the motor maker. Do not commit one')
    return f'{len(cad)} CAD, mesh and PDF files from {len([w for w in table if w != "NO SCRIPT FOUND"])} scripts'


# ---------------------------------------------------------------- 4 size
def check_size(F):
    size, tot = {f: os.path.getsize(os.path.join(ROOT, f)) for f in F}, collections.Counter()
    for f, n in size.items():
        if n > next((k for q, k in BIG_OK if fits(f, q)), BIG_FILE):
            say('REPAIR', 'size', f, 0, f'{mb(n)}, the limit is {BIG_FILE / 1e6:.0f} MB')
        while '/' in f:
            f = posixpath.dirname(f)
            tot[f] += n
    big = [d for d, n in tot.items() if n > BIG_FOLDER]
    for d in sorted(big, key=lambda d: -tot[d]):
        if not any(q != d and q.startswith(d + '/') for q in big):       # only the deepest one
            sub = sorted(((n, q) for q, n in tot.items() if posixpath.dirname(q) == d), reverse=True)[:3]
            say('LOOK', 'size', d + '/', 0, f'{mb(tot[d])}, more than {BIG_FOLDER / 1e6:.0f} MB. Largest inside: ' + ', '.join(f'{posixpath.basename(q)} {mb(n)}' for n, q in sub))
    whole = sum(size.values())
    if whole > BIG_ALL:
        say('LOOK', 'size', '', 0, f'everything together {mb(whole)}')
    if any(q.lower() == p.lower() and q != p for p, q in zip(sorted(F, key=str.lower), sorted(F, key=str.lower)[1:])):
        say('REPAIR', 'size', '', 0, 'two files differ only in capital letters, Windows can not hold both')
    return f'{len(F)} files, {mb(whole)}. ' + ', '.join(f'{d} {mb(n)}' for d, n in sorted(tot.items(), key=lambda q: -q[1]) if '/' not in d)


# ---------------------------------------------------------------- 5 long dashes
def check_dashes(F):
    n = 0
    for f in F:
        web = f.endswith('.html') or fits(f, 'dev/site/data/*.json') or fits(f, 'dev/site/content/*.json') or fits(f, 'mechanical/*/steps.json') or fits(f, 'dev/site/*.js')
        if not web and not f.endswith('.md') or NOTES.search(f):
            continue
        n += 1
        for m in re.finditer('\u2014|&mdash;|&#8212;|\\\\u2014', text(f)):
            say('REPAIR' if web else 'LOOK', 'dashes', f, at(text(f), m.start()), 'long dash')
    return f'{n} texts'


# ---------------------------------------------------------------- words that nobody would say, the list of the website is for all texts
def check_words(F):
    sys.path.insert(0, os.path.join(ROOT, 'dev', 'site'))
    import rules
    L, n = [(re.compile(k, re.I), v) for k, v in rules.WORDS.items() if k != '\u2014'], 0      # long dashes have a check of their own
    for f in F:
        if not f.endswith(('.md', '.tex')) or fits(f, 'docs/report/fig/*') or NOTES.search(f):
            continue
        n += 1
        t = re.sub(r'(?s)```.*?```|`[^`\n]*`|<!--.*?-->|https?://[^\s)}]+|(?<!\\)%[^\n]*' if f.endswith('.tex') else r'(?s)```.*?```|`[^`\n]*`|<!--.*?-->|https?://[^\s)}]+', blank, text(f))
        for p, why in L:
            for m in p.finditer(t):
                say('LOOK', 'words', f, at(t, m.start()), f'"{" ".join(t[max(0, m.start() - 25):m.end() + 25].split())}". {why}')
    return f'{n} texts'


# ---------------------------------------------------------------- 6 numbers
def check_numbers(F, cad=False):
    sys.path.insert(0, HERE)
    import text_numbers as T
    if cad:
        r = subprocess.run([sys.executable, os.path.join(HERE, 'text_numbers.py'), '--check'], capture_output=True, text=True, encoding='utf8', errors='replace', stdin=subprocess.DEVNULL,
                           env=dict(os.environ, PYTHONIOENCODING='utf8', PYTHONDONTWRITEBYTECODE='1'))
        lines = [q for q in r.stdout.splitlines() if q.strip()]
        if r.returncode and not lines:
            say('REPAIR', 'numbers', 'dev/tools/text_numbers.py', 0, '--check stopped: ' + (r.stderr.strip().splitlines() or ['no answer'])[-1])
        for q in lines:
            if q.startswith('number '):
                say('REPAIR', 'numbers', 'dev/tools/numbers.json', 0, 'the CAD says something else: ' + q[7:])
    N = T.load('dev', 'tools', 'numbers.json')
    if not N:
        say('REPAIR', 'numbers', 'dev/tools/numbers.json', 0, 'is missing, run python dev/tools/text_numbers.py')
        return 'no numbers'
    bad, old, used = T.fill(N, False)
    have = set(F)
    for q in bad + old:                                                 # "file.md: there is no number key"  or  "file.md: key 1.2 -> 1.3"
        f, _, what = q.partition(': ')
        f = 'dev/site/data/facts.json' if f == 'facts.json' else f
        if f not in have or NOTES.search(f):
            continue
        key = re.search(r'there is no number (\S+)', what) or re.match(r'(\S+)', what)
        i = text(f).find(f'<!--={key[1]}-->') if f.endswith('.md') else -1
        say('REPAIR', 'numbers', f, at(text(f), i) if i >= 0 else 0, what if q in bad else f'old number, run python dev/tools/text_numbers.py: {what}')
    for f in F:                                                        # what the filler can not see: a broken mark, a mark in a code block
        if f.endswith('.md') and not NOTES.search(f) and '<!--=' in text(f):
            t = text(f)
            code = [(m.start(), m.end()) for m in FENCE.finditer(t)] + [m.span() for m in re.finditer(r'(?<!`)`[^`\n]+`', t)]
            for m in re.finditer(r'<!--=', t):
                if any(a <= m.start() < z for a, z in code):
                    if not any(a <= m.start() < z and 'numbers' in t[max(0, a - 300):z].lower() for a, z in code):
                        say('REPAIR', 'numbers', f, at(t, m.start()), 'a number mark inside code is visible and is never filled')
                elif not T.MARK.match(t, m.start()) or T.MARK.match(t, m.start())[2].count('<!--'):
                    say('REPAIR', 'numbers', f, at(t, m.start()), 'broken number mark, it must look like <!--=key-->1.26<!--/-->')
    return f'{len(N)} numbers, used {used} times' + ('' if cad else '. Not compared with the CAD (--numbers does that)')


# ---------------------------------------------------------------- 7 Mermaid
KINDS = ('flowchart', 'graph', 'sequenceDiagram', 'classDiagram', 'stateDiagram-v2', 'stateDiagram', 'erDiagram', 'gantt', 'pie', 'journey', 'timeline', 'mindmap', 'gitGraph', 'quadrantChart',
         'xychart-beta', 'sankey-beta', 'block-beta')
SHAPES = [('(((', ')))'), ('((', '))'), ('([', '])'), ('[[', ']]'), ('[(', ')]'), ('{{', '}}'), ('[/', '/]'), ('[/', '\\]'), ('[\\', '\\]'), ('[\\', '/]'), ('[', ']'), ('(', ')'), ('{', '}')]


def flow_line(s):
    """the mistakes in one line of a flow chart"""
    bad, i = [], 0
    if s.count('"') % 2:
        return ['a quotation mark is not closed']
    while i < len(s):
        c = s[i]
        if c == '|':
            z = s.find('|', i + 1)
            if z < 0:
                return bad + ['| is not closed']
            q = s[i + 1:z].strip()
            if not re.fullmatch(r'"[^"]*"', q) and re.search(r'[()\[\]{}"]', q):
                bad.append(f'brackets on an arrow need quotation marks: |{q}|')
            i = z + 1
        elif c == '"':
            i = s.find('"', i + 1) + 1
        elif c in '([{':
            ways = [(a, z) for a, z in SHAPES if s.startswith(a, i)]
            for a, z in ways:
                j = i + len(a)
                if s[j:].lstrip().startswith('"'):
                    k = s.find('"', s.find('"', j) + 1) + 1
                    e = k + len(s[k:]) - len(s[k:].lstrip())
                    if s.startswith(z, e):
                        i = e + len(z)
                        break
                else:
                    e = s.find(z, j)
                    if e >= 0 and not re.search(r'[()\[\]{}"]', s[j:e]):
                        if re.match(r'\s*\d+\. ', s[j:e]):
                            bad.append(f'a box text that begins with "1. " is not shown: {s[j:e]}')
                        i = e + len(z)
                        break
            else:
                return bad + ['brackets do not fit, or brackets in a text without quotation marks: ' + s[i:i + 50]]
        elif c in ')]}':
            return bad + [f'{c} too many']
        else:
            i += 1
    return bad


def check_mermaid(F):
    n = 0
    for f in F:
        if not f.endswith('.md') or NOTES.search(f):
            continue
        t = text(f)
        for m in re.finditer(r'^([ >\t]*)```+[ \t]*mermaid[^\n]*\n(.*?)(^[ >\t]*```+[ \t]*$|\Z)', t, re.S | re.M):
            n += 1
            first = at(t, m.start(2))
            put = lambda k, w: say('REPAIR', 'mermaid', f, first + k, w)
            if not m[3]:
                put(-1, 'the block is never closed')
                continue
            L = [re.sub(r'%%.*', '', q).strip().rstrip(';') for q in m[2].split('\n')]
            if '<!--=' in m[2]:
                put(0, 'a number mark does not work inside a chart')
            if L and L[0] == '---':                                      # title block
                z = L.index('---', 1) if '---' in L[1:] else 0
                L[:z + 1] = [''] * (z + 1)
            k0 = next((k for k, q in enumerate(L) if q), None)
            if k0 is None:
                put(0, 'the chart is empty')
                continue
            kind = L[k0].split()[0]
            if kind not in KINDS:
                put(k0, f'"{kind}" is no chart that GitHub knows')
                continue
            if kind in ('flowchart', 'graph'):
                if not re.fullmatch(r'\w+(?:\s+(?:TB|TD|BT|LR|RL))?', L[k0]):
                    put(k0, f'direction must be LR, RL, TB or BT: {L[k0]}')
                deep = 0
                for k, q in enumerate(L[k0 + 1:], k0 + 1):
                    if not q:
                        continue
                    if re.match(r'subgraph\b', q):
                        deep += 1
                    elif q == 'end':
                        deep -= 1
                    elif re.search(r'(?:^|[\s&>|-])end(?:$|[\s\[({&-])', re.sub(r'"[^"]*"|\[[^\]]*\]|\([^)]*\)|\{[^}]*\}|--[^->]+-->|\|[^|]*\|', ' ', q)):
                        put(k, 'a box can not be called "end" in small letters')
                    if re.match(r'(?:classDef|class|style|linkStyle|click)\b', q):
                        say('LOOK', 'mermaid', f, first + k, 'colours and styles are not used in this project')
                        continue
                    for w in flow_line(q):
                        put(k, w)
                    s = re.sub(r'"[^"]*"', '""', q)
                    if re.search(r'(?:-->|---|==>|-\.->)\s*$', s):
                        put(k, 'an arrow that leads to nothing')
                    if re.search(r'(?:---|===)[ox]\w', s):
                        put(k, 'a box name with o or x right behind --- makes another arrow, leave a space')
                if deep:
                    put(k0, f'{abs(deep)} x "end" {"is missing" if deep > 0 else "too many"}')
            else:
                for a, z in ('{}', '[]', '()'):
                    s = re.sub(r'"[^"]*"', '', '\n'.join(L))
                    if s.count(a) != s.count(z):
                        put(k0, f'{s.count(a)} x {a} but {s.count(z)} x {z}')
    return f'{n} charts'


# ---------------------------------------------------------------- 8 basics
def check_basics(F):
    for f, why in (('LICENSE', 'without it nobody may use the project'), ('README.md', 'the front page'), ('START_HERE.md', 'the way in'),
                   ('SAFETY.md', 'the warnings'), ('dev/site/index.html', 'the website'), ('dev/site/build.py', 'builds the website'), ('.gitignore', 'keeps private files out')):
        if f not in F:
            say('REPAIR', 'basics', f, 0, 'is missing: ' + why)
    if 'README.md' in F and not any(to.split('#')[0].lstrip('./') == 'START_HERE.md' for to, _ in md_links(bare(text('README.md')))):
        say('REPAIR', 'basics', 'README.md', 0, 'has no link to START_HERE.md')
    if '.gitignore' in F and PRIVATE_FOLDER + '/' not in text('.gitignore').split():
        say('REPAIR', 'basics', '.gitignore', 0, f'must hold the line {PRIVATE_FOLDER}/')
    for f in F:
        if f.startswith(PRIVATE_FOLDER + '/'):
            say('REPAIR', 'basics', f, 0, 'a file of the private folder would be committed')
        if f.endswith('.json') and not f.startswith('dev/simulation/'):
            try:
                json.loads(text(f))
            except ValueError as e:
                say('REPAIR', 'basics', f, getattr(e, 'lineno', 0), f'is no valid JSON: {e}')
    if 'dev/site/data/facts.json' in F and re.search(r'"draft":\s*true', text('dev/site/data/facts.json')):
        say('LOOK', 'basics', 'dev/site/data/facts.json', at(text('dev/site/data/facts.json'), text('dev/site/data/facts.json').index('"draft"')), '"draft" is still true')
    return ''


# ---------------------------------------------------------------- 9 left over
OLD = re.compile(r'(?:^|[_\-. ])(?:tmp|temp|old|bak|backup|copy|orig|unused|quick|some|v1)(?:$|[_\-. ])', re.I)
QUIET = re.compile(r'(?:^|/)(?:README|LICENSE|NOTICE|CMakeLists|package|setup|pyproject|platformio|__init__|\.gitignore|\.nojekyll|fp-lib-table|sym-lib-table|requirements|conftest|check_repo)\b'
                   r'|(?:^|/)test_\w+\.\w+$|/gerbers/|\.kicad_mod$|^mechanical/print_settings/|^docs/img/|/guide/step_')


def check_left_over(F):
    size = {f: os.path.getsize(os.path.join(ROOT, f)) for f in F}
    tot, dirs = collections.Counter(), {}
    for f in F:
        d = posixpath.dirname(f)
        while d:
            tot[d] += size[f]
            dirs.setdefault(d, []).append(f)
            d = posixpath.dirname(d)
    talk = [f for f in F if ext(f) in ('.md', '.py', '.js', '.mjs', '.html', '.json', '.h', '.cpp', '.toml', '.ini', '.xml', '.yaml', '.txt', '.script', '.lua', '.sh', '.css') and size[f] < 1.5e6 and not NOTES.search(f)]
    # a folder is in use when a file outside of it writes its name as part of a path or in quotation marks
    where, words = collections.defaultdict(set), collections.defaultdict(set)
    names = {posixpath.basename(d) for d in dirs}
    for f in talk:
        t = text(f)
        for w in set(re.findall(r'[\w.\-]+(?=/)|(?<=/)[\w.\-]+|(?<=[\'"`(])[\w.\-]+(?=[\'"`)])', t)) & names:
            where[w].add(f)
        for w in set(re.findall(r'\w[\w.\-]*\w', t)):
            words[w].add(f)
            words[w.rsplit('.', 1)[0]].add(f)
    alone = []
    for d in sorted(dirs, key=lambda d: d.count('/')):
        if '/' not in d or any(d.startswith(q + '/') for q in alone):
            continue
        if not any(not f.startswith(d + '/') for f in where[posixpath.basename(d)]):
            alone.append(d)
            say('HINT', 'left_over', d + '/', 0, f'{mb(tot[d])}, {len(dirs[d])} files: no text or script outside of this folder names it')
    old = []
    for d in sorted(dirs, key=lambda d: d.count('/')):
        if OLD.search(posixpath.basename(d)) and not any((d + '/').startswith(q + '/') for q in alone + old):
            old.append(d)
            say('HINT', 'left_over', d + '/', 0, f'{mb(tot[d])}, {len(dirs[d])} files: the name says it is old or a trial')
    code = {f: text(f) for f in F if f.endswith('.py') and WRITES.search(text(f))}
    group = collections.defaultdict(list)
    for f in F:
        n, e = posixpath.splitext(posixpath.basename(f))
        if any(f.startswith(q + '/') for q in alone + old) or QUIET.search(f) or NOTES.search(f):
            continue
        if OLD.search(n):
            group[posixpath.dirname(f), 'the name says it is old or a trial'].append(f)
        elif not (words[n + e] | words[n]) - {f} and (e.lower() not in CAD or not writer(f, F, code)):
            group[posixpath.dirname(f), 'named nowhere else'].append(f)
    for (d, why), q in sorted(group.items(), key=lambda g: -sum(size[f] for f in g[1])):
        if len(q) > 2:
            say('HINT', 'left_over', d + '/', 0, f'{mb(sum(size[f] for f in q))} in {len(q)} files, {why}, for example {posixpath.basename(max(q, key=size.get))}')
        else:
            for f in q:
                say('HINT', 'left_over', f, 0, f'{mb(size[f])}, {why}')
    same = collections.defaultdict(list)
    for f in F:
        if size[f] > 1e5:
            same[size[f]].append(f)
    for n, q in sorted(same.items(), reverse=True):
        by = collections.defaultdict(list)
        for f in q if len(q) > 1 else ():
            by[hashlib.sha1(raw(f)).digest()].append(f)
        for g in by.values():
            if len(g) > 1:
                say('HINT', 'left_over', g[0], 0, f'{mb(n)}: the same file is also ' + ', '.join(g[1:]))
    return f'{len(alone)} folders that nothing names'


# ---------------------------------------------------------------- the answer
def area(f):
    return next((a for a in AREAS if f == a or f.startswith(a + '/')), 'front pages') if f else 'everything'


def show(rows, key, full):
    last = None
    for g, rs in sorted(rows.items(), key=key):
        if g != last:
            print(f'\n{g}')
            last = g
        many = collections.Counter()
        for lv, check, f, line, t in rs:
            kind = (lv, check, f if lv == 'REPAIR' else posixpath.dirname(f) + '/', t.split(':')[0].split(' (')[0] if lv != 'HINT' else '')
            many[kind] += 1
            if full or many[kind] <= MOST:
                print(f"  {lv:6s}  {f or 'repository'}{f':{line}' if line else ''}: {t}")
        for (lv, check, f, t), n in many.items():
            if not full and n > MOST:
                print(f"  {lv:6s}  {f if check != 'left_over' else 'files and folders'}: and {n - MOST} more{f' ({t})' if t else ''}, --all shows them")


def main(a):
    if any(q in ('-h', '--help') for q in a) or any(q.startswith('-') and q not in ('--areas', '--all', '--cad', '--numbers') for q in a) or any(not q.startswith('-') and q not in CHECKS for q in a):
        print(__doc__)
        return 2
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf8', errors='replace')
    t0, F = time.time(), listed()
    if '--cad' in a:
        print('\n' + check_makers(F, full=True))
        return 0
    todo = [c for c in CHECKS if c in a] or list(CHECKS)
    said = {}
    for c in todo:
        t = time.time()
        if c == 'private':
            r = check_private(F, patterns())
        elif c == 'numbers':
            r = check_numbers(F, '--numbers' in a)
        else:
            r = globals()['check_' + c](F)
        said[c] = f'{r} ({time.time() - t:.0f} s)'
    order = {c: k for k, c in enumerate(CHECKS)}
    rows, once = collections.defaultdict(list), set()
    for q in sorted(found, key=lambda q: (LEVELS.index(q[0]), order[q[1]], q[2], q[3])):
        if q not in once:
            once.add(q)
            rows[area(q[2]) if '--areas' in a else q[1]].append(q)
    show(rows, (lambda g: (LEVELS.index(g[1][0][0]), g[0])) if '--areas' in a else (lambda g: order[g[0]]), '--all' in a)
    n = collections.Counter(q[0] for q in once)
    print('\nWhat was looked at')
    for c in todo:
        k = collections.Counter(q[0] for q in once if q[1] == c)
        print(f"  {c:10s} {', '.join(f'{k[v]} {v}' for v in LEVELS if k[v]) or 'fine':32s} {said[c]}")
    print(f"\n{'NOT READY to be made public' if n['REPAIR'] else 'Ready to be made public, as far as this script can see'}: "
          f"{n['REPAIR']} x REPAIR, {n['LOOK']} x LOOK, {n['HINT']} x HINT. {time.time() - t0:.0f} s")
    return 1 if n['REPAIR'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
