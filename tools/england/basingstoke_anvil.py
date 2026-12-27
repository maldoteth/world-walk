"""The Anvil in Basingstoke: a concert hall with a folded metal roof, a pointed metal prow that floats above Churchill Way on slanted legs, stepped walls of yellow brick and a glass foyer under a deep canopy.
Every corner and height of the roofs is measured in the national laser scan. The prow's stairs, the legs, the brick steps, the foyer and the colors follow openly licensed photographs on Wikimedia Commons.

u runs east, v runs north. Heights are above the road on the south side. The square on the north side lies three meters higher.
"""
import math, sys
import numpy as np
import shapely
from gothic import Stone

S = Stone()
COLORS = {"brick": "#cdb27e", "metal": "#b2b8bd", "lead": "#8f969c", "dark metal": "#50565b", "red paint": "#ae2530", "paint": "#dcdedd", "glass": "#33434a", "concrete": "#b9b3a6", "wood": "#d8d4c8"}
FOOT = -2.5


def face(kind, *p):
    for i in range(1, len(p) - 1):
        S.tri(kind, p[0], p[i], p[i + 1])


def both(kind, *p):
    face(kind, *p), face(kind, *p[::-1])


def shift(a, b, out):
    """The same wall, moved out by a few centimeters."""
    d = np.array([b[0] - a[0], b[1] - a[1]]) / math.dist(a[:2], b[:2])
    n = np.array([d[1], -d[0]]) * out
    return (a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1])


def clad(a, b, low, za, zb, ribs=1.25, rows=0.0):
    """A metal wall from a to b that ends in a sloping edge, with upright seams, or with rows of panels."""
    lows = low if isinstance(low, tuple) else (low, low)
    face("metal", (*a, lows[0]), (*b, lows[1]), (*b, zb), (*a, za))
    long = math.dist(a, b)
    p, q = shift(a, b, 0.03)
    at = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for k in range(1, int(long / ribs)):
        t = k * ribs / long
        S.beam("lead", (*at(t), lows[0] + (lows[1] - lows[0]) * t), (*at(t), za + (zb - za) * t), 0.03, 0.04)
    z = min(lows)
    while rows and (z := z + rows) < max(za, zb):
        # A row stops where the wall does.
        t0 = 0.0 if z <= za else (za - z) / (za - zb)
        t1 = 1.0 if z <= zb else (za - z) / (za - zb)
        if t1 - t0 > 0.02:
            S.beam("lead", (*at(t0), z), (*at(t1), z), 0.02, 0.025)
    S.beam("lead", (*p, za + 0.03), (*q, zb + 0.03), 0.1, 0.09)


def brick(plan, low, high, cap=True):
    S.prism("brick", plan, low, high, top=False)
    S.prism("concrete", list(shapely.Polygon(plan).buffer(0.07, join_style=2).exterior.coords)[:-1], high, high + 0.14, bottom=True)


def strip(a, b, x0, x1, z0, z1, kind="glass", out=0.03, bars=0):
    """A long window in a wall from a to b."""
    p, q = shift(a, b, out)
    long = math.dist(a, b)
    at = lambda x: (p[0] + (q[0] - p[0]) * x / long, p[1] + (q[1] - p[1]) * x / long)
    face(kind, (*at(x0), z0), (*at(x1), z0), (*at(x1), z1), (*at(x0), z1))
    for z in (z0, z1):
        S.beam("dark metal", (*at(x0 - 0.05), z), (*at(x1 + 0.05), z), 0.05, 0.06)
    for k in range(bars + 1 if bars else 0):
        x = x0 + (x1 - x0) * k / bars
        S.beam("dark metal", (*at(x), z0), (*at(x), z1), 0.05, 0.06)


