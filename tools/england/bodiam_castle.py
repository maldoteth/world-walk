"""Bodiam Castle, from 1385: a square of high sandstone walls in the middle of its moat, with a round tower on each corner, a square tower halfway along each side and a great gatehouse to the north. Everything inside has been a ruin since the Civil War.
The plan, the heights of the towers, the walls and what is left inside come from the national laser scan. The battlements, the slits, the machicolations over the gates and the stair turrets follow openly licensed photos on Wikimedia Commons.

u runs along the north front to the east and v to the north, from the middle of the courtyard. Heights are above the courtyard's grass, which lies 9 m above the sea.
"""
import math, sys
import numpy as np
from gothic import Stone
from ruins import Ruins

TURN = -2.8
S = Stone()
COLORS = {"stone": "#a99d82", "ashlar": "#b7ab8f", "stone dark": "#8f8570", "lead": "#8f8d84", "glass": "#23272a", "wood": "#8b7a62", "grass": "#6f8a45", "metal": "#4a4c4b"}
FOOT = -4.5
R = Ruins(S, 1385, 9.0, -1.8)


def slit(at, sill, tall=1.35, wide=0.3, **more):
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="point", stone="ashlar", hood=False, **more)


def merlons(a, b, z, tall=1.25, step=2.1, thick=0.42, gap=0.36, out=0.0):
    """A breastwork from a to b, seen from its right-hand side, with a coping on every merlon."""
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    piece = lambda p, q, low, high, o=0.0, kind="stone": S.prism(kind, [a + d * p + n * (out + o), a + d * q + n * (out + o), a + d * q - n * (thick - out + o), a + d * p - n * (thick - out + o)], low, high, bottom=o > 0)
    piece(0, long, z - 0.1, z + tall * 0.42)
    k = max(1, round(long / step))
    w = long / k
    for i in range(k):
        p, q = w * (i + gap / 2), w * (i + 1 - gap / 2)
        piece(p, q, z + tall * 0.42, z + tall)
        piece(p, q, z + tall, z + tall + 0.16, 0.08, "ashlar")


def round_tower(at, r, top, turret, turn, crest=1.35):
    """A corner tower with three floors of slits, a string under its battlements, and a stair turret that rises above the roof."""
    m = 24
    ring = lambda q, k: (at[0] + q * math.cos(2 * math.pi * k / m), at[1] + q * math.sin(2 * math.pi * k / m))
    for k in range(m):
        a, b = ring(r, k), ring(r, k + 1)
        l = math.dist(a, b) / 2
        S.wall(a, b, FOOT, top + 0.1, [slit(l, z) for z in ((0.4, 9.6), (4.9,), (), (2.2, 11.4), (), (7.3,))[(k + 2) % 6]], kind="stone", deep=0.6)
        merlons(ring(r + 0.18, k), ring(r + 0.18, k + 1), top, crest, step=2.0, thick=0.5)
    S.turned([(r + 0.34, FOOT), (r + 0.3, -1.2), (r, -0.8)], "stone", m, at)
    S.turned([(r, top - 0.75), (r + 0.3, top - 0.55), (r + 0.3, top - 0.35), (r + 0.18, top - 0.2), (r + 0.18, top)], "ashlar", m, at)
    S.turned([(r, top - 0.15), (0, top)], "lead", m, at)
    t = math.radians(turn)
    stair((at[0] + (r - 0.9) * math.cos(t), at[1] + (r - 0.9) * math.sin(t)), 1.75, turret)


def stair(at, r, top, low=FOOT):
    ring = lambda q, k, m=8: (at[0] + q * math.cos(2 * math.pi * (k + 0.5) / m), at[1] + q * math.sin(2 * math.pi * (k + 0.5) / m))
    for k in range(8):
        a, b = ring(r, k), ring(r, k + 1)
        S.wall(a, b, low, top, [slit(math.dist(a, b) / 2, top - 2.2, 0.9, 0.24)] if k % 4 == 1 else [], kind="stone", deep=0.4)
        merlons(ring(r + 0.12, k), ring(r + 0.12, k + 1), top, 0.95, step=1.5, thick=0.35, gap=0.44)
    S.turned([(r + 0.02, top - 0.4), (r + 0.2, top - 0.25), (r + 0.12, top)], "ashlar", 8, at)
    S.prism("lead", [ring(r - 0.05, k) for k in range(8)], top - 0.3, top - 0.05)


