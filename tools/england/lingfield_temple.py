"""The London England Temple at Newchapel, near Lingfield, opened in 1958: plain walls of white Portland stone on a low ground floor, tall slits of windows, and a square tower with a slender spire of green copper.
Its floor plan, its direction and every height up to the lantern under the spire are measured in the national laser scan, which has no returns from the slim spire itself. Its top, 50 m, is the height that Wikipedia gives. The windows, the steps and the lantern follow openly licensed photos on Wikimedia Commons.

x runs along the building toward its tower and front door, y across it to the north. Heights are above the ground at the back.
"""
import math, sys
from gothic import Stone

TURN = 9
S = Stone()
COLORS = {"ashlar": "#d3cdbb", "stone": "#a89f8c", "copper": "#5d8a77", "copper-dark": "#3f6355", "gold": "#d2a63c", "glass": "#2c3436", "lead": "#8b8d8c", "metal": "#3a3d3c", "plank": "#5a4a38"}
MID = 0.5


def slit(at, sill, wide, tall, lights=1):
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=lights, bar=0.07, stone="ashlar", hood=False)


def box(x0, y0, x1, y1, low, high, holes, kind="ashlar", deep=0.4, edge=0.0):
    """Four walls with openings, and a thin projecting edge along their top. `holes` are for the south, east, north and west side."""
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k in range(4):
        S.wall(c[k], c[(k + 1) % 4], low, high, holes[k], kind=kind, deep=deep)
    if edge:
        S.block("ashlar", x0 - edge, y0 - edge, x1 + edge, y1 + edge, high, high + 0.28, bottom=True, cap="lead")


# The ground floor, with small square windows near the corners and wide leaded ones along the south side.
P = (-25.2, MID - 12.9, 23.4, MID + 12.9)
small = lambda at: slit(at, 2.9, 1.05, 1.05)
wide = [slit(x, 1.5, 3.1, 3.0, 6) for x in (15.2, 18.7, 22.2, 25.7)]
long, deep = P[2] - P[0], P[3] - P[1]
box(*P, -1.2, 5.85, [[small(3), small(7), small(11), *wide, small(31), small(35), small(43)], [small(1.8), small(3.7), small(5.6), small(deep - 5.6), small(deep - 3.7), small(deep - 1.8)], [small(x) for x in (4, 8, 12, 16, 37, 41, 45)], [small(x) for x in (4.6, 10, 15.8, 21.2)]], edge=0.22)
# A side entrance to the north.
box(-5.0, P[3] - 0.1, 4.2, P[3] + 2.7, -1.2, 5.2, [[], [], [dict(at=4.6, sill=0.0, wide=2.2, spring=2.7, arch="flat", door=True, stone="ashlar", hood=False)], []], edge=0.15)

# The hall above it: three tall windows at the back, two beside the tower and six along each side.
M = (-19.0, MID - 8.4, 16.6, MID + 8.4)
tall = lambda at: slit(at, 6.7, 0.95, 8.7, 2)
side = [tall((M[2] - M[0]) * (k + 0.5) / 6) for k in range(6)]
box(*M, 5.9, 17.5, [side, [tall(2.9), tall(16.8 - 2.9)], side, [tall(2.9), tall(8.4), tall(16.8 - 2.9)]], edge=0.2)

# The tower, with a row of square sinkings under its edge.
T = (12.3, MID - 2.9, 18.1, MID + 2.9)
box(*T, 5.9, 23.8, [[slit(x, 22.1, 0.9, 0.8) | {"glass": "ashlar"} for x in (1.25, 2.9, 4.55)]] * 4, deep=0.18, edge=0.22)
AT = ((T[0] + T[2]) / 2, MID)


def octagon(half, cut):
    x, y, c = *AT, half * cut
    return [(x - half + c, y - half), (x + half - c, y - half), (x + half, y - half + c), (x + half, y + half - c), (x + half - c, y + half), (x - half + c, y + half), (x - half, y + half - c), (x - half, y - half + c)]


