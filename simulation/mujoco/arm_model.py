"""Dobot CR3: DH kinematics, closed form inverse kinematics and the MJCF of the arm.

Link frames, link masses and meshes come from Dobot's own ROS files (MIT, see assets/cr3/LICENSE).
The base frame of those files sits 6.5 mm above the mounting face, see assets/cr3/README.txt."""
import math

import numpy as np

from common import MM, RAD, fmt

BASE_LIFT = 6.5 * MM
D1, A2, A3, D4, D5, D6 = 128.3 * MM, -274 * MM, -230 * MM, 128.3 * MM, 116 * MM, 105 * MM
TAU = 2 * math.pi
LIMIT = np.array([360, 360, 155, 360, 360, 360]) * RAD      # hardware manual V1.3
V_MAX = np.full(6, 180 * RAD)                               # hardware manual V1.3, rad/s
REAL_MASS = 16.5                                            # hardware manual, the ROS files add up to 9.42 kg
REACH = -(A2 + A3)

# name, mass, com, (ixx iyy izz ixy ixz iyz), joint origin, joint rpy  -- from cr3_robot_ros1.urdf
H = math.pi / 2
LINKS = [
    ('base_link', 0.653, (-0.0027213, 0, 0.022038), (0.00075137, 0.00080094, 0.0010902, 0, 0, 0), None, None),
    ('Link1', 1.31100598822002, (-3.7e-05, -0.00394516685, 0.00364037839), (0.00202531168, 0.00198085795, 0.00183966901, -1.62e-6, 4.4e-7, 2.5689e-4), (0, 0, 0.1283), (0, 0, 0)),
    ('Link2', 3.40043726977504, (-0.129235280055, 1.44e-05, 0.133173619961), (0.00450581325, 0.00632329822, 0.00578241712, 1.58e-6, 8.5629e-5, -4.4e-7), (0, 0, 0), (H, H, 0)),
    ('Link3', 2.21449412948544, (-0.119822632176, 8.6e-08, 0.00998766378), (0.00236120281, 0.00313635345, 0.00285118872, 1.8e-8, 1.37629e-4, -1.4e-8), (-0.274, 0, 0), (0, 0, 0)),
    ('Link4', 0.842272956366123, (1.7e-07, 0.00345223612, -0.00287309997), (0.00100389824, 0.00079347357, 0.00099388985, -3e-9, -4e-9, 1.3342e-4), (-0.23, 0, 0.1283), (0, 0, -H)),
    ('Link5', 0.843692877114241, (-1.7e-07, -0.00333192404, -0.00286780844), (0.00100855327, 0.00079461468, 0.00099849736, -7e-9, 9e-9, -1.33905e-4), (0, -0.116, 0), (H, 0, 0)),
    ('Link6', 0.159409278145106, (-5.8e-07, 0.00027013084, -0.0201386770), (8.294845e-05, 8.359283e-05, 1.3191109e-04, -1e-9, -1.7e-11, -1.339e-7), (0, 0.105, 0), (-H, 0, 0)),
]
# coarse capsules for the clearance checks: link, from, to, radius (m), in the link frame
CAPS = [('base_link', (0, 0, .045), (0, 0, .075), .066), ('Link1', (0, 0, -.045), (0, 0, .025), .058), ('Link1', (0, -.03, 0), (0, -.045, 0), .058),
        ('Link2', (0, 0, .085), (0, 0, .155), .057), ('Link2', (0, 0, .135), (-.274, 0, .135), .052), ('Link2', (-.274, 0, .085), (-.274, 0, .15), .05),
        ('Link3', (0, 0, .0), (0, 0, .03), .05), ('Link3', (0, 0, .008), (-.23, 0, .008), .043), ('Link3', (-.23, 0, -.02), (-.23, 0, .045), .042),
        ('Link4', (0, -.03, 0), (0, -.07, 0), .041), ('Link4', (0, 0, -.045), (0, 0, .005), .041),
        ('Link5', (0, .025, 0), (0, .055, 0), .041), ('Link5', (0, 0, -.045), (0, 0, .005), .041), ('Link6', (0, 0, -.03), (0, 0, -.028), .04)]


