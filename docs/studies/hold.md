Study from December 2026. The final design differs, see [decisions](../decisions.md).

# Keeping the grip when the power fails

**Answer: closing springs in both grippers, plus three small parts on the shared board (section 6).** All numbers are calculated ([`scripts/hold_calc.py`](scripts/hold_calc.py)); nothing was built or measured.

**What is different in the final hands**

| Here | Final design |
|---|---|
| Rail: 25 N closed, 42 half open, 58 open, one long spring per jaw | <!--=rail.springs_closed_N-->22<!--/-->, <!--=rail.springs_half_N-->38<!--/--> and <!--=rail.springs_open_N-->55<!--/--> N. Change the springs after 400,000 full strokes |
| Arm hand: two springs on a crosshead, 25, 36 and 49 N | OLGA Link has no crosshead. One spring sits inside each pair of arms: <!--=link.springs_closed_N-->29<!--/-->, <!--=link.springs_half_N-->38<!--/--> and <!--=link.springs_open_N-->49<!--/--> N |
| A relay and a 3.3 ohm resistor brake the motor | a transistor does it, without a moving contact, see [electronics](../../electrical/olga_board/README.md) |
| Holding fully open costs heat all the time | OLGA Link can park fully open, OLGA Rail should wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less |
| The brake for a light grip that must not change | still the only way to do that, not part of the final hands |

| | Pick | Spring force per finger | Parts | Second choice |
|---|---|---|---|---|
| Rail gripper | one long extension spring per jaw, cut from stock, held by threaded plugs, no hooks | 25 N closed, 42 half open, 58 open | McMaster 9664K27, US$8.74 for 914 mm, enough for ten | compression springs 9637K31 (25 to 41 N), only if the body may be 83 mm deep |
| Arm gripper | two compression springs on the crosshead | 25 N closed, 36 half, 49 open | 2 x McMaster 9657K517, US$12.31 per 6 | power-off brake STW-S020 on a ball screw, US$26.35 |

If a light set grip must survive the power cut unchanged, only a brake does that (rail: STW-S040, US$36.95).
All picks have a Goodman safety of 1.17 or more against endless life, so 200,000 cycles is met on paper. That margin is thin: test one spring.
**Two traps for the board:** with no power and empty jaws the fingers snap shut at up to 1 m/s; and every normal closing pumps up to 3.6 J of spring energy into the 24 V side, enough to push 2,200 uF from 24 to 62 V.

## 1. Rail gripper: 25 N per jaw = 0.6 N m on the pinion, 70 mm, 334 degrees
| Way | Real part | Force over the stroke | Life | Space | Price, stock | Verdict |
|---|---|---|---|---|---|---|
| **Extension spring stock, threaded plugs** | [9664K27][18]: OD 15.9, wire 1.6, 914 long, starts at 10.3 N, 0.0385 N/mm for the full length | 25 to 58 N, cut to 84 mm, anchors 115 mm apart closed | shear 600 MPa, 37 % of tensile; Goodman 1.17 for endless life | two channels dia 17 x 185 | US$8.74, in stock | **pick** |
| Long compression springs | [9637K31][1]: OD 19.8, ID 16.7, wire 1.57, 279 long, 0.228 N/mm, max 42.7 N | 25 to 40.9 N | shear 548 MPa, 33 % of tensile; Goodman 1.45 for endless life | dia 21 x 170 per jaw, 39 g each | US$16.72 / 5, in stock | **second**: needs 83 mm of depth |
| **Power-off brake** | [steadywin][2] STW-S040: 2.15 N m | grip as it was, up to 90 N per jaw | cycle life not given | dia 55 x 14.3, 160 g | C$52.99, 90 available on the default size | third; the only one that keeps a light grip as it was |
| Brakes from other shops | [ATO][3] 1.3 N m; [StepperOnline SWB-03][4] 2 N m | up to 54 / 83 N | not given | 320 / 400 g | US$129.99 / US$32.67, in stock | too heavy |
| Extension springs with hooks | [McMaster][5] 5108N642: OD 19, 0.455 N/mm | 25 to 56.9 N | hook bending 65 % of tensile; at the maximum load each cycle | 119 to 189 long, 2 mm over its limit | US$19.58 / 3 | no: hooks break first |
| Constant-force strip | [McMaster][6] 9293K905: 32 N; 9293K32: 5.8 N | flat | rated 25,000 and 50,000; [Vulcan][7] stops at 100,000 | coil 98 x 38 wide; five coils of 61 per jaw | US$13.50; US$10.43 each | no |
| Torsion or clock spring on the pinion | [torsion][8] is wound past its 360 deg rating; [clock][9] 1842N11 | 0.94 N m at the very most | no figure given | dia 76 x 13 | US$136.42 | no |
| Gas spring | [ACE GS-8][10], stroke 80 | 10 to 100 N, 33 % rise | "approx. 10,000 m" = 71,000 cycles | 112 to 192 long | price not found | no: too short a life, about 10 N friction |
| Ratchet or wedge latch | not sourced | full grip minus one step | - | - | - | no: a 60-tooth ratchet drops up to 1.26 mm = 25 N, and needs a release magnet |
| Shorted motor phases | - | none: jaws creep 10 mm/s at 0.6 N m | - | - | - | useful as a speed brake only |
| Friction of an AK45-36 | back-drive 0.8 N m (maker) | about 33 N, not guaranteed | - | 349 g, 52 rpm | US$185.90 | no: the same 33 N hides all light grips |

