"""Chichester Cross, the market cross of 1501 where the city's four streets meet: eight open arches around a pillar, and eight flying ribs that carry a lantern.
Width, direction and heights come from the national laser scan. The arches, niches, clocks and pinnacles follow openly licensed photos on Wikimedia Commons.

Every side is drawn with x along it and z up. Side 0 looks toward the east, before the whole turns 18 degrees.
"""
import math, sys
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from gothic import Stone, arch

S = Stone()
COLORS = {"ashlar": "#c3b08a", "stone dark": "#8f8468", "stone": "#a8987a", "gold": "#d3aa45", "paint": "#efe9d8", "slate": "#26282b", "metal": "#4c5a55", "wood": "#5b4632"}
STEP, WALL, RAIL, WIDE = 0.24, 6.95, 7.45, 3.85  # The step, the top of the wall, the top of the parapet, and from the middle to a side
HALF = WIDE * math.tan(math.pi / 8)
SPRING, SPAN = 2.75, 1.85
corner = lambda r, k: (r / math.cos(math.pi / 8) * math.cos(math.pi / 4 * k - math.pi / 8), r / math.cos(math.pi / 8) * math.sin(math.pi / 4 * k - math.pi / 8))


def ring(profile, kind, down=False):
    """An eight-sided shape from (distance to a side, height) pairs, from the bottom up. With `down` it is seen from inside."""
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        for k in range(8):
            q = [(*corner(r0, k), z0), (*corner(r0, k + 1), z0), (*corner(r1, k + 1), z1), (*corner(r1, k), z1)]
            S.quad(kind, *(q[::-1] if down else q))


def side(k, r):
    """The left and right end of a side at this distance, as seen from outside."""
    return corner(r, k), corner(r, k + 1)


def board(k, r, shape, thick, kind="ashlar"):
    """A flat shape in front of side k. Its x runs from the middle of the side."""
    a, b = side(k, r)
    S.cutout(kind, a, b, affinity.translate(shape, r * math.tan(math.pi / 8), 0), thick)


# The step around it, the floor, and the pillar in the middle with its seat.
ring([(4.75, -0.6), (4.75, STEP), (0, STEP)], "stone")
S.turned([(1.1, STEP), (1.1, 0.62), (1.18, 0.64), (1.18, 0.74), (0.62, 0.74), (0.62, 0.95), (0.42, 1.05), (0.42, 2.6), (0.56, 2.75), (0.56, 2.9)], "ashlar", 16)
# A vault that opens like a fan from the pillar and from the piers.
ring([(0.5, 2.85), (0.62, 3.4), (0.95, 3.85), (1.5, 4.1), (2.2, 4.15), (2.8, 3.95), (3.1, 3.6)][::-1], "ashlar")
for k in range(16):
    a = math.pi / 8 * k + math.pi / 8
    for (r0, z0), (r1, z1) in zip(*(lambda p: (p, p[1:]))([(0.52, 2.8), (0.64, 3.33), (0.97, 3.77), (1.5, 4.02), (2.2, 4.07), (2.85, 3.86)])):
        S.beam("ashlar", (r0 * math.cos(a), r0 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z1), 0.05, 0.1)

