"""The Bargate, Southampton's medieval gate. Plan and heights are measured in the national laser scan; the openings follow the usual look of its two fronts.

u runs east, v runs north, both from the point on the map. Heights are above the street.
"""
import math, sys
import numpy as np
from gothic import Stone

S = Stone()
COLORS = {"ashlar": "#a69c8b", "stone": "#9a9080", "lead": "#8f918f", "paint-red": "#a2362d", "paint-blue": "#2f4f85"}
point = lambda at, sill, wide, spring, lights=1, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, bar=0.12, **k)
TOP = 11.4


def crown(a, b, low=TOP, high=12.8, corbels=True):
    """Battlements that stand out over a row of small arches."""
    S.parapet(a, b, low - 0.25, high, 0.5, notch=1.5)
    d = np.array(b, float) - a
    long = np.linalg.norm(d)
    d /= long
    out = np.array([d[1], -d[0]])
    if corbels:
        n = max(2, round(long / 0.95))
        for k in range(n):
            m = np.array(a) + d * long * (k + 0.5) / n
            q = [m - d * 0.18, m + d * 0.18]
            f = [tuple(q[0]), tuple(q[0] + out * 0.42), tuple(q[1] + out * 0.42), tuple(q[1])]
            S.prism("ashlar", f, low - 0.9, low + 0.1, bottom=True)
        e = [tuple(np.array(a)), tuple(np.array(a) + out * 0.45), tuple(np.array(b) + out * 0.45), tuple(np.array(b))]
        S.prism("ashlar", e, low, low + 0.35, bottom=True)


# The gate hall over its vaulted passage. South front, with four windows and the king in his niche.
W, E, SOUTH, NORTH = -7.4, 11.2, -9.6, 1.6
MID = 1.9
long = E - W
S.wall((W, SOUTH), (E, SOUTH), 0, TOP, [dict(at=MID - W, sill=0, wide=3.9, spring=2.6, arch="point", through=13.0), dict(at=MID - W - 5.4, sill=0.05, wide=2.1, spring=1.9, arch="point", door=True), dict(at=MID - W + 5.4, sill=0.05, wide=2.1, spring=1.9, arch="point", door=True)]
       + [point(long / 2 + d, 6.0, 1.25, 1.8, 2) for d in (-6.6, -3.0, 3.0, 6.6)] + [point(MID - W, 6.6, 1.1, 2.0, glass="ashlar")], strings=[(5.4, 0.22, 0.2), (10.9, 0.26, 0.22)], deep=0.9)
crown((W, SOUTH), (E, SOUTH), corbels=False)
S.turned([(0.34, 6.7), (0.3, 7.9), (0.16, 8.1), (0.18, 8.45), (0, 8.55)], "stone", 8, (MID, SOUTH + 0.15))
for a, b in (((E, SOUTH), (E, NORTH)), ((W, NORTH), (W, SOUTH))):
    S.wall(a, b, 0, TOP, [point(5.6, 6.2, 1.1, 1.7, 2)], strings=[(10.9, 0.26, 0.22)], deep=0.7)
    crown(a, b, corbels=False)
S.block("lead", W + 0.3, SOUTH + 0.3, E - 0.3, NORTH + 1, TOP - 0.3, TOP - 0.1)
# The two round towers of the north front.
for u in (-5.1, 8.9):
    ring = [(u + 2.7 * math.cos(2 * math.pi * k / 16), 1.4 + 2.7 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    for k in range(16):
        a, b = ring[k], ring[(k + 1) % 16]
        if a[1] < NORTH - 0.4 and b[1] < NORTH - 0.4:
            continue
        S.wall(a, b, 0, TOP, [point(math.dist(a, b) / 2, 5.6, 0.26, 1.3, glass="wood", hood=False)] if k % 3 == 1 else [], strings=[(1.0, 0.2, 0.2), (10.9, 0.24, 0.2)], deep=0.4)
    S.prism("lead", ring, TOP - 0.3, TOP - 0.1)
    S.parapet((u + 2.7, NORTH + 0.6), (u + 1.9, NORTH + 1.8), TOP - 0.25, 12.8, 0.45)
    for k in range(1, 8):
        if k % 2:
            S.parapet(ring[k], ring[k + 1], TOP - 0.25, 12.8, 0.45)
        else:
            S.parapet(ring[k], ring[k + 1], TOP - 0.25, 12.0, 0.45)
# The great front between them: three sides over the arch.
front = [(7.4, 1.6), (6.4, 5.0), (4.3, 6.4), (-0.5, 6.4), (-2.6, 5.0), (-3.6, 1.6)]
for k, (a, b) in enumerate(zip(front, front[1:])):
    l = math.dist(a, b)
    windows = [dict(at=l / 2, sill=0, wide=3.3, spring=2.7, arch="point", through=3.0), point(l / 2 - 1.2, 7.6, 0.8, 1.2, glass="wood"), point(l / 2 + 1.2, 7.6, 0.8, 1.2, glass="wood")] if k == 2 else [point(l / 2, 7.2, 0.5, 1.4, glass="wood")]
    S.wall(a, b, 0, 12.2, windows, strings=[(0.9, 0.24, 0.22), (6.6, 0.24, 0.2)], deep=1.1 if k == 2 else 0.6)
    crown(a, b, 12.2, 13.6)
S.prism("lead", front, 11.9, 12.1)
# People walk through the middle, where the older and wider passage meets the arch of the north front.
S.wall((MID - 2.4, 3.4), (MID + 2.4, 3.4), 0, 6.2, [dict(at=2.4, sill=0, wide=3.3, spring=2.7, arch="point", through=0.01, hood=False)])
# A row of painted shields over the arch.
for k in range(5):
    u = -0.05 + 0.98 * k
    for c, kind in enumerate(("paint-red", "paint-blue")):
        f = [(u - 0.3 + 0.3 * c, 6.46, 6.95), (u + 0.3 * c, 6.46, 6.95), (u + 0.3 * c, 6.46, 6.25 if c == 0 else 6.45), (u - 0.3 + 0.3 * c, 6.46, 6.45 if c == 0 else 6.25)]
        S.quad(kind, *f)
# The small bell tower on the roof, and the lower rooms at each side.
S.block("ashlar", 1.3, 3.2, 2.7, 4.6, 11.9, 15.0)
S.cone("lead", [(1.1, 3.0), (2.9, 3.0), (2.9, 4.8), (1.1, 4.8)], 15.0, (2.0, 3.9, 16.4))
for u0, u1, v0, v1, h in ((E, 13.6, -9.0, -1.2, 9.4), (-10.0, W, -3.2, -0.4, 3.6)):
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
        S.wall(a, b, 0, h, [point(math.dist(a, b) / 2, h * 0.5, 0.6, 1.0)] if math.dist(a, b) > 2 else [])
        S.parapet(a, b, h - 0.2, h + 0.7)
    S.block("lead", u0 + 0.2, v0 + 0.2, u1 - 0.2, v1 - 0.2, h - 0.2, h)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
