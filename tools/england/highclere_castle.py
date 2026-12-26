"""Highclere Castle, which Charles Barry dressed in golden stone in the 1840s, and which television knows as Downton Abbey: three rows of tall windows, a tower on each corner and a great tower over the middle, with pinnacles everywhere.
Its plan and all heights come from the national laser scan. The rows of windows, the strings between the floors, the niches, the porch and the pinnacles are measured from openly licensed photos of the north front on Wikimedia Commons. The west side, toward the kitchen court, is red brick, as seen from Beacon Hill.

u runs along the entrance front to the east and v to the north, from the middle of the great tower. Heights are above the gravel.
"""
import math, sys
from gothic import Stone

TURN = -2.5
S = Stone()
COLORS = {"stone": "#b3915f", "ashlar": "#a5865a", "stone dark": "#8a7252", "brick": "#a2583f", "lead": "#85878a", "glass": "#363d42", "wood": "#4a3526", "paint": "#d9d2c0", "metal": "#6b6c6c", "paint red": "#a33a35", "paint blue": "#34466b"}
ROOF, TOP, FOOT = 13.75, 14.85, -1.2
STRINGS = ((0.75, 0.3, 0.14), (5.3, 0.34, 0.26), (9.55, 0.32, 0.24), (13.5, 0.5, 0.42))
FLOORS = ((1.0, 2.85), (6.1, 2.4), (10.35, 2.35))


def cross(at, sill, tall, wide=1.4, kind="stone"):
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", stone="ashlar", lights=2, rows=2, bar=0.075, hood=False)


def niche(at, sill, wide, spring):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="round", stone="ashlar", glass="stone dark", lights=1, hood=False)


def along(a, b):
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    return long, lambda x, out=0.0: (a[0] + d[0] * x + d[1] * out, a[1] + d[1] * x - d[0] * out)


def plate(kind, at, x0, x1, out, low, high):
    """A flat piece that stands a little out of a wall."""
    S.prism(kind, [at(x0, out), at(x1, out), at(x1, -0.05), at(x0, -0.05)], low, high, bottom=True)


def crown(a, b, z, tall=1.05, step=3.15, spikes=True):
    """A pierced balustrade with pinnacles."""
    S.parapet(a, b, z, z + tall, 0.34, kind="ashlar", pierced=True)
    long, at = along(a, b)
    n = max(1, round(long / step))
    for k in range(1, n):
        p = at(long * k / n, -0.05)
        S.block("ashlar", p[0] - 0.2, p[1] - 0.2, p[0] + 0.2, p[1] + 0.2, z, z + tall + 0.06)
        if spikes and k % 2:
            # A small scrolled gable between two pinnacles, as on every second bay.
            for s in (-0.55, 0, 0.55):
                q = at(long * k / n + s, -0.05)
                S.cone("ashlar", [(q[0] - 0.14, q[1] - 0.14), (q[0] + 0.14, q[1] - 0.14), (q[0] + 0.14, q[1] + 0.14), (q[0] - 0.14, q[1] + 0.14)], z + tall, (q[0], q[1], z + tall + (1.15 if s == 0 else 0.6)))


def front(a, b, bays, kind="stone", roof=ROOF, top=True, door=None):
    """One side of the house: three rows of windows, with a carved panel under each, and strong strings between the floors."""
    long, at = along(a, b)
    holes = [cross(x, sill, tall, 1.4 if row else 1.45) for x in bays for row, (sill, tall) in enumerate(FLOORS) if not (row == 0 and x == door)]
    if door:
        holes.append(dict(at=door, sill=0.15, wide=1.7, spring=2.9, arch="round", stone="ashlar", door=True, hood=False))
    S.wall(a, b, FOOT, roof, holes, kind=kind, deep=0.32, strings=STRINGS)
    for x in bays:
        for z in (5.55, 9.78):
            plate("ashlar", at, x - 0.75, x + 0.75, 0.07, z, z + 0.32)
        for z, tall in FLOORS:
            plate("ashlar", at, x - 0.95, x + 0.95, 0.16, z + tall + 0.16, z + tall + 0.34)
    if top:
        crown(a, b, roof)


