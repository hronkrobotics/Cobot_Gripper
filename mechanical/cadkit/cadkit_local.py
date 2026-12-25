"""import this first: part scripts that say "from fx import ..." then use the local back end instead of Fusion"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import fx_local                                                      # noqa: E402
sys.modules['fx'] = fx_local
