"""Gripper controller board: the single source of truth.

Everything in kicad, jlcpcb and docs of this folder is written from this file by make.py.
Designed, not built.

Holes are named like the print on an Adafruit 4786 perfboard: letter = column A to X from left to right,
number = row 1 to 18 from the bottom, seen from the component side.
"""
TITLE = "Two-finger gripper controller"
REV = "A"
DATE = "2026-12-25"
PROJECT = "gripper_controller"

# ------------------------------------------------------------------ board (mm, origin lower left, component side up)
BOARD = (70.0, 50.0)
THICK = 1.6
P = 2.54
COLS = "ABCDEFGHIJKLMNOPQRSTUVWX"
ROWS = 18
X0, Y0 = 5.79, 3.41                 # centre of hole A1
HOLES = [(2.0, 1.8), (68.0, 1.8), (2.0, 48.2), (68.0, 48.2)]
HOLE_D = 2.2                        # M2 clearance (open the 2.0 mm holes of a perfboard to this)
HEAD = 4.5                          # M2 screw head
PAD, DRILL = 2.0, 1.0
WIDTH = {"power": 1.5, "motor": 1.5, "signal": 0.8}
CLEAR = 0.5                         # smallest copper gap, mm (neighbour pads are 0.54 mm apart)
CLEAR_24V = 0.6                     # smallest gap between 24 V supply copper and logic copper, mm: leave one hole free
MASK = 0.05                         # solder mask opening around a pad
MAX_HEIGHT = 20.0                   # tallest part allowed above the board
UNDER_MODULE = 9.5                  # parts under a plugged-in module must stay below this height

# False: W1, W2 ... are wires on the component side, as on the perfboard (one copper layer).
# True: they are printed as tracks on the top layer. JLCPCB charges the same for two layers, and there is nothing to solder.
PRINT_JUMPERS = False

# ------------------------------------------------------------------ nets: width class, highest voltage, highest steady current
NETS = {
    "24V_IN":   dict(cls="power", volts=26.4, amps=0.6, what="24 V from the robot"),
    "24V_F":    dict(cls="power", volts=26.4, amps=0.6, what="after the resettable fuse"),
    "24V":      dict(cls="power", volts=26.4, amps=1.2, what="after the diode, to driver and converter"),
    "GND":      dict(cls="power", volts=0, amps=1.2, what="ground"),
    "5V_REG":   dict(cls="signal", volts=5.0, amps=0.5, what="converter output"),
    "5V":       dict(cls="signal", volts=5.0, amps=0.5, what="XIAO 5 V pin"),
    "3V3":      dict(cls="signal", volts=3.3, amps=0.15, what="3.3 V made by the XIAO"),
    "M1B":      dict(cls="motor", volts=26.4, amps=1.2, what="motor coil 1"),
    "M1A":      dict(cls="motor", volts=26.4, amps=1.2, what="motor coil 1"),
    "M2A":      dict(cls="motor", volts=26.4, amps=1.2, what="motor coil 2"),
    "M2B":      dict(cls="motor", volts=26.4, amps=1.2, what="motor coil 2"),
    "EN_N":     dict(cls="signal", volts=3.3, amps=0.001, what="driver enable, low = on"),
    "STEP":     dict(cls="signal", volts=3.3, amps=0.001, what="step pulses"),
    "DIR":      dict(cls="signal", volts=3.3, amps=0.001, what="direction"),
    "MS1":      dict(cls="signal", volts=3.3, amps=0.001, what="step mode pin MS1 or M0"),
    "MS2":      dict(cls="signal", volts=3.3, amps=0.001, what="step mode pin MS2 or M1"),
    "MS3":      dict(cls="signal", volts=3.3, amps=0.001, what="step mode pin MS3 or M2, or TMC2209 UART"),
    "MS3_PU":   dict(cls="signal", volts=3.3, amps=0.001, what="pull-up side of JP3"),
    "SLP_RST":  dict(cls="signal", volts=3.3, amps=0.001, what="driver SLEEP and RESET, tied"),
    "RST_PU":   dict(cls="signal", volts=3.3, amps=0.001, what="between R5 and JP4"),
    "DRV_UART": dict(cls="signal", volts=3.3, amps=0.003, what="TMC2209 UART from the XIAO"),
    "UART_R":   dict(cls="signal", volts=3.3, amps=0.003, what="UART side of JP3"),
    "SDA":      dict(cls="signal", volts=3.3, amps=0.003, what="encoder data"),
    "SCL":      dict(cls="signal", volts=3.3, amps=0.003, what="encoder clock"),
    "VSENSE":   dict(cls="signal", volts=2.5, amps=0.001, what="supply voltage divided by 11"),
    "TX":       dict(cls="signal", volts=3.3, amps=0.001, what="XIAO to RS485"),
    "RX":       dict(cls="signal", volts=3.3, amps=0.001, what="RS485 to XIAO"),
    "DE":       dict(cls="signal", volts=3.3, amps=0.001, what="RS485 driver enable, high = send"),
    "A":        dict(cls="signal", volts=12, amps=0.06, what="RS485 A at the chip"),
    "B":        dict(cls="signal", volts=12, amps=0.06, what="RS485 B at the chip"),
    "A_BUS":    dict(cls="signal", volts=12, amps=0.06, what="RS485 A at the cable"),
    "B_BUS":    dict(cls="signal", volts=12, amps=0.06, what="RS485 B at the cable"),
    "TERM":     dict(cls="signal", volts=12, amps=0.06, what="between R8 and JP2"),
    "BTN_LED":  dict(cls="signal", volts=3.3, amps=0.003, what="button and status LED, XIAO D9"),
    "LED_R":    dict(cls="signal", volts=3.3, amps=0.003, what="between R6 and the LED"),
}

