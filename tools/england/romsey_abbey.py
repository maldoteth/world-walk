"""Romsey Abbey, built from about 1120 to 1250: long, tall and Norman, with round arches in three rows and a wooden bell house on its low tower.
Plan, ridges, eaves, tower and apses are measured in the national laser scan. Roof colors are from the county's aerial photo, and the count and pattern of the windows is typical of each part's period.

u runs east along the nave, v runs north, both from the middle of the crossing. Heights are above the grass.
"""
import math, sys
from gothic import Stone

TURN = 1.5
S = Stone()
COLORS = {"ashlar": "#b7ab90", "lead": "#a7a59c", "slate-red": "#8f6150", "wood": "#5b4634", "paint": "#d8d4c8"}
IN, OUT = 7.0, 13.2  # From the middle to the wall of the nave, and to the wall of its aisles.
W, E, FAR = -46.0, 21.6, 29.0
EAVES, RIDGE = 19.4, 26.0


def norman(at, sill, wide, spring, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="round", **k)


def lancet(at, sill, wide, spring, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", **k)


def blind(at, sill, wide, spring, **k):
    return norman(at, sill, wide, spring, glass="ashlar", hood=False, **k)


def ends(u0, u1, v):
    """A wall along the church at v, seen from outside."""
    return ((u1, v), (u0, v)) if v > 0 else ((u0, v), (u1, v))


def corbels(a, b, z, step=0.95, out=0.32):
    """The row of carved stones under Norman eaves."""
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    for k in range(int(long / step)):
        s = step * (k + 0.5)
        p, q = (a[0] + d[0] * (s - 0.14), a[1] + d[1] * (s - 0.14)), (a[0] + d[0] * (s + 0.14), a[1] + d[1] * (s + 0.14))
        S.prism("ashlar", [q, p, (p[0] + n[0] * out, p[1] + n[1] * out), (q[0] + n[0] * out, q[1] + n[1] * out)][::-1], z - 0.42, z, bottom=True)


def pilasters(a, b, spots, low, high, wide=1.1, out=0.45):
    """Flat Norman buttresses."""
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    for s in spots:
        S.buttress((a[0] + d[0] * s, a[1] + d[1] * s), (d[1], -d[0]), [(out + 0.2, low + (high - low) * 0.35), (out, high)], wide)


def body(u0, u1, bays, early=0):
    """Nave or choir: a row of windows under the eaves, and an aisle with a tiled roof. The last `early` bays to the west have pointed windows."""
    step = (u1 - u0) / bays
    mids = [u0 + step * (k + 0.5) for k in range(bays)]
    shape = lambda k, *a, **o: (lancet if k < early else norman)(*a, **o)
    for s in (1, -1):
        a, b = ends(u0, u1, s * IN)
        at = lambda q: abs(q - a[0])
        S.wall(a, b, 13, EAVES, [w for k, q in enumerate(mids) for w in (
            [lancet(at(q) + x, 14.8, 0.95, 2.3 + (0.5 if x == 0 else 0), hood=x == 0) for x in (-1.35, 0, 1.35)] if k < early else
            [norman(at(q), 14.9, 1.5, 2.2), blind(at(q) - 1.6, 14.9, 0.85, 1.8), blind(at(q) + 1.6, 14.9, 0.85, 1.8)])],
            strings=[(14.4, 0.24, 0.16)], deep=0.6)
        corbels(a, b, EAVES)
        S.block("ashlar", u0, min(s * IN, s * (IN + 0.4)), u1, max(s * IN, s * (IN + 0.4)), EAVES - 0.02, EAVES + 0.35, bottom=True)
        pilasters(a, b, [step * k for k in range(1, bays)], 13, EAVES - 0.4, 0.8, 0.25)
        a, b = ends(u0, u1, s * OUT)
        S.wall(a, b, 0, 9.0, [w for k, q in enumerate(mids) for w in (shape(k, at(q), 3.2, 1.9 if k >= early else 1.5, 2.6),)], strings=[(0.7, 0.35, 0.22), (2.8, 0.24, 0.16), (6.9, 0.2, 0.14)], deep=0.75)
        corbels(a, b, 9.0)
        S.block("ashlar", u0, min(s * OUT, s * (OUT + 0.4)), u1, max(s * OUT, s * (OUT + 0.4)), 8.98, 9.3, bottom=True)
        S.lean(ends(u0, u1, s * (OUT + 0.3))[0], ends(u0, u1, s * (OUT + 0.3))[1], OUT - IN + 0.3, 9.3, 13.6, "slate-red", 99)
        pilasters(a, b, [step * k for k in range(0 if u0 < 0 else 1, bays + (0 if u0 < 0 else 1))], 0, 8.6, 1.2, 0.6)
    S.ridge((u0, 0), (u1, 0), IN + 0.4, EAVES + 0.35, RIDGE if u0 < 0 else 25.0)


def gable(a, b, eaves, top, windows, **k):
    """An end wall with its coping and a cross."""
    S.wall(a, b, 0, eaves, windows, gable=top, **k)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1] * 0.14, -d[0] * 0.14)
    for p, q, zp, zq in ((a, m, eaves, top), (m, b, top, eaves)):
        f = [(p[0] + n[0], p[1] + n[1], zp + 0.35), (q[0] + n[0], q[1] + n[1], zq + 0.35), (q[0] - n[0] * 5, q[1] - n[1] * 5, zq + 0.35), (p[0] - n[0] * 5, p[1] - n[1] * 5, zp + 0.35)]
        S.quad("ashlar", *f)
        for i, j in ((0, 1), (2, 3)):
            S.quad("ashlar", (*f[i][:2], f[i][2] - 0.5), (*f[j][:2], f[j][2] - 0.5), f[j], f[i])
    x, y = m[0] - n[0] * 2, m[1] - n[1] * 2
    S.block("ashlar", x - 0.12, y - 0.12, x + 0.12, y + 0.12, top, top + 1.8)
    p, q = (0.55, 0.1) if abs(d[0]) > 0.5 else (0.1, 0.55)
    S.block("ashlar", x - p, y - q, x + p, y + q, top + 1.0, top + 1.24, bottom=True)


