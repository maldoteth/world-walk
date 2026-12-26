"""The Royal Pavilion in Brighton, as John Nash finished it in 1823. Plan, domes, tent roofs and heights are measured in the national laser scan.

u runs north along the building and v runs west, both from the middle of the great dome, so the garden front on the Old Steine has v below zero. Heights are above the lawn.
How many windows and minarets there are, and their patterns, are estimates.
"""
import math, sys
from gothic import Stone

TURN = 65
S = Stone()
P, R = "stone", "paint"
COLORS = {"stone": "#d9caa6", "paint": "#e3dcc6", "copper": "#a9b9a4", "ashlar": "#e6dabb", "lead": "#a39f94", "gold": "#cfae5e"}


def light(at, sill, wide, spring, arch="point", **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch=arch, stone="ashlar", **{"hood": False, "lights": 2, "bar": 0.1, "panels": False, **k})


def bow(u, v, r, top, sides, rows, wide):
    """A round bay with a window in each facet."""
    at = lambda k: (u + r * math.cos(2 * math.pi * k / sides), v + r * math.sin(2 * math.pi * k / sides))
    for k in range(sides):
        a, b = at(k), at(k + 1)
        long = math.dist(a, b)
        S.wall(a, b, 0, top, [light(long / 2, z, wide, h, transoms=[0.55]) for z, h in rows], kind=P, deep=0.3, strings=[(4.7, 0.3, 0.24), (top - 0.15, 0.3, 0.26), (0.5, 0.4, 0.14)])
        S.crest(a, b, top, P, 0.55, 0.9)


def minaret(u, v, low, high, r=0.62):
    """A slim tower with a gallery and a small onion on top."""
    t = high - low
    S.turned([(r * 1.35, low), (r * 1.35, low + 0.7), (r, low + 0.9), (r * 0.82, low + t * 0.66), (r * 1.5, low + t * 0.70), (r * 1.6, low + t * 0.72), (r * 1.6, low + t * 0.745), (r * 0.75, low + t * 0.75), (r * 0.75, low + t * 0.84), (r * 1.05, low + t * 0.85)], P, 12, (u, v))
    for k in range(1, 4):
        z = low + 0.9 + (t * 0.66 - 0.9) * k / 4
        S.turned([(r * 0.95, z - 0.1), (r * 1.12, z), (r * 0.95, z + 0.1)], P, 12, (u, v))
    S.onion((u, v), r * 1.08, low + t * 0.85, t * 0.15, R, 14)


def ribs(at, r, low, tall, count):
    """Raised ribs on an onion dome."""
    shape = [(0.8, 0), (0.93, 0.07), (1.0, 0.18), (0.985, 0.28), (0.9, 0.4), (0.74, 0.52), (0.54, 0.63), (0.35, 0.73), (0.2, 0.82)]
    for k in range(count):
        a = 2 * math.pi * (k + 0.5) / count
        c, s = math.cos(a), math.sin(a)
        w = r * 0.022 + 0.02
        for (r0, z0), (r1, z1) in zip(shape, shape[1:]):
            p, q = r * r0 * 1.02 + 0.03, r * r1 * 1.02 + 0.03
            f = [(at[0] + p * c + s * w, at[1] + p * s - c * w, low + tall * z0), (at[0] + p * c - s * w, at[1] + p * s + c * w, low + tall * z0), (at[0] + q * c - s * w, at[1] + q * s + c * w, low + tall * z1), (at[0] + q * c + s * w, at[1] + q * s - c * w, low + tall * z1)]
            S.quad("ashlar", *f)


def drum(at, r, low, high, count):
    """The ring of small arched windows under a dome."""
    S.turned([(r * 1.1, low), (r * 1.1, low + 0.25), (r, low + 0.3), (r, high - 0.25), (r * 1.1, high - 0.2), (r * 1.1, high)], P, count * 2, at)
    for k in range(count):
        a = 2 * math.pi * (k + 0.5) / count
        c, s = math.cos(a), math.sin(a)
        w, q = math.pi * r / count * 0.62, r * 1.012
        put = lambda x, z: (at[0] + q * c - s * x, at[1] + q * s + c * x, z)
        h = high - low - 0.7
        shape = [(-w, 0), (w, 0), (w, h * 0.55), (w * 0.6, h * 0.8), (0, h), (-w * 0.6, h * 0.8), (-w, h * 0.55)]
        pts = [put(x, low + 0.4 + z) for x, z in shape]
        for i in range(1, len(pts) - 1):
            S.tri("glass", pts[0], pts[i], pts[i + 1])


