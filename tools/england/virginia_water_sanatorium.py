"""Holloway Sanatorium in Virginia Water, which W. H. Crossland finished in 1885 after the Cloth Hall in Ypres: a great hall over a porch, a tower with four turrets behind it, and long brick wings with stepped gables and stacks.
The plan, the heights, the gables and the stacks stand where the national laser scan has them. Windows, stone, dormers and pinnacles follow openly licensed photos on Wikimedia Commons, and the number of windows between two gables is estimated.

u runs along the front to the south-east and v away from it to the north-east, from the middle of the hall. Heights are above the lawn.
"""
import math, sys
import numpy as np
from gothic import Stone
from homes import kit

TURN, FOOT = -54.0, -2.2
S = Stone()
COLORS = {"brick": "#b0532f", "ashlar": "#d9d0ba", "slate": "#585a5e", "roof tile": "#585a5e", "lead": "#6c7174", "glass": "#2c353b", "wood": "#4b3324", "paint": "#efece2", "metal": "#3e4245", "stone": "#c9c0aa", "brick dark": "#6d3a27"}
FLOOR, EAVES, RIDGE = 2.0, 12.2, 17.0
_, _, _, _, dormer, stack = kit(S, FOOT)
ring = lambda u, v, r, m=8: [(u + r * math.cos(math.pi / m + 2 * math.pi * k / m), v + r * math.sin(math.pi / m + 2 * math.pi * k / m)) for k in range(m)]


def tall(at, sill=FLOOR + 1.2, wide=1.55, spring=1.95, **k):
    return dict(dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=2), **k)


def cross(at, sill=FLOOR + 6.0, wide=1.6, high=2.5, lights=2):
    return dict(at=at, sill=sill, wide=wide, spring=high, arch="flat", lights=lights, rows=2, bar=0.085, hood=False)


def band(a, b, low, high, out=0.12, kind="ashlar"):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / math.dist(a, b)
    n = np.array([d[1], -d[0]]) * out
    S.prism(kind, [tuple(a), tuple(a + n), tuple(b + n), tuple(b)], low, high, bottom=True)


def battle(a, b, z, step=1.45, tall=0.62, thick=0.4):
    """A stone cornice, a brick parapet and its battlements with stone caps. The street is on the right of a to b."""
    band(a, b, z - 0.3, z, 0.22)
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    piece = lambda s, e, out=0.08, back=thick: [tuple(a + d * s + n * out), tuple(a + d * e + n * out), tuple(a + d * e - n * back), tuple(a + d * s - n * back)]
    S.prism("brick", piece(0, long), z, z + 0.6)
    count = max(1, round(long / step))
    w = long / count
    for k in range(count):
        s = w * (k + 0.21)
        S.prism("brick", piece(s, s + w * 0.58), z + 0.6, z + 0.6 + tall)
        S.prism("ashlar", piece(s - 0.05, s + w * 0.58 + 0.05, 0.14, thick + 0.06), z + 0.6 + tall, z + 0.78 + tall, bottom=True)


def front(a, b, spots, high=EAVES, low=FOOT):
    """Three floors of a wing: pointed windows below, square ones above."""
    S.wall(a, b, low, high, [w for s in spots for w in (tall(s), cross(s))], kind="brick", deep=0.32)
    band(a, b, FOOT, FLOOR, 0.18, "stone")
    band(a, b, FLOOR + 4.7, FLOOR + 4.95)
    battle(a, b, high)


def even(long, apart=3.0):
    n = max(1, round(long / apart))
    return [long * (i + 0.5) / n for i in range(n)]


