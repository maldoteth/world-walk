"""Southampton Civic Centre: the clock tower, the Guildhall with its row of columns, the arched fronts of the art gallery and the courts, and the office wings around them.
Plan and heights are measured in the national laser scan. Windows, columns, clock faces, carving and colors follow openly licensed photos on Wikimedia Commons.

u runs east and v north, along the buildings. Heights are above the street on the west side.
"""
import math, sys
import numpy as np
from gothic import Stone

S = Stone()
TURN = -1.25
COLORS = {"ashlar": "#dcd6c6", "stone": "#cfc8b6", "glass": "#3d4a52", "lead": "#a7aba6", "copper": "#7fa595", "slate": "#8e9290", "bronze": "#5b5a50", "face": "#f2efe4", "hand": "#23262a", "louver": "#4b4f50", "lattice": "#e7e2d4", "step": "#c9c3b4", "door": "#4a3d30"}
FOOT = -0.6


def row(long, every, **w):
    k = max(0, int((long - 1.2) // every))
    return [dict(w, at=long * (i + 0.5) / k) for i in range(k)] if k else []


def windows(long, floors, every=3.3):
    out = []
    for sill, tall, wide in floors:
        out += row(long, every, sill=sill, wide=wide, spring=tall, arch="flat", lights=2, sash=3 if tall > 1.9 else 2, bar=0.05, glass="glass", stone="stone")
    return out


TWO = ((2.3, 2.2, 1.45), (6.5, 2.4, 1.45))  # Two floors, seen from the lower streets to the west
EAST = ((3.9, 1.7, 1.45), (7.1, 2.1, 1.45))  # The square to the east lies higher
ONE = ((2.2, 2.2, 1.4),)


def mass(w, s, e, n, top, looks="nsew", floors=TWO, roof="lead", cornice=True, parapet=0.55, low=FOOT):
    """A plain block of Portland stone with rows of windows on the sides in `looks`, a plinth, a cornice and a parapet."""
    ring = [(w, s), (e, s), (e, n), (w, n)]
    for side, a, b in zip("senw", ring, ring[1:] + ring[:1]):
        f = floors.get(side, TWO) if isinstance(floors, dict) else floors
        S.wall(a, b, low, top, windows(math.dist(a, b), f) if side in looks else (), "ashlar", 0.35)
    S.prism(roof, ring, top - parapet - 0.1, top - parapet)
    grow = lambda d: [(w - d, s - d), (e + d, s - d), (e + d, n + d), (w - d, n + d)]
    if cornice:
        S.prism("ashlar", grow(0.32), top - parapet - 0.45, top - parapet - 0.12, bottom=True)
        S.prism("stone", grow(0.14), top - parapet - 0.8, top - parapet - 0.45, bottom=True)


def hip(w, s, e, n, low, high, kind="lead", rolls=1.4):
    """A low hipped roof."""
    if e - w >= n - s:
        half = (n - s) / 2
        S.ridge((w, (s + n) / 2), (e, (s + n) / 2), half, low, high, kind, rolls, (half, half))
    else:
        half = (e - w) / 2
        S.ridge(((w + e) / 2, s), ((w + e) / 2, n), half, low, high, kind, rolls, (half, half))


# The four wings of offices, courts, library and gallery. The dark squares are their light wells.
for w, s, e, n, wells in (
        (-38, -57, 7, -27.6, [(-28.5, -52, -15.5, -44), (-8.5, -46, 2.6, -37)]), (23, -57, 68, -27.6, [(26.2, -46, 38, -37)]),
        (-38, 30.2, 7, 61.6, [(-8.8, 43, 3, 52)]), (23, 30.2, 68, 61.4, [(28.5, 42.5, 37, 46)])):
    east, north = w > 0, s > 0
    f = {"e": EAST, "s": EAST if east else TWO, "n": EAST if east else TWO, "w": TWO}
    ring = [(w, s), (e, s), (e, n), (w, n)]
    looks = ("e" if east else "w") + "ns"
    for side, a, b in zip("senw", ring, ring[1:] + ring[:1]):
        S.wall(a, b, FOOT, 10.7, windows(math.dist(a, b), f[side]) if side in looks else (), "ashlar", 0.35)
    # The roof, cut open over the wells.
    us = sorted({w, e, *[x for q in wells for x in (q[0], q[2])]}); vs = sorted({s, n, *[x for q in wells for x in (q[1], q[3])]})
    for u0, u1 in zip(us, us[1:]):
        for v0, v1 in zip(vs, vs[1:]):
            if not any(q[0] <= u0 and u1 <= q[2] and q[1] <= v0 and v1 <= q[3] for q in wells):
                S.quad("lead", (u0, v0, 10.15), (u1, v0, 10.15), (u1, v1, 10.15), (u0, v1, 10.15))
    for q in wells:
        floor = 5.0 if s < 0 else 8.4
        hole = [(q[0], q[1]), (q[0], q[3]), (q[2], q[3]), (q[2], q[1])]
        for a, b in zip(hole, hole[1:] + hole[:1]):
            S.wall(a, b, floor, 10.3, windows(math.dist(a, b), ((6.6, 2.2, 1.3),), 3) if floor < 6 else (), "ashlar", 0.3)
        S.prism("lead", [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])], floor - 0.1, floor)
    grow = lambda d: [(w - d, s - d), (e + d, s - d), (e + d, n + d), (w - d, n + d)]
    S.prism("ashlar", grow(0.3), 9.75, 10.05, bottom=True, top=False)
