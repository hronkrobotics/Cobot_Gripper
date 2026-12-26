Study from December 2026. The final design differs, see [decisions](../decisions.md).

# Which guide for the jaws: MGN7, MGN9, MGN12 or 10 mm rods?

**Answer: rails, each jaw on its own rail. Pick two short MGN9C blocks per jaw, 40 mm apart, on a 150 mm rail.** One MGN12H per jaw is the simpler
second choice (heavier, 14 mm deeper). MGN7 is only strong enough as a pair and is weak against side knocks. Shared 10 mm rods work, but need a body
about 290 mm wide (limit 220) and weigh about 400 g more (300 g after the 6 x 40 web the rails need). All numbers are calculated ([`scripts/guides_checked.py`](scripts/guides_checked.py)); nothing was measured.

**In the final OLGA Rail** the pick stayed: two MGN9C blocks per jaw, 40 mm apart, on a 150 mm rail. The rails are not on a flat metal plate as assumed here. They stand on edge in the two printed shells. The fingertip then moves <!--=rail.give_grip_50N_mm-->0.21<!--/--> mm at 50 N of grip (whole hand, calculated).

Load: finger force x 85 mm lever = 8.5 N m at 100 N. "Tip" is one fingertip along the travel, jaws open.

| Guide per jaw | Static margin, 100 N grip | Same, 100 N sideways | Tip bend at 50 N: guide only | + 8 mm plate flat | + 6 x 40 web on edge | Tip play Z0 2 um / unmarked 8 / bad 15 | Mass, both jaws g | Rail mm | Two rails side by side mm |
|---|---|---|---|---|---|---|---|---|---|
| 1 x MGN7C | 0.3 FAILS | 0.6 | 0.917 | 1.075 | 0.929 | 0.025 / 0.101 / 0.189 | 66 | 105 | 36 |
| 1 x MGN7H | 0.6 FAILS | 0.9 | 0.235 | 0.394 | 0.248 | 0.016 / 0.062 / 0.117 | 91 | 115 | 36 |
| 2 x MGN7C at 25 | 3.7 | 1.1 | 0.041 | 0.200 | 0.054 | 0.009 / 0.035 / 0.066 | 97 | 130 | 36 |
| 2 x MGN7H at 33 | 7.6 | 1.8 | 0.015 | 0.174 | 0.028 | 0.006 / 0.025 / 0.047 | 144 | 145 | 36 |
| 1 x MGN9C | 0.9 FAILS | 1.4 | 0.329 | 0.488 | 0.342 | 0.018 / 0.072 / 0.135 | 124 | 110 | 42 |
| 1 x MGN9H | 2.2 | 2.3 | 0.087 | 0.246 | 0.100 | 0.011 / 0.045 / 0.085 | 151 | 120 | 42 |
| **2 x MGN9C at 40 (pick)** | **12.0** | 2.8 | **0.012** | 0.171 | **0.025** | 0.006 / 0.023 / 0.043 | 194 | 150 | 42 |
| 1 x MGN12H (second) | 4.3 | 4.5 | 0.066 | 0.225 | 0.079 | 0.010 / 0.042 / 0.079 | 269 | 130 | 56 |
| Two 10 mm rods shared, LM10UU at 35 | 4.5 | about 5 if rods are 40 apart in Y | 0.187 | rods are the frame | - | 0.019 / 0.058 / 0.146 (4 / 12 / 30 um) | 591 | 288 | - |
| Same, rod ends clamped in a rigid body (ideal) | 4.5 | same | 0.065 | - | - | same | 591 | 288 | - |
| Own pair of 10 mm rods per jaw | 4.5 | - | 0.052 | 0.211 | 0.065 | same | 616 | 154 | 4 rods to fit |
| Two 12 mm rods shared | 4.9 | - | 0.098 | rods are the frame | - | same | 767 | 290 | - |

## Four things that are easy to get wrong
- **The base plate counts.** On an 8 mm plate that lies flat, rails are only about as stiff as 10 mm rods (0.17 against 0.19 mm). The gain needs a web that stands on edge.
- **For the play of a pair the outermost balls count,** not the distance between the blocks: 40 + 18.9 mm.
- **Check the side load.** A pair of MGN7C has a margin of only 1.1 at 100 N from the side: a bump can dent it.
- **Bottom seals:** a 2025 US file of HIWIN shows them for MGN9, the [EU catalogue][H] only for sizes 12 and 15. Ask before you rely on them.

## The soft points
- **No preload class:** matters little for a pair. Even a bad 15 um block gives 0.043 mm at the tip, below the 0.1 mm "nice" goal. For one block it is up to 0.085 (9H) or 0.079 (12H). No measured data for cheap rails was found, so check each block with a dial gauge on a 100 mm arm.
- **Preload has a cost:** Z1 and "heavy" blocks drag more, which raises the smallest controlled force. No drag figure was found: measure it.
- **Plate:** HIWIN wants 0.035 mm per 200 flat for MGN9, half of that for Z1 or two rails on one face, so 0.0175. Skim both seats in one setting. A bowed plate makes a preloaded block bind.
- **On edge:** the finger moment becomes yaw for the block. HIWIN gives nearly the same moment limit, but prints stiffness only for the radial direction, so the 0.025 mm is less certain.
- **Offset rails:** 11 mm from rail to centre line gives 1.1 N m extra at 100 N (28 N per block in a pair). Small.
- **Dust:** both have end seals. Rails also collect chips in the screw holes. Point them away from the part and cover them. **Noise:** ball bushings on rods usually rattle more (judgement, no data).
- **Rods:** bore 0/-10 um on an h6 rod (0/-9) can end anywhere from a light squeeze to 10 um play, plus the fit of 8 bushings in their housing. Stiffness of LM10UU is a guess (20 N/um); it adds only 0.015 mm. Plus points: cheap, light on flatness, forgiving.

