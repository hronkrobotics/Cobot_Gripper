"""Screw drive and gripper firmware of the first design, as seen by the simulation.

ScrewDrive  puts load dependent dry friction into the screw and the gear mesh. This is what makes the
            Tr8x2 screw hold with the motor off, and what gives the 0.9 loss in the pad force equation.
Firmware    a small copy of what the gripper board will do: step the motor, read the encoder, see a stall,
            switch the motor off and report "object" or "no object". It never looks at the simulated truth.
"""
import mujoco
import numpy as np

from common import MM
from first_kin import P, opening_of_rack, rack_of_opening, screw_factors, torque_of_thrust
from first_model import TWO_PI_L


class ScrewDrive:
    def __init__(self, m, d, cfg, mu=None):
        self.m, self.d = m, d
        dr = cfg['drive']
        self.mu = dr['screw_friction'] if mu is None else mu
        self.eta = dr['gear_and_joint_efficiency']
        tl, up, down = screw_factors(self.mu)
        self.k_up, self.k_down = up * TWO_PI_L - 1, 1 + down * TWO_PI_L        # friction per newton of thrust
        self.a = m.actuator('screw').id
        self.rack = m.joint('rack').id
        self.q, self.v = m.jnt_qposadr[self.rack], m.jnt_dofadr[self.rack]
        self.drv = [m.jnt_dofadr[m.joint(f'driver_{n}').id] for n in 'rl']
        self.eq = [m.equality(f'gear_{n}').id for n in 'rl']
        self.lock = m.equality('screw_lock').id
        self.base_rack, self.base_drv = m.dof_frictionloss[self.v], m.dof_frictionloss[self.drv[0]]
        self.rows = None
        self.gear = np.zeros(2)                                                # torque in each sector gear, N m
        self.thrust = 0.0                                                      # load on the nut, N, + = pads pressed

    def set_torque(self, T):
        """motor torque limit in N m, 0 = motor off"""
        self.m.actuator_forcerange[self.a] = -T * TWO_PI_L, T * TWO_PI_L
        if T:
            self.d.eq_active[self.lock] = 0

    def motor_torque(self):
        return float(self.d.actuator_force[self.a] / TWO_PI_L)

    def update(self):
        """call before every mj_step"""
        d = self.d
        if self.rows is None or d.efc_id[self.rows[0]] != self.eq[0] or d.efc_id[self.rows[1]] != self.eq[1]:
            ne = d.ne
            isj = d.efc_type[:ne] == int(mujoco.mjtConstraint.mjCNSTR_EQUALITY)
            self.rows = [int(np.flatnonzero(isj & (d.efc_id[:ne] == e))[0]) for e in self.eq]
        self.gear[0], self.gear[1] = d.efc_force[self.rows[0]], d.efc_force[self.rows[1]]
        load = (self.gear[0] + self.gear[1]) / (P.RP * MM)                     # + = gears push the rack to close
        self.thrust = -load
        f_m = d.actuator_force[self.a]                                         # motor force at the rack
        # load on the rack is -load; the motor works against it when both have opposite signs
        k = self.k_up if f_m * load > 0 else self.k_down
        fl = self.m.dof_frictionloss
        fl[self.v] = self.base_rack + abs(load) * max(k, 0.0)
        fl[self.drv[0]] = self.base_drv + (1 - self.eta) * abs(self.gear[0])
        fl[self.drv[1]] = self.base_drv + (1 - self.eta) * abs(self.gear[1])
        if self.m.actuator_forcerange[self.a, 1] == 0:
            self.stick(abs(load), fl[self.v])

    def stick(self, load, limit):
        """motor off and screw at rest: static friction holds the exact position until the load beats it"""
        d = self.d
        if d.eq_active[self.lock]:
            if abs(d.efc_force[d.ne - 1]) > limit:
                d.eq_active[self.lock] = 0
        elif abs(d.qvel[self.v]) < 2e-5 and load < limit:
            self.m.eq_data[self.lock, 0] = d.qpos[self.q] - self.m.qpos0[self.q]
            d.eq_active[self.lock] = 1