# The hood over each arch swings up into a point.
HOOD = [(1.17, 2.7), (1.14, 3.1), (0.98, 3.5), (0.7, 3.85), (0.42, 4.15), (0.22, 4.55), (0.1, 5.0), (0.05, 5.45)]
hood = LineString([(-x, z) for x, z in HOOD] + HOOD[::-1])
leaf = lambda x, z, r: Polygon([(x + r * math.cos(t * math.pi / 3), z + r * math.sin(t * math.pi / 3)) for t in range(6)])
leaves = unary_union([leaf(s * x, z, 0.1) for s in (-1, 1) for x, z in ((1.16, 3.2), (0.95, 3.68), (0.66, 4.0), (0.42, 4.32), (0.25, 4.72))] + [leaf(s * 1.2, 2.68, 0.13) for s in (-1, 1)])
finial = unary_union([box(-0.06, 5.3, 0.06, 5.95), leaf(0, 5.66, 0.2), leaf(0, 5.98, 0.12)])
inside = Polygon([(-x, z) for x, z in HOOD] + HOOD[::-1])
hole = Polygon([(x, z) for x, z in [(-SPAN / 2, STEP), (SPAN / 2, STEP)] + [(x, SPRING + z) for x, z in arch(SPAN, "low")]])
niche = box(-0.3, 5.75, 0.3, RAIL)
# Rows of narrow blind panels fill the wall on both sides of the hood.
wall = box(-HALF + 0.3, 3.0, HALF - 0.3, 6.1)
bars = unary_union([LineString([(s * (0.42 + 0.215 * i), 2.9), (s * (0.42 + 0.215 * i), 6.1)]).buffer(0.026, cap_style=2) for s in (-1, 1) for i in range(5)] + [box(-HALF, z, HALF, z + 0.06) for z in (4.86, 6.02)])
heads = unary_union([box(s * (0.42 + 0.215 * i) - (0.215 if s < 0 else 0), z - 0.16, s * (0.42 + 0.215 * i) + (0.215 if s > 0 else 0), z).difference(affinity.scale(Point(s * (0.5275 + 0.215 * i), z - 0.17), 1, 1).buffer(0.105)) for s in (-1, 1) for i in range(4) for z in (4.87, 6.03)])
panels = unary_union([bars, heads]).intersection(wall).difference(inside.buffer(0.1)).difference(niche)
# Four-leaved flowers in the parapet.
flower = lambda x, z, r: unary_union([Point(x + r * 0.62 * math.cos(t * math.pi / 2), z + r * 0.62 * math.sin(t * math.pi / 2)).buffer(r * 0.52, 4) for t in range(4)])
rail = box(-HALF + 0.28, 6.5, HALF - 0.28, 7.12)
rail = rail.difference(unary_union([flower(s * x, 6.81, 0.24) for s in (-1, 1) for x in (0.56, 1.06)])).difference(niche)
gable = [(0.8, 7.4), (0.8, 8.75), (0.72, 9.05), (0.5, 9.4), (0.27, 9.68), (0.15, 9.95), (0.12, 10.3)]
gable = Polygon([(-x, z) for x, z in gable] + gable[::-1])
fringe = unary_union([leaf(s * x, z, 0.1) for s in (-1, 1) for x, z in ((0.84, 8.9), (0.66, 9.25), (0.42, 9.56), (0.24, 9.9))])

