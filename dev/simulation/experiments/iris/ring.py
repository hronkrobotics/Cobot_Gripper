"""ring.py: how much do two or three fingers bend a thin tube?

    python ring.py            writes data/ring.csv, needs numpy only

The tube is a thin ring of radius R. n fingers press on it from outside, all with the same force F, at equal angles.
Three ways to the same numbers, they have to agree:
    formula     moment under a finger = F R / 2 (n / pi - cot(pi / n))
    series      sum over the waves k = n, 2n, 3n ... of the ring
    elements    the ring as 720 straight beams, solved as a frame
Thin ring means: the wall is thin against the radius, the material stays elastic, every finger touches along a line.
"""
import csv
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
pi = math.pi


def moment(n):
    """largest bending moment of the wall, under a finger, in parts of F R"""
    return .5 * (n / pi - 1 / math.tan(pi / n))


def between(n):
    """moment in the middle between two fingers, in parts of F R. The wall is bent the other way there"""
    return .5 * (n / pi - 1 / math.sin(pi / n))


def inward(n, angle, waves=400):
    """how far the wall moves toward the middle, in parts of F R^3 / (E I). angle 0 is under a finger"""
    k = n * np.arange(1, waves + 1)
    return n / pi * (np.cos(np.multiply.outer(angle, k)) / (k ** 2 - 1.0) ** 2).sum(-1)


def series(n, waves=200_000):
    """the moment under a finger again, as a sum over the waves"""
    k = n * np.arange(1.0, waves + 1)
    return n / pi * float((1 / (k ** 2 - 1)).sum())


def elements(n, parts=720, stiff=1e7):
    """the same ring as a frame of straight beams, R = E I = F = 1. Gives moment under a finger and way of the wall there.
    stiff = E A, so large that the ring does not get shorter"""
    a = 2 * pi * np.arange(parts) / parts
    x, y = np.cos(a), np.sin(a)
    K, f = np.zeros((3 * parts, 3 * parts)), np.zeros(3 * parts)
    L = math.hypot(x[1] - x[0], y[1] - y[0])
    k = np.zeros((6, 6))
    k[np.ix_([0, 3], [0, 3])] = stiff / L * np.array([[1, -1], [-1, 1]])
    k[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = 1 / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    turn = []
    for i in range(parts):
        j = (i + 1) % parts
        c, s = (x[j] - x[i]) / L, (y[j] - y[i]) / L
        T = np.zeros((6, 6))
        T[:3, :3] = T[3:, 3:] = [[c, s, 0], [-s, c, 0], [0, 0, 1]]
        d = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
        K[np.ix_(d, d)] += T.T @ k @ T
        turn.append((d, T))
    hit = [parts // n * q for q in range(n)]
    for i in hit:
        f[3 * i:3 * i + 2] -= x[i], y[i]
    hold = np.zeros((3, 3 * parts))                                       # the ring may not fly away and not turn: mean movement is zero
    hold[0, 0::3], hold[1, 1::3], hold[2, 0::3], hold[2, 1::3] = 1, 1, -y, x
    u = np.linalg.solve(np.block([[K, hold.T], [hold, np.zeros((3, 3))]]), np.concatenate([f, np.zeros(3)]))[:3 * parts]
    d, T = turn[hit[1]]
    return abs(float((k @ T @ u[d])[2])), -float(u[3 * hit[1]] * x[hit[1]] + u[3 * hit[1] + 1] * y[hit[1]])


def main():
    rows = []
    for n in (2, 3):
        m, w = elements(n)
        rows.append({'fingers': n, 'moment_under_a_finger_FR': round(moment(n), 4), 'the_same_as_a_series': round(series(n), 4), 'the_same_with_720_beams': round(m, 4), 'moment_between_two_fingers_FR': round(between(n), 4),
                     'wall_moves_in_FR3_per_EI': round(float(inward(n, 0.0)), 5), 'the_same_with_720_beams_': round(w, 5),
                     'moment_same_total_SR': round(moment(n) / n, 4), 'wall_moves_in_same_total_SR3_per_EI': round(float(inward(n, 0.0)) / n, 5)})
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    with open(os.path.join(HERE, 'data', 'ring.csv'), 'w', encoding='utf-8-sig', newline='') as h:
        t = csv.DictWriter(h, list(rows[0]), lineterminator='\n')
        t.writeheader()
        t.writerows(rows)
    for r in rows:
        print(r)
    a, b = rows
    print(f"Same total force: two fingers bend the wall {a['moment_same_total_SR'] / b['moment_same_total_SR']:.2f} times more than three, and push it in {a['wall_moves_in_same_total_SR3_per_EI'] / b['wall_moves_in_same_total_SR3_per_EI']:.1f} times as far")


if __name__ == '__main__':
    main()
