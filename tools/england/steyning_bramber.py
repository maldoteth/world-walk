"""The gatehouse wall of Bramber Castle beside Steyning, built of flint soon after 1066: the one piece that still stands to its full height, with a round-headed window and the holes that held the floor beams.
Its height, width, lean and direction are measured in the national laser scan. The outline of its broken edges, the window and the beam holes follow openly licensed photos.

u runs along the wall to the south, v points to the river. Heights are above the grass on the mound.
"""
import math, sys
import numpy as np
import shapely
from shapely.geometry import box
from gothic import Stone

TURN = -71.6
S = Stone()
COLORS = {"stone": "#a79f8f", "ashlar": "#b9ae97", "rubble": "#8d877b", "wood": "#7a6a55", "glass": "#2e2b28"}
rng = np.random.default_rng(1073)
# (height, north edge, south edge) of the wall, and half its thickness.
EDGE = np.array([(-2.5, -5.0, 5.1), (0, -4.9, 5.0), (1.5, -4.9, 4.8), (3.6, -5.1, 4.85), (4.6, -4.4, 4.8), (6.5, -3.9, 4.6), (8.2, -3.3, 4.75), (10.2, -2.6, 4.7), (11.6, -2.7, 5.0), (12.4, -2.45, 4.95), (13.6, -2.5, 4.3), (15.4, -2.35, 4.05), (16.8, -2.3, 3.7), (17.7, -1.9, 3.2)])
HALF = np.array([(-2.5, 1.6), (0.9, 1.5), (3.4, 1.35), (4.2, 1.12), (11.5, 1.0), (17.7, 0.75)])
ROWS, COLS = 72, 40
zs = np.linspace(-2.5, 17.7, ROWS + 1)
west, east = np.interp(zs, EDGE[:, 0], EDGE[:, 1]), np.interp(zs, EDGE[:, 0], EDGE[:, 2])
# Only the broken edges are ragged, so the shift fades out toward the middle of the wall.
rough = rng.normal(0, 0.1, (2, ROWS + 1))
thick = np.interp(zs, HALF[:, 0], HALF[:, 1])
top = lambda u: 17.55 - 0.9 * max(0, (-u - 0.4) / 2.2) ** 2 - 0.55 * max(0, (u - 2.2) / 1.6)
arch = shapely.unary_union([box(-0.1, 12.1, 1.35, 13.5), shapely.Point(0.62, 13.5).buffer(0.725)])
slit = box(0.42, 12.35, 1.02, 13.2)
cave = shapely.Polygon([(2.4, 5.2), (3.6, 5.0), (3.9, 6.6), (3.5, 8.3), (2.7, 8.5), (2.3, 7.0)])
beams = [box(-2.0 + i * 0.86, 11.35, -1.68 + i * 0.86, 11.72) for i in range(8)]
beams += [box(-1.3 + i * 1.0, 15.0, -1.05 + i * 1.0, 15.28) for i in range(5)] + [box(-0.9 + i * 1.2, 16.4, -0.7 + i * 1.2, 16.7) for i in range(3)]
hole = box(0.3, 12.3, 1.12, 13.25)
P = np.zeros((2, ROWS + 1, COLS + 1, 3))
for side in (0, 1):
    for i, z in enumerate(zs):
        for j in range(COLS + 1):
            u = west[i] + (east[i] - west[i]) * j / COLS + rough[0, i] * max(0, 1 - j / 4) + rough[1, i] * max(0, 1 - (COLS - j) / 4)
            edge = min(j, COLS - j) / 3
            v = (thick[i] * min(1, 0.55 + 0.45 * edge) + rng.normal(0, 0.035)) * (1 if side else -1)
            P[side, i, j] = (u + rng.normal(0, 0.03), v, min(z, top(u) + rng.normal(0, 0.07)) if z > 14 else z)
for i in range(ROWS):
    for j in range(COLS):
        for side in (0, 1):
            a, b, c, d = P[side, i, j], P[side, i, j + 1], P[side, i + 1, j + 1], P[side, i + 1, j]
            m = shapely.Point((a[0] + c[0]) / 2, (a[2] + c[2]) / 2)
            pushed = side and arch.contains(m) or not side and (cave.contains(m) or hole.contains(m))
            if (side and arch.buffer(0.02).contains(m)) or (not side and hole.contains(m)):
                continue
            if pushed:
                e = [q * (1, 0.12, 1) for q in (a, b, c, d)]
                S.quad("rubble", *(e if not side else e[::-1]))
                for x, y, p, q in ((a, b, e[0], e[1]), (b, c, e[1], e[2]), (c, d, e[2], e[3]), (d, a, e[3], e[0])):
                    S.quad("rubble", x, y, q, p)
                    S.quad("rubble", y, x, p, q)
                continue
            kind = "rubble" if zs[i] < 3.4 and not side else "stone"
            S.quad(kind, *((b, a, d, c) if side else (a, b, c, d)))
    for j in (0, COLS):
        a, b, c, d = P[0, i, j], P[1, i, j], P[1, i + 1, j], P[0, i + 1, j]
        S.quad("rubble", *((a, b, c, d) if j else (b, a, d, c)))
for j in range(COLS):
    S.quad("stone", P[0, ROWS, j], P[0, ROWS, j + 1], P[1, ROWS, j + 1], P[1, ROWS, j])
# The window: a wide arch on the river side that narrows to a slit.
t = float(np.interp(13, HALF[:, 0], HALF[:, 1]))
rim = arch.buffer(0.3, join_style=2)
S.cutout("ashlar", (0, t - 0.09), (1, t - 0.09), rim.intersection(box(-9, 12.1, 9, 99)).difference(arch), 0.26)
S.cutout("rubble", (0, -0.1), (1, -0.1), arch.buffer(0.35).difference(slit), 0.3)
ring = np.asarray(arch.exterior.coords)
for p, q in zip(ring[:-1], ring[1:]):
    for x, y in ((p, q), (q, p)):
        S.quad("ashlar", (x[0], t, x[1]), (y[0], t, y[1]), (y[0], -t, y[1]), (x[0], -t, x[1]))
for b in beams:
    u0, z0, u1, z1 = b.bounds
    k = float(np.interp(z0, HALF[:, 0], HALF[:, 1])) + 0.045
    S.quad("glass", (u1, k, z0), (u0, k, z0), (u0, k, z1), (u1, k, z1))
# Pieces of the foot of the gatehouse beside it, and the fence around it.
for u, v, r, h in ((-3.6, 3.0, 1.5, 0.75), (-1.4, 3.6, 1.3, 0.6), (1.0, 3.7, 1.4, 0.7), (3.2, 3.2, 1.4, 0.8), (4.6, 2.0, 1.2, 0.6), (-5.6, 1.4, 1.2, 0.7)):
    m = 11
    turn = [r * rng.uniform(0.78, 1.15) for _ in range(m)]
    low = [(u + turn[k] * math.cos(2 * math.pi * k / m), v + 0.7 * turn[k] * math.sin(2 * math.pi * k / m)) for k in range(m)]
    high = [(u + 0.62 * turn[k] * math.cos(2 * math.pi * k / m), v + 0.42 * turn[k] * math.sin(2 * math.pi * k / m), h * rng.uniform(0.75, 1.1)) for k in range(m)]
    for k in range(m):
        S.quad("rubble", (*low[k], -1.0), (*low[(k + 1) % m], -1.0), high[(k + 1) % m], high[k])
        S.tri("rubble", high[k], high[(k + 1) % m], (u, v, h * 1.05))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
