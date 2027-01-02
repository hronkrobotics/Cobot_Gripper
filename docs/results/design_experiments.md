<!-- written by python dev/tools/results.py, do not edit by hand -->
# Design experiments

> **Status: CAD and design complete, initial prototyping underway.** Everything here is calculated or simulated. Measurements on a real hand come next.

[All results](README.md) · [Simulation](../../dev/simulation/README.md) · [Test plan](../../dev/tests/README.md)

Which size matters? We changed the sizes of a hand in the computer, many at the same time and in a clever plan, and calculated the hand again each time. So we know which size decides what, and where the best place is.

The first experiments of OLGA Link led to stronger arms. A record that says "older parts" was calculated before such a change. It explains the decision, it does not describe the hand of today.

Before you run an experiment again, delete its folder `data`. A finished row is not calculated twice.

| Question | State |
|---|---|
| [Which size decides what on OLGA Link?](#which-size-decides-what-on-olga-link) | older parts |
| [Did we choose the best spring and cam for OLGA Link?](#did-we-choose-the-best-spring-and-cam-for-olga-link) | older parts |
| [How thick must the arms of OLGA Link be?](#how-thick-must-the-arms-of-olga-link-be) | older parts |
| [What makes the shells of OLGA Link strong enough?](#what-makes-the-shells-of-olga-link-strong-enough) | older parts |
| [Which size decides what on OLGA Rail?](#which-size-decides-what-on-olga-rail) | final |
| [What makes OLGA Rail stiffer and stronger?](#what-makes-olga-rail-stiffer-and-stronger) | final |
| [Did we choose the best gear and springs for OLGA Rail?](#did-we-choose-the-best-gear-and-springs-for-olga-rail) | final |
| [How hard does OLGA Rail hit its closed stop?](#how-hard-does-olga-rail-hit-its-closed-stop) | final |

<!-- made from link_sizes=e00d15b68674:older_parts -->
## Which size decides what on OLGA Link?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

**For a builder:** Change the right size. This decides:

- **Grip for hours:** the slope of the cam
- **Grip without power:** the spring
- **Stress in the arms:** the arm width and the arm walls
- **Give from the side:** the finger length

With 100 N near the fingertips the arms saw 20.8 MPa, and our limit is 16 MPa. That is too much, so the arms were made stronger after this. A stiffer spring also loads its seat in the arm all the time: 14.3 MPa, with a limit of 10 MPa for such a load.

In 14 of the 16 runs the wall between the two cam grooves gets thinner than 1.25 mm. Such a cam cannot be made. These runs only show the direction.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/link_sizes_dark.svg">
  <img src="img/link_sizes_light.svg" width="520" alt="Each size has its own job. Grip for hours: the slope of the cam decides. Grip without power: the spring decides. Stress in the arms: the arm width and the arm walls matter most. Give from the side: the finger length decides. Hardly any effect: the lever plate.">
</picture>
</p>

**How far to trust it:** Good for comparing, weaker for exact values. Each effect is a straight line between a low and a high value, so do not use it far outside of them. Two sizes together can do more or less than their sum: for the stress in the arms the largest such extra is 6 % of the largest single effect. Wear, hits and bad prints are not in it.

<details><summary>What we changed</summary>

| Size | Low | As designed | High | Unit |
|---|---:|---:|---:|---|
| Roller lever, length | 24.85 | 26.85 | 28.85 | mm |
| Lever Plate, thickness | 3 | 4 | 5 | mm |
| Arms, side wall thickness | 3.4 | 4.2 | 5 | mm |
| Arms, width of the side walls | 15.1 | 16 | 16.9 | mm |
| Spring rate | 2.522 | 2.802 | 3.082 | N/mm |
| Cam slope (grip at 1.5 N m) | 68.4 | 76 | 83.6 | N |
| Finger length | 62 | 62 | 80 | mm |

</details>

<details><summary>All effects, in units</summary>

| Answer | As designed | Longer roller lever, 10 % | Thicker lever plate, 10 % | Thicker arm walls, 10 % | Wider arms, 10 % | Stiffer spring, 10 % | Flatter cam, 10 % | Longer finger, 10 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Grip for hours, N | 68.1 | 0 | 0 | 0 | 0 | +0.5 | +6.3 | 0 |
| Grip without power, N | 25.3 | 0 | 0 | 0 | 0 | +3.1 | −0.5 | 0 |
| Stress in the arms, 100 N near the fingertip, MPa | 20.8 | −0.3 | +0.1 | −1.6 | −2.7 | +0.1 | 0 | +0.7 |
| Give, 50 N from the side, mm | 1.60 | +0.01 | −0.01 | −0.01 | −0.01 | 0 | 0 | +0.16 |
| Short grip, N | 90 | +7 | 0 | 0 | +1 | +2 | +1 | 0 |
| Widest opening to wait for ever, mm | 58 | 0 | 0 | 0 | 0 | −25 | +25 | 0 |
| Stress under the spring, all the time, MPa | 14.3 | −0.1 | 0 | −0.1 | −0.8 | +1.4 | 0 | 0 |
| Stress in the shells, 100 N on one finger, MPa | 19.0 | −3.9 | 0 | 0 | 0 | −0.3 | 0 | +0.1 |
| Give, 50 N of grip, mm | 1.68 | −0.19 | −0.05 | −0.02 | −0.03 | −0.01 | +0.01 | +0.06 |
| Wall between the cam grooves, mm | 1.63 | +0.93 | 0 | 0 | +0.15 | −0.48 | −0.72 | 0 |
| Mass, g | 1268 | +3 | +2 | +2 | +6 | +3 | 0 | +10 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 7 sizes, each at a low and a high value: roller lever, lever plate, arm walls, arm width, spring, slope of the cam, finger length |
| **Settings** | Only a few of all combinations, chosen so that the effect of one size is never mixed with another size or with a pair of sizes (a plan of the type 2^(7-3), resolution IV) |
| **Number of runs** | 16 planned runs and the hand as designed. All combinations would be 128 |
| **State** | Made with older parts. The result is older than the last change of: parts of OLGA Link. |
| **Result of** | 2026-12-25 |
| **Program** | [experiments.py](../../dev/simulation/experiments/link/experiments.py) |
| **Raw data** | [effects.csv](../../dev/simulation/experiments/link/data/effects.csv), [all_runs.csv](../../dev/simulation/experiments/link/data/all_runs.csv) |
| **Make it again** | `python dev/simulation/experiments/link/experiments.py strength`<br>`python dev/simulation/experiments/link/experiments.py drive`<br>`python dev/simulation/experiments/link/experiments.py report` |

</details>

More: [the whole study](../../dev/simulation/experiments/link/README.md).

<!-- made from link_spring_and_cam=d51132f33130:older_parts -->
## Did we choose the best spring and cam for OLGA Link?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

**For a builder:** Keep the cam and the spring: of all cams that can be made, none holds more than the 68 N for hours of the chosen one. A flatter cam would grip more, but then the wall between its two grooves gets thinner than 1.25 mm.

You already have the cam? Another spring works too. A spring that is 30 % softer still holds 59 N for hours, but only 17 instead of 25 N without power. In return the motor needs less torque to keep the hand open: 1.07 instead of 1.53 N m.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/link_spring_and_cam_dark.svg">
  <img src="img/link_spring_and_cam_light.svg" width="520" alt="No other cam that can be made grips more. The chosen spring and cam hold 68 N for hours. 8 of 35 cams can be made.">
</picture>
</p>

**How far to trust it:** The walls of the cam come from its exact shape. How much the motor can hold for hours comes from a simple heat model, so take the newtons as a guide and the comparison as the result.

<details><summary>All combinations</summary>

| Spring, N/mm | Cam slope, N | Grip for hours, N | Short grip, N | Without power, N | Wall between the grooves, mm | Tightest bend of the groove, mm | Can be made |
|---:|---:|---:|---:|---:|---:|---:|---|
| 2.24 | 64 | 57.1 | 82 | 20.0 | 4.16 | 6.21 | no |
| 2.24 | 68 | 60.5 | 83 | 19.7 | 3.26 | 6.26 | no |
| 2.24 | 72 | 63.8 | 83 | 19.4 | 1.96 | 6.50 | no |
| 2.24 | 76 | 67.2 | 84 | 19.1 | 0.59 | 7.20 | no |
| 2.24 | 80 | 70.5 | 85 | 18.8 | -0.53 | 8.48 | no |
| 2.24 | 84 | 73.8 | 86 | 18.5 | -1.47 | 9.69 | no |
| 2.24 | 88 | 77.2 | 87 | 18.2 | -2.27 | 9.98 | no |
| 2.52 | 64 | 57.6 | 85 | 23.0 | 3.43 | 7.72 | yes |
| 2.52 | 68 | 61.0 | 87 | 22.7 | 3.11 | 7.72 | yes |
| 2.52 | 72 | 64.3 | 87 | 22.4 | 2.57 | 7.73 | yes |
| 2.52 | 76 | 67.6 | 87 | 22.2 | 1.72 | 7.78 | yes |
| 2.52 | 80 | 71.0 | 87 | 21.9 | 0.38 | 8.01 | no |
| 2.52 | 84 | 74.3 | 88 | 21.6 | -0.71 | 8.70 | no |
| 2.52 | 88 | 77.6 | 89 | 21.3 | -1.63 | 9.65 | no |
| 2.802 | 64 | 58.1 | 85 | 26.1 | 1.97 | 9.67 | yes |
| 2.802 | 68 | 61.4 | 89 | 25.8 | 1.95 | 9.67 | yes |
| 2.802 | 72 | 64.8 | 90 | 25.5 | 1.87 | 9.67 | yes |
| 2.802 | 76 | 68.1 | 90 | 25.3 | 1.63 | 9.67 | yes, chosen |
| 2.802 | 80 | 71.4 | 91 | 25.0 | 1.24 | 9.68 | no |
| 2.802 | 84 | 74.8 | 91 | 24.7 | 0.18 | 9.74 | no |
| 2.802 | 88 | 78.1 | 91 | 24.4 | -0.89 | 9.96 | no |
| 3.08 | 64 | 58.9 | 85 | 29.1 | 0.66 | 10.80 | no |
| 3.08 | 68 | 62.0 | 90 | 28.9 | 0.65 | 10.80 | no |
| 3.08 | 72 | 65.3 | 91 | 28.6 | 0.65 | 10.80 | no |
| 3.08 | 76 | 68.6 | 91 | 28.3 | 0.64 | 10.80 | no |
| 3.08 | 80 | 71.9 | 92 | 28.0 | 0.57 | 10.80 | no |
| 3.08 | 84 | 75.2 | 92 | 27.7 | 0.40 | 10.80 | no |
| 3.08 | 88 | 78.6 | 93 | 27.4 | -0.04 | 10.78 | no |
| 3.36 | 64 | 61.1 | 86 | 32.0 | -0.46 | 10.78 | no |
| 3.36 | 68 | 63.0 | 90 | 31.9 | -0.46 | 10.78 | no |
| 3.36 | 72 | 65.9 | 92 | 31.6 | -0.47 | 10.78 | no |
| 3.36 | 76 | 69.1 | 92 | 31.4 | -0.47 | 10.78 | no |
| 3.36 | 80 | 72.4 | 93 | 31.1 | -0.47 | 10.78 | no |
| 3.36 | 84 | 75.7 | 93 | 30.8 | -0.48 | 10.78 | no |
| 3.36 | 88 | 79.1 | 94 | 30.5 | -0.53 | 10.78 | no |

</details>

<details><summary>Another spring in the finished cam</summary>

| Spring | Grip for hours, N | Short grip, N | Without power, N | Torque to wait, N m |
|---|---:|---:|---:|---:|
| 30 % softer | 59 | 83 | 17 | 1.07 |
| 20 % softer | 62 | 86 | 20 | 1.23 |
| 10 % softer | 65 | 88 | 22 | 1.38 |
| as designed | 68 | 90 | 25 | 1.53 |
| 10 % stiffer | 71 | 92 | 28 | 1.69 |
| 20 % stiffer | 74 | 93 | 31 | 1.84 |
| 30 % stiffer | 77 | 95 | 34 | 1.99 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Spring rate and slope of the cam in fine steps, every run with its own new cam. Then other springs in the finished cam |
| **Settings** | Everything else as designed. The motor holds 1.25 N m for hours. A cam can be made when the wall between its grooves has at least 1.25 mm and the groove never bends tighter than 6.55 mm |
| **Number of runs** | 35 combinations, and 7 springs in the finished cam |
| **State** | Made with older parts. The result is older than the last change of: parts of OLGA Link. |
| **Result of** | 2026-12-25 |
| **Program** | [experiments.py](../../dev/simulation/experiments/link/experiments.py) |
| **Raw data** | [fine_drive.csv](../../dev/simulation/experiments/link/data/fine_drive.csv), [spring_swap.csv](../../dev/simulation/experiments/link/data/spring_swap.csv) |
| **Make it again** | `python dev/simulation/experiments/link/experiments.py fine_drive`<br>`python dev/simulation/experiments/link/experiments.py play` |

</details>

More: [the whole study](../../dev/simulation/experiments/link/README.md).

<!-- made from link_arm_walls=b354bc5f476b:older_parts -->
## How thick must the arms of OLGA Link be?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

**For a builder:** Make the walls thicker and print the arms lying on their side: 5 mm instead of 4.2 mm takes the stress from 20.8 to 18.3 MPa, but that alone is not enough, because our limit is 16 MPa. The plastic begins to bend for good at about 40 MPa, so such an arm does not break at once. Wider arms would help too, but at 16.9 mm the inner and the outer arm touch when the hand is open.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/link_arm_walls_dark.svg">
  <img src="img/link_arm_walls_light.svg" width="520" alt="Thicker and wider arms help, but not enough. As calculated: 20.8 MPa, our limit is 16 MPa. wall 3.4 mm at the same width: 24.3 MPa, wall 4.2 mm at the same width: 20.8 MPa, wall 5 mm at the same width: 18.3 MPa.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/link_arm_layers_dark.svg">
  <img src="img/link_arm_layers_light.svg" width="520" alt="Print the arms lying down, other ways are too weak. Arm lies on its side, as we say: 6.2 MPa, Layers from front to rear: 13.1 MPa, Arm stands up: 17.7 MPa. Our limit is 8 MPa.">
</picture>
</p>

**How far to trust it:** Good for comparing. With smaller and with bigger blocks in the model this stress changed by 0.9 % at most. We count stress only from 2 mm beside a sharp corner on, the check of the final parts looks closer and finds more. The pull across the layers is less exact: 6.2 to 8.1 MPa, and our limit is 8 MPa. How far the front bearing lets its pin tilt is an estimate, and it changes the result a lot.

<details><summary>Stress in the arms, MPa</summary>

| Wall | 15.1 mm wide | 15.55 mm wide | 16 mm wide | 16.45 mm wide | 16.9 mm wide |
|---|---:|---:|---:|---:|---:|
| 3.4 mm | 25.8 | 25.0 | 24.3 | 23.3 | 22.5 |
| 4.2 mm | 22.2 | 21.6 | 20.8 | 20.3 | 19.9 |
| 5 mm | 19.7 | 19.0 | 18.3 | 17.7 | 17.2 |

</details>

<details><summary>Print direction, highest pull across the layers in MPa</summary>

| Direction | Inner arm | Outer arm |
|---|---:|---:|
| Arm lies on its side, as we say | 5.1 | 6.2 |
| Layers from front to rear | 9.2 | 13.1 |
| Arm stands up | 17.7 | 6.4 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Wall and width of both arms, 100 N on each finger near the fingertip. Then the print direction |
| **Settings** | Hand 0, 100, 134 mm open, the worst one counts. Printed PET-CF: 16 MPa along the layers and 8 MPa across them |
| **Number of runs** | 15 pairs of arms, 7 more for print direction, block size and other plates |
| **State** | Made with older parts. The result is older than the last change of: parts of OLGA Link. |
| **Result of** | 2026-12-25 |
| **Program** | [experiments.py](../../dev/simulation/experiments/link/experiments.py) |
| **Raw data** | [fine_arms.csv](../../dev/simulation/experiments/link/data/fine_arms.csv), [side_arms.csv](../../dev/simulation/experiments/link/data/side_arms.csv) |
| **Make it again** | `python dev/simulation/experiments/link/experiments.py fine`<br>`python dev/simulation/experiments/link/experiments.py side` |

</details>

More: [the whole study](../../dev/simulation/experiments/link/README.md).

<!-- made from link_shells=5bf0244abbad:older_parts -->
## What makes the shells of OLGA Link strong enough?

State: **made with older parts.**

> **Made with older parts.** A part has changed since this run, so the numbers do not describe the hand of today exactly.

**For a builder:** Glue the steel rings in, and let both fingers touch the part: then the shells stay at 7.1 MPa. With 100 N on one finger alone they see up to 20.7 MPa, our limit is 16 MPa. The pull that splits the layers is over its limit too: up to 8.5 MPa, 8 MPa allowed. Keep one finger alone under 75 N. Thicker shells help little: the best try takes 9 % off.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/link_shells_dark.svg">
  <img src="img/link_shells_light.svg" width="520" alt="One finger alone is too much for the shells. Both fingers grip, wide open: 7.1 MPa, One finger alone, wide open: 19.0 MPa, One finger alone, closed: worst: 20.7 MPa, One finger, side walls 3.2 mm, not 2.6: 17.3 MPa, One finger, front and rear 3.4 mm, not 2.6: 19.4 MPa. Our limit is 16 MPa.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/link_shells_seat_dark.svg">
  <img src="img/link_shells_seat_light.svg" width="520" alt="Glue the steel rings in. Steel rings, glued in, as we say: 6.2 MPa, Steel rings, not glued: 9.9 MPa, No rings, bearing in the plastic: 17.9 MPa. Our limit is 16 MPa.">
</picture>
</p>

**How far to trust it:** Good for comparing. We count stress only from 2 mm beside sharp corners on, only at the bearing seat right up to the edge. The forces come from the hand before the arms were changed.

<details><summary>Highest stress along the layers over the opening, MPa (16 allowed, 10 for hours)</summary>

| Load | 0 mm open | 35 mm open | 70 mm open | 90 mm open | 110 mm open | 134 mm open |
|---|---:|---:|---:|---:|---:|---:|
| Both fingers, middle of the pad | 4.4 | 4.3 | 4.3 | 4.3 | 4.4 | 4.8 |
| Both fingers, near the fingertip | 4.9 | 5.0 | 5.5 | 5.9 | 6.4 | 7.1 |
| One finger, middle of the pad | 20.3 | 19.9 | 19.2 | 18.6 | 18.2 | 18.6 |
| One finger, near the fingertip | 20.7 | 20.4 | 19.6 | 19.1 | 18.6 | 19.0 |
| Both fingers for hours, near the fingertip | 4.3 | 4.7 | 5.3 | 5.7 | 5.9 | 6.3 |

</details>

<details><summary>Highest pull across the layers over the opening, MPa (8 allowed, 5 for hours)</summary>

| Load | 0 mm open | 35 mm open | 70 mm open | 90 mm open | 110 mm open | 134 mm open |
|---|---:|---:|---:|---:|---:|---:|
| Both fingers, middle of the pad | 1.7 | 1.7 | 1.7 | 1.8 | 1.8 | 2.3 |
| Both fingers, near the fingertip | 1.9 | 1.9 | 1.9 | 2.0 | 2.1 | 2.5 |
| One finger, middle of the pad | 8.4 | 8.3 | 8.1 | 7.9 | 7.8 | 8.2 |
| One finger, near the fingertip | 8.5 | 8.4 | 8.2 | 8.1 | 8.0 | 8.4 |
| Both fingers for hours, near the fingertip | 1.4 | 1.5 | 1.6 | 1.7 | 1.7 | 1.8 |

</details>

<details><summary>The numbers of the two charts</summary>

| What | Stress, MPa |
|---|---:|
| Both fingers grip, wide open | 7.1 |
| One finger alone, wide open | 19.0 |
| One finger alone, closed: worst | 20.7 |
| One finger, side walls 3.2 mm, not 2.6 | 17.3 |
| One finger, front and rear 3.4 mm, not 2.6 | 19.4 |
| Steel rings, glued in, as we say | 6.2 |
| Steel rings, not glued | 9.9 |
| No rings, bearing in the plastic | 17.9 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 100 N on both fingers or on one finger alone, at several openings. Then thicker walls, and the bearing seats with and without steel rings |
| **Settings** | Printed PET-CF: 16 MPa along the layers for a short time, 10 MPa for hours |
| **Number of runs** | 30 loads and openings, 3 thicknesses, 3 bearing seats |
| **State** | Made with older parts. The result is older than the last change of: parts of OLGA Link. |
| **Result of** | 2026-12-25 |
| **Program** | [experiments.py](../../dev/simulation/experiments/link/experiments.py) |
| **Raw data** | [shell_openings.csv](../../dev/simulation/experiments/link/data/shell_openings.csv), [shell_seat.csv](../../dev/simulation/experiments/link/data/shell_seat.csv), [shell_walls.csv](../../dev/simulation/experiments/link/data/shell_walls.csv), [shells.csv](../../dev/simulation/experiments/link/data/shells.csv) |
| **Make it again** | `python dev/simulation/experiments/link/experiments.py arms`<br>`python dev/simulation/experiments/link/experiments.py side`<br>`python dev/simulation/experiments/link/experiments.py body`<br>`python dev/simulation/experiments/link/experiments.py shell` |

</details>

More: [the whole study](../../dev/simulation/experiments/link/README.md).

<!-- made from rail_sizes=b0db1a0b38e5:final -->
## Which size decides what on OLGA Rail?

State: **final.**

**For a builder:** Change the right size. This decides:

- **Give from the side:** the finger length and the size of the rail
- **Grip for hours:** the springs and the gear
- **Margin of the jaw:** the size of the rail

A bigger rail makes the hand stiffer, but it also adds 245 g. The springs have the smallest reserve: their margin is 1.02. So cut them one coil too long, never too short.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rail_sizes_dark.svg">
  <img src="img/rail_sizes_light.svg" width="520" alt="Each size has its own job. Give from the side: the finger length and the size of the rail matter most. Grip for hours: the springs and the gear matter most. Margin of the jaw: the size of the rail decides.">
</picture>
</p>

**How far to trust it:** Good for comparing, weaker for exact values. Each effect is a straight line between a low and a high value, so do not use it far outside of them. Two sizes together can do more or less than their sum: for the give from the side the largest such extra is 15 % of the largest single effect. The margin of the jaw leaves out the places close to its screws. Beside the rack screw it is lower, see [the next record](#what-makes-olga-rail-stiffer-and-stronger). Not every step fits into the hand without other changes: another gear or a thicker jaw needs new places for screws and springs.

<details><summary>What we changed</summary>

| Size | Low | As designed | High | Unit |
|---|---:|---:|---:|---|
| Jaw plate, thickness | 4.6 | 5.2 | 5.8 | mm |
| Rail blocks, spacing | 36 | 40 | 44 | mm |
| Rail size, MGN9C or MGN12C | 9 | 9 | 12 | mm |
| Finger, length | 62 | 62 | 80 | mm |
| Body, depth | 70 | 72 | 74 | mm |
| Gear, teeth | 22 | 24 | 26 | teeth |
| Springs, coils of the thick one | 49 | 54 | 59 | coils |

</details>

<details><summary>All effects, in units</summary>

| Answer | As designed | Jaw plate 10 % thicker | Blocks 10 % further apart | Rail MGN12C instead of MGN9C | Finger 80 mm instead of 62 mm | Body 2 mm deeper | Gear with 10 % more teeth | Springs with 10 % more coils |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Give, 50 N from the side, mm | 1.20 | −0.03 | −0.01 | −0.32 | +0.48 | −0.12 | 0 | 0 |
| Grip for hours, N | 61.9 | 0 | 0 | 0 | 0 | 0 | −4.2 | −5.0 |
| Margin of the jaw | 1.15 | +0.15 | −0.02 | +0.46 | −0.15 | 0 | 0 | 0 |
| Grip without power, N | 21.8 | 0 | 0 | 0 | 0 | 0 | 0 | −5.0 |
| Widest opening to wait for ever, mm | 91 | 0 | 0 | 0 | 0 | 0 | −18 | +31 |
| Margin of the shells | 1.30 | 0 | +0.01 | +0.30 | −0.19 | +0.16 | 0 | 0 |
| Margin of the springs | 1.03 | 0 | 0 | 0 | 0 | 0 | 0 | +0.14 |
| Give, 50 N of grip, mm | 0.211 | −0.008 | −0.005 | −0.025 | +0.087 | −0.003 | +0.001 | 0 |
| Play from the side, mm | 0.089 | 0 | −0.001 | −0.019 | +0.018 | 0 | 0 | 0 |
| Mass, g | 1399 | +6 | +3 | +245 | +30 | +24 | +7 | 0 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 7 sizes, each at a low and a high value: jaw plate, distance of the blocks, size of the rail, finger length, depth of the body, gear, springs |
| **Settings** | Only a few of all combinations, chosen so that the effect of one size is never mixed with another size or with a pair of sizes (a plan of the type 2^(7-3), resolution IV). The strength of jaw and body and the drive were calculated in separate models |
| **Number of runs** | 16 planned runs and the hand as designed. All combinations would be 128 |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25, check number of the parts `457e2ebc` |
| **Program** | [experiments.py](../../dev/simulation/experiments/rail/experiments.py) |
| **Raw data** | [effects.csv](../../dev/simulation/experiments/rail/data/effects.csv), [drive.csv](../../dev/simulation/experiments/rail/data/drive.csv), [body.csv](../../dev/simulation/experiments/rail/data/body.csv), [jaw.csv](../../dev/simulation/experiments/rail/data/jaw.csv) |
| **Make it again** | `python dev/simulation/experiments/rail/experiments.py jaw body drive report` |

</details>

More: [the whole study](../../dev/simulation/experiments/rail/README.md).

<!-- made from rail_side_stiffness=543488a2d2ff:final -->
## What makes OLGA Rail stiffer and stronger?

State: **final.**

**For a builder:** Take the short finger when you push from the side, and make the body deeper if you ever draw a new version: at 76 mm instead of 72 mm the fingertip moves 1.04 instead of 1.20 mm. The bigger rail helps mostly because the hand gets deeper with it. With the 80 mm finger the tip moves 1.74 mm.

The weak point is the jaw beside the rack screw, when one finger alone takes all the force: 147 MPa with the 62 mm finger (margin 0.88) and 167 MPa with the 80 mm finger (margin 0.77). Our limit is reached at about 180 N and 160 N. A lower torque limit in the firmware solves it without a new part.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rail_side_stiffness_dark.svg">
  <img src="img/rail_side_stiffness_light.svg" width="520" alt="Only a deeper body makes the hand much stiffer. Bigger rail, hand also deeper: 0.96 mm, Only a deeper body, 78 mm, not 72: 0.98 mm, Rail blocks with more preload: 1.15 mm, Jaw plate 5.8 mm, not 5.2: 1.17 mm, Thicker front and rear wall: 1.19 mm, Rounder corner of the side window: 1.19 mm, As designed: 1.20 mm.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rail_body_depth_dark.svg">
  <img src="img/rail_body_depth_light.svg" width="520" alt="A deeper body is stiffer. With the 62 mm finger the tip moves 1.20 mm at 72 mm of depth and 0.94 mm at 80 mm, with the 80 mm finger 1.74 and 1.37 mm.">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rail_jaw_plate_dark.svg">
  <img src="img/rail_jaw_plate_light.svg" width="520" alt="One finger alone is too much for the jaw. Plate 4.6 mm: 184 MPa, Plate 5.2 mm, as designed: 147 MPa, Plate 5.8 mm: 126 MPa, Plate 5.2 mm, bigger rail: 100 MPa. Our limit is 130 MPa.">
</picture>
</p>

**How far to trust it:** The movement is the better number: with smaller blocks in the model it changed by 0.1 %. Small holes and nut slots of the body are left out. The bigger rail was drawn only as far as this comparison needs it. The [strength page](strength.md) counts the movement 5 mm below the fingertip, so its number is a little smaller. For the jaw with one finger alone it finds 151 MPa, here it is 147 MPa.

<details><summary>Movement of every variant, 62 mm finger</summary>

| What | Movement | Change |
|---|---|---|
| Bigger rail, hand also deeper | 0.96 mm | −0.24 mm |
| Only a deeper body, 78 mm, not 72 | 0.98 mm | −0.21 mm |
| Rail blocks with more preload | 1.15 mm | −0.04 mm |
| Jaw plate 5.8 mm, not 5.2 | 1.17 mm | −0.03 mm |
| Thicker front and rear wall | 1.19 mm | −0.01 mm |
| Rounder corner of the side window | 1.19 mm | 0.00 mm |
| As designed | 1.20 mm |  |

</details>

<details><summary>Movement over the depth of the body</summary>

| Depth | 62 mm finger | 80 mm finger |
|---|---|---|
| 70 mm | 1.33 mm | 1.93 mm |
| 72 mm | 1.20 mm | 1.74 mm |
| 74 mm | 1.10 mm | 1.60 mm |
| 76 mm | 1.04 mm | 1.51 mm |
| 78 mm | 0.98 mm | 1.43 mm |
| 80 mm | 0.94 mm | 1.37 mm |

</details>

<details><summary>Jaw beside the rack screw, 208 N on one finger, 130 MPa allowed</summary>

| Plate | Rail | 62 mm finger | Margin | 80 mm finger | Margin |
|---|---|---|---:|---|---:|
| 4.6 mm | MGN9C | 184 MPa | 0.70 | 206 MPa | 0.63 |
| 5.2 mm | MGN9C | 147 MPa | 0.88 | 167 MPa | 0.77 |
| 5.8 mm | MGN9C | 126 MPa | 1.03 | 144 MPa | 0.90 |
| 5.2 mm | MGN12C | 100 MPa | 1.29 | 114 MPa | 1.14 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | 50 N on one fingertip from the side. Then one finger alone with all the force that the torque limit allows |
| **Settings** | Hand 140 mm open for the body, closed for the jaw. One thing changed at a time |
| **Number of runs** | 7 variants, 6 depths of the body, 4 jaws |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25, check number of the parts `457e2ebc` |
| **Program** | [experiments.py](../../dev/simulation/experiments/rail/experiments.py) |
| **Raw data** | [side_jaw.csv](../../dev/simulation/experiments/rail/data/side_jaw.csv), [side_body.csv](../../dev/simulation/experiments/rail/data/side_body.csv), [close_jaw.csv](../../dev/simulation/experiments/rail/data/close_jaw.csv), [close_body.csv](../../dev/simulation/experiments/rail/data/close_body.csv)<br>Shared with another record: [body.csv](../../dev/simulation/experiments/rail/data/body.csv), [jaw.csv](../../dev/simulation/experiments/rail/data/jaw.csv) |
| **Make it again** | `python dev/simulation/experiments/rail/experiments.py jaw fine side close` |

</details>

More: [the whole study](../../dev/simulation/experiments/rail/README.md).

<!-- made from rail_gear_and_springs=e2088ceb570b:final -->
## Did we choose the best gear and springs for OLGA Rail?

State: **final.**

**For a builder:** Keep 24 teeth and 54 coils, and never cut the springs shorter: their margin against wear is only 1.02. With 56 coils the margin is 1.07 and the hand loses 1.7 N.

A gear with 20 teeth would hold 70 N for hours instead of 62 N, and the hand could wait 128 mm open instead of 91 mm. But it does not fit into this hand: every other gear moves both racks. With 20 teeth they move inward, and then their screws miss the metal of the jaw. So this needs a new jaw as well. The gears between were calculated, but nobody has drawn a place for their racks. The [strength run](strength.md#do-the-parts-of-olga-rail-hold) uses a fixed limit of 700 MPa for the wire and gives a margin of 1.00, the formula here counts the strokes and gives 1.02. Both say: no reserve.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rail_gear_and_springs_dark.svg">
  <img src="img/rail_gear_and_springs_light.svg" width="520" alt="No spring that lasts grips more with this gear. The chosen gear has 24 teeth, the thick spring 54 coils, together they hold 62 N for hours. Fewer teeth would grip more, but with any other gear the racks must move, so it does not fit into this hand. Fewer coils grip more too, but such springs wear out.">
</picture>
</p>

**How far to trust it:** Forces and wear come from spring formulas and from a simple heat model of the motor. The comparison is better than the exact newtons.

<details><summary>All combinations</summary>

| Teeth | Coils | Grip for hours, N | Without power, N | Waits for ever up to, mm | Full stroke with our firmware, s | Margin of the springs | Possible |
|---:|---:|---:|---:|---:|---:|---:|---|
| 20 | 46 | 78.9 | 30.5 | 76 | 0.70 | 0.83 | no, the racks must move |
| 20 | 48 | 76.4 | 28.0 | 89 | 0.70 | 0.87 | no, the racks must move |
| 20 | 50 | 74.2 | 25.8 | 102 | 0.70 | 0.92 | no, the racks must move |
| 20 | 52 | 72.1 | 23.7 | 115 | 0.70 | 0.97 | no, the racks must move |
| 20 | 54 | 70.2 | 21.8 | 128 | 0.70 | 1.02 | no, the racks must move |
| 20 | 56 | 68.4 | 20.1 | 140 | 0.70 | 1.07 | no, the racks must move |
| 20 | 58 | 66.8 | 18.4 | 140 | 0.70 | 1.13 | no, the racks must move |
| 20 | 60 | 65.3 | 17.0 | 140 | 0.70 | 1.18 | no, the racks must move |
| 22 | 46 | 74.4 | 30.5 | 60 | 0.69 | 0.83 | no, the racks must move |
| 22 | 48 | 71.9 | 28.0 | 72 | 0.69 | 0.87 | no, the racks must move |
| 22 | 50 | 69.6 | 25.8 | 84 | 0.69 | 0.92 | no, the racks must move |
| 22 | 52 | 67.5 | 23.7 | 96 | 0.69 | 0.97 | no, the racks must move |
| 22 | 54 | 65.6 | 21.8 | 108 | 0.69 | 1.02 | no, the racks must move |
| 22 | 56 | 63.9 | 20.1 | 120 | 0.69 | 1.07 | no, the racks must move |
| 22 | 58 | 62.3 | 18.4 | 132 | 0.69 | 1.13 | no, the racks must move |
| 22 | 60 | 60.8 | 17.0 | 140 | 0.69 | 1.18 | no, the racks must move |
| 24 | 46 | 70.6 | 30.5 | 46 | 0.68 | 0.83 | no, wears out |
| 24 | 48 | 68.1 | 28.0 | 57 | 0.68 | 0.87 | no, wears out |
| 24 | 50 | 65.8 | 25.8 | 69 | 0.68 | 0.92 | no, wears out |
| 24 | 52 | 63.8 | 23.7 | 80 | 0.68 | 0.97 | no, wears out |
| 24 | 54 | 61.9 | 21.8 | 91 | 0.68 | 1.02 | yes, chosen |
| 24 | 56 | 60.1 | 20.1 | 103 | 0.68 | 1.07 | yes |
| 24 | 58 | 58.5 | 18.4 | 114 | 0.68 | 1.13 | yes |
| 24 | 60 | 57.0 | 17.0 | 126 | 0.68 | 1.18 | no, does not fit |
| 26 | 46 | 67.4 | 30.5 | 34 | 0.67 | 0.83 | no, the racks must move |
| 26 | 48 | 64.9 | 28.0 | 45 | 0.67 | 0.87 | no, the racks must move |
| 26 | 50 | 62.6 | 25.8 | 56 | 0.67 | 0.92 | no, the racks must move |
| 26 | 52 | 60.6 | 23.7 | 66 | 0.67 | 0.97 | no, the racks must move |
| 26 | 54 | 58.7 | 21.8 | 77 | 0.67 | 1.02 | no, the racks must move |
| 26 | 56 | 56.9 | 20.1 | 88 | 0.67 | 1.07 | no, the racks must move |
| 26 | 58 | 55.3 | 18.4 | 99 | 0.67 | 1.13 | no, the racks must move |
| 26 | 60 | 53.8 | 17.0 | 110 | 0.67 | 1.18 | no, the racks must move |
| 28 | 46 | 64.7 | 30.5 | 24 | 0.67 | 0.83 | no, the racks must move |
| 28 | 48 | 62.2 | 28.0 | 34 | 0.67 | 0.87 | no, the racks must move |
| 28 | 50 | 59.9 | 25.8 | 45 | 0.67 | 0.92 | no, the racks must move |
| 28 | 52 | 57.8 | 23.7 | 55 | 0.67 | 0.97 | no, the racks must move |
| 28 | 54 | 55.9 | 21.8 | 65 | 0.67 | 1.02 | no, the racks must move |
| 28 | 56 | 54.2 | 20.1 | 76 | 0.67 | 1.07 | no, the racks must move |
| 28 | 58 | 52.6 | 18.4 | 86 | 0.67 | 1.13 | no, the racks must move |
| 28 | 60 | 51.1 | 17.0 | 96 | 0.67 | 1.18 | no, the racks must move |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | Teeth of the gear and coils of the thick spring in fine steps. The thin spring changes in the same proportion |
| **Settings** | Everything else as designed. A spring lasts when its margin against wear and against setting is 1 or more |
| **Number of runs** | 40 combinations |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25, check number of the parts `457e2ebc` |
| **Program** | [experiments.py](../../dev/simulation/experiments/rail/experiments.py) |
| **Raw data** | [fine_drive.csv](../../dev/simulation/experiments/rail/data/fine_drive.csv) |
| **Make it again** | `python dev/simulation/experiments/rail/experiments.py drive` |

</details>

More: [the whole study](../../dev/simulation/experiments/rail/README.md).

<!-- made from rail_closed_stop=7a1631460e74:final -->
## How hard does OLGA Rail hit its closed stop?

State: **final.**

**For a builder:** With our firmware the hit stays small in the simulation: 24 to 116 N, then the motor lets go and about 16 N stay. If you write your own program, use 1.8 N m at most near the closed stop. With 2.4 N m the hit is 280 N, and the wall behind the stop takes only about 235 N inside our limit. At full speed the hit would be 680 N. With fingers the pads meet first, so this concerns only a hand without fingers.

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/rail_closed_stop_dark.svg">
  <img src="img/rail_closed_stop_light.svg" width="520" alt="Our firmware stays far below the limit. Our firmware, worst of 48 runs: 116 N, No torque, only the springs: 116 N, Another program, 1 N m: 176 N, Another program, 1.5 N m: 211 N, Another program, 1.8 N m: 233 N, Another program, 2.4 N m: 280 N. The wall behind the stop takes about 235 N inside our limit.">
</picture>
</p>

**How far to trust it:** The control program is the real one, the rest is a model. How soft the rubber and the teeth are is a guess, so we tried a wide range. A real hand needs this test before anybody trusts it.

<details><summary>A program that keeps pushing, for every rubber</summary>

| Rubber | Speed | Torque | Hit | Inside our limit? |
|---|---|---|---|---|
| 1.4 mm | 30 rpm | 2.4 N m | 293 N | not checked |
| 1.4 mm | 30 rpm | 2.07 N m | 267 N | not checked |
| 1.4 mm | 30 rpm | 1.8 N m | 246 N | not checked |
| 1.4 mm | 30 rpm | 1.5 N m | 225 N | not checked |
| 1.4 mm | 30 rpm | 1.2 N m | 204 N | not checked |
| 1.4 mm | 30 rpm | 1 N m | 191 N | not checked |
| 1.4 mm | 30 rpm | 0 N m | 133 N | not checked |
| 1.4 mm | 10 rpm | 2.4 N m | 249 N | not checked |
| 1.4 mm | 150 rpm | 2.43 N m | 799 N | not checked |
| 2 mm, as designed | 30 rpm | 2.4 N m | 280 N | no |
| 2 mm, as designed | 30 rpm | 2.07 N m | 253 N | no |
| 2 mm, as designed | 30 rpm | 1.8 N m | 233 N | yes |
| 2 mm, as designed | 30 rpm | 1.5 N m | 211 N | yes |
| 2 mm, as designed | 30 rpm | 1.2 N m | 190 N | yes |
| 2 mm, as designed | 30 rpm | 1 N m | 176 N | yes |
| 2 mm, as designed | 30 rpm | 0 N m | 116 N | yes |
| 2 mm, as designed | 10 rpm | 2.4 N m | 248 N | no |
| 2 mm, as designed | 150 rpm | 2.43 N m | 680 N | no |
| 3 mm | 30 rpm | 2.4 N m | 268 N | not checked |
| 3 mm | 30 rpm | 2.07 N m | 242 N | not checked |
| 3 mm | 30 rpm | 1.8 N m | 221 N | not checked |
| 3 mm | 30 rpm | 1.5 N m | 198 N | not checked |
| 3 mm | 30 rpm | 1.2 N m | 177 N | not checked |
| 3 mm | 30 rpm | 1 N m | 161 N | not checked |
| 3 mm | 30 rpm | 0 N m | 99 N | not checked |
| 3 mm | 10 rpm | 2.4 N m | 248 N | not checked |
| 3 mm | 150 rpm | 2.43 N m | 574 N | not checked |
| 4 mm | 30 rpm | 2.4 N m | 264 N | not checked |
| 4 mm | 30 rpm | 2.07 N m | 237 N | not checked |
| 4 mm | 30 rpm | 1.8 N m | 215 N | not checked |
| 4 mm | 30 rpm | 1.5 N m | 191 N | not checked |
| 4 mm | 30 rpm | 1.2 N m | 169 N | not checked |
| 4 mm | 30 rpm | 1 N m | 154 N | not checked |
| 4 mm | 30 rpm | 0 N m | 89 N | not checked |
| 4 mm | 10 rpm | 2.4 N m | 248 N | not checked |
| 4 mm | 150 rpm | 2.43 N m | 515 N | not checked |

</details>

<details><summary>Our firmware, all 48 runs</summary>

| Rubber, N m/rad | Teeth, N m/rad | Play, arcmin | Speed, mm/s | Arrives with, mm/s | Asked, N | Hit, N | Stays, N |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 260 | 300 | 0 | 20 | 20 | 20 | 35.3 | 16.2 |
| 260 | 300 | 0 | 20 | 20 | 100 | 35.3 | 16.2 |
| 260 | 300 | 0 | 125 | 37.8 | 20 | 66.3 | 16.2 |
| 260 | 300 | 0 | 125 | 37.8 | 100 | 66.3 | 16.2 |
| 260 | 300 | 18 | 20 | 20 | 20 | 24.5 | 16.2 |
| 260 | 300 | 18 | 20 | 20 | 100 | 24.5 | 16.2 |
| 260 | 300 | 18 | 125 | 37.8 | 20 | 58.5 | 16.2 |
| 260 | 300 | 18 | 125 | 37.8 | 100 | 58.5 | 16.2 |
| 260 | 3000 | 0 | 20 | 20 | 20 | 42.4 | 16.2 |
| 260 | 3000 | 0 | 20 | 20 | 100 | 42.4 | 16.2 |
| 260 | 3000 | 0 | 125 | 37.8 | 20 | 80.1 | 16.2 |
| 260 | 3000 | 0 | 125 | 37.8 | 100 | 80.1 | 16.2 |
| 260 | 3000 | 18 | 20 | 20 | 20 | 27.3 | 16.2 |
| 260 | 3000 | 18 | 20 | 20 | 100 | 27.3 | 16.2 |
| 260 | 3000 | 18 | 125 | 37.8 | 20 | 73.2 | 16.2 |
| 260 | 3000 | 18 | 125 | 37.8 | 100 | 73.2 | 16.2 |
| 400 | 300 | 0 | 20 | 20 | 20 | 38.7 | 16.2 |
| 400 | 300 | 0 | 20 | 20 | 100 | 38.7 | 16.2 |
| 400 | 300 | 0 | 125 | 37.8 | 20 | 73.2 | 16.2 |
| 400 | 300 | 0 | 125 | 37.8 | 100 | 73.2 | 16.2 |
| 400 | 300 | 18 | 20 | 20 | 20 | 24.6 | 16.2 |
| 400 | 300 | 18 | 20 | 20 | 100 | 24.6 | 16.2 |
| 400 | 300 | 18 | 125 | 37.8 | 20 | 67 | 16.2 |
| 400 | 300 | 18 | 125 | 37.8 | 100 | 67 | 16.2 |
| 400 | 3000 | 0 | 20 | 20 | 20 | 51.7 | 16.3 |
| 400 | 3000 | 0 | 20 | 20 | 100 | 51.7 | 16.3 |
| 400 | 3000 | 0 | 125 | 37.8 | 20 | 98.2 | 16.3 |
| 400 | 3000 | 0 | 125 | 37.8 | 100 | 98.2 | 16.3 |
| 400 | 3000 | 18 | 20 | 20 | 20 | 29 | 16.3 |
| 400 | 3000 | 18 | 20 | 20 | 100 | 29 | 16.3 |
| 400 | 3000 | 18 | 125 | 37.8 | 20 | 88.8 | 16.3 |
| 400 | 3000 | 18 | 125 | 37.8 | 100 | 88.8 | 16.3 |
| 600 | 300 | 0 | 20 | 20 | 20 | 41.3 | 16.2 |
| 600 | 300 | 0 | 20 | 20 | 100 | 41.3 | 16.2 |
| 600 | 300 | 0 | 125 | 37.8 | 20 | 77.9 | 16.2 |
| 600 | 300 | 0 | 125 | 37.8 | 100 | 77.9 | 16.2 |
| 600 | 300 | 18 | 20 | 20 | 20 | 23.9 | 16.2 |
| 600 | 300 | 18 | 20 | 20 | 100 | 23.9 | 16.2 |
| 600 | 300 | 18 | 125 | 37.8 | 20 | 72.7 | 16.2 |
| 600 | 300 | 18 | 125 | 37.8 | 100 | 72.7 | 16.2 |
| 600 | 3000 | 0 | 20 | 20 | 20 | 62.3 | 16.3 |
| 600 | 3000 | 0 | 20 | 20 | 100 | 62.3 | 16.3 |
| 600 | 3000 | 0 | 125 | 37.8 | 20 | 116.4 | 16.3 |
| 600 | 3000 | 0 | 125 | 37.8 | 100 | 116.4 | 16.3 |
| 600 | 3000 | 18 | 20 | 20 | 20 | 34.7 | 16.3 |
| 600 | 3000 | 18 | 20 | 20 | 100 | 34.7 | 16.3 |
| 600 | 3000 | 18 | 125 | 37.8 | 20 | 104 | 16.3 |
| 600 | 3000 | 18 | 125 | 37.8 | 100 | 104 | 16.3 |

</details>

<details><summary>Settings, data and command</summary>

| | |
|---|---|
| **What we loaded or changed** | A hand without fingers closes until the jaws hit the rubber |
| **Settings** | The real control program runs against a calculated drive. Speed 20 and 125 mm/s, asked force 20 and 100 N, softness of the rubber 260, 400 and 600 N m/rad and of the teeth 300 and 3000 N m/rad, play of the gearbox 0 and 18 arcmin (60 arcmin are 1°) |
| **Number of runs** | 48 runs of the control program, 72 calculated hits |
| **State** | Final. After the run only comments, names of files and sizes that no part uses were taken out of the part files. Compared line by line on 26 December: every size of the parts is the same |
| **Result of** | 2026-12-25, check number of the parts `457e2ebc` |
| **Program** | [closed_stop.cpp](../../dev/simulation/experiments/rail/closed_stop.cpp), [experiments.py](../../dev/simulation/experiments/rail/experiments.py) |
| **Raw data** | [closed_stop.csv](../../dev/simulation/experiments/rail/data/closed_stop.csv), [stops.csv](../../dev/simulation/experiments/rail/data/stops.csv) |
| **Make it again** | `python dev/simulation/experiments/rail/experiments.py drive stop` |

</details>

More: [the whole study](../../dev/simulation/experiments/rail/README.md).

<!-- text 562c693ff208 -->
