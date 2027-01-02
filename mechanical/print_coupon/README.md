# Test coupon

One small print that shows how the holes, seats, grooves, inserts and glue joints of the hand really come out on your printer. Print it before anything else, once for every printer, nozzle and plastic.

> **Status: ready to print.** Times and grams come from the slicer. Loads are calculated.

| Print this | When you build | Black PET-CF | Orange TPU, extra plate |
|---|---|---|---|
| **Coupon Link** | OLGA Link | 1 h 04, 13 g | 15 min, 1 g |
| **Coupon Rail** | OLGA Rail | 49 min, 10 g | 15 min, 1 g |
| **Coupon Iris** | OLGA Iris | 1 h 21, 18 g | 23 min, 2 g |

<!-- source: link/print/PLATES.md, rail/print/PLATES.md and iris/print/PLATES.md in this folder -->

Every piece with a number is cut out of the real part, in the same position on the print bed. If a piece fits, the real part should fit too. The rows of holes have sizes on them, they show how far your printer is off.

**All about printing:** [PRINT.md](../PRINT.md) · **Settings:** [print_settings](../print_settings/README.md)

## Print it

1. Open the black plate in Flash Studio. It is made for the Flashforge Adventurer 5M: [Coupon Link](link/print/plates/plate_1_PET-CF_0.4.3mf), [Coupon Rail](rail/print/plates/plate_1_PET-CF_0.4.3mf) or [Coupon Iris](iris/print/plates/plate_1_PET-CF_0.4.3mf). The settings are inside: strong print, 0.4 nozzle, 0.2 mm layers, solid, no supports, no brim.
2. Use the same printer, nozzle and spool as for the real parts. Dry the filament first. Do not turn the pieces and do not change their size.
3. If you like, print the TPU plate too. It is made for the Bambu Lab A1, open it in Bambu Studio ([Link](link/print/plates/plate_2_TPU_95A_0.4.3mf), [Rail](rail/print/plates/plate_2_TPU_95A_0.4.3mf), [Iris](iris/print/plates/plate_2_TPU_95A_0.4.3mf)). On Link and Rail you need it for numbers 2 and 4, and the USB Flap on it is the real part: keep it for the hand. On the Iris it is a short piece of a soft finger.
4. Let everything cool down before you measure. Cut off the thin threads and the edge at the bed, as you will do on the real parts.

Another printer or slicer, also for TPU on a Flashforge: take the STL files from [link/print/stl](link/print/stl), [rail/print/stl](rail/print/stl) or [iris/print/stl](iris/print/stl) and put all pieces of one plastic on one plate. They already lie the right way up. Settings: 0.4 nozzle, 0.2 mm layers, 100 percent filled, no supports.

## What you need

Take the parts from the parts list of your hand. Glued parts and inserts are used up, so order these few extra.

| | Coupon Link | Coupon Rail | Coupon Iris |
|---|---|---|---|
| Used up | 1 bearing 688-2RS, 1 pin 8 x 24, 1 Foot Strip, 2 M3 inserts | 1 Foot Strip, 5 M3 inserts | 1 Foot Strip, 1 M3 insert, 1 long M4 insert |
| Only to try | 1 bearing 695-2RS, 1 pin 5 x 36, 1 flange nut M5, M3 and M5 screws | 1 rail MGN9, 1 dowel pin 3 x 12, 1 M3 nut, M3 screws, 1 screw M2 x 6, both springs, 1 metal Jaw | 1 bearing 6805, 1 bearing 6802, 1 wave washer, 1 steel core M6 x 60, 1 side screw M4 x 10, 1 large M4 washer (12 mm outside), an M3 screw, 1 screw M2 x 6 |

**The Foot Strip and the Jaw come with the metal parts,** and you order those after this test. Try their pieces later, all others now.

Tools: caliper, soldering iron with insert tips, flat steel bar, slow two-part epoxy, sandpaper 120, alcohol, strong cord, a bucket of 10 liters, a luggage scale, one wood screw 4 mm with a washer, one M5 washer, two pieces of wood, eye protection.

## 1. Find your number