def rpy(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr], [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr], [-sp, cp * sr, cp * cr]])


def dh(th, d, a, al):
    c, s, ca, sa = math.cos(th), math.sin(th), math.cos(al), math.sin(al)
    return np.array([[c, -s * ca, s * sa, a * c], [s, c * ca, -c * sa, a * s], [0, sa, ca, d], [0, 0, 0, 1]])


def fk(q):
    """flange pose in the base_link frame"""
    T = dh(q[0], D1, 0, H) @ dh(q[1] - H, 0, A2, 0) @ dh(q[2], 0, A3, 0)
    return T @ dh(q[3] - H, D4, 0, H) @ dh(q[4], D5, 0, -H) @ dh(q[5], D6, 0, 0)


def ik(T, near=None, wrist=(1, -1), elbow=(1, -1)):
    """all joint solutions for a flange pose in the base_link frame, each angle moved next to `near`"""
    out = []
    (nx, _, zx, px), (ny, _, zy, py), (nz, _, zz, pz) = T[0], T[1], T[2]
    ox, oy = T[0][1], T[1][1]
    wx, wy, wz = px - D6 * zx, py - D6 * zy, pz - D6 * zz            # centre of joint 5
    r = math.hypot(wx, wy)
    if r < abs(D4) + 1e-6:
        return out
    phi, off = math.atan2(wy, wx), math.acos(D4 / r)
    for s1 in (1, -1):
        t1 = phi + s1 * off + H
        s, c = math.sin(t1), math.cos(t1)                            # axis of joints 2 to 4 is n = (s, -c, 0)
        c5 = min(1.0, max(-1.0, zx * s - zy * c))
        for s5 in wrist:
            t5 = s5 * math.acos(c5)
            v5 = math.sin(t5)
            if abs(v5) < 1e-4:
                continue
            t6 = math.atan2(-(ox * s - oy * c) / v5, (nx * s - ny * c) / v5)
            # x axis of link 4, then its z axis = axis of joint 5
            ax, ay, az = (c5 * s - zx) / v5, (-c5 * c - zy) / v5, -zz / v5
            bx, by, bz = az * c, az * s, -ax * c - ay * s
            t234 = math.atan2(bx * c + by * s, -bz)
            # centre of joint 4 in the plane of the arm
            x = (wx - D5 * bx - D4 * s) * c + (wy - D5 * by + D4 * c) * s
            y = wz - D5 * bz - D1
            c3 = (x * x + y * y - A2 * A2 - A3 * A3) / (2 * A2 * A3)
            if abs(c3) > 1:
                continue
            for s3 in elbow:
                t3 = s3 * math.acos(c3)
                t2 = math.atan2(y, x) - math.atan2(A3 * math.sin(t3), A2 + A3 * math.cos(t3))
                q = [t1, t2 + H, t3, t234 - t2 - t3 + H, t5, t6]
                for k in range(6):
                    ref = near[k] if near is not None else 0.0
                    v = q[k] + round((ref - q[k]) / TAU) * TAU
                    if abs(v) > LIMIT[k]:
                        v -= math.copysign(TAU, v)
                    q[k] = v
                if all(abs(v) <= l for v, l in zip(q, LIMIT)):
                    out.append(np.array(q))
    return out


def ik_near(T, near):
    """the solution next to the joint angles `near` with the same elbow and wrist, or None"""
    s = ik(T, near, (1,) if near[4] > 0 else (-1,), (1,) if near[2] > 0 else (-1,))
    return min(s, key=lambda q: np.abs(q - near).max()) if s else None


