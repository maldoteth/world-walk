"""Lewes Castle: the shell keep on its mound, with two eight-sided towers and what is left of the ring wall. Plan and heights are measured in the national laser scan; the windows follow the usual look of its towers.

u runs east, v runs north, both from the middle of the court. Heights are above the court.
"""
import math, sys
import numpy as np
from gothic import Stone

S = Stone()
COLORS = {"stone": "#a39e92", "ashlar": "#c4b89e", "lead": "#8f918f", "wood": "#5b4632", "glass": "#39424a"}
FOOT = -9.0


def tower(u, v, wide, floor, top, spin, windows, slits=()):
    """An eight-sided flint tower with stone corners and battlements. Sides are numbered from east, counterclockwise."""
    r = wide / math.cos(math.pi / 8)
    ring = [(u + r * math.cos(spin + math.pi / 8 * (2 * k - 1)), v + r * math.sin(spin + math.pi / 8 * (2 * k - 1))) for k in range(8)]
    for k in range(8):
        a, b = ring[k], ring[(k + 1) % 8]
        half = math.dist(a, b) / 2
        # Tall pointed windows light the two upper rooms, and slits the lowest one.
        holes = [dict(at=half, sill=s, wide=1.15, spring=1.35, arch="point", lights=2, bar=0.1) for s in ((1.6, 5.4) if k in windows else ())]
        holes += [dict(at=half, sill=s, wide=0.3, spring=1.2, arch="point", hood=False, glass="wood") for s in ((3.0, 6.2) if k in slits else ())]
        S.wall(a, b, FOOT, floor, holes, kind="stone", strings=[(floor - 0.1, 0.24, 0.16)], deep=0.6)
        S.parapet(a, b, floor - 0.1, top, 0.55, notch=1.35, kind="stone")
        # Dressed stone up each corner.
        out = (np.array(a) - (u, v)) / math.dist(a, (u, v))
        side = np.array([-out[1], out[0]])
        for n, z in enumerate(np.arange(FOOT, floor - 0.3, 0.42)):
            w = 0.34 if n % 2 else 0.22
            at = np.array(a) - out * 0.12
            S.prism("ashlar", [at - side * w, at + out * 0.17, at + side * w, at - out * 0.2], z, z + 0.4)
    S.prism("lead", ring, floor - 0.4, floor - 0.15)
    return ring


def curtain(line, tops, thick, low=FOOT):
    """A ruined wall along a line, with its broken top at the given heights."""
    p = np.asarray(line, float)
    at = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    n = max(2, round(at[-1] / 0.8))
    t = np.linspace(0, at[-1], n + 1)
    m = np.stack([np.interp(t, at, p[:, k]) for k in (0, 1)], 1)
    d = np.gradient(m, axis=0)
    side = np.stack([d[:, 1], -d[:, 0]], 1) / np.hypot(*d.T)[:, None] * thick / 2
    # Uneven by a hand's width, like flint that has lost its cap.
    high = np.interp(t, at, tops) + 0.13 * np.sin(t * 2.4) + 0.09 * np.sin(t * 5.1 + 1)
    r, l = m + side, m - side
    for i in range(n):
        S.quad("stone", (*r[i], low), (*r[i + 1], low), (*r[i + 1], high[i + 1]), (*r[i], high[i]))
        S.quad("stone", (*l[i + 1], low), (*l[i], low), (*l[i], high[i] - 0.1), (*l[i + 1], high[i + 1] - 0.1))
        S.quad("stone", (*r[i], high[i]), (*r[i + 1], high[i + 1]), (*l[i + 1], high[i + 1] - 0.1), (*l[i], high[i] - 0.1))
    S.quad("stone", (*l[0], low), (*r[0], low), (*r[0], high[0]), (*l[0], high[0] - 0.1))
    S.quad("stone", (*r[-1], low), (*l[-1], low), (*l[-1], high[-1] - 0.1), (*r[-1], high[-1]))


tower(1.1, -9.2, 3.95, 9.0, 10.6, 0.0, {4, 5, 6, 7, 0}, {1, 3})
tower(-16.1, 1.6, 3.65, 9.0, 10.5, math.radians(8), {2, 3, 4, 5}, {6, 1})
# The stair turret of the south tower.
S.turned([(1.15, FOOT), (1.15, 10.9), (1.3, 10.9), (1.3, 11.3), (0, 11.5)], "stone", 10, (-1.6, -6.4))
curtain([(-13.2, -0.4), (-11.4, -2.2), (-8.6, -4.6), (-5.6, -6.3), (-2.6, -6.9)], [6.6, 6.0, 6.0, 6.0, 6.2], 1.9)
curtain([(4.6, -6.7), (7.4, -5.6), (9.8, -4.0), (11.6, -1.9), (12.8, 0.9)], [6.6, 6.4, 6.9, 6.6, 5.0], 1.9)
# The rest of the ring stands no higher than a garden wall.
curtain([(12.8, 0.9), (12.4, 4.4), (11.6, 8.0), (12.8, 11.4)], [2.4, 1.1, 1.0, 1.1], 0.9, -3)
# Steps from the court to the door of the south tower.
for k in range(12):
    S.block("ashlar", -2.0 + 0.28 * k, -4.9, -1.72 + 0.28 * k, -3.6, -1, 0.2 * (k + 1))
S.block("ashlar", 1.36, -5.4, 3.0, -3.6, -1, 2.4)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