def turret(u, v, r, high, tip, m=8, kind="ashlar"):
    ring = lambda q: [(u + q * math.cos(math.pi / m + 2 * math.pi * k / m), v + q * math.sin(math.pi / m + 2 * math.pi * k / m)) for k in range(m)]
    S.prism("ashlar", ring(r), 0, high)
    S.prism("ashlar", ring(r + 0.15), high, high + 0.3, bottom=True)
    S.cone(kind, ring(r + 0.1), high + 0.3, (u, v, tip))


body(W, -7.2, 7, early=3)
body(7.0, E, 3)

# The west front, with three tall lancets over the plain wall.
gable((W, IN), (W, -IN), EAVES + 0.3, 26.3, [lancet(IN, 8.6, 1.9, 9.6), lancet(IN - 3.1, 8.6, 1.6, 7.0), lancet(IN + 3.1, 8.6, 1.6, 7.0), dict(at=IN, sill=20.9, wide=1.0, spring=1.4, arch="point")], strings=[(0.7, 0.35, 0.22), (7.9, 0.28, 0.2)], deep=0.9)
for s in (1, -1):
    a, b = ((W, OUT), (W, IN)) if s > 0 else ((W, -IN), (W, -OUT))
    long = OUT - IN
    S.wall(a, b, 0, 9.3, [lancet(long / 2, 3.4, 1.5, 3.4)], gable=[(long, 13.6 if s > 0 else 9.3), (0, 9.3 if s > 0 else 13.6)], strings=[(0.7, 0.35, 0.22)], deep=0.75)
    S.buttress((W, s * IN), (-1, 0), [(1.9, 8.0), (1.3, 15.0), (0.7, 19.0)], 1.5)
    S.buttress((W, s * (OUT - 0.6)), (-1, 0), [(1.5, 5.0), (0.8, 8.8)], 1.3)

# The crossing tower: low, with a stair turret at one corner and the wooden bell house on top.
T, TOP = 7.0, 28.0
for a, b in (((-T, -T), (T, -T)), ((T, -T), (T, T)), ((T, T), (-T, T)), ((-T, T), (-T, -T))):
    S.wall(a, b, 12, TOP, [norman(3.6, 24.0, 1.5, 1.9, lights=1, glass="wood"), norman(10.4, 24.0, 1.5, 1.9, glass="wood"), norman(7.0, 24.0, 1.5, 1.9, glass="wood")], strings=[(23.2, 0.3, 0.22), (TOP - 0.4, 0.36, 0.28)], deep=0.6)
    S.parapet(a, b, TOP, TOP + 1.2)
    pilasters(a, b, [0.7, 13.3], 19, TOP - 0.6, 1.3, 0.3)
