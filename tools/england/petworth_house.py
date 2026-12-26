"""Petworth House, rebuilt from 1688: a front about a hundred meters long toward the park, with a wing standing forward at each end.
The plan, the cornice, the roofs and the chimneys are measured in the national laser scan. The windows follow the usual look of the front.

u runs south along the front, v runs east from the park toward the town. Heights are above the lawn.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -102.8
S = Stone()
COLORS = {"ashlar": "#b8ad93", "stone": "#a89d86", "slate": "#6b7077", "lead": "#8b9196", "paint": "#efece4", "wood": "#5b4634", "glass": "#39434d", "brick": "#93604c"}
FOOT, TOP, FLAT = -3, 17.2, 20.1
sash = lambda at, sill, wide, tall, bars, **k: dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=3, bar=0.07, sash=bars, stone="paint", hood=False, **k)
FLOORS = ((1.2, 4.0, 6), (7.4, 3.9, 6), (13.1, 2.3, 4))


def front(a, b, bays, low=FOOT, top=TOP, wide=1.45, frames=True, floors=FLOORS, door=None, kind="ashlar", edge=None):
    """A wall with sash windows in rows, a frame around each, a band under the upper floors and a cornice with a parapet."""
    a, b = np.array(a, float), np.array(b, float)
    long = float(np.hypot(*(b - a)))
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    edge = long / max(1, bays) / 2 if edge is None else edge
    spots = [edge + (long - 2 * edge) * i / max(1, bays - 1) for i in range(bays)] if bays else []
    holes = [sash(x, sill, wide, tall, bars) for i, x in enumerate(spots) for sill, tall, bars in floors if not (door == i and sill < 3)]
    if door is not None:
        holes.append(dict(at=spots[door], sill=0.1, wide=1.7, spring=3.6, arch="flat", lights=1, door=True, hood=False))
    S.wall(a, b, low, top, holes, kind=kind, strings=[(0.7, 0.3, 0.14), (6.5, 0.34, 0.16), (12.4, 0.26, 0.14)] if frames else [(6.5, 0.26, 0.12)], deep=0.32)
    out = lambda x, z, o: (*(a + d * x + n * o), z)
    slab = lambda x0, x1, z0, z1, o, k=kind: S.prism(k, [tuple(a + d * x0 - n * 0.05), tuple(a + d * x1 - n * 0.05), tuple(a + d * x1 + n * o), tuple(a + d * x0 + n * o)], z0, z1, bottom=True)
    if frames:
        for x in spots:
            for sill, tall, _ in floors:
                if door is not None and x == spots[door] and sill < 3:
                    slab(x - 1.35, x - 0.85, 0, 3.9, 0.22), slab(x + 0.85, x + 1.35, 0, 3.9, 0.22), slab(x - 1.6, x + 1.6, 3.9, 4.4, 0.45)
                    continue
                w = wide / 2
                slab(x - w - 0.22, x - w, sill - 0.05, sill + tall, 0.09), slab(x + w, x + w + 0.22, sill - 0.05, sill + tall, 0.09)
                slab(x - w - 0.22, x + w + 0.22, sill + tall, sill + tall + 0.24, 0.1), slab(x - w - 0.3, x + w + 0.3, sill - 0.24, sill - 0.04, 0.18)
    for z0, z1, o in ((top - 0.7, top - 0.35, 0.22), (top - 0.35, top, 0.55)):
        slab(-o * 0.6, long + o * 0.6, z0, z1, o)
    S.parapet(a, b, top, top + 0.95, 0.35, kind=kind)
    return spots, slab


def corner(u, v, su, sv, top=TOP - 0.7):
    """Raised corner stones, long and short in turn."""
    for i in range(int((top + 0.6) / 0.62)):
        z = -0.6 + i * 0.62
        r = 1.15 if i % 2 else 0.8
        S.prism("ashlar", [(u + su * 0.09, v + sv * 0.09), (u - su * r, v + sv * 0.09), (u - su * r, v - sv * 0.02), (u + su * 0.09, v - sv * 0.02)], z, z + 0.56)
        S.prism("ashlar", [(u + su * 0.09, v + sv * 0.09), (u + su * 0.09, v - sv * r), (u - su * 0.02, v - sv * r), (u - su * 0.02, v + sv * 0.09)], z, z + 0.56)


def hipped(u0, v0, u1, v1, low, top, run, kind="slate"):
    """A roof that slopes up on all four sides to a flat of lead."""
    a, b = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(u0 + run, v0 + run), (u1 - run, v0 + run), (u1 - run, v1 - run), (u0 + run, v1 - run)]
    for k in range(4):
        j = (k + 1) % 4
        S.quad(kind, (*a[k], low), (*a[j], low), (*b[j], top), (*b[k], top))
    S.quad("lead", *[(*p, top) for p in b])


N0, N1, S0, S1, F, W, E = -50.4, -31.2, 33.0, 51.6, -8.7, -10.4, 15.0
# The front to the park: three bays, fifteen bays with the door in the middle, three bays.
front((N0, W), (N1, W), 3, edge=3.6)
front((N1, F), (S0, F), 15, door=7)
front((S0, W), (S1, W), 3, edge=3.6)
for u in (N1, S0):
    a, b = ((u, W), (u, F)) if u == N1 else ((u, F), (u, W))
    front(a, b, 0)
for u, su in ((N0, -1), (N1, 1), (S0, -1), (S1, 1)):
    corner(u, W, su, -1)
# The middle three bays stand a little forward, as flat strips of stone between them.
step = (S0 - N1) / 15
for i in (6, 9):
    u = N1 + step * i
    S.prism("ashlar", [(u - 0.5, F - 0.14), (u + 0.5, F - 0.14), (u + 0.5, F), (u - 0.5, F)], FOOT, TOP - 0.7)
# The south end, and the plainer sides to the north and to the town.
front((S1, W), (S1, E), 6)
front((N0, 19.2), (N0, W), 7, low=7)
plain = dict(frames=False, wide=1.25)
front((N1, 19.2), (N0, 19.2), 4, **plain)
front((N1, 15.6), (N1, 19.2), 0, **plain)
front((6.4, 16.2), (N1, 16.2), 9, top=13.6, floors=((1.2, 3.0, 4), (6.9, 3.2, 4)), **plain)
front((6.4, 15.4), (6.4, 16.2), 0, **plain)
front((S1, E), (6.4, E), 10, **plain)
# Roofs behind the parapets. The long middle one slopes down toward the town.
hipped(N0 + 0.4, W + 0.4, N1 - 0.2, 18.8, TOP + 0.1, FLAT, 3.6)
hipped(19.4, W + 2.2, S1 - 0.4, E - 0.4, TOP + 0.1, FLAT, 3.6)
hipped(S0 + 0.4, W + 0.4, S1 - 0.4, 2, TOP + 0.1, FLAT - 0.02, 3.6)
hipped(6.4, F + 0.4, 21, E - 0.4, TOP + 0.1, 19.2, 3.2)
S.quad("slate", (N1 - 1, F + 0.4, TOP + 0.1), (8, F + 0.4, TOP + 0.1), (8, F + 4.6, 19.8), (N1 - 1, F + 4.6, 19.8))
S.quad("slate", (N1 - 1, F + 4.6, 19.8), (8, F + 4.6, 19.8), (8, 0.4, 17.9), (N1 - 1, 0.4, 17.9))
S.quad("lead", (N1 - 1, 0.4, 17.9), (8, 0.4, 17.9), (8, 9.6, 17.2), (N1 - 1, 9.6, 17.2))
S.quad("slate", (N1 - 1, 9.6, 17.2), (8, 9.6, 17.2), (8, 16, 13.8), (N1 - 1, 16, 13.8))
S.wall((N1 - 0.2, 19), (N1 - 0.2, F), 13, TOP)
S.wall((6.5, F + 1), (6.5, 16), 13, TOP + 0.6)
for u, v, top in ((-13.2, -1.6, 22), (-5.6, -1.6, 21.8), (8.2, -1.4, 21.4), (16.4, -2, 22), (25.6, -2.2, 22), (45, -1.4, 21.6), (17.8, 10, 22), (28.8, 10, 21.8), (36, 9.8, 21.8), (44.6, 9.6, 22), (-25, 13.6, 20), (-4, 9, 20.2), (-40, 2, 22)):
    S.block("ashlar", u - 1.5, v - 0.65, u + 1.5, v + 0.65, 14, top)
    S.block("ashlar", u - 1.65, v - 0.8, u + 1.65, v + 0.8, top - 0.45, top - 0.2)
    for k in range(4):
        S.turned([(0.17, top), (0.13, top + 0.6), (0, top + 0.6)], "brick", 8, (u - 1.05 + k * 0.7, v))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
