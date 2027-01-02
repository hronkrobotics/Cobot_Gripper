"""OLGA board: the single source of truth.

One flat board for all three OLGA hands (Link, Rail and Iris) with a CubeMars AK45-10 V3.0 motor.
Everything in olga_board/kicad, olga_board/jlcpcb and olga_board/docs is written from this file by make.py.


Holes are named like the print on an Adafruit 4786 perfboard: letter = column A to X from left to right,
number = row 1 to 18 from the bottom, seen from the component side.
"""
TITLE = "OLGA gripper board"
REV = "B"
DATE = "2026-12-25"
PROJECT = "olga_board"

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
PAD, DRILL = 2.0, 1.1               # 1.1 mm: JST pins are 2.50 mm apart, so the end pins of a 6-pin plug sit 0.1 mm off the 2.54 mm grid
WIDTH = {"power": 1.5, "signal": 0.8}
CLEAR = 0.5                         # smallest copper gap, mm (neighbour pads are 0.54 mm apart)
CLEAR_24V = 0.6                     # smallest gap between 24 V supply copper and logic copper, mm: leave one hole free
MASK = 0.05                         # solder mask opening around a pad
MAX_HEIGHT = 12.0                   # highest point allowed above the board, plugged-in connectors included
SOLDER_SIDE = 3.0                   # room needed below the board with the leads cut
UNDER_MODULE = 6.5                  # parts under the plugged-in XIAO must stay below this height
WIRE_D = 1.6                        # insulated 22 AWG wire, outside diameter, mm (estimated)
WIRE_PUSH = 0.5                     # how far a wire may be pushed sideways to pass a part body, mm

# ------------------------------------------------------------------ room inside the three hands (design/room.csv, origin = middle of the board)
ROOM_AIR = 0.8                      # air between a part, plug included, and the hands
SIDE_AIR = 0.2                      # air sideways to anything in the hands that is lower than the part. room.csv has 1 mm cells, so the real air is up to 1 mm more
SLIDE = [(32.6, 6.0), (34.0, 99.0)]  # OLGA Link: outside this |x| nothing may stand lower than this above the board, it would meet the rails while the board slides in
CORNER_R, CORNER = 4.0, (33.0, 16.5)  # posts of OLGA Rail and OLGA Iris around the screws, and rails outside |x| 33.0 where |y| is above 16.5
LEDGE = (32.4, 24.4)                # the board lies on ledges outside this |x| and above this y: no solder joint there
PLUG_WIRES = 15.0                   # free height wanted above the pins of J1 and J2, because their wires go straight up
OVERHANG = {}                       # parts that may look over the board edge, mm. None: the walls of OLGA Link leave only 0.4 mm of air, those of the two others 0.6

# False: W1, W2 ... are wires on the component side, as on the perfboard (one copper layer).
# True: they are printed as tracks on the top layer. JLCPCB charges the same for two layers, and there is nothing to solder.
PRINT_JUMPERS = False