Do this first. It takes two minutes and tells you if the slicer needs a correction.

Push the part in **with one finger, no force**. Start at the smallest size. Your number is the first hole that takes it.

**Coupon Link and Coupon Iris:** try a bearing in the flat rings. Link: the 688, 16.00 outside, the hand has 16.10. Iris: the 6802, 24.00 outside, the hand has 24.10. Hold the ring only lightly, it is thin and gives way.

| First ring that takes the bearing, Link | Iris | What it means | X-Y hole compensation |
|---|---|---|---|
| 16.05 | 24.05 | Your holes are right | 0, change nothing |
| 16.10 | 24.10 | Holes about 0.05 too small. The bearing goes in, but it has almost no room | 0.03 |
| 16.15 | 24.15 | Holes about 0.10 too small | 0.05 |
| 16.20 | 24.20 | About 0.15 too small | 0.08 |
| 16.25 | 24.25 | About 0.20 too small | 0.10 |
| none | none | More than 0.20 too small | 0.12, and print the coupon again |

**Coupon Rail:** try the 3 mm dowel pin in the small tubes. The smallest, 2.95, stands beside number 2, the largest is 3.25. The hand has 3.00, there the pin shall need a light press. So on a perfect print the first tube without force is 3.05.

| First tube that takes the pin | What it means | X-Y hole compensation |
|---|---|---|
| 2.95 to 3.10 | Your holes are right | 0, change nothing |
| 3.15 | Holes about 0.10 too small | 0.05 |
| 3.20 | About 0.15 too small | 0.08 |
| 3.25 or none | About 0.20 too small, or more | 0.10, and drill the dowel holes with a 3.0 mm drill, by hand |

Small holes shrink more than large ones. So on the Rail also measure a large size before you correct: the groove of number 5 is drawn 9.25 wide. If it is right and only the tubes are too tight, leave the slicer alone and drill the four dowel holes.

**Bearing falls into the smallest ring and rattles?** Your holes are too big. Check the flow and the filament profile first. A negative value makes holes smaller.

### Type it into the slicer

> **The trap:** the value works on every side of the hole. The diameter changes by **twice** the value. 0.05 makes a hole 0.10 mm bigger. We checked this in the sliced file of the coupon: 0.05 made all round holes 0.10 bigger.

| Slicer | Where | Sign |
|---|---|---|
| Flash Studio, OrcaSlicer, Bambu Studio | Process, Quality, **X-Y hole compensation** | plus = bigger holes |
| Cura | Walls, **Hole Horizontal Expansion** | plus = bigger holes |
| PrusaSlicer | Print settings, Advanced, **XY Size Compensation** | minus = bigger holes, but it makes the outside smaller by the same amount |

Only the way of Flash Studio is checked by us, in the sliced file, not on a print. Cura and PrusaSlicer are written from what we know of these programs, so compare one hole before you print a shell.

To keep the value for every plate, write it into the files `Gripper strong 0.20 @AD5M 0.4.json` and `Gripper light 0.20 @AD5M 0.4.json` in [print_settings/process](../print_settings/process), for example `"xy_hole_compensation": "0.05"`. Then run `printing.py` again for the hand and for the coupon.

Print the coupon once more with the value. The second time the bearing must go into one of the two smallest rings, the dowel pin into 3.10 or smaller. Then keep the value. Do not add a correction in the drawings as well.

### What it does not help

- **Holes that lie on their side.** Link: 4, 5, 6, 7, 13 and the row 8.10 to 8.25. Rail: 4, 9, 10. The Iris has none. Drill or sand them. The hole in the arms is 8.15, that is number 13. If the 8 mm pin first goes into 8.20 or 8.25 of the row, or into none, run an 8 mm drill through the holes of the arms.
- **Slots that are open at one side.** Link and Rail: 2 and 3. Link: 8 and 9. Iris: 4 and 11. Use a file or sandpaper.
- **The groove of Rail number 5** is open in the coupon but closed at both ends in the real shell. There it does get wider, by twice the value. With 0.10 the rail has 0.45 mm of play instead of 0.25. So do not go above 0.10.

## 2. Coupon Link: try every piece

