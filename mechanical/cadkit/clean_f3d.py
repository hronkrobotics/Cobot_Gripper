"""Takes the login name of this computer out of a Fusion archive, before the file is passed on.

    python cadkit/clean_f3d.py link/cad/olga_link.f3d [more files]

Fusion writes the full path of its own joint symbols into every archive, with the name of the user in it. This script puts x in its place,
with the same number of letters, so that nothing else in the file moves. Needs Python 3.14, because Fusion packs with zstd.
It also reads the whole file again at the end and stops when the name is still there."""
import getpass
import os
import re
import sys
import zipfile


def patterns(name):
    for enc in ('utf-8', 'utf-16-le'):
        yield re.compile(re.escape(('Users/' + name).encode(enc)), re.I), ('Users/' + 'x' * len(name)).encode(enc)
        yield re.compile(re.escape(('Users\\' + name).encode(enc)), re.I), ('Users\\' + 'x' * len(name)).encode(enc)


def clean(path, name=None):
    name, new, n = name or getpass.getuser(), path + '.new', 0
    with zipfile.ZipFile(path) as a, zipfile.ZipFile(new, 'w') as b:
        for i in a.infolist():
            d = a.read(i)
            for old, x in patterns(name):
                d, k = old.subn(lambda m: x, d)
                n += k
            b.writestr(i, d, i.compress_type)
    os.replace(new, path)
    with zipfile.ZipFile(path) as z:
        left = [i.filename for i in z.infolist() for enc in ('utf-8', 'utf-16-le') if name.lower().encode(enc) in z.read(i).lower()]
    if left:
        raise SystemExit(f'{path}: the name is still in {left}')
    print(f'{path}: {n} places changed, {os.path.getsize(path) // 1024} kB')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for p in sys.argv[1:]:
        clean(p)