# ------------------------------------------------------------------ nets: width class, highest voltage, highest steady current
NETS = {
    "24V_IN":    dict(cls="power", volts=26.4, amps=2.0, what="24 V from the robot"),
    "24V_F":     dict(cls="power", volts=26.4, amps=2.0, what="after the resettable fuse"),
    "24V":       dict(cls="power", volts=26.4, amps=2.0, what="after the diode, to motor and converter"),
    "GND":       dict(cls="power", volts=0, amps=2.0, what="ground"),
    "BRK":       dict(cls="power", volts=1.0, amps=1.0, what="brake current, between Q1 and R11"),
    "BRK_GATE":  dict(cls="signal", volts=26.4, amps=0.003, what="gate of the brake transistor"),
    "BRK_SENSE": dict(cls="signal", volts=1.0, amps=0.003, what="brake current reading, 1 V per A"),
    "5V_REG":    dict(cls="signal", volts=5.0, amps=0.3, what="converter output"),
    "5V":        dict(cls="signal", volts=5.0, amps=0.3, what="XIAO 5 V pin"),
    "3V3":       dict(cls="signal", volts=3.3, amps=0.15, what="3.3 V made by the XIAO"),
    "CANH":      dict(cls="signal", volts=5.0, amps=0.07, what="CAN high"),
    "CANL":      dict(cls="signal", volts=5.0, amps=0.07, what="CAN low"),
    "CTERM":     dict(cls="signal", volts=5.0, amps=0.05, what="between R8 and JP3"),
    "CAN_TX":    dict(cls="signal", volts=3.3, amps=0.001, what="XIAO to CAN"),
    "CAN_RX":    dict(cls="signal", volts=3.3, amps=0.001, what="CAN to XIAO"),
    "SDA":       dict(cls="signal", volts=3.3, amps=0.003, what="sensor data"),
    "SCL":       dict(cls="signal", volts=3.3, amps=0.003, what="sensor clock"),
    "VSENSE":    dict(cls="signal", volts=2.5, amps=0.006, what="robot voltage divided by 11"),
    "TX":        dict(cls="signal", volts=3.3, amps=0.001, what="XIAO to RS485"),
    "RX":        dict(cls="signal", volts=3.3, amps=0.001, what="RS485 to XIAO"),
    "DE":        dict(cls="signal", volts=3.3, amps=0.001, what="RS485 driver enable, high = send"),
    "A":         dict(cls="signal", volts=12, amps=0.06, what="RS485 A at the chip"),
    "B":         dict(cls="signal", volts=12, amps=0.06, what="RS485 B at the chip"),
    "A_BUS":     dict(cls="signal", volts=12, amps=0.06, what="RS485 A at the cable"),
    "B_BUS":     dict(cls="signal", volts=12, amps=0.06, what="RS485 B at the cable"),
    "TERM":      dict(cls="signal", volts=12, amps=0.06, what="between R7 and JP2"),
    "BTN_LED":   dict(cls="signal", volts=3.3, amps=0.003, what="button and status LED, XIAO D9"),
    "LED_R":     dict(cls="signal", volts=3.3, amps=0.003, what="between R6 and the LED"),
    "D3_FREE":   dict(cls="signal", volts=3.3, amps=0.001, what="free XIAO pin D3 on a spare pad"),
}
LOW_POWER = {"GND", "BRK"}          # may sit in the hole next to 24 V: a solder bridge there only trips the fuse