# The auditorium: three folds of roof over a wall that follows their edge.
A, B, C = (-12.7, 25.8, 21.0), (-4.8, 0.6, 20.8), (23.9, 24.5, 17.4)
south = [B, (5.0, 0.2, 18.0), (13.0, 0.8, 15.0), (16.5, 3.8, 14.5), (23.6, 10.2, 13.6), (23.9, 16.0, 15.2), C]
north = [C, (23.2, 29.2, 16.2), (14.2, 36.6, 13.9), (-3.2, 36.6, 14.6), A]
face("lead", *south), face("lead", *north), face("lead", B, C, A)
for ring, fold in ((south, B), (north, A)):
    for a, b in zip(ring, ring[1:]):
        clad(a[:2], b[:2], 8.4, a[2], b[2])
# The raised seams of the roof, straight down each fold.
def seams(ring, down, step=0.9):
    for i in range(1, len(ring) - 1):
        tri = np.array([ring[0], ring[i], ring[i + 1]], float)
        m = np.linalg.solve(np.c_[tri[:, :2], np.ones(3)], tri[:, 2])
        flat, side = shapely.Polygon(tri[:, :2]), np.array([-down[1], down[0]])
        reach = [q @ side for q in tri[:, :2]]
        for k in range(math.ceil(min(reach) / step), math.floor(max(reach) / step) + 1):
            q = side * k * step
            cut = flat.intersection(shapely.LineString([q - np.array(down) * 90, q + np.array(down) * 90]))
            if cut.geom_type == "LineString" and cut.length > 0.3:
                ends = [(x, y, m[0] * x + m[1] * y + m[2] + 0.04) for x, y in cut.coords]
                S.beam("metal", *ends, 0.03, 0.04)
seams(north, (0.0, 1.0)), seams((B, C, A), (0.96, 0.28)), seams(south, (0.64, -0.7683748))
# Yellow brick under the metal, all the way round.
base = [(p[0], p[1]) for p in south[:-1]] + [(p[0], p[1]) for p in north]
S.prism("brick", list(shapely.Polygon(base).buffer(0.12, join_style=2).exterior.coords)[:-1], FOOT, 8.5, cap="concrete")
# The tall block over the stage, a little higher toward the hall.
stage = [(-16.5, 0.0), (-4.6, 0.6), (-12.6, 26.0), (-22.5, 16.8)]
z = [24.0, 25.2, 25.2, 24.0]
face("lead", *((*p, q) for p, q in zip(stage, z)))
for i in range(4):
    j = (i + 1) % 4
    clad(stage[i], stage[j], 8.0 if i != 1 else 14.0, z[i], z[j])
S.prism("brick", stage, FOOT, 8.0, top=False)
# The lower link between the stage and the prow.
link = [(-23.4, 1.4), (-16.6, 0.9), (-22.4, 16.7), (-27.2, 12.8)]
S.prism("lead", link, 21.0, 21.2, bottom=False)
clad(link[0], link[1], 7.6, 21.2, 21.2, rows=1.6), clad(link[2], link[3], 7.6, 21.2, 21.2, rows=1.6)
S.prism("brick", [(-26.0, 3.0), (-16.6, 0.9), (-22.4, 16.7), (-28.5, 11.0)], FOOT, 7.7)

# The prow. Its corner is cut away below, and stairs show in the gap.
T, Q, R = (-38.0, 1.5), (-23.4, 0.9), (-26.6, 13.8)
BOTTOM, CUT = 7.4, 22.2
along = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
s0, n0 = along(T, Q, 0.5), along(T, R, 0.34)
def panelled(points, a, b):
    """The clad side of the prow. `points` are (share of the way from a to b, height), counterclockwise from outside."""
    face("metal", *((*along(a, b, t), h) for t, h in points))
    shape, long = shapely.Polygon([(t * math.dist(a, b), h) for t, h in points]), math.dist(a, b)
    p, q = shift(a, b, 0.03)
    lines = [((0, h), (long, h)) for h in np.arange(BOTTOM + 1.25, 28, 1.25)] + [((x, 0), (x, 30)) for x in np.arange(2.45, long, 2.45)]
    for line in lines:
        cut = shape.intersection(shapely.LineString(line))
        if cut.geom_type == "LineString" and not cut.is_empty:
            (x0, h0), (x1, h1) = cut.coords
            S.beam("lead", (*along(p, q, x0 / long), h0), (*along(p, q, x1 / long), h1), 0.02, 0.025)