### How to fit the pick
- Right jaw: anchor on the left end wall at x = -89, moving plug on the jaw at x = +26 (closed) to +96 (open). Left jaw mirrored. Coil start to coil start: 115 mm closed, 185 mm open.
- **Do not shorten the 115 mm.** At 85 mm the same spring reaches 71 N, 45 % of tensile, Goodman 0.91, and 1.7 N m to stay open. At 130 mm: 54 N and 1.28.
- Plugs: studs with a dia 12.7 core and a round thread of 1.6 mm pitch, three coils screwed on, cut wire end smooth. The last free coil is where it will break. Fit it in a closed channel.
- Set 25 N with a scale: 1 mm of anchor screw is 0.47 N. The page gives no top load and no steel grade; the weaker hard-drawn wire was assumed.
- If one spring breaks, the other still closes both jaws through the pinion with about half the force.
- Room in the layout of the study: two dia 17 channels fit at y = 29, 75.2 mm deep **without covers**. The two dia 21 channels of the compression springs need 83 mm.
- Compression version: 169.6 mm closed, 99.6 open (never below 90.9), fixed cup at x = +104, moving cup on the rack tip at x = -66 to +4, on a 15 mm tube, or it buckles. Open ends need printed spiral cups.

## 2. Arm gripper: springs on the crosshead
First design: 21.31 mm of travel. One newton per finger needs 7.04 N closed and 6.07 N open, so 25 N needs **176 N when closed** (not 165). Springs are longest there.

| Spring | Setup | Crosshead force | Per spring, length | Shear, Goodman | Price, stock |
|---|---|---|---|---|---|
| **[9657K517][12]**: OD 24.8, ID 19.9, wire 2.44, 101.6 long, 2.80 N/mm, max 182 N, music wire, ground ends | 2 side by side | 176 to 295 N | 88 to 148 N, 70.2 to 48.9 mm | 671 MPa, 35 %; 1.23 | US$12.31 / 6, in stock |
| [9657K536][13]: OD 31.1, ID 25.8 | 2 | 176 to 288 N | 68.1 to 46.8 mm | 624 MPa, 33 %; 1.34 | US$12.64 / 3, in stock |

- Fingers close when the crosshead moves **down**. So either the springs sit above it, or a rod from the crosshead passes down through a fixed plate with the spring under that plate. The second fits better: 75 mm deep, dia 26 each. If the new layout closes upward, just put them below.
- The pick also works at 23 mm (152 N per spring, 1.18) and 25 mm of travel (158 N, 1.11).
- Brake as second choice: 0.19 N m gives about 265 N on a lead 5 ball screw (38 N per finger), about 19 N per finger at lead 10. Then use STW-S035.
- With a self-locking Tr8x2 screw no spring is needed, but motor current then says little about grip.

## 3. What the springs do in normal use
| Question | Rail gripper | Arm gripper |
|---|---|---|
| Heat to hold fully open | 1.40 N m, 4.0 W, 0.24 A with electronics. Close the jaws or rest half open when idle | 0.27 N m on lead 5, 0.53 on lead 10 (0.6 W) |
| Heat at 70 N grip | 0.2 to 2.4 W instead of 5.9 W: the spring does part of the work | same effect |
| Light grip | motor pulls back 0.36 to 1.16 N m for 10 N. Possible, up to 2.8 W | same |
| Smallest clean force | 11 N closed, 13 half, 16 open, against 10 without springs (gearbox loses 10 % of what it carries). **Misses the 10 N target** | depends on the drive friction, worse with a slow screw |
| Error | rate tolerance (10 % where stated) is 3 to 6 N. Remove it: run the empty jaws slowly and store motor torque against position | same |
| Flat spot | when grip equals spring force (25 to 58 N) motor torque passes zero and crosses its play. The pad stays pressed, but force stops following for a moment | 25 to 49 N |
| Play | pushes under the spring force no longer move the finger through drive play | also takes up screw, bar and lever play, not the arm pivots |

**25 N is the spring alone.** Friction decides what is left after the cut:
| | after a lighter grip | after a firmer grip |
|---|---|---|
| Rail | about 19 N | about 31 N |
| Arm, ball screw lead 5 | **about 5 N** | about 45 N |
| Arm, lead 10 / 16 | about 15 / 19 N | about 35 / 31 N |

A grip of 25 N or more set before the cut stays at 25 N or more. For the arm gripper use lead 10 or more, not 5: motor friction of 0.1 N m is 20 N per finger at lead 5.
More preload if wanted: arm 9657K536 set to 35 N (Goodman 1.16). It makes light grips worse.