# ------------------------------------------------------------------ what to buy
# DigiKey.ca prices in USD for one piece and stock, read on 2026-12-25. lead = largest lead size in mm (diagonal for square pins).
DK = "https://www.digikey.ca/en/products/detail/"
AE = "https://www.aliexpress.com/item/"  # item pages listed in bom/first_design/README.md, with the option to pick
STOCK = {
    "xiao_socket":   dict(value="XIAO ESP32", print="XIAO", maker="Sullins", mpn="PPTC071LFBN-RC", dk=DK + "sullins-connector-solutions/PPTC071LFBN-RC/810146", usd=0.54, qty=2, lead=0.7,
                          name="Female header 1 x 7, 2.54 mm", alt="AliExpress, option 10pcs 1x7pin " + AE + "4001198421663.html"),
    "driver_socket": dict(value="StepStick", print="DRIVER", maker="Sullins", mpn="PPTC081LFBN-RC", dk=DK + "sullins-connector-solutions/PPTC081LFBN-RC/810147", usd=0.58, qty=2, lead=0.7,
                          name="Female header 1 x 8, 2.54 mm", alt="AliExpress, option 10pcs 1x8pin " + AE + "4001198421663.html"),
    "buck":          dict(value="TSR 1-2450", print="24V-5V", maker="Traco Power", mpn="TSR 1-2450", dk=DK + "traco-power/TSR-1-2450/9383780", usd=6.28, lead=0.56,
                          name="24 V to 5 V converter, 1 A, SIP-3", alt="LCSC C22371890, YLPTEC R-78E5.0-1.0, same size and pins. The K7805-1000R3 sold on AliExpress is 9 mm deep and 17.5 mm tall, measure first"),
    "rs485":         dict(value="SN75HVD12P", print="75HVD12", maker="Texas Instruments", mpn="SN75HVD12P", dk=DK + "texas-instruments/SN75HVD12P/522599", usd=8.89, lead=0.6,
                          name="RS485 transceiver, 3.3 V, DIP-8", alt="LCSC C3231887, MAX3485EPA+, same pins. AliExpress, option MAX3485CPA " + AE + "33025227461.html"),
    "xh4":           dict(value="JST XH 4", print="", maker="JST", mpn="B4B-XH-A", dk=DK + "jst-sales-america-inc/B4B-XH-A/1651047", usd=0.17, lead=0.91,
                          name="JST XH header, 4 pins, upright", alt="LCSC C144395, same part. AliExpress set with plugs and wires, option XH 2.54mm + 30CM + 4P " + AE + "1005009087160808.html", lcsc="C144395"),
    "ptc":           dict(value="RXEF110", print="1.1A", maker="Littelfuse", mpn="RXEF110", dk=DK + "littelfuse-inc/RXEF110/1045810", usd=0.65, lead=0.81,
                          name="Resettable fuse, 72 V, holds 1.1 A at 20 C", alt="AliExpress, option 1.1A 72V (10pcs) " + AE + "1005005271797254.html"),
    "schottky2":     dict(value="SB260", print="SB260", maker="Vishay", mpn="SB260-E3/54", dk=DK + "vishay-general-semiconductor-diodes-division/SB260-E3-54/2146198", usd=0.79, lead=0.86,
                          name="Schottky diode 60 V 2 A, DO-15", alt="SB240 or SR240, 40 V 2 A in DO-15: AliExpress, option SR240 " + AE + "4000208639579.html"),
    "tvs":           dict(value="P6KE33A", print="P6KE33A", maker="Littelfuse", mpn="P6KE33A", dk=DK + "littelfuse-inc/P6KE33A/285942", usd=0.70, lead=0.86,
                          name="TVS diode, one-way, 28.2 V stand-off, DO-15", alt="AliExpress, option P6KE33A (not P6KE33CA) " + AE + "1005013117719269.html"),
    "schottky1":     dict(value="1N5819", print="1N5819", maker="Taiwan Semiconductor", mpn="1N5819", dk=DK + "taiwan-semiconductor-corporation/1N5819/7357079", usd=0.32, lead=0.86,
                          name="Schottky diode 40 V 1 A, DO-41", alt="AliExpress, option 1N5819 " + AE + "1005001552094086.html"),
    "bulk":          dict(value="220uF 50V", print="220uF 50V", maker="Panasonic", mpn="EEU-FR1H221B", dk=DK + "panasonic-industry/EEU-FR1H221B/2504092", usd=1.20, lead=0.6,
                          name="Electrolytic capacitor 220 uF 50 V, 10 x 16 mm, low ESR", alt="220 uF 50 V low ESR, 10 mm wide, 5 mm legs, 18 mm tall at most: AliExpress, option 50V220UF 10PCS " + AE + "1005006186858370.html"),
    "cer":           dict(value="100nF", print="100n", maker="Vishay", mpn="K104K15X7RF53L2", dk=DK + "vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506", usd=0.27, lead=0.5,
                          name="Ceramic capacitor 100 nF 50 V X7R, 2.5 mm legs", alt="AliExpress, option 100NF " + AE + "32973259342.html"),
    "r100k":         dict(value="100k", print="100k", maker="Stackpole", mpn="CF14JT100K", dk=DK + "stackpole-electronics-inc/CF14JT100K/1741263", usd=0.10, lead=0.6,
                          name="Resistor 100 k, 1/4 W, 5 %", alt="any 1/4 W axial, for example the AliExpress 600pcs set " + AE + "1005006179281226.html"),
    "r10k":          dict(value="10k", print="10k", maker="Stackpole", mpn="CF14JT10K0", dk=DK + "stackpole-electronics-inc/CF14JT10K0/1741265", usd=0.10, lead=0.6,
                          name="Resistor 10 k, 1/4 W, 5 %", alt="any 1/4 W axial, for example the AliExpress 600pcs set " + AE + "1005006179281226.html"),
    "r4k7":          dict(value="4k7", print="4k7", maker="Stackpole", mpn="CF14JT4K70", dk=DK + "stackpole-electronics-inc/CF14JT4K70/1741428", usd=0.10, lead=0.6,
                          name="Resistor 4.7 k, 1/4 W, 5 %", alt="any 1/4 W axial, for example the AliExpress 600pcs set " + AE + "1005006179281226.html"),
    "r1k":           dict(value="1k", print="1k", maker="Stackpole", mpn="CF14JT1K00", dk=DK + "stackpole-electronics-inc/CF14JT1K00/1741314", usd=0.10, lead=0.6,
                          name="Resistor 1 k, 1/4 W, 5 %", alt="any 1/4 W axial, for example the AliExpress 600pcs set " + AE + "1005006179281226.html"),
    "r120":          dict(value="120R", print="120R", maker="Stackpole", mpn="CF14JT120R", dk=DK + "stackpole-electronics-inc/CF14JT120R/1741278", usd=0.10, lead=0.6,
                          name="Resistor 120 ohm, 1/4 W, 5 %", alt="any 1/4 W axial, for example the AliExpress 600pcs set " + AE + "1005006179281226.html"),
    "pins2x2":       dict(value="2 x 2 pins", print="", maker="Sullins", mpn="PREC040SAAN-RC", dk=DK + "sullins-connector-solutions/PREC040SAAN-RC/2774814", usd=0.49, qty=0, lead=0.91,
                          name="Pin strip 1 x 40, 2.54 mm, cut to length", alt="AliExpress, option 1X20Pin (10PCS) " + AE + "4000988113226.html"),
    "pins1x2":       dict(like="pins2x2", value="2 pins"),
    "pins1x3":       dict(like="pins2x2", value="3 pins"),
    "button":        dict(value="B3F-1000", print="BTN", maker="Omron", mpn="B3F-1000", dk=DK + "aratas-formerly-omron-components/B3F-1000/33150", usd=0.35, lead=0.8,
                          name="Push button 6 x 6 mm", alt="AliExpress, option 6x6x5mm " + AE + "4001166999847.html"),
    "led":           dict(value="red 3 mm", print="LED", maker="Vishay", mpn="TLLR4400", dk=DK + "vishay-semiconductor-opto-division/TLLR4400/4074716", usd=0.56, lead=0.71,
                          name="LED red 3 mm, 2 mA type", alt="any red, yellow or green 3 mm LED, not blue or white: AliExpress, option 3mm Box " + AE + "1005005708510866.html"),
}
# Not soldered to a numbered place: modules, plugs and small items. (name, quantity, maker part, link, USD each, alternative)
EXTRA = [
    ("Seeed Studio XIAO ESP32-S3 (without camera board)", 1, "113991114", DK + "seeed-technology-co-ltd/113991114/19285530", 7.49, "XIAO ESP32-C3, 113991054, 5.25 USD " + DK + "seeed-technology-co-ltd/113991054/16652880"),
    ("Stepper driver DRV8825, StepStick size", 1, "Pololu 2133", DK + "pololu/2133/10450427", 15.95, "AliExpress, option Drv8825 + 1pcs, about 2 USD " + AE + "1005008564878289.html . A4988 Pololu 1182 " + DK + "pololu/1182/10450403"),
    ("DIP-8 socket, 7.62 mm rows (for U4)", 1, "1-2199298-2", DK + "te-connectivity-amp-connectors/1-2199298-2/5022039", 0.27, "AliExpress, option 8 PIN " + AE + "32917069084.html"),
    ("Pin strip 1 x 40, for the jumpers and the XIAO", 1, "PREC040SAAN-RC", DK + "sullins-connector-solutions/PREC040SAAN-RC/2774814", 0.49, "AliExpress, option 1X20Pin (10PCS) " + AE + "4000988113226.html"),
    ("Shunt for jumpers (JP1 takes 2)", 5, "QPC02SXGN-RC", DK + "sullins-connector-solutions/QPC02SXGN-RC/2618262", 0.10, "AliExpress, option Shut up + Black " + AE + "1005008466085991.html"),
    ("JST XH housing, 4 pins", 3, "XHP-4", DK + "jst-sales-america-inc/XHP-4/683353", 0.10, "in the AliExpress XH set above"),
    ("JST XH contact, pack of 100 (needs a crimp tool)", 1, "SXH-001T-P0.6", DK + "jst-sales-america-inc/SXH-001T-P0-6/26213115", 4.71, "no tool needed: JST ASXHSXH22K152 leads, crimped at both ends, 6 pieces, cut in half " + DK + "jst-sales-america-inc/ASXHSXH22K152/6684931"),
]
PERFBOARD = ("Perfboard 5 x 7 cm, plated holes, 3 pack", "Adafruit 4786", DK + "adafruit-industries-llc/4786/13617527", 2.95, "https://www.aliexpress.com/item/1005012467942880.html (choose 5x7cm 5pcs)")

