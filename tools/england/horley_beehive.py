"""The Beehive at Gatwick, the airport's round terminal of 1936: a ring of one floor, a drum of two floors inside it and the glazed control room on top.
The three circles, their heights and the entrance block on the east side are measured in the national laser scan. The windows and the sloping glass of the control room follow its entry on the National Heritage List, 1268327.

u runs east, v runs north. Heights are above the pavement.
"""
import math, sys
from gothic import Stone

S = Stone()
COLORS = {"paint": "#e9e5da", "ashlar": "#d9d4c6", "lead": "#a3a39c", "metal": "#55615f", "wood": "#4d6a62", "glass": "#3a4751"}
AT, FOOT = (-4.7, 0.8), -0.6
ring = lambda r, m: [(AT[0] + r * math.cos(2 * math.pi * k / m), AT[1] + r * math.sin(2 * math.pi * k / m)) for k in range(m)]
glass = lambda at, sill, wide, tall, n, rows=2: dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=n, sash=rows, bar=0.09, stone="metal", hood=False)


def drum(r, m, low, high, holes, lip=0.35, roof=None):
    """A round floor made of m flat pieces, with a lip along its roof."""
    p = ring(r, m)
    for k in range(m):
        a, b = p[k], p[(k + 1) % m]
        S.wall(a, b, low, high, holes(k, math.dist(a, b)), kind="paint", deep=0.25)
    turn = lambda profile: S.turned(profile, "paint", m, AT)
    turn([(r, high - 0.32), (r + lip, high - 0.28), (r + lip, high), (r + 0.05, high + 0.02), (r + 0.05, high + 0.42), (r - 0.2, high + 0.42), (r - 0.2, high)])
    S.prism("lead", ring(r - 0.1, m), high - 0.3, high + 0.02)


def outer(k, long):
    a = (k + 0.5) * 360 / 48
    if a < 26 or a > 335:
        return []
    # Doors where the covered ways to the planes once started.
    if k in (8, 14, 20, 27, 33, 40):
        return [dict(at=long / 2, sill=0.05, wide=1.9, spring=2.2, arch="flat", door=True, hood=False)]
    return [glass(long / 2, 1.0, 2.3, 1.35, 4)] if k % 3 else [glass(long / 2, 1.3, 1.1, 1.0, 2)]


def upper(k, long):
    # A long row of windows for the restaurant, and single ones elsewhere.
    return [glass(long / 2, 4.35, long - 0.3, 1.6, 3)] if 10 <= k <= 26 else [glass(long / 2, 4.6, 1.5, 1.3, 2)] if k % 2 else []


drum(24.9, 48, FOOT, 3.25, outer)
drum(18.0, 36, 2.9, 6.95, upper)
S.turned([(18.03, 4.2), (18.16, 4.2), (18.16, 4.3), (18.03, 4.3)], "paint", 36, AT)
S.turned([(18.03, 6.05), (18.2, 6.05), (18.2, 6.15), (18.03, 6.15)], "paint", 36, AT)
# The drum in the middle and the control room, whose glass leans outward.
drum(6.2, 24, 6.8, 9.1, lambda k, long: [glass(long / 2, 7.5, 0.95, 0.95, 2)] if k % 2 else [], 0.2)
m, low, high, r0, r1 = 16, 9.1, 10.9, 3.1, 4.05
p, q = ring(r0, m), ring(r1, m)
S.turned([(3.2, 9.0), (3.2, 9.35), (3.05, 9.35)], "paint", m, AT)
for k in range(m):
    j = (k + 1) % m
    S.quad("glass", (*p[k], low + 0.25), (*p[j], low + 0.25), (*q[j], high), (*q[k], high))
    o = lambda c, d: (c[0] + (c[0] - AT[0]) * d, c[1] + (c[1] - AT[1]) * d)
    t = 0.035
    e = [((1 - s) * p[k][0] + s * p[j][0], (1 - s) * p[k][1] + s * p[j][1]) for s in (0, 0.07)]
    f = [((1 - s) * q[k][0] + s * q[j][0], (1 - s) * q[k][1] + s * q[j][1]) for s in (0, 0.07)]
    S.quad("paint", (*o(e[0], t), low + 0.25), (*o(e[1], t), low + 0.25), (*o(f[1], t), high), (*o(f[0], t), high))
S.turned([(4.1, 10.85), (4.6, 10.9), (4.6, 11.15), (0, 11.4)], "paint", 32, AT)
S.turned([(0.07, 11.3), (0.05, 15.2), (0, 15.2)], "metal", 8, AT)
# A thin rail around the roof of the drum.
rail = ring(17.2, 72)
for k in range(72):
    a, b = rail[k], rail[(k + 1) % 72]
    for z in (7.9, 8.35):
        S.quad("metal", (*a, z), (*b, z), (*b, z + 0.05), (*a, z + 0.05))
        S.quad("metal", (*b, z), (*a, z), (*a, z + 0.05), (*b, z + 0.05))
    S.block("metal", a[0] - 0.03, a[1] - 0.03, a[0] + 0.03, a[1] + 0.03, 7.0, 8.4)
# The entrance block, with its rounded corners and a flat roof over the doors.
block = [(17.5, -9.2), (27.0, -9.2), (28.4, -8.0), (28.9, -6.2), (28.9, 8.2), (28.0, 10.0), (26.4, 11.0), (17.5, 11.0)]
for a, b in zip(block, block[1:]):
    long = math.dist(a, b)
    many = int(long / 3.4)
    holes = [glass(long * (i + 0.5) / many, 0.9, 2.1, 1.5, 4) for i in range(many)] if many else []
    if long > 14:
        holes[1:3] = [dict(at=long / 2, sill=0.05, wide=3.4, spring=2.3, arch="flat", lights=4, sash=2, bar=0.12, stone="metal", hood=False)]
        holes = [h for i, h in enumerate(holes) if i == 1 or abs(h["at"] - long / 2) > 3]
    S.wall(a, b, FOOT, 3.35, holes, kind="paint", deep=0.25)
    S.parapet(a, b, 3.35, 3.8, 0.3, kind="paint")
S.prism("lead", block, 3.1, 3.4)
S.block("paint", 28.6, -2.6, 32.2, 4.6, 2.75, 3.05, bottom=True)
for v in (-2.0, 4.0):
    S.turned([(0.11, FOOT), (0.11, 2.75)], "paint", 12, (31.6, v))
# Horley's map ends 55 m north of the terminal, so the model hangs from a spot just inside the map.
for kind, faces in S.faces.items():
    S.faces[kind] = [[(u, v - 80, z) for u, v, z in face] for face in faces]
print(S.write(sys.argv[1], 0, COLORS), "triangles")