for w, s, e, n in ((-38, -69, -11.4, -57), (41, -69, 68, -57), (-38, 61.6, -11, 72), (40, 61.4, 68, 72)):
    east = w > 0
    mass(w, s, e, n, 10.7, ("n" if s > 0 else "s") + "ew", {"e": EAST if east else TWO, "s": EAST if east else TWO, "n": EAST if east else TWO, "w": TWO})
# Pavilions at the inner corners of the forecourts, a little taller than the rest.
for w, s, e, n, top in ((-16.2, -69.3, -11, -64.6, 13.6), (40.6, -69.3, 45.6, -64.6, 13.6), (-16.2, 67, -10.7, 72.3, 12.2), (39.7, 67, 45.6, 72.3, 12.2)):
    mass(w, s, e, n, top, "")
    for i in range(3):
        u = w + (e - w) * (i + 0.5) / 3
        for v, d in ((s - 0.02, -1), (n + 0.02, 1)):
            S.wall((u + 0.45 * d, v), (u - 0.45 * d, v), top - 2.6, top - 1.25, [], "glass")
for box, low, high in (((-33, 32, -18, 40), 10.2, 13.2), ((-15.6, 53, 6.4, 61), 10.2, 13.1), ((-15.6, 31, 6.4, 40), 10.2, 13.1), ((23.6, 31, 45, 40.5), 10.2, 13.2), ((23.6, 49, 45, 60.8), 10.2, 13.2), ((-30, -40, -15, -29), 10.2, 13.1), ((-34, -59, -15, -54), 10.2, 11.8)):
    hip(*box, low, high)
# The round roof light over the gallery and the glazed one over the courts.
S.turned([(8.6, 10.15), (8.6, 10.9), (7.6, 11.0), (7.4, 9.4), (0.3, 9.2)], "lead", 28, (50, 49.5))
S.prism("lead", [(45.5, -55), (58, -55), (58, -41), (45.5, -41)], 10.1, 10.2)
S.prism("glass", [(49.4, -51.4), (54.2, -51.4), (54.2, -44.6), (49.4, -44.6)], 10.2, 11.2)

