"""Eling Tide Mill, on the causeway between Bartley Water's mill pond and Southampton Water: two brick ranges end to end under steep roofs of clay tiles, a lower brick range at the west end and a tarred timber shed at the east end.
Its outline comes from OpenStreetMap, and its heights and direction from the national laser scan. The walls, doors and windows follow openly licensed photos from both sides.

u runs along the causeway toward the quay, v toward the tidal side. Heights are above the road.
"""
import math, sys
from gothic import Stone

TURN = -46
S = Stone()
COLORS = {"brick": "#94573f", "clay": "#7f5442", "ridge": "#8f5e47", "plank": "#33302d", "door": "#5a4a40", "render": "#9c958a", "iron": "#2b2d2f", "wood": "#6d5c49", "stone": "#a89d8b", "pipe": "#7fc7b6", "glass": "#39444c"}
FOOT = -3.2
win = lambda at, sill, wide=0.95, tall=0.95, lights=2, arch="flat", **k: dict(at=at, sill=sill, wide=wide, spring=tall, arch=arch, lights=lights, bar=0.05, stone="wood", hood=False, **k)
door = lambda at, sill, wide=1.05, tall=2.0, arch="flat": dict(at=at, sill=sill, wide=wide, spring=tall, arch=arch, door=True, stone="wood", hood=False)
race = lambda at, wide=2.3, spring=1.5: dict(at=at, sill=FOOT + 0.1, wide=wide, spring=spring, arch="round", through=False, glass="iron", stone="stone", hood=False)


def pitched(u0, u1, v0, v1, ridge, eaves, top, over=0.25, ends=(0.12, 0.12), kind="clay", thick=0.14):
    """A tiled roof along u over walls at v0 and v1, both sides as steep as the scan says, with its ridge tiles."""
    a, b = u0 - ends[0], u1 + ends[1]
    for v, s in ((v0, -1), (v1, 1)):
        k = (top - eaves) / abs(v - ridge)
        e, z = v + s * over, eaves - over * k + 0.07
        q = [(a, e, z), (b, e, z), (b, ridge, top + 0.07), (a, ridge, top + 0.07)]
        S.quad(kind, *(q if s < 0 else q[::-1]))
        low = [(x, y, h - thick) for x, y, h in q]
        S.quad(kind, *(low[::-1] if s < 0 else low))
        S.quad(kind, *((low[0], low[1], q[1], q[0]) if s < 0 else (low[1], low[0], q[0], q[1])))
        for x, f in ((a, 1), (b, -1)):
            i, j = (0, 3) if x == a else (1, 2)
            r = (low[j], low[i], q[i], q[j])
            S.quad(kind, *(r if f * s < 0 else r[::-1]))
    n = int((b - a) / 0.45)
    for i in range(n):
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 0.94) / n
        S.quad("ridge", (x0, ridge - 0.14, top), (x1, ridge - 0.14, top), (x1, ridge, top + 0.17), (x0, ridge, top + 0.17))
        S.quad("ridge", (x1, ridge + 0.14, top), (x0, ridge + 0.14, top), (x0, ridge, top + 0.17), (x1, ridge, top + 0.17))


def range_(u0, u1, v0, v1, ridge, eaves, top, road=(), quay=(), west=(), east=(), foot=FOOT):
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    S.wall(c[0], c[1], foot, eaves, road, kind="brick", deep=0.18)
    S.wall(c[1], c[2], foot, eaves, east, kind="brick", deep=0.18, gable=[(v1 - v0, eaves), (ridge - v0, top), (0, eaves)])
    S.wall(c[2], c[3], foot, eaves, quay, kind="brick", deep=0.18)
    S.wall(c[3], c[0], foot, eaves, west, kind="brick", deep=0.18, gable=[(v1 - v0, eaves), (v1 - ridge, top), (0, eaves)])


