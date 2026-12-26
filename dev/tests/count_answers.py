"""Asks the gripper 1000 times and counts the answers that got lost (test T05, F1 and F2). It only reads, nothing moves.

    python count_answers.py COM5            the port of your USB to RS485 adapter, see: cobot-gripper ports
    python count_answers.py COM5 200        only 200 questions

Needs: pip install pyserial
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'software', 'host'))
from cobot_gripper import gripper_registers as reg                     # noqa: E402
from cobot_gripper.modbus import ModbusError, RtuBus                   # noqa: E402


def main(a):
    if not a or not all(q.isdigit() for q in a[1:]):
        sys.exit(__doc__)
    n, lost, bus = int(a[1]) if a[1:] else 1000, 0, RtuBus(a[0], retries=0)      # retries=0: the normal programs ask again by themselves, that would hide a bad cable
    for _ in range(n):
        try:
            bus.read(reg.STATUS, 8)
        except ModbusError:
            lost += 1
    bus.close()
    print(f'{lost} of {n} answers lost')
    if lost == n:
        print('No answer at all. 24 V on? Right port? A and B the right way round (jumper JP1)?')
    return 1 if lost > 1 else 0


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv[1:]))
    except OSError as e:
        sys.exit(f'ERROR: {e}')
