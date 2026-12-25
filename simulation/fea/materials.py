"""Materials and allowed stresses. Units: mm, N, MPa, g/cm3.

Every entry names where its numbers come from. "allow" is what a result is compared with:
    metal            von Mises stress
    printed part     along = stress in the layer plane, across = pull and shear between layers (see README, "How the stress is judged")
    load 'short' = stall, crash, handling.  'held' = grip or bolt force that stays for minutes or longer (creep). 'warm' = held at 45 to 60 C.
"""
import numpy as np

A = 'mechanical/design/drive_study/assumptions.md, section 7'
F = 'material table in mechanical/cadkit/asm_fusion.py'
R = ('judgement. Shear and Poisson are guided by measured CF-PETG (https://mdpi.com/2504-477X/6/4/101), no full set for printed PET-CF was found. '
     'Warm: half of held, because the plastic gets soft from about 75 C')

MAT = {
    '6061': dict(name='Aluminium 6061-T6', rho=2.70, E=69000.0, nu=0.33, yield_=276.0, allow=130.0,
                 source=f'E and allowed stress: {A}. nu and yield 276: usual handbook values for 6061-T6'),
    'steel': dict(name='Steel, plain', rho=7.85, E=205000.0, nu=0.29, yield_=235.0, allow=110.0,
                  source='E and nu: usual handbook values. Yield of S235, the weakest common steel. Allowed: same share of yield as 6061 (0.47), my choice'),
    's45c': dict(name='Steel S45C (C45)', rho=7.85, E=205000.0, nu=0.29, yield_=345.0, allow=160.0,
                 source='yield: usual value for S45C normalised (JIS table). Allowed: 0.47 x yield, my choice'),
    'stainless': dict(name='Stainless 304', rho=7.9, E=193000.0, nu=0.29, yield_=205.0, allow=97.0, source='usual handbook values. Allowed: 0.47 x yield, my choice'),
    'brass': dict(name='Brass', rho=8.5, E=100000.0, nu=0.34, yield_=125.0, allow=58.0, source='usual handbook values, half hard bar is higher. Allowed: 0.47 x yield, my choice'),
    'pom': dict(name='POM', rho=1.41, E=2900.0, nu=0.35, yield_=65.0, allow=20.0, allow_held=10.0, source=f'{F}. Allowed: my choice, yield / 3'),
    'petcf': dict(name='PET-CF, printed', rho=1.31, E=3500.0, Ez=2000.0, nu=0.35, nuz=0.30, Gz=700.0, yield_=40.0, printed=True,
                  along=dict(short=16.0, held=10.0, warm=5.0), across=dict(short=8.0, held=5.0, warm=2.5),
                  source=f'E, Ez, along and across: {A}. nuz 0.30, Gz 700 and the warm row: {R}. Yield: {F}'),
    'asagf': dict(name='ASA-GF, printed', rho=1.15, E=2900.0, Ez=1300.0, nu=0.36, nuz=0.30, Gz=480.0, yield_=35.0, printed=True,
                  along=dict(short=13.0, held=8.0, warm=4.0), across=dict(short=5.0, held=3.0, warm=1.5),
                  source=f'E, nu, yield: {F}. The rest is my estimate from the flexural data sheet values (across / along = 0.44 stiffness, 0.4 strength)'),
    'tpu': dict(name='TPU 95A', rho=1.21, E=45.0, nu=0.45, yield_=8.0, allow=4.0, allow_held=2.0, rubber=True, source=f'{F}. Allowed: my choice'),
    'peba': dict(name='PEBA 90A', rho=1.01, E=75.0, nu=0.45, yield_=8.0, allow=4.0, allow_held=2.0, rubber=True, source=f'{F}. Allowed: my choice'),
}


