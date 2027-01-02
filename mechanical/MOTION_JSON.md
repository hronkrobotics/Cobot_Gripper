# motion.json: the numbers of a hand that software needs

Each hand has one file: `mechanical/link/motion.json`, `mechanical/rail/motion.json` and `mechanical/iris/motion.json`. Its own `calc.py` writes it from the same functions that draw the parts:

```
python mechanical/link/calc.py --json
python mechanical/rail/calc.py --json
python mechanical/iris/calc.py --json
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
  "opens_clockwise": false,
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

This example is shortened. The real numbers are in the three files.

## Fields of all hands

| Field | Meaning |
|---|---|
| `gripper`, `name`, `source` | short name, full name, the script that wrote the file |
| `opening` | smallest and largest opening between hard pads. OLGA Iris: diameter of a round part that touches all three fingers, from 2.6 mm on, because its fingers touch each other there |
| `opening_soft` | how far the hand closes past zero when soft pads are pressed or missing, as a negative opening |
| `curve` | at least 30 rows, evenly spaced in motor angle, from `opening_soft` to fully open, without the parking place. Smooth and always rising |
| `curve_columns` | what the five numbers of a row are, see below |
| `park` | only for a hand that can stay open by itself, else `null`. `motor_deg` is where to go, `from_deg` to `to_deg` is the range that holds, `stays_without_power` is a calculated claim until somebody tests it |
| `stops` | motor angles at which the rubber stops are touched |
| `opens_clockwise` | how the turning face of the motor turns when the hand opens, as you look at it: `true` = clockwise. In this file the motor angle always grows when the hand opens. Which way the angle of a real motor counts is another question: the board learns it once, with the command `direction` |
| `opens_note` | from which side you look at the face of the motor |
| `loss` | `efficiency` of the drive and `drag_Nm`, the torque that friction eats |
| `torque_limit` | motor torque that no metal part minds, also when one finger carries everything. The firmware never goes above it |
| `wait_opening_mm` | widest opening the motor may hold against the springs all the time |
| `near_the_stops` | slow and weak close to the end stops, so that a wrong command or a lost zero only squeezes the rubber. If `torque_limit` is lower there, that one counts. The names inside differ between the hands, see below |
| `time_s` | fastest time to open and to close with an empty hand, calculated |
| `heat` | torque the closed printed body can stand: `for_ever_Nm` all the time, `short` as pairs of `[N m, seconds]`, counted from a motor that was already warm from `short_after_Nm` |
| `grip` | per finger. `max_N`: the highest grip. `long_N`: rows of `[opening mm, N]`, the force one finger may hold for hours. It is the smaller one of what the motor can hold without getting too hot and what the plastic takes for a long time, `long_why` says which. It may be less than the springs alone press with, because the motor then holds them back. The firmware only warns above it, it never lets go by itself |
| `play_mm`, `play_note` | free play of one fingertip when the springs do not press, both ways added |
| `stiffness_N_mm`, `stiffness_note` | rows of `[opening mm, N/mm]`: how stiff one fingertip is against a motor that holds, printed finger included |
| `moving_mass_g` | `each_finger_side`: finger, pad and everything that moves with it. `in_output_inertia: true` says that `output_inertia_kgm2` already has it |
| `motor_inertia_note`, `output_inertia_kgm2` | inertia of the motor, seen at its output |
| `tip_height_closed` | fingertip above the face of the robot flange, hand closed |
| `measured` | `false` until numbers from a real hand are in the file |
| `..._why`, `..._note` | the reason for the number beside it, for people |

The five columns of `curve`:

| Column | Meaning |
|---|---|
| `motor_deg` | motor angle |
| `opening_mm` | distance between hard pads |
| `opening_mm_per_rad` | how fast the opening grows: 2 x movement of one finger per radian of the motor, also for three fingers |
| `spring_N` | force of the closing springs at the pad |
| `tip_drop_mm` | how much lower than closed the fingertip is. The arms of OLGA Link swing, so the tip moves toward the robot or away from it (negative = higher). Always 0 for OLGA Rail and OLGA Iris |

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
| `give_side_50N_mm`, `give_side_note` | how far a fingertip moves with 50 N from the side, hand open |

`near_the_stops`: `mm` (the last millimeters before both ends), then `rpm`, `Nm` and `homing_rpm`.

## Only OLGA Iris

| Field | Meaning |
|---|---|
| `fingers` | 3. A file without this field has 2. Motor torque = force of one finger x `opening_mm_per_rad` / 1000 x fingers / 2 |
| `torque_limit` | limit with all three fingers on the part, never more. With this torque a finger that touches alone bends its printed arm for good |
| `torque_limit_one_printed_finger` | limit as long as only one finger may be touching. The firmware cannot see that, so it always stays below it. Do the same in your own program |
| `torque_limit_opening` | limit while the motor opens the hand |
| `speed_limit` | `motor_rpm`, `motor_erpm` and `phase_current_A` are set in the motor itself, `plan_rpm` is the fastest speed a program should plan |
| `wait_above_part_mm` | open only so much wider than the part, because of the printed arms |
| `power_loss` | how fast the springs shut the open hand when something fails, in s and mm/s, and the stress in the teeth and in the arms in MPa |
| `finger_with_pad_N_mm` | how stiff one fingertip is in a grip, in N/mm: arm, bearings, printed body and soft sleeve together. 50 N/mm means that it gives way by 1 mm when it grips with 50 N. From the strength calculation, not measured |

`near_the_stops` has `max_Nm_open` as well, the limit near the open end.

## Fields that need the full CAD model

`mass_g` and `centre_of_mass` (x, y, z in mm from the middle of the robot flange) are written when `calc.py` can load the whole assembly with its table. If they are missing, programs use the CAD files.

## Who reads what

| Program | Fields |
|---|---|
| `software/firmware_ak/tools/make_grippers.py` | curve, fingers, `opens_clockwise`, park, stops, torque limits, near the stops, speed limit, heat, loss, grip for hours, stiffness of a finger |
| `software/registers/gen.py` | curve |
| `software/host/make_geometry.py` | curve, park, loss, tip height, grip for hours, `wait_above_part_mm` |
| `dev/simulation/mujoco/from_cad.py` | curve, fingers, park, loss, torque limits, tip height, mass |
| `dev/tests/expected_calc.py` | the numbers a test compares with |

More fields are welcome. Keep the names of the fields above, because these programs look for them.