def veranda(u0, u1, v, back, top):
    """The open arcade along the garden front, with its pierced stone screens."""
    n = max(1, round((u1 - u0) / 2.4))
    w = (u1 - u0) / n
    S.wall((u0, v), (u1, v), 0, top, [light(w * (k + 0.5), 0.15, w - 0.55, 2.3, lights=1) for k in range(n)], kind=P, deep=1.6, strings=[(top - 0.15, 0.3, 0.3)])
    for k in range(n + 1):
        u = u0 + w * k
        S.turned([(0.34, 0), (0.34, 0.6), (0.2, 0.7), (0.2, 3.1), (0.36, 3.4), (0.36, 3.6)], "ashlar", 8, (u, v - 0.12))
    S.quad("lead", (u0, v, top), (u1, v, top), (u1, back, top + 0.5), (u0, back, top + 0.5))
    S.crest((u0, v), (u1, v), top, P, 0.55, 0.7)


def tent(u, v, half, walls, eaves, top, tip):
    """The Banqueting Room and the Music Room: a square block under a roof like a tent."""
    c = [(u - half, v - half), (u + half, v - half), (u + half, v + half), (u - half, v + half)]
    for a, b in zip(c, c[1:] + c[:1]):
        S.wall(a, b, 0, walls, [light(half * 2 * t, 0.6, 2.0, 4.0, lights=3, transoms=[0.6]) for t in (0.2, 0.5, 0.8)] + [light(half * 2 * t, 7.0, 1.0, 1.0) for t in (0.2, 0.35, 0.5, 0.65, 0.8)],
               kind=P, deep=0.45, strings=[(0.5, 0.4, 0.16), (6.4, 0.3, 0.24), (walls - 0.15, 0.36, 0.34)])
        S.crest(a, b, walls, P, 0.8, 1.2)
    # The roof sweeps in like cloth, first from the square and then round.
    n, m = 14, 32
    def spot(k, i):
        t = k / n
        a = 2 * math.pi * i / m + math.pi / 4
        x, y = math.cos(a), math.sin(a)
        sq = 1 / max(abs(x), abs(y))
        r = (half - 0.5) * ((1 - t) ** 1.75 * 0.93 + 0.07) * (sq * (1 - t) ** 1.4 + (1 - (1 - t) ** 1.4))
        return (u + r * x, v + r * y, eaves + (top - eaves) * (1 - (1 - t) ** 1.15))
    for k in range(n):
        for i in range(m):
            S.quad(R if i % 4 < 2 else "ashlar", spot(k, i), spot(k, i + 1), spot(k + 1, i + 1), spot(k + 1, i))
    S.turned([(0.62, top - 0.1), (0.95, top + 0.2), (0.95, top + 0.5), (0.5, top + 0.6)], P, 12, (u, v))
    S.onion((u, v), 0.95, top + 0.6, (tip - top) * 0.55, R, 16)


def small_dome(u, v, r, low, tall):
    drum((u, v), r * 0.86, low, low + 1.1, 10)
    S.onion((u, v), r, low + 1.1, tall, R, 30)
    ribs((u, v), r, low + 1.1, tall, 12)


# The long two-storey range.
W0, W1, V0, V1, TOP = -26.4, 26.4, -1.6, 21.0, 8.6
for a, b in (((W0, V0), (W1, V0)), ((W1, V1), (W0, V1))):
    n = 17
    S.wall(a, b, 0, TOP, [light(52.8 * (k + 0.5) / n, z, 1.25, h, lights=2) for k in range(n) for z, h in ((0.9, 2.3), (5.3, 1.6))], kind=P, deep=0.35, strings=[(4.6, 0.3, 0.2), (TOP - 0.15, 0.32, 0.28)])
    S.crest(a, b, TOP, P, 0.7, 1.0)
S.quad("lead", (W0, V0, TOP - 0.1), (W1, V0, TOP - 0.1), (W1, V1, TOP - 0.1), (W0, V1, TOP - 0.1))
for v in (4.5, 10, 15.5):
    S.ridge((W0 + 0.5, v), (W1 - 0.5, v), 2.3, TOP - 0.1, TOP + 0.75, "slate")
# The garden front: the Saloon's great bow in the middle, two smaller bows on each side and arcades between.
bow(0, 0, 6.5, 9.4, 14, [(0.6, 2.9), (5.4, 2.1)], 1.7)
S.turned([(6.4, 9.3), (5.6, 9.5), (5.6, 9.9)], "lead", 28)
drum((0, 0), 5.0, 9.8, 13.6, 16)
S.onion((0, 0), 5.7, 13.6, 8.6, R, 48)
ribs((0, 0), 5.7, 13.6, 8.6, 16)
S.turned([(0.42, 21.6), (0.75, 22.2), (0.75, 22.6), (0.3, 23.2), (0.5, 23.9), (0.14, 24.6), (0, 26.6)], "gold", 12)
for s in (1, -1):
    for u in (11.3, 21.2):
        bow(s * u, -0.4, 3.0, 8.9, 10, [(0.6, 2.8), (5.3, 1.9)], 1.15)
        small_dome(s * u, -0.4, 2.75, 8.9, 4.4)
    for u0, u1 in ((6.0, 8.6), (14.0, 18.5), (23.9, 26.4)):
        a, b = sorted((s * u0, s * u1))
        veranda(a, b, -4.6, V0, 4.7)
