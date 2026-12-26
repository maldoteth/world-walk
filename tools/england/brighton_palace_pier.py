"""Brighton Palace Pier: the deck on its iron legs, the halls, the domes and the rides at the end.
Plan and heights are measured in the national laser scan. Colors, windows and the seats of the rides are typical.

u runs across the pier, v runs along it toward the town. Heights in the script are above Ordnance Datum, and `SEA` is where the model's zero lies.
"""
import math, sys
import numpy as np
from gothic import Stone

SEA, TURN, DECK = -1.6, -4.9, 9.1
S = Stone()
COLORS = {"paint": "#f1eee6", "ashlar": "#e9e5da", "paint-red": "#b8352f", "paint-blue": "#3f79a8", "paint-yellow": "#e8bf45", "paint-green": "#5d8f79", "metal-legs": "#5b625f", "metal": "#d4d6d3", "wood-deck": "#9a8a74",
          "lead": "#c3c7c6", "lead-dark": "#8d9598", "glass": "#3c4c55", "lamp": "#ffe6b0", "gold": "#c79a3c"}


def beam(kind, a, b, r=0.12, sides=4):
    """A straight bar from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / max(np.linalg.norm(b - a), 1e-6)
    p = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
    p /= np.linalg.norm(p)
    q = np.cross(d, p)
    ring = [(math.cos(2 * math.pi * (k + 0.5) / sides) * p + math.sin(2 * math.pi * (k + 0.5) / sides) * q) * r for k in range(sides)]
    for k in range(sides):
        m, n = ring[k], ring[(k + 1) % sides]
        S.quad(kind, tuple(a + m), tuple(a + n), tuple(b + n), tuple(b + m))


def curve(points, closed=True, steps=5):
    """A smooth line through the points."""
    p = np.array(points, float)
    out = []
    for i in range(len(p) if closed else len(p) - 1):
        a, b, c, d = (p[(i + k) % len(p)] if closed else p[min(max(i + k, 0), len(p) - 1)] for k in (-1, 0, 1, 2))
        for t in np.arange(steps) / steps:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return out + ([out[0]] if closed else [p[-1]])


def coaster(points, rail, post, every=3):
    line = curve(points)
    for k, (a, b) in enumerate(zip(line, line[1:])):
        flat = np.array([-(b - a)[1], (b - a)[0], 0])
        side = flat / max(np.linalg.norm(flat), 1e-6) * 0.5
        for s in (-1, 1):
            beam(rail, a + s * side, b + s * side, 0.09, 3)
        beam(rail, a - (0, 0, 0.35), b - (0, 0, 0.35), 0.13, 3)
        beam(rail, a - side, a + side, 0.05, 3)
        if k % every == 0:
            beam(post, a - (0, 0, 0.4), (a[0], a[1], DECK), 0.13, 5)
        if k % (every * 2) == 0:
            beam(post, a - (0, 0, 0.6), (a[0] + side[0] * 4, a[1] + side[1] * 4, DECK), 0.08, 3)


def hall(u0, v0, u1, v1, high, roof="lead", low=DECK, bays=3.2, kind="paint", rise=0.0, top=True):
    """A light hall with a window in each bay, and a flat roof or one with a ridge along v."""
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
        long = math.dist(a, b)
        n = max(1, round(long / bays))
        S.wall(a, b, low, high, [dict(at=long * (k + 0.5) / n, sill=low + 0.7, wide=long / n * 0.66, spring=max(0.5, (high - low) * 0.42), arch="round", lights=2, bar=0.09, hood=False) for k in range(n)], kind=kind, deep=0.25,
               strings=[(high - 0.35, 0.22, 0.2)])
    if top and rise:
        S.ridge(((u0 + u1) / 2, v0), ((u0 + u1) / 2, v1), (u1 - u0) / 2 - 0.05, high, high + rise, kind=roof)
        for v, a, b in ((v0, u0, u1), (v1, u1, u0)):
            f = [(a, v, high), (b, v, high), ((u0 + u1) / 2, v, high + rise)]
            S.tri(kind, *f)
    elif top:
        S.block(roof, u0 - 0.2, v0 - 0.2, u1 + 0.2, v1 + 0.2, high - 0.05, high + 0.15)


def round_ride(at, r, high, colors=("paint-red", "paint"), tip=2.4, horses=True):
    """A roundabout: a striped tent on posts, over a round floor."""
    u, v = at
    n = 20
    eaves = high - tip
    ring = lambda q, z, k: (u + q * math.cos(2 * math.pi * k / n), v + q * math.sin(2 * math.pi * k / n), z)
    S.turned([(r, DECK), (r, DECK + 0.35), (0, DECK + 0.35)], "wood", 24, at)
    S.turned([(1.1, DECK + 0.35), (1.1, eaves)], "gold", 12, at)
    for k in range(n):
        c = colors[k % 2]
        S.tri(c, ring(r, eaves, k), ring(r, eaves, k + 1), (u, v, high))
        S.quad(colors[(k + 1) % 2], ring(r, eaves - 0.7, k), ring(r, eaves - 0.7, k + 1), ring(r, eaves, k + 1), ring(r, eaves, k))
        S.quad("lamp", ring(r + 0.03, eaves - 0.14, k), ring(r + 0.03, eaves - 0.14, k + 1), ring(r + 0.03, eaves, k + 1), ring(r + 0.03, eaves, k))
        S.tri("paint", ring(r, eaves, k + 1), ring(r, eaves, k), (u, v, eaves + 0.05))
        if k % 2 == 0:
            beam("gold", ring(r * 0.94, DECK + 0.3, k), ring(r * 0.94, eaves, k), 0.06)
            if horses:
                for q, lift in ((0.78, 0.9 + 0.4 * (k % 4 == 0)), (0.55, 1.2 - 0.4 * (k % 4 == 0))):
                    a, b, c = np.array(ring(r * q, DECK + lift, k - 0.6)), np.array(ring(r * q, DECK + lift, k + 0.5)), np.array(ring(r * q, DECK + lift + 0.75, k + 0.95))
                    beam("paint", a, b, 0.26, 6)
                    beam("paint", b, c, 0.15, 5)
                    beam("gold", ring(r * q, DECK + 0.3, k), ring(r * q, eaves, k), 0.035, 3)


def spider(at, arms, r, high, colors):
    """A ride with cars on arms around a mast."""
    u, v = at
    S.turned([(r * 0.95, DECK), (r * 0.95, DECK + 0.4), (0, DECK + 0.4)], "metal", 24, at)
    S.turned([(1.0, DECK), (0.8, DECK + 1.4), (0.35, high - 0.6), (0, high)], colors[0], 12, at)
    for k in range(arms):
        a = 2 * math.pi * k / arms
        end = (u + r * math.cos(a), v + r * math.sin(a), DECK + 1.6 + 1.2 * math.sin(3 * a))
        beam(colors[1], (u, v, DECK + 2.2), end, 0.16)
        S.turned([(0.1, end[2] - 0.8), (0.85, end[2] - 0.6), (1.0, end[2] + 0.1), (0.7, end[2] + 0.15), (0.6, end[2] - 0.3), (0, end[2] - 0.35)], colors[k % 2], 10, end[:2])


def lamps(line, every=9.0):
    """The railing along an edge of the deck, with its lamps. The line has the deck on its left."""
    since = every / 2
    for a, b in zip(line, line[1:]):
        a, b = np.array([*a, DECK], float), np.array([*b, DECK], float)
        long = np.linalg.norm(b - a)
        d = (b - a) / long
        for z, r in ((1.12, 0.05), (0.62, 0.025), (0.2, 0.025)):
            beam("paint", a + (0, 0, z), b + (0, 0, z), r)
        n = max(1, round(long / 1.9))
        for k in range(n):
            q = a + d * long * k / n
            beam("paint", q, q + (0, 0, 1.12), 0.04, 3)
        while since < long:
            q = a + d * since
            beam("paint-green", q, q + (0, 0, 3.7), 0.07, 5)
            S.turned([(0.05, DECK + 3.7), (0.26, DECK + 3.85), (0.3, DECK + 4.1), (0.16, DECK + 4.35), (0, DECK + 4.42)], "lamp", 8, tuple(q[:2]))
            since += every
        since -= long


# The deck: its left and right edges from the town out to the pier head.
left = [(-5.4, 262), (-5.4, 202), (-13, 200), (-13, 190), (-12, 166), (-15.6, 163), (-15.6, 140), (-12, 134), (-12, 106), (-7.8, 97), (-7.8, 77), (-13.4, 76.5), (-13.4, 52), (-7.6, 51), (-7.6, 22), (-9.5, 8), (-13.4, 0), (-18.2, -14), (-19.3, -28), (-17.6, -42), (-13.4, -55), (-9.4, -68), (-8.6, -80), (-8.4, -113), (-30, -113)]
right = [(7.4, 262), (7.4, 202), (13, 200), (13, 190), (12, 166), (16.2, 163), (16.2, 140), (12.5, 134), (12.5, 106), (8, 97), (8, 77), (12.6, 76.5), (12.6, 52), (6, 51), (6, 22), (7, 8), (10.8, 0), (14.8, -14), (16.4, -28), (14.6, -42), (10.4, -55), (6.6, -68), (4.8, -80), (4.6, -113), (24, -113)]
head = [(-30, -113), (-50, -138), (-50, -232), (-30, -257), (22, -257), (44.6, -232), (44.6, -140), (24, -113)]
outline = left + head[1:-1] + right[::-1]
S.prism("wood-deck", outline, DECK - 0.35, DECK, bottom=True)
grow = [np.array(p) for p in outline]
for a, b in zip(grow, grow[1:] + grow[:1]):
    if min(a[1], b[1]) > 255:
        continue
    beam("paint-green", (*a, DECK - 0.75), (*b, DECK - 0.75), 0.42)
lamps(left[1:] + head[1:4])
lamps(head[3:-1] + right[::-1][:-1])
# Iron legs, in rows across the deck, with crossed ties.
import shapely
floor = shapely.Polygon(outline).buffer(-0.7)
for v in np.arange(-252, 236, 9.2):
    row = shapely.LineString([(-60, v), (60, v)]).intersection(floor)
    for piece in getattr(row, "geoms", [row]):
        if piece.is_empty:
            continue
        u0, _, u1, _ = piece.bounds
        n = max(1, round((u1 - u0) / 6.5))
        spots = [u0 + (u1 - u0) * k / n for k in range(n + 1)]
        for k, u in enumerate(spots):
            beam("metal-legs", (u, v, SEA - 6), (u, v, DECK - 0.5), 0.24, 6)
            if k:
                w = spots[k - 1]
                beam("metal-legs", (w, v, 0.6), (u, v, 7.6), 0.05, 3)
                beam("metal-legs", (u, v, 0.6), (w, v, 7.6), 0.05, 3)
                beam("metal-legs", (w, v, 7.9), (u, v, 7.9), 0.14)
                beam("metal-legs", (w, v, 0.4), (u, v, 0.4), 0.08, 3)
# The glazed shelter along the middle.
for u, v0, v1 in ((1.5, 198, 247), (0.0, 77, 105), (0.0, 1, 51), (-2.0, -151, -58)):
    n = round((v1 - v0) / 3)
    for s in (1, -1):
        for k in range(n):
            a, b = v0 + (v1 - v0) * k / n, v0 + (v1 - v0) * (k + 1) / n
            f = [(u + s * 0.12, a + 0.08, DECK + 0.75), (u + s * 0.12, b - 0.08, DECK + 0.75), (u + s * 0.12, b - 0.08, DECK + 2.1), (u + s * 0.12, a + 0.08, DECK + 2.1)]
            S.quad("glass", *(f if s > 0 else f[::-1]))
            beam("paint", (u + s * 1.7, a, DECK), (u + s * 1.7, a, DECK + 2.2), 0.06)
            beam("paint", (u, a, DECK + 1.9), (u + s * 1.7, a, DECK + 2.25), 0.05, 3)
        S.block("wood-deck", u + s * 0.2, v0, u + s * 0.75, v1, DECK + 0.4, DECK + 0.48)
    S.block("paint", u - 0.1, v0, u + 0.1, v1, DECK, DECK + 2.3)
    S.block("lead", u - 1.95, v0 - 0.2, u + 1.95, v1 + 0.2, DECK + 2.25, DECK + 2.45)
# The Palace of Fun, a long hall under a round roof, with a dome across its middle.
hall(-8.2, 107, 8.4, 186, 12.3, top=False, bays=3.6)
arc = [(8.6, 12.2), (8.1, 13.2), (6.9, 14.4), (5.0, 15.6), (2.6, 16.5), (0, 16.85)]
arc = [(u + 0.1, z) for u, z in arc] + [(-u + 0.1, z) for u, z in arc[:-1][::-1]]
for v0, v1 in ((107, 155), (155, 186)):
    n = round((v1 - v0) / 3.6)
    for k in range(n):
        a, b = v0 + (v1 - v0) * k / n, v0 + (v1 - v0) * (k + 1) / n
        for (p, z), (q, w) in zip(arc, arc[1:]):
            S.quad("lead", (p, a, z), (p, b, z), (q, b, w), (q, a, w))
            S.quad("paint", (p, a, z + 0.09), (p, a + 0.24, z + 0.09), (q, a + 0.24, w + 0.09), (q, a, w + 0.09))
for v, s in ((107, -1), (186, 1)):
    ends = [(u, v, z) for u, z in arc]
    for p, q in zip(ends[1:-1], ends[2:]):
        S.tri("paint", *((ends[0], p, q) if s > 0 else (ends[0], q, p)))
    for k in range(9):
        a = math.pi * (k + 0.5) / 9
        p = [(0.1 + r * math.cos(a + d), v + s * 0.06, 12.5 + r * 0.52 * math.sin(a + d)) for r, d in ((2.2, -0.12), (6.6, -0.14), (6.6, 0.14), (2.2, 0.12))]
        S.quad("glass", *(p if s < 0 else p[::-1]))
eight = lambda r, z, n=28, stretch=0.84: [(0.1 + r * math.cos(2 * math.pi * k / n), 155 + stretch * r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
dome = [(10.4, 9.1), (10.4, 13.6), (10.9, 13.7), (10.9, 14.1), (10.0, 14.7), (8.4, 16.5), (6.3, 17.8), (3.8, 18.6), (1.3, 19.1), (1.3, 20.0), (0.9, 20.3), (0.02, 21.4)]
for (r0, z0), (r1, z1) in zip(dome, dome[1:]):
    a, b = eight(r0, z0), eight(r1, z1)
    for k in range(28):
        j = (k + 1) % 28
        S.quad("paint" if z1 < 14.5 or 19 < z1 < 20.1 else "lead", a[k], a[j], b[j], b[k])
beam("paint", (0.1, 155, 21), (0.1, 155, 25), 0.06)
S.quad("paint-red", (0.1, 155, 23.9), (1.9, 155, 23.9), (1.9, 155, 25), (0.1, 155, 25))
S.quad("paint-red", (0.1, 155, 25), (1.9, 155, 25), (1.9, 155, 23.9), (0.1, 155, 23.9))
for u in (-8.2, 8.4):
    for v in (186, 107):
        S.turned([(1.35, DECK), (1.35, 15.4), (1.6, 15.5), (1.6, 15.8)], "paint", 8, (u, v))
        S.onion((u, v), 1.45, 15.8, 2.6, "lead", 14)
        S.turned([(1.4, 15.42), (1.62, 15.5)], "lamp", 8, (u, v))
# The small towers of the gate at the town end.
for u in (-10.4, 10.6):
    S.turned([(1.5, DECK), (1.5, 11.6), (1.75, 11.7), (1.75, 11.95)], "paint", 8, (u, 199.5))
    S.onion((u, 199.5), 1.55, 11.9, 2.0, "lead", 12)
# Two halls beyond.
for u in (-6.7, 6.0):
    hall(u - 6.2, 52.6, u + 6.2, 76, 12.1, rise=1.4)
hall(-7.2, -51, 4.8, -5, 12.9, rise=0.6)
hall(-12.6, -38, 9.0, -17, 12.2)
tent = [(-12.8, -38.2), (9.2, -38.2), (9.2, -16.8), (-12.8, -16.8)]
S.prism("lead", tent, 12.2, 12.4)
mid = (-1.8, -27.5)
for k in range(4):
    a, b = tent[k], tent[(k + 1) % 4]
    c = [(mid[0] + (p[0] - mid[0]) * 0.16, mid[1] + (p[1] - mid[1]) * 0.16) for p in (a, b)]
    S.quad("lead", (*a, 12.4), (*b, 12.4), (*c[1], 15.6), (*c[0], 15.6))
S.turned([(1.7, 15.3), (1.7, 17.0), (2.0, 17.1), (2.0, 17.3), (0.05, 19.0)], "paint", 8, mid)
# The great dome on the pier head.
C, R = (-2.4, -176.6), 18.4
n = 40
at = lambda r, z, k: (C[0] + r * math.cos(2 * math.pi * k / n), C[1] + r * math.sin(2 * math.pi * k / n), z)
for k in range(n):
    S.quad("paint", at(R, DECK, k), at(R, DECK, k + 1), at(R, DECK + 0.6, k + 1), at(R, DECK + 0.6, k))
    S.quad("glass", at(R - 0.1, DECK + 0.6, k), at(R - 0.1, DECK + 0.6, k + 1), at(R - 0.1, 11.7, k + 1), at(R - 0.1, 11.7, k))
    beam("paint", at(R, DECK, k), at(R, 11.8, k), 0.12)
    S.quad("paint", at(R + 0.5, 11.6, k), at(R + 0.5, 11.6, k + 1), at(R + 0.5, 12.1, k + 1), at(R + 0.5, 12.1, k))
    S.quad("lamp", at(R + 0.54, 11.62, k), at(R + 0.54, 11.62, k + 1), at(R + 0.54, 11.74, k + 1), at(R + 0.54, 11.74, k))
    S.quad("paint", at(R - 0.2, 11.6, k), at(R - 0.2, 11.6, k + 1), at(R + 0.5, 11.6, k + 1), at(R + 0.5, 11.6, k))
    for (r0, z0), (r1, z1) in zip(roof := [(R + 0.5, 12.1), (16.6, 13.4), (13.6, 15.2), (10.0, 16.9), (6.0, 18.2), (2.0, 18.95)], roof[1:]):
        S.quad("lead" if k % 4 else "lead-dark", at(r0, z0, k), at(r0, z0, k + 1), at(r1, z1, k + 1), at(r1, z1, k))
S.turned([(2.0, 18.9), (2.0, 19.9), (2.3, 20.0), (0.05, 21.4)], "paint", 12, C)
beam("paint", (*C, 21), (*C, 25.5), 0.07)
# Halls and stalls around it.
hall(23, -168, 37, -145.5, 13.3, kind="paint-blue")
hall(23, -182, 41.6, -168, 14.5)
for u, v, z in ((23.4, -146.6, 16.4), (32, -146.6, 15.0), (23.4, -180.6, 17.6), (32.6, -180.6, 16.2)):
    S.turned([(1.5, DECK), (1.5, z - 1.8), (1.8, z - 1.7), (1.8, z - 1.4)], "paint", 8, (u, v))
    S.onion((u, v), 1.6, z - 1.4, 2.4, "paint-red", 14)
hall(-49.4, -176, -38.6, -151, 18.3, kind="paint-yellow", bays=4)
S.block("paint-red", -44, -176, -39, -170, 18.3, 20.6)
S.cone("lead-dark", [(-44.4, -176.4), (-38.6, -176.4), (-38.6, -169.6), (-44.4, -169.6)], 20.6, (-41.5, -173, 22.4))
hall(5, -123.5, 18.4, -115, 12.2, rise=0.9)
hall(-21.4, -222, -8.8, -200, 13.0, kind="paint-red", rise=0.6)
hall(17, -201.6, 27.5, -184.5, 12.4, kind="paint-yellow")
hall(24, -218.5, 30, -210, 11.8, kind="paint-red")
hall(-32.4, -220, -28, -203, 11.6, kind="paint-blue")
for u, v, a, b, c in ((-11, -132.5, 5.6, 11, "paint-red"), (6.4, -133, 5, 9.5, "paint-blue"), (25, -230.5, 8, 5, "paint-green"), (-8, -210, 2.4, 2.4, "paint-red"), (3.6, -227, 13.5, 11, "paint-blue")):
    z = 10.4 if a > 13 else 12.6
    hall(u - a / 2, v - b / 2, u + a / 2, v + b / 2, z, kind=c, rise=0 if a > 13 else 0.7)
# The helter-skelter: a striped tower with a slide around it.
H = (-45, -145)
for k in range(9):
    r0, r1 = 2.3 - 0.1 * k, 2.2 - 0.1 * k
    z = DECK + 1.15 * k
    S.turned([(r0, z), (r1, z + 1.15)], "paint-red" if k % 2 else "paint-yellow", 16, H)
S.turned([(1.9, 19.45), (1.9, 19.6), (1.9, 19.7)], "paint", 16, H)
for k in range(8):
    a = math.pi / 4 * k
    beam("paint", (H[0] + 1.35 * math.cos(a), H[1] + 1.35 * math.sin(a), 19.4), (H[0] + 1.35 * math.cos(a), H[1] + 1.35 * math.sin(a), 21.2), 0.08)
S.turned([(1.9, 21.1), (1.9, 21.3), (0.05, 23.0)], "paint-red", 16, H)
turns = np.linspace(0, 3.2, 72)
slide = [(H[0] + (3.6 - 0.3 * t) * math.cos(2 * math.pi * t), H[1] + (3.6 - 0.3 * t) * math.sin(2 * math.pi * t), DECK + 0.5 + 2.95 * t) for t in turns]
for (a, b), t in zip(zip(slide, slide[1:]), turns):
    inner = [(H[0] + (p[0] - H[0]) * 0.62, H[1] + (p[1] - H[1]) * 0.62, p[2] - 0.05) for p in (a, b)]
    S.quad("paint-blue", a, b, inner[1], inner[0])
    S.quad("paint-blue", inner[0], inner[1], b, a)
    for g in ((a, b), (b, a)):
        S.quad("paint-yellow", g[0], g[1], (*g[1][:2], g[1][2] + 0.45), (*g[0][:2], g[0][2] + 0.45))
# Roundabouts, and rides with arms.
round_ride((10.5, -209.5), 8.4, 13.9)
round_ride((-37.6, -228.4), 8.2, 13.1, ("paint-blue", "paint"), 1.6, False)
round_ride((-35.2, -134.4), 6.4, 13.6, ("paint-yellow", "paint-red"), 1.8, False)
round_ride((-20.6, -138.6), 3.9, 12.3, ("paint-blue", "paint-yellow"), 1.3, False)
spider((-21, -122), 8, 8.4, 16.1, ("paint-red", "metal"))
spider((-25, -156), 8, 7.4, 13.4, ("paint-blue", "metal"))
for u, v in ((19.6, -131), (27, -136.4)):
    spider((u, v), 6, 2.6, 13.0, ("paint-yellow", "metal"))
# The three rides on rails. Their lines and heights follow the scan.
coaster([(-19, -252, 17.0), (-19.5, -246, 18.0), (-19, -241, 18.0), (-16, -237.5, 17.2), (-10, -237, 14.2), (-4, -237.5, 14.2), (0, -238, 16.6), (3.5, -240, 18.6), (4, -246, 19.0), (4, -252, 18.4), (6.3, -254.5, 14.6), (8, -252, 14.2), (8.5, -246, 17.6), (8.5, -240, 19.4), (11, -238, 19.2), (13, -241, 18.2), (13.5, -247, 14.4), (13.5, -252, 13.2), (16, -254.5, 13.4), (18, -252, 14.4), (18.6, -246, 16.4), (18.6, -241, 18.6), (21, -240, 17.0), (22.4, -246, 13.6), (20, -255.4, 11.8), (8, -256.2, 11.2), (-4, -256.2, 11.4), (-15, -255.4, 13.4)], "paint-red", "paint")
loop = [(6.2 + 0.5 * math.sin(a), -247 + 5.0 * math.sin(a), 15.6 - 5.4 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 14)[:-1]]
coaster(loop, "paint-red", "paint", 40)
coaster([(-46.5, -186, 20.4), (-45, -181, 20.4), (-39.5, -179, 20.0), (-34, -181, 18.6), (-32.5, -187, 18.8), (-34.5, -192, 17.6), (-40, -195, 14.6), (-44, -199, 12.4), (-46, -204, 13.8), (-46.5, -211, 17.6), (-44, -216, 17.6), (-39, -217.5, 16.4), (-34, -215, 13.8), (-32.6, -209, 13.6), (-33.4, -202, 14.8), (-37, -198, 13.2), (-42, -194, 14.2), (-46, -190, 18.6)], "paint-yellow", "paint-blue")
coaster([(29, -207, 12.0), (29, -199, 15.6), (29.5, -192, 18.4), (32, -185.6, 19.8), (36, -184.2, 19.6), (39.5, -187, 19.2), (40.5, -194, 15.8), (41, -205, 11.4), (39, -211, 10.4), (34, -212.5, 10.3), (30.5, -211, 10.6)], "paint-blue", "metal")
for kind, faces in S.faces.items():
    S.faces[kind] = [tuple((p[0], p[1], p[2] - SEA) for p in t) for t in faces]
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
