"""Pictures of the scene. Uses MuJoCo's Filament renderer when it works here, else the classic one."""
import ctypes
import sys

import mujoco
import numpy as np

LOOK = '''
    <light name="sun" type="directional" pos="2.6 -2.2 4.2" dir="-.46 .47 -.78" diffuse=".95 .98 1" bulbradius=".12" castshadow="true"/>
    <light name="front" type="directional" dir="-.45 .75 -.25" diffuse=".40 .42 .44" castshadow="false"/>
    <light name="floor" type="directional" dir=".1 .3 1" diffuse=".35 .35 .35" castshadow="false"/>'''
EXTRA = '''
  <custom>
    <text name="filament.shadows.type" data="pcss"/>
    <numeric name="filament.shadows.map_size" data="4096"/>
    <numeric name="filament.fallback.head_light_intensity" data="12000"/>
    <numeric name="filament.fallback.scene_light_intensity" data="230000"/>
    <numeric name="filament.fallback.environment_light_intensity" data="22000"/>
    <numeric name="filament.fallback.environment_light_diffuse_scale" data=".55"/>
    <numeric name="filament.clear_color" data=".82 .825 .83 1"/>
  </custom>'''
# colours for the pictures only: the dark parts a little lighter than they are, so that their shape can be seen
COLOR = dict(g_print=(.17, .178, .19), g_box=(.21, .22, .235), g_black=(.085, .087, .095), black=(.15, .155, .163), screen=(.07, .09, .12), a_white=(.86, .87, .885), g_link=(.80, .81, .825), floor=(.80, .81, .83))
FLOOR_M = 12                                             # half size of the floor in the pictures: big enough to hide its edge, small enough for clean shadows


def _use_nvidia():
    """Windows laptops hand OpenGL to the built-in graphics first, and some of those drivers return black pictures.
    Loading the NVIDIA library in this process is enough to get the better card. Does nothing elsewhere."""
    if sys.platform != 'win32':
        return
    try:
        q = ctypes.WinDLL('nvapi64.dll').nvapi_QueryInterface
        q.restype, q.argtypes = ctypes.c_void_p, [ctypes.c_uint]
        ctypes.CFUNCTYPE(ctypes.c_int)(q(0x0150E828))()
    except OSError:
        pass


class Camera:
    """view r (m) away from `at`, seen from azimuth and elevation (deg), or a named camera of the model"""
    def __init__(self, at=(0, 0, 0), r=1.0, az=0.0, el=-20.0, fovy=32.0, name=None):
        self.at, self.r, self.az, self.el, self.fovy, self.name = np.array(at, float), r, az, el, fovy, name

    def mix(self, o, t):
        """camera between self and o, t from 0 to 1 with soft ends"""
        t = t * t * (3 - 2 * t)
        f = lambda a, b: a + (b - a) * t
        return Camera(f(self.at, o.at), f(self.r, o.r), f(self.az, o.az), f(self.el, o.el), f(self.fovy, o.fovy))

    def mjv(self, m):
        c = mujoco.MjvCamera()
        if self.name:
            c.type, c.fixedcamid = mujoco.mjtCamera.mjCAMERA_FIXED, m.camera(self.name).id
        else:
            m.vis.global_.fovy = self.fovy
            c.lookat[:], c.distance, c.azimuth, c.elevation = self.at, self.r, self.az, self.el
        return c


class Painter:
    def __init__(self, m, w=1280, h=720, classic=False):
        self.m, self.w, self.h, self.px = m, w, h, np.zeros((h, w, 3), np.uint8)
        for i in range(m.nmat):
            name = m.material(i).name
            if name in COLOR:
                m.mat_rgba[i, :3] = COLOR[name]
            elif name.startswith('o_') and m.mat_rgba[i, :3].max() < .17:      # the dark prints of the OLGA grippers
                m.mat_rgba[i, :3] = .09 + .75 * m.mat_rgba[i, :3]
        for i in np.flatnonzero(m.geom_type == mujoco.mjtGeom.mjGEOM_PLANE):
            m.geom_size[i, :2] = FLOOR_M
        m.vis.map.zfar = 1.6 * FLOOR_M / m.stat.extent
        self.kind = 'classic'
        if not classic:
            try:
                self._filament()
                return
            except Exception as e:                       # old graphics driver or an older MuJoCo
                print('Filament renderer not usable here, using the classic one:', e)
        self.r = mujoco.Renderer(m, h, w)
        self.opt = mujoco.MjvOption()
        self.opt.geomgroup[:] = [1, 1, 1, 0, 0, 0]

    def _filament(self):
        _use_nvidia()
        from mujoco import mjrf
        from mujoco.rendering.filament import model_scene, renderer
        c = mjrf.ContextConfig()
        c.graphics_api = mjrf.GraphicsApi.GRAPHICS_API_OPENGL
        self.ctx = mjrf.Context(c)
        self.R, self.View = renderer.Renderer(self.ctx), renderer.View
        self.ctx.set_clear_color([.82, .825, .83])
        self.scene = model_scene.ModelScene(self.ctx, self.m, self.R.scene('s'))
        self.R.target('o', self.px)
        d = mujoco.MjData(self.m)
        mujoco.mj_forward(self.m, d)
        self.kind = 'filament'
        if self.shot(d, Camera((.5, .3, .8), 2)).max() < 20:
            raise RuntimeError('black picture')

    def shot(self, d, cam):
        """picture as a (h, w, 3) array"""
        c = cam.mjv(self.m)
        if self.kind == 'filament':
            self.scene.update(d)
            self.R.render([self.View(scene='s', target='o', camera=mujoco.mjv_camera2GLCamera(self.m, d, c))])
            return self.px.copy()
        self.r.update_scene(d, c, self.opt)
        self.r.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 1
        return self.r.render()
