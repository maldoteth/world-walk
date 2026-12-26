"""Saltdean Lido of 1938: a white curved bathing house around a pool, with a round glass front, sun decks on both sides and a flat canopy on its roof.
Its plan and heights are measured in the national laser scan and the open map. The windows, the rails and the lettering toward the pool follow openly licensed photos.
Openings at the back, the width of the doors and the exact spot of the chimney are estimated.

u runs east and v runs north, both from a spot in the middle of the hall. Heights are above the paving around the pool.
"""
import math, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from deco import Deco, arc

S = Deco(0, -0.6)
COLORS = {"paint": "#efede6", "paint-floor": "#b9b4a8", "paint-deck": "#c8b9a0", "lead": "#a9aaa6", "glass": "#4d6a72", "metal": "#3f8585", "metal-rail": "#b9c0c0", "paint-water": "#2f9fc4", "paint-sign": "#2f7779", "slate": "#5b6063"}
DECK, WINGS, HALL, CANOPY = 2.9, 5.0, 6.1, 8.3
DRUM, ROUND = (-1.0, -3.1), 5.8
ALONG = np.array([0.25, 0.968])  # The way the hall runs back from the pool.
ACROSS = np.array([0.968, -0.25])


def corners(shape):
    return list(shape.exterior.coords)[:-1]


def rimmed(shape, low, high, edge=0.35, kind="paint"):
    """White walls around a flat roof that lies a little lower than their top."""
    ring = np.array(corners(shape))
    if not Polygon(ring).exterior.is_ccw:
        ring = ring[::-1]
    d = np.roll(ring, -1, 0) - ring
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    m = n + np.roll(n, 1, 0)
    inner = ring + m / (m * m).sum(1)[:, None] * 2 * edge
    S.prism(kind, ring, low, high - 0.3, bottom=True, cap="lead")
    for i in range(len(ring)):
        a, b, p, q = ring[i - 1], ring[i], inner[i - 1], inner[i]
        S.quad(kind, (*a, high - 0.3), (*b, high - 0.3), (*b, high), (*a, high))
        S.quad(kind, (*a, high), (*b, high), (*q, high), (*p, high))
        S.quad(kind, (*q, high - 0.3), (*p, high - 0.3), (*p, high), (*q, high))


def capsule(a, b, r):
    return LineString([a, b]).buffer(r, quad_segs=10)