for k in range(8):
    clock = k % 2 == 1
    (a, b), (c, d) = side(k, WIDE), side(k, WIDE - 0.75)
    opening = dict(sill=STEP, wide=SPAN, spring=SPRING - STEP, arch="low", hood=False)
    S.wall(a, b, -0.6, WALL + 0.02, [dict(opening, at=HALF, through=0.75), dict(at=HALF, sill=5.75, wide=0.56, spring=1.0, arch="round", hood=False, glass="ashlar")], deep=0.22)
    S.wall(d, c, STEP, 4.2, [dict(opening, at=(WIDE - 0.75) * math.tan(math.pi / 8), through=0.02)])
    board(k, WIDE + 0.05, hood.buffer(0.075, cap_style=2).union(leaves).union(finial), 0.22)
    board(k, WIDE + 0.015, inside.difference(hole.buffer(0.02)).intersection(box(-2, SPRING, 2, 6)), 0.06, "stone")
    board(k, WIDE + 0.02, panels, 0.1)
    # Moldings around the arch.
    board(k, WIDE + 0.03, hole.buffer(0.13).difference(hole.buffer(0.03)).intersection(box(-2, STEP, 2, 6)), 0.09)
    board(k, WIDE + 0.0, rail, 0.26)
    board(k, WIDE - 0.02, box(-HALF + 0.2, 6.45, HALF - 0.2, 7.2).difference(niche), 0.08, "stone")
    for z, tall, out in ((6.2, 0.2, 0.2), (7.2, 0.26, 0.24)):
        for s in (-1, 1):
            board(k, WIDE + out / 2, box(min(s * 0.32, s * (HALF - 0.1)), z, max(s * 0.32, s * (HALF - 0.1)), z + tall), out + 0.1, "stone dark")
    m = math.pi / 4 * k
    out = lambda r: (r * math.cos(m), r * math.sin(m))
    if clock:
        board(k, WIDE - 0.1, gable, 0.42)
        board(k, WIDE - 0.1, fringe, 0.3, "stone dark")
        S.pinnacle(*out(WIDE - 0.1), 10.1, 11.0, 0.13, kind="stone dark")
        dial = Point(0, 8.62)
        board(k, WIDE + 0.13, dial.buffer(0.66, 8), 0.06, "slate")
        board(k, WIDE + 0.16, dial.buffer(0.62, 8).difference(dial.buffer(0.56, 8)), 0.06, "gold")
        board(k, WIDE + 0.16, dial.buffer(0.36, 8), 0.05, "paint")
        numbers = unary_union([affinity.rotate(box(-0.045, 9.0, 0.045, 9.15), -30 * h, origin=(0, 8.62)) for h in range(12)])
        board(k, WIDE + 0.165, numbers, 0.05, "gold")
        hands = unary_union([affinity.rotate(box(-0.03, 8.55, 0.03, 9.1), 60, origin=(0, 8.62)), affinity.rotate(box(-0.04, 8.55, 0.04, 8.95), -50, origin=(0, 8.62))])
        board(k, WIDE + 0.2, hands, 0.04, "slate")
    else:
        S.pinnacle(*out(WIDE + 0.02), 6.9, 9.5, 0.2)
    # The buttress at the corner, and the rib that flies from it to the lantern.
    m2 = math.pi / 4 * k - math.pi / 8
    o = (math.cos(m2), math.sin(m2))
    foot = WIDE / math.cos(math.pi / 8) - 0.12
    S.buttress((o[0] * foot, o[1] * foot), o, [(0.86, 0.75), (0.74, 2.95), (0.56, 5.25), (0.4, 7.3)], 0.62)
    S.pinnacle(o[0] * (foot + 0.16), o[1] * (foot + 0.16), 7.2, 9.9, 0.23)
    top = [(4.15, 7.55), (3.6, 8.0), (3.0, 8.4), (2.4, 8.75), (1.9, 9.15), (1.5, 9.65), (1.2, 10.3), (0.9, 10.9)]
    low = [(0.8, 9.3), (1.3, 8.75), (1.9, 8.35), (2.5, 8.0), (3.1, 7.6), (3.5, 7.2), (3.9, 7.1)]
    rib = unary_union([Polygon(top + low)] + [leaf(x, z + 0.05, 0.13) for x, z in top[1:-1]])
    S.cutout("stone dark", (0, 0), (o[0] * 5, o[1] * 5), rib, 0.3)

# The roof behind the parapet, the pillar that comes through it, and the lantern.
ring([(WIDE - 0.05, 6.95), (0.9, 7.75)], "stone dark")
ring([(1.15, 7.3), (0.98, 8.6), (0.86, 10.2), (0.8, 11.1), (1.02, 11.25), (1.02, 11.42), (0.0, 11.44)], "ashlar")
HEAD = 0.76
half = HEAD * math.tan(math.pi / 8)
light = Polygon([(-0.21, 11.6), (0.21, 11.6)] + [(x, 12.75 + z) for x, z in arch(0.42, "point")])
for k in range(8):
    board(k, HEAD, box(-half, 11.42, half, 13.45).difference(light), 0.16)
ring([(HEAD, 13.4), (0.98, 13.56), (0.98, 13.7), (0.7, 13.86), (0.35, 14.02), (0.14, 14.12), (0.09, 14.4)], "stone dark")
S.turned([(0.05, 14.36), (0.17, 14.44), (0.22, 14.58), (0.17, 14.72), (0.05, 14.8)], "stone dark", 12)
S.turned([(0.03, 14.75), (0.03, 15.9), (0, 15.95)], "metal", 6)
S.cutout("metal", (0, 0), (1, 0.3), Polygon([(0.02, 15.3), (0.6, 15.42), (0.5, 15.6), (0.6, 15.78), (0.02, 15.8)]), 0.03)
print(S.write(sys.argv[1], 18.4, COLORS), "triangles")