# The mill itself, over the two tail races.
U0, U1, U2 = -11.7, 4.5, 16.2
range_(U0, U1, -5.5, 2.2, -1.65, 3.8, 7.6,
       road=[win(1.7, 1.0), door(3.3, 0.05, arch="low"), win(4.9, 2.55, 0.8, 0.8), win(10.2, 0.85, 1.05, 0.85), win(11.7, 2.0, 0.95, 1.5, 3), door(14.0, 0.05, 1.1, 1.65, "low"), win(13.9, 2.55, 0.85, 0.8)],
       quay=[win(2.6, 2.4), win(6.4, 2.4), win(10.6, 2.4), win(13.6, 2.4), win(4.4, 0.6, 0.9, 1.1), door(8.6, 0.05, 1.1, 1.9), win(12.2, 0.6, 0.9, 1.1), race(4.6), race(11.4)],
       west=[win(3.85, 4.4, 0.8, 0.9)], east=[win(2.6, 4.6, 0.7, 0.8)])
pitched(U0, U1, -5.5, 2.2, -1.65, 3.8, 7.6)
# The granary toward the quay, set back from the road, with its taking-in doors.
range_(U1, U2, -3.7, 4.2, 0.25, 3.6, 7.45,
       road=[win(3.9, 0.95, 0.8, 0.85, 3), win(4.0, 2.55, 0.8, 0.8), win(10.3, 0.85, 1.0, 1.05, 4), win(8.7, 2.5, 0.95, 0.85), dict(at=6.2, sill=0.05, wide=0.95, spring=3.35, arch="flat", door=True, stone="door", hood=False)],
       quay=[win(2.4, 2.35), win(8.6, 2.35), door(5.6, 0.05, 1.3, 2.1), win(3.2, 0.6), win(9.0, 0.6, 1.1, 1.1)],
       east=[win(3.95, 4.7, 0.8, 0.9)])
pitched(U1, U2, -3.7, 4.2, 0.25, 3.6, 7.45)
# Tiles sweep down over the corner between them, against a rendered cheek.
k = (7.45 - 3.6) / 3.95
u, low = 7.3, -5.35
z = lambda v: 7.45 - (0.25 - v) * k + 0.07
S.quad("clay", (U1, low - 0.2, z(low - 0.2)), (u + 0.12, low - 0.2, z(low - 0.2)), (u + 0.12, -3.6, z(-3.6)), (U1, -3.6, z(-3.6)))
S.quad("clay", (U1, low - 0.2, z(low - 0.2) - 0.14), (u + 0.12, low - 0.2, z(low - 0.2) - 0.14), (u + 0.12, low - 0.2, z(low - 0.2)), (U1, low - 0.2, z(low - 0.2)))
S.quad("clay", (u + 0.12, low - 0.2, z(low - 0.2) - 0.14), (u + 0.12, -3.6, z(-3.6) - 0.14), (u + 0.12, -3.6, z(-3.6)), (u + 0.12, low - 0.2, z(low - 0.2)))
S.quad("brick", (U1, low, FOOT), (u, low, FOOT), (u, low, z(low) - 0.05), (U1, low, z(low) - 0.05))
S.quad("render", (u, low, FOOT), (u, -3.7, FOOT), (u, -3.7, z(-3.7) - 0.05), (u, low, z(low) - 0.05))
# Iron ties across both road walls.
for x, v in ((1.2, -5.5), (-1.6, -5.5), (9.6, -3.7), (11.9, -3.7), (14.9, -3.7)):
    S.block("wood", x - 0.06, v - 0.09, x + 0.06, v, 1.75, 2.95, bottom=True)
# The tarred timber shed at the quay's end leans against the gable.
u0, u1, v0, v1, hi, lo = U2, 21.6, -3.2, 3.9, 4.25, 2.3
zz = lambda x: hi + (lo - hi) * (x - u0) / (u1 - u0)
S.quad("plank", (u0, v0, FOOT), (u1, v0, FOOT), (u1, v0, lo), (u0, v0, hi))
S.quad("plank", (u1, v0, FOOT), (u1, v1, FOOT), (u1, v1, lo), (u1, v0, lo))
S.quad("plank", (u1, v1, FOOT), (u0, v1, FOOT), (u0, v1, hi), (u1, v1, lo))
for i in range(14):
    h = 0.12 + i * 0.29
    x = u1 if h + 0.24 < lo else u0 + (u1 - u0) * (hi - h - 0.24) / (hi - lo)
    if x - u0 < 0.5:
        break
    for v, s in ((v0, -1), (v1, 1)):
        S.block("plank", u0, min(v, v + s * 0.035), x, max(v, v + s * 0.035), h, h + 0.24, bottom=True)
    if h + 0.24 < lo:
        S.block("plank", u1, v0, u1 + 0.035, v1, h, h + 0.24, bottom=True)