def tower(u, v, half, roof=19.3, tip=22.4):
    """One of the four corner towers, with pilasters on its corners and a window on each floor and side."""
    c = [(u - half, v - half), (u + half, v - half), (u + half, v + half), (u - half, v + half)]
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        long, at = along(a, b)
        S.wall(a, b, FOOT, roof, [cross(half, z, t, 1.0) for z, t in (*FLOORS, (15.6, 2.3))], kind="stone", deep=0.3, strings=(*STRINGS, (15.0, 0.22, 0.14), (roof - 0.3, 0.6, 0.5)))
        for x in (0.42, long - 0.42):
            plate("ashlar", at, x - 0.42, x + 0.42, 0.14, FOOT, roof - 0.5)
            for z in (3.0, 7.4, 11.6, 16.6):
                plate("stone", at, x - 0.24, x + 0.24, 0.24, z - 0.45, z + 0.45)
        for z in (5.6, 9.85, 14.1):
            plate("ashlar", at, half - 0.6, half + 0.6, 0.08, z, z + 0.35)
        crown(at(0, 0.2), at(long, 0.2), roof, 1.1, step=1.25, spikes=False)
        p = at(half, 0.1)
        S.pinnacle(p[0], p[1], roof + 0.9, roof + 2.4, 0.17)
        for x in (half - 0.9, half + 0.9):
            p = at(x, 0.1)
            S.pinnacle(p[0], p[1], roof + 0.9, roof + 1.9, 0.12)
        S.pinnacle(a[0], a[1], roof, tip, 0.33)
    S.block("lead", u - half, v - half, u + half, v + half, roof - 0.2, roof)


def turret(u, v, half, roof=16.9):
    """The slimmer towers of the garden front, with a niche on every floor."""
    c = [(u - half, v - half), (u + half, v - half), (u + half, v + half), (u - half, v + half)]
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        long, at = along(a, b)
        S.wall(a, b, FOOT, roof, [niche(half, 1.0, 1.1, 2.3), niche(half, 6.1, 1.0, 1.8), niche(half, 10.35, 1.0, 1.7)], kind="stone", deep=0.35, strings=(*STRINGS, (roof - 0.2, 0.4, 0.32)))
        for x in (0.25, long - 0.25):
            plate("ashlar", at, x - 0.25, x + 0.25, 0.1, FOOT, roof - 0.3)
        S.parapet(at(0, 0.12), at(long, 0.12), roof, roof + 0.85, 0.3, kind="ashlar", pierced=True)
        S.pinnacle(a[0], a[1], roof, roof + 2.4, 0.24)
        p = at(half, 0.05)
        S.pinnacle(p[0], p[1], roof + 0.7, roof + 1.8, 0.13)
    S.block("lead", u - half, v - half, u + half, v + half, roof - 0.2, roof)


# The walls, from the southwest corner around. The garden front to the east stands back between its slim towers.
W, E, IN, N, D = -19.4, 23.0, 21.6, 15.3, -17.8
evenly = lambda a, b, n, skip=0.0: [skip + (math.dist(a, b) - 2 * skip) * (k + 0.5) / n for k in range(n)]
a, b = (W, D), (E, D)
front(a, b, evenly(a, b, 11, 3.6))
a, b = (IN, -7.8), (IN, 6.2)
front(a, b, evenly(a, b, 4, 0.8))
for a, b in (((E, D), (E, -7.8)), ((E, 6.2), (E, N))):
    front(a, b, [4.7 if a[1] < 0 else 3.6])
for a, b in (((E, -7.8), (IN, -7.8)), ((IN, 6.2), (E, 6.2))):
    S.wall(a, b, FOOT, ROOF, kind="stone", strings=STRINGS)
