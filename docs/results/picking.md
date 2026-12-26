<!-- written by python tools/results.py, do not edit by hand -->
# Picking parts

> **Status: designed, not built, not tested.** Everything here is calculated or simulated. Nothing was measured on a real hand.

[All results](README.md) · [Simulation](../../simulation/README.md) · [Test plan](../../tests/README.md)

Can the hand take parts out of a container? A simulated robot arm (CR3) with the hand picks mixed parts from one container and puts them into another one. Every run has a number, the seed. It decides how the parts fall. The final run uses seeds that nobody looked at while we changed the hand and the robot program.

**Final run still to do.** So there is no number on this page yet. This is what will run:

| | |
|---|---|
| Hands | OLGA Link and OLGA Rail, the same seeds for both |
| Runs | 40 for each hand and each container, seeds 420 to 459 |
| Parts | 12 mixed parts, from 20 g to 700 g: cubes, bars, tubes, a bottle, a carton. In the largest box all of them twice, so 24 |
| Containers | low bin, 55 mm high; deep bin, 120 mm high; box 300 x 200 x 120 mm; box 400 x 300 x 120 mm |
| Fingers | hard fingers of 62 mm everywhere. The ones of 80 mm in the largest box and in the deep bin |
| New | the hand may lean by up to 35° when it cannot reach a part straight from above |
| Small parts | OLGA Rail also picks 12 small parts from a flat tray |
| Settings | friction of the pads: 0.4 on metal, 0.3 on plastic, 0.2 on cardboard. Grip 50, 40 and 30 N. The arm moves at half of its top speed at most |