def slopes(a, b, left, right, eaves=EAVES + 0.35, top=RIDGE, kind="slate"):
    """The two sides of a roof whose ridge runs from a to b, `left` and `right` meters wide."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / math.dist(a, b)
    n = np.array([d[1], -d[0]])
    S.quad(kind, (*(a + n * right), eaves), (*(b + n * right), eaves), (*b, top), (*a, top))
    S.quad(kind, (*(b - n * left), eaves), (*(a - n * left), eaves), (*a, top), (*b, top))
    S.beam("lead", (*a, top + 0.06), (*b, top + 0.06), 0.1, 0.1)


def stepped(u, v, back, wide=6.4, out=0.9, bay=True, top=18.4, face=(0, -1)):
    """A gable that climbs in stone steps, with a bay window at its foot. `face` is the way it looks."""
    f = np.array(face, float)
    side = np.array([-f[1], f[0]])
    o = np.array((u, v), float) + f * out
    a, b = tuple(o - side * wide / 2), tuple(o + side * wide / 2)
    n, half = 6, wide / 2
    rise, run = (top - EAVES - 0.4) / n, (half - 0.42) / (n - 1)
    crown = [(wide, EAVES + 0.4)]
    for k in range(n):
        x = half - k * run if k < n - 1 else 0.42
        crown += [(half + x, EAVES + 0.4 + rise * k), (half + x, EAVES + 0.4 + rise * (k + 1))]
    crown += [(wide - x, z) for x, z in crown[::-1]]
    middle = [cross(half - 1.0, wide=1.5), cross(half + 1.0, wide=1.5), tall(half, 13.1, 1.5, 1.25)]
    S.wall(a, b, FOOT, EAVES, middle + ([] if bay else [tall(half - 1.35), tall(half + 1.35)]), kind="brick", deep=0.32, gable=crown)
    back_face = lambda p: (*(o - side * wide / 2 + side * p[0] - f * 0.5), p[1])
    S.quad("brick", back_face((wide, EAVES)), back_face((0, EAVES)), back_face((half - 0.42, top)), back_face((half + 0.42, top)))
    for k in range(n):
        x1 = half - k * run if k < n - 1 else 0.42
        x0 = half - (k + 1) * run if k < n - 2 else 0.42 if k < n - 1 else 0
        z = EAVES + 0.4 + rise * (k + 1)
        for s in (1, -1):
            p, q = sorted((s * (x0 - 0.05), s * (x1 + 0.1)))
            c = [tuple(o + side * x - f * y) for x, y in ((p, -0.1), (q, -0.1), (q, 0.55), (p, 0.55))]
            S.prism("ashlar", c, z, z + 0.2, bottom=True)
    S.pinnacle(*(o - f * 0.2), top + 0.1, top + 1.5, 0.2)
    band(a, b, FOOT, FLOOR, 0.18, "stone")
    band(a, b, EAVES - 0.1, EAVES + 0.15)
    for p, q in ((b, tuple(o + side * wide / 2 - f * out)), (tuple(o - side * wide / 2 - f * out), a)):
        S.wall(p, q, FOOT, EAVES + 0.5, kind="brick")
    e = o - f * 0.4
    slopes(tuple(o - f * (out + back)), tuple(e), half, half, EAVES + 0.4, RIDGE)
    if bay:
        # The stone bay has five sides, but its two shortest ones look like corners.
        p = [o + side * x + f * y for x, y in ((-1.95, 0), (-1.15, 1.25), (1.15, 1.25), (1.95, 0))]
        for k, w in ((0, 0.95), (1, 0), (2, 0.95)):
            long = math.dist(p[k], p[k + 1])
            spots = [tall(long / 2, FLOOR + 1.3, w, 2.1, lights=1)] if w else [tall(long / 2 + x, FLOOR + 1.3, 0.92, 2.1, lights=1) for x in (-0.56, 0.56)]
            S.wall(tuple(p[k]), tuple(p[k + 1]), FOOT, 6.7, spots, kind="ashlar", deep=0.25)
            band(tuple(p[k]), tuple(p[k + 1]), 6.2, 6.5, 0.16)
            for s in np.arange(0.2, long - 0.1, 0.42):
                q = p[k] + (p[k + 1] - p[k]) / long * s
                S.prism("ashlar", ring(q[0], q[1], 0.11, 4), 6.7, 7.0)
        S.prism("lead", [tuple(q) for q in p], 6.55, 6.7)


# The wing to the south-east. The other one is its mirror image.
A0, A1, B1, C1, END = 13.2, 37.4, 49.4, 67.4, 80.4
FRONT, SET, BACK, SETBACK, MID = -6.2, -4.0, 3.0, 5.4, -1.2


def between(u0, u1, v, gables, half=3.2):
    """The walls between the gables."""
    edges = [u0] + [x for g in gables for x in (g - half, g + half)] + [u1]
    for p, q in zip(edges[::2], edges[1::2]):
        if q - p > 0.6:
            front((p, v), (q, v), even(q - p) if q - p > 2 else [])
            for s in even(q - p, 3.0) if q - p > 2 else ():
                dormer((p + s, v + 1.15), (0, -1), 13.55, 1.35, 1.0, 2.6)


between(A0, A1, FRONT, (19.6, 32.4))
between(A1, B1, SET, ())
between(B1, C1, FRONT, (53.4,))
for g in (19.6, 32.4, 53.4):
    stepped(g, FRONT, FRONT and MID - FRONT)
S.wall((A1, FRONT), (A1, SET), FOOT, EAVES + 0.6, kind="brick")
S.wall((B1, SET), (B1, FRONT), FOOT, EAVES + 0.6, kind="brick")
for u0, u1, v in ((A0 - 1, A1, BACK), (A1, B1, SETBACK), (B1, C1 + 1, BACK)):
    front((u1, v), (u0, v), even(u1 - u0))
S.wall((A1, SETBACK), (A1, BACK), FOOT, EAVES + 0.6, kind="brick")
S.wall((B1, BACK), (B1, SETBACK), FOOT, EAVES + 0.6, kind="brick")
slopes((A0 - 2, MID), (A1, MID), BACK - MID - 0.3, MID - FRONT - 0.3)
slopes((A1, 0.4), (B1, 0.4), SETBACK - 0.7, 0.4 - SET - 0.3)
slopes((B1, MID), (C1 + 4, MID), BACK - MID - 0.3, MID - FRONT - 0.3)
for u, v in ((A1, 0), (B1, 0)):
    S.wall((u, SETBACK - 0.4), (u, SET + 0.3), EAVES, EAVES + 0.6, kind="brick", gable=RIDGE)
    S.wall((u, SET + 0.3), (u, SETBACK - 0.4), EAVES, EAVES + 0.6, kind="brick", gable=RIDGE)
for u in (16.4, 23.2, 28.8, 35.6, 40.6, 46.4, 50.8, 57.0, 63.6):
    stack(u, MID + (1.5 if A1 < u < B1 else 0), 13.5, 20.3, 1.15, 2.3, 4, 0)
    for k in range(4):
        S.turned([(0.17, 20.3), (0.13, 20.75), (0, 20.75)], "roof tile", 6, (u + (k - 1.5) * 0.5, MID + (1.5 if A1 < u < B1 else 0)))
# A short wing behind, next to the hall.
front((20.2, BACK), (20.2, 10.8), even(7.8, 3.9))
front((15.4, 10.8), (15.4, BACK), even(7.8, 3.9))
S.wall((20.2, 10.8), (15.4, 10.8), FOOT, EAVES + 0.4, [tall(2.4), cross(2.4)], kind="brick", deep=0.32, gable=15.4)
slopes((17.8, 0), (17.8, 10.6), 2.2, 2.2, EAVES + 0.3, 15.2)


def range_back(v1, u0=C1 + 0.6, u1=END, v0=-4.6, eaves=9.6, top=13.6):
    """The range at the end of a wing, which turns away from the front."""
    outside, inside = even(v1 - v0 - 2, 3.4), even(v1 - BACK - 1, 3.4)
    low = lambda s: [tall(s, FLOOR + 0.4, 1.4, 1.5), cross(s, FLOOR + 4.3, 1.45, 2.2)]
    S.wall((u1, v0), (u1, v1), FOOT, eaves, [w for s in outside for w in low(s + 1)], kind="brick", deep=0.32)
    S.wall((u0, v1), (u0, BACK), FOOT, eaves, [w for s in inside for w in low(s + 0.5)], kind="brick", deep=0.32)
    for a, b in (((u1, v0), (u1, v1)), ((u0, v1), (u0, BACK)), ((u1, v1), (u0, v1))):
        band(a, b, FOOT, FLOOR, 0.18, "stone")
        band(a, b, FLOOR + 3.5, FLOOR + 3.7)
        battle(a, b, eaves, tall=0.5)
    m, half = (u0 + u1) / 2, (u1 - u0) / 2
    S.wall((u1, v1), (u0, v1), FOOT, eaves, [w for s in (half - 3.2, half, half + 3.2) for w in low(s)] + [tall(half, 10.4, 1.2, 0.8)], kind="brick", deep=0.32, gable=[(2 * half, eaves + 0.4), (half, top + 0.6), (0, eaves + 0.4)])
    slopes((m, v0 + 3), (m, v1 - 0.2), half - 0.3, half - 0.3, eaves + 0.3, top)
    for v in np.arange(9, v1 - 3, 7.2):
        stack(m + 2.6, v, eaves, top + 2.6, 1.0, 1.0, 4, 2)


# The end of the front, with two gables: one looks at the lawn, the other along the road.
S.wall((C1, -4.6), (END, -4.6), FOOT, EAVES, [w for s in (1.6, 11.4) for w in (tall(s), cross(s))], kind="brick", deep=0.32)
battle((C1, -4.6), (END, -4.6), EAVES)
S.wall((C1, FRONT), (C1, -4.6), FOOT, EAVES + 0.6, kind="brick")
stepped(70.6, -5.0, 4.0, 7.0, 2.6)
S.wall((END, -4.6), (END, BACK), FOOT, EAVES, kind="brick")
stepped(END, -0.8, 6.0, 6.0, 0.6, False, face=(1, 0))
S.wall((END, BACK), (C1 + 0.6, BACK), 6, EAVES, kind="brick")
battle((END, BACK), (C1 + 0.6, BACK), EAVES)
slopes((C1, MID), (END, MID), BACK - MID - 0.3, MID + 4.3)
# Its turret, with a lantern under a little dome.
S.prism("brick", ring(70.1, 4.6, 2.3), FOOT, 16.2)
for z in (6.7, 12.0, 16.0):
    S.prism("ashlar", ring(70.1, 4.6, 2.48), z, z + 0.3, bottom=True)
for k in range(8):
    a = math.pi / 8 + math.pi / 4 * k
    S.prism("ashlar", ring(70.1 + 1.75 * math.cos(a), 4.6 + 1.75 * math.sin(a), 0.2, 4), 16.3, 18.6)
S.prism("glass", ring(70.1, 4.6, 1.5), 16.3, 18.6)
S.prism("ashlar", ring(70.1, 4.6, 2.15), 18.6, 18.95, bottom=True)
S.onion((70.1, 4.6), 1.75, 18.95, 2.1, "lead", 16, finial="metal")

right = {kind: list(faces) for kind, faces in S.faces.items()}
for kind, faces in right.items():
    S.faces[kind] = faces + [tuple((-p[0], p[1], p[2]) for p in face[::-1]) for face in faces]
range_back(47.0)
right = {kind: len(faces) for kind, faces in S.faces.items()}
range_back(33.0)
for kind, faces in S.faces.items():
    n = right.get(kind, 0)
    S.faces[kind] = faces[:n] + [tuple((-p[0], p[1], p[2]) for p in face[::-1]) for face in faces[n:]]

# The hall: seven tall windows over an open porch of five arches.
H, V, W = 13.0, -12.8, 26.0
bays = [H + (k - 3) * 3.45 for k in range(7)]
porch = [H + (k - 2) * 3.45 for k in range(5)]
S.wall((-H, V), (H, V), FOOT, 13.0, [tall(s, 6.6, 1.75, 3.5) for s in bays] + [dict(at=s, sill=FLOOR, wide=2.5, spring=1.5, arch="point", lights=1, through=2.4) for s in porch] + [tall(s, FLOOR + 0.9, 1.3, 1.4) for s in (bays[0], bays[6])], kind="brick", deep=0.45)
S.wall((-9.4, V + 2.4), (9.4, V + 2.4), FLOOR, 5.6, [dict(at=9.4 + (k - 1) * 3.45, sill=FLOOR, wide=1.7, spring=2.4, arch="point", lights=1, door=True) for k in range(3)], kind="brick")
S.block("stone", -9.4, V, 9.4, V + 2.4, FLOOR - 0.1, FLOOR)
for z, t, o in ((FLOOR - 0.35, 0.35, 0.3), (5.75, 0.3, 0.18), (6.25, 0.2, 0.14), (11.45, 0.22, 0.14)):
    band((-H, V), (H, V), z, z + t, o)
for k in range(8):
    # Brick piers between the windows, joined by arches of stone.
    u = -H + H + (k - 3.5) * 3.45
    S.block("brick", u - 0.42, V - 0.28, u + 0.42, V, 6.3, 9.9)
    S.block("ashlar", u - 0.5, V - 0.34, u + 0.5, V, 9.9, 10.15, bottom=True)
for s in bays:
    arc = [(s - H + 1.55 * math.cos(math.pi * i / 10), 10.15 + 1.2 * math.sin(math.pi * i / 10)) for i in range(11)]
    for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
        S.beam("ashlar", (x0, V - 0.1, z0), (x1, V - 0.1, z1), 0.13, 0.3)
for u in np.arange(-H + 0.45, H - 0.2, 0.62):
    S.block("ashlar", u - 0.13, V - 0.24, u + 0.13, V, 11.95, 12.75, bottom=True)
battle((-H, V), (H, V), 13.0)
for s in (1, -1):
    # Its two ends, with a pier and a tall pinnacle on each corner.
    a, b = ((H, V), (H, FRONT)) if s > 0 else ((-H, FRONT), (-H, V))
    S.wall(a, b, FOOT, 13.0, [tall(3.3, 6.6, 1.75, 3.5), tall(3.3, FLOOR + 0.9, 1.3, 1.4)], kind="brick", deep=0.45)
    battle(a, b, 13.0)
    S.wall(*(((H, FRONT), (H, 0.8)) if s > 0 else ((-H, 0.8), (-H, FRONT))), 10, 13.6, kind="brick")
    S.prism("brick", ring(s * (H + 0.25), V - 0.25, 1.0), FOOT, 7.2)
    S.turned([(1.0, 6.4), (1.35, 7.0), (1.35, 7.4), (0.95, 8.0)], "ashlar", 8, (s * (H + 0.25), V - 0.25))
    S.prism("brick", ring(s * (H + 0.25), V - 0.25, 0.85), 7.4, 13.6)
    S.pinnacle(s * (H + 0.25), V - 0.25, 13.6, 19.4, 0.72, 8)
S.wall((H, 0.8), (-H, 0.8), FOOT, 13.6, [tall(s, 6.6, 1.75, 3.5) for s in (3, 23)], kind="brick", deep=0.45)
e, t, hip = 13.4, 21.0, 4.2
f0, f1, m = V + 0.5, 0.6, -5.7
S.quad("slate", (-H + 0.4, f0, e), (H - 0.4, f0, e), (H - hip, m, t), (-H + hip, m, t))
S.quad("slate", (H - 0.4, f1, e), (-H + 0.4, f1, e), (-H + hip, m, t), (H - hip, m, t))
S.tri("slate", (H - 0.4, f0, e), (H - 0.4, f1, e), (H - hip, m, t))
S.tri("slate", (-H + 0.4, f1, e), (-H + 0.4, f0, e), (-H + hip, m, t))
S.crest((-H + hip, m), (H - hip, m), t, "metal", 0.5, 0.55)
for u, z in ((-6.9, 14.6), (0, 14.6), (6.9, 14.6), (-3.45, 16.6), (3.45, 16.6)):
    dormer((u, f0 + (z - e) / (t - e) * (m - f0) - 0.1), (0, -1), z, 1.15, 0.8, 1.6)
# Steps up to the porch.
for k in range(12):
    S.block("stone", -8.6, V - 5.2 + k * 0.42, 8.6, V, FOOT if k == 0 else FLOOR * k / 12 - 0.02, FLOOR * (k + 1) / 12)
for s in (1, -1):
    for k in range(6):
        v = V - 5.2 + k * 0.95
        S.block("ashlar", s * 8.9 - 0.3, v, s * 8.9 + 0.3, v + 0.95, FOOT, FLOOR * (k + 1) / 6 + 0.75)

# The tower.
T, HALF = (0.0, 5.0), 4.55
c = [(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]
c = [(T[0] + x, T[1] + y) for x, y in c]
for a, b in zip(c, c[1:] + c[:1]):
    long = 2 * HALF
    S.wall(a, b, 4, 35.0, [tall(s, 26.2, 2.3, 5.0, lights=2, rows=2, glass="metal") for s in (2.75, long - 2.75)] + [dict(at=long / 2 + (k - 2.5) * 1.12, sill=23.0, wide=0.72, spring=1.0, arch="point", lights=1, glass="brick dark", hood=False) for k in range(6)], kind="brick", deep=0.4)
    for z, h, o in ((20.6, 0.35, 0.2), (22.4, 0.3, 0.16), (25.0, 0.35, 0.2), (33.9, 0.3, 0.16)):
        band(a, b, z, z + h, o)
    d = (np.array(b) - a) / long
    n = np.array([d[1], -d[0]])
    for s in np.arange(1.2, long - 0.9, 0.6):
        p = np.array(a) + d * s
        S.prism("ashlar", [tuple(p - d * 0.13), tuple(p - d * 0.13 + n * 0.26), tuple(p + d * 0.13 + n * 0.26), tuple(p + d * 0.13)], 34.2, 35.0, bottom=True)
    battle(a, b, 35.2, 1.3)
for x, y in c:
    S.prism("brick", ring(x, y, 1.05), 4, 37.2)
    for z in (20.6, 25.0, 30.2, 35.0, 37.0):
        S.prism("ashlar", ring(x, y, 1.2), z, z + 0.3, bottom=True)
    S.pinnacle(x, y, 37.3, 43.2, 0.78, 8)
top = [(T[0] + x * HALF * 0.93, T[1] + y * HALF * 0.93) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
small = [(T[0] + x * 0.95, T[1] + y * 0.95) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for k in range(4):
    S.quad("slate", (*top[k], 35.4), (*top[(k + 1) % 4], 35.4), (*small[(k + 1) % 4], 41.0), (*small[k], 41.0))
S.prism("lead", ring(*T, 1.25), 41.0, 41.3, bottom=True)
for x, y in ring(*T, 0.95):
    S.prism("metal", ring(x, y, 0.13, 4), 41.3, 42.7)
S.cone("metal", ring(*T, 1.2), 42.7, (*T, 45.0))
S.beam("metal", (*T, 44.6), (*T, 46.6), 0.05, 0.05)
S.beam("metal", (T[0] - 0.6, T[1], 45.9), (T[0] + 0.7, T[1], 45.9), 0.04, 0.12)
# The lower rooms behind it.
for (u0, v0, u1, v1, z) in ((-12.6, 0.8, 12.6, 20.4, 4.6), (-12.6, 20.4, -4.4, 25.6, 4.6), (4.4, 20.4, 12.6, 25.6, 4.6)):
    p = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for k in (1, 2, 3):
        a, b = p[k], p[(k + 1) % 4]
        S.wall(a, b, FOOT, z, [tall(s, FLOOR - 0.4, 1.3, 1.0) for s in even(math.dist(a, b), 3.6)], kind="brick", deep=0.3)
        band(a, b, z - 0.1, z + 0.35, 0.12)
    S.prism("lead", p, z - 0.2, z + 0.1)
S.block("brick", -9.6, 11.6, 9.6, 19.8, 4.4, 7.6)
slopes((-9.7, 15.7), (9.7, 15.7), 4.3, 4.3, 7.4, 10.4)
for u, s in ((-9.6, 1), (9.6, -1)):
    q = [(u, 19.8, 7.6), (u, 11.6, 7.6), (u, 15.7, 10.4)]
    S.tri("brick", *(q if s > 0 else q[::-1]))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