def rot6(Q):
    """matrix that turns strain (engineering shear, order xx yy zz xy yz zx) from global into the axes given by the rows of Q"""
    v = [(0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (2, 0)]
    T = np.zeros((6, 6))
    for i, (a, b) in enumerate(v):
        for j, (c, d) in enumerate(v):
            if a == b and c == d:
                T[i, j] = Q[a, c] ** 2
            elif a != b and c == d:
                T[i, j] = 2 * Q[a, c] * Q[b, c]
            elif a == b and c != d:
                T[i, j] = Q[a, c] * Q[a, d]
            elif a != b:
                T[i, j] = Q[a, c] * Q[b, d] + Q[a, d] * Q[b, c]
    return T


def frame_of(n):
    """rows = two directions in the layer plane and the layer normal"""
    n = np.asarray(n, float) / np.linalg.norm(n)
    a = np.eye(3)[np.argmin(np.abs(n))]
    a = np.cross(a, n)
    a /= np.linalg.norm(a)
    return np.array([a, np.cross(n, a), n])


class Material:
    """layers = direction in which the part was printed ('x', 'y', 'z' or a vector): the layers lie across it.
    Without it a printed material is calculated with E of the layer plane in all directions."""

    def __init__(self, key, layers=None, load='short', held_modulus=True, **change):
        d = dict(MAT[key]) if isinstance(key, str) else dict(key)
        d.update(change)
        self.key, self.d, self.load = key if isinstance(key, str) else d.get('name', 'own'), d, load
        self.name, self.rho, self.nu = d['name'], d['rho'] * 1e-3, d['nu']                 # g/mm3
        soft = 0.5 if load != 'short' and held_modulus and d.get('printed') else 1.0         # creep, assumptions.md
        self.E, self.Ez = d['E'] * soft, d.get('Ez', d['E']) * soft
        self.printed = bool(d.get('printed'))
        if isinstance(layers, str):
            layers = np.eye(3)['xyz'.index(layers.strip('+-'))]
        self.layers = None if layers is None else np.asarray(layers, float) / np.linalg.norm(layers)
        self.yield_ = d.get('yield_')
        E, nu = self.E, self.nu
        S = np.zeros((6, 6))
        if self.layers is None:
            S[:3, :3] = -nu / E
            S[[0, 1, 2], [0, 1, 2]] = 1 / E
            S[[3, 4, 5], [3, 4, 5]] = 2 * (1 + nu) / E
            self.D = np.linalg.inv(S)
        else:
            Ez, nuz, Gz = self.Ez, d['nuz'], d['Gz'] * soft                                  # nuz: narrowing across the layers when pulled along them
            S[0, 0] = S[1, 1] = 1 / E
            S[2, 2] = 1 / Ez
            S[0, 1] = S[1, 0] = -nu / E
            S[0, 2] = S[2, 0] = S[1, 2] = S[2, 1] = -nuz / E
            S[3, 3] = 2 * (1 + nu) / E
            S[4, 4] = S[5, 5] = 1 / Gz
            if np.linalg.eigvalsh(S).min() <= 0:
                raise ValueError(f'{self.name}: these elastic constants are not possible')
            self.Q = frame_of(self.layers)
            T = rot6(self.Q)
            self.D = T.T @ np.linalg.inv(S) @ T
        if self.printed:
            self.along, self.across = d['along'][load], d['across'][load]
            self.allow = self.along
        else:
            self.allow = d.get('allow_held', d['allow']) if load != 'short' else d['allow']

    def info(self):
        q = dict(name=self.name, E=self.E, nu=self.nu, rho_g_cm3=self.rho * 1e3, load=self.load, allowed_MPa=self.allow, source=self.d.get('source', 'given in the script'))
        if self.printed:
            q.update(allowed_across_layers_MPa=self.across, layers_across=None if self.layers is None else [round(float(v), 4) for v in self.layers])
            if self.layers is not None:
                q.update(E_across_layers=self.Ez, G_across_layers=self.d['Gz'] * self.E / self.d['E'], nu_across=self.d['nuz'])
        return q

    def judge(self, s):
        """share of the allowed stress used at every point, s = (n, 6) global stress. Returns {name: values}, 1 = at the limit"""
        out = {}
        if not self.printed:
            out['von Mises'] = von_mises(s) / self.allow
            return out
        if self.layers is None:
            out['von Mises'] = von_mises(s) / self.along
            return out
        S = full(s)
        L = np.einsum('ai,nij,bj->nab', self.Q, S, self.Q)
        a, b, c = L[:, 0, 0], L[:, 1, 1], L[:, 0, 1]
        plane = np.sqrt(np.maximum(a * a - a * b + b * b + 3 * c * c, 0))
        out['along layers'] = np.maximum(plane, np.maximum(-L[:, 2, 2], 0)) / self.along                  # squeezing the layers together counts here
        out['across layers'] = np.sqrt(np.maximum(L[:, 2, 2], 0) ** 2 + 3 * (L[:, 0, 2] ** 2 + L[:, 1, 2] ** 2)) / self.across
        return out


def full(s):
    return s[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)


def von_mises(s):
    a, b, c, d, e, f = s.T
    return np.sqrt(np.maximum(0.5 * ((a - b) ** 2 + (b - c) ** 2 + (c - a) ** 2) + 3 * (d * d + e * e + f * f), 0))