panelled([(0.5, BOTTOM), (1, BOTTOM), (1, 24.4), (0.55, 25.6), (0.18, 27.0), (0, 27.6), (0, CUT)], T, Q)
panelled([(0, BOTTOM), (0.66, BOTTOM), (1, CUT), (1, 27.6), (0.86, 26.6), (0.7, 25.0), (0, 24.4)], R, T)
face("metal", (*Q, BOTTOM), (*R, BOTTOM), (*R, 24.2), (*Q, 24.2))
S.prism("lead", [T, Q, R], 24.0, 24.2, bottom=False)
# The backs of the screens that rise above the roof.
face("lead", *((*along(T, Q, t), h) for t, h in ((0, 24.2), (0, 27.6), (0.18, 27.0), (0.55, 25.6), (1, 24.4), (1, 24.2))))
face("lead", *((*along(T, R, t), h) for t, h in ((0, 24.2), (1, 24.2), (1, 24.4), (0.3, 25.0), (0.14, 26.6), (0, 27.6))))
face("dark metal", (*s0, BOTTOM), (*n0, BOTTOM), (*R, BOTTOM), (*Q, BOTTOM))
# The gap: a dark wall set back behind it, landings and flights of stairs, and frames on both edges.
tip = (*T, CUT)
deep = [(p[0] * 0.55 + -27.5 * 0.45, p[1] * 0.55 + 5.5 * 0.45) for p in (s0, n0)]
both("dark metal", (*s0, BOTTOM), (*deep[0], BOTTOM), (*deep[0], CUT), tip)
both("dark metal", (*n0, BOTTOM), tip, (*deep[1], CUT), (*deep[1], BOTTOM))
both("dark metal", (*deep[0], BOTTOM), (*deep[1], BOTTOM), (*deep[1], CUT), (*deep[0], CUT))
for p in (s0, n0):
    S.beam("lead", (*p, BOTTOM), tip, 0.22, 0.12)
edge = lambda p, h: along(p, T, (h - BOTTOM) / (CUT - BOTTOM))
face("lead", (*n0, BOTTOM), (*s0, BOTTOM), (*edge(s0, 9.9), 9.9), (*edge(n0, 9.9), 9.9))
turn = 0
for h in np.arange(9.9, 20.0, 1.7):
    a, b = edge(s0, h), edge(n0, h)
    c, d = along(a, deep[0], 0.55), along(b, deep[1], 0.55)
    face("paint", (*b, h), (*a, h), (*c, h), (*d, h)), face("lead", (*a, h - 0.12), (*b, h - 0.12), (*d, h - 0.12), (*c, h - 0.12))
    for up in (0.0, 0.55, 1.05):
        S.beam("paint", (*a, h + up), (*b, h + up), 0.04 if up else 0.09, 0.04)
    if h < 18:
        p, q = (c, d) if turn % 2 else (d, c)
        S.beam("paint", (*p, h), (*along(q, edge(s0 if turn % 2 else n0, h + 1.7), 0.35), h + 1.6), 0.5, 0.09)
    turn += 1
# Slanted legs under it.
for foot, heads in (((-34.6, 3.4), ((-36.6, 2.4), (-32.4, 5.4))), ((-26.4, 1.8), ((-30.4, 1.9), (-25.6, 1.9))), ((-28.6, 9.6), ((-31.2, 7.6), (-27.6, 11.4)))):
    for head in heads:
        S.beam("paint", (*foot, -0.6), (*head, BOTTOM + 0.3), 0.3, 0.3)
    S.block("brick", foot[0] - 1.0, foot[1] - 1.0, foot[0] + 1.0, foot[1] + 1.0, FOOT, 0.9, cap="concrete")
