"""Winchester Cathedral. Plan, ridges, eaves, towers and buttresses are measured in the national laser scan. Windows and moldings follow each part's own period.

u runs east along the nave from the middle of the crossing, v runs north. Heights are above the lawn.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -16.913
S = Stone()
NAVE, AISLE = 8.4, 14.7


def bays(a, b, middles, **w):
    """The same window at several spots along u, for a wall that runs from a to b."""
    return [{**w, "at": abs(m - a)} for m in middles if min(a, b) < m < max(a, b)]


def nave():
    west, east = -86.6, -5.2
    piers = [-85.7 + 6.67 * k for k in range(1, 11)]
    mids = [-82.4 + 6.67 * k for k in range(0, 11)]
    aisle = dict(sill=4.4, wide=4.0, spring=5.4, arch="low", lights=4, major=2, transoms=[0.45], bar=0.17)
    clere = dict(sill=17.9, wide=3.5, spring=4.0, arch="low", lights=4, major=2, transoms=[0.4], bar=0.15)
    courses = [(1.1, 0.35, 0.22), (3.7, 0.24, 0.16), (13.6, 0.26, 0.2)]
    for side in (1, -1):
        end = -12.4 if side > 0 else -14.2
        a, b = ((end, AISLE), (west, AISLE)) if side > 0 else ((west, -AISLE), (end, -AISLE))
        S.wall(a, b, 0, 14.9, bays(a[0], b[0], mids, **aisle), strings=courses, deep=0.7)
        S.parapet(a, b, 14.9, 15.9)
        S.lean(a, b, AISLE - NAVE, 15.0, 16.4)
        a, b = ((east, NAVE), (west, NAVE)) if side > 0 else ((west, -NAVE), (east, -NAVE))
        S.wall(a, b, 16.0, 25.0, bays(a[0], b[0], mids + [-9.2], **clere), strings=[(17.3, 0.24, 0.16), (24.3, 0.26, 0.2)], deep=0.6)
        S.parapet(a, b, 25.0, 25.9)
        for p in piers:
            if side > 0:
                S.buttress((p, AISLE), (0, 1), [(1.9, 5.2), (1.35, 9.8), (0.75, 13.2)], 1.25)
            else:
                # The great buttresses of 1912, each a pier of its own with a half arch to the wall.
                S.buttress((p, -AISLE), (0, -1), [(0.9, 12.6)], 1.2)
                S.prism("ashlar", [(p - 0.75, -19.6), (p + 0.75, -19.6), (p + 0.75, -17.6), (p - 0.75, -17.6)], 0, 7.4)
                S.ridge((p, -19.7), (p, -17.5), 0.85, 7.4, 8.6, "ashlar", rolls=0)
                S.flyer((p, -17.7, 7.6), (p, -AISLE - 0.1, 12.0), 0.9, 0.8, 1.9)
            S.buttress((p, side * NAVE), (0, side), [(0.55, 23.2)], 0.8)
    S.ridge((west, 0), (east, 0), NAVE - 0.2, 25.2, 32.8)
    # The west front: the great window between two turrets, under a gable with a niche on top.
    great = dict(at=NAVE, sill=8.4, wide=10.6, spring=9.6, arch="low", lights=9, major=3, transoms=[0.2, 0.44, 0.7], bar=0.24)
    S.wall((west - 0.6, NAVE), (west - 0.6, -NAVE), 0, 25.6, [great, dict(at=NAVE, sill=0.1, wide=4.6, spring=3.3, arch="low", door=True, hood=False), dict(at=NAVE, sill=27.0, wide=2.6, spring=1.2, arch="point", lights=3, bar=0.12)],
           gable=34.0, deep=1.0, strings=[(7.6, 0.4, 0.3), (24.9, 0.3, 0.25)])
    S.wall((west, -NAVE), (west, NAVE), 25.0, 25.6, gable=34.0)
    for s in (1, -1):
        for k in range(7):
            # Panels on the gable's edge, stepping up toward the niche.
            y, z = NAVE * (1 - (k + 0.5) / 7), 25.6 + 8.4 * (k + 0.5) / 7
            S.block("ashlar", west - 0.8, s * (y - 0.62), west + 0.1, s * (y + 0.62), z - 0.4, z + 0.95)
    S.pinnacle(west - 0.4, 0, 33.6, 37.6, 0.75)
    # Upright panels over the whole front, as in the window.
    for k in range(-6, 7):
        v = k * 1.18
        head = 18.4 + 3.9 * math.sqrt(max(0, 1 - (v / 5.6) ** 2)) if abs(v) < 5.5 else 9.0
        S.block("ashlar", west - 0.74, v - 0.07, west - 0.5, v + 0.07, head, 24.7)
        if abs(v) > 1.5:
            S.block("ashlar", west - 0.74, v - 0.07, west - 0.5, v + 0.07, 25.1, 25.4 + 8.4 * (1 - abs(v) / NAVE))
    for z in (12.4, 16.6, 22.9):
        for s in (1, -1):
            S.block("ashlar", west - 0.74, s * 5.7, west - 0.5, s * 7.0, z, z + 0.16)
    for s in (1, -1):
        tower(west - 0.3, s * 7.9, 1.55, 29.2, 36.4)
        tower(west - 0.1, s * 14.2, 1.35, 16.8, 21.6)
        lit = dict(at=2.75, sill=6.2, wide=3.9, spring=5.0, arch="low", lights=4, major=2, transoms=[0.5], bar=0.17)
        a, b = ((west - 0.4, AISLE - 0.6), (west - 0.4, NAVE + 0.3)) if s > 0 else ((west - 0.4, -NAVE - 0.3), (west - 0.4, -AISLE + 0.6))
        S.wall(a, b, 0, 16.2, [lit, dict(at=2.75, sill=0.1, wide=2.6, spring=2.4, arch="low", door=True, hood=False)], strings=[(5.4, 0.35, 0.25)], gable=[(5.7, 16.2 if s > 0 else 17.0), (0, 17.0 if s < 0 else 16.2)], deep=0.8)
        S.parapet(a, b, 16.2, 17.2)
    # Three porches in front, under a gallery with a pierced edge.
    x0, x1 = -91.6, west - 0.6
    for v, half, top, door in ((0, 5.6, 7.2, 5.4), (10.9, 3.0, 5.9, 3.2), (-10.9, 3.0, 5.9, 3.2)):
        S.wall((x0, v + half), (x0, v - half), 0, top, [dict(at=half, sill=0.05, wide=door, spring=top * 0.42, arch="low", door=True)], deep=2.6 if v == 0 else 1.8, strings=[(top - 0.3, 0.35, 0.25)])
        S.wall((x0, v - half), (x1, v - half), 0, top)
        S.wall((x1, v + half), (x0, v + half), 0, top)
        S.quad("lead", (x0, v - half, top), (x1, v - half, top + 0.3), (x1, v + half, top + 0.3), (x0, v + half, top))
        S.parapet((x0, v + half), (x0, v - half), top, top + 1.05, 0.35, pierced=True)
        for s in (1, -1):
            S.buttress((x0, v + s * (half - 0.45)), (-1, 0), [(0.9, top * 0.55), (0.5, top - 0.5)], 0.8)


def tower(u, v, r, shaft, tip, sides=8):
    """An eight-sided stair turret with panels and a crocketed cap."""
    ring = lambda q: [(u + q * math.cos(math.pi / sides + 2 * math.pi * k / sides), v + q * math.sin(math.pi / sides + 2 * math.pi * k / sides)) for k in range(sides)]
    S.prism("ashlar", ring(r * 1.12), 0, 2.2)
    S.prism("ashlar", ring(r), 2.2, shaft, top=False)
    for z in np.arange(6.5, shaft - 1, 6.2):
        S.prism("ashlar", ring(r * 1.09), z, z + 0.32)
    for k in range(sides):
        a = 2 * math.pi * k / sides + math.pi / sides
        S.prism("ashlar", [(u + r * math.cos(a) * 1.05 + 0.1 * math.cos(t), v + r * math.sin(a) * 1.05 + 0.1 * math.sin(t)) for t in (0.8, 2.4, 3.9, 5.5)], 2.2, shaft)
    S.prism("ashlar", ring(r * 1.16), shaft, shaft + 0.45)
    S.cone("ashlar", ring(r * 0.96), shaft + 0.45, (u, v, tip - 0.5))
    for k in range(sides):
        a = 2 * math.pi * k / sides + math.pi / sides
        S.pinnacle(u + r * 1.05 * math.cos(a), v + r * 1.05 * math.sin(a), shaft + 0.4, shaft + 2.3, 0.16)
    S.pinnacle(u, v, tip - 1.3, tip, 0.2)


def norman(at, sill, wide, spring, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="round", **k)


def crossing():
    """The low Norman tower, with three round-headed openings a side."""
    u0, u1, v0, v1 = -5.2, 9.4, -9.0, 6.4
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
        long = math.hypot(b[0] - a[0], b[1] - a[1])
        upper = [norman(long * (k + 0.5) / 3, 35.2, 2.3, 2.7, lights=2, panels=False, bar=0.3, glass="wood") for k in range(3)]
        lower = [norman(long * (k + 0.5) / 5, 32.6, 0.9, 1.1, glass="ashlar", hood=False) for k in range(5)]
        S.wall(a, b, 25.0, 41.2, upper + lower, strings=[(34.6, 0.3, 0.22), (31.9, 0.3, 0.22), (40.4, 0.35, 0.28)], deep=0.75)
        S.parapet(a, b, 41.2, 42.4, 0.5)
        for k in range(4):
            t = min(max(k / 3, 0.035), 0.965)
            d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
            S.buttress((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (d[1], -d[0]), [(0.42, 40.0)], 0.95 if k in (0, 3) else 0.6)
    m = ((u0 + u1) / 2, (v0 + v1) / 2)
    S.cone("lead", [(u0 + 0.3, v0 + 0.3), (u1 - 0.3, v0 + 0.3), (u1 - 0.3, v1 - 0.3), (u0 + 0.3, v1 - 0.3)], 41.5, (*m, 44.3))
    S.pinnacle(*m, 44.0, 45.6, 0.12)


def transept(side, mid, end, core, west, east, ridge, eaves):
    """One arm: a tall middle with aisles west and east. All Norman, so every arch is round."""
    a = 6.4 if side > 0 else -9.0
    lo, hi = min(a, end), max(a, end)
    spots = [lo + (hi - lo) * (k + 0.5) / 4 for k in range(4)]
    low = lambda wall, flip: [norman(abs((hi if flip else lo) - m), 4.6, 1.9, 3.4, lights=1) for m in spots] + [norman(abs((hi if flip else lo) - m), 10.4, 1.7, 2.0) for m in spots]
    high = lambda flip: [norman(abs((hi if flip else lo) - m), 18.6, 1.8, 2.8) for m in spots]
    S.wall((west, hi), (west, lo), 0, 14.2, low(west, True), strings=[(1.1, 0.35, 0.22), (9.6, 0.26, 0.18), (13.5, 0.26, 0.2)], deep=0.8)
    S.wall((east, lo), (east, hi), 0, 14.2, low(east, False), strings=[(1.1, 0.35, 0.22), (9.6, 0.26, 0.18), (13.5, 0.26, 0.2)], deep=0.8)
    S.parapet((west, hi), (west, lo), 14.2, 14.9)
    S.parapet((east, lo), (east, hi), 14.2, 14.9)
    S.lean((west, hi), (west, lo), mid - core - west, 14.3, 15.8)
    S.lean((east, lo), (east, hi), east - mid - core, 14.0, 15.6)
    S.wall((mid - core, hi), (mid - core, lo), 15, eaves, high(True), strings=[(eaves - 0.7, 0.28, 0.2), (18.0, 0.24, 0.16)], deep=0.7)
    S.wall((mid + core, lo), (mid + core, hi), 15, eaves, high(False), strings=[(eaves - 0.7, 0.28, 0.2), (18.0, 0.24, 0.16)], deep=0.7)
    S.parapet((mid - core, hi), (mid - core, lo), eaves, eaves + 0.8)
    S.parapet((mid + core, lo), (mid + core, hi), eaves, eaves + 0.8)
    for m in [lo + (hi - lo) * k / 4 for k in range(5)]:
        for u, out in ((west, -1), (east, 1)):
            S.buttress((u, m), (out, 0), [(0.55, 13.3)], 1.3)
        for u, out in ((mid - core, -1), (mid + core, 1)):
            S.buttress((u, m), (out, 0), [(0.35, eaves - 1)], 1.0)
    S.ridge((mid, a), (mid, end - side * 0.5), core - 0.2, eaves + 0.1, ridge)
    # The end wall: three rows of round windows, and a wheel or a round light in the gable.
    f, g = ((east, end), (west, end)) if side > 0 else ((west, end), (east, end))
    long = east - west
    inside = lambda u: abs(f[0] - u)
    tall = [norman(inside(mid + d), z, 2.0, h) for d in (-3.9, 0, 3.9) for z, h in ((5.0 if side > 0 else 11.4, 3.6 if side > 0 else 1.6), (15.4, 2.4), (20.2, 2.2))]
    sides = [norman(inside(u), z, 1.7, 2.6) for u in ((west + mid - core) / 2, (east + mid + core) / 2) for z in ((4.8, 10.0) if side > 0 else (10.9,))]
    wheel = dict(at=inside(mid), sill=26.0, wide=3.0, spring=1.6, arch="round", lights=4, bar=0.15)
    p, q = sorted((inside(mid - core), inside(mid + core)))
    S.wall(f, g, 0, 15.0, tall + sides + [wheel], gable=[(long, 14.6), (q, 15.8), (q, eaves + 0.4), ((p + q) / 2, ridge + 0.9), (p, eaves + 0.4), (p, 15.8), (0, 14.6)], strings=[(1.1, 0.35, 0.22)], deep=0.85)
    back = [(mid + core, eaves + 0.4), (mid, ridge + 0.9), (mid - core, eaves + 0.4)]
    for (u, z), (u2, z2) in zip(back, back[1:]):
        S.quad("ashlar", (u, end, z), (u2, end, z2), (u2, end - side * 0.6, z2), (u, end - side * 0.6, z))
    for u in (west, mid - core, mid + core, east):
        S.buttress((u, end), (0, side), [(0.7, 13.6 if u in (west, east) else eaves - 1.5)], 1.6)
        if u not in (west, east):
            S.pinnacle(u, end - side * 0.4, eaves, eaves + 4.4, 0.7)
        else:
            S.pinnacle(u, end - side * 0.4, 14.4, 17.4, 0.55)


def choir():
    u0, u1, mid, half, out = 9.4, 36.2, -1.6, 7.3, 13.3
    piers, mids = [16.3, 23.0, 29.7], [13.0, 19.6, 26.3, 32.8]
    for s in (1, -1):
        v, w = mid + s * half, mid + s * (out + 1.3)
        a, b = ((u1, v), (u0, v)) if s > 0 else ((u0, v), (u1, v))
        S.wall(a, b, 13, 24.8, bays(a[0], b[0], mids, sill=15.9, wide=4.4, spring=4.9, arch="low", lights=4, major=2, transoms=[0.45], bar=0.15), strings=[(15.3, 0.24, 0.16), (24.2, 0.28, 0.22)], deep=0.55)
        S.parapet(a, b, 24.8, 26.0, 0.35, pierced=True)
        a, b = ((u1, w), (15.8 if s > 0 else 15.4, w)) if s > 0 else ((15.4, w), (u1, w))
        S.wall(a, b, 0, 13.0, bays(a[0], b[0], mids, sill=3.6, wide=4.2, spring=5.0, arch="low", lights=4, major=2, transoms=[0.45], bar=0.16), strings=[(1.1, 0.35, 0.22), (12.3, 0.26, 0.2)], deep=0.6)
        S.parapet(a, b, 13.0, 14.1, 0.35, pierced=True)
        S.lean((u1, w) if s > 0 else (u0, w), (u0, w) if s > 0 else (u1, w), abs(w - v), 13.1, 14.2)
        for p in piers + [u1]:
            S.buttress((p, w), (0, s), [(1.9, 6.0), (1.4, 11.0)], 1.1)
            S.prism("ashlar", [(p - 0.5, w - 0.2 * s - 0.9), (p + 0.5, w - 0.2 * s - 0.9), (p + 0.5, w - 0.2 * s + 0.9), (p - 0.5, w - 0.2 * s + 0.9)], 12.5, 16.4)
            S.pinnacle(p, w - 0.2 * s, 16.2, 20.4, 0.45)
            S.flyer((p, w - s * 0.9, 16.6), (p, v + s * 0.1, 21.4), 0.55, 0.7, 1.6)
            S.pinnacle(p, v + s * 0.15, 24.6, 28.6, 0.34)
    S.ridge((u0, mid), (u1, mid), half - 0.2, 25.0, 31.6)
    # The east gable over the retrochoir, with its great window and a turret on each side.
    S.wall((u1, mid - half), (u1, mid + half), 14, 25.2, [dict(at=half, sill=16.6, wide=8.2, spring=4.6, arch="low", lights=7, major=0, transoms=[0.42], bar=0.17), dict(at=half, sill=26.4, wide=1.8, spring=1.3, arch="point", lights=2, bar=0.12)], gable=32.6, strings=[(16.0, 0.26, 0.2)], deep=0.6)
    for s in (1, -1):
        tower(u1, mid + s * half, 0.95, 27.0, 31.6)
    S.pinnacle(u1 - 0.1, mid, 32.2, 34.8, 0.34)


def lancets(at, sill, tall, n=3, wide=0.95, gap=1.45):
    return [dict(at=at + (k - (n - 1) / 2) * gap, sill=sill, wide=wide, spring=tall + (0.8 if n == 3 and k == 1 else 0), arch="tall") for k in range(n)]


def east_end():
    """The retrochoir of 1200, with its groups of lancets, then the Lady Chapel."""
    u0, u1, n, s, mid = 36.2, 59.6, 12.6, -16.6, -2.0
    mids = [u0 + (u1 - u0) * (k + 0.5) / 4 for k in range(4)]
    for a, b in (((u1, n), (u0, n)), ((u0, s), (u1, s))):
        S.wall(a, b, 0, 14.6, sum((lancets(abs(m - a[0]), 4.4, 4.8) for m in mids), []) + sum((lancets(abs(m - a[0]), 11.6, 1.1, 4, 0.7, 1.15) for m in mids), []), strings=[(1.1, 0.35, 0.22), (3.8, 0.24, 0.16), (10.9, 0.26, 0.18), (13.9, 0.28, 0.22)], deep=0.75)
        S.parapet(a, b, 14.6, 15.6)
        side = 1 if a[1] > 0 else -1
        for k in range(5):
            S.buttress((u0 + (u1 - u0) * k / 4, a[1]), (0, side), [(1.3, 8.2), (0.8, 12.6)], 1.2)
    # One wide, low lead roof.
    for v, eaves in ((n, 15.0), (s, 15.0)):
        p, q, r, t = (u0, v, eaves), (u1, v, eaves), (u1, mid, 19.0), (u0, mid, 19.0)
        S.quad("lead", *((q, p, t, r) if v > 0 else (p, q, r, t)))
        for i in range(1, 30):
            u = u0 + (u1 - u0) * i / 30
            S.quad("lead", (u - 0.05, v, eaves), (u + 0.05, v, eaves), (u + 0.05, mid, 19.1), (u - 0.05, mid, 19.1)) if v < 0 else S.quad("lead", (u + 0.05, v, eaves), (u - 0.05, v, eaves), (u - 0.05, mid, 19.1), (u + 0.05, mid, 19.1))
    S.wall((u1, s), (u1, n), 0, 15.0, gable=[(n - s, 15.0), (mid - s, 19.2), (0, 15.0)], windows=lancets(3.2, 4.4, 4.8) + lancets(n - s - 3.2, 4.4, 4.8), strings=[(1.1, 0.35, 0.22)], deep=0.7)
    for v in (n - 0.4, s + 0.4):
        tower(u1 - 0.6, v, 1.05, 15.6, 18.9)
    # Chapels on each side of the Lady Chapel.
    for v0, v1 in ((4.2, 10.2), (-13.6, -8.4)):
        S.wall((65.4, v0), (65.4, v1), 0, 13.2, lancets((v1 - v0) / 2, 4.4, 4.6), strings=[(1.1, 0.35, 0.22), (12.5, 0.26, 0.2)], deep=0.7)
        S.wall((u1, v0), (65.4, v0), 0, 13.2, lancets(3, 4.4, 4.6, 2))
        S.wall((65.4, v1), (u1, v1), 0, 13.2, lancets(3, 4.4, 4.6, 2), strings=[(1.1, 0.35, 0.22), (12.5, 0.26, 0.2)], deep=0.7)
        S.quad("lead", (u1, v0, 14.6), (65.4, v0, 13.6), (65.4, v1, 13.6), (u1, v1, 14.6))
        for a, b in (((65.4, v0), (65.4, v1)), ((u1, v0), (65.4, v0)), ((65.4, v1), (u1, v1))):
            S.parapet(a, b, 13.2, 14.2)
    x, a, b = 74.4, -7.8, 4.0
    seven = dict(sill=3.6, spring=6.6, arch="low", lights=7, transoms=[0.45], bar=0.14)
    S.wall((x, a), (x, b), 0, 15.6, [dict(at=(b - a) / 2, wide=7.4, **seven)], gable=18.6, strings=[(1.1, 0.35, 0.22), (2.9, 0.24, 0.16)], deep=0.7)
    for p, q in (((u1, a), (x, a)), ((x, b), (u1, b))):
        at = abs(70 - p[0])
        S.wall(p, q, 0, 15.6, [dict(at=at, wide=6.4, **seven)], strings=[(1.1, 0.35, 0.22), (2.9, 0.24, 0.16), (14.9, 0.26, 0.2)], deep=0.7)
        S.parapet(p, q, 15.6, 16.8, 0.35, notch=1.7)
    S.ridge((u1, (a + b) / 2), (x, (a + b) / 2), (b - a) / 2 - 0.2, 15.8, 18.2)
    for v, d in ((a, -1), (b, 1)):
        for u in (x - 0.5, 66.0):
            S.buttress((u, v), (0, d), [(1.5, 6.0), (1.0, 12.0)], 1.0)
            S.pinnacle(u, v, 15.6, 19.6, 0.42)
        S.buttress((x, v - d * 0.5), (1, 0), [(1.5, 6.0), (1.0, 12.0)], 1.0)


nave()
crossing()
transept(1, 2.7, 33.0, 8.0, -12.4, 16.0, 31.2, 25.0)
transept(-1, 1.4, -36.6, 8.0, -14.2, 15.4, 31.6, 25.0)
choir()
east_end()
# The library passage against the south transept.
S.wall((-14.2, -41.0), (15.0, -41.0), 0, 9.6, [norman(3 + 5.8 * k, 5.2, 1.5, 1.7, lights=2, bar=0.12) for k in range(5)] + [norman(3 + 5.8 * k, 0.1, 2.4, 1.9, door=True) for k in range(5)], strings=[(4.6, 0.26, 0.18)])
S.wall((15.0, -41.0), (15.0, -36.6), 0, 9.6)
S.wall((-14.2, -36.6), (-14.2, -41.0), 0, 9.6, [norman(2.2, 0.1, 2.2, 1.9, door=True)])
S.quad("lead", (-14.2, -41.0, 9.6), (15.0, -41.0, 9.6), (15.0, -36.6, 10.6), (-14.2, -36.6, 10.6))
S.parapet((-14.2, -41.0), (15.0, -41.0), 9.5, 10.2)
print(S.write(sys.argv[1], TURN), "triangles", {k: len(v) for k, v in S.faces.items()})