# The long hall across the middle, with its arched fronts to the north and the south.
C, HALF = 14.8, 8.0
for front, back, d in ((63.2, 19, 1), (-61.2, -16, -1)):
    lo, hi = min(front, back), max(front, back)
    for u, sgn in ((C - HALF, -1), (C + HALF, 1)):
        a, b = ((u, lo), (u, hi)) if sgn > 0 else ((u, hi), (u, lo))
        S.wall(a, b, 6.0, 15.4, [], "ashlar")
        for v in np.arange(lo + 3.5, hi - 2, 4.2):
            S.wall((u + 0.03 * sgn, v - 0.9 * sgn), (u + 0.03 * sgn, v + 0.9 * sgn), 11.9, 14.0, [], "glass")
    S.ridge((C, lo + (1.2 if d < 0 else 0)), (C, hi - (1.2 if d > 0 else 0)), HALF, 14.9, 17.2, "lead", 1.6, (0, 0))
    # The front: a tall round arch full of bronze lattice between two plain piers, under a low gable.
    a, b = ((C - HALF, front), (C + HALF, front)) if d < 0 else ((C + HALF, front), (C - HALF, front))
    base = 1.0
    S.wall(a, b, FOOT, 14.6, [dict(at=HALF, sill=base + 3.6, wide=6.2, spring=6.0, arch="round", lights=6, bar=0.12, glass="glass", stone="stone", hood=True)], "ashlar", 1.0, gable=[(2 * HALF, 15.4), (2 * HALF - 1.4, 15.4), (HALF, 18.1), (1.4, 15.4), (0, 15.4)])
    for k in range(9):
        z = base + 4.4 + 0.92 * k
        half = 3.0 if z < base + 9.6 else math.sqrt(max(0, 3.05 ** 2 - (z - base - 9.6) ** 2))
        if half > 0.4:
            S.beam("lattice", (C - half, front - d * 0.62, z), (C + half, front - d * 0.62, z), 0.05, 0.1)
    # The gable's edge, and the block that carries the carving on its top.
    for x in (-1, 1):
        S.beam("stone", (C + x * (HALF - 1.2), front + d * 0.15, 15.45), (C, front + d * 0.15, 18.15), 0.28, 0.35)
        S.block("ashlar", C + x * 4.1 - 0.55, front - 0.2, C + x * 4.1 + 0.55, front + 0.2, FOOT, 14.4)
    S.block("stone", C - 0.8, front - 0.5, C + 0.8, front + 0.5, 17.6, 18.9)
    S.block("ashlar", C - 2.0, front - 0.35, C + 2.0, front + 0.35, base - 1, base + 3.5)
    door = front + d * 0.37
    q = [(C - 0.95, door, base), (C + 0.95, door, base), (C + 0.95, door, base + 2.6), (C - 0.95, door, base + 2.6)]
    S.quad("door", *(q if d < 0 else [q[1], q[0], q[3], q[2]]))
    for i in range(4):
        r = 1.0 + 0.45 * i
        S.block("step", C - 6 - r, min(front, front + d * (1.2 + r)), C + 6 + r, max(front, front + d * (1.2 + r)), FOOT, base - 0.05 - 0.17 * i)

# The Guildhall: a tall plain hall with a low roof, and a stepped front of columns toward the square.
W, E, A, B = -14, 42.5, -11.2, 13.4
R = (A + B) / 2
S.wall((W, A), (E, A), 6, 20.9, windows(E - W, ((13.4, 3.6, 1.5),), 7.2), "ashlar", 0.35); S.wall((E, B), (W, B), 6, 20.9, windows(E - W, ((13.4, 3.6, 1.5),), 7.2), "ashlar", 0.35)
for u, a, b in ((E, (E, A), (E, B)), (W, (W, B), (W, A))):
    S.wall(a, b, 6, 20.6, [], "ashlar", gable=[(B - A, 21.2), ((B - A) / 2, 24.9), (0, 21.2)])
    x = 0.25 if u == E else -0.25
    for v in (A - 0.4, B + 0.4):
        S.beam("stone", (u + x, v, 21.0), (u + x, R, 24.9), 0.4, 0.4)
    S.block("stone", min(u, u + x * 2.2), A - 0.4, max(u, u + x * 2.2), B + 0.4, 20.3, 20.9)
S.prism("ashlar", [(W - 0.3, A - 0.4), (E + 0.3, A - 0.4), (E + 0.3, B + 0.4), (W - 0.3, B + 0.4)], 20.4, 20.8, bottom=True)
S.ridge((W + 0.4, R), (E - 0.4, R), (B - A) / 2, 20.8, 24.1, "lead", 1.8)
S.beam("face", (E - 1.2, R, 24), (E - 1.2, R, 33), 0.07, 0.14)
# The portico: six columns between two solid corners.
P, SQ = 55.2, 2.6
top = 15.6
S.wall((P - 3.2, -10.9), (P - 3.2, 13.1), SQ, 13.2, [dict(at=k, sill=SQ + 0.1, wide=1.9, spring=3.0, arch="flat", lights=2, bar=0.08, glass="glass", stone="stone") for k in (8.0, 12.0, 16.0)] + [dict(at=k, sill=10.2, wide=1.5, spring=1.9, arch="flat", lights=2, sash=2, bar=0.05, glass="glass", stone="stone") for k in (8.0, 12.0, 16.0)], "stone", 0.35)
for v0, v1 in ((-10.9, -7.2), (9.4, 13.1)):
    S.block("ashlar", 42.5, v0, P, v1, FOOT, 13.3)
