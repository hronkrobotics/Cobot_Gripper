"""Coupon for OLGA Iris: python cadkit/printing.py print_coupon/iris"""
import os
import sys

sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import coupon                                                          # noqa: E402
from frames import I                                                   # noqa: E402

NAME, DOC = 'Coupon Iris', 'Coupon Iris'
OPENINGS = (0,)
JOINTS, LINKS, DRIVE = [], [], None
PARTS, CH = coupon.table('iris')
FITS = []


def groups(o):
    return {'body': I}