# ------------------------------------------------------------------ parts
# ref: (what to buy, footprint in shapes.py, hole of the footprint origin, quarter turns counter-clockwise, nets in pin order, job)
PARTS = {
    "U1":   ("xiao_socket",   "XIAO_2x07_Socket",         "R10", 0, "EN_N VSENSE DE STEP SDA SCL TX RX DIR BTN_LED DRV_UART 3V3 GND 5V",
             "controller module on two 1 x 7 sockets, USB-C to the right"),
    "U2":   ("driver_socket", "StepStick_2x08_Socket",    "F9",  3, "EN_N MS1 MS2 MS3 SLP_RST SLP_RST STEP DIR 24V GND M2B M2A M1A M1B 3V3 GND",
             "stepper driver on two 1 x 8 sockets, EN mark at pin 1"),
    "U3":   ("buck",          "SIP-3_Converter",          "S5",  3, "24V GND 5V_REG",
             "24 V to 5 V converter"),
    "U4":   ("rs485",         "DIP-8_Socket",             "J16", 2, "RX DE DE TX GND A B 3V3",
             "RS485 transceiver in a DIP-8 socket"),
    "J1":   ("xh4",           "JST_XH_B4B-XH-A",          "B10", 1, "24V_IN GND A_BUS B_BUS",
             "robot cable"),
    "J2":   ("xh4",           "JST_XH_B4B-XH-A",          "H2",  0, "M1B M1A M2A M2B",
             "motor"),
    "J3":   ("xh4",           "JST_XH_B4B-XH-A",          "N2",  0, "3V3 GND SDA SCL",
             "encoder"),
    "F1":   ("ptc",           "PTC_Radial_P5.08mm",       "C8",  2, "24V_IN 24V_F",
             "resettable fuse"),
    "D1":   ("schottky2",     "D_DO-15_P12.70mm",         "A2",  1, "24V 24V_F",
             "stops a reversed supply"),
    "D2":   ("tvs",           "D_DO-15_P15.24mm",         "M6",  2, "24V GND",
             "clamps supply spikes"),
    "D3":   ("schottky1",     "D_DO-41_P10.16mm",         "X9",  3, "5V 5V_REG",
             "stops USB power from feeding the converter"),
    "C1":   ("bulk",          "CP_Radial_D10.0mm_P5.08mm", "C2",  0, "24V GND",
             "supply buffer for the driver"),
    "C2":   ("cer",           "C_Radial_P2.54mm",         "W14", 3, "VSENSE GND",
             "filter for the supply voltage reading"),
    "C3":   ("cer",           "C_Radial_P2.54mm",         "H17", 2, "3V3 GND",
             "supply buffer for U4"),
    "R1":   ("r100k",         "R_Axial_P12.70mm",         "N6",  1, "24V VSENSE",
             "supply divider, top"),
    "R2":   ("r10k",          "R_Axial_P7.62mm",          "S13", 0, "VSENSE GND",
             "supply divider, bottom"),
    "R3":   ("r10k",          "R_Axial_P10.16mm",         "K14", 1, "DE GND",
             "keeps the RS485 driver off at boot"),
    "R4":   ("r10k",          "R_Axial_P7.62mm",          "E7",  0, "3V3 DIR",
             "holds DIR high at boot"),
    "R5":   ("r4k7",          "R_Axial_P10.16mm",         "E11", 0, "RST_PU SLP_RST",
             "holds RST and SLP high"),
    "R6":   ("r1k",           "R_Axial_P12.70mm",         "W2",  1, "LED_R BTN_LED",
             "LED current"),
    "R7":   ("r1k",           "R_Axial_P7.62mm",          "O12", 2, "DRV_UART UART_R",
             "TMC2209 UART series resistor"),
    "R8":   ("r120",          "R_Axial_P10.16mm",         "F17", 3, "TERM B",
             "RS485 termination"),
    "R9":   ("r10k",          "R_Axial_P7.62mm",          "U12", 0, "3V3 EN_N",
             "keeps the motor driver off at boot"),
    "R10":  ("r10k",          "R_Axial_P15.24mm",         "F10", 0, "3V3 MS1",
             "step mode pin high"),
    "R11":  ("r10k",          "R_Axial_P12.70mm",         "E8",  0, "3V3 MS2",
             "step mode pin high"),
    "R12":  ("r10k",          "R_Axial_P7.62mm",          "G12", 0, "3V3 MS3_PU",
             "step mode pin high (A4988, DRV8825)"),
    "JP1":  ("pins2x2",       "PinHeader_2x02",           "D14", 3, "A A_BUS B_BUS B",
             "A and B swap"),
    "JP2":  ("pins1x2",       "PinHeader_1x02",           "E16", 1, "A TERM",
             "RS485 termination on or off"),
    "JP3":  ("pins1x3",       "PinHeader_1x03",           "J11", 0, "MS3_PU MS3 UART_R",
             "driver type, pin MS3"),
    "JP4":  ("pins1x2",       "PinHeader_1x02",           "F12", 2, "3V3 RST_PU",
             "driver type, pins RST and SLP"),
    "SW1":  ("button",        "SW_Push_6mm",              "U9",  2, "BTN_LED - GND -",
             "user button"),
    "LED1": ("led",           "LED_D3.0mm_Horizontal_Rev", "X2",  0, "LED_R 3V3",
             "status light"),
}

