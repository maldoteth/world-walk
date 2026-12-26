"""The Semaphore Tower on Chatley Heath, Cobham, from 1822: an eight-sided tower of five floors that passed messages between London and Portsmouth with the two arms on its mast.
Its height, width and direction are measured in the national laser scan. The sash windows on every other side, the blind ones between them, the band over the ground floor, the porch on the north side and the kitchen on the south side follow its entry on the National Heritage List, 1286699, and openly licensed photos.

v points to the porch. Heights are above the ground at the porch.
"""
import math, sys
from gothic import Stone

TURN = 36
S = Stone()
COLORS = {"brick": "#a65f44", "stone": "#c9bfa9", "paint": "#f0eee8", "slate": "#5b5d66", "lead": "#9c9e9e", "wood": "#2e4a86", "red": "#c2453a", "glass": "#3a4550", "iron": "#2e3032"}
FLAT, TOP = 3.35, 19.3
# The tower leans in a little toward the top, so every floor is a ring of its own.
half = lambda z: FLAT - 0.42 * max(0, z) / TOP
ring = lambda r: [(r / math.cos(math.pi / 8) * math.cos(math.pi / 8 + math.pi / 4 * k), r / math.cos(math.pi / 8) * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
FLOORS = [(-1.2, 4.9), (4.9, 8.5), (8.5, 12.1), (12.1, 15.7), (15.7, TOP)]
sash = lambda at, sill, wide=0.95, tall=1.55, **k: dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=3, sash=4, bar=0.05, stone="paint", hood=False, **k)
for i, (low, high) in enumerate(FLOORS):
    p = ring(half((low + high) / 2))
    for k in range(8):
        # Side 0 looks to the northeast, 1 to the porch, 5 to the kitchen.
        a, b = p[(k) % 8], p[(k + 1) % 8]
        long = math.dist(a, b)
        z = low + (2.7 if i == 0 else 1.15)
        if k % 2 == 1:
            holes = [] if k == 5 or (i == 0 and k == 1) else [sash(long / 2, z)]
        else:
            holes = [dict(at=long / 2, sill=z - 0.05, wide=1.05, spring=1.7, arch="flat", stone="brick", glass="brick", hood=False)]
        S.wall(a, b, low, high, holes, kind="brick", deep=0.14 if k % 2 == 0 else 0.22)
        if holes:
            d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
            n = (d[1], -d[0])
            q = lambda s, o: (a[0] + d[0] * s + n[0] * o, a[1] + d[1] * s + n[1] * o)
            S.prism("stone", [q(long / 2 - 0.68, 0.09), q(long / 2 + 0.68, 0.09), q(long / 2 + 0.68, -0.05), q(long / 2 - 0.68, -0.05)], z - 0.17, z - 0.05, bottom=True)
    if i:
        # Close the small step where one ring ends and the next begins.
        S.prism("brick", ring(half((FLOORS[i - 1][0] + low) / 2)), low - 0.02, low + 0.01)
S.prism("brick", ring(FLAT + 0.12), -1.2, 0.75)
S.prism("stone", ring(FLAT + 0.14), 0.75, 0.84)
S.prism("brick", ring(half(4.9) + 0.13), 4.8, 5.08, bottom=True)
S.prism("brick", ring(half(TOP) + 0.13), TOP - 0.85, TOP - 0.62, bottom=True)
S.prism("stone", ring(half(TOP) + 0.12), TOP - 0.02, TOP + 0.14, bottom=True)
r = ring(half(TOP) - 0.06)
for k in range(8):
    a, b = r[k], r[(k + 1) % 8]
    for z in (0.62, 1.05):
        for x, y in ((a, b), (b, a)):
            S.quad("iron", (*x, TOP + z), (*y, TOP + z), (*y, TOP + z + 0.05), (*x, TOP + z + 0.05))
    S.block("iron", a[0] - 0.03, a[1] - 0.03, a[0] + 0.03, a[1] + 0.03, TOP + 0.1, TOP + 1.1)
# The chimney over the south side, and the mast with its two arms.
S.block("brick", -0.6, -half(TOP) - 0.02, 0.6, -half(TOP) + 0.75, TOP, TOP + 1.35)
S.block("stone", -0.68, -half(TOP) - 0.1, 0.68, -half(TOP) + 0.83, TOP + 1.35, TOP + 1.47, bottom=True)
for u in (-0.3, 0.3):
    S.turned([(0.15, TOP + 1.47), (0.13, TOP + 1.95), (0, TOP + 1.95)], "red", 10, (u, -half(TOP) + 0.36))
S.block("red", -0.14, -0.14, 0.14, 0.14, TOP, TOP + 7.2)
S.cone("paint", [(-0.2, -0.2), (0.2, -0.2), (0.2, 0.2), (-0.2, 0.2)], TOP + 7.2, (0, 0, TOP + 7.6))


def arm(z, angle, long=2.3):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    p = [(x * c - y * s, z + x * s + y * c) for x, y in ((0, -0.16), (long, -0.16), (long, 0.16), (0, 0.16))]
    for v in (0.16, 0.24):
        q = [(x, v, y) for x, y in p]
        S.quad("red", *(q if v < 0.2 else q[::-1]))
    for i in range(4):
        (x0, y0), (x1, y1) = p[i], p[(i + 1) % 4]
        S.quad("red", (x0, 0.24, y0), (x1, 0.24, y1), (x1, 0.16, y1), (x0, 0.16, y0))


arm(TOP + 6.6, 215)
arm(TOP + 3.0, -35)
# The porch, up five steps, with slim windows beside a blue door.
g = FLAT + 1.55
P = [(1.35, FLAT - 0.3), (1.35, g), (-1.35, g), (-1.35, FLAT - 0.3)]
S.wall(P[0], P[1], -1.2, 3.5, [sash(0.95, 1.6, 0.7, 1.45)], kind="brick", deep=0.2)
S.wall(P[1], P[2], -1.2, 3.5, [dict(at=1.35, sill=0.95, wide=1.0, spring=2.1, arch="flat", door=True, stone="paint", hood=False)], kind="brick", deep=0.2)
S.wall(P[2], P[3], -1.2, 3.5, [sash(0.95, 1.6, 0.7, 1.45)], kind="brick", deep=0.2)
e = [(-1.55, FLAT - 0.4), (1.55, FLAT - 0.4), (1.55, g + 0.2), (-1.55, g + 0.2)]
S.prism("stone", e, 3.44, 3.52, bottom=True)
apex = [(-0.02, FLAT - 0.4, 4.5), (0.02, FLAT - 0.4, 4.5)]
S.quad("slate", (*e[1], 3.52), (*e[2], 3.52), apex[1], apex[1])
S.quad("slate", (*e[2], 3.52), (*e[3], 3.52), apex[0], apex[1])
S.quad("slate", (*e[3], 3.52), (*e[0], 3.52), apex[0], apex[0])
for i in range(5):
    S.block("stone", -0.75, g, 0.75, g + 0.3 * (5 - i), -1.2, 0.16 + 0.17 * i)
for u in (-0.75, 0.75):
    for i in range(6):
        S.block("iron", u - 0.02, g + 0.1 + 0.27 * i, u + 0.02, g + 0.14 + 0.27 * i, 0, 1.9 - 0.17 * i)
    for x in (0, 1):
        q = [(u, g + 0.05, 1.95), (u, g + 1.55, 1.05), (u, g + 1.55, 1.11), (u, g + 0.05, 2.01)]
        S.quad("iron", *(q if x else q[::-1]))
# The kitchen wing, one floor over a basement, with its chimney on the far gable.
w, near, far = 2.35, -FLAT + 0.5, -FLAT - 4.9
K = [(-w, near), (-w, far), (w, far), (w, near)]
S.wall(K[0], K[1], -1.2, 3.95, [sash(2.8, 2.0, 0.95, 1.45), dict(at=2.8, sill=0.25, wide=0.95, spring=0.75, arch="flat", lights=3, sash=2, bar=0.05, stone="paint", hood=False)], kind="brick", deep=0.2)
S.wall(K[1], K[2], -1.2, 3.95, [dict(at=3.6, sill=0.1, wide=0.95, spring=2.1, arch="flat", door=True, stone="paint", hood=False)], kind="brick", deep=0.2)
S.wall(K[2], K[3], -1.2, 3.95, [sash(2.6, 2.0, 0.95, 1.45)], kind="brick", deep=0.2)
o = 0.16
E = [(-w - o, near), (-w - o, far - o), (w + o, far - o), (w + o, near)]
S.prism("stone", E, 3.9, 3.98, bottom=True)
ridge = [(0, near, 5.1), (0, far + 2.2, 5.1)]
S.quad("slate", (*E[0], 3.98), (*E[1], 3.98), ridge[1], ridge[0])
S.quad("slate", (*E[2], 3.98), (*E[3], 3.98), ridge[0], ridge[1])
S.tri("slate", (*E[1], 3.98), (*E[2], 3.98), ridge[1])
S.block("brick", -0.5, far - 0.05, 0.5, far + 0.6, 3.9, 6.2)
S.block("stone", -0.57, far - 0.12, 0.57, far + 0.67, 6.2, 6.3, bottom=True)
for u in (-0.24, 0.24):
    S.turned([(0.13, 6.3), (0.12, 6.75), (0, 6.75)], "red", 10, (u, far + 0.27))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
