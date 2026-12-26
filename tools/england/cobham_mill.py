"""Cobham Mill on the River Mole, about 1800: red brick under a steep half-hipped roof of clay tiles, a water wheel on its north side and a tarred wooden shed that bridges the mill stream.
Its outline comes from OpenStreetMap, and its heights and direction from the national laser scan. The walls, roof and wheel follow its entry on the National Heritage List, 1190885, and openly licensed photos.

u runs along the ridge, from the garden end toward the road's end, v toward the shed. Heights are above the path.
"""
import math, sys
from gothic import Stone

TURN = 31
S = Stone()
COLORS = {"brick": "#a5644a", "clay": "#9a5f45", "paint": "#efede6", "plank": "#33312f", "stone": "#b9ac98", "iron": "#2b2d2f", "wood": "#5b4a3a", "oak": "#8a7358", "glass": "#3a4650"}
A, B, EAVES, RIDGE, HIP = 3.8, 2.6, 3.95, 7.35, 5.85
sash = lambda at, sill, wide=0.95, tall=1.25: dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=3, sash=3, bar=0.05, stone="paint", hood=False)
c = [(-A, -B), (A, -B), (A, B), (-A, B)]
slope = (RIDGE - EAVES) / B
cut = B * (RIDGE - HIP) / (RIDGE - EAVES)
gable = [(2 * B, EAVES), (B + cut, HIP), (B - cut, HIP), (0, EAVES)]
S.wall(c[0], c[1], -2.0, EAVES, [sash(1.7, 2.5), sash(5.6, 2.5), sash(1.7, 0.6), dict(at=4.4, sill=0.05, wide=1.05, spring=2.0, arch="flat", door=True, stone="paint", hood=False)], kind="brick", deep=0.16)
S.wall(c[1], c[2], -2.0, EAVES, [sash(1.7, 2.5)], kind="brick", deep=0.16, gable=gable)
S.wall(c[2], c[3], -2.0, EAVES, [sash(2.5, 2.5), sash(5.8, 2.5)], kind="brick", deep=0.16)
S.wall(c[3], c[0], -2.0, EAVES, [sash(3.5, 1.35), dict(at=B, sill=5.0, wide=0.55, spring=0.4, arch="flat", stone="paint", hood=False)], kind="brick", deep=0.16, gable=gable)
S.prism("brick", [(-A - 0.04, -B - 0.04), (A + 0.04, -B - 0.04), (A + 0.04, B + 0.04), (-A - 0.04, B + 0.04)], -2.0, 0.35)


def roof(kind, half, back, low, high, hip, over=0.22, thick=0.13):
    """A pitched roof along u whose two ends lean in from the height `hip` up."""
    k = (high - low) / half
    e, zl = half + over, low - over * k + 0.06
    w = half * (high - hip) / (high - low)
    run = w * 0.62
    for s in (1, -1):
        p = [(-back - over, -s * e, zl), (back + over, -s * e, zl), (back + over, -s * w, hip + 0.06), (back + over - run, 0, high + 0.06), (-back - over + run, 0, high + 0.06), (-back - over, -s * w, hip + 0.06)]
        q = p if s > 0 else p[::-1]
        for i in range(1, len(q) - 1):
            S.tri(kind, q[0], q[i], q[i + 1])
        d = lambda t: (t[0], t[1], t[2] - thick)
        for i in range(1, len(q) - 1):
            S.tri(kind, d(q[0]), d(q[i + 1]), d(q[i]))
        for x, y in zip(q, q[1:] + q[:1]):
            S.quad(kind, d(x), d(y), y, x)
    for s in (1, -1):
        u = s * (back + over)
        t = [(u, -s * w, hip + 0.06), (u, s * w, hip + 0.06), (u - s * run, 0, high + 0.06)]
        S.tri(kind, *t)
        S.quad(kind, (*t[0][:2], hip - thick), (*t[1][:2], hip - thick), t[1], t[0])
    # The row of ridge tiles.
    r = [(-back - over + run, 0.0), (back + over - run, 0.0)]
    S.quad(kind, (r[0][0], -0.13, high), (r[1][0], -0.13, high), (r[1][0], 0, high + 0.15), (r[0][0], 0, high + 0.15))
    S.quad(kind, (r[1][0], 0.13, high), (r[0][0], 0.13, high), (r[0][0], 0, high + 0.15), (r[1][0], 0, high + 0.15))