class Firmware:
    """object flag like the usual two-finger grippers: 0 moving, 1 stopped while opening, 2 stopped while closing, 3 at target"""
    LAG = 0.04 * MM                     # four full steps behind = stall
    COUNT = P.SCREW['lead'] * MM / 4096    # AS5600 count at the rack
    ACC = 0.10                          # m/s2 at the rack

    def __init__(self, drive, cfg):
        self.dr, self.cfg = drive, cfg
        self.kp = drive.m.actuator_gainprm[drive.a, 0]
        self.pos = self.goal = self.encoder()
        self.vel, self.speed, self.T = 0.0, 0.0, 0.0
        self.obj, self.on, self.t_hold, self.dt = 3, False, 0.0, drive.m.opt.timestep
        self.t_end = 0.0
        self.hold_on = False

    def encoder(self):
        return round(self.dr.d.qpos[self.dr.q] / self.COUNT) * self.COUNT

    def opening(self):
        return opening_of_rack(self.encoder())

    def move(self, width, speed=None, thrust=None):
        """go to an opening (m) at a rack speed (mm/s) with a thrust limit (N)"""
        dr = self.cfg['drive']
        self.goal = rack_of_opening(width)
        self.speed = (dr['fast_mm_s'] if speed is None else speed) * MM
        self.T = torque_of_thrust(min(thrust or dr['thrust_limit_N'], dr['thrust_limit_N']), dr['screw_friction'])
        self.pos, self.vel, self.obj, self.on, self.t_hold, self.t_end = self.encoder(), 0.0, 0, True, 0.0, 0.0
        self.dr.set_torque(self.T)

    # ---- the same words as in ak45.py, so that pick_place.py does not have to know the gripper
    BEND = .0014                                                    # m, the fingers bend by about this much, so the encoder reads less than the part width

    def open(self, width, gentle=False):
        """open or close to a width without a grip"""
        self.move(width, speed=6 if gentle else None)

    def grip(self, thrust, width=None):
        """close until the part stops the fingers"""
        self.move(0.0, speed=self.cfg['drive']['squeeze_mm_s'] * 1.6, thrust=thrust)

    def width(self):
        """width of the part in the hand (m), as the gripper sees it"""
        return self.opening() + self.BEND

    def watch_start(self, thrust):
        self.w_held, self.phase, self.again = self.opening(), 0, thrust

    def watch(self, lifted):
        """True if the part got lost. The screw holds by itself, so the only way to know is a short second squeeze, 40 mm up"""
        if self.phase == 0 and lifted > .040:
            self.move(0.0, speed=self.cfg['drive']['squeeze_mm_s'], thrust=self.again)
            self.phase = 1
        elif self.phase == 1 and self.obj:
            self.phase = 2
            return self.obj != 2 or self.opening() < self.w_held - .0025
        elif self.phase == 1 and self.opening() < self.w_held - .006:
            return True
        return False

    def time_left(self):
        """s until the current move is done if nothing gets in the way"""
        return abs(self.goal - self.pos) / self.speed + self.speed / self.ACC if self.obj == 0 else 0.0

    def time_for(self, width):
        """s that a fast move to this opening (m) takes from here"""
        v = self.cfg['drive']['fast_mm_s'] * MM
        return abs(rack_of_opening(width) - self.pos) / v + v / self.ACC

    def step(self):
        enc = self.encoder()
        if self.obj == 0:
            err = self.goal - self.pos
            v = np.sign(err) * min(self.speed, (2 * self.ACC * abs(err)) ** .5)
            self.vel += np.clip(v - self.vel, -self.ACC * self.dt, self.ACC * self.dt)
            if abs(err) < 2e-6 or abs(err) <= abs(self.vel) * self.dt:
                self.pos, self.vel, self.t_end = self.goal, 0.0, self.t_end + self.dt
                if abs(self.pos - enc) < self.LAG:
                    self.obj = 3
                elif self.t_end > .15:                                         # all steps sent, but it hangs just short of the target
                    self.obj, self.pos = (2 if self.pos < enc else 1), enc
            else:
                self.pos += self.vel * self.dt
            lag = self.pos - enc
            if abs(lag) > self.T * TWO_PI_L / self.kp + self.LAG:
                self.obj = 2 if lag < 0 else 1
                self.pos = enc
            self.t_hold = 0.0
        else:
            self.t_hold += self.dt
            if self.on and self.t_hold > .05 and not self.hold_on:             # screw locks, so the motor rests
                self.on = False
                self.dr.set_torque(0.0)
        self.dr.d.ctrl[self.dr.a] = self.pos
