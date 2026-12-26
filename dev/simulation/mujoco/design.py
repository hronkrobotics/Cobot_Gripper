"""Which drawing do the results in a folder belong to? Kept beside the results, because config/<gripper>.json is written again with every new CAD."""
import hashlib
import json

import common


def now(name):
    """the design that config/<name>.json and assets/<name>/ hold at the moment"""
    J, h = common.load(name), hashlib.md5()
    for f in sorted((common.ASSETS / name).glob('c_*.stl')):
        h.update(f.read_bytes())
    return dict(name=name, title=J['title'], status=J['status'], folder=J['folder'], fingers=J['fingers'], cad=J['source_sha1'], shapes=h.hexdigest()[:12])


def save(folder, name):
    if name != 'first_design':
        (folder / 'design.json').write_text(json.dumps(now(name), indent=1), encoding='utf-8')


def of(folder, name):
    """the design that the results in this folder were made with"""
    if name == 'first_design':
        return dict(name=name, title='First design', status='first design, not the main design any more')
    f = folder / 'design.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else now(name)