for a, b in ((u0 + 0.35, u0 + 1.72), (u0 + 1.76, u0 + 3.13)):
    S.block("door", a, v0 - 0.09, b, v0 - 0.03, 0.08, 2.45, bottom=True)
    for h in (0.45, 1.95):
        S.block("iron", a + 0.05, v0 - 0.12, b - 0.2, v0 - 0.09, h, h + 0.07, bottom=True)
S.quad("iron", (u0, v0 - 0.25, zz(u0) + 0.06), (u1 + 0.25, v0 - 0.25, zz(u1 + 0.25) + 0.06), (u1 + 0.25, v1 + 0.25, zz(u1 + 0.25) + 0.06), (u0, v1 + 0.25, zz(u0) + 0.06))
S.quad("iron", (u0, v1 + 0.25, zz(u0) - 0.03), (u1 + 0.25, v1 + 0.25, zz(u1 + 0.25) - 0.03), (u1 + 0.25, v0 - 0.25, zz(u1 + 0.25) - 0.03), (u0, v0 - 0.25, zz(u0) - 0.03))
for v, s in ((v0 - 0.25, -1), (v1 + 0.25, 1)):
    q = [(u0, v, zz(u0) - 0.03), (u1 + 0.25, v, zz(u1 + 0.25) - 0.03), (u1 + 0.25, v, zz(u1 + 0.25) + 0.06), (u0, v, zz(u0) + 0.06)]
    S.quad("iron", *(q if s < 0 else q[::-1]))

# The lower brick range at the west end stands a little askew.
P, Q = (-23.1, -0.75), (U0, -3.0)
long = math.hypot(Q[0] - P[0], Q[1] - P[1])
dx, dy = (Q[0] - P[0]) / long, (Q[1] - P[1]) / long
T = Stone()
main, S = S, T
range_(0, long, -2.35, 2.35, 0, 2.55, 4.85, road=[win(2.0, 0.9, 1.1, 1.0, 3), door(4.6, 0.05), win(7.2, 0.9, 1.1, 1.0, 3), win(9.9, 0.9, 1.1, 1.0, 3)], quay=[win(2.4, 0.9), win(6.0, 0.9), win(9.4, 0.9)], west=[win(2.35, 0.9, 1.1, 1.1, 3)], foot=-2.0)
pitched(0, long, -2.35, 2.35, 0, 2.55, 4.85, ends=(0.2, 0.0))
S = main
for kind, tris in T.faces.items():
    for t in tris:
        S.tri(kind, *[(P[0] + x * dx - y * dy, P[1] + x * dy + y * dx, h) for x, y, h in t])
# Along the mill pond: the wooden fence and the green water main on its concrete piers.
v = -10.3
for i in range(18):
    x = -12 + i * 2.0
    S.block("wood", x - 0.06, v - 0.06, x + 0.06, v + 0.06, -0.6, 1.1)
for h in (0.35, 0.68, 1.0):
    S.block("wood", -12, v - 0.09, 22, v - 0.05, h, h + 0.13, bottom=True)
n, r, y0, h0 = 14, 0.3, v - 0.95, 0.12
at = lambda i: (y0 + r * math.cos(2 * math.pi * i / n), h0 + r * math.sin(2 * math.pi * i / n))
for i in range(n):
    (y1, z1), (y2, z2) = at(i), at(i + 1)
    S.quad("pipe", (22, y1, z1), (-12, y1, z1), (-12, y2, z2), (22, y2, z2))
for x, f in ((-12, 1), (22, -1)):
    for i in range(1, n - 1):
        a, b, c = [(x, *at(j)) for j in (0, i, i + 1)]
        S.tri("pipe", *((a, c, b) if f > 0 else (a, b, c)))
for i in range(15):
    x = -11 + i * 2.35
    S.block("pipe", x - 0.06, y0 - r - 0.05, x + 0.06, y0 + r + 0.05, h0 - r - 0.05, h0 + r + 0.05, bottom=True)
    S.prism("stone", [(x - 0.2, y0 - 0.55), (x + 0.2, y0 - 0.55), (x + 0.2, v - 0.1), (x - 0.2, v - 0.1)], -2.4, h0 - r - 0.02)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