# The two wings bend around the pool. Each has changing rooms below, and a sun deck above in front of a wall.
WEST = ([(-27.0, -8.3), (-23.3, -5.7), (-19.7, -3.6), (-16.0, -2.0), (-12.2, -1.0), (-6.4, -0.4)], [(-28.6, -2.2), (-25.2, 0.5), (-20.2, 3.1), (-16.5, 4.2), (-6.2, 4.5)])
EAST = ([(3.6, -3.4), (9.0, -6.9), (13.8, -10.9), (16.6, -14.4), (18.0, -16.8)], [(7.6, 1.6), (15.3, -3.4), (18.8, -6.9), (21.5, -10.6), (23.6, -14.8)])
WEST_END, EAST_END = capsule((-27.4, -4.2), (-29.8, -5.3), 3.4), capsule((21.0, -15.6), (22.3, -18.1), 3.4)
drum = Point(DRUM).buffer(ROUND, quad_segs=14)
hall = unary_union([Polygon([(-6.7, -2.8), (4.6, -4.2), (7.8, 1.6), (11.3, 14.1), (12.8, 16.6), (13.3, 19.6), (12.3, 19.6), (14.3, 27.1), (-0.7, 31.1), (-2.7, 23.6), (-11.7, 25.6), (-16.7, 6.1), (-16.7, 4.5), (-6.7, 4.5)]), drum]).simplify(0.01)
decks = [Point(DRUM).buffer(7.5, quad_segs=14)]
for front, back in (WEST, EAST):
    decks.append(Polygon([*front, *back[::-1]]))
    inside = list(LineString(front).offset_curve(1.1).coords)
    S.prism("paint", Polygon([*inside, *back[::-1]]).buffer(0).exterior.coords[:-1], -0.6, DECK - 0.3, top=False)
    wall = LineString(back)
    S.prism("paint", corners(Polygon([*wall.offset_curve(-0.3).coords, *back[::-1]]).buffer(0)), DECK, WINGS)
    S.prism("paint", corners(Polygon([*wall.offset_curve(-1.25).coords, *back[::-1]]).buffer(0)), WINGS - 0.55, WINGS + 0.02, bottom=True)
    # Long low windows and doors in the shade of the deck.
    line = LineString(inside)
    n = round(line.length / 2.9)
    for k in range(n):
        s = line.length * (k + 0.5) / n
        a, b = (np.array(line.interpolate(s + t).coords[0]) for t in (-0.8, 0.8))
        door = k in (n // 2, n // 2 - 3)
        if door:
            a, b = a + (b - a) * 0.15, b - (b - a) * 0.15
        S.panes(a, b, 0.05 if door else 1.65, 2.2, 0.7 if door else 0.8, bars=0)
    # Dark glass along the deck, half hidden by the roof above it.
    line = wall.offset_curve(-0.3)
    n = round(line.length / 3.2)
    for k in range(n):
        a, b = (line.interpolate(line.length * (k + 0.5) / n + t).coords[0] for t in (-1.0, 1.0))
        S.panes(a, b, DECK + 0.85, DECK + 1.5, 1.0, bars=0)
slab = unary_union(decks).buffer(0.02)
S.prism("paint", corners(slab), DECK - 0.32, DECK, bottom=True, cap="paint-floor")
rails = slab.buffer(-0.12).exterior.difference(unary_union([hall.buffer(0.2), WEST_END.buffer(0.05), EAST_END.buffer(0.05), *(LineString(b).buffer(1.3) for _, b in (WEST, EAST))]))
for line in getattr(rails, "geoms", [rails]):
    if line.length > 1:
        S.rail(list(line.simplify(0.04).coords), DECK, 1.6, "metal-rail")

# The round ends, with a way through beneath them on the side of the pool.
for end, nook in ((WEST_END, (-26.2, -8.4)), (EAST_END, (17.6, -17.2))):
    below = end.difference(Point(nook).buffer(3.0))
    S.prism("paint", corners(below), -0.6, DECK - 0.3, top=False)
    rimmed(end, DECK - 0.32, WINGS + 0.05)

# The hall behind, and the round front with its glass toward the pool.
rimmed(hall, DECK, HALL)
lower = unary_union([hall.difference(Point(DRUM).buffer(9.0)), Polygon([(-6.7, 1.5), (6.4, 0.4), (9.6, 8.0), (-6.7, 8.0)]), Point(DRUM).buffer(4.9, quad_segs=14)]).buffer(0.01)
S.prism("paint", corners(lower), -0.6, DECK, top=False)
curve = arc(DRUM, ROUND, 176, 366, 24)
for k, (a, b) in enumerate(zip(curve, curve[1:])):
    S.panes(a, b, DECK + 0.35, HALL - 1.1, 0.8, bars=2, out=0.04)
for k in range(0, 25, 4):
    p = arc(DRUM, ROUND + 0.1, 176 + 190 * k / 24, 0, 1)[0]
    S.beam("paint", (*p, DECK), (*p, HALL - 1.0), 0.13, 6)
S.prism("paint", corners(Point(DRUM).buffer(ROUND + 0.12, quad_segs=14)), HALL - 1.1, HALL - 1.0, bottom=True)
curve = arc(DRUM, 4.95, 188, 352, 14)
for a, b in zip(curve, curve[1:]):
    S.panes(a, b, 0.05, DECK - 0.4, 0.7, bars=1, out=0.03)
for a in range(186, 360, 29):
    p = arc(DRUM, 6.6, a, 0, 1)[0]
    S.beam("paint", (*p, -0.6), (*p, DECK - 0.3), 0.2, 8)

# Its name in slim letters around the front.
LETTERS = {
    "S": [[(1, 0.85), (0.8, 1), (0.2, 1), (0, 0.85), (0, 0.65), (0.2, 0.53), (0.8, 0.47), (1, 0.35), (1, 0.15), (0.8, 0), (0.2, 0), (0, 0.15)]],
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.35), (0.8, 0.35)]],
    "L": [[(0, 1), (0, 0), (1, 0)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
    "D": [[(0, 0), (0, 1), (0.6, 1), (1, 0.7), (1, 0.3), (0.6, 0), (0, 0)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.5), (0.8, 0.5)]],
    "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
    "I": [[(0.5, 0), (0.5, 1)]],
    "O": [[(0.3, 0), (0.7, 0), (1, 0.3), (1, 0.7), (0.7, 1), (0.3, 1), (0, 0.7), (0, 0.3), (0.3, 0)]],
}
TITLE, STEP = "SALTDEAN LIDO", 0.45
for k, letter in enumerate(TITLE):
    for stroke in LETTERS.get(letter, []):
        at = [(*arc(DRUM, ROUND + 0.07, 253 + math.degrees((k - len(TITLE) / 2 + x * 0.66) * STEP / ROUND), 0, 1)[0], HALL - 0.78 + z * 0.55) for x, z in stroke]
        for a, b in zip(at, at[1:]):
            S.beam("paint-sign", a, b, 0.05)