def square_tower(u0, v0, u1, v1, top, faces, crest=1.35, corbels=()):
    """A tower with a flat roof. `faces` gives the openings of the south, east, north and west side, and `corbels` names the sides whose breastwork stands out over the gate."""
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        out = 0.75 if k in corbels else 0.14
        S.wall(a, b, FOOT, top + 0.1, faces.get(k, []), kind="stone", deep=0.7)
        if k not in corbels:
            S.wall(a, b, FOOT, FOOT + 0.01, kind="stone", strings=((top - 0.35, 0.45, 0.28),))
        long = math.dist(a, b)
        d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
        n = (d[1], -d[0])
        if k in corbels:
            machicolate(a, b, top)
        more = 0.75 if k in corbels else 0.0
        merlons((a[0] - d[0] * more + n[0] * out, a[1] - d[1] * more + n[1] * out), (b[0] + d[0] * more + n[0] * out, b[1] + d[1] * more + n[1] * out), top, crest, step=1.9, thick=0.45)
    S.block("lead", u0, v0, u1, v1, top - 0.3, top)


def machicolate(a, b, top, out=0.75, step=1.05):
    """Stone brackets under a breastwork, with the holes between them."""
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    at = lambda x, o: (a[0] + d[0] * x + n[0] * o, a[1] + d[1] * x + n[1] * o)
    S.prism("stone", [at(-out, 0), at(-out, out), at(long + out, out), at(long + out, 0)][::-1], top - 0.55, top + 0.05, bottom=True)
    k = max(2, round((long + 2 * out - 0.4) / step))
    for i in range(k + 1):
        x = -out + 0.2 + (long + 2 * out - 0.4) * i / k
        for z, o in ((top - 0.9, out * 0.92), (top - 1.3, out * 0.62), (top - 1.7, out * 0.32)):
            S.prism("ashlar", [at(x - 0.17, -0.05), at(x - 0.17, o), at(x + 0.17, o), at(x + 0.17, -0.05)][::-1], z, z + 0.42, bottom=True)


W, E, N, D = -19.9, 21.7, 21.4, -22.6
NW, NE, SE, SW = (-21.2, 23.3), (21.0, 23.6), (20.9, -23.0), (-21.3, -23.6)
round_tower(NW, 4.55, 15.2, 18.2, -35)
round_tower(NE, 4.5, 15.2, 18.2, -110)
round_tower(SE, 4.4, 14.7, 17.6, 175)
round_tower(SW, 4.45, 14.7, 17.7, 0)
square_tower(-25.4, -5.2, -18.6, 2.9, 14.6, {3: [slit(4.0, 9.8), slit(4.0, 4.6), slit(4.0, 0.2)], 0: [slit(3.2, 7.2)], 2: [slit(3.4, 7.2)], 1: [slit(4.0, 9.5, 1.6, 0.8, lights=2)]})
stair((-19.9, -4.0), 1.6, 17.2)
square_tower(20.2, -3.4, 25.7, 4.5, 14.7, {1: [slit(4.0, 9.8), slit(4.0, 4.6), slit(4.0, 0.2)], 0: [slit(2.8, 7.2)], 2: [slit(2.8, 7.2)], 3: [slit(4.0, 9.5, 1.6, 0.8, lights=2)]})
stair((22.6, -2.6), 1.6, 17.2)
# The south tower, with its water gate.
square_tower(-4.9, -28.2, 3.3, -21.2, 14.4, {0: [dict(at=4.1, sill=-1.9, wide=1.9, spring=2.1, arch="point", stone="ashlar", door=True), slit(4.1, 4.7), slit(4.1, 9.0)], 1: [slit(3.5, 5.4), slit(3.5, 9.6)], 3: [slit(3.5, 5.4), slit(3.5, 9.6)], 2: [dict(at=4.1, sill=0, wide=1.8, spring=1.9, arch="point", stone="ashlar", door=True)]}, corbels=(0, 1, 3))
stair((-3.9, -22.6), 1.6, 17.7)

# The gatehouse: two towers with a deep arch between them.
G0, G1, FRONT, BACK, TOP = -8.6, 10.4, 29.2, 19.4, 15.7
A, B = -1.7, 3.7
for u0, u1, inner in ((G0, A, 1), (B, G1, 3)):
    square_tower(u0, BACK + 2.2, u1, FRONT, TOP, {2: [slit((u1 - u0) / 2, 1.0), slit((u1 - u0) / 2, 5.4), slit((u1 - u0) / 2, 10.0)], 4 - inner: [slit(2.4, 8.4), slit(5.4, 2.6), slit(5.4, 11.0)], inner: [slit(5.2, 3.0), slit(5.2, 8.0)]}, corbels=(2,))
    # The front corners are cut back in steps.
    for s in (u0, u1):
        S.block("stone", s - 0.35, FRONT - 1.6, s + 0.35, FRONT - 0.2, FOOT, TOP - 1.7)
