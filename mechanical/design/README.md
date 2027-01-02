# The first design

This folder holds what other scripts still need from the time before OLGA Link and OLGA Rail. It is not part of the final hands. You do not need it to build one.

| File | What it is | Who uses it |
|---|---|---|
| [DESIGN_SPEC.md](DESIGN_SPEC.md) | the first design: a stepper motor, a screw and swinging arms. Replaced by OLGA | to read |
| `params.py`, `gears.py`, `layout.py`, `check_clearance_2d.py` | sizes, teeth, layout and gaps of the first design | `mechanical/bought`, `mechanical/fusion`, the first firmware in `software/firmware`, the comparison runs in `dev/simulation/mujoco` |
| `backlash.py`, `backlash.json` | its play at the fingertip, calculated | [decisions](../../docs/decisions.md) |
| `drive_study/common.py`, `arm_study/arms.py` | shared formulas of the studies | the scripts in [docs/studies](../../docs/studies/README.md) |

The calculations of the final hands do not read this folder. Their formulas are in `mechanical/common/hand_calc.py`.
What was compared, and why: [docs/studies](../../docs/studies/README.md).
