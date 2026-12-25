# Test plan for the real gripper

**Nothing on this page has been done yet.** The gripper is designed, not built. Every "expected" value is simulated or calculated for the standard settings: DRV8825 at 1.2 A peak, motor 1.7 A and 0.35 N m, 24 V, stiff fingers. Do the tests in this order, write the results into the [table at the end](#results) and keep the log files.

## You need

| Tool | For |
|---|---|
| calipers, 150 mm | opening |
| push force gauge, 50 N, with peak hold | force. A flat kitchen scale also works, see [test 8](#8-force) |
| multimeter | Vref, supply voltage and current |
| thermometer that can touch the motor | temperature |
| hard block with parallel sides, about 50 mm wide | force, grips |
| foam block, 5 mm plate | grips |
| USB cable or adapter with the 5 V wire cut | typing with the 24 V on, see the [README](README.md#usb-cable) |
| 24 V supply with a current limit | first tests on the bench, before the gripper goes on a robot |

Safety: set the current limit of the supply to 1 A. With the 24 V on, keep your fingers out and move parts with pliers. Never plug or unplug the motor or the encoder with the 24 V on.

## Keep a log

In VS Code click the `>_` icon in the bar at the bottom and type:

    pio device monitor -f log2file

Everything on the screen also goes into `logs/device-monitor-<date>-<time>.log`. Make a new log for every test run. This splits a log into two CSV files, samples and moves, for a spreadsheet:

    python tools/split_log.py logs/device-monitor-<date>-<time>.log

The `cobot-gripper` tool in `software/host` is made for the grippers with the AK45-10 motor. It does not read these logs.

## Tests

### 1. Board without 24 V

1. Connect USB, type `version`, then `status`.
2. Turn the release wheel by a quarter turn, type `status` again.

Expected: supply near 0 V, no fault, `magnet ok`, gain near 64 of 128. The encoder number changes by about 1000 and gets smaller while the fingers open. If it gets larger, `set encdir 1` and `save`.

### 2. 24 V on

1. Set Vref as in the [README](README.md#driver), motor unplugged. Switch off, plug in motor and encoder, switch on.
2. Wait 10 s. Type `status`. Measure the supply with the multimeter.

Expected: nothing moves, the release wheel turns by hand, the light blinks slowly. The supply reads within 0.7 V of the multimeter. Store the exact ratio: `vscale` = 1100 x multimeter / shown.

### 3. First homing

1. Type `log 10`, then `home`. When it is ready, type `log 0`, `status`.

Expected: the fingers open first, touch the stop softly, move back and forth a little, close, press twice, and end 1 mm open. Ready after 5 to 10 s. 1/32 microsteps with a DRV8825, 1/16 with an A4988 or TMC2209. `closed at` between -2 and 2 mm with the standard fingers.
If it stops with a fault, the text says what to check.

### 4. Homing, ten times

1. Type `goto 10`, `goto 70` or `goto 130` to start from another place each time, then `home`, `goto 60`, `goto 50`.
2. Measure the opening at the height of the pads. Repeat ten times.

Expected: all ten within 0.4 mm of each other.

### 5. Speed

1. Empty gripper. Put the multimeter into the 24 V wire (current).
2. `bench speed`. It makes full strokes at 25, 50 and 100 %.
3. `bench cycle 10`, and while it runs type `version` a few times.

| Speed | mm/s | Time for 140 mm, expected |
|---|---|---|
| 25 % | 33 | 4.4 s |
| 50 % | 55 | 2.6 s |
| 100 % | 100 | 1.5 s |

Expected: no fault. `lead_max` near 0.5 in the opening moves (even numbers). If it comes near 1, the motor is at its limit: more current or a lower `vmax`. The control cycle stays below 1000 us. If it does not on an ESP32-C3, lower `vmax`. The supply current is about 0.2 A while the fingers move freely (calculated), and must stay below 0.6 A on average.

Repeat `bench speed` with the lowest supply voltage your robot can give.

### 6. Position

1. `bench position`. After each of the first nine moves measure the opening between the pads and type it, for example `r 89.9`.

Expected: moves 1 to 5 close. Their readings are within 0.4 mm of what the gripper says. Moves 6 to 9 open. There the pads lag behind by the play, so the readings are smaller.

### 7. Play

1. `goto 50`, then switch the 24 V off. The screw holds.
2. Push one fingertip out and in by hand, with about 2 N. Measure the free movement. Repeat with the other one.
3. Switch on, `home`, and repeat at 10 and 130 mm.

Expected: 2 to 4 mm at each fingertip, less than 2 mm if the bolts of the links clamp their bearings solid (calculated in `mechanical/design/backlash.py`). The result of test 6 should fit to it.

### 8. Force

1. Hold the gauge between the pads with a stand, the fingers open again after every grip. `bench grip 10` closes at 10 % speed with 25, 50, 75 and 100 % force. It waits for `r` before the first move, and after each closing move it asks for your reading. Type it in N.
2. The same with `bench grip 50` and `bench grip 100`.
3. The same three runs with foam between gauge and pad.

With a kitchen scale: lay the gripper on its side so that the pads move up and down, and put the scale between them. 1 kg is 9.8 N. Add half of the weight of the scale to each reading, because the upper pad does not carry it.

Expected with a stiff gauge (200 N/mm), mean of 8 simulated grippers, single grippers up to 4 N away from it:

| Closing speed | 25 % force | 50 % force | 75 % force | 100 % force |
|---|---|---|---|---|
| the gripper says | 9 N | 14 N | 18 N | 22 N |
| 10 % | 11 N | 13 N | 17 N | 21 N |
| 50 % | 18 N | 18 N | 18 N | 22 N |
| 100 % | 25 N | 24 N | 25 N | 27 N |

Use the run at 10 % speed to correct the estimate: `fscale` = 100 x your reading / what the gripper says, mean of the four. Then `save` and repeat the run.

### 9. Blow of a fast grip

1. `speed 100`, `force 0`, gauge with peak hold and the hard block between the pads. `close`, read the peak.
2. Store it, for example `set impact 23`. Repeat.

Expected: about 23 N without the setting, about 10 N with it. The close move then takes longer. Keep it with `save` if you grip delicate parts.

### 10. Grip, miss, drop

1. `speed 25`, `force 50`. Grip the hard block, the foam and the 5 mm plate, 20 times each. Then close 20 times with nothing between the pads.
2. Grip the block and pull it out with pliers. Repeat with `force 0`.

Expected: `holding a part` every time with a part, `stopped at` every time without. It always opens again. When the block is gone, the fingers close again within 1.5 s. With `force 0` they stay, and the gripper says `part lost`.

### 11. Grip without power

1. Grip the block at 50 % force, pads level, and hang 0.5 kg on it. Switch the 24 V off.
2. Wait 10 minutes. Knock on the gripper with a screwdriver handle.
3. Switch on again, type `status`.

Expected: the block does not move. After power on nothing moves, and `status` says `Held a part when the power went off`.

### 12. Lost messages, lost power, lost encoder

| Do this | Expected |
|---|---|
| open the fingers, then send one slow closing move over RS485 and nothing after it, see below | the fingers stop after 1.3 s, about 12 mm from open, and stay there. `status` shows fault 9 |
| `speed 0`, `close`, switch the 24 V off halfway, then on again | the fingers stop, `status` shows fault 10, nothing moves when the power is back |
| power off, unplug the encoder, power on, `home` | nothing moves, fault 12, `encoder does not answer` |
| power off, plug the encoder in, unplug the motor, power on, `home` | fault 13, `motor does not turn` |

The gripper must never open by itself.

The slow closing move, with a USB-RS485 adapter on COM6 and `pip install pyserial`:

    python -c "import serial; serial.Serial('COM6', 115200).write(bytes.fromhex('09 10 03 E8 00 03 06 09 00 00 FF 00 FF 03 D9'))"

### 13. Heat

1. Start with a cold motor and an empty gripper. Measure the room and store it, for example `set ambient 22`. Then `home`.
2. `bench heat 30`. The motor stays on for 30 minutes with full force. Every 5 minutes measure the hottest spot of its case and type it, for example `r 41.5`.
3. Touch the printed motor plate at the end. It must still be stiff.

Expected: 22 K above the room after 30 minutes, 29 K in the end. If the motor gets warmer or stays cooler than the column `temp_c` says, correct `ohms`: new value = old value x (measured - room) / (`temp_c` - room). The setting `hot` must stay below the temperature where your plastic gets soft.

### 14. Endurance

1. Note `closed at` from a `home`. Run `bench cycle 1000`, about one hour.
2. `home` again, repeat tests 6 and 7. Look at the screw, the nut and the gear teeth.

Expected: no fault. `closed at` changes by less than 0.2 mm.

## CSV format

`bench` and `log` print two kinds of lines. The first field is `s` or `m`. Remarks start with `#`. Decimal point, no units.

`s` lines, every 10 ms during a bench move, every second in the heat test, every so many ms with `log`:

    s,t_s,move,target_mm,speed,force,opening_mm,lead_steps,current_ma,contact,fault,force_n,supply_v,temp_c
    s,0.100,1,0.0,25,50,137.29,-0.109,205,0,0,1.5,24.00,30.2

`m` lines, one after every bench move:

    m,move,from_mm,target_mm,speed,force,seconds,end_mm,error_mm,lead_max,lead_end,contact,reading,note
    m,1,140.00,0.0,10,25,4.800,49.85,49.85,0.366,-0.327,2,10.5,

| Column | Meaning |
|---|---|
| `t_s` | seconds since the start of the move, or of the log |
| `move` | number of the move, 0 with `log` |
| `from_mm`, `target_mm` | opening at the start, and asked for |
| `speed`, `force` | settings in % |
| `opening_mm`, `end_mm` | opening from the encoder |
| `lead_steps` | how far the motor field runs ahead of the rotor, full steps. Below 0 = closing |
| `current_ma` | part of the motor current that makes torque |
| `contact` | 0 moving, 1 stopped on something while opening, 2 while closing, 3 at the target |
| `fault` | fault number, see the [README](README.md#faults) |
| `force_n` | estimated force on each pad |
| `supply_v` | supply voltage |
| `temp_c` | calculated motor temperature |
| `seconds` | time until the stop |
| `error_mm` | `end_mm` minus `target_mm` |
| `lead_max`, `lead_end` | largest lead of the move, and lead 0.25 s after the stop |
| `reading` | the value you typed with `r` |
| `note` | empty, for your own remarks |

## Results

| Test | Expected | Measured | Date |
|---|---|---|---|
| 1 encoder gain | near 64 | | |
| 2 supply shown / multimeter | within 0.7 V | | |
| 3 homing time, microsteps, `closed at` | 5 to 10 s, 1/32, -2 to 2 mm | | |
| 4 spread of ten homings | 0.4 mm | | |
| 5 full stroke at 25, 50, 100 % | 4.4, 2.6, 1.5 s | | |
| 5 supply current, longest control cycle | 0.2 A, below 1000 us | | |
| 6 largest error, closing | 0.4 mm | | |
| 6 lag, opening | the play of test 7 | | |
| 7 play, left and right | 2 to 4 mm | | |
| 8 force at 10 % speed, 25 to 100 % | 11, 13, 17, 21 N | | |
| 8 `fscale` | 100 | | |
| 9 blow at 100 mm/s, with `impact` | 23 N, 10 N | | |
| 10 missed parts, false parts | 0 of 60, 0 of 20 | | |
| 10 time until a lost part is noticed | below 1.5 s | | |
| 11 movement after 10 minutes without power | 0 mm | | |
| 12 stop after lost messages | 1.3 s | | |
| 13 temperature rise after 30 minutes | 22 K | | |
| 14 change of `closed at` after 1000 cycles | below 0.2 mm | | |

| Setting after the tests | Value |
|---|---|
| `vscale` | |
| `fscale` | |
| `impact` | |
| `ohms` | |
| `amps` | |
