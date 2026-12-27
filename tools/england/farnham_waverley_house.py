"""Waverley Abbey House near Farnham: a yellow-brown brick mansion with white dressings, a tall middle with a curved double stair, and a wing at each side that ends in an eight-sided front.
The plan, the roofs, the stairs and the chimneys are measured in the national laser scan. Windows, pilasters and the loggia follow openly licensed photographs on Wikimedia Commons.

u runs along the front toward the northeast, v runs through the house to the back. Heights are above the lawn.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = 24
S = Stone()
COLORS = {"brick": "#ae9166", "brick patch": "#9a7f58", "paint": "#ebe7dc", "stone": "#c9c3b4", "ashlar": "#a7a294", "slate": "#5d6065", "lead": "#8b9094", "glass": "#39434c", "copper": "#5f9a86", "pot": "#b79b72", "wood": "#d9d5ca"}
FOOT, FLOOR, WING, MAIN, TOWER = -1.2, 2.8, 8.65, 10.6, 12.05
ring = [(-22.7, -8.9), (-17.9, -11.7), (-12.9, -11.7), (-8.7, -9.3)]
mirror = lambda p: [(-u, v) for u, v in p][::-1]
sash = lambda at, sill, wide=1.15, tall=2.6, bars=4, **k: dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=3, bar=0.06, sash=bars, stone="paint", hood=False, **k)


def face(a, b, high, holes, bands=(), low=FOOT):
    """A brick wall with its windows and white bands. Returns how to put more on it."""
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    put = lambda x, o: tuple(a + d * x + n * o)
    slab = lambda x0, x1, z0, z1, o, k="paint": S.prism(k, [put(x0, -0.04), put(x1, -0.04), put(x1, o), put(x0, o)], z0, z1, bottom=True)
    S.wall(a, b, low, high, holes, kind="brick", deep=0.2)
    for z0, z1, o in bands:
        slab(-o * 0.4, long + o * 0.4, z0, z1, o)
    return slab, put, long


def blank(slab, x, sill, wide, tall, ledge=True):
    """A window that was only ever drawn in darker brick."""
    slab(x - wide / 2, x + wide / 2, sill, sill + tall, 0.03, "brick patch")
    if ledge:
        slab(x - wide / 2 - 0.12, x + wide / 2 + 0.12, sill - 0.16, sill, 0.1)


def roundel(put, x, z, r):
    a, b = np.array(put(x - r, 0.09)), np.array(put(x + r, 0.09))
    m = (a + b) / 2
    e = (b - a) / 2
    n = np.array(put(x, 0.0))
    p = [(*(m + e * math.cos(t)), z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]
    for i in range(16):
        q = p[(i + 1) % 16]
        S.tri("paint", (*m, z), p[i], q)
        S.quad("paint", p[i], (*(np.array(p[i][:2]) - m + n), p[i][2]), (*(np.array(q[:2]) - m + n), q[2]), q)


def arched(a, b, high, bands, top=False):
    """The front of a pavilion: a tall arch with a window of three lights under it, and a half-round window below."""
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    m = long / 2
    holes = [dict(at=m, sill=FLOOR - 0.35, wide=2.9, spring=3.35, arch="round", through=True, hood=False),
             dict(at=m, sill=0.15, wide=2.2, spring=0.75, arch="round", lights=5, sash=3, bar=0.06, stone="paint", hood=False)]
    if top:
        holes += [sash(m, 7.95, 1.9, 1.5, 3)]
    slab, put, _ = face(a, b, high, holes, bands)
    # The wall behind the arch, with a round-headed window between two narrow ones.
    p, q = a + d * (m - 1.6) - n * 0.42, a + d * (m + 1.6) - n * 0.42
    S.wall(p, q, FLOOR - 0.4, 7.4, [dict(at=1.6, sill=FLOOR + 0.35, wide=0.95, spring=2.2, arch="round", lights=2, sash=4, bar=0.06, stone="paint", hood=False)]
           + [dict(at=1.6 + s * 0.92, sill=FLOOR + 0.35, wide=0.5, spring=1.95, arch="flat", lights=1, sash=4, bar=0.05, stone="paint", hood=False) for s in (-1, 1)], kind="brick", deep=0.15)
    for x in (-1.3, -0.58, 0.58, 1.3):
        slab(m + x - 0.09, m + x + 0.09, FLOOR + 0.25, FLOOR + 2.35, -0.2)
    slab(m - 1.42, m + 1.42, FLOOR - 0.35, FLOOR + 0.25, -0.12), slab(m - 1.42, m - 0.5, FLOOR + 2.3, FLOOR + 2.5, -0.12), slab(m + 0.5, m + 1.42, FLOOR + 2.3, FLOOR + 2.5, -0.12)
    if top:
        for s in (-1, 1):
            slab(m + s * 0.33 - 0.07, m + s * 0.33 + 0.07, 7.95, 9.45, 0.05)
        slab(m - 1.15, m + 1.15, 9.45, 9.65, 0.12), slab(m - 1.15, m + 1.15, 7.75, 7.95, 0.12)
    return slab, put, long


low_bands = [(FOOT, 0.12, 0.06), (2.15, 2.45, 0.08), (3.05, 3.22, 0.06)]
wing_bands = low_bands + [(7.75, 7.98, 0.09), (WING - 0.35, WING, 0.28)]
tower_bands = low_bands + [(7.05, 7.25, 0.09), (7.55, 7.72, 0.16), (TOWER - 0.55, TOWER - 0.4, 0.12), (TOWER - 0.1, TOWER, 0.1)]


def side(slab, put, long, top, flip=False):
    """The slanting face of a pavilion: a sash window, a round panel over it, and a blank niche beside it."""
    x = lambda t: long - t if flip else t
    blank(slab, x(1.0), FLOOR + 0.3, 0.8, 2.3, False)
    slab(min(x(0.65), x(1.35)), max(x(0.65), x(1.35)), 6.0, 6.85, 0.08)
    roundel(put, x(3.1), 6.45, 0.45)


slant = lambda long, flip, more=(): [sash(long - t if flip else t, *w) for t, *w in ((1.0, 0.75, 0.75, 1.15, 3), (3.1, 0.35, 1.2, 1.55, 3), (3.1, FLOOR + 0.45, 1.2, 2.45, 4), *more)]
# The west wing.
long = math.dist(ring[0], ring[1])
side(*face(ring[0], ring[1], WING, slant(long, False), wing_bands), False)
arched(ring[1], ring[2], WING, wing_bands)
face(ring[2], ring[3], WING, [], wing_bands)
B = 9.4
slab, put, long = face((-22.7, B), ring[0], WING, [sash(B - v, 3.05, 1.1, 2.75) for v in (7.2, 4.4, -4.4, -7.2)], [(FOOT, 0.12, 0.06), (2.3, 2.75, 0.07), (WING - 0.35, WING, 0.28)])
for v in (7.2, 4.4, 0, -4.4, -7.2):
    blank(slab, B - v, 7.05, 0.95, 1.05)
face((-8.7, B), (-22.7, B), WING, [sash(x, z, 1.1, t, n) for x in (2.4, 5.4, 8.6, 11.6) for z, t, n in ((0.5, 1.5, 3), (3.1, 2.4, 4), (6.7, 1.1, 2))], [(FOOT, 0.12, 0.06), (WING - 0.35, WING, 0.28)])
# The east wing: one floor taller in front, low behind.
e = mirror(ring)
face(e[0], e[1], TOWER, [], tower_bands)
arched(e[1], e[2], TOWER, tower_bands, True)
long = math.dist(e[2], e[3])
side(*face(e[2], e[3], TOWER, slant(long, True, ((2.8, 7.95, 1.2, 1.45, 3),)), tower_bands), True)
K = -0.9
face(e[3], (22.7, K), TOWER, [sash(x, z, 1.1, t, n) for x in (2.0, 5.6) for z, t, n in ((0.45, 1.5, 3), (3.1, 2.5, 4), (7.95, 1.45, 3))], tower_bands)
face((22.7, K), (8.7, K), TOWER, [sash(x, 9.9, 1.0, 1.2, 2) for x in (3, 7, 11)], [(TOWER - 0.1, TOWER, 0.1)], low=8)
face((22.7, K), (22.7, B), 8.8, [sash(x, z, 1.1, t, n) for x in (1.6, 5.1, 8.6) for z, t, n in ((0.5, 1.5, 3), (3.1, 2.5, 4), (6.8, 1.2, 2))], [(FOOT, 0.12, 0.06), (8.45, 8.8, 0.25)])
face((22.7, B), (8.7, B), 8.8, [sash(x, z, 1.1, t, n) for x in (2.4, 5.4, 8.6, 11.6) for z, t, n in ((0.5, 1.5, 3), (3.1, 2.4, 4), (6.8, 1.2, 2))], [(FOOT, 0.12, 0.06), (8.45, 8.8, 0.25)])
# The middle, with six white pilasters.
F, R = -9.65, 9.7
main_bands = [(FOOT, 0.12, 0.06), (2.1, 2.4, 0.1), (3.0, 3.12, 0.05), (7.2, 7.45, 0.07)]
top_bands = [(9.3, 9.75, 0.2), (9.95, 10.3, 0.24), (10.3, MAIN, 0.6)]
c = 8.7
slab, put, _ = face((-c, F), (c, F), MAIN, [sash(c + s * 5.75, z, w, t, n) for s in (-1, 1) for z, w, t, n in ((0.35, 0.8, 1.6, 3), (3.15, 0.95, 2.3, 4), (7.65, 0.85, 1.25, 3))]
                    + [sash(c, 7.6, 1.25, 1.35, 3), dict(at=c, sill=2.85, wide=1.35, spring=3.5, arch="flat", lights=3, sash=5, bar=0.06, stone="paint", hood=False)]
                    + [dict(at=c + s * 1.3, sill=2.85, wide=0.85, spring=3.5, arch="flat", lights=2, sash=5, bar=0.06, stone="paint", hood=False) for s in (-1, 1)], main_bands + top_bands)
for x in (-7.95, -3.55, -2.35, 2.35, 3.55, 7.95):
    slab(c + x - 0.34, c + x + 0.34, 2.4, 2.75, 0.26), slab(c + x - 0.26, c + x + 0.26, 2.75, 8.75, 0.18), slab(c + x - 0.3, c + x + 0.3, 8.75, 8.85, 0.22), slab(c + x - 0.38, c + x + 0.38, 8.85, 9.3, 0.28)
for x in (-1.85, -0.78, 0.78, 1.85):
    p = put(c + x, 0.16)
    S.turned([(0.17, 2.85), (0.15, 6.0), (0.2, 6.35)], "paint", 10, p)
slab(c - 2.1, c + 2.1, 6.35, 7.1, 0.34)
for s in (-1, 1):
    m = c + s * 5.75
    for t in (-0.62, 0.62):
        slab(m + t - 0.1, m + t + 0.1, 3.05, 5.5, 0.09)
    slab(m - 0.85, m + 0.85, 2.95, 3.12, 0.16), slab(m - 0.8, m + 0.8, 5.5, 5.72, 0.2)
    tip, l, r = (*put(m, 0.2), 6.15), (*put(m - 0.88, 0.2), 5.72), (*put(m + 0.88, 0.2), 5.72)
    S.tri("paint", l, r, tip)
    for p, q in ((r, tip), (tip, l)):
        S.quad("paint", p, (*(np.array(p[:2]) + (0, 0.2)), p[2]), (*(np.array(q[:2]) + (0, 0.2)), q[2]), q)
    for z0, z1, o in ((7.5, 7.65, 0.1), (8.9, 9.05, 0.08)):
        slab(m - 0.6, m + 0.6, z0, z1, o)
slab(c - 0.85, c + 0.85, 7.45, 7.6, 0.1), slab(c - 0.8, c + 0.8, 8.95, 9.12, 0.09)
# A coat of arms on the cornice.
slab(c - 1.1, c + 1.1, MAIN, MAIN + 0.2, 0.5)
for w, z in ((0.95, 0.65), (0.7, 1.0), (0.4, 1.3)):
    slab(c - w, c + w, MAIN + 0.2, MAIN + z, 0.36)
S.turned([(0.18, MAIN + 1.2), (0.24, MAIN + 1.42), (0, MAIN + 1.65)], "paint", 8, put(c, 0.15))
for s in (-1, 1):
    a, b = ((-c, R), (-c, F)) if s < 0 else ((c, F), (c, R))
    face(a, b, MAIN, [], [(9.95, 10.3, 0.2), (10.3, MAIN, 0.5)], low=7.5)
face((c, R), (-c, R), MAIN, [sash(x, z, 1.15, t, n) for x in (2.2, 5.6, 8.7, 11.8, 15.2) for z, t, n in ((0.5, 1.6, 3), (3.1, 2.6, 4), (7.5, 1.3, 3)) if not (x == 8.7 and z == 0.5)]
     + [dict(at=8.7, sill=0.1, wide=1.5, spring=2.2, arch="flat", lights=2, door=True, hood=False)], main_bands + top_bands)


def roof(outer, inner, low, top, kind="slate"):
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        S.quad(kind, (*outer[i], low), (*outer[j], low), (*inner[j], top), (*inner[i], top))
    if len({tuple(p) for p in inner}) > 2:
        S.prism("lead", inner, top - 0.3, top)


box = lambda u0, v0, u1, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
S.quad("lead", *[(*p, MAIN + 0.01) for p in box(-c - 0.4, F - 0.4, c + 0.4, R + 0.4)])
roof(box(-c - 0.25, F - 0.25, c + 0.25, R + 0.25), box(-3.6, -3.8, 3.6, 3.8), MAIN + 0.1, 13.25)
w = 0.2
roof([(-22.7 - w, -9 - w), (-17.9 - w, -11.7 - w), (-12.9 + w, -11.7 - w), (-8.7, -9.3 - w), (-8.7, B + w), (-22.7 - w, B + w)], [(-18.2, -5), (-17.2, -5.6), (-14, -5.6), (-9.6, -5), (-9.6, 5), (-18.2, 5)], WING, 9.75)
roof(box(8.7, K, 22.7 + w, B + w), [(12, 3.4), (19.2, 3.4), (19.2, 5.4), (12, 5.4)], 8.8, 9.85)
# The flat roof of the tower wing lies behind a low wall, with a green dome over its stairs.
flat = [e[0], e[1], e[2], e[3], (22.7, K), (8.7, K)]
S.prism("lead", flat, TOWER - 0.5, TOWER - 0.35)
for i in range(6):
    p, q = np.array(flat[i], float), np.array(flat[(i + 1) % 6], float)
    n = np.array([-(q - p)[1], (q - p)[0]]) / math.dist(p, q) * 0.3
    S.quad("brick", (*(q + n), TOWER - 0.4), (*(p + n), TOWER - 0.4), (*(p + n), TOWER), (*(q + n), TOWER))
    S.quad("paint", (*p, TOWER), (*q, TOWER), (*(q + n), TOWER), (*(p + n), TOWER))
S.turned([(1.75, TOWER - 0.4), (1.75, 12.35), (1.6, 12.6), (1.2, 12.95), (0.6, 13.2), (0, 13.3)], "copper", 20, (16.4, -2.7))
for u, v, x, y, z, low in ((-3.3, -3.5, 0.65, 1.25, 14.75, 12.6), (3.3, -3.5, 0.65, 1.25, 14.75, 12.6), (-3.0, 2.7, 0.65, 1.25, 14.9, 12.6), (3.1, 3.0, 0.65, 1.25, 14.75, 12.6), (9.6, -4.2, 0.5, 1.2, 13.4, 11)):
    S.block("brick", u - x, v - y, u + x, v + y, low, z), S.block("brick patch", u - x - 0.12, v - y - 0.12, u + x + 0.12, v + y + 0.12, z - 0.45, z - 0.2, bottom=True)
    for k in range(3):
        S.turned([(0.2, z), (0.16, z + 0.85), (0.19, z + 0.9), (0, z + 0.9)], "pot", 8, (u, v + (k - 1) * 0.75))


def balusters(path, tall=0.85):
    """A grey stone balustrade along a line of (u, v, height)."""
    for a, b in zip(path, path[1:]):
        long = math.dist(a[:2], b[:2])
        S.beam("ashlar", (a[0], a[1], a[2] + tall), (b[0], b[1], b[2] + tall), 0.13, 0.08), S.beam("ashlar", (a[0], a[1], a[2] + 0.08), (b[0], b[1], b[2] + 0.08), 0.13, 0.07)
        many = max(1, round(long / 0.3))
        for k in range(many):
            t = (k + 0.5) / many
            p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            S.turned([(0.05, p[2] + 0.12), (0.1, p[2] + 0.32), (0.045, p[2] + tall - 0.06)], "ashlar", 5, p[:2])


# The curved stairs: a landing in front of the great window, and a flight that sweeps down each way.
D = -13.3
front = [(-3.4, F), (-3.4, -11.3), (-2.9, -12.6), (-1.6, D), (1.6, D), (2.9, -12.6), (3.4, -11.3), (3.4, F)]
S.prism("paint", front, FOOT, FLOOR - 0.15), S.prism("ashlar", [(u * 1.03, v - (0.1 if v < F else 0)) for u, v in front], FLOOR - 0.15, FLOOR, bottom=True)
for u in (-1.25, 1.25):
    S.block("glass", u - 0.55, D - 0.03, u + 0.55, D + 0.1, 0.05, 2.15)
    for x in (-0.55, 0, 0.55):
        S.block("paint", u + x - 0.05, D - 0.07, u + x + 0.05, D, 0.05, 2.2)
    for z in (0.7, 1.4, 2.12):
        S.block("paint", u - 0.55, D - 0.06, u + 0.55, D, z - 0.04, z + 0.04, bottom=True)
balusters([(-2.75, -12.75, FLOOR), (-1.6, D, FLOOR), (1.6, D, FLOOR), (2.75, -12.75, FLOOR)])
for s in (-1, 1):
    steps = 16
    where = lambda t, r: (s * (3.2 + 3.1 * math.sin(t * math.pi / 2) + r * math.cos(t * math.pi / 2) * 0.0 + r * math.sin(t * math.pi / 2) * 0.95), -11.9 - 3.9 * (1 - math.cos(t * math.pi / 2)) + r * math.cos(t * math.pi / 2) * 0.95)
    outer, inner = [], []
    for k in range(steps):
        t0, t1, z = k / steps, (k + 1) / steps, FLOOR - (k + 1) * FLOOR / (steps + 1)
        S.prism("paint", [where(t0, -0.85), where(t1, -0.85), where(t1, 0.85), where(t0, 0.85)], FOOT, z - 0.16, top=False)
        S.prism("ashlar", [where(t0, -0.9), where(t1, -0.9), where(t1, 0.9), where(t0, 0.9)], z - 0.16, z, bottom=True)
    for r in (-0.85, 0.85):
        balusters([(*where(t, r), FLOOR * (1 - t) + 0.04) for t in np.linspace(0, 1, 7)])
        p = where(1.03, r)
        S.block("ashlar", p[0] - 0.24, p[1] - 0.24, p[0] + 0.24, p[1] + 0.24, FOOT, 1.15), S.block("ashlar", p[0] - 0.3, p[1] - 0.3, p[0] + 0.3, p[1] + 0.3, 1.15, 1.28, bottom=True)
# The loggia on the west side: three open arches over an arcade, with white stairs to both sides.
L, W = 3.1, -25.0
arch = lambda x, sill, wide, spring: dict(at=x, sill=sill, wide=wide, spring=spring, arch="round", through=True, hood=False)
for a, b, xs in (((W, L), (W, -L), (1.15, 3.1, 5.05)), ((W, -L), (-22.7, -L), (1.15,)), ((-22.7, L), (W, L), (1.15,))):
    slab, put, long = face(a, b, 6.4, [], [], low=6.1)
    S.wall(a, b, FOOT, 2.35, [arch(x, FOOT + 0.02, 1.35, 1.2 - FOOT) for x in xs], kind="brick", deep=0.35)
    S.wall(a, b, 2.35, 6.15, [arch(x, 3.25, 1.35, 1.75) for x in xs], kind="paint", deep=0.35)
    for z0, z1, o in ((2.35, 2.75, 0.14), (3.0, 3.2, 0.1), (5.95, 6.15, 0.08), (6.35, 6.5, 0.2), (7.0, 7.12, 0.12)):
        slab(-o * 0.4, long + o * 0.4, z0, z1, o)
    for k in range(int(long / 0.3)):
        x = 0.15 + k * 0.3
        slab(x - 0.06, x + 0.06, 6.5, 7.0, 0.02)
    slab(0, 0.3, 6.5, 7.0, 0.06), slab(long - 0.3, long, 6.5, 7.0, 0.06)
    for x in [0.0] + [p + 0.98 for p in xs[:-1]] + [long]:
        slab(max(x - 0.3, 0), min(x + 0.3, long), FOOT, 2.35, 0.05, "brick")
S.block("stone", W, -L, -22.7, L, 2.45, 2.8, bottom=True), S.block("lead", W, -L, -22.7, L, 6.2, 6.45, bottom=True)
S.wall((-22.66, L), (-22.66, -L), 2.8, 6.2, [sash(x, 2.85, 1.3, 2.7) for x in (1.4, 3.1, 4.8)], kind="paint", deep=0.1)
for s in (-1, 1):
    y = lambda v: s * v
    span = lambda v0, v1: (min(y(v0), y(v1)), max(y(v0), y(v1)))
    # From the loggia down along the wall, and out onto the lawn.
    for k in range(9):
        v0, v1 = span(L + 1.0 + k * 0.3, L + 1.0 + (k + 1) * 0.3)
        S.block("stone", -24.1, v0, -22.7, v1, FOOT, 2.8 - (k + 1) * 0.18)
    S.block("stone", -24.1, *([min(y(L), y(L + 1.0))]), -22.7, max(y(L), y(L + 1.0)), FOOT, 2.8)
    v0, v1 = span(L + 3.7, L + 6.2)
    S.block("stone", -24.6, v0, -22.7, v1, FOOT, 1.18)
    for k in range(6):
        S.block("stone", -24.6 - (k + 1) * 0.32, v0 + 0.2, -24.6 - k * 0.32, v1 - 0.2, FOOT, 1.18 - (k + 1) * 0.17)
    # White walls beside the steps.
    pts = [(L, 3.7), (L + 1.0, 3.7), (L + 3.7, 2.05), (L + 3.95, 2.05)]
    for (p0, z0), (p1, z1) in zip(pts, pts[1:]):
        for x, o in ((-24.1, 1), (-24.32, -1)):
            q = [(x, y(p0), FOOT), (x, y(p1), FOOT), (x, y(p1), z1), (x, y(p0), z0)]
            S.quad("paint", *(q if s * o > 0 else q[::-1]))
        q = [(-24.32, y(p0), z0), (-24.1, y(p0), z0), (-24.1, y(p1), z1), (-24.32, y(p1), z1)]
        S.quad("paint", *(q if s > 0 else q[::-1]))
    S.block("paint", -24.8, *([span(L + 6.2, L + 6.42)[0]]), -22.7, span(L + 6.2, L + 6.42)[1], FOOT, 2.05)
    for v in (L + 3.5, L + 6.31):
        a0, a1 = span(v - 0.11, v + 0.11)
        for k in range(3):
            S.block("paint", -24.7 - (k + 1) * 0.65, a0, -24.7 - k * 0.65, a1, FOOT, 2.05 - (k + 0.5) * 0.36)
        for u in (-24.75, -26.75):
            S.block("paint", u - 0.22, y(v) - 0.22, u + 0.22, y(v) + 0.22, FOOT, 2.3 if u > -25 else 1.25), S.block("paint", u - 0.28, y(v) - 0.28, u + 0.28, y(v) + 0.28, 2.3 if u > -25 else 1.25, 2.4 if u > -25 else 1.35, bottom=True)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
