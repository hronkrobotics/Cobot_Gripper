# Fasteners: workshop table

2026-12-25. Sizes in mm, torques in N m. Values come from standards and maker pages (links below) or are calculated. Nothing was measured by us.
Models, part numbers and prices: `python bought_fasteners.py list`. Make any size: `python bought_fasteners.py m4x14_cap`.

## Heads, keys and holes

| Thread | Cap head d x h (key) | Low head d x h (key) | Countersunk head d x h (key) | Nut across flats, nyloc height | Hole, close / normal | Countersink 90 degrees: width at the surface, depth to the normal hole |
|---|---|---|---|---|---|---|
| M2.5 | 4.5 x 2.5 (2) | none | 5 x 1.5 (1.5) | 5, none | 2.7 / 2.9 | 5.7, 1.4 |
| M3 | 5.5 x 3 (2.5) | 5.5 x 2 (2) | 6 x 1.7 (2) | 5.5, 4 | 3.2 / 3.4 | 6.6, 1.6 |
| M4 | 7 x 4 (3) | 7 x 2.8 (2.5) | 8 x 2.3 (2.5) | 7, 5 | 4.3 / 4.5 | 8.8, 2.15 |
| M5 | 8.5 x 5 (4) | 8.5 x 3.5 (3) | 10 x 2.8 (3) | 8, 5 | 5.3 / 5.5 | 10.8, 2.65 |
| M6 | 10 x 6 (5) | 10 x 4 (4) | 12 x 3.3 (4) | 10, 6 | 6.4 / 6.6 | 12.8, 3.1 |
| M8 | 13 x 8 (6) | 13 x 5 (5) | 16 x 4.4 (5) | 13, 8 | 8.4 / 9 | 17, 4.0 |

- Printed holes: use the normal size. Drilled metal plates: close or normal. The M5 axle holes of the arm gripper are a special case, see [pivots](../../docs/studies/pivots.md).
- The countersink widths are ours (calculated). The head has a short straight rim, 0.2 to 0.4 high. The width counts it in, so the head sits 0.1 below the surface.
- The countersunk heads are the size McMaster sells (made to DIN 7991 and ISO 10642). Heads from other shops can be a little wider and up to 0.5 higher. Measure them first.
- Cap heads with a knurl may be up to 0.18 (M2.5, M3), 0.22 (M4 to M6) or 0.27 (M8) wider than the table. Leave room for that in a counterbore.
- M2.5 x 8 and x 10 cap screws: take 91290A102 and A103 (2 mm key). 91290A006 and A007 look the same but need a 1.5 mm key.
- Dowel pins have a chamfer and a dome on one end and only a dome on the other. The full diameter is shorter than the pin by about half the diameter. Push the chamfered end in first.

## Heat-set inserts in PET-CF