# ------------------------------------------------------------------ copper on the bottom side: runs from hole to hole
TRACKS = {
    "24V_IN":   ["B10 B8 C8"],
    "24V_F":    ["A7 A8"],
    "24V":      ["A2 B2", "B2 B5", "B2 C2", "M4 N4 N6 S6 S5", "N6 M6"],
    "GND":      ["E2 F2 F5", "F5 D5 D9 C9 C11 A11 A16 C16 C17 D17 D18 G18", "F5 L5 L3 O3", "G5 G6", "G16 G18", "G18 K18", "O2 O3", "O3 O5 R5 R4 U4 U6", "U6 U7", "U6 X6 X8 W8 W13 V13"],
    "5V_REG":   ["S3 V3 V4 X4 X5"],
    "5V":       ["X9 X10"],
    "3V3":      ["C6 C4 D4 D1 G1", "E6 E10 F10 F12 G12 G13 H13 H17", "G1 G4", "G1 N1", "N1 N2", "N1 X1 X2", "U12 V12 V9"],
    "M1B":      ["H2 H4"],
    "M1A":      ["I2 I4"],
    "M2A":      ["J2 J4"],
    "M2B":      ["K2 K4"],
    "EN_N":     ["M9 O9", "O11 R11", "X11 X16"],
    "STEP":     ["G9 G10 H10 H12 I12 I17 O17 O18 U18 U16"],
    "DIR":      ["F9 F8 G8 G7 L7 L8 S8 S10"],
    "MS1":      ["L9 L10"],
    "MS2":      ["J8 K8 K9"],
    "MS3":      ["J9 J10 K10 K11"],
    "MS3_PU":   ["J11 J12"],
    "SLP_RST":  ["H9 I9 I11"],
    "RST_PU":   ["E11 E12"],
    "DRV_UART": ["O12 S12 S11 U11 U10"],
    "UART_R":   ["L11 L12"],
    "SDA":      ["P2 P4", "P17 T17 T16"],
    "SCL":      ["Q2 Q4", "Q15 S15 S16"],
    "VSENSE":   ["N11 N13 U13 U14 W14 W16"],
    "TX":       ["J16 R16"],
    "RX":       ["J13 M13 M10 R10"],
    "DE":       ["J15 J14 T14 T15 V15 V16"],
    "A":        ["D14 D16 F16 F15 G15"],
    "B":        ["E13 F13 F14 G14"],
    "A_BUS":    ["B12 D12 D13"],
    "B_BUS":    ["B13 B15", "E14 E15"],
    "TERM":     ["E17 F17"],
    "BTN_LED":  ["T10 T9 U9 U8 V8 V7 W7"],
    "LED_R":    ["W2 W3 X3"],
}

