"""The Temple of Bacchus in Painshill Park, Cobham, from 1762 and rebuilt in 2019: a Doric front of six columns under a gable full of dancing figures, eight columns along each side, and statues in the niches beside the door.
Its length, width, heights and direction are measured in the national laser scan. The columns, the frieze of square panels, the steps and the door follow openly licensed photos, and the relief and statues are drawn in outline.

v points to the front. Heights are above the grass.
"""
import math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box
from gothic import Stone

TURN = 28
S = Stone()
COLORS = {"paint": "#f1efe7", "render": "#ead9b3", "stone": "#cdc7b8", "lead": "#8f9296", "wood": "#2b2c2e", "relief": "#e3e0d6", "glass": "#2b3036"}
W, L, FLOOR, CAP, EDGE, TIP = 4.5, 6.45, 0.6, 4.05, 5.0, 6.9
S.block("stone", -W - 0.55, -L - 0.55, W + 0.55, L + 0.05, -0.8, FLOOR)
for s in (-1, 1):
    S.block("stone", s * (W - 0.02) - 0.5, L, s * (W - 0.02) + 0.5, L + 1.2, -0.8, FLOOR)
for i in range(4):
    S.block("stone", -W + 0.45, L, W - 0.45, L + 1.15 - 0.33 * i, -0.8, 0.15 + 0.15 * i)


def column(u, v):
    t = (CAP - FLOOR) / 3.45
    z = lambda h: FLOOR + h * t
    S.turned([(0.4, FLOOR), (0.4, z(0.1)), (0.36, z(0.16)), (0.3, z(0.22)), (0.3, z(1.2)), (0.255, z(3.05)), (0.29, z(3.07)), (0.29, z(3.12)), (0.255, z(3.14)), (0.255, z(3.2)), (0.36, z(3.32)), (0, z(3.32))], "paint", 20, (u, v))
    S.block("paint", u - 0.38, v - 0.38, u + 0.38, v + 0.38, z(3.32), CAP, bottom=True)


for i in range(6):
    column(-W + 2 * W * i / 5, L - 0.45)
    column(-W + 2 * W * i / 5, -L)
side = (2 * L - 0.45) / 7
for i in range(1, 7):
    for s in (-1, 1):
        column(s * W, -L + side * i)
# The room, set back behind the front columns, with a door and four niches.
A, F, B = W - 0.05, L - 2.55, -L + 0.1
S.wall((-A, B), (A, B), FLOOR, CAP, [], kind="render")
S.wall((A, B), (A, F), FLOOR, CAP, [], kind="render")
S.wall((-A, F), (-A, B), FLOOR, CAP, [], kind="render")
niche = lambda at: dict(at=at, sill=1.35, wide=0.75, spring=1.3, arch="round", stone="render", glass="render", hood=False)
holes = [niche(1.0), niche(2.55), dict(at=A, sill=FLOOR + 0.02, wide=1.15, spring=2.25, arch="flat", door=True, stone="paint", hood=False), niche(2 * A - 2.55), niche(2 * A - 1.0)]
S.wall((A, F), (-A, F), FLOOR, CAP, holes, kind="render", deep=0.42)
for h in holes:
    if h.get("door"):
        continue
    u = A - h["at"]
    # A figure on a small block, turned a little to one side.
    S.block("stone", u - 0.26, F - 0.36, u + 0.26, F + 0.08, 1.35, 1.45)
    S.turned([(0.19, 1.45), (0.2, 1.7), (0.13, 2.05), (0.17, 2.2), (0.19, 2.42), (0.16, 2.56), (0.06, 2.62), (0.06, 2.67), (0.1, 2.72), (0.11, 2.8), (0.07, 2.9), (0, 2.92)], "relief", 10, (u, F - 0.12))
    for s in (-1, 1):
        S.prism("relief", [(u + s * 0.17, F - 0.17), (u + s * 0.27, F - 0.17), (u + s * 0.27, F - 0.05), (u + s * 0.17, F - 0.05)], 2.05, 2.5, bottom=True)
# The frame around the door, with a shelf on two brackets.
for s in (-1, 1):
    S.block("paint", s * 0.68 - 0.13, F, s * 0.68 + 0.13, F + 0.12, FLOOR, 3.05)
    S.block("paint", s * 0.92 - 0.08, F, s * 0.92 + 0.08, F + 0.24, 2.75, 3.3, bottom=True)
