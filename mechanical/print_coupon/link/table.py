"""Coupon for OLGA Link: python cadkit/printing.py print_coupon/link"""
import os
import sys

sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import coupon                                                          # noqa: E402
from frames import I                                                   # noqa: E402

NAME, DOC = 'Coupon Link', 'Coupon Link'
OPENINGS = (0,)
JOINTS, LINKS, DRIVE = [], [], None
PARTS, CH = coupon.table('link')
from gdt_shared_printed import COUPON_LINK as DRAW                           # noqa: E402,F401  inspection sheet of the piece Key 1
FITS = []


def groups(o):
    return {'body': I}
