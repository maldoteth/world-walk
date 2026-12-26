"""The Pepperpot in Godalming, the small town hall of 1814: a white room on open arches in the middle of the High Street, with a clock turret on its roof.
The outline is the open map's, and the heights are measured in the national laser scan. Arches, windows and turret follow the usual look of the house.

u runs east along the High Street, v runs north, both from the middle. Heights are above the street.
"""
import math, sys
from gothic import Stone

TURN = 4
S = Stone()
COLORS = {"paint": "#e6e0d0", "ashlar": "#cfc6b2", "slate": "#6f4a3c", "lead": "#8d9290", "wood": "#4a3b30", "glass": "#4a565d", "gold": "#c9a24a", "paint-dark": "#2d3338"}
FLOOR, EAVES, ROOF, DRUM, TIP = 4.1, 8.0, 9.6, 12.4, 14.1
ring = [(-5.9, -1.7), (-4.0, -3.7), (4.0, -3.7), (5.9, -1.7), (5.9, 1.7), (4.0, 3.7), (-4.0, 3.7), (-5.9, 1.7)]
walls = list(zip(ring, ring[1:] + ring[:1]))
grow = lambda k: [(u * (1 + k / 5.9), v * (1 + k / 3.7)) for u, v in ring]
for a, b in walls:
    long = math.dist(a, b)
    n = 3 if long > 5 else 1
    spots = [long * (k + 0.5) / n for k in range(n)]
    wide = min(1.9, long / n - 0.75)
    # Open arches below, with the same wall seen from inside, and tall sash windows above.
    arches = [dict(at=s, sill=0.0, wide=wide, spring=1.95, arch="round", stone="paint", through=0.42) for s in spots]
    S.wall(a, b, 0, FLOOR, arches, "paint", strings=[(FLOOR - 0.25, 0.3, 0.2)])
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n_in = (-d[1] * 0.42, d[0] * 0.42)
    p, q = (b[0] + n_in[0] - d[0] * 0.2, b[1] + n_in[1] - d[1] * 0.2), (a[0] + n_in[0] + d[0] * 0.2, a[1] + n_in[1] + d[1] * 0.2)
    S.wall(p, q, 0, FLOOR, [dict(at=long - 0.2 - s, sill=0.0, wide=wide, spring=1.95, arch="round", stone="paint", through=0.0, hood=False) for s in spots], "paint")
    S.wall(a, b, FLOOR, EAVES, [dict(at=s, sill=FLOOR + 0.75, wide=min(1.15, wide), spring=1.35, arch="round", stone="paint") for s in spots], "paint", deep=0.22, strings=[(EAVES - 0.2, 0.34, 0.26)])
    # White sash bars in front of the glass.
    half = min(1.15, wide) / 2
    for s in spots:
        put = lambda t, z: (a[0] + d[0] * (s + t) + n_in[0] * 0.4, a[1] + d[1] * (s + t) + n_in[1] * 0.4, FLOOR + 0.75 + z)
        for t in (-half / 3, half / 3):
            S.quad("paint", put(t - 0.018, 0), put(t + 0.018, 0), put(t + 0.018, 1.35 + half * 0.92), put(t - 0.018, 1.35 + half * 0.92))
        for z, w in ((0.45, 0.018), (0.9, 0.032), (1.35, 0.018)):
            S.quad("paint", put(-half, z - w), put(half, z - w), put(half, z + w), put(-half, z + w))
S.prism("paint", ring, FLOOR - 0.35, FLOOR - 0.3, bottom=True)
S.prism("ashlar", grow(0.12), -0.3, 0.12)
# A tiled roof with a wide edge, rising to the turret.
S.prism("paint", grow(0.42), EAVES, EAVES + 0.16, bottom=True)
edge, neck = grow(0.45), [(1.32 * math.cos(math.pi * (k / 4 + 9 / 8)), 1.32 * math.sin(math.pi * (k / 4 + 9 / 8))) for k in range(8)]
for k in range(8):
    j = (k + 1) % 8
    S.quad("slate", (*edge[k], EAVES + 0.16), (*edge[j], EAVES + 0.16), (*neck[j], ROOF), (*neck[k], ROOF))
# The turret, with a clock on four of its sides.
S.prism("paint", neck, ROOF - 0.5, DRUM)
for k in range(8):
    a, b = neck[k], neck[(k + 1) % 8]
    long, m = math.dist(a, b), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    r = math.hypot(*m)
    o, d = (m[0] / r, m[1] / r), ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    if k % 2:
        disc = lambda rad, out: [(m[0] + o[0] * out + d[0] * rad * math.cos(t), m[1] + o[1] * out + d[1] * rad * math.cos(t), ROOF + 1.25 + rad * math.sin(t)) for t in (2 * math.pi * i / 20 for i in range(20))]
        for rad, out, kind in ((0.44, 0.03, "gold"), (0.39, 0.05, "paint-dark")):
            f = disc(rad, out)
            for i in range(1, 19):
                S.tri(kind, f[0], f[i], f[i + 1])
        for angle, size in ((60, 0.32), (-30, 0.22)):
            t = math.radians(angle)
            x, y = math.cos(t), math.sin(t)
            put = lambda s, w: (m[0] + o[0] * 0.07 + d[0] * (x * s - y * w), m[1] + o[1] * 0.07 + d[1] * (x * s - y * w), ROOF + 1.25 + y * s + x * w)
            S.quad("gold", put(0, -0.025), put(size, -0.012), put(size, 0.012), put(0, 0.025))
    else:
        S.wall((a[0] * 1.01, a[1] * 1.01), (b[0] * 1.01, b[1] * 1.01), ROOF + 0.4, DRUM - 0.1, [dict(at=long / 2 * 1.01, sill=ROOF + 0.7, wide=0.55, spring=0.75, arch="round", glass="wood", stone="paint", hood=False)], "paint", deep=0.1)
S.prism("paint", [(u * 1.16, v * 1.16) for u, v in neck], DRUM, DRUM + 0.16, bottom=True)
S.turned([(1.42, DRUM + 0.16), (1.34, DRUM + 0.45), (1.05, DRUM + 0.95), (0.55, DRUM + 1.35), (0.16, DRUM + 1.55), (0.0, TIP)], "lead", 24)
S.turned([(0.03, TIP - 0.1), (0.03, TIP + 1.3)], "wood", 6)
S.turned([(0.0, TIP + 0.24), (0.13, TIP + 0.36), (0.0, TIP + 0.48)], "gold", 12)
S.block("gold", -0.1, -0.015, 0.75, 0.015, TIP + 0.95, TIP + 1.2, bottom=True)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
