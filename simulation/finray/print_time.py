"""Print time and plastic of a part lying on its side.

slice_time() runs the Bambu Studio command line on the extruded outline (A1 printer, 0.4 mm nozzle,
0.2 mm layers, solid). estimate() is a formula fitted to such runs, so the design study does not
need the slicer. Nothing is sent to a printer.

  python print_time.py fit      slices 24 designs of the scan, fits the formula -> results/print_time.csv, print_time_fit.json
  python print_time.py add      writes minutes and grams of the whole soft finger into soft_scan.csv and soft_zoom.csv
  python print_time.py final    slices the chosen parts and the current finger -> results/print_parts.csv"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import numpy as np

ROOT = 'C:/Program Files/Bambu Studio/'
PROFILES = ROOT + 'resources/profiles/BBL/'
FLEX = dict(speed=30.0, flow=3.0, filament='Generic TPU @BBL A1', density=1.01)        # PEBA 90A, slow
STIFF = dict(speed=60.0, flow=8.0, filament='Generic PETG @BBL A1', density=1.31)      # stand-in for PET-CF
LAYER = 0.2
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results')


def _flat(kind, name):
    """reads a slicer profile and everything it inherits from"""
    db = {}
    for f in glob.glob(PROFILES + kind + '/**/*.json', recursive=True):
        try:
            d = json.load(open(f, encoding='utf-8'))
            db[d.get('name')] = d
        except ValueError:
            pass
    d = db[name]
    chain = [d]
    while d.get('inherits'):
        d = db[d['inherits']]
        chain.append(d)
    out = {}
    for c in chain[::-1]:
        out.update(c)
    for k in ('inherits', 'instantiation'):
        out.pop(k, None)
    out.update({'name': name, 'from': 'system'})
    return out


def slice_time(shape, height=None, mat=FLEX, walls=6):
    """shape = shapely polygon (with height) or a path to an STL file. Returns minutes and grams"""
    import trimesh
    with tempfile.TemporaryDirectory() as tmp:
        tmp = tmp.replace(os.sep, '/')
        m = trimesh.load(shape) if isinstance(shape, str) else trimesh.creation.extrude_polygon(shape, height)
        lo, hi = m.bounds
        m.apply_translation([128 - (lo[0] + hi[0]) / 2, 128 - (lo[1] + hi[1]) / 2, -lo[2]])
        m.export(tmp + '/part.stl')
        p = _flat('process', '0.20mm Standard @BBL A1')
        for k in ('outer_wall_speed', 'inner_wall_speed', 'sparse_infill_speed', 'internal_solid_infill_speed',
                  'top_surface_speed', 'gap_infill_speed', 'small_perimeter_speed'):
            if k in p:
                p[k] = [str(mat['speed'])] if isinstance(p[k], list) else str(mat['speed'])
        p.update(sparse_infill_pattern='zig-zag', sparse_infill_density='100%', wall_loops=str(walls),
                 enable_support='0', brim_type='no_brim', layer_height=str(LAYER), enable_prime_tower='0',
                 curr_bed_type='Textured PEI Plate')
        f = _flat('filament', mat['filament'])
        f.update(filament_max_volumetric_speed=[str(mat['flow'])], filament_density=[str(mat['density'])])
        for n, d in (('machine', _flat('machine', 'Bambu Lab A1 0.4 nozzle')), ('process', p), ('filament', f)):
            json.dump(d, open(f'{tmp}/{n}.json', 'w'))
        os.mkdir(tmp + '/out')
        subprocess.run([ROOT + 'bambu-studio.exe', '--slice', '0', '--load-settings', f'{tmp}/machine.json;{tmp}/process.json',
                        '--load-filaments', f'{tmp}/filament.json', '--outputdir', tmp + '/out', tmp + '/part.stl'],
                       capture_output=True, timeout=120)
        t = open(glob.glob(tmp + '/out/*.gcode')[0], encoding='utf-8').read(4000)
    h = re.search(r'total estimated time: (?:(\d+)d )?(?:(\d+)h )?(?:(\d+)m )?(\d+)s', t)
    d, h_, mi, s = (int(v or 0) for v in h.groups())
    return d * 1440 + h_ * 60 + mi + s / 60, float(re.search(r'filament weight \[g\] : ([\d.]+)', t)[1])


def terms(poly, height):
    """what the time depends on: a constant, plastic in cm3, printed outline in metres"""
    return np.array([1.0, poly.area * height / 1000, poly.length * height / LAYER / 1000])


def estimate(poly, height):
    """minutes, from the fitted formula"""
    with open(os.path.join(OUT, 'print_time_fit.json')) as f:
        return float(np.array(json.load(f)['factors']) @ terms(poly, height))


def soft_from(row):
    """whole soft finger (with foot) of one table row"""
    from finger import Soft
    from parts import soft_part
    names = ('tf', 'tb', 'tr', 'ang', 'wb', 'wt', 'L', 'hs', 'scoop', 'zk', 'zc', 'z1')
    return soft_part(Soft(n=int(row['n']), **{k: float(row[k]) for k in names if k in row and row[k] == row[k]}))


def fit(n=24):
    import pandas as pd
    d = pd.read_csv(os.path.join(OUT, 'soft_scan.csv'))
    d = d[(d.id >= 0) & d.tip_limit.notna()].sort_values('volume')
    d = d.iloc[np.linspace(0, len(d) - 1, n).round().astype(int)]
    rows, A = [], []
    for _, r in d.iterrows():
        p = soft_from(r)
        m, g = slice_time(p, 27.0)
        A.append(terms(p, 27.0))
        rows.append(dict(id=int(r.id), volume_cm3=A[-1][1], outline_m=A[-1][2], minutes=m, grams=g))
        print(rows[-1], flush=True)
    A = np.array(A)
    y = np.array([r['minutes'] for r in rows])
    k = np.linalg.lstsq(A, y, rcond=None)[0]
    t = pd.DataFrame(rows)
    t['formula_minutes'] = A @ k
    t.round(3).to_csv(os.path.join(OUT, 'print_time.csv'), index=False)
    err = np.abs(A @ k / y - 1)
    json.dump(dict(factors=k.tolist(), meaning='minutes = a + b * plastic in cm3 + c * printed outline in metres',
                   mean_error=float(err.mean()), worst_error=float(err.max())), open(os.path.join(OUT, 'print_time_fit.json'), 'w'), indent=1)
    print('minutes = %.2f + %.3f cm3 + %.4f m, mean error %.1f %%, worst %.1f %%' % (*k, 100 * err.mean(), 100 * err.max()))


def add():
    import pandas as pd
    for name in ('soft_scan.csv', 'soft_zoom.csv', 'soft_sweep.csv'):
        path = os.path.join(OUT, name)
        if not os.path.exists(path):
            continue
        d = pd.read_csv(path)
        mi, gr = np.full(len(d), np.nan), np.full(len(d), np.nan)
        for i, r in enumerate(d.to_dict('records')):
            if r['id'] >= 0 and r.get('volume') == r.get('volume'):
                p = soft_from(r)
                mi[i], gr[i] = estimate(p, 27.0), p.area * 27.0 / 1000 * FLEX['density']
        d['minutes'], d['grams'] = mi.round(1), gr.round(2)
        d.to_csv(path, index=False)
        print(name, 'print time', np.nanmin(mi).round(), 'to', np.nanmax(mi).round(), 'min')


def final():
    """slices the real 3D parts, turned the way they are printed"""
    import pandas as pd
    import trimesh
    from build123d import export_stl
    import check_solid
    from finger import Current
    lay = dict(soft=[[1, 0, 0], [0, 0, -1], [0, 1, 0]], pad=[[0, 1, 0], [0, 0, 1], [1, 0, 0]])       # y up, or x up for the pad
    lay['shell'] = lay['hard'] = lay['soft']
    text = dict(soft=('soft finger', FLEX, 'PEBA 90A, 30 mm/s, 3 mm3/s'), shell=('hard shell', STIFF, 'PET-CF, 60 mm/s, 8 mm3/s'),
                hard=('hard finger', STIFF, 'PET-CF, 60 mm/s, 8 mm3/s'), pad=('pad', dict(FLEX, density=1.22), 'TPU 95A, 30 mm/s, 3 mm3/s'))
    rows = []

    def done(name, r, what):
        rows.append(dict(part=name, minutes=round(r[0], 1), grams=round(r[1], 2), settings=what + ', solid, 0.4 mm nozzle, 0.2 mm layers'))
        print(rows[-1], flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        for k, solid in check_solid.parts().items():
            export_stl(solid, f'{tmp}/{k}.stl', tolerance=0.02)
            m = trimesh.load(f'{tmp}/{k}.stl')
            T = np.eye(4)
            T[:3, :3] = lay[k]
            m.apply_transform(T)
            m.export(f'{tmp}/{k}.stl')
            done(text[k][0], slice_time(f'{tmp}/{k}.stl', mat=text[k][1]), text[k][2])
    done('current soft finger', slice_time(Current().polygon(z_low=-1.0), 30.0, FLEX), 'PEBA 90A, same settings')
    pd.DataFrame(rows).to_csv(os.path.join(OUT, 'print_parts.csv'), index=False)


if __name__ == '__main__':
    globals()[sys.argv[1] if len(sys.argv) > 1 else 'fit']()