# ------------------------------------------------------------------ what to buy
# DigiKey.ca prices in USD for one piece, read on the product page on 2026-12-25. est=True: the page was not opened, price is a guess.
# lead = largest lead size in mm (diagonal for square pins). tail = how far a leg that is not cut reaches below a 1.6 mm board, mm.
DK = "https://www.digikey.ca/en/products/detail/"
AE = "https://www.aliexpress.com/item/"
SET = "any 1/4 W axial, for example the AliExpress 600pcs set " + AE + "1005006179281226.html"
SET8 = "any 1/8 W axial with a body up to 3.6 mm long"
STOCK = {
    "xiao_socket":   dict(value="XIAO ESP32-S3", print="XIAO", maker="Samtec", mpn="SLW-107-01-T-S", dk=DK + "samtec-inc/SLW-107-01-T-S/1104829", usd=0.97, qty=2, lead=0.75,
                          name="Low socket strip 1 x 7, 4.6 mm high", alt="a normal 8.5 mm high socket also fits the holes, but the board is then 15.5 mm high"),
    "buck":          dict(value="TSR 1-2450", print="24V-5V", maker="Traco Power", mpn="TSR 1-2450", dk=DK + "traco-power/TSR-1-2450/9383780", usd=6.28, lead=0.56,
                          name="24 V to 5 V converter, 1 A, SIP-3", alt="LCSC C22371890, YLPTEC R-78E5.0-1.0, same size and pins. Only from YLPTEC, it takes 36 V: parts of other makers with this name end at 28 V. The K7805-1000R3 from AliExpress is 17.5 mm tall and does not fit"),
    "can":           dict(value="MCP2562-E/P", print="MCP2562", maker="Microchip", mpn="MCP2562-E/P", dk=DK + "microchip-technology/MCP2562-E-P/4079966", usd=1.31, lead=0.6,
                          name="CAN transceiver with 3.3 V logic pin, DIP-8", alt="MCP2562FD-E/P, 1.54 USD, same pins " + DK + "microchip-technology/MCP2562FD-E-P/4842807 . Not the MCP2561 or MCP2551"),
    "rs485":         dict(value="SN75HVD12P", print="75HVD12", maker="Texas Instruments", mpn="SN75HVD12P", dk=DK + "texas-instruments/SN75HVD12P/522599", usd=8.89, lead=0.6,
                          name="RS485 transceiver, 3.3 V, DIP-8", alt="LCSC C3231887, MAX3485EPA+, same pins. AliExpress, option MAX3485CPA " + AE + "33025227461.html"),
    "xh4":           dict(value="JST XH 4 upright", print="ROBOT", maker="JST", mpn="B4B-XH-A", dk=DK + "jst-sales-america-inc/B4B-XH-A/1651047", usd=0.17, lead=0.99, tail=1.8,
                          name="JST XH header, 4 pins, straight, plug from above", alt="any JST XH 2.5 mm header with 4 straight pins. Not the side entry type S4B"),
    "xh6":           dict(value="JST XH 6 upright", print="MOTOR", maker="JST", mpn="B6B-XH-A", dk=DK + "jst-sales-america-inc/B6B-XH-A/1000381", usd=0.23, lead=1.01, tail=1.8,
                          name="JST XH header, 6 pins, straight, plug from above", alt="any JST XH 2.5 mm header with 6 straight pins. Not the side entry type S6B"),
    "pads4":         dict(value="4 wire pads", print="SENSOR", maker="", mpn="", dk="", usd=0, qty=0, bom=False, lead=0.0, name="pads for sensor wires", alt=""),
    "ptc":           dict(value="RUEF135", print="1.35A", maker="Littelfuse", mpn="RUEF135", dk=DK + "littelfuse-inc/RUEF135/5016005", usd=0.54, lead=0.6,
                          name="Resettable fuse, 30 V, holds 1.35 A at 20 C", alt="any 30 V fuse for 1.1 to 1.35 A, 5 mm legs, disc up to 9 mm wide"),
    "schottky2":     dict(value="SB260", print="SB260", maker="Vishay", mpn="SB260-E3/54", dk=DK + "vishay-general-semiconductor-diodes-division/SB260-E3-54/2146198", usd=0.79, lead=0.86,
                          name="Schottky diode 60 V 2 A, DO-15", alt="SR260, 60 V 2 A in DO-15: AliExpress, option SR260, not the SR240 beside it " + AE + "4000208639579.html"),
    "tvs":           dict(value="P6KE30A", print="P6KE30A", maker="Littelfuse", mpn="P6KE30A", dk=DK + "littelfuse-inc/P6KE30A/285938", usd=0.66, lead=0.86,
                          name="TVS diode, one-way, 25.6 V stand-off, DO-15", alt="another maker's P6KE30A, not P6KE30CA (two-way)"),
    "schottky1":     dict(value="1N5819", print="1N5819", maker="Taiwan Semiconductor", mpn="1N5819", dk=DK + "taiwan-semiconductor-corporation/1N5819/7357079", usd=0.32, lead=0.86,
                          name="Schottky diode 40 V 1 A, DO-41", alt="AliExpress, option 1N5819 " + AE + "1005001552094086.html"),
    "zener15":       dict(value="15 V zener", print="15V", maker="onsemi", mpn="1N5245B", dk=DK + "onsemi/1N5245B/977604", usd=0.17, lead=0.56,
                          name="Zener diode 15 V 0.5 W, DO-35", alt="BZX79C15 or BZX55C15, same size"),
    "pfet":          dict(value="FQP27P06", print="FQP27P06", maker="onsemi", mpn="FQP27P06", dk=DK + "onsemi/FQP27P06/965349", usd=4.06, lead=0.96,
                          name="P-channel MOSFET 60 V 27 A, TO-220", alt="SparkFun COM-10349, 1.75 USD in stock on sparkfun.com on 2026-12-25. IRF9Z34N also has the same legs"),
    "bulk":          dict(value="100uF 50V", print="100uF 50V", maker="Panasonic", mpn="EEU-FR1H101", dk=DK + "panasonic-electronic-components/EEU-FR1H101/2433588", usd=0.71, lead=0.6,
                          name="Electrolytic capacitor 100 uF 50 V, 8 x 11.5 mm, low ESR", alt="any 100 uF 50 V low ESR type of 8 x 11.5 or 8 x 13 mm. Not a 10 mm can, it is too high"),
    "cer":           dict(value="100nF", print="100n", maker="Vishay", mpn="K104K15X7RF53L2", dk=DK + "vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506", usd=0.27, lead=0.5,
                          name="Ceramic capacitor 100 nF 50 V X7R, 2.5 mm legs", alt="AliExpress, option 100NF " + AE + "32973259342.html"),
    "r1w":           dict(value="1R 1W", print="1R 1W", maker="Yageo", mpn="KNP1WSJT-52-1R", dk=DK + "yageo/KNP1WSJT-52-1R/9119596", usd=0.19, lead=0.6,
                          name="Resistor 1 ohm, 1 W, **wirewound**, 9 x 3.5 mm body", alt="any **wirewound** 1 ohm 1 W axial with a body up to 9.5 x 3.8 mm. No film resistor: the first pulse of the brake is above its limit"),
    "r10k":          dict(value="10k", print="10k", maker="Stackpole", mpn="CF18JT10K0", dk=DK + "stackpole-electronics-inc/CF18JT10K0/1741566", usd=0.10, lead=0.5,
                          name="Resistor 10 k, 1/8 W, 5 %", alt=SET8),
    "r4k7":          dict(value="4k7", print="4k7", maker="Stackpole", mpn="CF14JT4K70", dk=DK + "stackpole-electronics-inc/CF14JT4K70/1741428", usd=0.10, lead=0.6,
                          name="Resistor 4.7 k, 1/4 W, 5 %", alt=SET),
    "r470":          dict(value="470R", print="470R", maker="Stackpole", mpn="CF14JT470R", dk=DK + "stackpole-electronics-inc/CF14JT470R/1741440", usd=0.10, lead=0.6,
                          name="Resistor 470 ohm, 1/4 W, 5 %", alt=SET),
    "r1k":           dict(value="1k", print="1k", maker="Stackpole", mpn="CF14JT1K00", dk=DK + "stackpole-electronics-inc/CF14JT1K00/1741314", usd=0.10, lead=0.6,
                          name="Resistor 1 k, 1/4 W, 5 %", alt=SET),
    "r120":          dict(value="120R", print="120R", maker="Stackpole", mpn="CF18JT120R", dk=DK + "stackpole-electronics-inc/CF18JT120R/1741576", usd=0.10, lead=0.5,
                          name="Resistor 120 ohm, 1/8 W, 5 %", alt=SET8),
    "pins2x2":       dict(value="2 x 2 pins", print="", maker="Sullins", mpn="PREC040SAAN-RC", dk=DK + "sullins-connector-solutions/PREC040SAAN-RC/2774814", usd=0.49, qty=0, lead=0.91, tail=1.6,
                          name="Pin strip 1 x 40, 2.54 mm, cut to length", alt="AliExpress, option 1X20Pin (10PCS) " + AE + "4000988113226.html"),
    "pins1x2":       dict(like="pins2x2", value="2 pins"),
    "button":        dict(value="B3F-1000", print="BTN", maker="Omron", mpn="B3F-1000", dk=DK + "aratas-formerly-omron-components/B3F-1000/33150", usd=0.35, lead=0.8, tail=1.9,
                          name="Push button 6 x 6 mm", alt="AliExpress, option 6x6x5mm " + AE + "4001166999847.html"),
    "led":           dict(value="red 3 mm", print="LED", maker="Vishay", mpn="TLLR4400", dk=DK + "vishay-semiconductor-opto-division/TLLR4400/4074716", usd=0.56, lead=0.71,
                          name="LED red 3 mm, 2 mA type", alt="any red, yellow or green 3 mm LED, not blue or white: AliExpress, option 3mm Box " + AE + "1005005708510866.html"),
    "spare":         dict(value="spare pad", print="", maker="", mpn="", dk="", usd=0, qty=0, bom=False, lead=0.0, name="spare pad", alt=""),
}
# Not soldered to a numbered place: modules, plugs and small items. (name, quantity, maker part, link, USD each, alternative[, True = price is a guess])
EXTRA = [
    ("Seeed Studio XIAO ESP32-S3 (without camera board)", 1, "113991114", DK + "seeed-technology-co-ltd/113991114/19285530", 7.49, ""),
    ("DIP-8 socket, 7.62 mm rows (for U2 and U4)", 2, "1-2199298-2", DK + "te-connectivity-amp-connectors/1-2199298-2/5022039", 0.27, "AliExpress, option 8 PIN " + AE + "32917069084.html"),
    ("Pin strip 1 x 40, for the jumpers and the XIAO", 1, "PREC040SAAN-RC", DK + "sullins-connector-solutions/PREC040SAAN-RC/2774814", 0.49, "AliExpress, option 1X20Pin (10PCS) " + AE + "4000988113226.html"),
    ("Shunt for jumpers (JP1 takes 2)", 4, "QPC02SXGN-RC", DK + "sullins-connector-solutions/QPC02SXGN-RC/2618262", 0.10, "AliExpress, option Shut up + Black " + AE + "1005008466085991.html"),
    ("JST XH housing, 4 pins, robot", 1, "XHP-4", DK + "jst-sales-america-inc/XHP-4/683353", 0.10, ""),
    ("JST XH housing, 6 pins, motor", 1, "XHP-6", DK + "jst-sales-america-inc/XHP-6/1651016", 0.10, ""),
    ("JST XH contact, pack of 100 (needs a crimp tool)", 1, "SXH-001T-P0.6", DK + "jst-sales-america-inc/SXH-001T-P0-6/26213115", 4.71, "no tool needed: JST ASXHSXH22K305 leads, crimped at both ends, cut in half gives two each " + DK + "jst-sales-america-inc/ASXHSXH22K305/6684932"),
]
PERFBOARD = ("Perfboard 5 x 7 cm, plated holes, 3 pack", "Adafruit 4786", DK + "adafruit-industries-llc/4786/13617527", 2.95, "https://www.aliexpress.com/item/1005012467942880.html (choose 5x7cm 5pcs)")

