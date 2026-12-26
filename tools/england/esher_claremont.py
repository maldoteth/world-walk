"""Claremont near Esher, built about 1770: nine windows wide and seven deep, over a basement, with a portico of four columns at the top of a broad flight of steps.
The plan, the portico, the terrace, the roofs and the chimneys are measured in the national laser scan. The windows, the balustrade and the columns follow its entry on the National Heritage List, 1030202.

u runs northeast along the front, v runs northwest through the house. Heights are above the drive.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = 53.5
S = Stone()
COLORS = {"brick": "#c3b48c", "stone": "#d8cfb8", "ashlar": "#cbc1a8", "slate": "#6d7278", "lead": "#8b9196", "paint": "#efece4", "wood": "#4d5a52", "glass": "#39434d", "iron": "#2f3336", "pot": "#b06d4c"}
FOOT, BASE, TOP = -1.5, 3.4, 14.0
W, E, F, B, P = -18.4, 19.0, -14.4, 16.8, -18.3
sash = lambda at, sill, wide, tall, bars, **k: dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=3, bar=0.07, sash=bars, stone="paint", hood=False, **k)
FLOORS = ((0.9, 1.5, 2), (4.5, 3.0, 5), (9.9, 2.0, 4))


def front(a, b, spots, heads=True, skip=(), door=None):
    """A front: windows in three rows, frames and small pediments, a stone band over the basement, a cornice and a balustrade."""
    a, b = np.array(a, float), np.array(b, float)
    long = float(np.hypot(*(b - a)))
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    put = lambda x, z, o: (*(a + d * x + n * o), z)
    slab = lambda x0, x1, z0, z1, o, k="stone": S.prism(k, [put(x0, 0, -0.05)[:2], put(x1, 0, -0.05)[:2], put(x1, 0, o)[:2], put(x0, 0, o)[:2]], z0, z1, bottom=True)
    holes = [sash(x, sill, 1.35, tall, bars) for i, x in enumerate(spots) for sill, tall, bars in FLOORS if not (i in skip and sill < 3) and not (door == i and 3 < sill < 6)]
    if door is not None:
        holes.append(dict(at=spots[door], sill=BASE + 0.15, wide=1.9, spring=3.4, arch="flat", lights=2, door=True, hood=False))
    S.wall(a, b, FOOT, TOP, holes, kind="brick", deep=0.3)
    slab(0, long, BASE - 0.25, BASE + 0.15, 0.16)
    slab(0, long, FOOT, 0.35, 0.12)
    for i, x in enumerate(spots):
        for sill, tall, _ in FLOORS:
            main, top = 3 < sill < 6, sill + tall
            if sill < 3 and i in skip:
                continue
            w = 0.95 if main and door == i else 0.68
            slab(x - w - 0.2, x - w, sill - 0.05, top, 0.1), slab(x + w, x + w + 0.2, sill - 0.05, top, 0.1), slab(x - w - 0.2, x + w + 0.2, top, top + 0.22, 0.12)
            if sill > 3:
                slab(x - w - 0.35, x + w + 0.35, sill - 0.28, sill - 0.05, 0.24)
            if sill > 9 and heads:
                slab(x - w - 0.35, x + w + 0.35, top + 0.4, top + 0.56, 0.32)
            if main and heads:
                # Pediments, pointed and curved in turn.
                r, z = w + 0.42, top + 0.42
                slab(x - r, x + r, z, z + 0.15, 0.34)
                rim = [(x - r, z + 0.15), (x + r, z + 0.15), (x, z + 0.68)] if i % 2 else [(x - r, z + 0.15), (x + r, z + 0.15)] + [(x + r * math.cos(t), z + 0.15 + 0.42 * math.sin(t)) for t in (0.6, 1.1, 1.57, 2.04, 2.54)]
                for j in range(1, len(rim) - 1):
                    S.tri("stone", put(*rim[0], 0.3), put(*rim[j], 0.3), put(*rim[j + 1], 0.3))
                for j in range(1, len(rim)):
                    p, q = rim[j], rim[(j + 1) % len(rim)]
                    S.quad("stone", put(*p, 0.3), put(*p, 0), put(*q, 0), put(*q, 0.3))
                # A balcony of thin iron rails.
                slab(x - 1.05, x + 1.05, sill - 0.22, sill - 0.08, 0.55)
                for k in range(8):
                    u = x - 1.0 + 2.0 * k / 7
                    S.prism("iron", [put(u - 0.02, 0, 0.48)[:2], put(u + 0.02, 0, 0.48)[:2], put(u + 0.02, 0, 0.52)[:2], put(u - 0.02, 0, 0.52)[:2]], sill - 0.08, sill + 0.75)
                S.prism("iron", [put(x - 1.03, 0, 0.46)[:2], put(x + 1.03, 0, 0.46)[:2], put(x + 1.03, 0, 0.54)[:2], put(x - 1.03, 0, 0.54)[:2]], sill + 0.75, sill + 0.81)
    slab(-0.1, long + 0.1, TOP - 0.95, TOP - 0.6, 0.18), slab(-0.35, long + 0.35, TOP - 0.3, TOP, 0.62)
    for k in range(int(long / 0.6)):
        slab(0.15 + k * 0.6, 0.4 + k * 0.6, TOP - 0.5, TOP - 0.3, 0.48)
    balusters(put(0, 0, -0.1), put(long, 0, -0.1), TOP)
    return put, slab


def balusters(a, b, z, tall=1.0, post=3.6):
    """A stone balustrade: posts, a rail and small round balusters."""
    a, b = np.array(a[:2], float), np.array(b[:2], float)
    long = float(np.hypot(*(b - a)))
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    box = lambda x0, x1, z0, z1, o: S.prism("stone", [tuple(a + d * x0 - n * o), tuple(a + d * x1 - n * o), tuple(a + d * x1 + n * o), tuple(a + d * x0 + n * o)], z0, z1, bottom=True)
    box(0, long, z, z + 0.18, 0.18), box(0, long, z + tall - 0.18, z + tall, 0.18)
    many = max(1, round(long / post))
    for k in range(many + 1):
        x = min(max(long * k / many, 0.25), long - 0.25)
        box(x - 0.25, x + 0.25, z, z + tall + 0.06, 0.22)
    for k in range(int(long / 0.42)):
        p = a + d * (0.21 + k * 0.42)
        S.turned([(0.06, z + 0.18), (0.11, z + 0.36), (0.05, z + tall - 0.18)], "stone", 5, tuple(p))


def column(u, v, low, high, r=0.52, half=False):
    """A tall round column with a base and a leafy capital."""
    S.block("stone", u - r * 1.35, v - r * 1.35, u + r * 1.35, v + r * 1.35, low, low + 0.25)
    S.turned([(r * 1.3, low + 0.25), (r * 1.3, low + 0.42), (r * 1.08, low + 0.5), (r, low + 0.62), (r, low + 3), (r * 0.86, high - 1.15), (r * 0.98, high - 1.1), (r * 0.86, high - 1.05), (r * 1.02, high - 0.72), (r * 0.94, high - 0.7), (r * 1.18, high - 0.36), (r * 1.1, high - 0.34), (r * 1.42, high - 0.12)], "stone", 20, (u, v))
    S.block("stone", u - r * 1.32, v - r * 1.32, u + r * 1.32, v + r * 1.32, high - 0.13, high, bottom=True)


def pediment(u0, u1, v, back, low, high):
    """A stone gable on a deep beam, with its slate roof running back to the house."""
    mid, s = (u0 + u1) / 2, 1 if back > v else -1
    S.block("stone", u0 - 0.45, min(v - 0.45 * s, back), u1 + 0.45, max(v - 0.45 * s, back), low, low + 0.28, bottom=True)
    a, b = (u0, v), (u1, v)
    if s < 0:
        a, b = b, a
    S.wall(a, b, low + 0.2, low + 0.3, kind="stone", gable=high - 0.2)
    f = v - 0.45 * s
    for e in (u0 - 0.45, u1 + 0.45):
        side = 1 if e > mid else -1
        lo, hi, t = (e, low + 0.28), (mid, high), 0.34
        q = [(*(lo[0], f), lo[1]), (*(hi[0], f), hi[1]), (*(hi[0], f), hi[1] + t), (*(lo[0], f), lo[1] + t)]
        S.quad("stone", *(q if side * s < 0 else q[::-1]))
        q = [(lo[0], f, lo[1]), (hi[0], f, hi[1]), (hi[0], v, hi[1]), (lo[0], v, lo[1])]
        S.quad("stone", *(q if side * s > 0 else q[::-1]))
        q = [(lo[0], f, lo[1] + t), (hi[0], f, hi[1] + t), (hi[0], back, hi[1] + t), (lo[0], back, lo[1] + t)]
        S.quad("slate", *(q if side * s < 0 else q[::-1]))


even = lambda long, many, edge: [edge + (long - 2 * edge) * i / (many - 1) for i in range(many)]
# The entrance front. The three bays behind the columns stand a little closer.
c = 0.3 - W
spots = [2.2, 5.9, 9.6, c - 4, c, c + 4, E - W - 9.6, E - W - 5.9, E - W - 2.2]
front((W, F), (E, F), spots, door=4, skip=(3, 4, 5))
front((E, F), (E, B), even(B - F, 7, 2.4))
put, slab = front((E, B), (W, B), [2.2, 5.9, 9.6, E - W - c - 4, E - W - c, E - W - c + 4, E - W - 9.6, E - W - 5.9, E - W - 2.2], skip=(3, 4, 5))
front((W, B), (W, F), even(B - F, 7, 2.4))
# The portico stands on a high plinth.
L, R = 0.3 - 6.7, 0.3 + 6.7
S.wall((L, P), (R, P), FOOT, BASE, kind="ashlar")
S.wall((L, F), (L, P), FOOT, BASE, [dict(at=2, sill=0.05, wide=1.8, spring=1.4, arch="round", glass="wood", bar=0.1, hood=False)], kind="ashlar", deep=0.5)
S.wall((R, P), (R, F), FOOT, BASE, [dict(at=2, sill=0.05, wide=1.8, spring=1.4, arch="round", glass="wood", bar=0.1, hood=False)], kind="ashlar", deep=0.5)
S.block("ashlar", L - 0.12, P - 0.12, R + 0.12, F, BASE - 0.02, BASE + 0.15, bottom=True)
for u in (-5.85, -1.95, 1.95, 5.85):
    column(0.3 + u, P + 0.75, BASE + 0.15, 11.7)
for u in (-5.85, 5.85):
    S.block("stone", 0.3 + u - 0.45, F - 0.22, 0.3 + u + 0.45, F, BASE + 0.15, 11.7)
S.block("stone", L, P + 0.15, R, F, 11.7, 13.1, bottom=True)
for k in range(24):
    u = L + 0.1 + k * (R - L - 0.2) / 23
    S.block("stone", u - 0.12, P - 0.1, u + 0.12, P + 0.15, 12.85, 13.1, bottom=True)
pediment(L, R, P + 0.15, F + 2.5, 13.1, 16.0)
# A shield of arms in the gable.
S.prism("stone", [(-0.55, P), (1.15, P), (1.15, P + 0.2), (-0.55, P + 0.2)], 13.7, 14.9, bottom=True)
# Twenty-two steps between low walls.
for k in range(22):
    z = BASE + 0.15 - (k + 1) * (BASE + 0.15) / 22
    S.block("ashlar", L + 1.1, P - 0.12 - (k + 1) * 0.29, R - 1.1, P - 0.12 - k * 0.29, FOOT, z)
for u in (L, R - 1.1):
    S.block("ashlar", u, P - 3.4, u + 1.1, P - 0.1, FOOT, 3.0)
    S.block("ashlar", u, P - 6.5, u + 1.1, P - 3.4, FOOT, 1.6)
# The garden side: flat fluted strips with a gable, over a terrace with three arches.
for u in (-5.9, -2.0, 2.0, 5.9):
    S.block("stone", 0.3 + u - 0.5, B, 0.3 + u + 0.5, B + 0.28, BASE + 0.15, TOP - 0.95)
pediment(L, R, B + 0.3, B - 3.0, TOP, 16.6)
T = B + 3.2
S.wall((0.3 + 7.6, T), (0.3 - 7.6, T), FOOT, BASE - 0.2, [dict(at=7.6 + x, sill=0.05, wide=2.1, spring=1.4, arch="round", glass="glass", bar=0.1, hood=False) for x in (-4.4, 0, 4.4)], kind="ashlar", strings=[(0.7, 0.12, 0.05), (1.5, 0.12, 0.05)], deep=0.6)
S.wall((0.3 + 7.6, B), (0.3 + 7.6, T), FOOT, BASE - 0.2, kind="ashlar")
S.wall((0.3 - 7.6, T), (0.3 - 7.6, B), FOOT, BASE - 0.2, kind="ashlar")
S.block("ashlar", 0.3 - 7.75, B, 0.3 + 7.75, T + 0.15, BASE - 0.22, BASE, bottom=True)
for k in range(41):
    u = 0.3 - 7.6 + k * 0.38
    S.block("iron", u - 0.02, T - 0.02, u + 0.02, T + 0.02, BASE, BASE + 0.95)
S.block("iron", 0.3 - 7.6, T - 0.03, 0.3 + 7.6, T + 0.03, BASE + 0.95, BASE + 1.0, bottom=True)
for s in (-1, 1):
    # Stairs that curve down at each end of the terrace.
    for k in range(12):
        a0, a1 = math.radians(k * 7.5), math.radians((k + 1) * 7.5)
        ring = [(0.3 + s * (7.6 + r * math.sin(a)), B + 3.6 - r * math.cos(a) + 0) for r, a in ((1.6, a0), (3.4, a0), (3.4, a1), (1.6, a1))]
        area = sum(ring[i][0] * ring[(i + 1) % 4][1] - ring[(i + 1) % 4][0] * ring[i][1] for i in range(4))
        S.prism("ashlar", ring if area > 0 else ring[::-1], FOOT, BASE - (k + 1) * BASE / 13)


def hipped(u0, v0, u1, v1, low, top, run):
    """A slate roof that slopes up on all four sides to a flat of lead or a ridge."""
    a, b = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(u0 + run[0], v0 + run[1]), (u1 - run[0], v0 + run[1]), (u1 - run[0], v1 - run[1]), (u0 + run[0], v1 - run[1])]
    for k in range(4):
        j = (k + 1) % 4
        S.quad("slate", (*a[k], low), (*a[j], low), (*b[j], top), (*b[k], top))
    S.quad("lead", *[(*p, top) for p in b])


S.quad("lead", *[(u, v, TOP + 0.02) for u, v in ((W, F), (E, F), (E, B), (W, B))])
# Four roofs around the glass over the stairs. The middle of each side has rooms under the slates.
hipped(W + 0.6, F + 0.6, E - 0.6, -4.6, TOP + 0.05, 16.9, (4.2, 4.4))
hipped(W + 0.6, 6.2, E - 0.6, B - 0.6, TOP + 0.05, 16.9, (4.2, 4.4))
for u0, u1 in ((W + 0.5, -4.6), (5.0, E - 0.5)):
    S.block("brick", u0, -5.2, u1, 6.6, TOP, 16.7, top=False)
    hipped(u0 - 0.2, -5.4, u1 + 0.2, 6.8, 16.7, 18.0, (5.4, 4.6))
    x, out = (u0, -1) if u0 < 0 else (u1, 1)
    for v in (-3, 0.7, 4.4):
        a, b = ((x + out * 0.24, v + 0.6 * -out), (x + out * 0.24, v + 0.6 * out))
        S.wall(a, b, TOP + 0.9, 16.4, [sash(0.6, TOP + 1.1, 0.95, 1.2, 3)], kind="stone", deep=0.2)
        S.block("stone", min(x, x + out * 0.3), v - 0.7, max(x, x + out * 0.3), v + 0.7, 16.35, 16.55, bottom=True)
S.block("paint", -0.6, -4.4, 5.0, 5.4, TOP, 15.2)
hipped(-0.7, -4.5, 5.1, 5.5, 15.2, 16.4, (2.2, 2.4))
for u, v, long, along in ((-11.2, -5.0, 4.2, True), (11.4, -5.0, 4.0, True), (-10.4, 6.4, 5.6, True), (10.2, 6.4, 5.8, True), (-5.8, -8.1, 3.6, False), (5.4, -8.1, 3.6, False)):
    x, y = (long / 2, 0.55) if along else (0.55, long / 2)
    S.block("brick", u - x, v - y, u + x, v + y, TOP, 19.2)
    S.block("stone", u - x - 0.12, v - y - 0.12, u + x + 0.12, v + y + 0.12, 18.75, 18.95, bottom=True)
    many = int(long / 0.7)
    for k in range(many):
        o = (k + 0.5) * long / many - long / 2
        S.turned([(0.17, 19.2), (0.13, 19.85), (0, 19.85)], "pot", 8, (u + o, v) if along else (u, v + o))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
