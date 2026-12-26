# Robot models of the grippers

MuJoCo and URDF models of the rail gripper and the link gripper, made from the same tables as the CAD (`mechanical/<gripper>/table.py`).

The grippers are designed, not built. Every number here is calculated or simulated until somebody has measured it.

Design: Haroon Khalid, HRONK Robotics

## Make them again after a CAD change

```
python mechanical/cadkit/export_robot.py rail
python mechanical/cadkit/export_robot.py link
```

The `link` folder appears once `mechanical/link/table.py` exists. One command writes the models and runs the tests. `notest` at the end leaves the tests out. Before that you can look at the joints alone:

```
python mechanical/cadkit/joints.py rail
```

| File in `rail/` or `link/` | For |
| --- | --- |
| `rail.xml` | MuJoCo |
| `rail_ros.urdf` | ROS 2, paths like `package://cobot_gripper_robots/rail/meshes/...` |
| `rail.urdf` | other programs, paths next to the file |
| `rail.json` | masses, forces, limits, names of joints and bodies |
| `rail_curves.csv` | every joint, the spring force and the tip height for every opening from 0 to 140 mm |
| `meshes/` | STL in mm. `v_*` to look at, `c_*` convex pieces for contact |
| `../results/rail_*` | test table, plots, pictures |

## Frames

The model hangs on the robot flange: origin in the middle of the flange, +Z to the fingertips, X opens the fingers, +Y is the camera side.

- `flange`: the robot flange. Put it on `tool0` of the robot without any offset.
- `tcp`: between the fingertips when closed. The tips of the link gripper move up and down while it opens, see `tip_height_m` in the csv.
- `camera` in MuJoCo, `camera_optical` in the URDF: the lens. z looks forward, x to the right and y down in the picture. When the table has no camera, this is the place of the drawn mount in `mechanical/common/camera.py`, and the json says `"camera_from_table": false`. MuJoCo draws a normal lens (68 degrees high). The real wide-angle lens bends the picture.

All joints are 0 when the gripper is closed.

## MuJoCo

```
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
```

How the model works:

- One motor turns one joint, with the rotor inertia of the AK45-10 seen at the output. The torque limit is what the robot plug can feed for ever (2.43 N m). For longer than a few minutes the plastic body allows less: 1.05 N m (Rail) and 1.25 N m (Link) by our simple heat model. For long holding set that in the table with `ROBOT = dict(motor_data=dict(hold=1.05))`.
- Everything else follows. Fixed ratios (rack and pinion, parallel arms) are `joint` equalities. A loop without a fixed ratio would be closed with a `connect`, neither OLGA hand needs one now. A cam needs a curve. MuJoCo can tie two joints by a polynomial of 4th degree at most, too smooth for a cam with a parking place, so two helper joints pass the angle on (`inR_help1_joint`, `inR_help2_joint` in `link.xml`). With them the fingers are within 0.1 mm of the CAD at every motor angle. The json lists the error of every curve.
- OLGA Link parks: at 140 mm the cam runs flat and the springs cannot turn the motor. Without power it stays open there. From any other opening the springs close the hand.
- The closing springs work on the joint next to the body, fitted to the spring force over the opening. The json lists the largest error of that fit. When the table gives no spring, the model uses the design rule: 25 N closed, 36 N half open, 48 N open on every finger. A `notes` line in the json says so.
- Pads: friction 0.35, spinning friction for a contact patch of about 8 mm radius, soft contact (about 0.5 mm deep at 60 N). They win over the friction of the part (`priority="1"`). A held part creeps by 0.02 to 0.04 mm per second, that comes from the solver. A part that slides raises the pad force a little, that too is only the solver.
- Contact groups are the ones of `dev/simulation/mujoco`: gripper 4, parts 2, fixed things 1. The gripper does not hit itself, only the two pads touch each other. Names too: `pad_r`, `pad_l`, `body_*`, `link_*_r`, `knuckle_*_r` (finger seat and finger), sites `flange`, `tcp`, body `grip_base`.
- `gripper_sim.pieces('rail')` returns the text parts of the model with the same keys as `gripper()` in `dev/simulation/mujoco/gripper_model.py`, for the bin picking scene.

What the model does not know:

- Losses in rack, pins and bearings. The real motor needs about 5 % more torque for the same force (`efficiency` in the json, a guess). The losses inside the motor gearbox are already taken off the 2.43 N m.
- Friction that stays when nothing moves. In MuJoCo dry friction fades away at rest. On the real gripper it can add or take a few newton: `Gripper.band(opening)`.
- Play, and bending of arms and fingers.
- Springs are drawn as rods at their closed length. They do not stretch in the picture and cannot be touched.

Good to know: a part whose side lies exactly on the edge of a pad (27 mm wide block) can make a box contact flicker by some micrometres. Make it a millimeter wider or narrower.

## URDF and ROS 2

This folder is a small ROS 2 package. Copy it into a workspace, then

```
colcon build --packages-select cobot_gripper_robots
ros2 run robot_state_publisher robot_state_publisher install/cobot_gripper_robots/share/cobot_gripper_robots/rail/rail_ros.urdf
```

The package was not built in ROS yet. The URDF was checked by loading it in MuJoCo and comparing all frames with the CAD table.

- The leading joint is the one that holds the right finger on the body. It carries `"lead": true` in the json.
- Joints with a fixed ratio to it use `mimic`, so `robot_state_publisher` or `joint_state_publisher` can move them.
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