for u, v in ((-6.4, 5.6), (6.4, 5.6), (-6.1, -2.4), (6.1, -2.4)):
    minaret(u, v, 8.6, 20.4)
tent(-35.0, 4.2, 8.7, 9.9, 10.1, 17.6, 22.6)
tent(35.0, 4.2, 8.7, 9.9, 10.1, 17.6, 24.0)
for u in (-43.3, -26.7, 26.7, 43.3):
    minaret(u, -4.1, 9.0, 20.0)
for u in (-43.3, 43.3):
    minaret(u, 12.5, 9.0, 20.0)
# The entrance side: the hall's square tower, the porch with its dome, and four turrets.
for a, b in (((5.2, 12), (5.2, 22)), ((5.2, 22), (-5.2, 22)), ((-5.2, 22), (-5.2, 12)), ((-5.2, 12), (5.2, 12))):
    long = math.dist(a, b)
    S.wall(a, b, 0, 12.0, [light(long * t, z, 1.3, h) for t in (0.22, 0.5, 0.78) for z, h in ((0.9, 2.4), (5.2, 1.7), (9.2, 1.0))], kind=P, deep=0.35, strings=[(8.5, 0.3, 0.24), (11.85, 0.32, 0.28)])
    S.crest(a, b, 12.0, P, 0.7, 1.0)
S.block("lead", -5, 12.2, 5, 21.8, 11.7, 12.05)
for u in (-5, 5):
    for v in (12.3, 21.8):
        minaret(u, v, 11.6, 15.4, 0.4)
S.block(P, -4.6, 22, 4.6, 27.6, 0, 4.9, cap="lead")
S.crest((4.6, 27.6), (-4.6, 27.6), 4.9, P, 0.6, 0.7)
for a, b in (((3.4, 30.8), (3.4, 37.4)), ((3.4, 37.4), (-3.4, 37.4)), ((-3.4, 37.4), (-3.4, 30.8)), ((-3.4, 30.8), (3.4, 30.8))):
    S.wall(a, b, 0, 5.8, [light(math.dist(a, b) / 2, 0.1, 3.4, 2.4, lights=1, glass="wood")], kind=P, deep=0.9, strings=[(5.6, 0.32, 0.28)])
    S.crest(a, b, 5.8, P, 0.6, 0.8)
S.block(P, -2.4, 27.6, 2.4, 30.8, 0, 4.4, cap="lead")
S.block("lead", -3.2, 31, 3.2, 37.2, 5.5, 5.85)
small_dome(0, 34.1, 2.5, 5.8, 3.9)
for u in (-3.2, 3.2):
    for v in (31.0, 37.2):
        minaret(u, v, 0, 9.4, 0.42)
# The two wings toward the entrance, and the block at the north end.
S.block(P, -26.4, 21, -16.8, 29.6, 0, 8.4, cap="lead")
S.block(P, 16.8, 21, 24.0, 29.6, 0, 8.4, cap="lead")
S.block(P, 24.0, 21, 47.4, 24.6, 0, 8.4, cap="lead")
S.block(P, 26.4, 12.9, 47.4, 21, 0, 8.5, cap="lead")
S.block("lead", 24.0, 24.6, 47.0, 29.2, 0, 4.4)
S.block(P, 43.7, 2.0, 54.6, 29.0, 0, 8.7, cap="lead")
S.block(P, -26.4, 13, -26.0, 21, 0, 8.4)
for a, b in (((54.6, 2.0), (54.6, 29.0)), ((54.6, 29.0), (47.4, 29.0)), ((24.0, 29.6), (16.8, 29.6)), ((-16.8, 29.6), (-26.4, 29.6)), ((-16.8, 21), (-16.8, 29.6)), ((16.8, 29.6), (16.8, 21)), ((47.4, 24.7), (24.0, 24.7)), ((43.7, 2.0), (54.6, 2.0))):
    long = math.dist(a, b)
    n = max(1, round(long / 2.7))
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    out = (d[1] * 0.12, -d[0] * 0.12)
    p, q = (a[0] + out[0], a[1] + out[1]), (b[0] + out[0], b[1] + out[1])
    S.wall(p, q, 0, 8.7, [light(long * (k + 0.5) / n, z, 1.2, h) for k in range(n) for z, h in ((0.9, 2.3), (5.2, 1.6))], kind=P, deep=0.35, strings=[(4.6, 0.3, 0.2), (8.5, 0.32, 0.28)])
    S.crest(p, q, 8.7, P, 0.7, 1.0)
for u, v in ((49.6, 4.4), (50.2, 26.4), (20.2, 26.4), (-20.4, 26.6)):
    small_dome(u, v, 2.35, 8.7, 4.1)
    for du in (-3.0, 3.0):
        for dv in (-2.7, 2.7):
            minaret(u + du, v + dv, 8.5, 13.6, 0.34)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