## What to buy (seen 2026-12-25; US$1 = C$1.4339; before shipping, tax and duty)
| Set for both jaws | Preload stated | Price | Stock | Link |
|---|---|---|---|---|
| **MGN9C pair, cheap:** 4 x 150 mm rail with one MGN9C, CNA/West3D. Move blocks over; 2 rails spare | "heavier than standard", no class | 4 x US$15.99 = 63.96 | available, no count | [West3D][W1] |
| Same with HoneyBadger, 440C | "medium-high custom", no class | 4 x US$19.99 = 79.96 | available | [Fabreeko][F1] |
| Berserker 200 mm rail with MGN9C (2) + 2 spare MGN9C blocks made for it. Rail is 50 mm too long | "tighter tolerance", no class | 2 x 20.00 + 2 x 8.99 = US$57.98 | available (150 mm sold out) | [rail][W2], [block][W3] |
| **MGN9C pair, class stated:** 2 x MGN9C2R155Z0C, two blocks on a 155 mm rail each | **Z0, 0 to 3 um** | 2 x US$107.40 = 214.80 | in stock, 3 to 7 days | [Lily][L1] |
| 2 rails 150 + 4 MGN9C, sold as HIWIN | not stated | C$142.68 = US$99.50 + C$14.31 post | 999 | [AliExpress](https://www.aliexpress.com/item/1005008351739767.html) |
| 1 rail 150 + 1 MGN9C, sold as HIWIN | **Z1 in the title** | C$70.38 = US$49.08 each | 40 | [AliExpress](https://www.aliexpress.com/item/1005009177686769.html) |
| MGN12H: 2 x Berserker 170 mm | none | 2 x US$18.99 = 37.98 | available | [West3D][W4] |
| MGN12H: 2 x MGN12H1R145Z0C | Z0 | 2 x US$83.66 = 167.32 | in stock | [Lily][L2] |
| MGN9H: 2 x 150 mm, class H | "heavier than standard" | 2 x US$18.99 = 37.98 | available | [West3D](https://west3d.com/products/west3d-printing-mgn9h-1r-300-350-400-linear-rails-with-carriages-cna) |
| MGN7H: 4 x 150 mm, class H | "heavier than standard" | 4 x US$14.99 = 59.96 | available | [West3D](https://west3d.com/products/west3d-printing-mgn7h-1r-150-linear-rails-with-carriages-cna) |
| 10 mm rods: 2 x 300 mm + 8 LM10UU | rod tolerance printed as +/-0.5 mm, not h6 | C$28.54 + 47.57 = US$53.08 | available | [rods][B1], [bushings][B2] |

- **DigiKey: nothing.** Web search still shows HIWIN MGN blocks from a marketplace seller with stock; the four pages opened all say "no longer available at DigiKey".
- Moving blocks between rails is normal for loose-tolerance sets, but no seller confirms the preload afterwards. Ask West3D for two rails with two blocks each before buying four. Never let a block leave the rail without a dummy rail: the balls can fall out.
- HIWIN names on AliExpress are the sellers' claims. West3D and Fabreeko show a Canada option; shipping cost appears only at checkout, not checked. For Lily, delivery to Canada was not checked. McMaster is far dearer (US$398.54 for two 155 mm rails and four short carriages).

Data: [HIWIN EU catalogue][H] (loads, stiffness, flatness), [LM10UU maker shop table](https://hc-maschinentechnik.de/LM-bearing-10-mm) (372 / 549 N, 29.5 g, bore +0/-0.01, h6 shaft), [THK LM table](https://tech.thk.com/en/products/pdf/en_a04_044.pdf) (LM10UU 373 / 549 N, LM12UU 412 / 598 N; read as a search extract, the file would not open).
THK lists the newer LM10UU at RS as 860 / 1370 N, so 549 N is on the safe side.

[H]: https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf
[W1]: https://west3d.com/products/west3d-printing-mgn9c-1r-150-linear-rails-with-carriages
[W2]: https://west3d.com/products/berserker-mgn9c-linear-rails-viking-skis-with-carriages
[W3]: https://west3d.com/products/berserker-linear-rail-carriages
[W4]: https://west3d.com/products/berserker-mgn12h-1r-300-350-400-linear-rails-viking-skis-with-carriages
[F1]: https://fabreeko.com/products/honeybadger-mgn9c-stainless-steel-rails
[L1]: https://www.lily-bearing.com/products/mgn9c2r155z0c/
[L2]: https://www.lily-bearing.com/products/mgn12h1r145z0c/
[B1]: https://bearingscanada.com/products/10mm-300mm-chrome-linear-rail-rods
[B2]: https://bearingscanada.com/products/lm10uu-linear-bearing-set-eight-pieces-10mm-bore-1