S.block("ashlar", 42.5, -10.9, P - 3.8, 13.1, FOOT, 13.3)
S.prism("ashlar", [(42.4, -11.1), (P + 0.25, -11.1), (P + 0.25, 13.3), (42.4, 13.3)], 13.2, 14.5, bottom=True)
S.prism("stone", [(42.4, -11.6), (P + 0.75, -11.6), (P + 0.75, 13.8), (42.4, 13.8)], 14.5, 14.85, bottom=True)
S.prism("ashlar", [(42.4, -11.1), (P + 0.2, -11.1), (P + 0.2, 13.3), (42.4, 13.3)], 14.85, top, cap="lead")
for i in range(6):
    v = -5.55 + 2.66 * i
    S.turned([(0.82, SQ), (0.82, SQ + 0.25), (0.7, SQ + 0.45), (0.68, SQ + 4), (0.58, 12.2), (0.74, 12.55)], "ashlar", 18, (P - 0.85, v))
    S.block("ashlar", P - 1.65, v - 0.8, P - 0.05, v + 0.8, 12.55, 13.2)
S.block("step", P - 3.4, -7.2, P + 0.2, 9.4, FOOT, SQ)
for i in range(5):
    S.block("step", P - 0.2, -9.5 - 0.4 * i, P + 0.5 + 0.42 * i, 11.7 + 0.4 * i, FOOT, SQ - 0.02 - 0.17 * i)
# Behind the hall, its stage, the corner blocks and the low rooms along both sides.
mass(-22.6, -10.8, -14, 13.2, 13.7, "wns", ((3.0, 2.6, 1.4), (8.4, 2.6, 1.4)))
for w, s, e, n in ((-15.7, 13.2, -11.8, 19.6), (41.4, 13.2, 45.4, 19.6), (-15.7, -17.2, -11.8, -11), (41.4, -17.2, 45.4, -11)):
    mass(w, s, e, n, 13.1, "", TWO)
for s, n, a, b in ((13.4, 19.7, 13.4, 19), (-17, -11.2, -16.2, -11.2)):
    mass(-12, s, 3, n, 7.3, "n" if s > 0 else "s", ONE, cornice=False); mass(28.5, s, 41.5, n, 7.3, "n" if s > 0 else "s", ((3.4, 2.0, 1.4),), cornice=False)
    mass(3, a, 28.5, b, 11.0, "ns", ((7.2, 2.2, 1.4),))
# The covered links, each with a round arch that people can look through.
for w, e in ((-15.5, -11.9), (41.4, 45.2)):
    for s, n in ((19.6, 30.2), (-27.6, -17.2)):
        for a, b in (((w, n), (w, s)), ((e, s), (e, n))):
            S.wall(a, b, FOOT, 7.2, [dict(at=(n - s) / 2, sill=FOOT + (0.2 if w < 0 else 2.0), wide=4.4, spring=2.6, arch="round", through=0.5, glass="none", stone="stone")], "ashlar", 0.5)
        S.prism("lead", [(w, s), (e, s), (e, n), (w, n)], 6.6, 6.75, bottom=True)

# The block along the road to the west, and the clock tower that rises from it.
low = [(-70.6, -34.3), (-65, -34.3), (-65, -43), (-44.6, -43), (-44.6, 45.4), (-65, 45.4), (-65, 36.4), (-70.6, 36.4)]
for i, (a, b) in enumerate(zip(low, low[1:] + low[:1])):
    S.wall(a, b, FOOT, 7.0, windows(math.dist(a, b), ((2.0, 1.9, 1.4),), 3.2), "ashlar", 0.35)
