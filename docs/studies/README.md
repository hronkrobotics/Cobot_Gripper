Study from December 2026. The final design differs, see [decisions](../decisions.md).

# The studies behind OLGA

Before OLGA Link and OLGA Rail got their final shape, we compared drives, guides, springs, arms and whole bodies. These pages keep that work, so that you can check a decision or use the numbers for your own gripper.
Nothing here was built or measured. Every number is calculated, or comes from a maker page or a shop page of December 2026.

| Page | Question | What came out |
|---|---|---|
| [Drives](drives.md) | which motor and which drive for each hand | the same geared CAN motor in both hands, gear and racks for OLGA Rail, and later a cam disc for OLGA Link |
| [Bodies](bodies.md) | how does everything fit into one body | seven complete hands, two of them became OLGA Link and OLGA Rail |
| [Assumptions](assumptions.md) | which numbers did every study use | play, stiffness, strength and price of the usual parts |
| [Guides](guides.md) | rails or round rods | two small rail blocks per jaw |
| [Hold](hold.md) | how to keep the grip when the power fails | closing springs, and a brake that slows them |
| [Pivots](pivots.md) | how to build a joint without play | two bearings, bonded and pressed against each other |
| [Geometry](geometry.md) | how long are the arms, how far apart are the pins | the size of the arms decides force and play more than the drive does |

The final numbers are in [decisions](../decisions.md), [OLGA Link](../../mechanical/link/DESIGN.md) and [OLGA Rail](../../mechanical/rail/DESIGN.md).

## Scripts

The folder `scripts/` holds the calculations. They need Python 3.12 with numpy, matplotlib and shapely. Run them from the top folder of the repository:

| Command | For | Time |
|---|---|---|
| `python docs/studies/scripts/guides_checked.py` | [guides](guides.md) | a few seconds |
| `python docs/studies/scripts/hold_calc.py` | [hold](hold.md) | a few seconds |
| `python docs/studies/scripts/pivots_calc.py` | [pivots](pivots.md) | under a minute |
| `python docs/studies/scripts/geometry.py test` | [geometry](geometry.md), compares two ways to calculate the arms | a few seconds |
| `python docs/studies/scripts/geometry.py` | [geometry](geometry.md), the whole search. It draws the three figures again | many minutes |
| `python docs/studies/scripts/adaptive_calc.py` | [section 8 of the decisions](../decisions.md#8-no-finger-that-wraps-around-the-part): a finger with one more joint | under a minute |

`fit_arm.py` checks arms for collisions, the pivot and geometry scripts use it. The shared formulas are in `mechanical/design/drive_study/common.py` and `mechanical/design/arm_study/arms.py`.
