"""Langstone Mill, on the shore of Chichester Harbour: a tide mill of about 1800 in black tar, with the round tower of an older windmill beside it.
Plan, ridges, eaves and tower are measured in the national laser scan. Doors and windows are placed as such houses usually have them.

u runs east along the mill, v runs north, both from a spot between the mill and the tower. Heights are above the lane behind it. The harbor's bed is about 3 meters lower.
"""
import math, sys
from pier import Pier

TURN = 15
S = Pier(-3.6, 0)
COLORS = {"tar": "#2b2a2a", "paint": "#e8e4d8", "slate": "#7a4a3a", "lead": "#4a4b4d", "wood": "#7d7466", "glass": "#4b5a63", "brick": "#8b5a47"}


def sash(a, b, at, z, wide=1.0, tall=1.35):
    """A white window with four panes in a wall from a to b, seen from its right-hand side."""
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    put = lambda s, h, out: (a[0] + d[0] * (at + s) + n[0] * out, a[1] + d[1] * (at + s) + n[1] * out, z + h)
    S.quad("glass", put(-wide / 2, 0, 0.03), put(wide / 2, 0, 0.03), put(wide / 2, tall, 0.03), put(-wide / 2, tall, 0.03))
    for s in (-wide / 2, 0, wide / 2):
        S.beam("paint", put(s, 0, 0.05), put(s, tall, 0.05), 0.05 if s else 0.03)
    for h in (0, tall / 2, tall):
        S.beam("paint", put(-wide / 2, h, 0.05), put(wide / 2, h, 0.05), 0.05 if h != tall / 2 else 0.03)


def house(u0, u1, v0, v1, eaves, ridge, windows, across=False):
    """Black boards over a brick foot, under a tiled roof. `windows` lists a wall, a spot along it and a height."""
    S.block("brick", u0, v0, u1, v1, -4, 0.3)
    c = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    walls = list(zip(c, c[1:] + c[:1]))
    for k, (a, b) in enumerate(walls):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        S.quad("tar", (*a, 0.3), (*b, 0.3), (*b, eaves), (*a, eaves))
        if (k % 2 == 1) != across:
            S.tri("tar", (*a, eaves), (*b, eaves), (*m, ridge))
        # The lower edge of each board stands out a little.
        long, n = math.dist(a, b), ((b[1] - a[1]) / math.dist(a, b), -(b[0] - a[0]) / math.dist(a, b))
        for i in range(int((eaves - 0.3) / 0.3)):
            z = 0.32 + i * 0.3
            S.quad("tar", (a[0] + n[0] * 0.04, a[1] + n[1] * 0.04, z), (b[0] + n[0] * 0.04, b[1] + n[1] * 0.04, z), (*b, z + 0.28), (*a, z + 0.28))
    for k, at, z, *size in windows:
        sash(*walls[k], at, z, *size)
    p, q = (((u0 + u1) / 2, v0 - 0.25), ((u0 + u1) / 2, v1 + 0.25)) if across else ((u0 - 0.25, (v0 + v1) / 2), (u1 + 0.25, (v0 + v1) / 2))
    half = (u1 - u0 if across else v1 - v0) / 2
    drop = (ridge - eaves) / half * 0.3
    S.ridge(p, q, half + 0.3, eaves - drop, ridge + 0.05, "slate", 99)
    S.ridge(p, q, half + 0.3, eaves - drop - 0.12, ridge - 0.07, "slate", 99)


# The tide mill, and its wing toward the water.
house(-12.2, 3.0, -4.0, 3.2, 2.9, 5.7, [(0, 1.8, 1.0), (0, 11.4, 1.0), (0, 13.6, 1.0), (1, 2.2, 1.0), (1, 5.0, 1.0), (1, 3.6, 3.4, 0.8, 1.0), (2, 2.6, 1.0), (2, 5.8, 1.0), (2, 12.0, 1.0), (3, 2.2, 1.0), (3, 5.0, 1.0), (3, 3.6, 3.4, 0.8, 1.0)])
house(-9.6, -5.2, -8.4, -3.4, 2.1, 3.4, [(0, 1.3, 0.75, 0.9, 1.2), (0, 3.1, 0.75, 0.9, 1.2), (3, 2.2, 0.75), (1, 1.6, 0.75)], across=True)
S.block("brick", -3.2, -0.9, -2.3, -0.1, 4.6, 7.0)
S.block("brick", -9.4, -0.9, -8.6, -0.1, 4.6, 6.7)

# The round tower, slimmer toward the top, with a low lead cap.
AT, foot, neck, top = (6.4, 0.7), 3.45, 2.75, 6.7
wide = lambda z: foot + (neck - foot) * (z + 4) / (top + 4)
S.turned([(foot, -4), (wide(1), 1), (wide(4), 4), (neck, top)], "tar", 40, AT)
S.turned([(neck, top), (neck + 0.22, top), (neck + 0.22, top + 0.16), (0.3, top + 0.75), (0, top + 0.8)], "lead", 40, AT)
for z, spots in ((0.9, (-150, -90, -30, 30)), (3.9, (-120, -60, 0, 60, 180))):
    for deg in spots:
        c, s, r = math.cos(math.radians(deg)), math.sin(math.radians(deg)), wide(z) + 0.04
        m = (AT[0] + c * r, AT[1] + s * r)
        sash((m[0] + s, m[1] - c), (m[0] - s, m[1] + c), 1.0, z, 0.95, 1.4)

# A lower white room between them, with a terrace on its roof, and a wooden deck on posts over the water.
S.block("paint", 3.0, -4.6, 8.6, 1.0, -4, 2.8, cap="wood")
for at in (1.0, 2.8, 4.6):
    sash((3.0, -4.6), (8.6, -4.6), at, 0.6, 1.3, 1.6)
sash((8.6, -4.6), (8.6, 1.0), 1.5, 0.6, 1.2, 1.6)
S.block("wood", -11.6, -10.6, 4.6, -4.0, 0.0, 0.18, bottom=True)
for line, z in (([(-11.6, -4.2), (-11.6, -10.6), (4.6, -10.6), (4.6, -4.8)], 0.18), ([(3.1, -4.5), (8.5, -4.5), (8.5, -2.4)], 2.8)):
    for a, b in zip(line, line[1:]):
        n = max(1, round(math.dist(a, b) / 1.5))
        for h in (0.5, 1.0):
            S.beam("wood", (*a, z + h), (*b, z + h), 0.045)
        for k in range(n + 1):
            p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            S.beam("wood", (*p, z), (*p, z + 1.0), 0.05)
for u in range(6):
    for v in (-10.3, -7.4):
        S.beam("wood", (-11.3 + u * 3.1, v, -4), (-11.3 + u * 3.1, v, 0.0), 0.13, 8)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
