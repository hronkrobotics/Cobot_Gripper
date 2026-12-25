"""Numbers of the OLGA board, revision B, that the bodies need. olga_shared.py reads this file by itself.
Written by electrical/olga_board/3d/make_3d.py from the 3D model: do not edit, run the script again. Calculated, designed, not built.

Millimetres. Origin: middle of the board outline, upper face = 0, component side up (+z), +x = the edge with the USB socket, +y = row 18, the edge under the cam of OLGA Link.
Same frame as common/step/olga_board.step. Boxes are (x0, y0, z0, x1, y1, z1).
"""
REV = "B"
SIZE = (70.0, 50.0, 1.6)
HOLES = [(-33.0, -23.2), (33.0, -23.2), (-33.0, 23.2), (33.0, 23.2)]      # M2, holes 2.2 wide
HEIGHT = 12.5            # room to keep free above the upper face. The electronics keep to 12.0
HIGHEST = 11.53           # highest part of the model: U1. Second number of PARTS: with every part at its largest size
SOLDER = 2.00            # longest leg below the lower face: Z1, when the legs are cut as README.md says

# USB-C socket of the XIAO
USB_SIDE = 1             # it looks to +x
USB_V = 1.28             # middle of the opening along y
USB_H = 9.93             # middle of the opening above the upper face
USB_X = 33.66            # front face of the socket, 1.34 inside the board edge. The datasheet of the XIAO allows up to 0.4 further out
USB_OPENING = (8.68, 2.95)      # along y and z
USB_SHELL = (8.94, 3.21)        # outside of the metal shell
USB_PLUG = (12.5, 6.6)          # largest body of a cable plug, along y and z
USB_PLUG_BOX = (34.11, -4.97, 6.63, 58.51, 7.53, 13.23)      # that plug pushed in, body and strain relief. It is higher than HEIGHT: give it its own opening

# Plugs and wire pads. dir = the way the plug comes out and the wires leave: straight up. header = the part on the board, with_plug = header and plug from the board up,
# exit = middle of the upper face of the plug, where the wires come out. wires = one line for each pin, pin 1 first: x, y, print, net.
# cable_room = keep this free for the wires, from the plug up to 15 mm above the board. The plug needs 5 mm of lift to come out (JST drawing), better 6.
# J1 and J2: the side with the two locking slots looks to -x. J3 has no plug (plug=None): four pads, its wires are soldered in from above.
PLUGS = {
    "J1": dict(what="robot cable: 24 V, GND, RS485 A and B", plug="XHP-4", pins=4, dir="+z",
               header=(-31.56, -13.82, 0.0, -25.81, -1.42, 7.0),
               with_plug=(-31.56, -13.82, 0.0, -25.81, -1.42, 9.8),
               exit=(-29.21, -7.62, 9.8),
               cable_room=(-30.46, -12.62, 9.8, -27.96, -2.62, 15.0),
               wires=[(-29.21, -11.37, "24V", "24V_IN"), (-29.21, -8.87, "GND", "GND"), (-29.21, -6.37, "A", "A_BUS"), (-29.21, -3.87, "B", "B_BUS")]),
    "J2": dict(what="motor lead: CAN, GND, 24 V", plug="XHP-6", pins=6, dir="+z",
               header=(-31.56, -1.08, 0.0, -25.81, 16.32, 7.0),
               with_plug=(-31.56, -1.08, 0.0, -25.81, 16.32, 9.8),
               exit=(-29.21, 7.62, 9.8),
               cable_room=(-30.46, 0.12, 9.8, -27.96, 15.12, 15.0),
               wires=[(-29.21, 1.37, "CH", "CANH"), (-29.21, 3.87, "CL", "CANL"), (-29.21, 6.37, "GND", "GND"), (-29.21, 8.87, "GND", "GND"), (-29.21, 11.37, "24V", "24V"), (-29.21, 13.87, "24V", "24V")]),
    "J3": dict(what="sensor wires, soldered in, not fitted by default: 3.3 V, SCL, SDA, GND", plug=None, pins=4, dir="+z",
               header=(13.02, 13.02, 0.0, 22.54, 14.92, 0.4),
               with_plug=(13.02, 13.02, 0.0, 22.54, 14.92, 0.4),
               exit=(17.78, 13.97, 0.4),
               cable_room=(13.17, 13.17, 0.4, 22.39, 14.77, 12.0),
               wires=[(13.97, 13.97, "3V3", "3V3"), (16.51, 13.97, "SCL", "SCL"), (19.05, 13.97, "SDA", "SDA"), (21.59, 13.97, "GND", "GND")]),
}
BUTTON = (22.86, -13.97, 4.30)      # SW1: middle x, y and top
LED = (20.36, -19.05, 4.70)         # LED1: middle x, y and top

