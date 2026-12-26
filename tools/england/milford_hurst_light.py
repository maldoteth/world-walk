"""Hurst Point Lighthouse, from 1867: a round white tower, 26 m high, with its lantern and gallery, the white fog signal house with round windows and the small slate store at its foot, all on a green band.
The heights and the plans of the tower and the fog house come from the laser scan and OpenStreetMap, and the windows, the lantern and the colors from openly licensed photos on Wikimedia Commons.

u runs east and v north, from the middle of the tower. Heights are above the grass.
"""
import math, sys
from gothic import Stone

S = Stone()
COLORS = {"paint": "#eeece5", "paint green": "#1f7565", "paint grey": "#c9cbc8", "glass": "#39454d", "metal": "#d9dad6", "slate": "#565b62", "wood": "#5b6a66", "lamp": "#f2d9a0", "metal vane": "#a58a3e"}
r = lambda z: 3.25 - (z / 20.0) * 1.05
S.turned([(3.32, -1.5), (3.32, 1.1)], "paint green", 40)
S.turned([(3.32, 1.1), (r(1.1), 1.15), *[(r(z), z) for z in (5, 9, 13, 17, 19.2)], (2.35, 19.5), (2.6, 19.9), (2.95, 20.2), (2.95, 20.45), (0, 20.45)], "paint", 40)
# The windows, one above the other on the west, and a door.
for z, tall, wide, turn in ((4.6, 1.0, 0.6, 180), (9.0, 1.1, 0.6, 180), (13.2, 1.1, 0.6, 180), (17.0, 1.1, 0.7, 180), (17.0, 1.1, 0.7, 60), (17.0, 1.1, 0.7, 300), (9.0, 1.1, 0.6, 40)):
    a = math.radians(turn)
    d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    put = lambda out, side, up: (d[0] * out + e[0] * side, d[1] * out + e[1] * side, up)
    R = r(z)
    S.beam("paint grey", put(R - 0.05, 0, z - 0.75), put(R - 0.05, 0, z + 0.75), wide / 2 + 0.14, 0.09)
    S.beam("glass", put(R + 0.02, 0, z - tall / 2), put(R + 0.02, 0, z + tall / 2), wide / 2, 0.07)
# The gallery with its rail, the lantern and its dome.
M = 20
ring = lambda q, k, z: (q * math.cos(2 * math.pi * k / M), q * math.sin(2 * math.pi * k / M), z)
for k in range(M):
    S.beam("metal", ring(2.85, k, 20.4), ring(2.85, k, 21.5), 0.03, 0.03)
    for z in (20.8, 21.15, 21.5):
        S.beam("metal", ring(2.85, k, z), ring(2.85, k + 1, z), 0.025, 0.025)
S.turned([(2.05, 20.45), (2.05, 21.4), (2.15, 21.45), (2.15, 21.55), (1.9, 21.6)], "paint", 24)
S.turned([(1.88, 21.6), (1.88, 23.9)], "glass", 24)
S.turned([(0.7, 21.6), (0.85, 22.4), (0.7, 23.2), (0, 23.3)], "lamp", 16)
for k in range(12):
    p = lambda q, z: (1.92 * math.cos(q), 1.92 * math.sin(q), z)
    a, b = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
    S.beam("metal", p(a, 21.6), p(b, 22.75), 0.035, 0.035)
    S.beam("metal", p(b, 21.6), p(a, 22.75), 0.035, 0.035)
    S.beam("metal", p(a, 22.75), p(b, 23.9), 0.035, 0.035)
    S.beam("metal", p(b, 22.75), p(a, 23.9), 0.035, 0.035)
S.turned([(1.95, 23.85), (2.15, 23.9), (2.15, 24.1), (1.85, 24.6), (1.2, 25.1), (0.5, 25.35), (0.34, 25.5), (0.4, 25.8), (0.2, 26.0), (0, 26.05)], "paint", 24)
S.beam("metal vane", (0, 0, 26), (0, 0, 27.4), 0.03, 0.03)
S.beam("metal vane", (-0.6, 0, 27.0), (0.7, 0, 27.0), 0.03, 0.12)


def put_down(part, at, turn):
    """Adds a house, drawn from its own corner, at its place beside the tower."""
    c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for kind, faces in part.faces.items():
        S.faces.setdefault(kind, []).extend(tuple((at[0] + x * c - y * d, at[1] + x * d + y * c, z) for x, y, z in f) for f in faces)


def house(H, u0, v0, u1, v1, top, holes):
    """White walls on a green band, with a flat roof behind a plain parapet."""
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        H.wall(a, b, 0.9, top, holes.get(k, []), kind="paint", deep=0.18, strings=((top - 0.55, 0.22, 0.12),))
        H.parapet(a, b, top - 0.02, top + 0.35, 0.4, kind="paint")
    H.block("paint green", u0 - 0.05, v0 - 0.05, u1 + 0.05, v1 + 0.05, -1.5, 0.9)
    H.block("paint grey", u0 + 0.2, v0 + 0.2, u1 - 0.2, v1 - 0.2, top - 0.3, top - 0.02)


eye = lambda at, z=3.1: dict(at=at, sill=z, wide=0.75, spring=0.4, arch="round", stone="paint grey", hood=False)
pane = lambda at, z=1.7, w=0.9, h=1.4: dict(at=at, sill=z, wide=w, spring=h, arch="flat", stone="paint grey", hood=False, lights=2, bar=0.05)
fog = Stone()
house(fog, 2.4, -2.3, 14.2, 2.3, 6.2, {0: [eye(2.6, 3.4), eye(5.9, 3.4), eye(9.2, 3.4)], 2: [eye(2.6, 3.4), dict(at=6.2, sill=0.95, wide=1.2, spring=2.2, arch="flat", stone="paint grey", glass="wood", hood=False), eye(9.2, 3.4)], 1: [eye(2.3, 3.4)]})
house(fog, 0, -1.7, 2.4, 1.7, 2.6, {3: [pane(1.7, 1.2, 0.8, 0.9)]})
put_down(fog, (-15.15, -0.9), -50.7)
# The small store with its slate roof, beside the tower.
store = Stone()
long, half = 8.2, 2.25
store.wall((0, half), (0, -half), 0.9, 2.7, kind="paint", gable=4.75)
store.wall((long, -half), (long, half), 0.9, 2.7, [pane(half, 1.5, 0.9, 1.1)], kind="paint", deep=0.18, gable=4.75)
store.wall((0, -half), (long, -half), 0.9, 2.7, [pane(5.6, 1.3, 0.8, 0.9)], kind="paint", deep=0.18)
store.wall((long, half), (0, half), 0.9, 2.7, [pane(3.0, 1.3, 0.8, 0.9)], kind="paint", deep=0.18)
store.block("paint green", -0.05, -half - 0.05, long + 0.05, half + 0.05, -1.5, 0.9)
store.ridge((-0.15, 0), (long + 0.15, 0), half + 0.2, 2.55, 4.9, "slate", rolls=0)
put_down(store, (-3.15, 3.85), 130)
print(f"{S.write(sys.argv[1], 0, COLORS)} triangles")