# ------------------------------------------------------------------ parts
# ref: (what to buy, footprint in shapes.py, hole of the footprint origin, quarter turns counter-clockwise, nets in pin order, job)
# group "brake": leave these five out if the gripper has no strong closing springs
BRAKE = ("Q1", "R11", "R9", "R10", "Z1")
PARTS = {
    "U1":   ("xiao_socket", "XIAO_2x07_LowSocket",      "R7",  0, "BRK_SENSE VSENSE DE D3_FREE SDA SCL TX RX CAN_TX BTN_LED CAN_RX 3V3 GND 5V",
             "controller module on two low 1 x 7 sockets, USB-C to the right"),
    "U2":   ("can",         "DIP-8_Socket",             "P4",  2, "CAN_TX GND 5V_REG CAN_RX 3V3 CANL CANH GND",
             "CAN transceiver to the motor"),
    "U3":   ("buck",        "SIP-3_Converter",          "F12", 3, "24V GND 5V_REG",
             "24 V to 5 V converter"),
    "U4":   ("rs485",       "DIP-8_Socket",             "P9",  2, "RX DE DE TX GND A B 3V3",
             "RS485 transceiver to the robot"),
    "J1":   ("xh4",         "JST_XH_B4B-XH-A",          "A5",  1, "24V_IN GND A_BUS B_BUS",
             "robot cable"),
    "J2":   ("xh6",         "JST_XH_B6B-XH-A",          "A10", 1, "CANH CANL GND GND 24V 24V",
             "motor, two contacts each for 24 V and GND"),
    "J3":   ("pads4",       "Pads_1x04",                "R15", 0, "3V3 SCL SDA GND",
             "pads for the angle sensor, later touch sensors"),
    "F1":   ("ptc",         "PTC_Flat_P5.08mm",         "C3",  3, "24V_IN 24V_F",
             "resettable fuse, lies flat"),
    "D1":   ("schottky2",   "D_DO-15_P12.70mm",         "A17", 0, "24V 24V_F",
             "stops a reversed supply and any current back into the robot"),
    "D2":   ("tvs",         "D_DO-15_P10.16mm",         "D15", 3, "24V GND",
             "clamps supply spikes"),
    "D3":   ("schottky1",   "D_DO-41_P10.16mm",         "W10", 2, "5V 5V_REG",
             "stops USB power from feeding the converter"),
    "C1":   ("bulk",        "CP_Flat_D8.0mm_P5.08mm",   "I13", 3, "24V GND",
             "supply buffer, lies flat"),
    "C2":   ("cer",         "C_Radial_P2.54mm",         "O5",  2, "5V_REG GND",
             "supply buffer for U2"),
    "C3":   ("cer",         "C_Radial_P2.54mm",         "V6",  0, "3V3 GND",
             "supply buffer for 3.3 V, under the XIAO"),
    "Q1":   ("pfet",        "TO-220_Flat_TabUp",        "O17", 1, "BRK_GATE BRK 24V",
             "brake transistor, lies flat, metal side up"),
    "R11":   ("r1w",         "R_Wirewound_P12.70mm",     "P17", 3, "BRK GND",
             "limits and measures the brake current"),
    "Z1":   ("zener15",     "D_DO-35_P5.08mm",          "G14", 2, "24V BRK_GATE",
             "protects the gate of Q1"),
    "R9":   ("r10k",        "R_Small_P5.08mm",          "G16", 2, "24V_F BRK_GATE",
             "ties the brake to the robot voltage"),
    "R10":  ("r10k",        "R_Small_P12.70mm",         "S17", 0, "BRK BRK_SENSE",
             "protects pin D0"),
    "R1":   ("r4k7",        "R_Axial_P7.62mm",          "T18", 0, "24V_F VSENSE",
             "supply divider, top"),
    "R2":   ("r470",        "R_Axial_P10.16mm",         "W16", 2, "VSENSE GND",
             "supply divider, bottom"),
    "R3":   ("r10k",        "R_Small_P12.70mm",         "R8",  0, "DE GND",
             "keeps the RS485 driver off at boot"),
    "R4":   ("r4k7",        "R_Axial_P7.62mm",          "Q14", 0, "3V3 SDA",
             "pull-up of the sensor bus"),
    "R5":   ("r4k7",        "R_Axial_P10.16mm",         "W12", 2, "3V3 SCL",
             "pull-up of the sensor bus"),
    "R6":   ("r1k",         "R_Axial_P7.62mm",          "S2",  1, "LED_R BTN_LED",
             "LED current"),
    "R7":   ("r120",        "R_Small_P7.62mm",          "K7",  1, "B TERM",
             "RS485 end resistor"),
    "R8":   ("r120",        "R_Small_P10.16mm",         "K2",  1, "CANH CTERM",
             "CAN end resistor"),
    "JP1":  ("pins2x2",     "PinHeader_2x02",           "G6",  0, "A A_BUS B_BUS B",
             "A and B swap"),
    "JP2":  ("pins1x2",     "PinHeader_1x02",           "J9",  3, "TERM A",
             "RS485 end resistor on or off"),
    "JP3":  ("pins1x2",     "PinHeader_1x02",           "J6",  3, "CTERM CANL",
             "CAN end resistor on or off"),
    "SW1":  ("button",      "SW_Push_6mm",              "T3",  0, "BTN_LED - GND -",
             "user button"),
    "LED1": ("led",         "LED_D3.0mm",               "T2",  0, "LED_R 3V3",
             "status light"),
    "TP1":  ("spare",       "Pad_1x01",                 "U14", 0, "D3_FREE",
             "spare pad of the free pin D3"),
}