MASS = 26.5              # g, calculated: volume of the drawn parts times density, without the two cable plugs

# reference: (box with legs, top at the largest size the maker allows), highest first
PARTS = {
    "U1": ((11.18, -7.62, -2.92, 33.66, 10.16, 11.53), 11.66),
    "U3": ((-18.51, -2.04, -3.6, -11.01, 9.66, 10.1), 10.60),
    "JP1": ((-15.24, -10.16, -3.05, -10.16, -5.08, 8.85), 8.85),
    "JP3": ((-7.62, -12.7, -3.05, -5.08, -7.62, 8.85), 8.85),
    "JP2": ((-7.62, -5.08, -3.05, -5.08, 0.0, 8.34), 8.34),
    "U2": ((0.08, -22.96, -3.0, 10.08, -12.8, 8.31), 9.58),
    "U4": ((0.08, -10.06, -3.0, 10.08, 0.1, 8.31), 9.58),
    "C1": ((-9.19, 2.35, -3.6, 4.61, 10.35, 8.05), 8.55),
    "J1": ((-31.56, -13.82, -3.4, -25.81, -1.42, 7.0), 7.00),
    "J2": ((-31.56, -1.08, -3.4, -25.81, 16.32, 7.0), 7.00),
    "C2": ((3.08, -12.73, -3.6, 7.08, -10.13, 5.6), 5.60),
    "C3": ((23.4, -10.29, -3.6, 27.4, -7.69, 5.6), 5.60),
    "R11": ((7.14, 6.07, -3.6, 10.64, 19.33, 5.5), 5.80),
    "LED1": ((18.8, -20.65, -3.6, 21.92, -17.45, 4.7), 5.00),
    "Q1": ((-12.75, 11.51, -3.6, 6.6, 21.51, 4.55), 4.90),
    "SW1": ((18.9, -16.97, -3.5, 26.82, -10.97, 4.3), 4.50),
    "D1": ((-29.6, 17.5, -3.6, -16.12, 20.6, 3.15), 3.65),
    "D2": ((-23.14, 3.42, -3.6, -20.04, 14.36, 3.15), 3.65),
    "F1": ((-24.39, -23.5, -3.6, -10.18, -14.6, 3.05), 3.05),
    "D3": ((16.12, 0.09, -3.6, 27.06, 2.45, 2.4), 2.75),
    "R1": ((18.77, 20.44, -3.6, 26.95, 22.74, 2.35), 2.65),
    "R2": ((16.23, 15.36, -3.6, 26.95, 17.66, 2.35), 2.65),
    "R4": ((11.15, 10.28, -3.6, 19.33, 12.58, 2.35), 2.65),
    "R5": ((16.23, 5.2, -3.6, 26.95, 7.5, 2.35), 2.65),
    "R6": ((15.36, -19.33, -3.6, 17.66, -11.15, 2.35), 2.65),
    "Z1": ((-19.3, 10.55, -3.6, -13.72, 12.3, 1.8), 2.05),
    "R9": ((-19.28, 15.66, -3.6, -13.74, 17.36, 1.75), 1.95),
    "R10": ((16.28, 18.2, -3.6, 29.44, 19.9, 1.75), 1.95),
    "R3": ((13.74, -4.66, -3.6, 26.9, -2.96, 1.75), 1.95),
    "R7": ((-4.66, -6.58, -3.6, -2.96, 1.5, 1.75), 1.95),
    "R8": ((-4.66, -19.28, -3.6, -2.96, -8.66, 1.75), 1.95),
    "W1": ((-24.87, -14.29, -3.6, -23.4, 16.83, 1.49), 1.49),
    "W2": ((-2.01, -21.91, -3.6, -0.54, -0.95, 1.49), 1.49),
    "W3": ((-22.32, -11.75, -3.6, -20.86, -0.95, 1.49), 1.49),
    "W4": ((-9.62, -11.75, -3.6, -8.16, -0.95, 1.49), 1.49),
    "W5": ((-17.25, -9.21, -3.6, -15.78, -3.49, 1.49), 1.49),
    "W6": ((-1.59, 0.53, -3.6, 6.67, 2.0, 1.49), 1.49),
    "W7": ((10.7, -21.91, -3.6, 12.16, -11.11, 1.49), 1.49),
    "W8": ((11.11, 3.07, -3.6, 24.45, 4.54, 1.49), 1.49),
    "J3": ((13.02, 13.02, -1.6, 22.54, 14.92, 0.4), 0.40),
    "TP1": ((20.64, 10.48, -1.6, 22.54, 12.38, 0.4), 0.40),
}