def arm(pos, R, tool, scale_mass=True, stl=True):
    """MJCF of the arm with `tool` (an XML string) fixed to the flange. pos, R: mounting face in the world."""
    from common import quat
    k = REAL_MASS / sum(l[1] for l in LINKS) if scale_mass else 1.0
    mat = lambda n: 'a_white'
    vis = lambda n: f'<geom class="avis" type="mesh" mesh="cr3_{n}" material="{mat(n)}"/>'
    cap = lambda n: ''.join(f'<geom name="arm_{i}" class="acol" type="capsule" fromto="{fmt(a, b)}" size="{r}"/>' for i, (l, a, b, r) in enumerate(CAPS) if l == n)

    def inert(l):
        ixx, iyy, izz, ixy, ixz, iyz = np.array(l[3]) * k
        return f'<inertial pos="{fmt(l[2])}" mass="{fmt(l[1] * k)}" fullinertia="{fmt(ixx, iyy, izz, ixy, ixz, iyz)}"/>'

    inner = tool
    for i in range(6, 0, -1):
        l = LINKS[i]
        inner = f'''<body name="{l[0]}" pos="{fmt(l[4])}" quat="{fmt(quat(rpy(*l[5])))}">
      <joint name="joint{i}" class="arm" range="{fmt(-LIMIT[i - 1], LIMIT[i - 1])}" armature="{.35 if i < 4 else .12}"/>
      {inert(l)}{vis(l[0])}{cap(l[0])}
      {inner}
    </body>'''
    l = LINKS[0]
    up = np.asarray(pos) + np.asarray(R) @ [0, 0, BASE_LIFT]
    body = f'''<body name="arm_mount" pos="{fmt(up)}" quat="{fmt(quat(np.asarray(R)))}">
    <site name="base_ft" pos="0 0 {-BASE_LIFT}" size=".003" group="4"/>
    {inert(l)}{vis(l[0])}{cap(l[0])}
    {inner}
  </body>'''
    kp = [40000, 40000, 30000, 12000, 12000, 8000]
    act = ''.join(f'<position name="servo{i + 1}" joint="joint{i + 1}" kp="{kp[i]}" kv="{fmt(2 * math.sqrt(kp[i] * (1.2 if i < 3 else .2)))}"/>\n' for i in range(6))
    default = '''
    <default class="arm"><joint type="hinge" axis="0 0 1" damping="0"/></default>
    <default class="avis"><geom contype="0" conaffinity="0" group="2" mass="0"/></default>
    <default class="acol"><geom contype="4" conaffinity="3" group="3" mass="0" rgba=".3 .5 .9 .35"/></default>'''
    asset = '\n'.join(f'<mesh name="cr3_{l[0]}" file="cr3/{l[0]}.STL" inertia="shell"/>' for l in LINKS)
    asset += '\n<material name="a_white" rgba=".88 .885 .89 1" roughness=".42" metallic="0" specular=".4" shininess=".4"/>'
    return dict(body=body, actuator=act, default=default, asset=asset, sensor='<force name="base_f" site="base_ft"/><torque name="base_t" site="base_ft"/>')


def self_test(n=2000, seed=0):
    """largest position (mm) and angle (deg) error of the inverse kinematics over random poses"""
    rng = np.random.default_rng(seed)
    ep = ea = 0.0
    miss = 0
    for _ in range(n):
        q = rng.uniform(-1, 1, 6) * np.minimum(LIMIT, math.pi) * .98
        T = fk(q)
        S = ik(T)
        if not S:
            miss += 1
            continue
        for s in S:
            E = fk(s)
            ep = max(ep, np.linalg.norm(E[:3, 3] - T[:3, 3]) / MM)
            ea = max(ea, math.degrees(math.acos(np.clip((np.trace(E[:3, :3].T @ T[:3, :3]) - 1) / 2, -1, 1))))
        if min(np.abs((s - q + math.pi) % (2 * math.pi) - math.pi).max() for s in S) > 1e-5:
            miss += 1
    return ep, ea, miss


if __name__ == '__main__':
    print('IK error mm, deg, missed poses:', self_test())
