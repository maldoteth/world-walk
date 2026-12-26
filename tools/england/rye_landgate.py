"""The Landgate in Rye, built in 1329: two round towers without roofs and the room over the arch between them.
The plan and the height of the walls are measured in the national laser scan. The openings follow its usual look, and the thickness of the walls is estimated.

u runs from the west tower to the east one, v runs outward, away from the town. Heights are above the road under the arch.
"""
import math, sys
from gothic import Stone

TURN = 26
S = Stone()
COLORS = {"stone": "#978c78", "ashlar": "#a69a84", "wood": "#4b3a2b", "glass": "#23272a", "paint": "#ece9e0", "metal": "#22262b"}
slit = lambda at, sill, wide=0.35, tall=1.1, **k: dict(at=at, sill=sill, wide=wide, spring=tall, arch="point", hood=False, **k)
FOOT, TOP = -2.5, 10.4

for s in (1, -1):
    c, n = (s * 5.3, 0.7), 28
    ring = lambda r, k: (c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n))
    for k in range(n):
        # The tops are worn, so they step up and down a little.
        top = TOP + (0, 0.25, 0.1, -0.2, 0.15, -0.3, 0.05)[(k * 3 + (s > 0)) % 7]
        a, b, d, e = ring(4.15, k), ring(4.15, k + 1), ring(3.05, k + 1), ring(3.05, k)
        S.wall(a, b, FOOT, top, [slit(0.46, 2.4, 0.3), slit(0.46, 6.6, 0.42, 1.3)] if k % 5 == 2 else [], kind="stone", strings=[(1.0, 0.24, 0.18)], deep=0.5)
        S.wall(d, e, 0, top, kind="stone")
        S.quad("stone", (*e, top), (*a, top), (*b, top), (*d, top))
        S.quad("stone", (*a, top), (*a, top - 0.7), (*e, top - 0.7), (*e, top))
        S.quad("stone", (*b, top - 0.7), (*b, top), (*d, top), (*d, top - 0.7))
    S.prism("stone", [ring(3.1, k) for k in range(0, n, 2)], -1, 0.1)
# The stair turret in the west tower stands up above the rest.
S.prism("stone", [(-3.9 + 1.25 * math.cos(k * math.pi / 5), -1.9 + 1.25 * math.sin(k * math.pi / 5)) for k in range(10)], FOOT, 13.9)

# The room over the arch. On the outside, a row of brackets carries the parapet from which stones could be dropped.
W, F, B = 2.0, 2.4, -2.9
way = lambda deep, **k: dict(at=W, sill=0.0, wide=3.1, spring=2.5, arch="point", through=deep, stone="stone", **k)
S.wall((W, F), (-W, F), 0, 10.2, [way(1.6), slit(W - 0.9, 6.0, 0.6, 1.5), slit(W + 0.9, 6.0, 0.6, 1.5)], kind="stone", deep=0.5)
S.wall((-W - 0.6, B), (W + 0.6, B), 0, 10.6, [dict(at=W + 0.6, sill=0.0, wide=3.3, spring=2.7, arch="point", through=1.6, stone="stone"), slit(W - 0.6, 5.6, 0.7, 1.4), slit(W + 1.8, 5.6, 0.7, 1.4)], kind="stone", deep=0.5)
S.wall((-W, F - 1.6), (W, F - 1.6), 0, 10.2, [way(0.01)], kind="stone")
S.wall((W + 0.6, B + 1.6), (-W - 0.6, B + 1.6), 0, 10.6, [dict(at=W + 0.6, sill=0.0, wide=3.3, spring=2.7, arch="point", through=0.01, stone="stone")], kind="stone")
S.prism("stone", [(-W, B), (W, B), (W, F), (-W, F)], 5.0, 5.3, bottom=True)
for x in (-W + 0.1, W - 0.1):
    S.prism("stone", [(x - 0.3, B + 0.1), (x + 0.3, B + 0.1), (x + 0.3, F - 0.1), (x - 0.3, F - 0.1)], -1, 9.8)
for k in range(5):
    x = -1.7 + k * 0.85
    S.prism("ashlar", [(x - 0.17, F - 0.1), (x + 0.17, F - 0.1), (x + 0.17, F + 0.5), (x - 0.17, F + 0.5)], 8.3, 9.0)
S.block("stone", -W, F + 0.05, W, F + 0.55, 9.0, 10.8, bottom=True)
S.block("stone", -W, F - 0.5, W, F + 0.06, 10.0, 10.2)
# The clock on the town side.
C, R, m = 8.4, 0.72, 24
spot = lambda r, k, out: (r * math.sin(2 * math.pi * k / m), B - out, C + r * math.cos(2 * math.pi * k / m))
for k in range(m):
    S.tri("paint", (0, B - 0.12, C), spot(R, k, 0.12), spot(R, k + 1, 0.12))
    S.quad("metal", spot(R, k, 0.2), spot(R + 0.12, k, 0.2), spot(R + 0.12, k + 1, 0.2), spot(R, k + 1, 0.2))
    S.quad("metal", spot(R + 0.12, k, 0.2), spot(R + 0.12, k, 0), spot(R + 0.12, k + 1, 0), spot(R + 0.12, k + 1, 0.2))
for t, long, h in ((1.9, 0.42, 0.05), (0.35, 0.6, 0.035)):
    e = lambda r, x: (r * math.sin(t) + x * math.cos(t), B - 0.15, C + r * math.cos(t) - x * math.sin(t))
    S.quad("metal", e(0, h), e(0, -h), e(long, -h), e(long, h))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