# ------------------------------------------------------------------ straight wires on the component side
JUMPERS = [
    ("W1", "24V", "B5", "N5"),
    ("W2", "B_BUS", "B15", "E15"),
    ("W3", "3V3", "C6", "E6"),
    ("W4", "EN_N", "O9", "O11"),
    ("W5", "SDA", "P4", "P17"),
    ("W6", "SCL", "Q4", "Q15"),
    ("W7", "EN_N", "R11", "X11"),
    ("W8", "3V3", "V1", "V9"),
]

# ------------------------------------------------------------------ silkscreen
PIN_TEXTS = [("J1", 1, "24V"), ("J1", 2, "GND"), ("J1", 3, "A"), ("J1", 4, "B"),
             ("J2", 1, "1B"), ("J2", 2, "1A"), ("J2", 3, "2A"), ("J2", 4, "2B"),
             ("J3", 1, "3V3"), ("J3", 2, "GND"), ("J3", 3, "SDA"), ("J3", 4, "SCL"),
             ("U2", 1, "EN"), ("U2", 9, "VM"), ("U1", 1, "D0"), ("U1", 14, "5V")]
TEXTS = [dict(text="USB", at=(68.0, 33.9), rot=90)]  # fixed texts: dict(text, at=(x, y), rot, size, side)
NOTES = [       # texts that find their own place near a part: dict(text, near = part, side)
    dict(text="RED WIRE = GND", near="J1", side="B"),
    dict(text="JP1 1-2 3-4: NORMAL\nJP1 1-3 2-4: SWAP A B", near="JP1", side="B"),
    dict(text="JP2 ON: 120 OHM", near="JP2", side="B"),
    dict(text="JP3 1-2: A4988 DRV8825\nJP3 2-3: TMC2209", near="JP3", side="B"),
    dict(text="JP4 ON: A4988 DRV8825\nJP4 OFF: TMC2209", near="JP4", side="B"),
    dict(text="USB: UNPLUG J1 FIRST", near="U1", side="B"),
    dict(text="GRIPPER CONTROLLER REV " + REV, near="J3", side="B"),
]


def _expand():
    for k, v in STOCK.items():
        if "like" in v:
            STOCK[k] = dict(STOCK[v["like"]], **{a: b for a, b in v.items() if a != "like"})
    for ref, (kind, package, at, rot, nets, job) in list(PARTS.items()):
        d = dict(STOCK[kind], kind=kind, package=package, at=at, rot=rot, what=job)
        d["nets"] = {i + 1: n for i, n in enumerate(nets.split()) if n != "-"}
        PARTS[ref] = d


_expand()
