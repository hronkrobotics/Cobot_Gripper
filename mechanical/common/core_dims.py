"""A few sizes that several scripts share: the seat of the finger (fingers.py) and the holes that the test rigs use (dev/tests/rigs/rig_parts.py).

Frame: origin at the robot flange face, +Z to the fingertips, X = opening, +Y = front. The sizes of the shared foot and board are in olga_shared.py.
"""
RP_M6 = [(sx * 17.68, sy * 17.68) for sx in (1, -1) for sy in (1, -1)]        # M6 holes of the robot flange, circle of 50
MOTOR_PCD_OUT = 27.0                               # screw circle on the turning side of the motor

# finger seat, right finger; mirror x for the left one
SEAT_X, SEAT_Y = (0.4, 36.0), 13.5
SEAT_M5_X, SEAT_KEY_X, SEAT_KEY_W, SEAT_KEY_D = 13.86, 30.0, 6.05, 2.2
FINGER_LENGTHS = (62.0, 80.0)