# ------------------------------------------------------------------ copper on the bottom side: runs from hole to hole
TRACKS = {
    "24V_IN":    ["A5 A1 C1"],
    "24V_F":     ["C3 C4", "C16 C17 K17 K18 T18", "G16 G17"],
    "24V":       ["A14 A17", "A15 D15 D13 O13 O15", "F12 F13", "G13 G14"],
    "GND":       ["A6 B6 B2 D2 D1 O1 O2 R2 R1 X1 X6 W6 W8", "N1 N5", "R2 R3 T3",
                  "A13 A12 C12 C11 I11 I12 P12 P15 Q15 Q16 U16 U15", "L9 M9 M12"],
    "5V_REG":    ["F10 J10 J11 L11 L10", "S10 O10 O3 P3"],
    "5V":        ["W10 W9 X9 X7"],
    "3V3":       ["M4 M6 N6 N11 Q11 Q14 R14 R15", "U2 V2 V11 W11 W12"],
    "BRK":       ["O16 P16 P17 S17"],
    "BRK_GATE":  ["E14 E16", "E15 N15 N17 O17"],
    "BRK_SENSE": ["X13 X17"],
    "CANH":      ["A10 A9 D9", "D5 D3 E3 E2 M2"],
    "CANL":      ["A11 B11 B10 E10 E9 I9", "I5 J5 J3 M3"],
    "CTERM":     ["J6 K6"],
    "CAN_TX":    ["S7 S6 R6 R5 Q5", "Q1 P1"],
    "CAN_RX":    ["P4 U4 U7"],
    "SDA":       ["T13 T15"],
    "SCL":       ["S12 S15"],
    "VSENSE":    ["W13 W18"],
    "TX":        ["R13 R11 T11 T9 P9"],
    "RX":        ["P6 Q6 Q7 R7"],
    "DE":        ["P7 P8 U8 U12 V12 V13"],
    "A":         ["G6 F6", "F8 M8"],
    "B":         ["H7 M7"],
    "A_BUS":     ["A7 C7 C6 E6 E5 H5 H6"],
    "B_BUS":     ["A8 D8 D7 G7"],
    "TERM":      ["J9 K9 K10"],
    "BTN_LED":   ["S5 T5 T7"],
    "LED_R":     ["S2 T2"],
    "D3_FREE":   ["U13 U14"],
}