# A lookout on the roof: a small round room and a long one under a thin flat canopy.
nose, tail = np.array((-1.5, -4.2)), np.array((1.9, 9.9))
S.prism("paint", corners(capsule(nose, tail, 2.65)), CANOPY - 0.2, CANOPY, bottom=True, cap="lead")
S.prism("slate", corners(capsule(nose, tail, 2.7)), CANOPY - 0.13, CANOPY - 0.05, bottom=True)
S.turned([(1.75, HALL - 0.3), (1.75, CANOPY - 0.2)], "paint", 28, tuple(nose + ALONG * 0.4))
a, b = nose + ALONG * 4.6, nose + ALONG * 14.2
room = [a - ACROSS * 1.9, a + ACROSS * 1.9, b + ACROSS * 1.9, b - ACROSS * 1.9]
S.prism("paint", room, HALL - 0.3, CANOPY - 0.2, top=False)
S.panes(room[0], room[1], HALL - 0.1, CANOPY - 0.4, 0.9, bars=0)
for i, j in ((1, 2), (3, 0)):
    p, q = np.array(room[i]), np.array(room[j])
    for k in range(3):
        S.panes(p + (q - p) * (k + 0.2) / 3, p + (q - p) * (k + 0.8) / 3, HALL + 0.6, CANOPY - 0.5, 0.9, bars=0)
S.rail(arc(DRUM, ROUND - 0.2, 150, 385, 26), HALL, 1.2, "metal-rail")
c = nose + ALONG * 8.4 + ACROSS * 3.3
S.block("paint", c[0] - 0.45, c[1] - 0.6, c[0] + 0.45, c[1] + 0.6, HALL - 0.3, 10.4, cap="lead")

# Tall steel windows on both sides of the hall and at its back.
for a, b, n in (((-16.7, 6.1), (-11.7, 25.6), 5), ((-2.7, 23.6), (-0.7, 31.1), 2), ((-0.7, 31.1), (14.3, 27.1), 4), ((14.3, 27.1), (12.3, 19.6), 2), ((11.3, 14.1), (7.8, 1.6), 3), ((-11.7, 25.6), (-2.7, 23.6), 2)):
    a, b = np.array(a), np.array(b)
    if Point((a + b) / 2 + np.array([(b - a)[1], -(b - a)[0]]) / np.linalg.norm(b - a) * 0.5).within(hall):
        a, b = b, a
    for k in range(n):
        p, q = a + (b - a) * (k + 0.22) / n, a + (b - a) * (k + 0.78) / n
        for low, high in ((1.9, 2.9), (3.9, 5.2)):
            S.panes(p, q, low, high, 0.8, bars=1)

# The pool, with its lanes and the little fountain, in pale paving.
POOL = [(-26.6, -28.6), (11.2, -38.2), (13.2, -27.0), (11.0, -23.4), (7.2, -20.6), (2.4, -18.4), (-3.0, -16.8), (-9.0, -15.8), (-15.0, -15.4), (-20.0, -15.9), (-24.4, -18.0)]
S.prism("paint-deck", [(-31.5, -8.5), (-30.0, -33.5), (14.5, -44.6), (20.5, -22.0), (17.0, -14.0), (5.0, -3.0), (-7.0, -0.2), (-20.0, -3.0)], -0.6, 0.03)
S.prism("paint", corners(Polygon(POOL).buffer(0.35)), -0.1, 0.07)
S.prism("paint-water", POOL, -0.1, 0.09)
way = np.array((37.8, -9.6)) / math.hypot(37.8, 9.6)
for k in range(1, 5):
    p = np.array((-26.2, -28.4)) + np.array((way[1], -way[0])) * -2.4 * k + way * 0.6
    S.beam("paint-sign" if k % 2 else "paint", (*p, 0.12), (*(p + way * 37.2), 0.12), 0.06)
S.block("paint", -5.6, -16.6, -2.2, -15.6, -0.1, 1.15)
S.block("paint-water", -5.2, -16.66, -2.6, -16.6, 0.3, 0.85)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