a, b = (E, N), (-8.0, N)
middle = math.dist(a, b) / 2 - 0.35
front(a, b, [middle + x for x in (-12.4, -9.3, -6.0, -2.8, 0, 2.8, 6.0, 9.3, 12.4)], door=middle)
long, at = along(a, b)
# The porch, with the coat of arms over it.
door = at(middle)
for s in (-1, 1):
    plate("ashlar", at, middle + s * 1.55 - 0.5, middle + s * 1.55 + 0.5, 1.1, FOOT, 4.7)
    p = at(middle + s * 1.9, 0.75)
    S.pinnacle(p[0], p[1], 5.6, 8.3, 0.24)
    q = at(middle + s * 2.6, 1.5)
    S.turned([(0.09, 0), (0.05, 3.0)], "metal", 8, q)
    S.turned([(0.05, 3.0), (0.22, 3.2), (0.22, 3.4), (0, 3.6)], "paint", 10, q)
plate("ashlar", at, middle - 2.2, middle + 2.2, 1.3, 4.6, 5.65)
plate("stone", at, middle - 1.05, middle + 1.05, 0.9, 3.9, 4.6)
plate("ashlar", at, middle - 1.5, middle + 1.5, 0.45, 5.65, 6.1)
S.beam("ashlar", (*at(middle - 1.4, 0.5), 5.9), (*at(middle, 0.5), 8.1), 0.18, 0.2)
S.beam("ashlar", (*at(middle + 1.4, 0.5), 5.9), (*at(middle, 0.5), 8.1), 0.18, 0.2)
plate("ashlar", at, middle - 0.6, middle + 0.6, 0.5, 5.9, 7.3)
# The sides toward the kitchen court are brick.
for a, b, bays in (((-8.0, N), (-8.0, 4.6), [7.6]), ((-8.0, 4.6), (-4.75, 4.6), []), ((-4.75, 4.6), (-4.75, -5.0), []), ((-4.75, -5.0), (W, -5.0), [2.4, 5.6, 8.8, 12.0]), ((W, -5.0), (W, D), [2.2, 5.4])):
    front(a, b, bays, kind="brick", top=False)
    S.parapet(a, b, ROOF, ROOF + 0.9, 0.35, kind="brick")
OUTLINE = [(W, D), (E, D), (E, -7.8), (IN, -7.8), (IN, 6.2), (E, 6.2), (E, N), (-8.0, N), (-8.0, 4.6), (-4.75, 4.6), (-4.75, -5.0), (W, -5.0)]
S.prism("lead", OUTLINE, ROOF - 0.2, ROOF)
for u0, v0, u1, v1, z in ((-17, -13.5, -4, -8.2, 14.3), (8, -12.0, 19, -8.6, 14.4), (13.6, -7, 17.8, 5.4, 14.5), (-4, 8, 2.6, 12.4, 14.3), (13.6, 8, 19.4, 12.4, 14.4)):
    S.prism("lead", [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], ROOF, z)

# The attics in the middle of the north and south fronts.
for u0, u1, v0, v1 in ((3.15, 11.5, 6.8, 15.0), (-2.6, 6.6, -17.5, -6.6)):
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        long, at = along(a, b)
        S.wall(a, b, ROOF - 0.1, 16.75, [cross(long / 2 + x, 14.95, 1.25, 1.35) for x in ((-2.8, 0, 2.8) if long > 8 else (-1.8, 1.8))], kind="stone", deep=0.25, strings=((16.5, 0.45, 0.36),))
        crown(at(0, 0.1), at(long, 0.1), 16.75, 0.9, step=1.6)
        S.pinnacle(a[0], a[1], 16.7, 19.3, 0.26)
    S.block("lead", u0, v0, u1, v1, 16.6, 16.75)

for u, v in ((24.0, 14.2), (23.9, -16.9), (-17.6, -16.9), (-9.0, 14.1)):
    tower(u, v, 2.45)
turret(22.2, 7.4, 1.25)
turret(22.2, -9.0, 1.25)