roof("clay", B, A, EAVES, RIDGE, HIP)
S.block("iron", -A - 0.1, -B - 0.34, A + 0.1, -B - 0.24, EAVES - 0.32, EAVES - 0.2, bottom=True)
S.block("iron", -A - 0.1, B + 0.24, A + 0.1, B + 0.34, EAVES - 0.32, EAVES - 0.2, bottom=True)
# The wooden shed over the stream, on the road's side of the wheel, on brick footings.
u0, u1, v1 = A - 2.25, A, B + 5.75
S.block("brick", u0, B, u1, v1, -2.0, 0.6)
for i in range(11):
    z = 0.6 + i * 0.19
    S.block("plank", u0 - 0.05, B, u1 + 0.05, v1 + 0.05, z, z + 0.15, bottom=True)
    S.block("plank", u0 - 0.02, B, u1 + 0.02, v1 + 0.02, z + 0.15, z + 0.19)
S.block("brick", u0 - 0.1, v1 - 0.15, u1 + 0.1, v1 + 0.2, -2.0, 3.55)
S.block("stone", u0 - 0.16, v1 - 0.21, u1 + 0.16, v1 + 0.26, 3.55, 3.65, bottom=True)
mid = (u0 + u1) / 2
for s in (1, -1):
    e = mid + s * (u1 - mid + 0.2)
    q = [(e, B + 0.02, 2.55), (e, v1 - 0.12, 2.55), (mid, v1 - 0.12, 3.5), (mid, B + 0.02, 3.5)]
    S.quad("clay", *(q if s > 0 else q[::-1]))
    S.quad("clay", *[(x, y, z - 0.1) for x, y, z in (q[::-1] if s > 0 else q)])
    S.quad("clay", *([(e, B + 0.02, 2.45), (e, v1 - 0.12, 2.45), (e, v1 - 0.12, 2.55), (e, B + 0.02, 2.55)] if s > 0 else [(e, v1 - 0.12, 2.45), (e, B + 0.02, 2.45), (e, B + 0.02, 2.55), (e, v1 - 0.12, 2.55)]))
# The wheel: two iron rims with eight spokes, and forty wooden paddles between them.
R, AXLE = 2.1, (-0.75, 0.05)
w0, w1 = B + 0.35, B + 1.75
at = lambda t, r: (AXLE[0] + r * math.cos(t), AXLE[1] + r * math.sin(t))
for v in (w0, w1):
    for i in range(48):
        t0, t1 = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48
        a, b, c1, d = at(t0, R - 0.22), at(t1, R - 0.22), at(t1, R), at(t0, R)
        for y, flip in ((v + 0.05, 0), (v - 0.05, 1)):
            q = [(a[0], y, a[1]), (b[0], y, b[1]), (c1[0], y, c1[1]), (d[0], y, d[1])]
            S.quad("iron", *(q[::-1] if flip else q))
        S.quad("iron", (d[0], v - 0.05, d[1]), (c1[0], v - 0.05, c1[1]), (c1[0], v + 0.05, c1[1]), (d[0], v + 0.05, d[1]))
        S.quad("iron", (a[0], v + 0.05, a[1]), (b[0], v + 0.05, b[1]), (b[0], v - 0.05, b[1]), (a[0], v - 0.05, a[1]))
    for i in range(8):
        t = 2 * math.pi * i / 8
        n = (-math.sin(t) * 0.06, math.cos(t) * 0.06)
        p, q = at(t, 0.1), at(t, R - 0.1)
        for y, flip in ((v + 0.03, 0), (v - 0.03, 1)):
            f = [(p[0] - n[0], y, p[1] - n[1]), (p[0] + n[0], y, p[1] + n[1]), (q[0] + n[0], y, q[1] + n[1]), (q[0] - n[0], y, q[1] - n[1])]
            S.quad("iron", *(f if flip else f[::-1]))
            S.quad("iron", *(f[::-1] if flip else f))
for i in range(36):
    t = 2 * math.pi * i / 36
    a, b = at(t, R - 0.2), at(t + 0.05, R + 0.36)
    for f in (1, -1):
        q = [(a[0], w0, a[1]), (a[0], w1, a[1]), (b[0], w1, b[1]), (b[0], w0, b[1])]
        S.quad("oak" if i % 5 == 0 else "wood", *(q if f > 0 else q[::-1]))
for i in range(12):
    a, b = [at(2 * math.pi * (i + k) / 12, 0.16) for k in (0, 1)]
    S.quad("iron", (a[0], w1 + 0.5, a[1]), (b[0], w1 + 0.5, b[1]), (b[0], B, b[1]), (a[0], B, a[1]))
# The wall between the wheel and the garden, and the railing beside the end wall.
S.block("brick", -A - 0.3, w1 + 0.45, u0, w1 + 0.8, -2.0, 0.95)
S.block("stone", -A - 0.36, w1 + 0.4, u0, w1 + 0.85, 0.95, 1.05, bottom=True)
for i in range(14):
    v = -B + 0.4 + i * 0.36
    S.block("iron", -A - 1.32, v - 0.015, -A - 1.29, v + 0.015, -0.2, 1.1)
S.block("iron", -A - 1.33, -B + 0.4, -A - 1.28, -B + 0.4 + 13 * 0.36, 1.05, 1.1, bottom=True)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
