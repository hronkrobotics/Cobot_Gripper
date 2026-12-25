"""Writes olga_board/kicad, olga_board/jlcpcb, olga_board/docs and the tables in olga_board/README.md from board.py.

python make.py && python check.py
Needs: numpy, scipy, shapely, matplotlib, gerbonara
"""
import os
import time

import board as B
import docs
import draw
import gerber
import kicad

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    t = time.time()
    kicad.write_all(os.path.join(ROOT, "kicad"), B.PROJECT)
    print("kicad   %4.1f s" % (time.time() - t))
    gerber.write_all(os.path.join(ROOT, "jlcpcb"), B.PROJECT)
    print("jlcpcb  %4.1f s" % (time.time() - t))
    draw.write_all(ROOT, B.PROJECT)
    docs.write_all(ROOT)
    print("docs    %4.1f s" % (time.time() - t))
    print("%d parts, %d wires, %d nets. Now run check.py" % (len(B.PARTS), len(B.JUMPERS), len(B.NETS)))


if __name__ == "__main__":
    main()