| Question | State |
|---|---|
| [How many parts do the hands take out of a container?](#how-many-parts-do-the-hands-take-out-of-a-container) | still to do |
| [How many parts come out of the low bin?](#how-many-parts-come-out-of-the-low-bin) | older parts |
| [How many parts come out of the deep bin?](#how-many-parts-come-out-of-the-deep-bin) | older parts |
| [How many parts come out of the small box?](#how-many-parts-come-out-of-the-small-box) | still to do |
| [How many parts come out of the large box?](#how-many-parts-come-out-of-the-large-box) | still to do |
| [Why do parts stay behind?](#why-do-parts-stay-behind) | still to do |
| [How many grips fail, and why?](#how-many-grips-fail-and-why) | still to do |
| [How long does one pick take?](#how-long-does-one-pick-take) | still to do |
| [Does the hand overload the robot flange?](#does-the-hand-overload-the-robot-flange) | still to do |
| [How well does OLGA Rail pick small parts from a tray?](#how-well-does-olga-rail-pick-small-parts-from-a-tray) | older parts |
| [Do longer fingers pick more?](#do-longer-fingers-pick-more) | still to do |
| [Does the simulated hand behave like the calculated one?](#does-the-simulated-hand-behave-like-the-calculated-one) | older parts |
| [Would other finger shapes pick more?](#would-other-finger-shapes-pick-more) | older parts |

<!-- made from bins.link=none:still_to_do bins.rail=none:still_to_do -->
## How many parts do the hands take out of a container?

State: **still to do.**

What we try: 12 mixed parts in four containers: low bin, 55 mm high; deep bin, 120 mm high; box 300 x 200 x 120 mm; box 400 x 300 x 120 mm. In the largest one the 12 parts lie twice.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`. Older run: in [link/shallow](../../simulation/mujoco/results/link/shallow), [link/deep](../../simulation/mujoco/results/link/deep), [rail/shallow](../../simulation/mujoco/results/rail/shallow), [rail/deep](../../simulation/mujoco/results/rail/deep)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from bin_shallow.link=4cb6ef008dee:older_parts bin_shallow.rail=8e36991ac8da:older_parts -->
## How many parts come out of the low bin?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: 12 mixed parts, thrown into the container. Low bin, 55 mm high.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`. Older run: [link/shallow/summary.json](../../simulation/mujoco/results/link/shallow/summary.json), [link/shallow/by_part.csv](../../simulation/mujoco/results/link/shallow/by_part.csv), [link/shallow/inputs.json](../../simulation/mujoco/results/link/shallow/inputs.json), [rail/shallow/summary.json](../../simulation/mujoco/results/rail/shallow/summary.json), [rail/shallow/by_part.csv](../../simulation/mujoco/results/rail/shallow/by_part.csv), [rail/shallow/inputs.json](../../simulation/mujoco/results/rail/shallow/inputs.json)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from bin_deep.link=d416847b527b:older_parts bin_deep.rail=3fcb9f99cee2:older_parts -->
## How many parts come out of the deep bin?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: 12 mixed parts, thrown into the container. Deep bin, 120 mm high.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`. Older run: [link/deep/summary.json](../../simulation/mujoco/results/link/deep/summary.json), [link/deep/by_part.csv](../../simulation/mujoco/results/link/deep/by_part.csv), [link/deep/inputs.json](../../simulation/mujoco/results/link/deep/inputs.json), [rail/deep/summary.json](../../simulation/mujoco/results/rail/deep/summary.json), [rail/deep/by_part.csv](../../simulation/mujoco/results/rail/deep/by_part.csv), [rail/deep/inputs.json](../../simulation/mujoco/results/rail/deep/inputs.json)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from bin_box300.link=none:still_to_do bin_box300.rail=none:still_to_do -->
## How many parts come out of the small box?

State: **still to do.**

What will be tried: 12 mixed parts, thrown into the container. Box 300 x 200 x 120 mm. The final run is not complete: 0 of 2 folders are there.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from bin_box400.link=none:still_to_do bin_box400.rail=none:still_to_do -->
## How many parts come out of the large box?

State: **still to do.**

What will be tried: 24 mixed parts, thrown into the container. Box 400 x 300 x 120 mm. The final run is not complete: 0 of 2 folders are there.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from left_over.link=none:still_to_do left_over.rail=none:still_to_do -->
## Why do parts stay behind?

State: **still to do.**

What we try: every part that was not moved by its own grip. For parts that were left we took away the walls, then the other parts, and asked the program again if a grip fits.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`. Older run: in [link/shallow](../../simulation/mujoco/results/link/shallow), [link/deep](../../simulation/mujoco/results/link/deep), [rail/shallow](../../simulation/mujoco/results/rail/shallow), [rail/deep](../../simulation/mujoco/results/rail/deep)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from grips.link=none:still_to_do grips.rail=none:still_to_do -->
## How many grips fail, and why?

State: **still to do.**

What we try: every try to grip a part, good and bad.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`. Older run: [link/shallow/summary.json](../../simulation/mujoco/results/link/shallow/summary.json), [link/shallow/inputs.json](../../simulation/mujoco/results/link/shallow/inputs.json), [link/deep/summary.json](../../simulation/mujoco/results/link/deep/summary.json), [link/deep/inputs.json](../../simulation/mujoco/results/link/deep/inputs.json), [rail/shallow/summary.json](../../simulation/mujoco/results/rail/shallow/summary.json), [rail/shallow/inputs.json](../../simulation/mujoco/results/rail/shallow/inputs.json), [rail/deep/summary.json](../../simulation/mujoco/results/rail/deep/summary.json), [rail/deep/inputs.json](../../simulation/mujoco/results/rail/deep/inputs.json)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from pick_time.link=none:still_to_do pick_time.rail=none:still_to_do -->
## How long does one pick take?

State: **still to do.**

What we try: time from the plan to the release, only picks that worked.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`. Older run: [link/shallow/summary.json](../../simulation/mujoco/results/link/shallow/summary.json), [link/shallow/inputs.json](../../simulation/mujoco/results/link/shallow/inputs.json), [link/deep/summary.json](../../simulation/mujoco/results/link/deep/summary.json), [link/deep/inputs.json](../../simulation/mujoco/results/link/deep/inputs.json), [rail/shallow/summary.json](../../simulation/mujoco/results/rail/shallow/summary.json), [rail/shallow/inputs.json](../../simulation/mujoco/results/rail/shallow/inputs.json), [rail/deep/summary.json](../../simulation/mujoco/results/rail/deep/summary.json), [rail/deep/inputs.json](../../simulation/mujoco/results/rail/deep/inputs.json)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from flange_load.link=none:still_to_do flange_load.rail=none:still_to_do -->
## Does the hand overload the robot flange?

State: **still to do.**

What we try: bending moment at the robot flange: held still with the heaviest part, and the highest value in every pick.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`. Older run: in [link/shallow](../../simulation/mujoco/results/link/shallow), [link/deep](../../simulation/mujoco/results/link/deep), [rail/shallow](../../simulation/mujoco/results/rail/shallow), [rail/deep](../../simulation/mujoco/results/rail/deep)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from tray=ded5db536463:older_parts -->
## How well does OLGA Rail pick small parts from a tray?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: 12 small parts that lie apart from each other on a flat tray.

Command: `python simulation/mujoco/run_all.py --gripper rail`. Older run: [summary.json](../../simulation/mujoco/results/rail/tray/summary.json), [inputs.json](../../simulation/mujoco/results/rail/tray/inputs.json), [runs.csv](../../simulation/mujoco/results/rail/tray/runs.csv), [by_part.csv](../../simulation/mujoco/results/rail/tray/by_part.csv)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from long_fingers.link=none:still_to_do long_fingers.rail=none:still_to_do -->
## Do longer fingers pick more?

State: **still to do.**

What we try: hard fingers of 80 mm against hard fingers of 62 mm, on the same seeds.

Command: `python simulation/mujoco/run_all.py --gripper link`<br>`python simulation/mujoco/run_all.py --gripper rail`. Older run: [link/deep/summary.json](../../simulation/mujoco/results/link/deep/summary.json), [link/deep/inputs.json](../../simulation/mujoco/results/link/deep/inputs.json), [link/deep/runs.csv](../../simulation/mujoco/results/link/deep/runs.csv), [rail/deep/summary.json](../../simulation/mujoco/results/rail/deep/summary.json), [rail/deep/inputs.json](../../simulation/mujoco/results/rail/deep/inputs.json), [rail/deep/runs.csv](../../simulation/mujoco/results/rail/deep/runs.csv)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from hand_model_checks.link=07a4ffc5ed7c:older_parts hand_model_checks.rail=beed6013fba5:older_parts -->
## Does the simulated hand behave like the calculated one?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: stroke, force, tilt and springs of the simulated hand, compared with the calculation in motion.json.

Command: `python simulation/mujoco/olga_checks.py link`<br>`python simulation/mujoco/olga_checks.py rail`. Older run: [results/link/checks.json](../../simulation/mujoco/results/link/checks.json), [results/rail/checks.json](../../simulation/mujoco/results/rail/checks.json)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- made from other_fingers.link=6865583d0b91:older_parts other_fingers.rail=34597498d475:older_parts -->
## Would other finger shapes pick more?

State: **made with older parts, final run still to do.**

This page shows no number from the older run.

What we try: two older shapes of the hard finger on the same seeds as the finger of that time.

Command: `python simulation/mujoco/what_if.py --gripper link --fingers fingers_v2`<br>`python simulation/mujoco/what_if.py --gripper rail --fingers fingers_v2`. Older run: [results/link/what_if_fingers_v1_shallow.json](../../simulation/mujoco/results/link/what_if_fingers_v1_shallow.json), [results/link/what_if_fingers_v2_shallow.json](../../simulation/mujoco/results/link/what_if_fingers_v2_shallow.json), [results/rail/what_if_fingers_v1_shallow.json](../../simulation/mujoco/results/rail/what_if_fingers_v1_shallow.json), [results/rail/what_if_fingers_v2_shallow.json](../../simulation/mujoco/results/rail/what_if_fingers_v2_shallow.json)

More: [the simulation, its rules and its limits](../../simulation/mujoco/README.md).

<!-- text ee91236bf5a2 -->
