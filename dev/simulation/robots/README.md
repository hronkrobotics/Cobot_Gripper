# Robot models of the grippers

MuJoCo and URDF models of OLGA Rail, OLGA Link and OLGA Iris, made from the same tables as the CAD (`mechanical/<gripper>/table.py`).

CAD and design complete, initial prototyping underway. Every number here is calculated or simulated.

Design: Haroon Khalid

## Make them again after a CAD change

```
python mechanical/cadkit/export_robot.py rail
python mechanical/cadkit/export_robot.py link
python mechanical/cadkit/export_robot.py iris
```

One command writes the models and runs the tests. `notest` at the end leaves the tests out. Before that you can look at the joints alone:

```
python mechanical/cadkit/joints.py rail
```

| File in `rail/`, `link/` or `iris/` | For |
| --- | --- |
| `rail.xml` | MuJoCo |
| `rail_ros.urdf` | ROS 2, paths like `package://cobot_gripper_robots/rail/meshes/...` |
| `rail.urdf` | other programs, paths next to the file |
| `rail.json` | masses, forces, limits, names of joints and bodies |
| `rail_curves.csv` | every joint, the spring force and the tip height over the whole opening |
| `meshes/` | STL in mm. `v_*` to look at, `c_*` convex pieces for contact. Less than 2 MB for each hand |
| `../results/rail_*` | test table, plots, pictures |

The meshes are coarse, so that the repository stays small. Our own parts differ from the CAD by up to 0.45 mm (Link), 0.35 mm (Rail) and 0.2 mm (Iris), bought parts like the motor and the bearings by up to four times as much. `mesh_tolerance_mm` in the json has the number. All shapes are our own drawings, the ones of bought parts too. Groups with the same shape share their files: `arm2` and `arm3` of Iris use the ones of `arm1`. For exact shapes take the STEP files in `mechanical/<gripper>/cad`.

## Frames

The model hangs on the robot flange: origin in the middle of the flange, +Z to the fingertips, +Y is the front (the camera side of Rail and Link). The fingers of Rail and Link move along X. The three fingers of Iris stand in a circle round Z: `arm1` in front, `arm2` rear left, `arm3` rear right.

- `flange`: the robot flange. Put it on `tool0` of the robot without any offset.
- `tcp`: between the fingertips when closed. The tips of Link move up and down while it opens, see `tip_height_m` in the csv.
- `camera` in MuJoCo, `camera_optical` in the URDF: the lens. z looks forward, x to the right and y down in the picture. When the table has no camera, this is the place of the drawn mount in `mechanical/common/camera.py`, and the json says `"camera_from_table": false`. MuJoCo draws a normal lens (68 degrees high). The real wide-angle lens bends the picture. Iris has no camera frame: its body is wider in front, and the camera mount does not fit there.

All joints are 0 when the gripper is closed. Iris counts from 3 mm, its fingers touch each other at 2.6 mm.

## MuJoCo

```
pip install mujoco numpy
python dev/simulation/robots/gripper_sim.py rail          opens the viewer
```

```python
import mujoco
from gripper_sim import load, Gripper              # dev/simulation/robots must be on the Python path
m, info = load('rail', block=dict(size_mm=(50, 24, 40), mass=0.2))
d = mujoco.MjData(m)
m.opt.gravity[:] = 0                # else the loose block falls down before the fingers arrive
g = Gripper(m, d, info)
g.set_opening(0.08)
g.move(0.0, force=60)              # close, 60 N on every pad
while g.obj == 0:
    g.step()                       # 2 = holds a part, 3 = arrived without a part
for _ in range(200):               # 0.2 s to settle
    g.step()
print(g.pad_forces(), g.opening())
g.power(False)                     # the robot cuts the 24 V
g.power(False, volts=24)           # or: only the motor driver dies. Then the brake waits, and an open hand snaps shut
```

With `load('iris', ...)` the block becomes a round part, 50 mm across and 40 mm high, and `pad_forces()` gives three numbers: front, left, right. The opening of Iris is the diameter of a round part between the fingers.

How the model works:

