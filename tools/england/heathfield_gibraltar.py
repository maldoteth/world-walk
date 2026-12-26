"""The Gibraltar Tower in Heathfield Park, put up in the 1790s for General Eliott, who held Gibraltar through its great siege: an eight-sided foot with pointed arches, a round tower over it and battlements on a ring of brackets.
Its height, width and place are measured in the national laser scan. The arches, windows, sunken circles and the ring under the battlements follow its entry on the National Heritage List, 1194199, and an openly licensed photo.

Heights are above the grass.
"""
import math, sys
import shapely
from shapely.geometry import Point
from gothic import Stone, opening

S = Stone()
COLORS = {"ashlar": "#b7ab93", "stone": "#a89c84", "lead": "#8f918f", "wood": "#5a4634", "glass": "#2f3740", "paint": "#ddd8ca"}
FOOT, R, M = 2.95, 2.72, 32
at = lambda a, r: (r * math.cos(a), r * math.sin(a))
o = [at(math.pi / 8 + math.pi / 4 * k, FOOT / math.cos(math.pi / 8)) for k in range(8)]
long = math.dist(o[0], o[1])
for k in range(8):
    a, b = o[k], o[(k + 1) % 8]
    blind = dict(at=long / 2, sill=0.35, wide=1.45, spring=1.75, arch="point", glass="stone")
    if k % 4 == 1:
        blind = dict(at=long / 2, sill=0.05, wide=1.35, spring=2.0, arch="point", door=True)
    elif k % 2 == 0:
        blind.pop("glass")
        blind.update(lights=2, bar=0.12)
    S.wall(a, b, -1.0, 4.1, [blind], kind="ashlar", deep=0.32)
S.prism("ashlar", [(u * 1.05, v * 1.05) for u, v in o], -1.0, 0.3)
S.prism("ashlar", [(u * 1.045, v * 1.045) for u, v in o], 3.95, 4.2, bottom=True)
S.cone("ashlar", [(u * 1.045, v * 1.045) for u, v in o], 4.2, (0, 0, 5.6))
# The round tower is made of flat pieces, four of them with a window and four with a sunken circle.
p = [at(2 * math.pi * (k + 0.5) / 16, R / math.cos(math.pi / 16)) for k in range(16)]
piece = math.dist(p[0], p[1])
for k in range(16):
    a, b = p[k], p[(k + 1) % 16]
    holes, upper = [], []
    if k % 4 == 3:
        holes = [dict(at=piece / 2, sill=5.7, wide=0.92, spring=2.1, arch="point", lights=2, bar=0.09, hood=False)]
        upper = [dict(at=piece / 2, sill=12.62, wide=0.86, spring=0.0, arch="round", glass="glass", hood=False)]
    S.wall(a, b, 4.3, 11.4, holes, kind="ashlar", deep=0.35)
    S.wall(a, b, 11.4, 14.4, [], kind="ashlar")
    d = ((b[0] - a[0]) / piece, (b[1] - a[1]) / piece)
    n = (d[1], -d[0])
    out = lambda q, w: (q[0] + n[0] * w, q[1] + n[1] * w)
    if k % 4 == 3:
        # A round window with a rim, and a pointed rim around the tall one.
        c = Point(piece / 2, 12.95)
        S.cutout("ashlar", out(a, 0.05), out(b, 0.05), c.buffer(0.52, 10).difference(c.buffer(0.38, 10)), 0.14)
        S.cutout("glass", out(a, 0.01), out(b, 0.01), c.buffer(0.4, 10), 0.03)
        S.cutout("paint", out(a, 0.03), out(b, 0.03), shapely.unary_union([shapely.box(piece / 2 - 0.03, 12.57, piece / 2 + 0.03, 13.33), shapely.box(piece / 2 - 0.38, 12.92, piece / 2 + 0.38, 12.98)]), 0.04)
        h = opening(holes[0])
        S.cutout("ashlar", out(a, 0.05), out(b, 0.05), h.buffer(0.2).difference(h.buffer(0.02)).intersection(shapely.box(-9, 5.7, 9, 99)), 0.16)
    if k % 4 == 1:
        c = Point(piece / 2, 7.4)
        clover = shapely.unary_union([Point(piece / 2 + x, 7.4 + y).buffer(0.17, 8) for x, y in ((0.17, 0), (-0.17, 0), (0, 0.17), (0, -0.17))])
        S.cutout("ashlar", out(a, 0.05), out(b, 0.05), c.buffer(0.55, 10).difference(c.buffer(0.42, 10)), 0.16)
        S.cutout("ashlar", out(a, 0.02), out(b, 0.02), c.buffer(0.42, 10).difference(clover), 0.1)
        S.cutout("stone", out(a, 0.01), out(b, 0.01), clover, 0.03)
ring = lambda z, w, tall: S.turned([(R - 0.05, z), (R + w, z + 0.06), (R + w, z + tall - 0.06), (R - 0.05, z + tall)], "ashlar", M)
ring(11.3, 0.16, 0.26)
ring(5.0, 0.1, 0.2)
# Brackets with small pointed arches between them carry the battlements.
m = 24
for k in range(m):
    t = 2 * math.pi * k / m
    w = 0.036
    q = [at(t - w, R - 0.1), at(t - w, R + 0.36), at(t + w, R + 0.36), at(t + w, R - 0.1)]
    S.prism("ashlar", q, 14.05, 14.75, bottom=True)
    S.cone("ashlar", q, 14.05, (*at(t, R), 13.6))
    for x, y in ((1, 2), (0, 1), (2, 3)):
        S.tri("ashlar", (*q[y], 14.05), (*q[x], 14.05), (*at(t, R), 13.6))
S.turned([(R - 0.05, 14.4), (R + 0.02, 14.66), (R + 0.4, 14.7), (R + 0.46, 14.8), (R + 0.46, 14.92), (R + 0.36, 14.98), (R + 0.36, 15.55), (R, 15.55), (R, 14.95), (0, 15.05)], "ashlar", M)
S.turned([(R + 0.02, 14.97), (0, 15.1)], "lead", M)
for k in range(12):
    t0, t1 = 2 * math.pi * (k + 0.2) / 12, 2 * math.pi * (k + 0.8) / 12
    tm = (t0 + t1) / 2
    S.prism("ashlar", [at(t0, R + 0.36), at(tm, R + 0.37), at(t1, R + 0.36), at(t1, R), at(tm, R), at(t0, R)], 15.5, 16.1)
    S.prism("ashlar", [at(t0 - 0.01, R + 0.41), at(tm, R + 0.42), at(t1 + 0.01, R + 0.41), at(t1 + 0.01, R - 0.05), at(tm, R - 0.05), at(t0 - 0.01, R - 0.05)], 16.1, 16.22, bottom=True)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