![Coupon Link with all pieces and their numbers](coupon_link.jpg)

"From behind" means: the hole is on the side that you do not see in the picture.

| No. | Cut out of | Put in | Good | Too tight | Too loose |
|---|---|---|---|---|---|
| 1 | Hard Finger, key | Number 8, and later the knuckle | Slides in without force, hardly moves sideways | Sand both sides of the key | More than 0.3 play: the finger can stand crooked. Check the outside sizes of the print |
| 2 | Hard Finger, groove for the soft pad | The orange pad end, from the open side | Slides in by hand, cannot be pulled off | Clean the corners with a knife | Falls out: print the pad again, a little hotter or slower |
| 3 | Front Shell, foot | A Foot Strip, dry | Lies flat, flush or up to 0.1 mm deep, 0.1 mm of air round it | Sand the edge of the strip | Fine up to 0.3, the glue fills it |
| 4 | Back Shell, beside the USB window | The round foot of the USB Flap | Clicks in, holds when you pull lightly, lies flush | Widen it with a 3.5 mm drill, only 2 mm deep | Slips out: one drop of super glue |
| 5 | Outer Arm, tip | Bearing 695, from behind | Goes in with the thumb to the stop, turns freely | Sand the roof of the hole, it sags a little. Never use a hammer | Rattles: fine up to 0.2, the glue fills it |
| 6 | Knuckle Seat, slot for the nut | M5 flange nut, flange toward the side with the small hole, then an M5 x 16 with a stack of washers, 9 to 10 mm high | The nut snaps in behind two small ribs and cannot turn. The screw holds 0.55 N m | File the sides of the slot | The nut turns: a drop of super glue on one side of it |
| 7 | Rear Door, lug | M3 insert, from behind. **Only 0.8 mm of plastic behind it** | See part 5 | | |
| 8 | Knuckle Seat, key slot | Number 1 | As number 1 | File the slot | As number 1 |
| 9 | Back Shell, socket | Number 10, upside down | Goes in with firm thumbs, three small ribs hold it without play | Scrape the ribs lower with a knife | Wobbles: the shells are not centered. Tell us |
| 10 | Front Shell, post | M3 insert, then see number 9 | See part 5 | | |
| 11 | Knuckle Seat, pin hole | Pin 5 x 36 | Slides through with a light push, no rattle | Turn a 5.0 mm drill through by hand | Rattles: more than 0.1 play is seen at the fingertips |
| 12 | Front Shell, bearing seat | Bearing 688, dry | Drops in to the stop, turns freely | Use the table in part 1 | Rattles: see part 1 |
| 13 | Outer Arm, hub | Pin 8 x 24, dry | Goes in with the fingers | Turn an 8 mm drill through by hand | Fine up to 0.25, the glue fills it |

## 3. Coupon Rail: try every piece

![Coupon Rail with all pieces and their numbers](coupon_rail.jpg)

