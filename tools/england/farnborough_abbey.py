"""The church of Saint Michael's Abbey in Farnborough, built in the 1880s: a French Gothic church with a lead dome and a tall open lantern over its crossing.
The plan, the ridges and the dome's size are measured in the national laser scan. The scan misses the thin tops of the lantern and pinnacles, so those, the front, windows and carving follow openly licensed photos on Wikimedia Commons.

u runs east along the church and v north, from the middle of the dome. Heights are above the ground there. The ground falls about four meters from the front to the east end.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN, FOOT, WEST = 5.0, -3.0, 2.7
S = Stone()
COLORS = {"ashlar": "#cbb285", "stone": "#c9c2b0", "lead": "#7d858d", "wood": "#6b2a22", "glass": "#3a4148", "metal": "#5b6068", "gold": "#b89a55"}
ring = lambda r, n, at=(0, 0), spin=0.5: [(at[0] + r * math.cos(2 * math.pi * (k + spin) / n), at[1] + r * math.sin(2 * math.pi * (k + spin) / n)) for k in range(n)]
W, X, HALF, EAVES, RIDGE = -19.6, -5.9, 5.0, 15.0, 20.0


def big(at, sill, wide, spring, lights=3, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, bar=0.15, stone="stone", **k)


def pier(at, out, low, top, wide=1.25, deep=1.5):
    """A stepped buttress that ends in a tall pinnacle, with a gargoyle under it."""
    S.buttress(at, out, [(deep, low + 5.2), (deep * 0.72, low + 9.4), (deep * 0.5, top - 5.6)], wide)
    p = (at[0] + out[0] * deep * 0.28, at[1] + out[1] * deep * 0.28)
    S.pinnacle(*p, top - 5.8, top, 0.36)
    a = (p[0] + out[0] * 0.3, p[1] + out[1] * 0.3)
    S.beam("stone", (*a, top - 5.4), (a[0] + out[0] * 1.35, a[1] + out[1] * 1.35, top - 5.1), 0.13, 0.13)


def crockets(a, b):
    n = int(math.dist(a, b) / 0.75)
    for k in range(1, n):
        u, v, z = (a[i] + (b[i] - a[i]) * k / n for i in range(3))
        S.block("stone", u - 0.14, v - 0.14, u + 0.14, v + 0.14, z, z + 0.34)


def cross(u, v, z, along):
    e = (0, 1) if along == "v" else (1, 0)
    S.beam("stone", (u, v, z - 0.4), (u, v, z + 2.0), 0.13, 0.13)
    S.beam("stone", (u - e[0] * 0.65, v - e[1] * 0.65, z + 1.25), (u + e[0] * 0.65, v + e[1] * 0.65, z + 1.25), 0.13, 0.13)


# The nave: three bays with tall traceried windows.
bays, STEP = 3, (X - W) / 3
for s in (1, -1):
    a, b = ((X, HALF), (W, HALF)) if s > 0 else ((W, -HALF), (X, -HALF))
    S.wall(a, b, FOOT, EAVES, [big(STEP * (k + 0.5), 6.2, 2.7, 4.4) for k in range(bays)], strings=[(WEST + 0.9, 0.35, 0.22), (5.6, 0.26, 0.18), (EAVES - 0.4, 0.34, 0.26)], deep=0.6)
    S.parapet(a, b, EAVES, EAVES + 1.25, 0.35, pierced=True, kind="stone")
    for k in range(1, bays):
        pier((W + STEP * k, s * HALF), (0, s), 1.5, 20.4)
S.ridge((W + 0.3, 0), (X, 0), HALF - 0.4, EAVES + 0.2, RIDGE, rolls=0.9)
S.crest((W + 0.4, 0), (X, 0), RIDGE, "metal", 0.6, 0.7)
# The west front.
GABLE = 20.6
S.wall((W, HALF + 0.4), (W, -HALF - 0.4), FOOT, 15.6, [dict(at=HALF + 0.4, sill=WEST, wide=2.3, spring=4.2, arch="low", lights=1, door=True, stone="stone"), dict(at=HALF + 0.4, sill=12.4, wide=3.0, spring=0.0, arch="round", lights=1, stone="stone")],
       gable=GABLE, strings=[(WEST + 0.8, 0.35, 0.24), (8.0, 0.24, 0.18)], deep=0.7)
at = lambda y, z, out=0.0: (W - out, y, z)
# The rose is a whole circle, laid over the upper half that the wall already has.
rose = [(1.62 * math.cos(2 * math.pi * k / 28), 12.4 + 1.62 * math.sin(2 * math.pi * k / 28)) for k in range(28)]
for k in range(28):
    (y0, z0), (y1, z1) = rose[k], rose[(k + 1) % 28]
    S.tri("glass", at(0, 12.4, 0.06), at(y1, z1, 0.06), at(y0, z0, 0.06))
    S.beam("stone", at(y0, z0, 0.12), at(y1, z1, 0.12), 0.16, 0.14)
for k in range(6):
    a = math.pi * k / 3 + 0.3
    c = (0.82 * math.cos(a), 12.4 + 0.82 * math.sin(a))
    loop = [(c[0] + 0.62 * math.cos(a + 2 * math.pi * j / 10), c[1] + 0.46 * math.sin(a + 2 * math.pi * j / 10)) for j in range(10)]
    for j in range(10):
        S.beam("stone", at(*loop[j], 0.12), at(*loop[(j + 1) % 10], 0.12), 0.06, 0.06)
for s in (1, -1):
    # Slim piers frame the pale middle of the front, up into the gable.
    S.block("stone", W - 0.55, s * 2.55 - 0.3, W, s * 2.55 + 0.3, FOOT, 15.4)
    S.pinnacle(W - 0.28, s * 2.55, 15.0, 18.4, 0.24)
    for r in (0, 1):
        pier((W + 0.6 + r * 1.5 - 0.6, s * (HALF + 0.35)), ((-1, 0), (0, s))[r], WEST, 21.4 - r * 0.7, 1.25, 1.7)
    crockets(at(s * (HALF + 0.2), 15.9), at(0, GABLE + 0.1))
    S.beam("stone", at(s * (HALF + 0.4), 15.65, 0.1), at(0, GABLE + 0.05, 0.1), 0.2, 0.32)
S.block("stone", W - 0.16, -2.3, W + 0.02, 2.3, 14.55, 14.85)
# Carving over the rose and a curved hood over the door.
for r, z, k in ((2.1, 14.85, 0.09), (1.5, 14.85, 0.07), (0.9, 14.85, 0.07)):
    arc = [(r * math.cos(math.pi * j / 12), z + r * 1.15 * math.sin(math.pi * j / 12) ** 0.8) for j in range(13)]
    for p, q in zip(arc, arc[1:]):
        S.beam("stone", at(*p, 0.12), at(*q, 0.12), k, 0.1)
hood = [(1.75, 6.6), (1.6, 7.6), (1.05, 8.4), (0.45, 8.9), (0.12, 9.7), (0, 10.5)]
for s in (1, -1):
    for p, q in zip(hood, hood[1:]):
        S.beam("stone", at(s * p[0], p[1], 0.2), at(s * q[0], q[1], 0.2), 0.13, 0.16)
cross(W, 0, GABLE + 0.2, "v")
for k in range(3):
    S.block("stone", W - 1.6 - 0.35 * (2 - k), -1.9 - 0.3 * (2 - k), W, 1.9 + 0.3 * (2 - k), FOOT, WEST - 0.5 + 0.17 * (k + 1))

# The crossing's arms: a gable to the north and one to the south, between flat corners.
A, B, OUT, FLAT, TOP = -5.9, 5.4, 9.2, 15.6, 19.2
M = (A + B) / 2
S.block("ashlar", A, -HALF, B, HALF, FOOT, FLAT)
S.block("lead", A + 0.2, -OUT + 0.3, B - 0.2, OUT - 0.3, FLAT - 0.2, FLAT)
for s in (1, -1):
    a, b = ((B, s * OUT), (A, s * OUT)) if s > 0 else ((A, s * OUT), (B, s * OUT))
    S.wall(a, b, FOOT, FLAT, [big((B - A) / 2, 5.4, 3.2, 5.2, 4)], strings=[(1.4, 0.35, 0.22), (5.0, 0.26, 0.18)], deep=0.6, gable=[((B - A) / 2 + 3.4, FLAT), ((B - A) / 2, TOP + 0.6), ((B - A) / 2 - 3.4, FLAT)])
    S.wall(*(((A, s * OUT), (A, s * HALF)) if s > 0 else ((A, s * HALF), (A, s * OUT))), FOOT, FLAT, strings=[(5.0, 0.26, 0.18), (FLAT - 0.4, 0.3, 0.22)])
    S.wall(*(((B, s * HALF), (B, s * OUT)) if s > 0 else ((B, s * OUT), (B, s * HALF))), FOOT, FLAT, strings=[(FLAT - 0.4, 0.3, 0.22)])
    S.ridge((M, s * (OUT - 0.1)), (M, 0), 3.3, FLAT, TOP, rolls=0.9)
    S.crest((M, s * (OUT - 0.4)), (M, s * 4.6), TOP, "metal", 0.6, 0.7)
    for t in (1, -1):
        crockets((M + t * 3.3, s * OUT, FLAT + 0.2), (M, s * OUT, TOP + 0.6))
        S.beam("stone", (M + t * 3.4, s * (OUT + 0.08), FLAT + 0.1), (M, s * (OUT + 0.08), TOP + 0.65), 0.18, 0.26)
        pier((M + t * 4.1, s * OUT), (0, s), 0.6, 21.3, 1.15, 1.5)
        pier(((B, A)[t < 0], s * (OUT - 0.7)), (t, 0), 0.6, 20.4, 1.15, 1.2)
        S.parapet(*(((M + t * 5.65, s * OUT), (M + t * 3.5, s * OUT)) if t * s > 0 else ((M + t * 3.5, s * OUT), (M + t * 5.65, s * OUT))), FLAT, FLAT + 1.1, 0.35, pierced=True, kind="stone")
    cross(M, s * OUT, TOP + 0.7, "u")

# The choir, taller than the nave, with a rounded end, and lower chapels around it.
E, HC, CE, CR = 11.6, 4.7, 17.4, 21.7
end = [(E - 2.6 + 4.7 * math.cos(math.pi * (k / 5 - 0.5)), 4.7 * math.sin(math.pi * (k / 5 - 0.5))) for k in range(6)]
plan = [(B - 0.5, -HC)] + end + [(B - 0.5, HC)]
for k, (a, b) in enumerate(zip(plan, plan[1:])):
    long = math.dist(a, b)
    S.wall(a, b, 8, CE, [big(long / 2, 12.0, min(1.9, long * 0.62), 2.6, 2)], strings=[(CE - 0.4, 0.3, 0.22)], deep=0.45)
    S.parapet(a, b, CE, CE + 1.0, 0.3, pierced=True, kind="stone")
    S.pinnacle(*b, CE - 0.4, CE + 3.6, 0.28)
apex = (E - 3.0, 0, CR)
for a, b in zip(end, end[1:]):
    S.tri("lead", (a[0], a[1], CE + 0.15), (b[0], b[1], CE + 0.15), apex)
S.ridge((B - 2, 0), (E - 2.6, 0), HC, CE + 0.15, CR, rolls=0.9)
S.crest((3.6, 0), (E - 3.0, 0), CR, "metal", 0.6, 0.7)
low = [(B - 0.5, -8.7), (8.2, -8.7), (11.6, -7.0), (14.0, -3.9), (15.3, 0), (14.0, 3.9), (11.6, 7.0), (8.2, 8.7), (B - 0.5, 8.7)]
for a, b in zip(low, low[1:]):
    long = math.dist(a, b)
    S.wall(a, b, FOOT, 10.2, [big(long / 2, 3.6, 1.8, 3.4, 2)], strings=[(0.6, 0.3, 0.2), (9.8, 0.3, 0.22)], deep=0.5)
    S.parapet(a, b, 10.2, 11.2, 0.3, pierced=True, kind="stone")
for (u, v) in low[1:-1]:
    r = math.hypot(u - 7, v)
    pier((u, v), ((u - 7) / r, v / r), -0.6, 14.2, 0.95, 1.1)
S.prism("lead", low, 10.0, 10.25)

# The drum, the dome with its ribs and small windows, and the lantern.
DR, CORNICE = 4.35, 24.4
S.prism("ashlar", ring(DR, 16), 15, CORNICE)
S.prism("stone", ring(DR + 0.22, 16), 21.0, 21.3, bottom=True)
S.prism("stone", ring(DR + 0.35, 16), CORNICE - 0.35, CORNICE, bottom=True)
dome = [(4.25, 24.4), (4.2, 25.3), (3.95, 26.4), (3.45, 27.6), (2.7, 28.7), (1.8, 29.5), (1.15, 29.85)]
S.turned(dome, "lead", 32)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    c, s = math.cos(a), math.sin(a)
    for (r0, z0), (r1, z1) in zip(dome, dome[1:]):
        S.beam("lead", (r0 * c, r0 * s, z0), (r1 * c, r1 * s, z1), 0.11, 0.13)
    S.pinnacle((DR + 0.05) * c, (DR + 0.05) * s, CORNICE - 0.2, CORNICE + 3.3, 0.26)
    # A blind arch on each side of the drum, and a small window in the dome above it.
    b = 2 * math.pi * k / 8
    p, q = np.array([math.cos(b), math.sin(b)]), np.array([-math.sin(b), math.cos(b)])
    spot = lambda y, out, z: (*(p * (DR * 0.985 + out) + q * y), z)
    S.quad("glass", spot(-0.55, 0.05, 21.8), spot(0.55, 0.05, 21.8), spot(0.55, 0.05, 23.4), spot(-0.55, 0.05, 23.4))
    for y in (-0.62, 0, 0.62):
        S.beam("stone", spot(y, 0.08, 21.6), spot(y, 0.08, 23.6), 0.08, 0.08)
    S.prism("lead", [tuple(p * r + q * y) for r, y in ((3.0, -0.5), (4.35, -0.5), (4.35, 0.5), (3.0, 0.5))], 24.9, 26.1)
    S.quad("glass", spot(-0.36, 0.08, 25.0), spot(0.36, 0.08, 25.0), spot(0.36, 0.08, 26.0), spot(-0.36, 0.08, 26.0))
    t = (*(p * 4.4), 26.9)
    S.tri("stone", spot(-0.62, 0.08, 26.05), spot(0.62, 0.08, 26.05), t)
    top = (*(p * 3.0), 26.9)
    S.quad("lead", t, spot(0.62, 0.08, 26.05), (*(p * 3.0 + q * 0.62), 26.05), top)
    S.quad("lead", spot(-0.62, 0.08, 26.05), t, top, (*(p * 3.0 - q * 0.62), 26.05))
S.prism("metal", ring(1.3, 8), 29.6, 30.1, bottom=True)
for k in range(8):
    c, s = math.cos(2 * math.pi * (k + 0.5) / 8), math.sin(2 * math.pi * (k + 0.5) / 8)
    S.beam("metal", (1.08 * c, 1.08 * s, 30.1), (1.08 * c, 1.08 * s, 33.6), 0.13, 0.13)
    S.pinnacle(1.2 * c, 1.2 * s, 33.4, 35.0, 0.12, kind="metal")
S.turned([(0.4, 30.1), (0.4, 33.5)], "metal", 8)
S.prism("metal", ring(1.28, 8), 33.4, 33.8, bottom=True)
S.turned([(1.1, 33.8), (1.0, 34.3), (0.62, 34.9), (0.25, 35.4), (0.3, 35.6), (0.12, 35.9), (0.06, 36.8)], "lead", 12)
S.beam("gold", (0, 0, 36.5), (0, 0, 37.7), 0.05, 0.05)
S.beam("gold", (0, -0.35, 37.25), (0, 0.35, 37.25), 0.05, 0.05)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
