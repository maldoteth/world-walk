"""Guildford Cathedral. Plan, ridges, eaves and the tower are measured in the national laser scan, and the roof colors in the Surrey photo.

u runs east along the nave from the middle of the tower, v runs north. Heights are above the lawn. The windows are the tall plain lancets of Edward Maufe's design,
and how many there are in each wall is an estimate.
"""
import math, sys
from gothic import Stone

TURN = -2.85
S = Stone()
B, C = "brick", "copper"
COLORS = {"brick": "#9f6852", "copper": "#9dbfb0", "ashlar": "#cbbfa6", "gold": "#d2a83f", "lead": "#a29d92"}


def lancet(at, sill, wide, spring, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="tall", hood=False, **{"lights": 1, **k})


def both(f):
    for s in (1, -1):
        f(s)


def run(u0, u1, v, s):
    """The two ends of a wall along the building at v, so that it is seen from outside."""
    return ((u1, s * v), (u0, s * v)) if s > 0 else ((u0, s * v), (u1, s * v))


def edge(a, b, low, high, **k):
    """A brick parapet with a stone top."""
    S.parapet(a, b, low, high, 0.45, kind=B, **k)
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    S.prism("ashlar", [(a[0] + n[0] * 0.26, a[1] + n[1] * 0.26), (b[0] + n[0] * 0.26, b[1] + n[1] * 0.26), (b[0] - n[0] * 0.42, b[1] - n[1] * 0.42), (a[0] - n[0] * 0.42, a[1] - n[1] * 0.42)], high, high + 0.16)


def nave(s):
    west, tower, bays = -49.0, -7.0, 7
    step = (tower - west) / bays
    a, b = run(west, tower, 11.4, s)
    at = lambda u: abs(u - a[0])
    mids = [west + step * (k + 0.5) for k in range(bays)]
    # One pair of tall lights in each bay, as high as the aisle itself.
    S.wall(a, b, 0, 15.6, [lancet(at(m), 3.4, 2.5, 7.6, lights=2, bar=0.22, panels=False) for m in mids], kind=B, deep=0.8, strings=[(0.7, 0.3, 0.16), (2.8, 0.2, 0.12)])
    edge(a, b, 15.6, 16.4)
    S.lean(a, b, 4.3, 15.7, 16.8, C)
    for k in range(bays + 1):
        S.buttress((west + step * k, s * 11.4), (0, s), [(0.95, 10.4), (0.6, 14.4)], 1.15, B)
    a, b = run(-57.0, tower, 7.2, s)
    S.wall(a, b, 6.0, 21.7, [dict(at=abs(m - a[0]), sill=18.2, wide=0.8, spring=1.5, arch="flat", hood=False) for m0 in mids for m in (m0 - 1.0, m0 + 1.0)], kind=B, deep=0.45)
    edge(a, b, 21.7, 22.4)
    # The low bay beside the west front, and the wing that reaches out around the forecourt.
    a, b = run(-58.6, west, 11.2, s)
    S.wall(a, b, 0, 7.4, [lancet(abs(-53.8 - a[0]), 1.8, 1.0, 3.2)], kind=B)
    S.wall(*(((-58.6, 11.2), (-58.6, 7.2)) if s > 0 else ((-58.6, -7.2), (-58.6, -11.2))), 0, 7.4, [lancet(2, 1.8, 1.1, 3.4)], kind=B)
    S.block(C, -58.4, s * 7.0, west, s * 11.0, 7.0, 7.5)
    edge(a, b, 7.4, 8.0)
    S.block(B, -49.4, s * 11.4, -45.6, s * 19.4, 0, 5.0)
    S.block(C, -49.7, s * 11.4, -45.3, s * 19.4, 5.0, 5.35)
    S.block(B, -63.0, s * 19.4, -45.6, s * 23.2, 0, 5.2)
    S.block(C, -63.3, s * 19.1, -45.3, s * 23.5, 5.2, 5.55)
    for k in range(5):
        u = -61.0 + 3.3 * k
        for v, t in ((19.4, -1), (23.2, 1)):
            S.block("glass", u - 0.55, s * v, u + 0.55, s * (v + t * 0.03), 1.1, 3.9)
            for q in (-0.68, 0.6):
                S.block("ashlar", u + q, s * v, u + q + 0.1, s * (v + t * 0.07), 1.0, 4.0)
            S.block("ashlar", u - 0.7, s * v, u + 0.7, s * (v + t * 0.09), 3.9, 4.1)