| No. | Cut out of | Put in | Good | Too tight | Too loose |
|---|---|---|---|---|---|
| 1 | Hard Finger, key | The groove of the metal Jaw | Slides in without force, hardly moves sideways | Sand both sides of the key | More than 0.3 play: the finger can stand crooked. Check the outside sizes of the print |
| 2 | Hard Finger, groove for the soft pad | The orange pad end, from the open side | Slides in by hand, cannot be pulled off | Clean the corners with a knife | Falls out: print the pad again, a little hotter or slower |
| 3 | Front Shell, foot | A Foot Strip, dry | Lies flat, flush or up to 0.1 mm deep, 0.1 mm of air round it | Sand the edge of the strip | Fine up to 0.3, the glue fills it |
| 4 | Back Shell, beside the USB window | The round foot of the USB Flap | Clicks in, holds when you pull lightly, lies flush | Widen it with a 3.5 mm drill, only 2 mm deep | Slips out: one drop of super glue |
| 5 | Front Shell, rail groove | The rail, then two M3 inserts. **Only 1.4 mm of plastic behind them, that is the smooth front of the hand** | The rail lies flat and moves 0.1 to 0.3 mm sideways. Inserts: see part 5 | Scrape the walls of the groove | More than 0.4: the rail can stand crooked, use a ruler when you screw it on |
| 6 | Front Shell, slot for a nut | M3 nut, a point first, so that two flat sides lie on the side walls | Clicks past two small ribs and stays in when you shake it. An M3 screw from the side catches it | Scrape the ribs | Falls out: a small drop of super glue on the edge |
| 7 | Front Shell, dowel hole | Dowel pin 3 x 12 | Goes in half with a light press, does not fall out | Turn a 3.0 mm drill in by hand, 6 mm deep | Falls out: one drop of epoxy in one of the two shells |
| 8 | Front Shell, column | M3 insert | See part 5 | | |
| 9 | Nose | M3 insert, from behind. The hole lies on its side | See part 5 | | |
| 10 | Back Shell, post for the board | Screw M2 x 6, from behind | Cuts its own thread, gets tight and holds. Stop when the head touches | Splits the post: open the hole with a 1.8 mm drill | Turns on and on: use a drop of super glue, let it dry, screw in again |
| Spring Plug | The whole part, four are in the hand | M3 insert into the flat end, then the springs: thick one outside, thin one inside | The springs screw on by hand and do not slip off | Clean the thread with a small file | A spring slips off by hand: do not use the plug |

## 4. Coupon Iris: try every piece

![Coupon Iris with all pieces and their numbers](coupon_iris.jpg)

"From below" means: the hole is on the side that lay on the print bed.

| No. | Cut out of | Put in | Good | Too tight | Too loose |
|---|---|---|---|---|---|
| 1 | Crown, seat of a big bearing | Bearing 6805, dry | Drops in to the stop, turns freely | Use the table in part 1 | Fine up to 0.2, the glue fills it |
| 2 | Body, seat of a small bearing | From below: the wave washer, then bearing 6802 | You can press the bearing down with a finger, and it comes up again by itself | Use the table in part 1 | More than 0.2: the fingertips get more play |
| 3 | Arm, neck with three ribs | Push it through bearing 6805 | Slides through by hand | Sand the round neck, not the ribs | Fine up to 0.1 |
| 4 | Sector, three grooves | Lay it on number 3, grooves down | The ribs drop in, and only one way round. It may turn by one degree, a screw clamps it later | Clean the grooves with a knife | Turns more than two degrees: check the outside sizes of the print |
| 5 | Sector, lower end | Push it into bearing 6802 | Slides in by hand to the collar | Sand the thin end | Fine up to 0.1 |
| 6 | Sector, five teeth | A caliper over all five, its jaws flat on the outer two teeth | 20.4 to 20.65 mm | More than 20.7: the teeth can jam. Set X-Y contour compensation to -0.05 and print it again | Less than 20.3: it works, with more play |
| 7 | Arm, socket of a finger | From below: a steel core M6 x 60 | Slides in by hand to the floor and does not turn | File the six sides | Fine, a screw clamps it later |
| 8 | Body, boss below the crown | From below: the long M4 insert | See part 5 | | |
| 9 | Body, plate above the motor | M3 insert | See part 5 | | |
| 10 | Body, post for the board | Screw M2 x 6 | Cuts its own thread, gets tight and holds. Stop when the head touches | Splits the post: open the hole with a 1.8 mm drill | Turns on and on: use a drop of super glue, let it dry, screw in again |
| 11 | Body, foot | A Foot Strip, dry | Lies flat, flush or up to 0.1 mm deep | Sand the edge of the strip | Fine up to 0.3, the glue fills it |
| Orange ring | End of a Finger Sleeve | A steel core M6 x 60 | Needs a firm push and does not slide off | Lay it in hot water for a minute | Slides off: print it a little hotter or slower |

## 5. Practice the inserts

An insert is a brass thread that you melt into the plastic. Practice here, a shell costs hours.

1. Iron at 250 °C or less, 240 °C for Rail and Iris. Clean tip.
2. Lay the piece with its flat outside on a cold, thick metal plate. Some holes lie on their side: Link 7, Rail 9. Turn the strip so that the hole looks up and hold it in a vise, so that you press straight down.
3. Let the brass sink in by its own heat. Stop 0.2 mm before it is flush.
4. Press a cold flat steel bar on it until the plastic is hard.
5. Wait five minutes, then check.