S.wall((B, FRONT - 3.4), (A, FRONT - 3.4), FOOT, TOP, [dict(at=2.7, sill=-0.4, wide=2.7, spring=2.2, arch="point", stone="ashlar", through=5.5), slit(1.5, 7.0, 1.5, 0.5), slit(3.9, 7.0, 1.5, 0.5), slit(2.7, 11.0, 1.2, 0.5)], kind="stone", deep=0.7, strings=((5.7, 0.35, 0.2),))
# The arms over the gate, and the high arch that carries the breastwork.
for x in (-0.6, 1.0, 2.6):
    S.block("ashlar", x - 0.5, FRONT - 3.42, x + 0.5, FRONT - 3.24, 4.3, 5.4, bottom=True)
arc = [(1.0 + 2.7 * math.cos(math.pi * k / 14), 11.6 + 2.5 * math.sin(math.pi * k / 14)) for k in range(15)]
for v, flip in ((FRONT - 0.9, False), (FRONT - 2.0, True)):
    for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
        p = [(x0, v, z0), (x1, v, z1), (x1, v, TOP), (x0, v, TOP)]
        S.quad("stone", *(p[::-1] if flip else p))
for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
    S.quad("ashlar", (x0, FRONT - 0.9, z0), (x0, FRONT - 2.0, z0), (x1, FRONT - 2.0, z1), (x1, FRONT - 0.9, z1))
S.block("lead", A, BACK + 2.2, B, FRONT - 0.9, TOP - 0.3, TOP)
merlons((B, FRONT - 0.8), (A, FRONT - 0.8), TOP, 1.35, step=1.8, thick=0.45)
# Its back, toward the courtyard, with the passage and windows.
S.wall((G0 + 1.6, BACK), (G1 - 1.6, BACK), -0.5, TOP - 0.9, [dict(at=8.0, sill=0, wide=3.0, spring=2.4, arch="point", stone="ashlar", through=4.0), slit(3.2, 1.0, 1.4, 0.6), slit(12.6, 1.0, 1.4, 0.6), slit(5.2, 6.2, 1.9, 0.9, lights=2), slit(10.4, 6.2, 1.9, 0.9, lights=2), slit(7.9, 10.4, 1.6, 0.8, lights=2)], kind="stone", deep=0.7)
S.block("stone", G0 + 1.6, BACK + 0.02, A, BACK + 2.3, -0.5, TOP - 0.9, cap="lead")
S.block("stone", B, BACK + 0.02, G1 - 1.6, BACK + 2.3, -0.5, TOP - 0.9, cap="lead")
S.block("stone", A, BACK + 0.72, B, BACK + 2.3, 5.6, TOP - 0.9, cap="lead", bottom=True)
merlons((G0 + 1.6, BACK), (G1 - 1.6, BACK), TOP - 0.9, 1.2, step=2.0)
stair((5.6, 20.7), 1.55, 18.1)
stair((-6.6, 21.6), 1.4, 17.4)


def curtain(a, b, holes=(), top=8.0, thick=2.0, back=()):
    """A high outer wall, seen from its right-hand side, with a walk behind its battlements."""
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    inner = lambda p: (p[0] - n[0] * thick, p[1] - n[1] * thick)
    S.wall(a, b, FOOT, top + 0.05, holes, kind="stone", deep=0.9, strings=((top - 0.25, 0.3, 0.16),))
    S.wall(inner(b), inner(a), -2.0, top, back, kind="stone", deep=0.8)
    S.quad("stone dark", (*a, top - 0.02), (*b, top - 0.02), (*inner(b), top - 0.02), (*inner(a), top - 0.02))
    merlons(a, b, top, 1.3, step=2.3)


loop = lambda at, z=3.8: slit(at, z, 1.3, 0.34)
light = lambda at, z=3.4, w=1.1, h=2.0: dict(at=at, sill=z, wide=w, spring=h, arch="point", stone="ashlar", lights=2, hood=False)
hearth = lambda at, z: dict(at=at, sill=z, wide=1.9, spring=1.1, arch="low", stone="ashlar", hood=False)
curtain((G0, N), (-17.6, N), [loop(3.0), loop(6.0)], back=[loop(4.0)])
curtain((17.4, N), (G1, N), [loop(2.2), loop(4.8)], back=[loop(3.0)])
curtain((W, 19.2), (W, 2.9), [loop(3.5), loop(8.0), loop(12.0)], 7.9, back=[hearth(3.6, 3.6), loop(8.0), hearth(11.8, 0.2)])
curtain((W, -5.2), (W, -19.8), [loop(3.4), loop(7.2), loop(11.0)], 8.1, back=[loop(4.0), hearth(8.4, 3.6)])
# The chapel's east window is the largest in the walls.
curtain((E, 4.5), (E, 19.6), [loop(2.2), dict(at=6.1, sill=1.6, wide=2.4, spring=2.6, arch="point", stone="ashlar", lights=3), loop(11.0)], 7.9, back=[loop(4.0), dict(at=9.0, sill=1.6, wide=2.4, spring=2.6, arch="point", stone="ashlar", lights=3)])
curtain((E, -19.0), (E, -3.4), [light(3.6), light(8.2), loop(12.6)], 8.3, back=[loop(3.0), hearth(7.4, 3.4), light(12.0)])
curtain((-17.2, D), (-4.9, D), [loop(3.2), loop(6.6), loop(10.0)], 8.0, back=[hearth(3.4, 0.2), hearth(8.6, 0.2)])
# The great hall's window, a tall cross of stone.
curtain((3.3, D), (16.8, D), [dict(at=4.0, sill=1.2, wide=1.7, spring=3.4, arch="point", stone="ashlar", lights=2, rows=2), loop(9.6)], 8.1, back=[loop(4.2), dict(at=9.5, sill=1.2, wide=1.7, spring=3.4, arch="point", stone="ashlar", lights=2, rows=2)])

