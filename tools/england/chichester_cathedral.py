"""Chichester Cathedral and its separate bell tower. Plan, ridges, eaves and towers are measured in the national laser scan, except around the choir, where the scan saw scaffolding.
There, the aisles follow the nave's. The spire's height, 84.4 meters, is the cathedral's own figure.

u runs east along the nave, v runs north, both from the middle of the crossing. Heights are above the lawn. Window patterns follow each part's own period.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -5
S = Stone()
COLORS = {"ashlar": "#b4a98f", "lead": "#a5a298", "copper": "#9db3a2"}


def norman(at, sill, wide, spring, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="round", **k)


def gothic(at, sill, wide, spring, lights=3, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, bar=0.15, **k)


def sides(m, u0, u1, half, s):
    """The two ends of a wall along the church, `half` meters from its axis at v = m, so that it is seen from outside."""
    v = m + s * half
    return ((u1, v), (u0, v)) if s > 0 else ((u0, v), (u1, v))


def turret(u, v, r, low, shaft, tip, sides=8, small=0.16):
    ring = lambda q: [(u + q * math.cos(math.pi / sides + 2 * math.pi * k / sides), v + q * math.sin(math.pi / sides + 2 * math.pi * k / sides)) for k in range(sides)]
    S.prism("ashlar", ring(r), low, shaft)
    S.prism("ashlar", ring(r * 1.14), shaft, shaft + 0.4)
    S.cone("ashlar", ring(r * 0.95), shaft + 0.4, (u, v, tip))
    for x, y in ring(r * 1.02):
        S.pinnacle(x, y, shaft + 0.3, shaft + 0.3 + (tip - shaft) * 0.32, small)


def block(u0, v0, u1, v1, low, high, windows, strings=(), roof="lead", **k):
    """Four walls of a tower or a plain room. `windows` gives the openings for a wall of a certain length."""
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
        S.wall(a, b, low, high, windows(math.dist(a, b)), strings=strings, **{"deep": 0.7, **k})
    if roof:
        S.block(roof, u0 + 0.3, v0 + 0.3, u1 - 0.3, v1 - 0.3, high - 0.3, high + 0.05)


def body(m, u0, u1, count, inner, outer, eaves, ridge):
    """Nave or choir: clerestory, inner aisle with a leaning roof and, on the nave, chapels outside it with their own gables."""
    step = (u1 - u0) / count
    mids = [u0 + step * (k + 0.5) for k in range(count)]
    for s in (1, -1):
        a, b = sides(m, u0, u1, inner, s)
        S.wall(a, b, 12, eaves, [w for q in mids for w in (norman(abs(q - a[0]), 15.6, 1.5, 2.2), norman(abs(q - a[0]) - 1.5, 15.9, 0.8, 1.2, glass="ashlar", hood=False), norman(abs(q - a[0]) + 1.5, 15.9, 0.8, 1.2, glass="ashlar", hood=False))],
               strings=[(15.0, 0.24, 0.16), (eaves - 0.4, 0.3, 0.24)], deep=0.6)
        S.parapet(a, b, eaves, eaves + 0.9)
        a, b = sides(m, u0, u1, outer, s)
        S.wall(a, b, 0, 9.2, [gothic(abs(q - a[0]), 2.7, 2.9, 3.0) for q in mids], strings=[(0.9, 0.35, 0.22), (2.2, 0.22, 0.14), (8.7, 0.28, 0.22)], deep=0.7)
        S.parapet(a, b, 9.2, 10.1)
        S.lean(a, b, outer - inner, 9.4, 14.2)
        for k in range(count + 1):
            u = u0 + step * k
            S.buttress((u, m + s * outer), (0, s), [(1.7, 4.8), (1.1, 8.2)], 1.05)
            S.pinnacle(u, m + s * (outer + 0.3), 8.6, 12.6, 0.42)
            S.flyer((u, m + s * outer, 10.2), (u, m + s * inner, 17.4), 0.6, 0.7, 1.6)
            S.buttress((u, m + s * inner), (0, s), [(0.4, eaves - 0.8)], 0.8)
    S.ridge((u0, m), (u1, m), inner - 0.2, eaves + 0.1, ridge)


NAVE, CHOIR = -0.8, -3.4
body(NAVE, -46.4, -7.4, 7, 6.6, 15.6, 20.2, 26.0)
body(CHOIR, 7.4, 38.6, 6, 6.4, 13.4, 20.6, 26.4)
# West front: two square towers, the great window between them and the porch.
S.ridge((-56, NAVE), (-46, NAVE), 6.2, 20.3, 26.0)
belfry = lambda long: [norman(long * t, 20.8, 1.5, 2.6, lights=2, bar=0.2, glass="wood", panels=False) for t in (0.3, 0.7)] + [norman(long / 2, 13.6, 1.7, 2.8), gothic(long / 2, 3.2, 2.4, 3.6, 2)]
for v0, v1, top in ((-14.6, -5.0, 27.4), (3.9, 14.6, 28.2)):
    block(-56.6, v0, -46.4, v1, 0, top, belfry, [(0.9, 0.4, 0.24), (11.8, 0.3, 0.2), (19.4, 0.3, 0.2), (top - 0.6, 0.34, 0.26)])
    for a, b in (((-56.6, v0), (-46.4, v0)), ((-46.4, v0), (-46.4, v1)), ((-46.4, v1), (-56.6, v1)), ((-56.6, v1), (-56.6, v0))):
        S.parapet(a, b, top, top + 1.2, 0.45, notch=1.8)
    for u, du in ((-55.9, -1), (-47.1, 1)):
        for v, dv in ((v0 + 0.7, -1), (v1 - 0.7, 1)):
            S.buttress((u, v - dv * 0.7 + dv * 1.4 / 2), (0, dv), [(1.3, 9.0), (0.8, 18.0), (0.4, top - 1)], 1.3)
            S.buttress((u - du * 0.7 + du * 1.4 / 2, v), (du, 0), [(1.3, 9.0), (0.8, 18.0), (0.4, top - 1)], 1.3)
S.wall((-56.2, 4.0), (-56.2, -5.0), 0, 20.6, [gothic(4.5, 10.4, 5.4, 4.6, 5, major=0), gothic(4.5, 0.05, 2.6, 2.6, door=True)], gable=26.4, strings=[(9.6, 0.3, 0.22), (20.2, 0.3, 0.22)], deep=0.9)
S.wall((-61.8, 2.9), (-61.8, -4.1), 0, 7.4, [dict(at=3.5, sill=0.05, wide=3.4, spring=3.0, arch="point", door=True)], gable=11.4, strings=[(0.9, 0.35, 0.22)], deep=2.2)
S.wall((-61.8, -4.1), (-56.4, -4.1), 0, 7.4, [gothic(2.7, 2.2, 1.7, 2.2, 2)])
S.wall((-56.4, 2.9), (-61.8, 2.9), 0, 7.4, [gothic(2.7, 2.2, 1.7, 2.2, 2)])
S.ridge((-61.6, -0.6), (-56.4, -0.6), 3.4, 7.5, 11.2)
for v in (-4.1, 2.9):
    S.buttress((-61.8, v), (-1, 0), [(1.0, 5.4)], 1.0)
# The crossing tower and the spire.
block(-6.7, -7.5, 6.7, 5.9, 20, 40.8, lambda long: [gothic(long * t, 30.6, 2.7, 4.6, 2, glass="wood", transoms=[0.55]) for t in (0.29, 0.71)] + [norman(long * (k + 0.5) / 6, 26.6, 0.9, 1.3, glass="ashlar", hood=False) for k in range(6)], [(25.6, 0.3, 0.2), (29.4, 0.34, 0.24), (39.9, 0.4, 0.3)])
for a, b in (((-6.7, -7.5), (6.7, -7.5)), ((6.7, -7.5), (6.7, 5.9)), ((6.7, 5.9), (-6.7, 5.9)), ((-6.7, 5.9), (-6.7, -7.5))):
    S.parapet(a, b, 40.8, 42.4, 0.45, pierced=True)
X, Y = 0.0, -0.8
ring = lambda r, z: [(X + r * math.cos(math.pi / 8 + math.pi / 4 * k), Y + r * math.sin(math.pi / 8 + math.pi / 4 * k), z) for k in range(8)]
BASE, TIP, R = 41.0, 83.2, 6.5
at = lambda z: R * (TIP - z) / (TIP - BASE) + 0.12 * (z - BASE) / (TIP - BASE)
levels = [41.0, 53.6, 53.9, 55.6, 55.9, 66.2, 66.5, 68.0, 68.3, 83.2]
for k, (z0, z1) in enumerate(zip(levels, levels[1:])):
    # Two bands of panels stand out a little from the plain faces.
    more = 0.16 if k in (2, 6) else 0
    a, b = ring(at(z0) + more, z0), ring(at(z1) + more, z1)
    for i in range(8):
        S.quad("ashlar", a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i])
    if more:
        for z, up in ((z0, -1), (z1, 1)):
            p, q = ring(at(z), z), ring(at(z) + more, z)
            for i in range(8):
                j = (i + 1) % 8
                f = (p[i], q[i], q[j], p[j])
                S.quad("ashlar", *(f if up > 0 else f[::-1]))
        for i in range(8):
            for t in np.arange(1, 5) / 5:
                p, q = [np.array(a[i]) * (1 - t) + np.array(a[(i + 1) % 8]) * t, np.array(b[i]) * (1 - t) + np.array(b[(i + 1) % 8]) * t]
                S.tri("wood", tuple(p + np.array([(p[0] - X), (p[1] - Y), 0]) * 0.012 - np.array([0, 0, 0])), tuple(q + np.array([(q[0] - X), (q[1] - Y), 0]) * 0.012), tuple((p + q) / 2 + np.array([(q[1] - Y), -(q[0] - X), 0]) * 0.05 + np.array([(q[0] - X), (q[1] - Y), 0]) * 0.012))
for i in range(8):
    # A roll on each corner of the spire.
    a, b = np.array(ring(at(BASE) + 0.02, BASE)[i]), np.array(ring(at(TIP), TIP)[i])
    out = np.array([a[0] - X, a[1] - Y, 0]) / math.hypot(a[0] - X, a[1] - Y)
    side = np.array([-out[1], out[0], 0]) * 0.13
    S.quad("ashlar", tuple(a - side), tuple(a + out * 0.2), tuple(b + out * 0.1), tuple(b - side * 0.3))
    S.quad("ashlar", tuple(a + out * 0.2), tuple(a + side), tuple(b + side * 0.3), tuple(b + out * 0.1))
S.turned([(0.16, 82.8), (0.34, 83.3), (0.34, 83.6), (0.08, 84.0), (0.05, 84.4)], "gold", 10, (X, Y))
for i in range(4):
    # A gabled light on each main face, and a turret on each corner of the tower.
    a = math.pi / 2 * i
    c, s = math.cos(a), math.sin(a)
    r = at(42.4) * math.cos(math.pi / 8)
    put = lambda x, y, z: (X + c * x - s * y, Y + s * x + c * y, z)
    f = [put(r + 0.5, -1.1, 41.6), put(r + 0.5, 1.1, 41.6), put(r + 0.5, 1.1, 45.6), put(r + 0.5, 0, 48.0), put(r + 0.5, -1.1, 45.6)]
    for k in range(1, 4):
        S.tri("ashlar", f[0], f[k], f[k + 1])
    for y in (-0.42, 0.42):
        S.quad("wood", put(r + 0.53, y - 0.3, 42.2), put(r + 0.53, y + 0.3, 42.2), put(r + 0.53, y + 0.3, 45.2), put(r + 0.53, y - 0.3, 45.2))
    back = lambda p, q: (*(np.array(p[:2]) - np.array([c, s]) * q), p[2])
    for p, q in ((f[1], f[2]), (f[2], f[3]), (f[3], f[4]), (f[4], f[0])):
        S.quad("ashlar", p, back(p, 1.6), back(q, 1.9), q)
for u in (-6.3, 6.3):
    for v in (-7.1, 5.5):
        turret(u, v, 1.0, 38, 44.0, 49.6)
# Transepts.
for s, end in ((-1, -23.6), (1, 19.6)):
    a, b = (-7.5, 5.9) if s > 0 else (-23.6, -7.5)
    a, b = (5.9, 19.6) if s > 0 else (-23.6, -7.5)
    S.wall((-7.9, b), (-7.9, a), 0, 20.8, [norman((b - a) * t, 14.6, 1.6, 2.6) for t in (0.3, 0.7)] + [gothic((b - a) / 2, 3.4, 3.0, 4.0)], strings=[(0.9, 0.35, 0.22), (13.6, 0.26, 0.18), (20.3, 0.3, 0.24)], deep=0.7)
    S.wall((7.7, a), (7.7, b), 0, 20.8, [norman((b - a) * t, 14.6, 1.6, 2.6) for t in (0.3, 0.7)] + [gothic((b - a) / 2, 3.4, 3.0, 4.0)], strings=[(0.9, 0.35, 0.22), (13.6, 0.26, 0.18), (20.3, 0.3, 0.24)], deep=0.7)
    S.parapet((-7.9, b), (-7.9, a), 20.8, 21.7)
    S.parapet((7.7, a), (7.7, b), 20.8, 21.7)
    S.ridge((-0.1, 0), (-0.1, end - s * 0.5), 7.6, 20.9, 26.3)
    f, g = ((7.7, end), (-7.9, end)) if s > 0 else ((-7.9, end), (7.7, end))
    S.wall(f, g, 0, 21.0, [gothic(7.8, 6.2 if s < 0 else 12.0, 7.4 if s < 0 else 4.0, 5.2 if s < 0 else 3.0, 7 if s < 0 else 3, major=0), dict(at=7.8, sill=20.2, wide=2.6, spring=1.3, arch="round", lights=4, bar=0.12)], gable=26.9, strings=[(0.9, 0.35, 0.22), (5.4, 0.26, 0.18)], deep=0.85)
    S.wall(g if s > 0 else (7.7, end + 0.7), f if s > 0 else (-7.9, end + 0.7), 20.5, 21.0, gable=26.9) if s < 0 else S.wall((-7.9, end - 0.7), (7.7, end - 0.7), 20.5, 21.0, gable=26.9)
    for u in (-7.3, 7.1):
        S.buttress((u, end), (0, s), [(1.7, 8.0), (1.1, 15.0), (0.6, 19.4)], 1.4)
        turret(u, end - s * 0.4, 0.8, 19.0, 23.6, 27.8, small=0.12)
# The library chapel beyond the north transept.
block(-7.6, 19.6, 8.0, 26.4, 0, 16.8, lambda long: [gothic(long * t, 3.0, 2.6, 4.0) for t in ((0.27, 0.73) if long > 10 else (0.5,))] + [gothic(long * t, 11.4, 1.6, 2.0, 2) for t in ((0.27, 0.73) if long > 10 else (0.5,))], [(0.9, 0.35, 0.22), (10.4, 0.28, 0.2), (16.4, 0.3, 0.24)])
S.lean((8.0, 26.2), (-7.6, 26.2), 6.6, 16.9, 20.0)
# Sacristy and chapter house in the corner of the south transept.
block(-18.6, -19.6, -7.9, -8.0, 0, 14.4, lambda long: [gothic(long / 2, 3.0, 2.8, 3.4)] + [gothic(long * t, 10.0, 1.4, 1.6, 2) for t in (0.3, 0.7)], [(0.9, 0.35, 0.22), (8.6, 0.28, 0.2), (14.0, 0.3, 0.24)])
# The east end with its rose window over three lancets, and the Lady Chapel.
M = CHOIR
S.wall((38.6, M - 6.4), (38.6, M + 6.4), 8, 21.0, [dict(at=6.4 + d, sill=11.6, wide=1.3, spring=4.2 + (0.9 if d == 0 else 0), arch="tall") for d in (-2.4, 0, 2.4)] + [dict(at=6.4, sill=19.2, wide=3.6, spring=1.8, arch="round", lights=6, bar=0.13)], gable=26.8, strings=[(11.0, 0.26, 0.18), (18.6, 0.26, 0.18)], deep=0.8)
S.wall((38.6, M - 13.4), (38.6, M + 13.4), 0, 9.6, [norman(3.4, 2.8, 2.2, 3.0), norman(23.4, 2.8, 2.2, 3.0)], gable=[(26.8, 9.6), (19.8, 14.4), (7.0, 14.4), (0, 9.6)], strings=[(0.9, 0.35, 0.22)])
for s in (1, -1):
    turret(38.2, M + s * 6.4, 1.05, 8, 24.0, 30.0)
    turret(38.0, M + s * 13.2, 0.8, 0, 11.4, 15.6, small=0.12)
    a, b = sides(M - 0.4, 38.6, 62.8, 4.7, s)
    S.wall(a, b, 0, 7.8, [gothic(24.2 * (k + 0.5) / 4, 2.0, 2.9, 2.7) for k in range(4)], strings=[(0.8, 0.3, 0.2), (7.4, 0.28, 0.2)], deep=0.6)
    S.parapet(a, b, 7.8, 8.6)
    for k in range(5):
        S.buttress((38.9 + 23.5 * k / 4, M - 0.4 + s * 4.7), (0, s), [(1.2, 4.4), (0.7, 7.0)], 0.9)
S.wall((62.8, M - 5.1), (62.8, M + 4.3), 0, 8.0, [gothic(4.7, 2.2, 5.0, 3.0, 5, major=0)], gable=12.4, strings=[(0.8, 0.3, 0.2)], deep=0.7)
S.ridge((38.6, M - 0.4), (62.6, M - 0.4), 4.5, 7.9, 12.0)
# The bell tower, the only one of its kind that still stands beside an English cathedral.
u0, u1, v0, v1 = -51.6, -38.6, 30.6, 43.6
rows = lambda long: [gothic(long * t, 15.0, 1.9, 3.2, 2, glass="wood") for t in (0.3, 0.7)] + [gothic(long / 2, 6.6, 1.5, 2.4, 2)]
block(u0, v0, u1, v1, 0, 22.4, rows, [(1.0, 0.4, 0.26), (5.2, 0.3, 0.2), (13.4, 0.3, 0.2), (21.8, 0.36, 0.28)], deep=0.9)
for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
    S.parapet(a, b, 22.4, 23.6, 0.45, notch=1.6)
mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
eight = [(mu + 5.9 * math.cos(math.pi / 8 + math.pi / 4 * k), mv + 5.9 * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
for a, b in zip(eight, eight[1:] + eight[:1]):
    long = math.dist(a, b)
    S.wall(a, b, 22, 31.6, [gothic(long / 2, 24.2, 2.0, 3.6, 2, glass="wood", transoms=[0.5])], strings=[(31.1, 0.32, 0.26)], deep=0.6)
    S.parapet(a, b, 31.6, 33.0, 0.4, notch=1.2)
S.prism("lead", eight, 31.3, 31.7)
for u in (u0 + 1.3, u1 - 1.3):
    for v in (v0 + 1.3, v1 - 1.3):
        S.prism("ashlar", [(u - 1.3, v - 1.3), (u + 1.3, v - 1.3), (u + 1.3, v + 1.3), (u - 1.3, v + 1.3)], 22, 32.4)
        S.cone("ashlar", [(u - 1.4, v - 1.4), (u + 1.4, v - 1.4), (u + 1.4, v + 1.4), (u - 1.4, v + 1.4)], 32.4, (u, v, 34.4))
        for x, dx in ((u0, -1), (u1, 1)):
            pass
for u, du in ((u0, -1), (u1, 1)):
    for v, dv in ((v0, -1), (v1, 1)):
        S.buttress((u - du * 0.8, v), (0, dv), [(1.5, 8.0), (1.0, 16.0), (0.5, 21.0)], 1.6)
        S.buttress((u, v - dv * 0.8), (du, 0), [(1.5, 8.0), (1.0, 16.0), (0.5, 21.0)], 1.6)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
