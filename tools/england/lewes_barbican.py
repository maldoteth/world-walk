"""The Barbican of Lewes Castle, a gate of the 14th century, with the broken wall of the older gate behind it. Plan and heights are measured in the national laser scan; the openings follow the usual look of its fronts.

u runs east, v runs north, both from the middle of the gate. Heights are above the street in front.
"""
import math, sys
import numpy as np
from gothic import Stone

S = Stone()
COLORS = {"stone": "#8f8d87", "ashlar": "#c4b89e", "lead": "#8f918f", "wood": "#5b4632", "glass": "#39424a"}
W, E, SOUTH, NORTH = -4.2, 4.2, -2.6, 3.4
FLOOR, TOP = 14.9, 16.6
gate = dict(at=(E - W) / 2, sill=0.05, wide=3.4, spring=3.0, arch="point")
slit = lambda at, sill: dict(at=at, sill=sill, wide=0.28, spring=1.4, arch="point", glass="wood", hood=False)
two = lambda at, sill: dict(at=at, sill=sill, wide=1.2, spring=1.3, arch="point", lights=2, bar=0.1)
S.wall((W, SOUTH), (E, SOUTH), -1, FLOOR, [dict(gate, sill=-0.9, spring=4.0, through=6.0), dict(gate, sill=6.9, wide=0.5, spring=1.5, glass="wood"), slit(1.6, 6.9), slit(6.8, 6.9)], kind="stone", strings=[(5.9, 0.26, 0.2)], deep=1.6)
S.wall((E, NORTH), (W, NORTH), -1, FLOOR, [dict(gate, sill=-0.9, spring=4.0, through=0.0), two(4.2, 7.4), two(4.2, 11.2)], kind="stone", strings=[(5.9, 0.26, 0.2)], deep=1.2)
S.wall((E, SOUTH), (E, NORTH), -1, FLOOR, [two(3.0, 7.4), slit(3.0, 11.6)], kind="stone")
S.wall((W, NORTH), (W, SOUTH), -1, FLOOR, [two(3.0, 7.4), slit(3.0, 11.6)], kind="stone")
S.block("lead", W, SOUTH, E, NORTH, FLOOR - 0.3, FLOOR - 0.1)
# The south front's battlements stand out on stone brackets, so that defenders could drop things on whoever stood below.
for k in range(8):
    u = W + 0.5 + (E - W - 1.0) * k / 7
    for step, (out, z) in enumerate(((0.35, 12.7), (0.65, 13.05), (0.95, 13.4))):
        S.block("ashlar", u - 0.19, SOUTH - out, u + 0.19, SOUTH + 0.1, z, z + 0.36, bottom=True)
S.block("stone", W + 0.2, SOUTH - 1.0, E - 0.2, SOUTH - 0.55, 13.75, 15.0, bottom=True)
S.block("ashlar", W + 0.2, SOUTH - 1.05, E - 0.2, SOUTH, 13.7, 13.9, bottom=True)
S.parapet((W + 0.2, SOUTH - 0.9), (E - 0.2, SOUTH - 0.9), 14.9, TOP, 0.5, notch=1.4, kind="stone")
for a, b in (((E, SOUTH), (E, NORTH)), ((E, NORTH), (W, NORTH)), ((W, NORTH), (W, SOUTH))):
    S.parapet(a, b, FLOOR - 0.2, TOP, 0.5, notch=1.4, kind="stone")
# Round turrets grow out of the two front corners.
for u in (W + 0.1, E - 0.1):
    S.turned([(0.1, 6.0), (0.55, 6.7), (0.95, 7.4), (1.3, 8.1), (1.3, 14.9), (1.45, 15.0), (1.45, 15.3), (1.3, 15.3), (1.3, 16.2), (0.9, 16.2), (0.9, 15.0), (0, 15.0)], "stone", 16, (u, SOUTH - 0.15))
    S.turned([(1.36, 7.95), (1.42, 8.1), (1.36, 8.25)], "ashlar", 16, (u, SOUTH - 0.15))
# The stair tower at the back.
ring = [(W + 1.5 + 1.75 * math.cos(math.pi * (k / 4 + 1 / 8)), NORTH + 0.9 + 1.75 * math.sin(math.pi * (k / 4 + 1 / 8))) for k in range(8)]
for a, b in zip(ring, ring[1:] + ring[:1]):
    S.wall(a, b, -1, 16.4, [slit(math.dist(a, b) / 2, 9.0)] if a[1] > NORTH + 1 else [], kind="stone", strings=[(16.2, 0.24, 0.16)], deep=0.35)
    S.parapet(a, b, 16.3, 17.6, 0.4, notch=0.68, kind="stone")
S.prism("lead", ring, 16.0, 16.3)
# Stone corners.
for u, v, x, y in ((E, NORTH, 1, 1), (W, NORTH, -1, 1), (E, SOUTH, 1, -1), (W, SOUTH, -1, -1)):
    for n, z in enumerate(np.arange(-0.6, 5.6 if y < 0 else 14.4, 0.42)):
        a, b = (0.5, 0.3) if n % 2 else (0.3, 0.5)
        S.block("ashlar", u + 0.04 * x, v + 0.04 * y, u - a * x, v - b * y, z, z + 0.4)
# One side of the gate from about 1100 stands behind, broken at both ends, with the lane through its round arch.
v, back = 11.4, 13.0
old = dict(at=3.6, sill=-0.9, wide=3.6, spring=4.6, arch="round")
crown = [(12.6, 9.0), (11.4, 9.6), (11.2, 13.0), (10.0, 13.6), (9.7, 15.9), (6.0, 16.1), (5.4, 13.4), (4.2, 13.0), (3.8, 15.4), (1.4, 15.8), (1.1, 13.7), (0, 13.2)]
S.wall((-3.6, v), (9.0, v), -1, 0, [dict(old, through=back - v), slit(2.6, 10.2)], kind="stone", gable=crown)
S.wall((9.0, back), (-3.6, back), -1, 0, [dict(old, at=12.6 - 3.6, through=0.0)], kind="stone", gable=[(12.6 - a, z) for a, z in crown[::-1]])
edge = [(12.6, -1), *crown, (0, -1)]
for (a, y), (b, z) in zip(edge, edge[1:]):
    S.quad("stone", (a - 3.6, v, y), (a - 3.6, back, y), (b - 3.6, back, z), (b - 3.6, v, z))
print(S.write(sys.argv[1], 0, COLORS), "triangles")
