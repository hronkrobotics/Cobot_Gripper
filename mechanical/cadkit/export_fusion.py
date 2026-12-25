"""Exports from Fusion for the open gripper table (run after asm_fusion.build): one STEP and one 3MF or STL per own part,
the whole gripper as STEP, and the Fusion archive with the full history.
    import export_fusion as x; x.parts('...\\\\cad\\\\rail'); x.whole('...\\\\cad\\\\rail')
For files that everybody may have: x.open_copy() first. It saves the document under a new name and puts our own redrawn motor in place of the file from CubeMars.
Printed parts are turned to their print direction when table.py has PARTS[...]['print'] = (x, y, z), the direction that points up on the printer."""
import os

import adsk.core
import adsk.fusion
import asm_fusion as f


def _name(n):
    return n.replace(' ', '_').replace('/', '-')


def parts(folder, names=None, mesh=True):
    """STEP for every own part, mesh (3MF) for the printed ones"""
    d = f.fx.design()
    em = d.exportManager
    T = f.T
    os.makedirs(os.path.join(folder, 'step'), exist_ok=True)
    os.makedirs(os.path.join(folder, 'print'), exist_ok=True)
    out = []
    used = {c[1] for c in T.CH}
    for n, p in T.PARTS.items():
        if 'make' not in p or n not in used or (names and n not in names):
            continue
        c = f.comp_named(n)
        if c is None:
            raise RuntimeError('not built: ' + n)
        q = os.path.join(folder, 'step', _name(n) + '.step')
        if not em.execute(em.createSTEPExportOptions(q, c)):
            raise RuntimeError('STEP export failed: ' + n)
        out.append(q)
        if mesh and p.get('kind') == 'printed':
            q = os.path.join(folder, 'print', _name(n) + '.stl')
            o = em.createSTLExportOptions(c.bRepBodies.item(0), q)
            o.isBinaryFormat = True
            o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
            o.sendToPrintUtility = False
            if not em.execute(o):
                raise RuntimeError('STL export failed: ' + n)
            out.append(q)
        adsk.doEvents()
    print('files', len(out), 'kB', sum(os.path.getsize(q) for q in out) // 1024)
    return out


def whole(folder, name=None):
    """the assembly as one STEP file and as a Fusion archive"""
    d = f.fx.design()
    em = d.exportManager
    name = name or _name(f.T.DOC)
    os.makedirs(folder, exist_ok=True)
    for q, o in ((os.path.join(folder, name + '.step'), None), (os.path.join(folder, name + '.f3d'), None)):
        o = em.createSTEPExportOptions(q, d.rootComponent) if q.endswith('.step') else em.createFusionArchiveExportOptions(q, d.rootComponent)
        if not em.execute(o):
            raise RuntimeError('export failed: ' + q)
        print(q, os.path.getsize(q) // 1024, 'kB')
        adsk.doEvents()


def _products(path):
    import re
    with open(path, encoding='latin-1') as h:
        return set(re.findall(r"=\s*PRODUCT\s*\(\s*'([^']+)'", h.read()))


def makers_inside():
    """names of components that came from a maker's own file. Must be empty before a file is passed on"""
    d, bad = f.fx.design(), []
    names = {d.allComponents.item(i).name.split(' inside')[0].split(' (')[0] for i in range(d.allComponents.count)}
    for part, path in f.MAKER.items():
        if os.path.exists(path):
            bad += sorted(names & (_products(path) - _products(os.path.join(f.MECH, 'common', 'step', f.T.PARTS[part]['step']))))
    return bad


def open_copy(name=None):
    """step 1 of 2: saves the open document as a copy and takes the assembly and the maker's parts out of it. Then call open_build()"""
    app = f.fx.app
    doc = app.activeDocument
    if doc.name.split(' v')[0] != f.T.DOC:
        raise RuntimeError(f'{doc.name} is open, not {f.T.DOC}')
    name = name or f.T.DOC + ' open files'
    if not doc.saveAs(name, doc.dataFile.parentFolder, 'the same hand without any file of a maker inside', ''):
        raise RuntimeError('could not save the copy')
    f.unbuild()
    root = f.fx.design().rootComponent
    for part in f.MAKER:
        for i in reversed(range(root.occurrences.count)):
            if root.occurrences.item(i).component.name == part:
                root.occurrences.item(i).deleteMe()
    print(app.activeDocument.name, 'components of makers left:', makers_inside())


def open_build():
    """step 2 of 2: our own model of the motor, then the whole assembly again"""
    if not f.fx.app.activeDocument.name.startswith(f.T.DOC + ' open files'):
        raise RuntimeError('call open_copy() first')
    f.USE_MAKER = False
    f.bought()
    f.build()
    f.lock_parts()
    left = makers_inside()
    if left:
        raise RuntimeError(f'still inside: {left}')
    print('nothing of a maker inside')