Best order for the Link: 10, 7. For the Rail: 8, Spring Plug, 9, then both in 5. For the Iris: 9, then 8.

**Number 8 of the Iris is special.** The long insert ends 3.3 mm below the top, where the cone ends. In the hand a screw pulls it straight out of the plastic, and nothing lies on it. Test it the same way: lay the large M4 washer on top, put a side screw M4 x 10 through it and tighten it with 0.5 N m. The insert must not come up.

| Look at | Good | Bad, and why |
|---|---|---|
| Height, with a steel ruler | Flush or up to 0.1 mm deep | Stands out: it keeps two parts apart, and under a rail it bends the rail. Press sooner with the cold bar |
| The other side: outside of Rail 5, back of Link 7 | Flat. You feel nothing with a fingernail and see no shine | A bump or a shiny spot: too hot, too long or pushed too deep |
| Straight, with a long M3 screw | The screw stands square. 30 mm above the piece it leans less than 1 mm | Leans more: melt it again at once and set it straight |
| Hole | Clean thread, a screw turns in by hand | Plastic in the thread: pushed too deep. Clean it with a screw |
| Torque, with a normal washer under the head, flat on the brass | M3 holds 0.4 N m, the insert does not turn | It turns: too hot or crooked |
| Pull, see below | Holds 10 kg for one minute and does not move | It creeps out: hole too big or plastic burnt |

**Pull test:** screw a hook or a screw with a loop of cord into the insert, at least five turns. Hold the piece in a vise or with a clamp and pull straight with the luggage scale to 10 kg (100 N). This is more than the springs of the Rail ever pull on a Spring Plug (60 N). We expect about 630 N before a good M3 insert comes out. That is a guess, nobody has measured it yet. So 10 kg only finds bad inserts, it does not show the limit.

A tightened screw pulls much harder than 10 kg, about 670 N at 0.4 N m. In the hand this is no problem where the screwed part lies on the brass and holds it down. So for the torque test use a washer with a hole that is **smaller than the insert**, a normal M3 washer. With a larger hole the screw pulls the insert out.

**Numbers 9 and 10 together, Link:** push the post into the socket. Put an M3 screw with a washer through the small hole of the socket and tighten it with 0.2 N m, as in the hand. The post must sit without play and the insert must stay.

## 6. Glue test

The glue must hold twice the highest load that we calculated for the hand. The coupon has the same gap and the same surfaces, so use the same glue: slow two-part epoxy.

**Glue all pieces on the same day:**

1. Roughen both faces with sandpaper 120, wipe them with alcohol, let them dry.
2. **Pin in 13 (Link):** thin film in the hole and on the pin. Push the pin in from the front, that is the side without the wall, until it stops at the small block behind the hole. 16 mm stand out in front. Wipe off the glue that comes out.
3. **Bearing in 12 (Link):** thin film on the outer ring only. Push it down to the stop. Turn it after one minute. A drop of glue inside ruins it, that is worth practicing too.
4. **Foot Strip in 3 (Link and Rail) or 11 (Iris):** thin film in the pocket. Slide one end of the strip in, but **leave 1 mm of air at the end of the pocket**: put a piece of cardboard, 1 mm thick, there first. Then only the flat side is glued and 3.5 mm of the strip hold the load.
5. Wait as long as for the hand: do not touch it for 24 hours, load it after 72 hours.

**Then load it.** Wear eye protection, keep your feet away and hang the weight only a few centimeters above the floor. The pictures above show each test from the side. The load is always the same: **one full bucket of 10 liters, 10 kg**.

