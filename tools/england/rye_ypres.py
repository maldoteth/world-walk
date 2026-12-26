"""Ypres Tower in Rye, built around 1249: a small square castle with a round turret on every corner, on the edge of the cliff above the marsh.
The plan, the turrets and the heights are measured in the national laser scan. The small windows follow its usual look.

u and v run along its sides. Heights are above the ground on its north side, and the ground falls away to the south.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = 35
S = Stone()
COLORS = {"stone": "#a0947c", "ashlar": "#b0a48c", "lead": "#8b9196", "wood": "#4b3a2b", "glass": "#23272a"}
FOOT, TOP, H, R = -5.5, 8.6, 3.95, 1.95
slit = lambda at, sill, wide=0.35, tall=1.0, **k: dict(at=at, sill=sill, wide=wide, spring=tall, arch="point", hood=False, **k)
two = lambda at, sill: dict(at=at, sill=sill, wide=1.0, spring=1.1, arch="point", lights=2, bar=0.12)
corners = [(-H, -H), (H, -H), (H, H), (-H, H)]
fronts = {
    0: [slit(4, 0.6), two(4, 4.0), slit(4, -2.6)],
    1: [slit(2.8, 0.8), two(4, 4.2)],
    2: [dict(at=4, sill=0.1, wide=1.3, spring=1.7, arch="point", door=True), two(4, 4.6)],
    3: [slit(4, 1.0), two(4, 4.2)],
}
for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
    S.wall(a, b, FOOT, TOP, fronts[k], kind="stone", strings=[(TOP - 0.75, 0.24, 0.18)], deep=0.6)
    S.parapet(a, b, TOP, TOP + 0.35, 0.6, kind="stone")
S.prism("lead", corners, TOP - 0.6, TOP - 0.3)
for k, (u, v) in enumerate(corners):
    m, r = 20, R + (0.15 if k == 0 else 0)
    ring = [(u + r * math.cos(2 * math.pi * j / m), v + r * math.sin(2 * math.pi * j / m)) for j in range(m)]
    out = math.atan2(v, u) / (2 * math.pi) * m
    for j in range(m):
        a, b = ring[j], ring[(j + 1) % m]
        near = min(abs((j + 0.5 - out) % m), m - abs((j + 0.5 - out) % m))
        S.wall(a, b, FOOT, TOP + 0.45, [slit(math.dist(a, b) / 2, z, 0.26, 0.9) for z in (1.6, 5.2)] if near < 1 or 4 < near < 5 else [], kind="stone", strings=[(TOP - 0.75, 0.24, 0.18)], deep=0.35)
    S.prism("stone", ring, TOP + 0.2, TOP + 0.45)
# The walled yard on its east side, once the prison's.
yard = [(3.6, 6.2), (6.8, 5.6), (8.2, 1.2), (6.6, -4.6), (3.0, -6.4)]
line = [np.array(p) for p in yard]
for a, b in zip(line, line[1:]):
    d = (b - a) / np.hypot(*(b - a))
    n = np.array([-d[1], d[0]]) * 0.35
    S.prism("stone", [a - n, b - n, b + n, a + n], FOOT, 3.9)
    S.prism("ashlar", [a - n * 1.25, b - n * 1.25, b + n * 1.25, a + n * 1.25], 3.9, 4.1)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
