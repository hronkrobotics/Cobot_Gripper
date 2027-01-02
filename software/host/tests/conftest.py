import time

import pytest

from cobot_gripper import Gripper, RtuBus
from cobot_gripper.sim import SimGripper


@pytest.fixture
def clock(monkeypatch):
    """Fake time: sleep() returns at once and moves the clock, so moves take no real time."""
    now = [100.0]
    monkeypatch.setattr(time, 'perf_counter', lambda: now[0])
    monkeypatch.setattr(time, 'sleep', lambda s: now.__setitem__(0, now[0] + s))
    return now


@pytest.fixture(params=['rail', 'link', 'iris'])
def sim(clock, request):
    return SimGripper(request.param)


@pytest.fixture
def g(sim):
    return Gripper(RtuBus(sim))
