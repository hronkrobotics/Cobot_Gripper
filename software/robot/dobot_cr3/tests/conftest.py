import sys
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[3] / 'host')]


@pytest.fixture
def clock(monkeypatch):
    """Fake time: sleep() returns at once and moves the clock."""
    now = [100.0]
    monkeypatch.setattr(time, 'perf_counter', lambda: now[0])
    monkeypatch.setattr(time, 'sleep', lambda s: now.__setitem__(0, now[0] + s))
    return now