def west_front():
    """Three tall lights over the doors, in a plain brick wall with a low gable."""
    x, h = -58.4, 7.2
    S.wall((x, h), (x, -h), 0, 22.0, [lancet(h, 7.4, 2.3, 9.6, lights=2, bar=0.2, panels=False), lancet(h - 3.9, 7.4, 1.9, 8.2, lights=2, bar=0.2, panels=False), lancet(h + 3.9, 7.4, 1.9, 8.2, lights=2, bar=0.2, panels=False)]
           + [dict(at=h + d, sill=0.05, wide=2.3, spring=3.4, arch="point", door=True, hood=True) for d in (-3.9, 0, 3.9)], kind=B, deep=1.1, gable=24.4, strings=[(6.4, 0.35, 0.25), (0.7, 0.3, 0.16)])
    S.wall((x + 1.0, -h), (x + 1.0, h), 21.0, 22.0, kind=B, gable=24.4)
    for s in (1, -1):
        S.quad("ashlar", *((((x - 0.2, 0, 24.6), (x - 0.2, h, 22.2), (x + 1.1, h, 22.2), (x + 1.1, 0, 24.6))[:: -1 if s > 0 else 1]) if s > 0 else ((x - 0.2, 0, 24.6), (x - 0.2, -h, 22.2), (x + 1.1, -h, 22.2), (x + 1.1, 0, 24.6))))
        S.block(B, x - 0.9, s * 6.0, x + 1.0, s * 7.9, 0, 21.4)
        S.block("ashlar", x - 1.0, s * 5.9, x + 1.1, s * 8.0, 21.4, 21.7)
        S.cone(B, [(x - 0.9, s * 6.0), (x + 1.0, s * 6.0), (x + 1.0, s * 7.9), (x - 0.9, s * 7.9)], 21.7, (x + 0.05, s * 6.95, 23.4))
        for v in (1.95, 5.6):
            # Statues on brackets between the lights.
            S.block("ashlar", x - 0.5, s * v - 0.3, x, s * v + 0.3, 9.2, 9.6)
            S.prism("ashlar", [(x - 0.42, s * v - 0.24), (x - 0.02, s * v - 0.24), (x - 0.02, s * v + 0.24), (x - 0.42, s * v + 0.24)], 9.6, 11.3)
    # The canopy over the doors, and the wide steps.
    S.block("ashlar", x - 1.6, -6.0, x, 6.0, 4.9, 5.25)
    for k in range(4):
        S.block("ashlar", x - 1.4 - 0.5 * (4 - k), -7.6, x, 7.6, 0, 0.14 * (k + 1))


