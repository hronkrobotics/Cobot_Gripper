"""Gripper on a Universal Robots arm, driven from a PC. Moves only the gripper, never the arm.

e-Series, tool RS485 forwarded by the "RS485" URCap:
    python ur_gripper.py socket://192.168.0.10:54321      straight over the network
    python ur_gripper.py /tmp/ttyUR                       serial device made by socat or the UR ROS 2 driver
CB3, or any arm with a USB-RS485 adapter on the PC:
    python ur_gripper.py COM5
No robot:
    python ur_gripper.py --fake           (--fake link, --fake iris: the other hands)
Home the gripper before, once after the assembly (software/host).
BoardSilent and BrakeBroken mean: switch the tool 24 V off at once. This program cannot do that, see the README.
"""
import argparse
import sys
import time
from pathlib import Path

try:
    import cobot_gripper  # noqa: F401
except ImportError:                       # not installed: use the copy in this repository
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'host'))
from cobot_gripper import PATIENCE, BoardSilent, BrakeBroken, Gripper, GripperError
from cobot_gripper.geometry import KINDS, tip_move


HOW_OFF = ('On an e-Series arm: tab I/O on the teach pendant, Tool Output, Voltage 0. Not at hand, or the voltage cannot be changed there: press the '
           'emergency stop, it cuts the tool 24 V too. On a CB3 arm use the tab I/O, or switch the arm off')


def connect(port):
    """Use it like Gripper(port). If the board gives no good answer for 4 s, it raises BoardSilent, which says what a person has to do."""
    return Gripper(port, patience=PATIENCE, how_off=HOW_OFF)


def latency(g, n=50):
    """Mean and longest time in ms for one status read. The tool port of the arm adds a few ms."""
    times = []
    for _ in range(n):
        t = time.perf_counter()
        g.status()
        times.append((time.perf_counter() - t) * 1000)
    return sum(times) / n, max(times)


def demo(g):
    print('one status read: %.1f ms, slowest %.1f ms' % latency(g))
    print('activate, open fingers close first:', g.activate())
    kind = g.type
    print('type:', kind.name.lower())
    print('open to 70 mm:', g.open(70))                   # 10 mm wider than the part
    s = g.close(width=60, force=20)
    print(f'holding a part, about {s.mm:.0f} mm wide' if s.holding else 'nothing between the pads')
    print(f'fingertips: from 70 to {s.mm:.0f} mm the arm must move {tip_move(kind, 70, s.mm):.1f} mm along its tool Z to keep them at one height')
    print('open again:', g.open(70))
    for text in g.warnings():
        print('WARNING:', text)
    print('park:', 'stays open without power' if g.park() else 'this gripper cannot park, without the 24 V its fingers close')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('port', nargs='?', help='socket://ROBOT_IP:54321, /tmp/ttyUR or COM5')
    ap.add_argument('--fake', nargs='?', const='rail', choices=KINDS, help='use a simulated gripper behind a TCP port')
    a = ap.parse_args(argv)
    if a.fake:
        from cobot_gripper.sim import SimGripper, SimServer
        a.port = SimServer(SimGripper(a.fake, part=60), port=0).start().url
    if not a.port:
        ap.error('give a port or --fake')
    try:
        with connect(a.port) as g:
            demo(g)
    except (BoardSilent, BrakeBroken) as e:
        print(f'\n*** {e}\n' + ('' if isinstance(e, BoardSilent) else f'*** {HOW_OFF}\n'), file=sys.stderr)
        return 2
    except (OSError, GripperError) as e:
        print('error:', e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
