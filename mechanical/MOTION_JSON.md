# motion.json: the numbers of a hand that software needs

Each hand has one file, `mechanical/link/motion.json` and `mechanical/rail/motion.json`. Its own `calc.py` writes it from the same functions that draw the parts:

```
python mechanical/link/calc.py --json
python mechanical/rail/calc.py --json
```

Firmware tables, robot programs, simulation, tests and the website read it. Nobody types these numbers by hand, so never edit the file. After a change run `calc.py --json`, then `python software/update_from_cad.py`.

Everything is calculated, nothing was measured (`"measured": false` says so).

**Units:** mm, N, N m, degrees, seconds, g. rpm is at the output of the motor.
**Force and spring** are per finger.
**Motor angle 0** = closed on hard pads without force. The angle grows when the hand opens.
**Lists of pairs** such as `[[0.0, 1.95], [20.0, 2.06]]` mean `[opening in mm, value]`. Programs draw straight lines between them.

```json
{
  "gripper": "link",
  "name": "OLGA Link",
  "source": "mechanical/link/calc.py",
  "opening": [0.0, 140.0],
  "opening_soft": -2.5,
  "curve": [[-4.88, -2.5, 29.286, 28.37, 0.28], [0.25, 0.129, 29.468, 28.66, -0.01]],
  "curve_columns": ["motor_deg", "opening_mm", "opening_mm_per_rad", "spring_N", "tip_drop_mm"],
  "park": {"motor_deg": 264.8, "opening_mm": 140.0, "stays_without_power": true, "from_deg": 261.8, "to_deg": 266.8},
  "stops": {"closed_deg": -5.3, "open_deg": 267.6},
  "opens_with_positive_motor": true,
  "loss": {"efficiency": 0.93, "drag_Nm": 0.1},
  "torque_limit": [[0.0, 1.95], [140.0, 0.3]],
  "torque_limit_why": "closing: protects the metal parts",
  "wait_opening_mm": 60.0,
  "near_the_stops": {"max_rpm": 30.0, "homing_rpm": 10.0},
  "heat": {"for_ever_Nm": 1.25, "short_after_Nm": 1.0, "short": [[2.43, 275.0]], "why": "motor skin 60 C at 25 C room"},
  "moving_mass_g": {"each_finger_side": 120.0},
  "output_inertia_kgm2": 0.001644,
  "tip_height_closed": 230.8,
  "measured": false
}
```

This example is shortened. The real numbers are in the two files.

## Fields of both hands

| Field | Meaning |
|---|---|
| `gripper`, `name`, `source` | short name, full name, the script that wrote the file |
| `opening` | smallest and largest opening between hard pads |
| `opening_soft` | how far the hand closes past zero when soft pads are pressed or missing, as a negative opening |
| `curve` | at least 30 rows, evenly spaced in motor angle, from `opening_soft` to 140 mm, without the parking place. Smooth and always rising |
| `curve_columns` | what the five numbers of a row are, see below |
| `park` | only for a hand that can stay open by itself, else `null`. `motor_deg` is where to go, `from_deg` to `to_deg` is the range that holds, `stays_without_power` is a calculated claim until somebody tests it |
| `stops` | motor angles at which the rubber stops are touched |
| `opens_with_positive_motor` | direction of the motor |
| `loss` | `efficiency` of the drive and `drag_Nm`, the torque that friction eats |
| `torque_limit` | motor torque that no metal part minds, also when one finger carries everything. The firmware never goes above it |
| `wait_opening_mm` | widest opening the motor may hold against the springs all the time |
| `near_the_stops` | slow and weak close to the end stops, so that a wrong command or a lost zero only squeezes the rubber. If `torque_limit` is lower there, that one counts. The names inside differ between the hands, see below |
| `heat` | torque the closed printed body can stand: `for_ever_Nm` all the time, `short` as pairs of `[N m, seconds]`, counted from a motor that was already warm from `short_after_Nm` |
| `grip` | per finger. `max_N`: the highest grip. `long_N`: rows of `[opening mm, N]`, the force one finger may hold for hours. It is the smallest of what the motor can hold without getting too hot and what the plastic takes for a long time, `long_why` says which. The firmware only warns above it, it never lets go by itself |
| `play_mm`, `play_note` | free play of one fingertip when the springs do not press, both ways added |
| `stiffness_N_mm`, `stiffness_note` | rows of `[opening mm, N/mm]`: how stiff one fingertip is against a motor that holds, printed finger included |
| `moving_mass_g` | `each_finger_side`: finger, pad and everything that moves with it |
| `motor_inertia_note`, `output_inertia_kgm2` | inertia of the motor, seen at its output |
| `tip_height_closed` | fingertip above the face of the robot flange, hand closed |
| `measured` | `false` until numbers from a real hand are in the file |
| `..._why`, `..._note` | the reason for the number beside it, for people |

The five columns of `curve`:

| Column | Meaning |
|---|---|
| `motor_deg` | motor angle |
| `opening_mm` | distance between hard pads |
| `opening_mm_per_rad` | how fast the opening grows, both fingers together: 2 x movement of one finger per radian of the motor |
| `spring_N` | force of the closing springs at the pad |
| `tip_drop_mm` | how much lower than closed the fingertip is. The arms of OLGA Link swing, so the tip moves toward the robot or away from it (negative = higher). Always 0 for OLGA Rail |

## Only OLGA Link

| Field | Meaning |
|---|---|
| `torque_limit_opening` | limit while the motor opens the hand. A hand without this field uses `torque_limit` in both directions |
| `torque_100N_on_one_finger` | not a limit of the firmware. While only one finger touches, this torque puts 100 N on its tip, springs included. A robot program should stay below it until the part stands free between both fingers |
| `grip.motor_grips_up_to_mm` | wider open than this only the springs grip |

`near_the_stops`: `before_closed_mm` (opening) and `before_groove_end_deg` (motor angle) say where it starts, then `max_rpm`, `max_Nm`, `max_Nm_open_end` and `homing_rpm`.

## Only OLGA Rail

| Field | Meaning |
|---|---|
| `torque_limit_one_printed_finger` | limit while only one finger touches and the finger is printed. Metal parts take more, see `torque_limit` |
| `opens_note` | how to check the direction of the motor |
| `give_side_50N_mm`, `give_side_note` | how far a fingertip moves with 50 N from the side, hand open |

`near_the_stops`: `mm` (the last millimeters before both ends), then `rpm`, `Nm` and `homing_rpm`.

## Fields that need the full CAD model

`mass_g` and `centre_of_mass` (x, y, z in mm from the middle of the robot flange) are written when `calc.py` can load the whole assembly with its table. If they are missing, programs use the CAD files.

## Who reads what

| Program | Fields |
|---|---|
| `software/firmware_ak/tools/make_grippers.py` | curve, park, stops, torque limits, heat, loss |
| `software/registers/gen.py` | curve |
| `software/host/make_geometry.py` | curve, park, loss, tip height |
| `dev/simulation/mujoco/from_cad.py` | curve, park, loss, torque limits, tip height, mass |
| `mechanical/cadkit/export_3dbuilds.py` | curve, loss, torque limit, grip |
| `dev/tests/expected_calc.py` | the numbers a test compares with |

More fields are welcome. Keep the names of the fields above, because these programs look for them.