# The great tower: pilasters, tall windows and blind arches in two high stages, and a turret with four pinnacles on each corner.
M, H, HIGH = (-0.25, -0.25), 4.55, 28.6
c = [(M[0] - H, M[1] - H), (M[0] + H, M[1] - H), (M[0] + H, M[1] + H), (M[0] - H, M[1] + H)]
for k in range(4):
    a, b = c[k], c[(k + 1) % 4]
    long, at = along(a, b)
    holes = []
    for z in (17.7, 23.7):
        holes += [niche(H, z, 1.35, 2.7), *(cross(H + s * 2.0, z + 0.2, 3.0, 0.85) for s in (-1, 1))]
    S.wall(a, b, 8.0, HIGH, holes, kind="stone", deep=0.35, strings=((14.9, 0.4, 0.3), (16.9, 0.34, 0.24), (22.4, 0.5, 0.36), (23.2, 0.24, 0.18), (28.2, 0.6, 0.5)))
    for x in (0.5, H - 1.15, H + 1.15, long - 0.5):
        w = 0.5 if x in (0.5, long - 0.5) else 0.2
        plate("ashlar", at, x - w, x + w, 0.18, 15.1, HIGH - 0.6)
        for z in (18.4, 20.6, 24.6, 26.6):
            plate("stone", at, x - w * 0.6, x + w * 0.6, 0.28, z - 0.55, z + 0.55)
    crown(at(1.0, 0.15), at(long - 1.0, 0.15), HIGH, 1.15, step=1.3, spikes=False)
    for x, tip in ((H - 1.5, 31.6), (H, 32.2), (H + 1.5, 31.6)):
        p = at(x, 0.1)
        S.pinnacle(p[0], p[1], HIGH + 0.9, tip, 0.18)
    # The corner turret.
    x, y = a[0] + (1 if k in (0, 3) else -1) * 0.85, a[1] + (1 if k < 2 else -1) * 0.85
    q = [(x - 1.05, y - 1.05), (x + 1.05, y - 1.05), (x + 1.05, y + 1.05), (x - 1.05, y + 1.05)]
    for j in range(4):
        S.wall(q[j], q[(j + 1) % 4], HIGH - 1, 31.8, [niche(1.05, 29.4, 0.6, 1.2)], kind="stone", deep=0.2, strings=((31.55, 0.4, 0.3),))
        S.pinnacle(q[j][0], q[j][1], 31.7, 34.7, 0.23)
    S.prism("lead", q, 31.5, 31.8)
S.block("lead", c[0][0], c[0][1], c[2][0], c[2][1], HIGH - 0.2, HIGH)
pole = (M[0] + H - 0.85, M[1] + H - 0.85)
S.turned([(0.08, 31.8), (0.05, 40.5), (0.12, 40.55), (0, 40.75)], "paint", 8, pole)
for kind, x0, x1 in (("paint blue", 0.05, 1.3), ("paint red", 1.3, 2.4)):
    S.quad(kind, (pole[0] + x0, pole[1], 38.7), (pole[0] + x1, pole[1] - 0.25 * x1, 38.6), (pole[0] + x1, pole[1] - 0.25 * x1, 40.1), (pole[0] + x0, pole[1], 40.3))
    S.quad(kind, (pole[0] + x0, pole[1], 40.3), (pole[0] + x1, pole[1] - 0.25 * x1, 40.1), (pole[0] + x1, pole[1] - 0.25 * x1, 38.6), (pole[0] + x0, pole[1], 38.7))

# Chimney stacks behind the balustrades.
for u, v, long, high in ((-2.0, -10.5, 1.6, 2.6), (3.6, -12.2, 2.4, 2.6), (-8.0, -11.6, 2.2, 2.3), (14.0, -1.0, 2.0, 2.8), (11.0, 11.0, 2.4, 2.9), (17.6, 6.5, 1.8, 2.2), (-5.4, 13.4, 2.0, 2.6), (13.6, -13.2, 1.8, 2.0)):
    z = 16.7 if -2.6 < u < 6.6 and v < -6.6 else ROOF
    S.block("ashlar", u - 0.45, v - long / 2, u + 0.45, v + long / 2, z, z + high - 0.35)
    S.block("ashlar", u - 0.55, v - long / 2 - 0.1, u + 0.55, v + long / 2 + 0.1, z + high - 0.35, z + high - 0.1, bottom=True)
    for k in range(3):
        S.turned([(0.16, z + high - 0.1), (0.13, z + high + 0.6), (0, z + high + 0.6)], "stone", 8, (u, v + (k - 1) * long / 3.2))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
