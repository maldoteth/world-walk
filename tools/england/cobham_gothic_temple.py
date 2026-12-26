"""The Gothic Temple in Painshill Park, Cobham, from the 1760s: ten slim posts that carry pointed arches, clover-shaped openings, battlements and a tall finial on every corner. It is made of wood that is painted to look like stone.
Its width and height are measured in the national laser scan. The ten sides, five of them closed to half their height, come from the park's own page, and the arches and finials from the National Heritage List, 1030124.

u and v run across the temple. Heights are above its floor.
"""
import math, sys
import shapely
from shapely.geometry import Polygon, box
from gothic import Stone, opening

TURN = 28
S = Stone()
COLORS = {"paint": "#e6e0d0", "stone": "#c9c1ae", "ashlar": "#dcd4c0", "lead": "#a7a89f"}
N, R, TOP = 10, 3.3, 5.1
at = lambda k, r=R: (r * math.cos(2 * math.pi * k / N), r * math.sin(2 * math.pi * k / N))
S.prism("stone", [at(k, R + 0.75) for k in range(N)], -2.2, -0.16)
S.prism("stone", [at(k, R + 0.4) for k in range(N)], -0.16, 0)
for k in range(N):
    a, b = at(k), at(k + 1)
    long = math.dist(a, b)
    mid = long / 2
    hole = opening(dict(at=mid, sill=0, wide=long - 0.62, spring=2.35, arch="ogee"))
    clover = shapely.unary_union([shapely.Point(mid + x, 4.42 + y).buffer(0.2) for x, y in ((0.17, 0), (-0.17, 0), (0, 0.17), (0, -0.17))])
    face = box(0, 0, long, TOP).difference(hole).difference(clover)
    S.cutout("paint", a, b, face, 0.16)
    # A rim around the arch and the clover, and a thin post in the middle that hangs from its point.
    S.cutout("ashlar", a, b, hole.buffer(0.09, join_style=2).difference(hole).intersection(box(0, 0, long, TOP)), 0.26)
    S.cutout("ashlar", a, b, clover.buffer(0.08).difference(clover), 0.26)
    y = Polygon([(mid - 0.04, 4.0), (mid - 0.04, 2.75), (mid, 2.5), (mid + 0.04, 2.75), (mid + 0.04, 4.0)])
    arms = [Polygon([(mid, 2.95), (mid + s * (mid - 0.36), 2.5), (mid + s * (mid - 0.36), 2.62), (mid, 3.08)]) for s in (1, -1)]
    S.cutout("ashlar", a, b, shapely.unary_union([y, *arms]).intersection(hole), 0.12)
    if k in (1, 2, 3, 4, 5):
        S.cutout("paint", a, b, box(0.2, 0, long - 0.2, 1.15), 0.12)
        S.cutout("ashlar", a, b, box(0.2, 1.1, long - 0.2, 1.22), 0.24)
        S.cutout("ashlar", a, b, shapely.unary_union([box(0.36 + i * 0.44, 0.2, 0.7 + i * 0.44, 0.98) for i in range(3)]).difference(shapely.unary_union([box(0.42 + i * 0.44, 0.26, 0.64 + i * 0.44, 0.92) for i in range(3)])), 0.18)
    c, d = at(k, R + 0.1), at(k + 1, R + 0.1)
    S.cutout("ashlar", c, d, box(-0.05, TOP - 0.14, math.dist(c, d) + 0.05, TOP + 0.02), 0.42)
    S.parapet(a, b, TOP, TOP + 0.62, 0.2, notch=0.52, kind="paint")
    # The square posts and their finials.
    u, v = at(k)
    t = 2 * math.pi * k / N
    post = lambda h: [(u + math.cos(t + math.pi / 4 + math.pi / 2 * i) * h, v + math.sin(t + math.pi / 4 + math.pi / 2 * i) * h) for i in range(4)]
    S.prism("paint", post(0.24), -0.02, TOP + 0.75)
    for z in (0.0, 2.3, TOP - 0.1, TOP + 0.62):
        S.prism("ashlar", post(0.31), z, z + 0.14, bottom=True)
    S.cone("paint", post(0.2), TOP + 0.76, (u, v, TOP + 2.35))
    S.turned([(0.0, TOP + 2.2), (0.08, TOP + 2.3), (0.08, TOP + 2.38), (0, TOP + 2.48)], "ashlar", 8, (u, v))
# The roof outside, and the plaster vault that is seen from below.
S.turned([(R - 0.1, TOP + 0.1), (R * 0.6, TOP + 0.5), (0, TOP + 0.75)], "lead", N)
ring = [(R - 0.12, 2.9), (R * 0.86, 3.75), (R * 0.62, 4.45), (R * 0.32, 4.72), (0.28, 4.4), (0.1, 4.1), (0, 4.0)]
spot = lambda r, z, k: (*at(k, r), z)
for (r0, z0), (r1, z1) in zip(ring[1:], ring[2:]):
    for k in range(N):
        S.quad("paint", spot(r0, z0, k), spot(r1, z1, k), spot(r1, z1, k + 1), spot(r0, z0, k + 1))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