# ------------------------------------------------------------------ straight wires on the component side
JUMPERS = [
    ("W1", "24V_F", "C4", "C16"),
    ("W2", "GND", "L1", "L9"),
    ("W3", "CANH", "D5", "D9"),
    ("W4", "CANL", "I5", "I9"),
    ("W5", "A", "F6", "F8"),
    ("W6", "5V_REG", "L10", "O10"),
    ("W7", "CAN_TX", "Q1", "Q5"),
    ("W8", "3V3", "Q11", "V11"),
]

# ------------------------------------------------------------------ silkscreen
PIN_TEXTS = [("J1", 1, "24V"), ("J1", 2, "GND"), ("J1", 3, "A"), ("J1", 4, "B"),
             ("J2", 1, "CH"), ("J2", 2, "CL"), ("J2", 3, "GND"), ("J2", 4, "GND"), ("J2", 5, "24V"), ("J2", 6, "24V"),
             ("J3", 1, "3V3"), ("J3", 2, "SCL"), ("J3", 3, "SDA"), ("J3", 4, "GND"),
             ("U1", 1, "D0"), ("U1", 14, "5V"), ("C1", 1, "+")]
TEXTS = [dict(text="USB", at=(68.6, 26.27), rot=90)]  # fixed texts: dict(text, at=(x, y), rot, size, side)
NOTES = [       # texts that find their own place near a part: dict(text, near = part, side)
    dict(text="RED WIRE = GND", near="J1", side="B"),
    dict(text="JP1 1-2 3-4: NORMAL\nJP1 1-3 2-4: SWAP A B", near="JP1", side="B"),
    dict(text="JP2 ON: 120 OHM RS485", near="JP2", side="B"),
    dict(text="JP3 ON: 120 OHM CAN", near="JP3", side="B"),
    dict(text="BRAKE: Q1 R9 R10 R11 Z1", near="Q1", side="B"),
    dict(text="USB: UNPLUG J1 FIRST", near="U1", side="B"),
    dict(text="OLGA BOARD REV " + REV, near="C1", side="B"),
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