S.block("lead", -T + 0.4, -T + 0.4, T - 0.4, T - 0.4, TOP - 0.2, TOP + 0.25)
turret(-T + 0.6, -T + 0.9, 1.35, TOP + 2.2, TOP + 3.6)
ring = lambda q, m=8: [(q * math.cos(math.pi / m + 2 * math.pi * k / m) - 0.2, 0.9 + q * math.sin(math.pi / m + 2 * math.pi * k / m)) for k in range(m)]
S.prism("paint", ring(3.3), TOP, TOP + 3.6)
spots = ring(3.32)
for a, b in zip(spots, spots[1:] + spots[:1]):
    long = math.dist(a, b)
    S.wall(a, b, TOP + 1.0, TOP + 3.6, [dict(at=long / 2, sill=TOP + 1.5, wide=1.5, spring=1.0, arch="round", glass="wood", hood=False)], "paint", deep=0.2)
S.prism("paint", ring(3.7), TOP + 3.6, TOP + 3.9, bottom=True, cap="lead")
dome = [(3.5, TOP + 3.9), (3.1, TOP + 4.5), (2.2, TOP + 5.1), (1.0, TOP + 5.5), (0.3, TOP + 5.7), (0.0, TOP + 5.75)]
S.turned(dome, "lead", 8, (-0.2, 0.9))
S.turned([(0.05, TOP + 5.6), (0.05, TOP + 8.4)], "metal", 6, (-0.2, 0.9))
S.block("gold", -0.2, 0.86, 0.9, 0.94, TOP + 7.7, TOP + 8.2, bottom=True)

# The transepts, with three rows of round windows, and a small round chapel on the east side of each.
for s, end, high, half in ((1, 21.4, 24.0, 6.9), (-1, -20.4, 21.4, 6.9)):
    v0 = s * T
    for side in (1, -1):
        a, b = ((half, min(v0, end)), (half, max(v0, end))) if side > 0 else ((-half, max(v0, end)), (-half, min(v0, end)))
        long = abs(end - v0)
        rows = [norman(long * (k + 0.5) / 3, z, w, h) for k in range(3) for z, w, h in ((14.6, 1.6, 2.2), (9.6, 1.6, 2.2)) if side < 0 or z > 10]
        low = [norman(long * (k + 0.5) / 3, 3.4, 1.6, 2.6) for k in range(3)] if side < 0 else []
        S.wall(a, b, 0, EAVES - 0.2, rows + low, strings=[(0.7, 0.35, 0.22), (8.6, 0.24, 0.16), (13.8, 0.24, 0.16)], deep=0.7)
        corbels(a, b, EAVES - 0.2)
        S.block("ashlar", half if side > 0 else -half - 0.4, min(v0, end), half + 0.4 if side > 0 else -half, max(v0, end), EAVES - 0.22, EAVES + 0.12, bottom=True)
        pilasters(a, b, [long * k / 3 for k in range(1, 3)] + [long - 0.7 if (side > 0) == (s > 0) else 0.7], 0, EAVES - 0.6, 1.2, 0.45)
    S.ridge((0, v0 - s * 0.5), (0, end), half + 0.4, EAVES + 0.1, high)
    a, b = ((half, end), (-half, end)) if s > 0 else ((-half, end), (half, end))
    front = [norman(half + x, z, 1.7, h) for x in (-2.6, 2.6) for z, h in ((3.6, 2.6), (9.4, 2.4), (14.4, 2.4))] + [blind(half + x, z, 0.9, 1.7) for x in (-4.6, 0, 4.6) for z in (9.6, 14.6)]
    gable(a, b, EAVES + 0.1, high + 0.2, front + ([norman(half, 20.0, 1.2, 1.0)] if s > 0 else []), strings=[(0.7, 0.35, 0.22), (8.6, 0.24, 0.16), (13.6, 0.24, 0.16)], deep=0.75)
    for u in (-half + 0.7, 0, half - 0.7):
        S.buttress((u, end), (0, s), [(1.0, 7.0), (0.6, EAVES - 1)], 1.3)
    if s > 0:
        turret(-half + 0.1, end - 0.4, 1.25, 21.5, 24.4)
    # The round chapel.
    m, r = s * 15.4, 4.9
    arc = [(half + r * math.sin(math.pi * k / 10), m - r * math.cos(math.pi * k / 10)) for k in range(11)]
    for k, (p, q) in enumerate(zip(arc, arc[1:])):
        long = math.dist(p, q)
        S.wall(p, q, 0, 9.6, [norman(long / 2, 3.6, 1.0, 2.4)] if k in (2, 5, 8) else [], strings=[(0.7, 0.3, 0.2), (3.0, 0.24, 0.16)], deep=0.45)
        corbels(p, q, 9.6, 0.75, 0.26)
        g = lambda e, t: (half + (e[0] - half) * t, m + (e[1] - m) * t)
        S.quad("ashlar", (*g(p, 1), 9.6), (*g(q, 1), 9.6), (*g(q, 1.07), 9.6), (*g(p, 1.07), 9.6))
        S.quad("ashlar", (*g(p, 1.07), 9.58), (*g(q, 1.07), 9.58), (*g(q, 1.07), 9.9), (*g(p, 1.07), 9.9))
        S.tri("lead", (*g(p, 1.07), 9.9), (*g(q, 1.07), 9.9), (half, m, 14.2))