def ribbed(half, cut, low, high, bays, open=0.62):
    """A stage of the lantern: a dark core, upright copper ribs in front of it and a flat edge on top."""
    S.prism("copper-dark", octagon(half - 0.16, cut), low, high)
    ring = octagon(half, cut)
    for k in range(8):
        a, b = ring[k], ring[(k + 1) % 8]
        d = math.dist(a, b)
        n = bays if k % 2 == 0 else 1
        for i in range(n + 1):
            t = i / n
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            S.beam("copper", (*p, low), (*p, high + 0.12), 0.13, 0.13)
    S.prism("copper", octagon(half + 0.06, cut), low, low + (high - low) * (1 - open) * 0.6, top=True)
    S.prism("copper", octagon(half + 0.1, cut), high - 0.32, high, bottom=True)


ribbed(2.15, 0.38, 24.05, 26.75, 4)
ribbed(1.72, 0.40, 26.75, 28.25, 3, open=0.7)
# The spire swells a little toward its foot.
TIP = 50.0
rings = [(1.36, 28.25), (1.22, 30.2), (0.86, 37.0), (0.50, 44.0), (0.17, TIP)]
for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
    a, b = octagon(r0, 0.5), octagon(r1, 0.5)
    for k in range(8):
        j = (k + 1) % 8
        S.quad("copper", (*a[k], z0), (*a[j], z0), (*b[j], z1), (*b[k], z1))
        S.beam("copper-dark", (*a[k], z0), (*b[k], z1), 0.035, 0.035)
# The golden angel with a trumpet, there since 2008. It faces east.
x, y = AT
S.turned([(0.17, TIP), (0.24, TIP + 0.1), (0.3, TIP + 0.28), (0.24, TIP + 0.46), (0.1, TIP + 0.56), (0.36, TIP + 0.62), (0.27, TIP + 1.2), (0.2, TIP + 1.75), (0.27, TIP + 2.1), (0.1, TIP + 2.3), (0.15, TIP + 2.45), (0.13, TIP + 2.62), (0, TIP + 2.7)], "gold", 12, AT)
S.beam("gold", (x + 0.1, y, TIP + 2.45), (x + 1.35, y + 0.1, TIP + 2.6), 0.035, 0.035)
S.turned([(0.03, TIP + 2.52), (0.13, TIP + 2.68)], "gold", 8, (x + 1.35, y + 0.1))
S.beam("gold", (x, y - 0.25, TIP + 2.12), (x + 0.6, y - 0.1, TIP + 2.45), 0.06, 0.06)
S.beam("gold", (x, y + 0.25, TIP + 2.12), (x - 0.1, y + 0.55, TIP + 1.6), 0.06, 0.06)

# The front door in a deep frame, up two flights of steps from the garden.
F = 1.75
for s in (-1, 1):
    S.block("ashlar", P[2] - 0.2, MID + s * 3.25 - 0.3, P[2] + 2.0, MID + s * 3.25 + 0.3, -1.2, 5.6)
    S.block("ashlar", P[2] + 2.0, MID + s * 3.55 - 0.35, P[2] + 9.2, MID + s * 3.55 + 0.35, -1.2, F + 0.15)
S.block("ashlar", P[2] - 0.2, MID - 3.75, P[2] + 2.2, MID + 3.75, 5.45, 5.95, bottom=True, cap="lead")
S.wall((P[2] + 0.12, MID - 2.95), (P[2] + 0.12, MID + 2.95), 0, 5.5, [dict(at=2.95, sill=F, wide=2.7, spring=3.1, arch="flat", lights=4, bar=0.1, stone="metal", hood=False)], kind="ashlar", deep=0.3)
S.block("stone", P[2] - 0.2, MID - 3.2, P[2] + 2.6, MID + 3.2, -1.2, F)
for k in range(9):
    S.block("stone", P[2] + 2.6 + k * 0.42, MID - 3.2, P[2] + 3.02 + k * 0.42, MID + 3.2, -1.2, F - 0.17 * (k + 1))
for s in (-3.0, 0, 3.0):
    S.beam("metal", (P[2] + 2.6, MID + s, F + 0.95), (P[2] + 6.4, MID + s, F - 0.6), 0.035, 0.035)
    for t in (0, 0.5, 1):
        a = P[2] + 2.6 + 3.8 * t
        S.beam("metal", (a, MID + s, F - 1.55 * t - 0.1), (a, MID + s, F + 0.95 - 1.55 * t), 0.03, 0.03)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
