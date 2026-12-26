"""Herstmonceux Castle, begun in 1441 as one of the first great brick buildings in England: four ranges around a courtyard, towers along every side, and a gatehouse with two drum towers over the bridge and the moat.
The plan and all heights come from the national laser scan. The windows, the machicolations, the strings, the chimneys and the arches of the bridge follow openly licensed photos on Wikimedia Commons.

u runs along the entrance front to the east and v to the north, from the middle of the courtyard. Heights are above the courtyard, which lies 13 m above the sea and 3.5 m above the gardens around the castle.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -7
S = Stone()
COLORS = {"brick": "#a2614a", "brick old": "#8f5a48", "ashlar": "#cfc4a6", "stone": "#a2917d", "tile": "#8b4d3a", "lead": "#8f9190", "glass": "#2d3439", "wood": "#4a3728", "paint yew": "#33472a", "paint": "#e6e2d6", "paint red": "#a8322c", "metal": "#5c5e5e"}
FOOT, WALK = -4.8, 9.4
W, E, N, D = -27.7, 28.6, 30.0, -29.7
OCT = lambda r, k, at, m=8: (at[0] + r * math.cos(2 * math.pi * (k + 0.5) / m), at[1] + r * math.sin(2 * math.pi * (k + 0.5) / m))


def win(at, sill, tall, lights=2, wide=None, rows=1, **more):
    return dict(at=at, sill=sill, wide=wide or 0.62 * lights, spring=tall, arch="flat", stone="ashlar", lights=lights, rows=rows, bar=0.06, hood=False, **more)


def slit(at, sill, tall=1.1):
    return dict(at=at, sill=sill, wide=0.26, spring=tall, arch="point", stone="ashlar", hood=False)


def merlons(a, b, z, tall=1.35, step=1.75, thick=0.45, gap=0.38, out=0.0, kind="stone"):
    """A breastwork from a to b, seen from its right-hand side, with a coping on every merlon."""
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    piece = lambda p, q, low, high, o=0.0, k=kind: S.prism(k, [tuple(a + d * p + n * (out + o)), tuple(a + d * p - n * (thick - out + o)), tuple(a + d * q - n * (thick - out + o)), tuple(a + d * q + n * (out + o))][::-1], low, high, bottom=True)
    piece(0, long, z - 0.1, z + tall * 0.42)
    k = max(1, round(long / step))
    w = long / k
    for i in range(k):
        p, q = w * (i + gap / 2), w * (i + 1 - gap / 2)
        piece(p, q, z + tall * 0.42, z + tall)
        piece(p, q, z + tall, z + tall + 0.13, 0.06, "ashlar")


def front(a, b, holes=(), top=WALK, kind="brick", crest=True, foot=FOOT, strings=((0.0, 0.3, 0.1), (WALK - 0.15, 0.28, 0.16))):
    S.wall(a, b, foot, top, list(holes), kind=kind, deep=0.45, strings=strings)
    if crest:
        merlons(a, b, top)


def tower(at, r, roof, crest=1.5, rows=((1.4, 1.2), (5.4, 1.5)), m=8, holes=True):
    """An eight-sided tower with a small window on every other side."""
    for k in range(m):
        a, b = OCT(r, k, at, m), OCT(r, k + 1, at, m)
        half = math.dist(a, b) / 2
        S.wall(a, b, FOOT, roof, [win(half, z, t, 1, 0.55) for z, t in rows] if holes and k % 2 == 1 else [], kind="brick", deep=0.35, strings=((0.0, 0.3, 0.1), (roof - 0.2, 0.3, 0.16)))
        merlons(OCT(r + 0.12, k, at, m), OCT(r + 0.12, k + 1, at, m), roof, crest, step=1.15, thick=0.4)
    S.prism("lead", [OCT(r, k, at, m) for k in range(m)], roof - 0.1, roof)


def stack(at, base, top, n=(2, 1), kind="brick old"):
    """A cluster of tall eight-sided chimneys on one base."""
    nu, nv = n
    S.block(kind, at[0] - 0.42 * nu - 0.1, at[1] - 0.42 * nv - 0.1, at[0] + 0.42 * nu + 0.1, at[1] + 0.42 * nv + 0.1, base, top - 2.7)
    S.block("ashlar", at[0] - 0.42 * nu - 0.2, at[1] - 0.42 * nv - 0.2, at[0] + 0.42 * nu + 0.2, at[1] + 0.42 * nv + 0.2, top - 2.7, top - 2.5, bottom=True)
    for i in range(nu):
        for j in range(nv):
            S.turned([(0.4, top - 2.5), (0.31, top - 2.25), (0.31, top - 0.55), (0.38, top - 0.45), (0.38, top - 0.3), (0.46, top - 0.2), (0.46, top), (0.25, top), (0.25, top - 0.4), (0, top - 0.4)], kind, 8, (at[0] + 0.84 * (i - (nu - 1) / 2), at[1] + 0.84 * (j - (nv - 1) / 2)))


# The four fronts.
at_s, at_e, at_n, at_w = (lambda u: u - W), (lambda v: v - D), (lambda u: E - u), (lambda v: N - v)
front((W, D), (E, D), [win(at_s(u), z, t, n) for u, n in ((-23.6, 1), (-20.8, 1), (-13.0, 2), (-10.6, 1), (10.5, 2), (13.0, 1), (19.8, 2), (22.6, 1), (24.8, 1)) for z, t in ((1.0, 1.9), (4.9, 2.1))])
front((E, D), (E, N), [win(at_e(v), z, t, n) for v, n in ((-25.0, 2), (-21.2, 1), (-18.6, 2), (-7.4, 2), (-5.0, 1), (4.2, 2), (7.6, 2), (10.6, 1), (18.8, 2), (21.8, 1), (25.4, 2)) for z, t in ((1.0, 1.7), (4.8, 2.2))])
front((E, N), (W, N), [win(at_n(u), z, t, n) for u, n in ((24.2, 1), (21.0, 2), (18.6, 1), (11.6, 2), (8.0, 2), (5.4, 1), (-4.6, 1), (-7.6, 2), (-10.6, 1), (-18.6, 2), (-22.0, 2), (-24.6, 1)) for z, t in ((0.9, 1.5), (4.7, 2.3))])
front((W, N), (W, D), [win(at_w(v), z, t, n) for v, n in ((26.0, 1), (22.6, 2), (19.8, 1), (12.8, 2), (9.0, 2), (5.4, 2), (-3.4, 2), (-6.6, 2), (-10.4, 1), (-18.4, 2), (-21.6, 1), (-25.0, 2)) for z, t in ((1.0, 1.8), (4.9, 2.2))])
# The big bay window of the drawing room, over the lake.
bay = [(E - 0.2, -14.0), (E + 0.95, -13.2), (E + 0.95, -10.6), (E - 0.2, -9.8)]
for a, b, n in ((bay[0], bay[1], 1), (bay[1], bay[2], 4), (bay[2], bay[3], 1)):
    long = math.dist(a, b)
    S.wall(a, b, 4.3, 7.9, [win(long / 2, 4.9, 2.3, n, long - 0.35, rows=2)], kind="ashlar", deep=0.2, strings=((4.5, 0.25, 0.12), (7.7, 0.25, 0.14)))
S.prism("lead", bay, 7.6, 7.9)
S.cone("ashlar", bay[::-1], 4.3, (E - 0.1, -11.9, 3.0))

# Towers: one on every corner, two tall ones in the middle of the long sides, and low ones between.
for at in ((-28.4, 31.4), (29.4, 31.1), (-29.3, -29.7), (28.9, -30.5)):
    tower(at, 2.75, 13.1)
for at in ((-29.0, 0.9), (29.4, -0.7)):
    tower(at, 2.55, 12.9, rows=((1.2, 2.4), (5.6, 3.0)))
for at in ((-28.6, 16.4), (-28.8, -14.6), (29.1, 14.8), (29.2, -15.3), (-14.6, 31.0), (15.1, 31.0), (-16.6, -30.2), (16.4, -30.3)):
    tower(at, 2.15, WALK, 1.35, rows=((1.1, 1.8), (4.9, 2.0)))

# The roofs: one ring of tiles around the courtyard, broken where the great hall and the chapel stood.
ring = lambda w, s, e, n, z: [(w, s, z), (e, s, z), (e, n, z), (w, n, z)]
S.prism("lead", [(W, D), (E, D), (E, N), (W, N)][:4], WALK - 0.4, WALK - 0.25, top=False)
for q in ([(W, D), (E, D), (E, -21.7), (W, -21.7)], [(W, 20.4), (E, 20.4), (E, N), (W, N)], [(W, -21.7), (-16.3, -21.7), (-16.3, 20.4), (W, 20.4)], [(17.0, -21.7), (E, -21.7), (E, 20.4), (17.0, 20.4)]):
    S.prism("lead", q, WALK - 0.4, WALK)
out, top, yard = ring(W + 1.3, D + 1.3, E - 1.3, N - 1.3, 9.75), ring(-22.2, -25.0, 23.3, 26.8, 12.8), ring(-18.3, -21.7, 17.0, 20.4, 9.9)
cut = lambda p, q, v: tuple(p[i] + (q[i] - p[i]) * (v - p[1]) / (q[1] - p[1]) for i in range(3))
for k, spans in ((0, None), (1, ((-99, -7.0), (2.2, 99))), (2, None), (3, ((-99, -9.4), (10.8, 99)))):
    j = (k + 1) % 4
    for low, high in spans or ((None, None),):
        for a, b in ((out, top), (top, yard)):
            p = [a[k], a[j], b[j], b[k]]
            if spans:
                # A side that runs north and south, cut to its span.
                s0, s1 = (0, 1) if a[k][1] < a[j][1] else (1, 0)
                p0, p1, q0, q1 = (a[k], a[j])[s0], (a[k], a[j])[s1], (b[k], b[j])[s0], (b[k], b[j])[s1]
                P0, Q0 = (cut(p0, p1, low), cut(q0, q1, low)) if low > -90 else (p0, q0)
                P1, Q1 = (cut(p0, p1, high), cut(q0, q1, high)) if high < 90 else (p1, q1)
                p = [P0, P1, Q1, Q0] if s0 == 0 else [P1, P0, Q0, Q1]
            if k == 2 and b is yard:
                # The north range has two ridges side by side.
                for (v0, z0), (v1, z1) in zip(((26.8, 12.8), (25.1, 11.9), (23.3, 12.7)), ((25.1, 11.9), (23.3, 12.7), (20.4, 9.9))):
                    S.quad("tile", (20.2, v0, z0), (-20.2, v0, z0), (-20.2, v1, z1), (20.2, v1, z1))
                continue
            S.quad("tile", *p)
for u0, u1, u2, v, s in ((17.0, 23.3, E - 1.3, -7.0, 1), (17.0, 23.3, E - 1.3, 2.2, -1), (-18.3, -22.2, W + 1.3, -9.4, 1), (-18.3, -22.2, W + 1.3, 10.8, -1)):
    t = [(u0, v, 9.4), (u2, v, 9.4), (u1, v, 12.95)]
    S.tri("brick", *t)
    S.tri("brick", *t[::-1])
# West: the high roof along the wall, and a lower one toward the courtyard.
V0, V1 = -9.4, 10.8
for (u0, z0), (u1, z1), kind in (((W + 1.3, 9.75), (-25.4, 11.0), "tile"), ((-25.4, 11.0), (-21.2, 14.7), "tile"), ((-21.2, 14.7), (-20.4, 14.1), "tile"), ((-20.4, 12.4), (-16.5, 9.3), "tile")):
    S.quad(kind, (u0, V1, z0), (u0, V0, z0), (u1, V0, z1), (u1, V1, z1))
S.wall((-20.4, V0), (-20.4, V1), 12.0, 14.1, [win(x, 12.75, 0.9, 2) for x in (2.6, 6.4, 10.1, 13.8, 17.6)], kind="brick", deep=0.2)
for v in (V0, V1):
    g = [(W + 1.3, v, 9.4), (-16.5, v, 9.3), (-20.4, v, 12.4), (-20.4, v, 14.1), (-21.2, v, 14.7), (-25.4, v, 11.0)]
    for k in range(1, 5):
        S.tri("brick", g[0], g[k], g[k + 1])
        S.tri("brick", g[0], g[k + 1], g[k])
# East: a cross wing with its gable to the courtyard, and a flat roof south of it.
S.quad("tile", (14.3, -1.4, 9.7), (E - 0.4, -1.4, 9.7), (E - 0.4, 0.4, 12.2), (14.3, 0.4, 12.2))
S.quad("tile", (E - 0.4, 2.2, 9.7), (14.3, 2.2, 9.7), (14.3, 0.4, 12.2), (E - 0.4, 0.4, 12.2))
S.tri("brick", (E - 0.4, -1.4, 9.4), (E - 0.4, 2.2, 9.4), (E - 0.4, 0.4, 12.2))

# The courtyard, seen from inside it.
low = 0.0 - 0.8
inside = lambda a, b, holes, top=WALK, crest=False: (S.wall(a, b, low, top + 0.5, holes, kind="brick", deep=0.4, strings=((4.1, 0.22, 0.1), (top + 0.25, 0.28, 0.16))), merlons(a, b, top + 0.5, 1.1) if crest else None)
rows = lambda xs, n=2: [win(x, z, t, n) for x in xs for z, t in ((1.0, 1.9), (5.0, 2.2))]
inside((17.0, -21.7), (5.2, -21.7), rows((2.2, 5.6, 9.0)))
inside((-5.2, -21.7), (-18.3, -21.7), rows((2.6, 6.2, 9.8)))
inside((-18.3, -21.7), (-18.3, -9.4), rows((2.4, 5.8, 9.4)))
S.wall((-18.3, -9.4), (-16.3, -9.4), low, 9.9, kind="brick")
inside((-16.3, -9.4), (-16.3, 10.8), rows((3.4, 9.6, 15.6), 3), crest=False)
S.wall((-16.3, 10.8), (-18.3, 10.8), low, 9.9, kind="brick")
inside((-18.3, 10.8), (-18.3, 18.0), rows((3.6,)))
long = 14.6 + 13.0
inside((-13.0, 20.4), (14.6, 20.4), [dict(at=long * (k + 0.5) / 8, sill=0.0, wide=2.3, spring=1.7, arch="point", stone="ashlar", glass="wood", lights=1, hood=False) for k in range(8)] + [win(long * (k + 0.5) / 8, 5.0, 2.2, 3) for k in range(8)], crest=True)
inside((17.0, 18.6), (17.0, 2.2), rows((3.4, 7.6, 12.2)))
S.wall((17.0, 2.2), (14.3, 2.2), low, 9.7, kind="brick")
a, b = (14.3, 2.2), (14.3, -1.4)
S.wall(a, b, low, 9.7, [win(1.8, 1.4, 6.6, 4, 2.5, rows=3)], kind="brick", deep=0.4)
S.tri("brick", (14.3, 2.2, 9.7), (14.3, -1.4, 9.7), (14.3, 0.4, 12.2))
S.wall((14.3, -1.4), (15.6, -1.4), low, 9.6, kind="brick")
inside((15.6, -1.4), (15.6, -7.0), rows((2.8,), 3), crest=True)
S.wall((15.6, -7.0), (17.0, -7.0), low, 9.6, kind="brick")
inside((17.0, -7.0), (17.0, -21.7), rows((3.2, 7.4, 11.6)))
S.block("lead", 15.6, -7.0, 18, -1.4, 9.3, 9.5)
for v in (9.6, 3.2, -2.8, -8.8):
    # Buttresses of the hall that stood here.
    S.block("brick", -16.4, v - 0.55, -15.2, v + 0.55, low, 6.2)
    S.quad("ashlar", (-15.2, v - 0.6, 6.2), (-15.2, v + 0.6, 6.2), (-16.35, v + 0.6, 8.2), (-16.35, v - 0.6, 8.2))
# Square stair towers in the two northern corners of the courtyard.
for u0, v0, u1, v1, top in ((-18.4, 17.6, -13.0, 23.4, 14.0), (14.6, 18.6, 20.6, 23.4, 14.0)):
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        long = math.dist(a, b)
        S.wall(a, b, low, top, [win(long / 2, z, 1.6, 2) for z in (1.2, 5.2, 11.2)], kind="brick", deep=0.35, strings=((top - 0.2, 0.3, 0.16),))
        merlons(a, b, top, 1.35, 1.5)
    S.block("lead", u0, v0, u1, v1, top - 0.1, top)

# The north porch.
c = [(3.1, 29.8), (3.1, 35.0), (-2.4, 35.0), (-2.4, 29.8)]
for k in range(3):
    a, b = c[k], c[k + 1]
    half = math.dist(a, b) / 2
    holes = [dict(at=half, sill=0.1, wide=1.7, spring=1.7, arch="point", stone="ashlar", door=True, hood=True), win(half, 4.2, 1.7, 2), win(half, 8.4, 1.6, 2)] if k == 1 else [win(half, 5.0, 1.8, 1), win(half, 9.2, 1.5, 1)]
    S.wall(a, b, FOOT, 12.5, holes, kind="brick", deep=0.45, strings=((0.0, 0.3, 0.1), (7.6, 0.22, 0.12), (12.3, 0.3, 0.2)))
    merlons(a, b, 12.5, 1.5, 1.4)
S.block("lead", -2.4, 29.0, 3.1, 35.0, 12.4, 12.5)
S.wall((-2.4, 29.6), (3.1, 29.6), 9, 12.5, kind="brick")

# The gatehouse: two drums, a tall arched recess with the gate and a window in it, and a fighting gallery on corbels.
G = 5.0
for s in (-1, 1):
    at, m = (s * G, -30.2), 16
    for k in range(m):
        a, b = OCT(2.75, k, at, m), OCT(2.75, k + 1, at, m)
        half = math.dist(a, b) / 2
        S.wall(a, b, FOOT, 13.6, [slit(half, z) for z in ((1.6, 5.3, 9.6), (), (3.4, 7.4, 11.6))[(k + 1) % 3]], kind="brick", deep=0.3, strings=((0.0, 0.3, 0.1), (8.7, 0.3, 0.16)))
        # The corbels and the gallery they carry.
        p, q = OCT(3.35, k, at, m), OCT(3.35, k + 1, at, m)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        n = ((mid[0] - at[0]) / math.dist(mid, at), (mid[1] - at[1]) / math.dist(mid, at))
        for j in (0.25, 0.75):
            x, y = a[0] + (b[0] - a[0]) * j, a[1] + (b[1] - a[1]) * j
            S.beam("ashlar", (x - n[0] * 0.1, y - n[1] * 0.1, 12.75), (x + n[0] * 0.62, y + n[1] * 0.62, 13.55), 0.12, 0.16)
        S.quad("brick old", b, a, p, q) if False else S.quad("stone", (*p, 13.6), (*a, 13.6), (*b, 13.6), (*q, 13.6))
        S.wall(p, q, 13.6, 14.6, kind="brick", deep=0.1)
        merlons(p, q, 14.6, 1.25, step=1.35, thick=0.4)
        a, b = OCT(2.3, k, at, m), OCT(2.3, k + 1, at, m)
        S.wall(a, b, 14.0, 19.6, [slit(math.dist(a, b) / 2, 16.4, 0.9)] if k % 4 == 1 else [], kind="brick", deep=0.25, strings=((17.9, 0.22, 0.1), (19.4, 0.3, 0.14)))
        merlons(OCT(2.42, k, at, m), OCT(2.42, k + 1, at, m), 19.6, 1.3, step=0.98, thick=0.35)
    S.prism("lead", [OCT(3.3, k, at, m) for k in range(m)], 14.1, 14.2)
    S.prism("lead", [OCT(2.3, k, at, m) for k in range(m)], 19.5, 19.6)
    S.turned([(0.05, 19.6), (0.035, 24.4), (0.09, 24.45), (0, 24.6)], "paint", 6, at)
    for kind, x0, x1 in (("paint red", 0.03, 0.6), ("paint", 0.6, 1.15), ("paint red", 1.15, 1.7)):
        f = [(at[0] + x0, at[1] + 0.2 * x0, 23.2), (at[0] + x1, at[1] + 0.2 * x1, 23.1), (at[0] + x1, at[1] + 0.2 * x1, 24.1), (at[0] + x0, at[1] + 0.2 * x0, 24.3)]
        S.quad(kind, *f)
        S.quad(kind, *f[::-1])
# The recess between the drums.
F, B, R = -32.0, -30.6, 2.0
S.wall((-2.5, F), (2.5, F), 7.4, 13.6, [win(1.2, 10.7, 2.2, 2, 1.1, rows=2), win(3.8, 10.7, 2.2, 2, 1.1, rows=2)], kind="ashlar", deep=0.25, strings=((13.35, 0.28, 0.2),)) if False else None
steps = 14
arc = [(-R * math.cos(math.pi * k / steps), 7.7 + 2.1 * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
for (u0, z0), (u1, z1) in zip(arc, arc[1:]):
    S.quad("brick", (u0, F, z0), (u1, F, z1), (u1, F, 10.3), (u0, F, 10.3))
    S.quad("ashlar", (u0, F, z0), (u0, B, z0), (u1, B, z1), (u1, F, z1))
    d = 0.32
    o0, o1 = (u0 * (1 + d / R), 7.7 + (z0 - 7.7) * (1 + d / 2.1)), (u1 * (1 + d / R), 7.7 + (z1 - 7.7) * (1 + d / 2.1))
    S.quad("ashlar", (u0, F - 0.1, z0), (u1, F - 0.1, z1), (o1[0], F - 0.1, o1[1]), (o0[0], F - 0.1, o0[1]))
    S.quad("ashlar", (o0[0], F - 0.1, o0[1]), (o1[0], F - 0.1, o1[1]), (o1[0], F, o1[1]), (o0[0], F, o0[1]))
for s in (-1, 1):
    S.block("brick", min(s * R, s * 2.6), F, max(s * R, s * 2.6), B, FOOT, 7.7)
    S.block("ashlar", min(s * R, s * (R + 0.32)), F - 0.1, max(s * R, s * (R + 0.32)), F + 0.1, 0.0, 7.7)
    S.quad("brick", *([(s * R, F, 7.7), (s * 2.6, F, 7.7), (s * 2.6, F, 10.3), (s * R, F, 10.3)] if s > 0 else [(s * 2.6, F, 7.7), (s * R, F, 7.7), (s * R, F, 10.3), (s * 2.6, F, 10.3)]))
S.wall((-R, B), (R, B), FOOT, 9.8, [dict(at=R, sill=0.15, wide=2.3, spring=1.7, arch="point", stone="ashlar", door=True, hood=True), win(R, 5.1, 2.3, 3, 1.7, rows=2)], kind="ashlar", deep=0.4, strings=((4.2, 0.22, 0.14),))
S.wall((-2.6, F), (2.6, F), 10.3, 13.6, [win(1.15, 10.7, 2.1, 2, 1.1, rows=2), win(4.05, 10.7, 2.1, 2, 1.1, rows=2)], kind="brick", deep=0.25)
S.block("ashlar", -0.75, F - 0.08, 0.75, F + 0.1, 10.5, 13.2)
S.block("stone", -0.5, F - 0.16, 0.5, F, 10.9, 12.7)
for x in np.arange(-2.2, 2.3, 0.63):
    S.beam("ashlar", (x, F + 0.05, 12.75), (x, F - 0.6, 13.55), 0.12, 0.16)
S.quad("stone", (-2.6, F, 13.6), (-2.6, F - 0.6, 13.6), (2.6, F - 0.6, 13.6), (2.6, F, 13.6))
S.wall((-2.6, F - 0.6), (2.6, F - 0.6), 13.6, 14.6, kind="brick", deep=0.1)
merlons((-2.6, F - 0.6), (2.6, F - 0.6), 14.6, 1.25, step=1.35, thick=0.4)
# The body of the gatehouse behind them, with a turret on each corner toward the courtyard.
for a, b in (((7.6, -29.0), (7.6, -21.7)), ((-7.6, -21.7), (-7.6, -29.0))):
    S.wall(a, b, 9.0, 14.6, [win(3.6, 11.2, 1.6, 2)], kind="brick", deep=0.35, strings=((14.4, 0.3, 0.16),))
    merlons(a, b, 14.6, 1.25, 1.5)
a, b = (7.6, -21.7), (-7.6, -21.7)
S.wall(a, b, low, 14.6, [dict(at=7.6, sill=0.0, wide=2.6, spring=1.9, arch="point", stone="ashlar", glass="wood", lights=1, hood=True), *(win(7.6 + x, 5.2, 2.2, 2) for x in (-4.4, 0, 4.4)), *(win(7.6 + x, 10.6, 1.9, 2) for x in (-3.0, 0, 3.0))], kind="brick", deep=0.4, strings=((4.1, 0.22, 0.1), (9.6, 0.22, 0.1), (14.4, 0.3, 0.16)))
merlons(a, b, 14.6, 1.25, 1.5)
S.block("lead", -7.6, -31.5, 7.6, -21.7, 14.0, 14.2)
for u, top in ((6.6, 17.0), (-6.6, 15.4)):
    for k in range(8):
        a, b = OCT(1.45, k, (u, -22.8)), OCT(1.45, k + 1, (u, -22.8))
        S.wall(a, b, low, top, [slit(math.dist(a, b) / 2, z) for z in (3.0, 8.0, 12.4)] if k % 2 else [], kind="brick", deep=0.25, strings=((top - 0.2, 0.28, 0.14),))
        merlons(OCT(1.55, k, (u, -22.8)), OCT(1.55, k + 1, (u, -22.8)), top, 1.15, step=1.2, thick=0.32)
    S.prism("lead", [OCT(1.45, k, (u, -22.8)) for k in range(8)], top - 0.1, top)

for at, base, top, n in (((-18.4, -24.4), 10.5, 18.0, (1, 2)), ((18.8, -25.0), 11.5, 18.0, (2, 1)), ((11.5, -23.0), 10.8, 15.4, (2, 1)), ((-25.4, -17.4), 10, 16.4, (1, 3)), ((-24.6, -3.0), 11, 17.4, (1, 3)), ((-24.4, 6.4), 11, 17.4, (1, 2)), ((-24.8, 12.6), 10, 16.6, (1, 2)),
                         ((25.6, 22.3), 10, 17.8, (1, 3)), ((22.6, 11.2), 12, 17.8, (1, 2)), ((25.0, 3.4), 10, 18.0, (3, 1)), ((25.4, -9.4), 10, 16.8, (1, 3)), ((16.0, -15.6), 0, 15.2, (1, 2)), ((8.6, 26.9), 12, 16.8, (3, 1)), ((-9.0, 26.9), 12, 16.8, (2, 1)), ((-19.6, 26.9), 12, 16.4, (2, 1))):
    stack(at, base, top, n)


def bridge(u0, u1, v0, v1, piers, crown=-0.75, foot=-5.6, wall=0.95):
    """A brick bridge with round arches between its piers, from v0 down to v1."""
    edges = [v0, *piers, v1]
    for a, b in zip(edges, edges[1:]):
        half, mid = (a - b) / 2 - 0.65, (a + b) / 2
        rise = min(half, 2.3)
        spring = crown - rise
        arc = [(mid + half * math.cos(math.pi * k / 12), spring + rise * math.sin(math.pi * k / 12)) for k in range(13)]
        for u, s in ((u0, -1), (u1, 1)):
            q = lambda *p: S.quad("brick", *(p if s > 0 else p[::-1]))
            for va, vb in ((a, mid + half), (mid - half, b)):
                q((u, vb, foot), (u, va, foot), (u, va, wall), (u, vb, wall))
            for (p, y), (p1, y1) in zip(arc, arc[1:]):
                q((u, p1, y1), (u, p, y), (u, p, wall), (u, p1, wall))
                o = 1.12
                r = lambda p, y: (u + s * 0.05, mid + (p - mid) * o, spring + (y - spring) * o)
                S.quad("brick old", *((lambda e: e if s > 0 else e[::-1])([(u + s * 0.05, p1, y1), (u + s * 0.05, p, y), r(p, y), r(p1, y1)])))
        for (p, y), (p1, y1) in zip(arc, arc[1:]):
            S.quad("brick old", (u0, p, y), (u1, p, y), (u1, p1, y1), (u0, p1, y1))
        for p, s in ((mid + half, -1), (mid - half, 1)):
            e = [(u0, p, foot), (u1, p, foot), (u1, p, spring), (u0, p, spring)]
            S.quad("brick", *(e if s < 0 else e[::-1]))
    for u, s in ((u0, 1), (u1, -1)):
        e = [(u + s * 0.38, v1, 0.1), (u + s * 0.38, v0, 0.1), (u + s * 0.38, v0, wall), (u + s * 0.38, v1, wall)]
        S.quad("brick", *(e[::-1] if s < 0 else e)[::-1])
        S.block("stone", min(u - s * 0.07, u + s * 0.45), v1, max(u - s * 0.07, u + s * 0.45), v0, wall, wall + 0.16, bottom=True)
    S.quad("stone", (u0 + 0.3, v1, 0.18), (u1 - 0.3, v1, 0.18), (u1 - 0.3, v0, 0.18), (u0 + 0.3, v0, 0.18))
    for v in (v0, v1):
        S.block("brick", u0 - 0.15, v - 0.35, u0 + 0.5, v + 0.35, 0, wall + 0.5)
        S.block("brick", u1 - 0.5, v - 0.35, u1 + 0.15, v + 0.35, 0, wall + 0.5)


bridge(-2.0, 2.1, -32.4, -74.5, (-37.2, -42.0, -46.8, -52.0, -58.0, -63.0, -68.4))
for v in (-52.0, -58.0):
    for s in (-1, 1):
        u = 0.05 + s * 2.05
        S.block("brick", min(u, u + s * 1.0), v - 1.1, max(u, u + s * 1.0), v + 1.1, -5.6, 0.95)
        S.block("stone", min(u, u + s * 1.08), v - 1.18, max(u, u + s * 1.08), v + 1.18, 0.95, 1.11, bottom=True)
bridge(-0.6, 2.6, 49.0, 35.0, (44.3, 39.7), crown=-0.6, foot=-3.8)
# Clipped yews along the path through the courtyard.
for v in (14.2, 7.6, 1.0, -5.7, -12.2, -18.4):
    for u in (-2.1, 1.9):
        S.turned([(1.15, -0.4), (1.45, 0.5), (1.4, 1.6), (1.1, 2.4), (0.55, 2.8), (0, 2.9)], "paint yew", 10, (u, v))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