| Thread | Insert | Outside x length | Hole, 94459A series | Least plastic thickness |
|---|---|---|---|---|
| M2.5 | [94459A768](https://www.mcmaster.com/94459A768/) | 4.72 x 3.99 | 4.0 | 4.75 |
| M3 | [94459A130](https://www.mcmaster.com/94459A130/) | 4.7 x 4.3 | 4.0 | 5.1 |
| M4 | [94459A150](https://www.mcmaster.com/94459A150/) | 6.3 x 4.7 | 5.6 | 5.5 |
| M5 | [94459A775](https://www.mcmaster.com/94459A775/) | 7.11 x 7.87 | 6.4 | 8.64 |

- The hole is the largest one McMaster allows for plastic in general. There is no maker figure for PET-CF. Print a small test block first.
- If the screw is longer than the insert, make the hole deeper.
- Cheaper inserts have other outside sizes. Measure them and change the hole.

## Tightening torque and thread length

| Thread | Steel, 8.8 | Steel, 12.9 | Into an aluminum thread | Thread length in 6061-T6, 8.8 screw | Thread length in 6061-T6, 12.9 screw |
|---|---|---|---|---|---|
| M2.5 | not in the table | not in the table | about 0.5 | 4 | 5.5 |
| M3 | 1.15 | 1.97 | 0.98 | 4.5 | 6.5 |
| M4 | 2.64 | 4.55 | 2.06 | 6 | 8 |
| M5 | 5.2 | 9 | 4.41 | 7.5 | 10 |
| M6 | 9 | 15.4 | 6.86 | 8.5 | 12 |
| M8 | 21.5 | 37.5 | 14.7 | 11 | 15.5 |

- Steel columns: [Beckhoff](https://infosys.beckhoff.com/content/1033/ag3400_ba/9188670859.html), calculated by them after VDI 2230 for friction 0.10 and 90 % of yield. They are upper values for a normal cap head.
- Aluminum column: [THK](https://www.thk.com/eu/en/products/lm_guide/maintenance/0004/), for rail screws in an aluminum base. THK does not name the screw class. M2.5 is our estimate between their M2.3 (0.39) and M2.6 (0.59).
- Thread length: calculated so that the screw breaks before the aluminum thread strips. Two pitches are included for the lead-in. Basis: 207 MPa shear strength of 6061-T6 (typical value). Short rule: 1.5 x the thread for 8.8, 2 x the thread for 12.9.
- Low, countersunk and button heads have small keys and thin heads. Stay below the 8.8 column.
- The nyloc nuts in our list are class 8. With a 12.9 screw the nut is the weak part, so use the 8.8 column.
- Heat-set inserts: McMaster gives no torque. Tighten by hand, with a short key.
- Below 5 mm of thread in aluminum, do not use a 12.9 screw at full torque.

## M5 axle screws (class 12.9)

Our bolts have 22 mm of thread at least. "Plain for sure" is the length under the head that is certainly smooth. "Thread from" is where full thread certainly starts, so the nut must sit at or after this point.

| Screw | Plain for sure | Thread from | Thread length |
|---|---|---|---|
| M5 x 35 | 9 | 13 | 22 |
| M5 x 45 | 19 | 23 | 22 |
| M5 x 60 | 34 | 38 | 22 |

- Calculated with the ISO 4762 rule: thread from = length minus 22, plain = that minus 5 pitches. The ISO size table ends at 50 mm for M5. McMaster gives the 22 mm as a minimum, so measure one screw of each pack first.
- The arm axle needs 32.5 mm of plain shank and has its nut at 39 mm. The M5 x 60 fits this. It is then cut to 46 mm, so about 8 mm of thread is left.
- Do not buy 91290A197, A198 or A199. They are threaded up to the head.
- The smooth part may be 4.82 to 5.00 mm thick (ISO 4762). The model is drawn at 5.00.

## Sources
- Cross-check of the size tables, December 2026: [Westfield, cap](https://westfieldfasteners.co.uk/Standards/ScrewBolt-SHCap-M.html), [Westfield, countersunk](https://westfieldfasteners.co.uk/Standards/ScrewBolt-SHCsk-M.html), [fasten.it, cap](https://fasten.it/norms/norm/din_en_iso_4762), [fasten.it, DIN 7991](https://fasten.it/norms/norm/din_7991). Dowel ends: [91595A104](https://www.mcmaster.com/91595A104/).
- Head, key and nut sizes, fasteners.eu: [ISO 4762](https://www.fasteners.eu/standards/ISO/4762/), [ISO 10642](https://www.fasteners.eu/standards/ISO/10642/), [DIN 7984](https://www.fasteners.eu/standards/DIN/7984/), [ISO 7380](https://www.fasteners.eu/standards/ISO/7380/), [ISO 4026](https://www.fasteners.eu/standards/ISO/4026/), [DIN 985](https://www.fasteners.eu/standards/DIN/985/), [ISO 4032](https://www.fasteners.eu/standards/ISO/4032/), [ISO 7089](https://www.fasteners.eu/standards/ISO/7089/), [ISO 8734](https://www.fasteners.eu/standards/ISO/8734/). M2.5 countersunk: [91294A035](https://www.mcmaster.com/91294A035/).
- Holes: ISO 273 values as listed in the open bd_warehouse tables. M2.5 to M6 agree with a [supplier chart](https://www.albanycountyfasteners.com/media/6b/b8/g0/1764944339/clearance-hole-chart.pdf), read only as a search result.
- Shear strength of 6061-T6: read in search results that quote ASM data, the page itself could not be opened.