# The east end: two wide windows side by side in the gable, over a low square walk around the altar.
gable((E, -IN), (E, IN), EAVES + 0.3, 25.3, [lancet(IN - 2.9, 10.6, 4.2, 4.2, lights=3, bar=0.18), lancet(IN + 2.9, 10.6, 4.2, 4.2, lights=3, bar=0.18), norman(IN, 20.6, 1.2, 1.2)], strings=[(EAVES - 0.4, 0.26, 0.2)], deep=0.8)
for s in (1, -1):
    S.buttress((E, s * (IN - 0.4)), (1, 0), [(0.7, 18.4)], 1.4)
    a, b = ends(E, FAR, s * OUT)
    long = FAR - E
    S.wall(a, b, 0, 9.0, [norman(long / 2, 3.2, 1.9, 2.6)], strings=[(0.7, 0.35, 0.22), (2.8, 0.24, 0.16)], deep=0.75)
    corbels(a, b, 9.0)
    S.block("ashlar", E, min(s * OUT, s * (OUT + 0.4)), FAR + 0.4, max(s * OUT, s * (OUT + 0.4)), 8.98, 9.3, bottom=True)
    S.buttress((FAR - 0.7, s * OUT), (0, s), [(0.8, 4.0), (0.6, 8.6)], 1.3)
    c = ((E, s * (OUT + 0.3), 9.3), (FAR + 0.3, s * (OUT + 0.3), 9.3), (FAR + 0.3, s * 6.2, 9.4), (E, s * 6.2, 13.6))
    for t in ((c[0], c[1], c[3]), (c[1], c[2], c[3])):
        S.tri("slate-red", *(t if s < 0 else t[::-1]))
S.quad("lead", (E, -6.2, 9.8), (FAR + 0.3, -6.2, 9.4), (FAR + 0.3, 6.2, 9.4), (E, 6.2, 9.8))
for s in (1, -1):
    f = ((E, s * 6.2, 9.3), (FAR + 0.3, s * 6.2, 9.3), (E, s * 6.2, 13.6))
    S.tri("ashlar", *f)
    S.tri("ashlar", *f[::-1])
S.wall((FAR, -OUT), (FAR, OUT), 0, 9.0, [norman(OUT + x, 3.2, 1.9, 2.6) for x in (-9.8, 9.8)] + [lancet(OUT + x, 2.6, 3.4, 2.6, lights=3, bar=0.15) for x in (-3.0, 3.0)], strings=[(0.7, 0.35, 0.22), (8.6, 0.24, 0.16)], deep=0.75)
S.parapet((FAR, -OUT), (FAR, OUT), 9.0, 9.9)
for v in (-OUT + 0.7, -6.4, 0, 6.4, OUT - 0.7):
    S.buttress((FAR, v), (1, 0), [(0.9, 4.0), (0.6, 8.6)], 1.3)

# The north porch.
u0, u1, v0, v1 = -34.2, -27.4, OUT, 18.0
gable((u1, v1), (u0, v1), 5.6, 8.6, [dict(at=(u1 - u0) / 2, sill=0.2, wide=2.4, spring=2.4, arch="round", door=True)], strings=[(0.6, 0.3, 0.2)], deep=0.8)
S.wall((u1, v0), (u1, v1), 0, 5.6, [norman(2.4, 2.0, 0.8, 1.6)], strings=[(0.6, 0.3, 0.2)])
S.wall((u0, v1), (u0, v0), 0, 5.6, [norman(2.4, 2.0, 0.8, 1.6)], strings=[(0.6, 0.3, 0.2)])
S.ridge(((u0 + u1) / 2, v0 - 1), ((u0 + u1) / 2, v1), (u1 - u0) / 2 + 0.25, 5.6, 8.5, "slate-red", 99)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
