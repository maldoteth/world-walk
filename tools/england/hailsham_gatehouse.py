"""The gatehouse of Michelham Priory near Hailsham, from about 1400: a square tower of three floors over the only way across the moat, with a bridge of stone in front.
The plan, the heights and the stair on the inner side are measured in the national laser scan. The arch, the pairs of windows, the battlements and the bridge follow its entry on the National Heritage List, 1191633.

u runs along the moat, v runs outward over the bridge. Heights are above the path.
"""
import sys
from gothic import Stone

TURN = 55.7
S = Stone()
COLORS = {"ashlar": "#aba086", "stone": "#9a917b", "slate": "#8b5a45", "wood": "#5a4634", "glass": "#39424a", "lead": "#8b8f90"}
W, E, F, B, LOW, TOP = -6.6, 5.2, -2.8, 6.3, -2.6, 13.6
pair = lambda at, sill: dict(at=at, sill=sill, wide=1.35, spring=1.9, arch="flat", lights=2, transoms=(0.48,), bar=0.14)
gate = lambda at: dict(at=at, sill=0, wide=3.6, spring=2.5, arch="low", through=(B - F) / 2)
bands = [(5.1, 0.3, 0.16), (9.3, 0.26, 0.14), (13.3, 0.34, 0.24)]
for a, b, holes in (((W, F), (E, F), [gate(6.5), pair(7.6, 6.0), pair(10.2, 6.0), pair(7.6, 10.1), pair(10.2, 10.1)]), ((E, F), (E, B), [pair(4.5, 6.0), pair(4.5, 10.1)]), ((E, B), (W, B), [gate(5.3), pair(3.2, 6.0), pair(7.4, 6.0), pair(3.2, 10.1), pair(7.4, 10.1)]), ((W, B), (W, F), [pair(4.5, 6.0), pair(4.5, 10.1)])):
    S.wall(a, b, LOW, TOP, holes, strings=[(0.2, 0.3, 0.18), *bands], deep=0.55)
    S.parapet(a, b, TOP, TOP + 1.1, 0.5, notch=1.45)
S.prism("lead", [(W, F), (E, F), (E, B), (W, B)], TOP - 0.5, TOP - 0.05)
# The floor and the ceiling of the passage.
S.block("stone", -0.1 - 1.8, F, -0.1 + 1.8, B, LOW, 0)
S.quad("wood", (-1.9, B, 4.0), (1.7, B, 4.0), (1.7, F, 4.0), (-1.9, F, 4.0))
# A low roof of tiles behind the battlements.
a, tip = [(W + 0.9, F + 0.9), (E - 0.9, F + 0.9), (E - 0.9, B - 0.9), (W + 0.9, B - 0.9)], [(-1.9, 1.7), (0.5, 1.7)]
z, h = TOP - 0.05, 17.2
S.quad("slate", (*a[0], z), (*a[1], z), (*tip[1], h), (*tip[0], h))
S.tri("slate", (*a[1], z), (*a[2], z), (*tip[1], h))
S.quad("slate", (*a[2], z), (*a[3], z), (*tip[0], h), (*tip[1], h))
S.tri("slate", (*a[3], z), (*a[0], z), (*tip[0], h))
# The stair on the inner side, with a tiled roof of its own.
u0, u1, v0 = -5.6, -2.7, F - 1.7
slit = lambda at, z: dict(at=at, sill=z, wide=0.28, spring=1.0, arch="flat", hood=False)
S.wall((u0, F), (u0, v0), LOW, 11.6, strings=bands[:2])
S.wall((u0, v0), (u1, v0), LOW, 11.6, [slit(1.45, z) for z in (2.6, 6.2, 9.8)], strings=bands[:2])
S.wall((u1, v0), (u1, F), LOW, 11.6, [dict(at=0.85, sill=0, wide=0.8, spring=1.5, arch="point", door=True)], strings=bands[:2])
S.quad("slate", (u0 - 0.15, v0 - 0.15, 11.6), (u1 + 0.15, v0 - 0.15, 11.6), (u1 - 0.6, F, 13.0), (u0 + 0.6, F, 13.0))
S.tri("slate", (u1 + 0.15, v0 - 0.15, 11.6), (u1 + 0.15, F, 11.6), (u1 - 0.6, F, 13.0))
S.tri("slate", (u0 - 0.15, F, 11.6), (u0 - 0.15, v0 - 0.15, 11.6), (u0 + 0.6, F, 13.0))
# The bridge: one round arch between solid ends, and a low wall on both sides.
for s in (-1, 1):
    x = -0.1 + s * 2.3
    a, b = ((x, B), (x, B + 10.5)) if s > 0 else ((x, B + 10.5), (x, B))
    S.wall(a, b, LOW - 0.8, 0.2, [dict(at=5.2, sill=LOW - 0.6, wide=3.4, spring=0.75, arch="round", through=2.3)])
    S.block("ashlar", x - 0.22, B, x + 0.22, B + 10.5, 0.2, 1.15)
    S.block("stone", x - 0.3, B, x + 0.3, B + 10.5, 1.15, 1.3, bottom=True)
S.block("stone", -0.1 - 2.3, B, -0.1 + 2.3, B + 10.5, -0.2, 0.05, bottom=True)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