def tower():
    r, w, top = 6.9, 7.2, 47.0
    corners = [(-r, -w), (r, -w), (r, w), (-r, w)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        long = math.dist(a, b)
        bell = [lancet(long / 2 + d, 31.5, 1.7, 10.0, lights=2, bar=0.2, panels=False, glass="wood") for d in (-3.3, 0, 3.3)]
        slits = [dict(at=long / 2 + d, sill=26.2, wide=0.55, spring=2.2, arch="flat", hood=False) for d in (-3.3, 0, 3.3)]
        S.wall(a, b, 14, top, bell + slits, kind=B, deep=0.95, strings=[(30.2, 0.3, 0.2), (45.4, 0.3, 0.22)])
        edge(a, b, top, top + 1.1)
        n = ((b[1] - a[1]) / long, -(b[0] - a[0]) / long)
        d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
        for t in (0.75, long - 0.75):
            S.buttress((a[0] + d[0] * t, a[1] + d[1] * t), n, [(0.7, 28.5), (0.4, 43.5)], 1.5, B)
    S.block(C, -r + 0.3, -w + 0.3, r - 0.3, w - 0.3, top - 0.2, top + 0.25)
    ring = lambda q: [(q * math.cos(math.pi / 8 + math.pi / 4 * k), q * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
    S.prism("ashlar", ring(4.6), top, top + 1.4)
    S.cone(C, ring(4.6), top + 1.4, (0, 0, top + 2.6))
    # The gilded angel that turns with the wind.
    S.prism("ashlar", ring(0.5), top + 2, top + 3.4)
    z = top + 3.4
    S.cone("gold", ring(0.62), z, (0, 0, z + 3.6))
    S.prism("gold", [(-0.28, -0.2), (0.28, -0.2), (0.28, 0.2), (-0.28, 0.2)], z + 1.6, z + 3.2)
    S.prism("gold", ring(0.24), z + 3.25, z + 3.8)
    for s in (1, -1):
        for t in (((0, s * 0.1, z + 3.1), (-0.3, s * 1.5, z + 4.3), (-0.2, s * 0.9, z + 1.2)), ((0, s * 0.1, z + 3.1), (-0.2, s * 0.9, z + 1.2), (0, s * 0.1, z + 1.4))):
            S.tri("gold", *t)
            S.tri("gold", *t[::-1])
    S.block("gold", 0.2, -0.05, 1.5, 0.05, z + 2.7, z + 2.85)


def transept(s, end):
    r = 6.8
    for u, a, b in ((-r, end, 7.2), (r, 7.2, end)):
        p, q = ((u, s * a), (u, s * b)) if s > 0 else ((u, s * b), (u, s * a))
        S.wall(p, q, 0, 21.0, [lancet((end - 7.2) / 2, 8.6, 1.5, 6.6)], kind=B, deep=0.8)
        edge(p, q, 21.0, 21.8)
    p, q = ((r, s * end), (-r, s * end)) if s > 0 else ((-r, s * end), (r, s * end))
    lights = [lancet(r + d, 7.6, 1.8, h, lights=2, bar=0.2, panels=False) for d, h in ((-3.5, 7.2), (0, 9.0), (3.5, 7.2))]
    S.wall(p, q, 0, 21.4, lights + [dict(at=r, sill=0.05, wide=3.0, spring=3.0, arch="point", door=True, hood=True)], kind=B, deep=1.0, gable=23.9, strings=[(6.6, 0.35, 0.22), (0.7, 0.3, 0.16)])
    S.wall(((-r, s * (end - 0.8)) if s > 0 else (r, s * (end - 0.8))), ((r, s * (end - 0.8)) if s > 0 else (-r, s * (end - 0.8))), 20.5, 21.4, kind=B, gable=23.9)
    for d in (1, -1):
        f = ((0, s * (end + 0.15), 24.05), (d * (r + 0.1), s * (end + 0.15), 21.55), (d * (r + 0.1), s * (end - 0.9), 21.55), (0, s * (end - 0.9), 24.05))
        S.quad("ashlar", *(f if d * s < 0 else f[::-1]))
        S.buttress((d * (r - 0.6), s * end), (0, s), [(1.1, 13.0), (0.7, 19.0)], 1.5, B)
        S.block("ashlar", d * 1.9 - 0.3, s * end, d * 1.9 + 0.3, s * (end + 0.45), 8.8, 9.2)
        S.block("ashlar", d * 1.9 - 0.23, s * end, d * 1.9 + 0.23, s * (end + 0.38), 9.2, 11.0)
    a, b = (0, s * 7.0), (0, s * (end - 0.7))
    S.ridge(a, b, r - 0.2, 21.3, 23.5, C)


def choir(s):
    u0, u1, h = 7.0, 35.6, 6.9
    mids = [u0 + (u1 - u0) * (k + 0.5) / 5 for k in range(5)]
    a, b = run(u0, u1, h, s)
    S.wall(a, b, 6, 21.7, [lancet(abs(m - a[0]), 11.4, 1.9, 6.6, lights=2, bar=0.2, panels=False) for m in mids], kind=B, deep=0.75)
    edge(a, b, 21.7, 22.4)
    for k in range(6):
        S.buttress((u0 + (u1 - u0) * k / 5, s * h), (0, s), [(0.6, 19.8)], 1.0, B)
    # Aisles in two steps.
    a, b = run(u0, 25.4, 10.6, s)
    S.wall(a, b, 5, 9.2, [dict(at=2 + 3.1 * k, sill=6.9, wide=1.0, spring=1.4, arch="flat", hood=False) for k in range(6)], kind=B, deep=0.4)
    S.lean(a, b, 3.7, 9.3, 9.8, C)
    edge(a, b, 9.2, 9.6)
    a, b = run(u0, 34.2, 15.5, s)
    S.wall(a, b, 0, 5.4, [lancet(1.9 + 3.35 * k, 1.5, 1.1, 1.9) for k in range(8)], kind=B, deep=0.5, strings=[(0.7, 0.3, 0.16)])
    S.lean(a, b, 5.0, 5.4, 6.4, C)
    S.block(C, 25.4, s * 6.9, 34.2, s * 10.6, 6.0, 6.5)
    edge(a, b, 5.4, 5.9)
    S.block(B, 25.0, s * 6.9, 25.4, s * 10.6, 5, 9.2)
    S.block(B, 34.0, s * 6.9, 38.2, s * 16.0, 0, 7.0, cap=C)
    S.block(B, 38.2, s * 4.9, 48.6, s * (13.9 if s > 0 else 13.6), 0, 6.6, cap=C)
    for k in range(3):
        S.block("glass", 39.4 + 3.3 * k, s * 13.6, 40.9 + 3.3 * k, s * 13.95, 1.4, 4.8)
    if s < 0:
        S.cone(C, [(40.6, -12.4), (46.4, -12.4), (46.4, -6.6), (40.6, -6.6)], 6.6, (43.5, -9.5, 7.9))
    for a, b in (run(34.0, 38.2, 16.0, s), run(38.2, 48.6, 13.9 if s > 0 else 13.6, s)):
        edge(a, b, 7.0 if a[1] * s > 15 else 6.6, 7.4 if a[1] * s > 15 else 7.0)
    a, b = ((48.6, 4.9), (48.6, 13.9)) if s > 0 else ((48.6, -13.6), (48.6, -4.9))
    edge(a, b, 6.6, 7.0)


def lady_chapel():
    h, x0, x1, top = 4.9, 35.6, 51.6, 12.6
    for s in (1, -1):
        a, b = run(x0, x1, h, s)
        S.wall(a, b, 0, top, [lancet(abs(m - a[0]), 7.4, 1.2, 3.0) for m in (38.4, 41.6, 44.8, 48.0)], kind=B, deep=0.6)
        edge(a, b, top, top + 0.7)
    turn = [(x1, -h), (x1 + 3.4, -h + 1.5), (x1 + 4.9, 0), (x1 + 3.4, h - 1.5), (x1, h)]
    turn = [(x1, -h), (x1 + 3.0, -h + 1.4), (x1 + 4.6, -1.6), (x1 + 4.6, 1.6), (x1 + 3.0, h - 1.4), (x1, h)]
    for a, b in zip(turn, turn[1:]):
        S.wall(a, b, 0, top, [lancet(math.dist(a, b) / 2, 3.2, 1.2, 6.8)], kind=B, deep=0.6)
        edge(a, b, top, top + 0.7)
    S.ridge((x0, 0), (x1, 0), h - 0.2, 12.7, 13.9, C)
    for a, b in zip(turn, turn[1:]):
        S.tri(C, (*a, 12.7), (*b, 12.7), (x1, 0, 13.9))
    # The choir's east gable over it, with the round window.
    S.wall((35.6, -6.9), (35.6, 6.9), 6, 22.0, [dict(at=6.9, sill=15.6, wide=4.2, spring=2.1, arch="round", lights=5, bar=0.16, hood=True)], kind=B, gable=24.4, deep=0.8)
    for s in (1, -1):
        S.block(B, 34.4, s * 5.4, 36.4, s * 7.4, 6, 23.0)
        S.block("ashlar", 34.3, s * 5.3, 36.5, s * 7.5, 23.0, 23.25)


both(nave)
west_front()
S.ridge((-57.6, 0), (-7, 0), 7.0, 21.9, 23.6, C)
tower()
transept(1, 16.4)
transept(-1, 15.7)
both(choir)
S.ridge((7, 0), (35.6, 0), 6.7, 21.9, 23.7, C)
lady_chapel()
print(S.write(sys.argv[1], TURN, COLORS), "triangles", {k: len(v) for k, v in S.faces.items()})