S.block("paint", -0.81, F, 0.81, F + 0.12, 2.87, 3.15, bottom=True)
S.block("paint", -1.15, F, 1.15, F + 0.36, 3.3, 3.45, bottom=True)
S.block("paint", -W, F, W, L - 0.1, CAP - 0.02, CAP + 0.1, bottom=True)
# The beam, the frieze with its square panels, and the cornice on small blocks.
o = 0.33
S.block("paint", -W - o, -L - o, W + o, L - 0.45 + o, CAP, CAP + 0.33, bottom=True)
S.block("paint", -W - o - 0.05, -L - o - 0.05, W + o + 0.05, L - 0.4 + o, CAP + 0.33, CAP + 0.39, bottom=True)
S.block("paint", -W - o + 0.02, -L - o + 0.02, W + o - 0.02, L - 0.47 + o, CAP + 0.39, EDGE - 0.2)
ends = L - 0.45 + o


def panels(a, b, many):
    long = math.dist(a, b)
    for i in range(many):
        m = long * (i + 0.5) / many
        z = CAP + 0.56
        S.cutout("paint", a, b, box(m - 0.17, z - 0.15, m + 0.17, z + 0.15).difference(box(m - 0.11, z - 0.09, m + 0.11, z + 0.09)), 0.09)
        S.cutout("relief", a, b, shapely.Point(m, z).buffer(0.055, 4), 0.1)
        S.cutout("paint", a, b, box(m - 0.16, EDGE - 0.2, m + 0.16, EDGE - 0.12), 0.62)


panels((W + o, ends), (-W - o, ends), 16)
panels((-W - o, -L - o), (W + o, -L - o), 16)
panels((W + o, -L - o), (W + o, ends), 22)
panels((-W - o, ends), (-W - o, -L - o), 22)
c = W + o + 0.36
S.block("paint", -c, -L - o - 0.36, c, ends + 0.36, EDGE - 0.12, EDGE + 0.06, bottom=True)
# The gables, with a sloping cornice and figures in relief on the front.
rise = (TIP - EDGE - 0.1) / c
for v, d in ((ends - 0.02, 1), (-L - o + 0.02, -1)):
    a, b = ((c - 0.3, v), (-c + 0.3, v)) if d > 0 else ((-c + 0.3, v), (c - 0.3, v))
    S.wall(a, b, EDGE, EDGE + 0.05, [], kind="relief", gable=TIP - 0.2)
    out = v + d * 0.18
    p, q = ((c, out), (-c, out)) if d > 0 else ((-c, out), (c, out))
    S.cutout("paint", p, q, Polygon([(0, EDGE + 0.06), (0.62, EDGE + 0.06), (c, TIP - 0.32), (2 * c - 0.62, EDGE + 0.06), (2 * c, EDGE + 0.06), (c, TIP - 0.02)]), 0.42)
rng = np.random.default_rng(7)
for i in range(15):
    u = (i - 7) * 0.5 + rng.uniform(-0.05, 0.05)
    tall = min(1.05, (TIP - 0.62 - EDGE) - abs(u) * rise) * rng.uniform(0.82, 0.98)
    if tall < 0.2:
        continue
    z, r = EDGE + 0.08, tall * 0.13
    lean = rng.uniform(-0.12, 0.12)
    body = [Polygon([(u - r, z), (u + r * 0.9, z), (u + lean + r * 1.15, z + tall * 0.6), (u + lean + r * 0.5, z + tall * 0.78), (u + lean - r * 0.5, z + tall * 0.78), (u + lean - r * 1.15, z + tall * 0.6)]), shapely.Point(u + lean, z + tall * 0.89).buffer(tall * 0.1, 6)]
    s = 1 if rng.random() > 0.5 else -1
    body.append(shapely.LineString([(u + lean, z + tall * 0.7), (u + lean + s * r * 2.2, z + tall * rng.uniform(0.5, 0.95))]).buffer(r * 0.32, 3))
    S.cutout("paint", (0, ends + 0.03), (-1, ends + 0.03), shapely.unary_union(body), 0.16)
# The roof, in lead with standing seams.
for s in (-1, 1):
    y0, y1 = -L - o - 0.38, ends + 0.38
    q = [(s * (c + 0.06), y0, EDGE + 0.02), (s * (c + 0.06), y1, EDGE + 0.02), (0, y1, TIP + 0.05), (0, y0, TIP + 0.05)]
    S.quad("lead", *(q if s > 0 else q[::-1]))
    for i in range(1, 21):
        y = y0 + (y1 - y0) * i / 21
        e = [(s * (c + 0.05), y - 0.03, EDGE + 0.08), (s * (c + 0.05), y + 0.03, EDGE + 0.08), (0, y + 0.03, TIP + 0.11), (0, y - 0.03, TIP + 0.11)]
        S.quad("lead", *(e if s > 0 else e[::-1]))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
