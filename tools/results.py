"""One command for all result pages. It reads the result files and writes docs/results/: pages, charts and tables.

    python tools/results.py                       everything
    python tools/results.py strength picking      only these pages. The overview is always written again
    python tools/results.py --list                all campaigns, their state and their files
    python tools/results.py --check               changes nothing. Says which pages are older than their data, exit code 1 if there is one
    python tools/results.py --accept NAME "why"   this result still counts for the parts of today, although a part file has changed
    python tools/results.py --older NAME "why"    this result belongs to older parts

NAME is a campaign, or a campaign and a hand: strength_rail, play.link. Needs Python 3 with numpy and matplotlib, nothing else.
No number is typed into a page or a chart. How it works and how to add a campaign: tools/results/__init__.py
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import core                                                # noqa: E402  (the folder tools/results, not this file)

if __name__ == '__main__':
    sys.exit(core.main(sys.argv[1:]))
