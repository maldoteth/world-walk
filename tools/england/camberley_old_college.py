"""Old College at Sandhurst: a long cream range of two tall floors with a Doric portico of six columns, wings at both ends, and lower blocks joined by colonnades.
The plan, the roofs, the chimneys and the portico are measured in the national laser scan. Windows, columns and the cupola follow openly licensed photographs on Wikimedia Commons.

u runs along the front, v runs away from the parade ground into the building. Heights are above the parade ground.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = 41
S = Stone()
COLORS = {"brick": "#e3d6b7", "stone": "#d6cfbf", "paint": "#efece2", "ashlar": "#c5beb0", "slate": "#777a7c", "lead": "#a5a8a9", "glass": "#39424b", "iron": "#23272a", "lamp": "#f0d9a0"}
FOOT, TOP, SIDE = -3.6, 12.5, 10.8
box = lambda u0, v0, u1, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def windows(at, rows, plain=False):
    return [dict(at=x, sill=z, wide=w, spring=t, arch="flat", lights=3 if not plain else 2, bar=0.06, sash=n if not plain else 2, stone="paint", hood=False) for x in at for z, w, t, n in rows]


def front(a, b, top, at, rows, cornice=0.5, low=FOOT, rims=True, bands=True, plain=False):
    """A cream wall with a plinth, a band, a cornice, and sash windows in white frames."""
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    put = lambda x, o: tuple(a + d * x + n * o)
    slab = lambda x0, x1, z0, z1, o, k="brick": S.prism(k, [put(x0, -0.03), put(x1, -0.03), put(x1, o), put(x0, o)], z0, z1, bottom=True)
    S.wall(a, b, low, top, windows(at, rows, plain), kind="brick", deep=0.22)
    if rims:
        for x in at:
            for z, w, t, _ in rows:
                for s in (-1, 1):
                    slab(x + s * (w / 2 + 0.14) - 0.13, x + s * (w / 2 + 0.14) + 0.13, z - 0.1, z + t + 0.24, 0.07, "paint")
                slab(x - w / 2 - 0.02, x + w / 2 + 0.02, z + t, z + t + 0.24, 0.07, "paint"), slab(x - w / 2 - 0.32, x + w / 2 + 0.32, z - 0.24, z - 0.06, 0.14, "paint")
    if bands:
        slab(-0.1, long + 0.1, low, 1.2, 0.12, "ashlar")
    slab(-cornice, long + cornice, top - 0.35, top - 0.05, cornice), slab(-0.12, long + 0.12, top - 1.25, top - 1.0, 0.12)
    slab(-0.25, long + 0.25, top - 0.6, top - 0.35, cornice * 0.55)
    return slab, put, long


def ridge(u0, v0, u1, v1, low, top, hips=(True, True)):
    """A slate roof with its ridge along the longer side."""
    flip = v1 - v0 > u1 - u0
    f = (lambda x, y, z: (y, x, z)) if flip else (lambda x, y, z: (x, y, z))
    a0, a1, b0, b1 = (v0, v1, u0, u1) if flip else (u0, u1, v0, v1)
    m, half = (b0 + b1) / 2, (b1 - b0) / 2
    r0, r1 = a0 + (half if hips[0] else 0), a1 - (half if hips[1] else 0)
    faces = [[f(a0, b0, low), f(a1, b0, low), f(r1, m, top), f(r0, m, top)], [f(a1, b1, low), f(a0, b1, low), f(r0, m, top), f(r1, m, top)], [f(a1, b0, low), f(a1, b1, low), f(r1, m, top)], [f(a0, b1, low), f(a0, b0, low), f(r0, m, top)]]
    for q in faces:
        q = q[::-1] if flip else q
        S.quad("slate", *q) if len(q) == 4 else S.tri("slate", *q)


def stack(u, v, x, y, low, top):
    S.block("brick", u - x, v - y, u + x, v + y, low, top), S.block("stone", u - x - 0.12, v - y - 0.12, u + x + 0.12, v + y + 0.12, top - 0.35, top - 0.1, bottom=True)


tall = ((2.4, 1.35, 3.0, 4), (7.75, 1.3, 1.9, 3))
F, R, W, X, B = -8.7, 9.9, 67.0, 49.4, 40.3
# The long front, eight windows on each side of the portico, then three in each end.
eight = [13.0 + 4.46 * i for i in range(8)]
for s in (-1, 1):
    a, b = ((-X, F), (0, F)) if s < 0 else ((0, F), (X, F))
    slab, put, long = front(a, b, TOP, [X - x for x in eight][::-1] if s < 0 else eight, tall)
    slab(0, long, 6.95, 7.2, 0.08)
    a, b = ((-W, F - 1.1), (-X, F - 1.1)) if s < 0 else ((X, F - 1.1), (W, F - 1.1))
    slab, put, long = front(a, b, TOP, [3.4, 8.8, 14.2], tall)
    slab(-0.05, long + 0.05, 6.95, 7.2, 0.08)
    # The step back to the long front, the outer side, the back and the yard side.
    S.wall(*(((-X, F - 1.1), (-X, F)) if s < 0 else ((X, F), (X, F - 1.1))), FOOT, TOP, kind="brick")
    at = [4 + 4.6 * i for i in range(10)]
    front(*(((-W, B), (-W, F - 1.1)) if s < 0 else ((W, F - 1.1), (W, B))), TOP, [x for x in at if x < 49 - 1.2], tall)
    front(*(((-X, B), (-W, B)) if s < 0 else ((W, B), (X, B))), TOP, [3.4, 8.8, 14.2], tall, rims=False)
    front(*(((-X, R), (-X, B)) if s < 0 else ((X, B), (X, R))), TOP, [3.5 + 4.6 * i for i in range(6)], tall, rims=False)
    front(*(((-6.4, R), (-X, R)) if s < 0 else ((X, R), (7.6, R))), TOP, [3.4 + 4.4 * i for i in range(9)], ((-2.2, 1.2, 2.2, 3),) + tall, rims=False)
    # Roofs: two ridges along the front with a flat between them, and two along each end.
    e0, e1 = (-W, -X) if s < 0 else (X, W)
    m = (e0 + e1) / 2
    ridge(e0 + 0.1, F - 1.0, m, 25.6, TOP, 14.1, (True, True)), ridge(m, F - 1.0, e1 - 0.1, 25.6, TOP, 14.1, (True, True))
    ridge(e0 + 0.1, 27.0, e1 - 0.1, B - 0.1, TOP, 14.3)
    S.quad("lead", *[(*p, TOP - 0.06) for p in box(e0, F - 1.1, e1, B)])
    S.block("brick", e0, 25.6, e1, 27.0, TOP - 0.2, TOP + 0.35)
    for v in (-2.5, 4.5, 11.3, 15.8, 21.2):
        for x in (-4.3, 0.2) if v > 9 else (-3.0,):
            stack(m + x * s + 1.0, v, 0.6, 0.8, 12.5, 15.6)
S.quad("lead", *[(*p, TOP - 0.06) for p in box(-X, F, X, R)])
ridge(-X - 3, F + 0.1, X + 3, 0.6, TOP, 14.1), ridge(-X - 3, 1.4, X + 3, R - 0.1, TOP, 14.0)
for u, v, x, y in ((-40.4, 2.9, 0.8, 0.6), (-32.6, 4.3, 0.9, 0.6), (-22.3, 0.3, 0.9, 0.6), (-39.5, -0.5, 0.7, 0.6), (-32.6, -1.7, 0.9, 0.6), (-9.5, 4.7, 0.6, 0.8), (-9.5, -1.5, 0.6, 0.6), (10.0, 5.5, 0.9, 0.7), (10.0, -0.5, 0.6, 0.6),
                   (22.5, 3.7, 1.4, 0.6), (21.8, 0.5, 1.5, 0.7), (34, 5, 0.6, 0.6), (40.7, 3.6, 1.5, 0.6), (40.7, 0.6, 1.5, 0.6)):
    stack(u, v, x, y, 12.4, 15.7)
# The hall behind the middle, with a round end and a cupola.
H0, H1, HB = -6.3, 7.7, 24.0
front((H0, HB), (H0, R), 12.4, [2.5, 6.6, 10.7], tall, rims=False), front((H1, R), (H1, HB), 12.4, [3.4, 7.5, 11.6], tall, rims=False), S.wall((H1, HB), (H0, HB), FOOT, 12.4, kind="brick", gable=14.1)
m = (H0 + H1) / 2
for a, b in (((H0 - 0.3, HB), (H0 - 0.3, R - 4)), ((H1 + 0.3, R - 4), (H1 + 0.3, HB))):
    S.quad("slate", (*a, 12.35), (*b, 12.35), (m, b[1], 14.15), (m, a[1], 14.15))
S.prism("brick", [(m + 3.6 * math.cos(t), HB + 2.6 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], FOOT, 10.5, cap="lead")
c = (m, 20.0)
S.block("paint", c[0] - 1.9, c[1] - 1.9, c[0] + 1.9, c[1] + 1.9, 13.0, 15.2)
eight8 = lambda r: [(c[0] + r * math.cos(math.pi / 8 + k * math.pi / 4), c[1] + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
S.prism("paint", eight8(1.75), 15.2, 17.2), S.prism("paint", eight8(2.0), 17.2, 17.45, bottom=True)
for k in range(8):
    p, q = np.array(eight8(1.78)[k]), np.array(eight8(1.78)[(k + 1) % 8])
    a, b = p + (q - p) * 0.25, p + (q - p) * 0.75
    a, b = a if k < 8 else b, b
    S.quad("glass", (*a, 15.5), (*b, 15.5), (*b, 16.95), (*a, 16.95))
S.turned([(1.8, 17.45), (1.55, 17.95), (1.0, 18.4), (0.35, 18.65), (0.06, 18.7), (0.05, 20.3), (0, 20.3)], "lead", 16, c)
S.block("iron", c[0] - 0.7, c[1] - 0.03, c[0] + 0.7, c[1] + 0.03, 19.4, 19.55, bottom=True)
# A glass pyramid over the entrance hall, and the pole for the flag.
S.block("paint", -1.9, -3.8, 3.1, 1.2, 12.6, 14.1)
g = [(p[0], p[1], 14.1) for p in box(-1.7, -3.6, 2.9, 1.0)]
for i in range(4):
    S.tri("glass", g[i], g[(i + 1) % 4], (0.6, -1.3, 16.0))
    S.beam("paint", g[i], (0.6, -1.3, 16.0), 0.05, 0.05)
    for t in (1 / 3, 2 / 3):
        p = np.array(g[i]) * (1 - t) + np.array(g[(i + 1) % 4]) * t
        S.beam("paint", tuple(p), (0.6, -1.3, 16.0), 0.03, 0.03)
S.turned([(0.16, 13.5), (0.07, 24.0), (0.14, 24.1), (0, 24.3)], "paint", 8, (0.5, -6.5))
# The portico: six fluted columns in front and one more at each side, on a floor of stone with broad steps.
P, L, K = -16.6, 8.9, 1.5
S.prism("ashlar", box(-L - 0.2, P - 0.3, L + 0.2, F), FOOT, K)
for k in range(8):
    S.block("ashlar", -6.3, P - 0.3 - (k + 1) * 0.36, 6.3, P - 0.3 - k * 0.36, FOOT, K - (k + 1) * K / 9)
for s in (-1, 1):
    u0, u1 = sorted((s * 6.3, s * (L + 0.2)))
    S.block("ashlar", u0, P - 3.0, u1, P - 0.3, FOOT, K + 0.05), S.block("stone", u0 - 0.1, P - 3.1, u1 + 0.1, P - 0.2, K + 0.05, K + 0.2, bottom=True)
    x = (u0 + u1) / 2
    S.turned([(0.6, K + 0.2), (0.6, K + 0.4), (0.25, K + 0.5), (0.2, K + 1.3), (0.4, K + 1.4), (0.4, K + 1.5), (0.1, K + 1.6), (0.1, K + 1.9)], "iron", 10, (x, P - 1.7))
    S.turned([(0.2, K + 1.9), (0.33, K + 2.5), (0.1, K + 2.7)], "lamp", 6, (x, P - 1.7)), S.turned([(0.36, K + 2.5), (0.12, K + 2.85), (0.05, K + 3.1), (0, K + 3.2)], "iron", 6, (x, P - 1.7))
C = 9.6


def column(u, v):
    """A Doric shaft with sixteen flutes."""
    m = 32
    ring = lambda r, z: [(u + r * (1 if k % 2 else 0.93) * math.cos(2 * math.pi * k / m), v + r * (1 if k % 2 else 0.93) * math.sin(2 * math.pi * k / m), z) for k in range(m)]
    a, b = ring(0.82, K), ring(0.64, C - 0.75)
    for k in range(m):
        S.quad("stone", a[k], a[(k + 1) % m], b[(k + 1) % m], b[k])
    S.turned([(0.64, C - 0.75), (0.68, C - 0.65), (0.98, C - 0.32)], "stone", 24, (u, v)), S.block("stone", u - 1.0, v - 1.0, u + 1.0, v + 1.0, C - 0.32, C, bottom=True)


for i in range(6):
    column(-7.8 + i * 3.12, P + 1.0)
for s in (-1, 1):
    column(s * 7.8, P + 4.3), S.block("stone", s * 7.8 - 0.75, F - 0.35, s * 7.8 + 0.75, F, K, C)
S.block("brick", -8.7, P + 0.1, 8.7, F, C, 12.1, bottom=True)
for u in np.arange(-8.4, 8.5, 1.05):
    for t in (-0.14, 0, 0.14):
        S.block("brick", u + t - 0.05, P + 0.02, u + t + 0.05, P + 0.12, C + 0.95, 11.75, bottom=True)
for s in (-1, 1):
    for v in np.arange(P + 0.6, F, 1.05):
        for t in (-0.14, 0, 0.14):
            S.block("brick", s * 8.74 - 0.05, v + t - 0.05, s * 8.74 + 0.05, v + t + 0.05, C + 0.95, 11.75, bottom=True)
for z0, z1, o in ((C + 0.8, C + 0.95, 0.1), (12.05, 12.3, 0.55)):
    S.block("brick", -8.7 - o, P + 0.1 - o, 8.7 + o, F, z0, z1, bottom=True)
S.wall((-8.9, P + 0.15), (8.9, P + 0.15), 12.25, 12.35, kind="brick", gable=13.8)
E1, T1 = 9.3, 14.0
for s in (-1, 1):
    lo, hi = (s * E1, 12.3), (0, T1)
    q = [(lo[0], P - 0.45, lo[1]), (hi[0], P - 0.45, hi[1]), (hi[0], P - 0.45, hi[1] + 0.35), (lo[0], P - 0.45, lo[1] + 0.35)]
    S.quad("brick", *(q[::-1] if s > 0 else q))
    q = [(lo[0], P - 0.45, lo[1]), (hi[0], P - 0.45, hi[1]), (hi[0], P + 0.2, hi[1]), (lo[0], P + 0.2, lo[1])]
    S.quad("brick", *(q if s > 0 else q[::-1]))
    q = [(lo[0], P - 0.45, lo[1] + 0.35), (hi[0], P - 0.45, hi[1] + 0.35), (hi[0], -4.0, hi[1] + 0.35), (lo[0], -4.0, lo[1] + 0.35)]
    S.quad("lead", *(q[::-1] if s < 0 else q))
# The group of figures and arms in the gable.
S.turned([(0.62, 12.5), (0.68, 13.0), (0.5, 13.5), (0, 13.65)], "stone", 12, (0, P + 0.2))
for s in (-1, 1):
    S.turned([(0.42, 12.4), (0.46, 12.9), (0.2, 13.15), (0.2, 13.4), (0, 13.45)], "stone", 9, (s * 1.35, P + 0.15)), S.turned([(0.42, 12.4), (0.4, 12.75), (0, 12.95)], "stone", 9, (s * 2.35, P + 0.15))
# The wall behind the columns: three tall doors and windows over them.
S.wall((-8, F - 0.06), (8, F - 0.06), K, C, [dict(at=8, sill=K + 0.02, wide=2.2, spring=3.6, arch="flat", lights=2, door=True, hood=False)] + windows([2.4, 5.1, 10.9, 13.6], ((2.2, 1.25, 3.0, 4), (7.0, 1.2, 1.7, 3))), kind="brick", deep=0.2)
# The dining hall and kitchens between the wings.
front((-28.4, 28.4), (36.9, 28.4), 5.4, [4 + 5.2 * i for i in range(12)], ((0.8, 1.3, 2.6, 3),), rims=False, bands=False, cornice=0.25, plain=True)
front((36.9, 45.4), (-28.4, 45.4), 5.4, [], (), rims=False, bands=False, cornice=0.25), front((-28.4, 45.4), (-28.4, 28.4), 5.4, [4, 9, 14], ((0.8, 1.3, 2.6, 3),), rims=False, bands=False, cornice=0.25), front((36.9, 28.4), (36.9, 45.4), 5.4, [4, 9, 14], ((0.8, 1.3, 2.6, 3),), rims=False, bands=False, cornice=0.25)
S.quad("lead", *[(*p, 5.35) for p in box(-28.4, 28.4, 36.9, 45.4)])
S.block("brick", -15.8, 35.4, 17.2, 51.0, FOOT, 6.6), ridge(-16.2, 35.2, 17.6, 51.2, 6.6, 10.3, (False, False))
for u, a, b in ((-16.0, 51.0, 35.4), (17.4, 35.4, 51.0)):
    S.wall((u, a), (u, b), 6.5, 6.6, kind="brick", gable=10.2)
# The blocks on both sides: a front house, a passage and three wings, a small house beyond, and colonnades between them.
low = ((1.9, 1.15, 2.4, 3), (6.6, 1.1, 1.7, 3))


def house(u0, v0, u1, v1, top, roof, more=(True,) * 4, step=4.4, plain=True):
    ring = box(u0, v0, u1, v1)
    for i in range(4):
        if more[i]:
            a, b = ring[i], ring[(i + 1) % 4]
            long = math.dist(a, b)
            many = max(1, int((long - 1.5) / step))
            front(a, b, top, [long / 2 + (k - (many - 1) / 2) * step for k in range(many)], low, rims=i == 0 and not plain, cornice=0.35)
    S.quad("lead", *[(*p, top - 0.06) for p in ring])
    ridge(u0 + 0.05, v0 + 0.05, u1 - 0.05, v1 - 0.05, top, roof)


for u0, v0, s in ((-108.8, 19.2, -1), (80.2, 20.7, 1)):
    c, dv = u0 + 14.7, v0 - 19.2
    house(u0, v0, u0 + 29.4, 33.0 + dv, SIDE, 13.9, plain=False)
    house(c - 9, 32.8 + dv, c + 9, 52 + dv, SIDE - 0.3, 12.3, (False, True, False, True))
    house(c - 29.2, 51.4 + dv, c + 29.4, 65 + dv, 9.8, 12.8)
    for x0, x1 in ((-29.2, -16.6), (-6.2, 5.8), (16.8, 29.4)):
        house(c + x0, 64.8 + dv, c + x1, 86.3 + dv, 9.8, 11.9, (False, True, True, True))
    for u, v in ((c - 6, v0 + 5), (c + 6, v0 + 5), (c - 6, 45 + dv), (c + 6, 45 + dv)):
        stack(u, v, 0.8, 0.6, 11, 14.8)
    o = c + s * 36.4
    house(o - 7.9, 15.6 + dv * 1.4, o + 7.9, 30.5 + dv * 1.4, SIDE, 13.9, plain=False)
    stack(o - 1.6, 23.5 + dv, 0.6, 1.0, 12.5, 15.4), stack(o + 1.6, 23.5 + dv, 0.6, 1.0, 12.5, 15.4)
    for x0, x1 in (sorted((s * W, c - s * 14.7)), sorted((c + s * 14.7, o - s * 7.9))):
        S.wall((x0, v0 + 5), (x1, v0 + 5), FOOT, 6.4, kind="brick"), S.block("brick", x0, v0 + 1, x1, v0 + 5.2, 5.9, 6.9, bottom=True, cap="lead"), S.block("stone", x0, v0 + 0.8, x1, v0 + 5.2, 6.85, 7.1, bottom=True), S.block("ashlar", x0, v0 + 0.8, x1, v0 + 5.2, FOOT, 0.35)
        many = max(3, round((x1 - x0) / 2.3))
        for k in range(many):
            S.turned([(0.4, 0.35), (0.4, 0.5), (0.33, 0.6), (0.28, 5.4), (0.42, 5.65), (0.42, 5.9)], "stone", 14, (x0 + (k + 0.5) * (x1 - x0) / many, v0 + 1.5))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