# What is left of the halls and rooms around the courtyard.
door = lambda x: (x, 0.0, 1.1, 2.1, 1, 1, "point")
pane = lambda x, z=3.9: (x, z, 1.0, 1.7, 2, 1, "point")
R.wall((-18, -13.8), (-3.6, -13.8), [17.4, 16.9, 17.2, 17.7, 17.5, 17.3, 15.5, 17.0, 13.3], 1.1, [door(3.4), door(8.6), pane(5.8), pane(11.2)], worn=0.35)
R.wall((-3.6, -13.8), (3.6, -13.8), [13.3, 13.9, 12.3, 10.3], 1.1, [door(2.6)], worn=0.3)
R.wall((-1.0, -14.2), (-1.0, -20.8), [13.9, 12.4, 11.6, 12.4], 1.0, [door(3.2)], worn=0.3)
R.wall((-11.4, -10.4), (-11.4, -20.6), [11.2, 16.2, 17.4, 12.8, 9.6], 0.9, [door(5.2)], worn=0.3)
R.wall((-18, 0), (-11.6, 0), [17.8, 17.7, 17.6, 16.6], 1.0, [door(2.6), pane(3.4)], worn=0.3)
R.wall((-18, 6.0), (-12.6, 6.0), [17.5, 14.6, 12.1], 1.0, [door(2.6)], worn=0.3)
R.wall((-12.2, 6.4), (-12.2, -4.6), [10.2, 9.8, 12.8, 16.6, 13.0, 10.7], 0.9, [door(3.4), door(8.8)], worn=0.35)
R.wall((-12.6, 14.0), (4.0, 14.0), [9.5, 9.7, 9.4, 10.1, 11.4, 12.2, 11.6, 10.7, 9.3], 0.8, [], worn=0.25)
R.wall((12.6, 8.3), (19.6, 8.3), [11.9, 14.6, 15.3, 13.2], 1.0, [door(2.4)], worn=0.3)
R.wall((12.4, 14.6), (19.6, 14.6), [9.8, 10.0, 9.0, 15.8], 0.9, [], worn=0.25)
R.wall((12.2, 14.4), (12.2, -13.6), [9.6, 9.1, 11.8, 9.4, 8.9, 9.9, 10.0, 9.5, 8.9, 9.3], 0.8, [], worn=0.2)
R.wall((3.8, -20.2), (12.4, -20.2), [11.8, 10.2, 12.2, 11.5], 0.8, [], worn=0.3)
# The kitchen's three arches.
R.wall((3.4, -14.4), (3.4, -20.8), [13.6, 14.3, 14.0, 12.4], 0.9, [(1.6, 0, 1.3, 2.4, 1, 1, "point"), (3.4, 0, 1.3, 2.4, 1, 1, "point"), (5.2, 0, 1.3, 2.4, 1, 1, "point")], worn=0.2)

# The way in: the broken barbican on its island and the wooden bridge across the moat.
R.wall((-2.6, 41.4), (-2.6, 47.4), [11.6, 11.9, 11.0, 9.6], 1.2, [], worn=0.3)
R.wall((-2.2, 41.8), (0.2, 41.8), [11.4, 10.2], 1.0, [], worn=0.2)
for s in (-1, 1):
    x = 1.0 + s * 1.5
    S.beam("wood", (x, 29.6, 0.55), (x, 41.0, 0.55), 0.05, 0.06)
    S.beam("wood", (x, 29.6, 0.1), (x, 41.0, 0.1), 0.04, 0.05)
    for k in range(8):
        S.block("wood", x - 0.06, 29.6 + k * 1.63 - 0.06, x + 0.06, 29.6 + k * 1.63 + 0.06, -0.9, 0.62)
S.block("wood", -0.5, 26.0, 2.5, 41.2, -0.5, -0.36, bottom=True)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