# The steel flues behind it, and the machines and rail on its roof.
for k in range(3):
    p = along(R, T, 0.28 + 0.045 * k)
    q = shift(R, T, 0.45)
    at = (p[0] + q[0][0] - R[0], p[1] + q[0][1] - R[1])
    S.turned([(0.21, 0.5), (0.21, 21.5), (0.0, 21.5)], "metal", 12, at)
S.block("metal", -30.4, 3.0, -26.6, 6.8, 24.2, 26.2)
rail = [(-25.0, 1.6), (-31.8, 1.9)]
for h in (24.9, 25.4):
    S.beam("lead", (*rail[0], h), (*rail[1], h), 0.03, 0.03)

# The brick steps along the road.
steps = [([(-23.4, 1.0), (-20.4, -3.1), (-14.5, -2.9), (-14.2, 1.0)], 15.2), ([(-14.5, 1.0), (-14.5, -1.9), (-6.6, -1.7), (-6.6, 1.0)], 14.2),
         ([(-6.9, 1.0), (-6.9, -1.1), (-0.5, -1.0), (-0.5, 1.0)], 12.3), ([(-0.8, 1.0), (-0.8, -0.6), (5.2, -0.5), (5.2, 1.0)], 10.8)]
for plan, top in steps:
    brick(plan, FOOT, top)
strip((-20.4, -3.1), (-14.5, -2.9), 0.6, 2.2, 3.4, 4.3)
strip((-14.5, -1.9), (-6.6, -1.7), 0.9, 6.6, 3.4, 4.3, bars=4)
strip((-6.9, -1.1), (-0.5, -1.0), 1.4, 3.2, 3.4, 4.3)
strip((-0.8, -0.6), (5.2, -0.5), 1.2, 2.3, -0.8, 1.6, "dark metal")
# The lower block at the back, with its flat roof.
brick([(-37.4, 14.0), (-24.6, 14.0), (-12.0, 27.0), (-12.0, 36.4), (-37.4, 36.4)], FOOT, 11.0)
S.prism("lead", [(-36.9, 14.5), (-24.9, 14.5), (-12.5, 27.3), (-12.5, 35.9), (-36.9, 35.9)], 10.6, 10.8)
for u, v, w, d, h in ((-29, 25, 3.2, 2.2, 1.0), (-24, 25, 2.2, 2.2, 0.9)):
    S.block("metal", u - w / 2, v - d / 2, u + w / 2, v + d / 2, 10.8, 10.8 + h)
strip((-37.4, 36.4), (-37.4, 14.0), 3, 19, 7.6, 8.6, bars=8)
strip((-12.0, 36.4), (-37.4, 36.4), 3, 22, 7.6, 8.6, bars=9)

# The foyer: brick below, glass and red panels above, under a wide canopy that thins out to its edge.
W, E, GLASS = 22.6, 50.0, 37.4
S.prism("brick", [(W, 6.2), (GLASS, 6.2), (GLASS, 3.0), (E, 3.0), (E, 33.0), (36.0, 33.0), (23.5, 33.0)], FOOT, 3.2, cap="concrete")
S.prism("brick", [(GLASS, 3.0), (E, 3.0), (E, 5.4), (GLASS, 5.4)], 3.2, 5.6, cap="concrete")
S.prism("red paint", [(GLASS, 5.4), (E - 0.5, 5.4), (E - 0.5, 32.6), (GLASS, 32.6)], 3.2, 10.2)
a, b = (W, 7.2), (GLASS, 7.2)
S.prism("glass", [a, b, (GLASS, 32.0), (W, 32.0)], 3.2, 10.0)
for k in range(9):
    u = a[0] + (b[0] - a[0]) * k / 8
    S.beam("dark metal", (u, 7.12, 3.2), (u, 7.12, 10.0), 0.08, 0.12)
for h in (3.3, 5.0, 6.7, 8.4, 9.9):
    S.beam("dark metal", (a[0], 7.12, h), (b[0], 7.12, h), 0.07, 0.07)
# Red panels and their joints.
for u in np.arange(GLASS + 2.05, E - 0.6, 2.05):
    S.beam("dark metal", (u, 5.38, 5.7), (u, 5.38, 10.1), 0.02, 0.02)