| Joint | How | Why this load |
|---|---|---|
| Pin in 13 | Lay the piece on its side, the wall with the screw hole flat on a board, front flush with the edge of the board. One wood screw 4 mm with a washer holds it. The pin points over the edge. Hang the cord **2 mm from the end of the pin** | The highest pressure in an arm is 10.5 N/mm2, at 100 N grip. The short piece and the long lever give twice as much, 22 N/mm2 |
| Foot Strip in 3 or 11 | Lay the plate over a gap of 13 mm between two boards, strip down. Cord through the hole of the strip | With 100 N sideways on one fingertip, a side screw of the Rail pulls with up to 310 N on 206 mm2, that is 1.5 N/mm2. Here 3.5 x 9.4 = 33 mm2 are glued, so 98 N give 3.0 N/mm2, twice as much. The Link has 189 N, the Iris about 140 N |
| Bearing in 12 | Lay the two tabs over a gap of 21 mm, bearing down. Cord through the bearing, with the M5 washer (10 mm) as a stop on the upper side, on the inner ring | 100 N sideways on a fingertip push each bearing with 50 N along its axis. 98 N on 16 x 3.14 x 5 = 251 mm2 are 0.39 N/mm2, twice as much |

<!-- source: 10.5 N/mm2: mechanical/link/calc.py. 310 N, 189 N and 50 N: mechanical/rail/fem_body.py and mechanical/link/fem_body.py. 140 N: 100 N x 165 mm over the long edge of the foot, 36 mm from the middle, two screws at 48 mm and two at 24 mm. Pressure in the pin hole: F / (8 x 8) x (1 + 6 x 18 / 8), 18 = middle of the hole to the cord -->

Not twice as much: if a robot pushes 200 N on one finger of the Link, a crash, its side screw gets 369 N. The test then still has a factor of 1.7. The bearing is tested only along its axis. The force across it is higher, but it presses the glue together.

Leave the load on for ten minutes.

- **Good:** nothing moves, no crack, no white line at the edge of the glue. The bearing still turns.
- **Glue comes off the metal and is smooth:** not rough or not clean enough.
- **Glue comes off the plastic:** sand the plastic more. If it happens again, try another epoxy.
- **Glue is soft:** mixed wrong or not cured. Weigh both parts.
- **The plastic breaks and the glue holds:** look at the broken face. Layers that part cleanly mean the print was too cold or the filament was wet.

On Rail and Iris only the Foot Strips need this test. Do not hang more than this on the pieces. The small pieces are not made for it.

## Not on the coupon, and why

| Left out | Why |
|---|---|
| Hex sleeves for the lever plate, Link | The same kind of lying hole as 13, with more play. Try one sleeve in the real arm before you mix the glue |
| Inserts for the motor plate, Link | Same hole as 10, with much more plastic around it |
| Spring Post and Spring Tube, Link | They slide with a lot of play. Put the two real parts together by hand before the spring goes in |
| M2 screw, Link | The Link has none, its board slides in |
| Door, parting line of the shells, deck of the Rail | 0.1 to 0.3 mm of play, a file corrects them on the real part |
| Guards, grommet, caps, rubber stops, and on the Iris also the USB Flap and the Stop Pads | Soft, they fit in any case |
| Long parts that bend up at the corners | A small coupon cannot show it. Look at the first shell on a flat table |

The groove of the rail is only 30 mm long here. It does not show if the full 151 mm are straight.

## Write it down

| Date | Printer, nozzle | Filament | First ring or tube | Hole compensation | First pin hole (8 mm) | Numbers that did not fit | Inserts good / bad | Glue: 3, 11, 12, 13 |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |
| | | | | | | | | |

## Make the files again

The pieces are cut out of the part scripts of the hands by [coupon.py](coupon.py). After a change in a hand run this once:

    python mechanical/cadkit/printing.py print_coupon/link
    python mechanical/cadkit/printing.py print_coupon/rail
    python mechanical/cadkit/printing.py print_coupon/iris

This prints the size of every hole in the pieces and warns when a bought part does not fit:

    python mechanical/print_coupon/coupon.py link
    python mechanical/print_coupon/coupon.py rail
    python mechanical/print_coupon/coupon.py iris

This makes the three pictures again, it needs Blender as described in [photo.py](../cadkit/photo.py):

    python mechanical/print_coupon/coupon.py link picture
    python mechanical/print_coupon/coupon.py rail picture
    python mechanical/print_coupon/coupon.py iris picture