S.prism("lead", low, 6.4, 6.5)
S.prism("ashlar", [(-70.9, -34.6), (-65.3, -34.6), (-65.3, -43.3), (-44.3, -43.3), (-44.3, 45.7), (-65.3, 45.7), (-65.3, 36.7), (-70.9, 36.7)], 6.1, 6.4, bottom=True)
mass(-64, -26.2, -44.7, 28.6, 10.5, "nsew", ((7.0, 1.9, 1.4),), low=6)
mass(-72.2, -4, -60, 6.5, 10.6, "wns", TWO)
mass(-45, -4, -32, 6.6, 10.5, "ens", TWO); mass(-45, -9.6, -32.2, -4, 8.6, "es", ONE); mass(-45, 6.6, -32.2, 12.3, 8.6, "en", ONE)
CU, CV = -50.3, 1.25
square = lambda r: [(CU - r, CV - r), (CU + r, CV - r), (CU + r, CV + r), (CU - r, CV + r)]
mass(-54.2, -10, -47, 12, 13.6, "ew", ((11.0, 1.2, 0.9),), low=9)
S.prism("ashlar", square(5.4), 9, 16.0); S.prism("stone", square(5.6), 15.6, 15.9, bottom=True)
S.prism("ashlar", square(4.9), 16.0, 16.9); S.prism("ashlar", square(4.6), 16.9, 17.6)
Z0, Z1, R0, R1 = 17.6, 46.6, 4.25, 3.5
r = lambda z: R0 + (R1 - R0) * (z - Z0) / (Z1 - Z0)
for lo, hi in zip([Z0 + 2.9 * i for i in range(10)], [Z0 + 2.9 * (i + 1) for i in range(10)]):
    p, q = square(r(lo)), square(r(hi))
    for i in range(4):
        j = (i + 1) % 4
        S.quad("ashlar", (*p[i], lo), (*p[j], lo), (*q[j], hi), (*q[i], hi))
sides = [((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1))]
at = lambda out, along, x, d, z: (CU + out[0] * d + along[0] * x, CV + out[1] * d + along[1] * x, z)
for out, along in sides:
    # Slits for the stair, one above the other.
    for k, z in enumerate((20.5, 24.6, 28.7, 32.8, 36.6)):
        for x in ((-1.2, 1.2) if k % 2 else (0,)):
            d = r(z) + 0.05
            S.quad("louver", at(out, along, x - 0.17, d, z), at(out, along, x + 0.17, d, z), at(out, along, x + 0.17, r(z + 1.4) + 0.05, z + 1.4), at(out, along, x - 0.17, r(z + 1.4) + 0.05, z + 1.4))
    # The clock: a pale face in a stone ring, with twelve marks and two hands.
    z, big, d = 42.3, 1.95, r(41) + 0.12
    ring = [(big * math.cos(t), big * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 29)[:-1]]
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        S.tri("face", at(out, along, 0, d, z), at(out, along, x0, d, z + y0), at(out, along, x1, d, z + y1))
        S.quad("hand", at(out, along, x0 * 0.98, d + 0.05, z + y0 * 0.98), at(out, along, x0 * 1.08, d + 0.05, z + y0 * 1.08), at(out, along, x1 * 1.08, d + 0.05, z + y1 * 1.08), at(out, along, x1 * 0.98, d + 0.05, z + y1 * 0.98))
    for k in range(12):
        t = math.pi * k / 6
        S.beam("hand", at(out, along, 1.4 * math.cos(t), d + 0.03, z + 1.4 * math.sin(t)), at(out, along, 1.78 * math.cos(t), d + 0.03, z + 1.78 * math.sin(t)), 0.07, 0.05)
    for t, long, thick in ((math.radians(62), 1.0, 0.09), (math.radians(-30), 1.55, 0.06)):
        S.beam("hand", at(out, along, 0, d + 0.06, z), at(out, along, long * math.cos(t), d + 0.06, z + long * math.sin(t)), thick, 0.05)
    # Carved brackets under the top room.
    for x in (-2.9, 2.9):
        S.beam("stone", at(out, along, x, r(45) + 0.15, 44.4), at(out, along, x, r(46) + 0.4, 46.6), 0.4, 0.5)
S.prism("stone", square(3.95), 46.5, 47.0, bottom=True)
belfry = square(3.45)
for a, b in zip(belfry, belfry[1:] + belfry[:1]):
    S.wall(a, b, 47.0, 51.3, [dict(at=3.45, sill=47.5, wide=2.0, spring=2.9, arch="flat", lights=2, bar=0.14, glass="louver", stone="stone")], "ashlar", 0.5)
S.prism("stone", square(3.7), 50.9, 51.3, bottom=True)
S.prism("copper", square(4.5), 51.3, 51.6, bottom=True)
roof = square(4.5)
for a, b in zip(roof, roof[1:] + roof[:1]):
    S.tri("copper", (*a, 51.6), (*b, 51.6), (CU, CV, 54.3))
S.turned([(0.3, 54.0), (0.35, 54.4), (0.1, 54.7), (0.02, 55.3)], "copper", 8, (CU, CV))

print(S.write(sys.argv[1], TURN, COLORS), "triangles")