for h in (7.2, 8.7):
    S.beam("dark metal", (GLASS, 5.38, h), (E - 0.5, 5.38, h), 0.02, 0.02)
    S.beam("dark metal", (E - 0.48, 5.4, h), (E - 0.48, 32.6, h), 0.02, 0.02)
# The four round windows in the end wall.
for v in (10.5, 15.5, 20.5, 25.5):
    ring = [(math.cos(2 * math.pi * k / 28), math.sin(2 * math.pi * k / 28)) for k in range(28)]
    at = lambda r, k, out: (E - 0.5 + out, v + r * ring[k % 28][0], 7.6 + r * ring[k % 28][1])
    for k in range(28):
        S.tri("glass", at(1.05, k, 0.03), at(1.05, k + 1, 0.03), (E - 0.47, v, 7.6))
        S.quad("metal", at(1.25, k, 0.08), at(1.25, k + 1, 0.08), at(1.0, k + 1, 0.08), at(1.0, k, 0.08))
    S.beam("metal", (E - 0.42, v - 1.05, 7.6), (E - 0.42, v + 1.05, 7.6), 0.05, 0.05), S.beam("metal", (E - 0.42, v, 6.55), (E - 0.42, v, 8.65), 0.05, 0.05)
# The canopy.
outer = [(20.4, 3.6), (E + 1.6, 1.2), (E + 2.0, 33.4), (35.6, 33.4), (23.4, 33.4), (23.8, 9.4)]
inner = [(24.4, 9.0), (E - 0.8, 6.6), (E - 0.8, 31.8), (35.6, 32.2), (24.4, 32.2), (24.4, 12.0)]
face("lead", *((*p, 11.35) for p in outer))
for i in range(6):
    j = (i + 1) % 6
    face("paint", (*outer[i], 11.05), (*outer[j], 11.05), (*outer[j], 11.38), (*outer[i], 11.38))
    face("paint", (*inner[i], 9.9), (*inner[j], 9.9), (*outer[j], 11.05), (*outer[i], 11.05))
# The terrace over the pavement.
S.prism("paint", [(GLASS - 15.2, 5.0), (GLASS, 2.0), (GLASS, 7.2), (GLASS - 13.4, 7.2)], 2.75, 3.25, bottom=True)
a, b = (GLASS - 15.1, 5.05), (GLASS - 0.1, 2.08)
for h in (3.7, 4.3):
    S.beam("dark metal", (*a, h), (*b, h), 0.035, 0.035)
for k in range(13):
    p = along(a, b, k / 12)
    S.beam("dark metal", (*p, 3.2), (*p, 4.32), 0.03, 0.03)
both("glass", (*a, 3.3), (*b, 3.3), (*b, 4.2), (*a, 4.2))
# The rooms and the entrance on the north side, beside the round red tower.
brick([(20.0, 30.0), (36.4, 30.0), (36.4, 36.0), (33.0, 39.6), (26.0, 40.6), (17.6, 36.0)], FOOT, 9.0)
strip((36.4, 36.0), (33.0, 39.6), 1.2, 3.6, 3.2, 7.4, bars=2)
hub = (42.2, 34.0)
S.turned([(4.72, FOOT), (4.72, 5.3), (4.6, 5.3)], "brick", 48, hub)
S.turned([(4.62, 5.3), (4.62, 11.9), (0.0, 12.0)], "red paint", 48, hub)
S.turned([(4.7, 11.8), (4.7, 12.05), (4.4, 12.05)], "metal", 48, hub)
for h in (7.0, 8.7, 10.4):
    S.turned([(4.635, h - 0.02), (4.635, h + 0.02)], "dark metal", 48, hub)
strip((50.0, 33.0), (47.0, 33.0), 0.2, 2.8, 3.1, 9.6, bars=3, out=0.06)
S.turned([(0.2, 2.0), (0.2, 10.6)], "metal", 14, (E + 0.6, 32.2))
print(S.write(sys.argv[1], 0, COLORS), "triangles")