- One motor turns one joint, with the rotor inertia of the AK45-10 seen at the output. The torque limit is what the robot plug can feed for ever (2.43 N m). For longer than a few minutes the plastic body allows less: 1.05 N m (Rail), 1.25 N m (Link) and 1.1 N m (Iris) by our simple heat model. For long holding set that in the table with `ROBOT = dict(motor_data=dict(hold=1.05))`.
- Everything else follows. Fixed ratios (rack and pinion, parallel arms, the three toothed sectors of Iris) are `joint` equalities. A loop without a fixed ratio would be closed with a `connect`, no OLGA hand needs one now. A cam needs a curve. MuJoCo can tie two joints by a polynomial of 4th degree at most, too smooth for a cam with a parking place, so two helper joints pass the angle on (`inR_help1_joint`, `inR_help2_joint` in `link.xml`). With them the fingers are within 0.1 mm of the CAD at every motor angle. The json lists the error of every curve.
- OLGA Link parks: at 140 mm the cam runs flat and the springs cannot turn the motor. Without power it stays open there. From any other opening the springs close the hand.
- OLGA Iris has one motor for three fingers, so each finger gets less. A finger that is blocked alone gets the whole motor and all three springs, and the firmware cannot see how many fingers touch. So it always keeps the limit for one finger: 1.05 N m closed, 0.8 N m at 100 mm, 0.3 N m at 150 mm. That gives about 27 N on each finger at 50 mm. `iris.json` has this limit over the opening (`torque_limit_one_finger_mm_Nm`), the higher one for three fingers that are sure to touch (`torque_limit_mm_Nm`), and the speed limit of 60 rpm. `Gripper` keeps the limit for one finger when it closes. It does not know the speed limit.
- The closing springs work on the joint next to the body, fitted to the spring force over the opening. The json lists the largest error of that fit. When the table gives no spring, the model uses the design rule: 25 N closed, 36 N half open, 48 N open on every finger. A `notes` line in the json says so.
- Pads: boxes in Rail and Link, upright cylinders with 8.5 mm radius in Iris. Friction 0.35, spinning friction for a contact patch of about 8 mm radius, soft contact (about 0.5 mm deep at 60 N). They win over the friction of the part (`priority="1"`). A held part creeps by 0.02 to 0.04 mm per second, that comes from the solver. A part that slides raises the pad force a little, that too is only the solver.
- Contact groups are the ones of `dev/simulation/mujoco`: gripper 4, parts 2, fixed things 1. The gripper does not hit itself, only the pads touch each other. Names too: `pad_r`, `pad_l` (Iris: `pad_1`, `pad_2`, `pad_3`), `body_*`, `link_*_r`, `knuckle_*_r` (finger seat and finger), sites `flange`, `tcp`, body `grip_base`.
- `gripper_sim.pieces('rail')` returns the text parts of the model with the same keys as `gripper()` in `dev/simulation/mujoco/gripper_model.py`, for the bin picking scene.

What the model does not know:

- Losses in rack, pins and bearings. The real motor needs about 5 % more torque for the same force (`efficiency` in the json, a guess). The losses inside the motor gearbox are already taken off the 2.43 N m.
- Friction that stays when nothing moves. In MuJoCo dry friction fades away at rest. On the real gripper it can add or take a few newton: `Gripper.band(opening)`.
- Play, and bending of arms and fingers.
- Springs are drawn as rods at their closed length. They do not stretch in the picture and cannot be touched.

Good to know: a part whose side lies exactly on the edge of a pad (27 mm wide block) can make a box contact flicker by some micrometers. Make it a millimeter wider or narrower.

## URDF and ROS 2

This folder is a small ROS 2 package. Copy it into a workspace, then

```
colcon build --packages-select cobot_gripper_robots
ros2 run robot_state_publisher robot_state_publisher install/cobot_gripper_robots/share/cobot_gripper_robots/rail/rail_ros.urdf
```

The URDF was checked with MuJoCo: it loads, every mesh file is there, and at 21 openings all frames agree with the CAD table within 0.02 mm. Nobody has run `colcon` on this package yet, so the two commands above are not tried.

- The leading joint is the one that holds the right finger on the body, `arm1_joint` in Iris. It carries `"lead": true` in the json.
- Joints with a fixed ratio to it use `mimic` (in Iris all the others: two arms and the pinion), so `robot_state_publisher` or `joint_state_publisher` can move them.
- Joints without a fixed ratio cannot use `mimic`. `"mimic": false` in the json marks them. The driver node must publish them. Read the opening from the gripper and look all values up in the csv:

```python
r = np.genfromtxt('link_curves.csv', delimiter=',', names=True)
names = [n for n in r.dtype.names if n.endswith(('_joint_rad', '_joint_m'))]
def on_opening(mm):
    js = JointState()
    js.header.stamp = node.get_clock().now().to_msg()
    js.name = [n.rsplit('_', 1)[0] for n in names]
    js.position = [float(np.interp(mm, r['opening_mm'], r[n])) for n in names]
    pub.publish(js)
```

Publishing the mimic joints as well does no harm. For the opening from the motor angle swap the columns: `np.interp(angle, r['pinion_joint_rad'], r['opening_mm'])`.