## 4. Safety when the power goes
| Case | Rail | Arm |
|---|---|---|
| Steady squeeze on a hand | 25 to 58 N | 25 to 49 N. Limit used here: 140 N (from a search text, not from the standard itself) |
| Free snap from fully open, nothing slowing it (worst case) | 0.96 m/s, about 350 N at 20 N/mm (compression springs 0.84 m/s, 310 N). **Over the 280 N limit for a short knock** | lead 5: 0.12 m/s, 210 N; lead 10: 0.33 m/s, 270 N |
| Same, with the relay and 3.3 ohm of section 6 | 34 mm/s at the end, about 50 N, 1.5 s to close; 62 N at worst if the relay is 30 ms late | slower as well, not calculated |
| Opening by hand | 31 to 64 N per jaw, no tool, slowly | drive friction and lead decide; add a hex on the screw end |
| Fragile part held at 10 N | gets about 19 N (closed) to 52 N (open) from the spring. A brake would keep 10 N | same |

- Do not rely on firmware: whether the AK45 driver stays awake is not known. The relay works with a dead driver, because the motor feeds the resistor through the diodes of its own power stage. **Bench test first**, hands clear; the diode path and motor constants are from data sheets. Add rubber stops.
- With the brake option the jaws stay where they are, but a trapped hand cannot be freed without 24 V.

## 5. If you take the brake
- Coil: 24 V for 200 ms (24 W), then 7 V (2.1 W). It bites about 30 ms after power loss; the grip is gone in about 21 ms. So the motor must stay alive about 50 ms: 0.3 J at 1.5 N m, about 2,600 uF from 24 to 18 V. Better: let it bite as soon as a part is held.
- Rotor play "under 1 degree" is 0.21 mm at the jaw, about 4 N of grip lost. Maker: for holding only, not for stopping motion.

## 6. For the shared board (same PCB and perfboard for both grippers, all through-hole)
| Part | Job |
|---|---|
| Changeover relay [G5LE-14 DC24][19], C$2.60, 14,576 in stock, lets go in 5 ms | common = motor +, normally open = 24 V in, normally closed = [3.3 ohm 10 W][20] (C$1.84, 86 in stock) to ground. Power gone or cable pulled: the motor brakes itself |
| Low-side transistor for the coil, gate fed from the 24 V input through a 12 V zener, 10 k to ground | relay lets go near 14 V. Flyback diode on the coil. On its own it may hold down to 2.4 V. Take coil and gate **before** the series diode |
| Spare low-side output + 47 ohm, 5 W or more (part not picked) | switch on above 26.5 V, off below 25.5: burns 15 W, peak need 9 W. Must work without the main loop (comparator or timer interrupt) |
| Series diode, about 1,000 uF after it, sense line before it | the capacitor alone cannot take the spring energy: that would need about 35,000 uF, and UR allows 8,000 |

- If the clamp is missing, limit closing to about 38 mm/s per jaw, 1.8 s (at 1.5 s it still reaches 36 V).
- Brake version of the same board: leave out relay and 3.3 ohm (bridge common to 24 V), fit 2,600 uF, use the spare output for the coil. Never fit both: the relay would drain the capacitor that must hold the grip until the brake bites.
- Wrong wiring to test for: 3.3 ohm on the normally open side shorts the 24 V input (7 A). Fuse the input.

## Not settled
Real friction, spring rate and life of the delivered parts, room with covers, AK45 behaviour on the relay and resistor, its real voltage ceiling (28 V is taken from older boards), start-up current into the capacitor, brake torque and life (seller figures). Moving-mass and finger-stiffness figures are assumed (0.25 kg, 20 N/mm).

Fatigue method: [Zimmerli limits][17] for springs without shot peening (241 and 379 MPa), Wahl factor, Goodman line. US$1 = C$1.4339. Prices without shipping or tax (brake shipping to Canada C$22.50).

[1]: https://www.mcmaster.com/9637K31/
[2]: https://www.aliexpress.com/item/1005006884648462.html
[3]: https://www.ato.com/1-nm-electromagnetic-power-off-brake
[4]: https://www.omc-stepperonline.com/dc-electromagnetic-brake-24v-2-0nm-283oz-in-for-nema-23-24-stepper-motor-swb-03
[5]: https://www.mcmaster.com/products/extension-springs/length~3/
[6]: https://www.mcmaster.com/products/constant-force-springs/
[7]: https://info.vulcanspring.com/hubfs/Vulcan_Spring_Design_Guide-1.pdf
[8]: https://www.mcmaster.com/products/torsion-springs/deflection-angle~360/
[9]: https://www.mcmaster.com/products/rotor-springs/
[10]: https://cdn.shopify.com/s/files/1/0049/4855/7914/files/GS_Gas_Springs.pdf
[12]: https://www.mcmaster.com/9657K517/
[13]: https://www.mcmaster.com/9657K536/
[17]: https://www.amesweb.info/MechanicalSprings/CompressionSpringFatigueDesign.aspx
[18]: https://www.mcmaster.com/9664K27/
[19]: https://www.digikey.ca/en/products/detail/aratas-formerly-omron-components/G5LE-14-DC24/280370
[20]: https://www.digikey.ca/en/products/detail/yageo/SQP10AJB-3R3/18723
