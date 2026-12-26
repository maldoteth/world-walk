"""Arundel Cathedral, opened in 1873: a tall French Gothic church above the town, with a rose window over its west door and a tower that was never built above its lowest stage.
The plan, ridge, eaves, aisles, transepts and the tops of the buttresses are measured in the national laser scan. The windows follow the usual look of the church.

u runs east along the church, v runs north from its middle line. Heights are above the pavement at its west end.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -12.5
S = Stone()
COLORS = {"ashlar": "#c4b28c", "slate": "#676e76", "lead": "#8b9196", "wood": "#54402f", "glass": "#333c47"}
IN, OUT, W, X0, X1, E, FOOT = 5.2, 9.5, -32.4, -1.8, 8.8, 18.8, -2.5
EAVES, RIDGE, AISLE, JOIN = 21.6, 28.1, 13.2, 16.0
gothic = lambda at, sill, wide, spring, lights=1, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, **k)
sides = lambda u0, u1, v: ((u1, v), (u0, v)) if v > 0 else ((u0, v), (u1, v))
along = lambda s, a, spots: [abs(u - a[0]) for u in spots]


def pier(u, v, s, top=16.2, tip=19.4):
    """A buttress of the aisle, with its pinnacle and the half arch that holds up the tall wall."""
    S.prism("ashlar", [(u - 0.55, v), (u + 0.55, v), (u + 0.55, v + s * 1.5), (u - 0.55, v + s * 1.5)], FOOT, 0.2)
    S.buttress((u, v), (0, s), [(1.5, 5.4), (1.15, 12.4)], 1.1)
    S.block("ashlar", u - 0.5, v - s * 0.5, u + 0.5, v + s * 0.75, AISLE - 1, top)
    S.pinnacle(u, v + s * 0.15, top, tip, 0.5)
    S.flyer((u, v - s * 0.4, top - 0.5), (u, s * (IN + 0.05), 20.2), 0.5, 0.6, 1.5)


def side(s, u0, u1, bays, skip=()):
    step = (u1 - u0) / bays
    mids = [u0 + step * (k + 0.5) for k in range(bays)]
    a, b = sides(u0, u1, s * IN)
    S.wall(a, b, JOIN - 1, EAVES, [gothic(x, 16.6, 2.3, 2.5, 3, bar=0.13) for x in along(s, a, mids)], strings=[(16.2, 0.22, 0.16), (EAVES - 0.3, 0.3, 0.26)], deep=0.6)
    S.parapet(a, b, EAVES, EAVES + 0.9, pierced=True)
    a, b = sides(u0, u1, s * OUT)
    S.wall(a, b, FOOT, AISLE, [gothic(x, 3.6, 2.2, 5.2, 2, bar=0.14) for k, x in enumerate(along(s, a, mids)) if k not in skip], strings=[(0.9, 0.34, 0.24), (3.1, 0.24, 0.18), (AISLE - 0.3, 0.3, 0.24)], deep=0.65)
    S.parapet(a, b, AISLE, AISLE + 0.8, pierced=True)
    S.lean(a, b, OUT - IN, AISLE + 0.1, JOIN, "slate", 1.2)
    return [u0 + step * k for k in range(bays + 1)]


# The nave of six bays and the choir of two, with an aisle on each side.
for s in (1, -1):
    for u in side(s, W, X0, 6, skip=(0, 1) if s > 0 else (0,))[1:-1]:
        if s < 0 or u > -23:
            pier(u, s * OUT, s)
        S.buttress((u, s * IN), (0, s), [(0.35, EAVES - 0.6)], 0.7)
        S.pinnacle(u, s * (IN + 0.1), EAVES, EAVES + 2.6, 0.26)
    for u in side(s, X1, E, 2)[1:]:
        pier(u, s * OUT, s)
        S.pinnacle(u, s * (IN + 0.1), EAVES, EAVES + 2.6, 0.26)
S.ridge((W + 0.3, 0), (E, 0), IN - 0.15, EAVES + 0.1, RIDGE, "slate", 0)

# The rounded east end, with a low walk around it.
rim = lambda r, deg: (E + r * math.sin(math.radians(deg)), -r * math.cos(math.radians(deg)))
turns = [0, 36, 72, 108, 144, 180]
for p, q in zip(turns, turns[1:]):
    a, b = rim(IN, p), rim(IN, q)
    S.wall(a, b, JOIN - 1, EAVES, [gothic(math.dist(a, b) / 2, 16.6, 1.8, 2.7, 2, bar=0.12)], strings=[(16.2, 0.22, 0.16), (EAVES - 0.3, 0.3, 0.26)], deep=0.6)
    S.parapet(a, b, EAVES, EAVES + 0.9, pierced=True)
    S.tri("slate", (*a, EAVES + 0.1), (*b, EAVES + 0.1), (E, 0, RIDGE))
    c, d = rim(8.2, p), rim(8.2, q)
    if p == 0:
        c = (E, -OUT)
    if q == 180:
        d = (E, OUT)
    S.wall(c, d, FOOT, 12.4, [gothic(math.dist(c, d) / 2, 3.6, 2.2, 5.0, 2, bar=0.14)], strings=[(0.9, 0.34, 0.24), (3.1, 0.24, 0.18), (12.1, 0.3, 0.24)], deep=0.65)
    S.parapet(c, d, 12.4, 13.2, pierced=True)
    S.quad("slate", (*c, 12.5), (*d, 12.5), (*b, JOIN), (*a, JOIN))
for deg in turns[1:-1]:
    o = (math.sin(math.radians(deg)), -math.cos(math.radians(deg)))
    at = rim(8.2, deg)
    S.buttress(at, o, [(1.5, 5.4), (1.15, 11.6)], 1.0)
    side_ = np.array([-o[1], o[0]]) * 0.45
    S.prism("ashlar", [np.array(at) - side_ - np.array(o) * 0.5, np.array(at) - side_ + np.array(o) * 0.7, np.array(at) + side_ + np.array(o) * 0.7, np.array(at) + side_ - np.array(o) * 0.5], 11, 16)
    S.pinnacle(at[0] + o[0] * 0.1, at[1] + o[1] * 0.1, 16, 19.2, 0.46)
    S.flyer((at[0] - o[0] * 0.4, at[1] - o[1] * 0.4, 15.5), (*rim(IN, deg), 20.2), 0.5, 0.6, 1.5)
    S.pinnacle(*rim(IN + 0.1, deg), EAVES, EAVES + 2.6, 0.26)


def rose(mid, r, put, petals=12):
    """A round window with stone petals. `put` turns (across, up, out) into a spot."""
    n = 48
    at = lambda q, k, out: put(q * math.sin(2 * math.pi * k / n), mid + q * math.cos(2 * math.pi * k / n), out)
    for k in range(n):
        S.tri("glass", put(0, mid, 0.05), at(r, k + 1, 0.05), at(r, k, 0.05))
        for r0, r1, out in ((r - 0.05, r + 0.42, 0.4), (r * 0.62, r * 0.62 + 0.13, 0.2), (r * 0.2, r * 0.2 + 0.16, 0.22)):
            S.quad("ashlar", at(r0, k, out), at(r0, k + 1, out), at(r1, k + 1, out), at(r1, k, out))
            S.quad("ashlar", at(r1, k, out), at(r1, k + 1, out), at(r1, k + 1, 0), at(r1, k, 0))
    for k in range(petals * 2):
        t, r0, h = math.pi * k / petals, r * 0.2 if k % 2 == 0 else r * 0.64, 0.07
        e = lambda q, x: put(q * math.sin(t) + x * math.cos(t), mid + q * math.cos(t) - x * math.sin(t), 0.19)
        S.quad("ashlar", e(r0, h), e(r0, -h), e(r, -h), e(r, h))


# The transepts, each with a rose over tall windows.
MID, HALF = (X0 + X1) / 2, (X1 - X0) / 2
for s in (1, -1):
    end = 16.0
    for u, f in ((X0, -1), (X1, 1)):
        a, b = ((u, s * IN), (u, s * end)) if (s > 0) != (f < 0) else ((u, s * end), (u, s * IN))
        n = end - IN
        near = (lambda x: x) if a[1] == s * IN else (lambda x: n - x)
        S.wall(a, b, FOOT, EAVES, [gothic(near(7.6), 16.6, 2.1, 2.5, 2, bar=0.13), gothic(near(8.0), 4.4, 1.9, 5.6, 2, bar=0.13)], strings=[(0.9, 0.34, 0.24), (3.1, 0.24, 0.18), (16.2, 0.22, 0.16), (EAVES - 0.3, 0.3, 0.26)], deep=0.6)
        S.parapet(a, b, EAVES, EAVES + 0.9, pierced=True)
    a, b = sides(X0, X1, s * end)
    S.wall(a, b, FOOT, EAVES, [gothic(HALF + x, 5.2, 1.7, 4.6, 2, bar=0.13) for x in (-2.7, 0, 2.7)], gable=RIDGE + 1.0, strings=[(0.9, 0.34, 0.24), (4.2, 0.24, 0.18), (12.6, 0.24, 0.18), (EAVES + 0.2, 0.24, 0.18)], deep=0.7)
    S.wall(b, a, EAVES, EAVES, gable=RIDGE + 1.0)
    rose(17.2, 2.9, lambda x, z, out: (MID - s * x, s * (end + out), z))
    S.ridge((MID, 0), (MID, s * end), HALF - 0.1, EAVES + 0.1, RIDGE, "slate", 0)
    for u, o in ((X0, -1), (X1, 1)):
        S.prism("ashlar", [(u + o * 0.7 - 0.75, s * end - 0.8), (u + o * 0.7 + 0.75, s * end - 0.8), (u + o * 0.7 + 0.75, s * end + 1.3), (u + o * 0.7 - 0.75, s * end + 1.3)][:: 1], FOOT, 13)
        S.prism("ashlar", [(u - 0.95, s * end - 0.95), (u + 0.95, s * end - 0.95), (u + 0.95, s * end + 0.95), (u - 0.95, s * end + 0.95)], 12, EAVES + 1)
        S.pinnacle(u, s * end, EAVES + 1, EAVES + 6.4, 0.8, 8)
    S.pinnacle(MID, s * (end - 0.1), RIDGE + 0.7, RIDGE + 2.4, 0.18)
# The small spirelet where the roofs meet.
ring = [(X1 - 0.6 + 0.75 * math.cos(math.pi / 8 + k * math.pi / 4), 0.75 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
S.prism("lead", ring, 26, 29.6)
S.cone("lead", ring, 29.6, (X1 - 0.6, 0, 33))

# The west front: a deep door under a steep gable, a row of statues, the great rose, and a turret on each side.
S.wall((W, IN + 0.6), (W, -IN - 0.6), FOOT, EAVES, [gothic(IN + 0.6, 0.1, 3.6, 3.6, door=True)], gable=RIDGE + 1.2, strings=[(9.6, 0.3, 0.22), (12.2, 0.3, 0.22), (EAVES + 0.3, 0.26, 0.2)], deep=1.8)
S.wall((W + 0.8, -IN - 0.6), (W + 0.8, IN + 0.6), AISLE, EAVES, gable=RIDGE + 1.2)
rose(17.2, 3.7, lambda x, z, out: (W - out, -x, z), 16)
S.wall((W - 1.3, 3.5), (W - 1.3, -3.5), FOOT, 4.4, [gothic(3.5, 0.05, 3.9, 3.0, door=True)], gable=[(7.0, 4.4), (3.5, 10.8), (0, 4.4)], strings=[(0.7, 0.3, 0.2)], deep=1.25)
for s in (1, -1):
    S.quad("ashlar", *((W - 1.3, 3.5 * s, 4.4), (W - 1.3, 0, 10.8), (W, 0, 10.8), (W, 3.5 * s, 4.4))[:: s])
    S.quad("ashlar", *((W - 1.3, 3.5 * s, FOOT), (W - 1.3, 3.5 * s, 4.4), (W, 3.5 * s, 4.4), (W, 3.5 * s, FOOT))[:: s])
    S.prism("ashlar", [(W - 1.7, s * 2.5), (W - 1.3, s * 2.5), (W - 1.3, s * 3.1), (W - 1.7, s * 3.1)], FOOT, 4.0)
    S.pinnacle(W - 1.45, s * 2.8, 4.0, 7.2, 0.26)
S.pinnacle(W - 1.2, 0, 10.5, 12.4, 0.16)
for k in range(9):
    v = -4.0 + k
    S.block("ashlar", W - 0.32, v - 0.36, W, v - 0.26, 9.7, 12.0)
    if k < 8:
        S.turned([(0.2, 9.8), (0.17, 10.9), (0.1, 11.05), (0.12, 11.3), (0, 11.45)], "ashlar", 8, (W - 0.2, v + 0.19))
for s in (1, -1):
    ring = [(W + 0.5 + 1.35 * math.cos(math.pi / 8 + k * math.pi / 4), s * (IN + 0.7) + 1.35 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    for k in range(8):
        a, b = ring[k], ring[(k + 1) % 8]
        S.wall(a, b, FOOT, 25.4, [gothic(math.dist(a, b) / 2, z, 0.5, 2.4, hood=False) for z in (18.4, 22)], strings=[(z, 0.24, 0.16) for z in (9.6, 17.4, 21.4, 25.2)], deep=0.25)
    S.prism("ashlar", ring, 25.2, 25.4)
    S.pinnacle(W + 0.5, s * (IN + 0.7), 25.4, 32.4, 1.0, 8)
S.pinnacle(W + 0.4, 0, RIDGE + 1, RIDGE + 2.8, 0.2)

# The lowest stage of the tower that was never finished, with its own door.
T0, T1, V0, V1 = W + 0.1, -23.2, OUT - 0.2, 18.2
door = lambda long: [gothic(long / 2, 0.1, 2.6, 3.0, door=True)]
high = lambda long: [gothic(long / 2 + x, 12.6, 1.6, 5.2, 2, bar=0.13) for x in (-1.9, 1.9)]
for k, (a, b) in enumerate((((T0, V0), (T1, V0)), ((T1, V0), (T1, V1)), ((T1, V1), (T0, V1)), ((T0, V1), (T0, V0)))):
    long = math.dist(a, b)
    low = FOOT if k else AISLE - 2
    S.wall(a, b, low, 22.4, [*(high(long) if k else []), *(door(long) if k == 2 else [gothic(long / 2, 4.2, 1.9, 4.4, 2, bar=0.13)] if k else [])], strings=[(z, 0.28, 0.2) for z in (0.9, 11.4, 22.1) if z > low], deep=0.7)
    S.parapet(a, b, 22.4, 23.4)
S.prism("lead", [(T0, V0), (T1, V0), (T1, V1), (T0, V1)], 22, 22.4)
S.wall((T1 - 2.4, V1 + 1.0), (T0 + 2.4, V1 + 1.0), 0, 4.0, [gothic((T1 - T0 - 4.8) / 2, 0.05, 2.9, 2.9, door=True, hood=False)], gable=8.6, deep=1.0)
for s in (1, -1):
    m = (T0 + T1) / 2
    half = (T1 - T0) / 2 - 2.4
    S.quad("ashlar", *((m + s * half, V1 + 1.0, 4.0), (m, V1 + 1.0, 8.6), (m, V1, 8.6), (m + s * half, V1, 4.0))[:: -s])
    S.quad("ashlar", *((m + s * half, V1 + 1.0, FOOT), (m + s * half, V1 + 1.0, 4.0), (m + s * half, V1, 4.0), (m + s * half, V1, FOOT))[:: -s])
for u, v, o in ((T0, V1, (-1, 0)), (T0, V1, (0, 1)), (T1, V1, (1, 0)), (T1, V1, (0, 1)), (T0, V0 + 0.8, (-1, 0))):
    at = (u + (0.6 if u == T0 else -0.6) * abs(o[1]), v - 0.6 * abs(o[0]))
    n = np.array([-o[1], o[0]]) * 0.6
    S.prism("ashlar", [np.array(at) - n, np.array(at) - n + np.array(o) * 1.6, np.array(at) + n + np.array(o) * 1.6, np.array(at) + n], FOOT, 0.2)
    S.buttress(at, o, [(1.6, 8.0), (1.1, 16.6), (0.6, 21.4)], 1.2)
for u, v in ((T0 + 0.3, V1 - 0.3), (T1 - 0.3, V1 - 0.3), (T1 - 0.3, V0 + 0.3)):
    S.pinnacle(u, v, 22.4, 25.8, 0.5)

# The baptistery at the south-west corner, with five sides toward the town.
B0, B1, D = W + 0.2, -25.4, -13.6
plan = [(B0, -OUT), (B0, -11.4), (B0 + 1.9, D), (B1 - 1.9, D), (B1, -11.4), (B1, -OUT)]
for a, b in zip(plan, plan[1:]):
    long = math.dist(a, b)
    S.wall(a, b, FOOT, 13.6, [gothic(long / 2, 4.0, min(1.7, long * 0.55), 5.6, 2 if long > 2.6 else 1, bar=0.13)] if long > 2 else [], strings=[(0.9, 0.34, 0.24), (3.4, 0.24, 0.18), (13.3, 0.3, 0.24)], deep=0.6)
    S.parapet(a, b, 13.6, 14.4, pierced=True)
c = ((B0 + B1) / 2, -OUT)
for a, b in zip(plan, plan[1:]):
    S.tri("slate", (*a, 13.7), (*b, 13.7), (*c, 17.0))
for a in plan[1:-1]:
    o = np.array(a) - np.array([c[0], -10.4])
    o = o / np.hypot(*o)
    n = np.array([-o[1], o[0]]) * 0.4
    S.prism("ashlar", [np.array(a) - n, np.array(a) - n + o * 1.1, np.array(a) + n + o * 1.1, np.array(a) + n], FOOT, 0.2)
    S.buttress(a, o, [(1.1, 5.4), (0.8, 12.4)], 0.8)
    S.pinnacle(a[0] + o[0] * 0.2, a[1] + o[1] * 0.2, 13.4, 16.6, 0.4)
S.wall((W, -IN - 0.6), (W, -OUT), FOOT, AISLE, [gothic((OUT - IN - 0.6) / 2, 4.0, 1.7, 5.2, 2, bar=0.13)], gable=[(OUT - IN - 0.6, AISLE + 0.8), (0, JOIN + 1)], strings=[(0.9, 0.34, 0.24)], deep=0.6)
S.wall((W, OUT), (W, IN + 0.6), FOOT, AISLE, [gothic((OUT - IN - 0.6) / 2, 4.0, 1.7, 5.2, 2, bar=0.13)], gable=[(OUT - IN - 0.6, JOIN + 1), (0, AISLE + 0.8)], strings=[(0.9, 0.34, 0.24)], deep=0.6)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
