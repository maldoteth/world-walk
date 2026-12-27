"""The Royal Garrison Church of All Saints in Aldershot, from 1863: red brick with stone dressings, three gabled aisles, a chancel, and a tower with a slate spire.
The plan, the roofs and the tower are measured in the national laser scan. The windows, buttresses, porches and trim follow openly licensed photographs on Wikimedia Commons.

u runs along the nave toward the altar, v runs across it to the north. Heights are above the ground around the church.
"""
import math, sys
from gothic import Stone

TURN = -8
S = Stone()
COLORS = {"ashlar": "#c9b78f", "stone": "#bfae88", "brick": "#93503c", "slate": "#5f666c", "glass": "#2f363d", "wood": "#4d3626", "metal": "#4a4d50"}
FOOT = -1.0
arch = lambda at, sill, wide, spring, lights=1, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, stone="stone", bar=0.12, **k)
pair = lambda m, sill=2.6, tall=2.6: [arch(m - 0.6, sill, 0.72, tall, hood=False), arch(m + 0.6, sill, 0.72, tall, hood=False)]


def cross(u, v, z):
    """The stone cross on the point of an east or west gable."""
    S.block("stone", u - 0.25, v - 0.25, u + 0.25, v + 0.25, z - 0.3, z + 0.45)
    S.beam("stone", (u, v, z + 0.4), (u, v, z + 1.75), 0.1, 0.1)
    S.beam("stone", (u, v - 0.48, z + 1.2), (u, v + 0.48, z + 1.2), 0.1, 0.1)


def gable(u, v0, v1, eaves, top, out, windows=(), side=0.45, band=True):
    """A brick end wall with a stone coping, kneelers and a cross. `out` is 1 for an end that looks east, -1 for west."""
    a, b = ((u, v0), (u, v1)) if out > 0 else ((u, v1), (u, v0))
    m = (v0 + v1) / 2
    S.wall(a, b, FOOT, eaves, list(windows), kind="brick", gable=top + 0.15, strings=[(1.3, 0.16, 0.2)] if band else ())
    for v in (v0, v1):
        S.beam("stone", (u - out * 0.12, v, eaves + 0.12), (u - out * 0.12, m, top + 0.32), 0.27, 0.12)
        S.block("stone", u - 0.35, v - 0.32, u + 0.25, v + 0.32, eaves - 0.45, eaves + 0.3)
    cross(u - out * 0.12, m, top + 0.45)


def roof(u0, u1, v0, v1, eaves, top, crest=True):
    m, half = (v0 + v1) / 2, (v1 - v0) / 2
    S.ridge((u0, m), (u1, m), half + 0.22, eaves - 0.1, top, kind="slate", rolls=0)
    if crest:
        S.crest((u0 + 0.2, m), (u1 - 0.2, m), top, "metal", 0.45, 0.3)


def side(u0, u1, v, eaves, out, windows, buttresses=()):
    """A brick wall along the church, with a stone band, a brick cornice and buttresses."""
    a, b = ((u0, v), (u1, v)) if out < 0 else ((u1, v), (u0, v))
    along = lambda x: x - u0 if out < 0 else u1 - x
    S.wall(a, b, FOOT, eaves, [dict(w, at=along(w["at"])) for w in windows], kind="brick", strings=[(1.3, 0.16, 0.2), (eaves - 0.5, 0.12, 0.16)])
    n = int((u1 - u0) / 0.5)
    for k in range(n):
        x = u0 + (k + 0.5) * (u1 - u0) / n
        S.block("brick", x - 0.12, v, x + 0.12, v + out * 0.16, eaves - 0.34, eaves - 0.12)
    for x in buttresses:
        pier((x, v), (0, out), eaves - 1.5)


def pier(at, out, top, wide=0.85):
    S.buttress(at, out, [(1.25, top * 0.52), (0.75, top)], wide, kind="brick")
    # Its stone slopes.
    o, s = out, (-out[1], out[0])
    for deep, less, z in ((1.25, 0.75, top * 0.52), (0.75, 0.05, top)):
        rise = min(1.6, (deep - less) * 1.5)
        p = lambda d, w, h: (at[0] + o[0] * d + s[0] * w, at[1] + o[1] * d + s[1] * w, h)
        w = wide / 2 + 0.05
        S.quad("stone", p(deep + 0.06, -w, z - 0.02), p(deep + 0.06, w, z - 0.02), p(less, w, z + rise + 0.07), p(less, -w, z + rise + 0.07))
        for a, b in ((-w, 1), (w, -1)):
            tri = [p(deep + 0.06, a, z - 0.02), p(less, a, z + rise + 0.07), p(less, a, z - 0.02)]
            S.tri("stone", *(tri if b > 0 else tri[::-1]))


W, E = -12.7, 32.6
NAVE, SOUTH, NORTH = (-11.5, -1.5), (-17.9, -11.5), (-1.5, 4.7)
# The nave and the chancel under one long roof.
gable(W, *NAVE, 8.2, 14.3, -1, [arch(5.0, 4.2, 2.6, 3.6, 3), arch(5.0, 11.6, 0.6, 0.7, hood=False), ])
gable(E, -11.9, -2.3, 7.2, 14.4, 1, [arch(4.8, 3.6, 4.6, 3.2, 5), arch(4.8, 11.6, 0.6, 0.7, hood=False)])
roof(W + 0.2, 25.0, *NAVE, 8.3, 14.2)
roof(25.0, E - 0.2, -11.9, -2.3, 7.3, 14.3)
# The brick between the two roofs, where one stands higher or wider than the other.
for u, v0, v1, eaves, top, out in ((25.05, *NAVE, 8.3, 14.15, 1), (24.95, -11.9, -2.3, 7.3, 14.25, -1)):
    a, b = ((u, v0), (u, v1)) if out > 0 else ((u, v1), (u, v0))
    S.wall(a, b, 2.0, eaves, [], kind="brick", gable=top)
side(26.0, E, -2.3, 7.2, 1, pair(30.6, 3.0, 2.2))
side(27.4, E, -11.9, 7.2, -1, pair(30.6, 3.0, 2.2))
for v, o in ((-2.3, 1), (-11.9, -1)):
    pier((E - 0.5, v), (0, o), 5.4)
    pier((E, v - o * 0.5), (1, 0), 5.4)
# The north aisle, up to the tower.
gable(W, *NORTH, 5.4, 11.1, -1, [arch(3.1, 2.8, 1.7, 3.1, 2), arch(3.1, 8.6, 0.4, 0.6, hood=False)])
roof(W + 0.2, 18.4, *NORTH, 5.5, 11.0)
side(W, 18.4, NORTH[1], 5.4, 1, [w for m in (-9.7, 2.9, 7.4, 11.9, 16.0) for w in pair(m)], (-12.2, 0.6, 5.2, 9.7, 14.1))
pier((W, NORTH[1] - 0.5), (-1, 0), 4.6)
pier((W, NORTH[0]), (-1, 0), 6.8)
# The south aisle, up to the vestry.
gable(W, *SOUTH, 5.4, 11.1, -1, [arch(3.2, 2.8, 1.7, 3.1, 2), arch(3.2, 8.6, 0.4, 0.6, hood=False)])
roof(W + 0.2, 21.0, *SOUTH, 5.5, 11.0)
side(W, 19.2, SOUTH[0], 5.4, -1, [w for m in (-9.7, 2.9, 7.4, 11.9, 16.4) for w in pair(m)], (-12.2, 0.6, 5.2, 9.7, 14.1))
pier((W, SOUTH[0] + 0.5), (-1, 0), 4.6)
pier((W, SOUTH[1]), (-1, 0), 6.8)


def across(u0, u1, v0, v1, eaves, top, out, windows=(), door=None, sides=(), reach=0.0):
    """A short wing whose ridge runs across the church, with its gable at v1. `out` is 1 for north."""
    a, b = ((u1, v1), (u0, v1)) if out > 0 else ((u0, v1), (u1, v1))
    m = (u0 + u1) / 2
    S.wall(a, b, FOOT, eaves, list(windows) + ([door] if door else []), kind="brick", gable=top + 0.12, strings=[(1.3, 0.14, 0.18)] if not door else ())
    for u in (u0, u1):
        S.beam("stone", (u, v1 - out * 0.12, eaves + 0.1), (m, v1 - out * 0.12, top + 0.28), 0.12, 0.25)
        S.block("stone", u - 0.28, v1 - out * 0.3 - 0.3, u + 0.28, v1 - out * 0.3 + 0.35, eaves - 0.4, eaves + 0.25)
    S.block("stone", m - 0.22, v1 - out * 0.12 - 0.22, m + 0.22, v1 - out * 0.12 + 0.22, top + 0.1, top + 0.75)
    S.beam("stone", (m, v1 - out * 0.12, top + 0.7), (m, v1 - out * 0.12, top + 1.8), 0.1, 0.1)
    S.beam("stone", (m - 0.42, v1 - out * 0.12, top + 1.35), (m + 0.42, v1 - out * 0.12, top + 1.35), 0.1, 0.1)
    for u, o in ((u0, -1), (u1, 1)):
        p, q = ((u, v0), (u, v1)) if (o > 0) == (out > 0) else ((u, v1), (u, v0))
        S.wall(p, q, FOOT, eaves, list(sides), kind="brick")
    S.ridge((m, v0 - out * reach), (m, v1 - out * 0.2), (u1 - u0) / 2 + 0.2, eaves - 0.1, top, kind="slate", rolls=0)


# The porches near the west end, on both sides.
three = [arch(x, 1.5, 0.42, 1.5, hood=False) for x in (1.5, 2.25, 3.0)]
across(-7.2, -1.9, NORTH[1], 10.0, 4.3, 7.8, 1, door=arch(2.65, 0.0, 2.2, 2.3, door=True), sides=[dict(w, at=w["at"] + 0.3) for w in three], reach=1.2)
across(-7.4, -2.0, SOUTH[0], -22.9, 4.3, 7.7, -1, door=arch(2.7, 0.0, 2.2, 2.3, door=True), sides=[dict(w, at=w["at"] + 0.1) for w in three], reach=1.2)
# The transept with the tall traceried window, south of the chancel.
across(18.9, 25.9, -14.6, -20.0, 7.4, 12.3, -1, [arch(3.5, 3.6, 2.6, 3.4, 3), arch(3.5, 9.7, 0.36, 0.5, hood=False)], reach=4.0)
for u, o in ((18.9, -1), (25.9, 1)):
    pier((u - o * 0.45, -20.0), (0, -1), 5.4)
    pier((u, -19.5), (o, 0), 5.4)
# East of it, the gable with the round window, and the little vestry.
gable(29.2, -18.6, -11.9, 5.4, 10.3, 1, [dict(at=3.35, sill=7.0, wide=0.3, spring=0.3, arch="flat", hood=False)], band=False)
roof(24.0, 29.1, -18.6, -11.9, 5.5, 10.2, crest=False)
side(25.9, 29.2, -18.6, 5.4, -1, [])
gable(32.0, -19.2, -14.2, 2.9, 6.1, 1, [arch(2.5, 1.6, 0.7, 1.1, 1, hood=False)], band=False)
roof(29.2, 31.9, -19.2, -14.2, 3.0, 6.0, crest=False)
side(29.2, 32.0, -19.2, 2.9, -1, pair(30.6, 1.3, 1.1))
S.wall((32.0, -14.2), (29.2, -14.2), FOOT, 2.9, [], kind="brick")
# The round window with its six lobes.
at = lambda y, z, out: (29.2 + out, -15.25 + y, z)
def circle(r, cy, cz, out, kind, inner=0.0, m=30):
    for k in range(m):
        a, b = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
        p = [at(cy + r * math.cos(a), cz + r * math.sin(a), out), at(cy + r * math.cos(b), cz + r * math.sin(b), out)]
        if inner:
            q = [at(cy + inner * math.cos(b), cz + inner * math.sin(b), out), at(cy + inner * math.cos(a), cz + inner * math.sin(a), out)]
            S.quad(kind, p[0], p[1], *q)
        else:
            S.tri(kind, p[0], p[1], at(cy, cz, out))
circle(1.45, 0, 7.2, 0.04, "stone")
circle(1.62, 0, 7.2, 0.1, "stone", 1.25)
for k in range(6):
    a = math.pi / 6 + k * math.pi / 3
    circle(0.4, 0.75 * math.cos(a), 7.2 + 0.75 * math.sin(a), 0.07, "glass", m=14)
circle(0.3, 0, 7.2, 0.07, "glass", m=14)
# The brick chimney beside it.
S.block("brick", 27.9, -12.4, 28.9, -11.5, 6, 14.6)
S.block("stone", 27.75, -12.55, 29.05, -11.35, 14.6, 14.95)
# The tower.
T = (18.3, -2.1, 25.2, 4.9)
corner = [(T[0], T[1]), (T[2], T[1]), (T[2], T[3]), (T[0], T[3])]
BELL, TOP = 14.6, 23.4
inset = lambda d, plan=corner: [(u + (d if u < 21 else -d), v + (d if v < 1 else -d)) for u, v in plan]
for i, a in enumerate(corner):
    b = corner[(i + 1) % 4]
    long = math.dist(a, b)
    S.wall(a, b, FOOT, BELL, [dict(at=long / 2, sill=11.2, wide=0.75, spring=1.5, arch="flat", stone="stone", hood=False)] + ([arch(long / 2, 3.2, 1.0, 2.2, hood=False)] if i == 2 else []), kind="brick", strings=[(1.3, 0.16, 0.2), (BELL - 0.2, 0.18, 0.3)])
upper = inset(0.18)
for i, a in enumerate(upper):
    b = upper[(i + 1) % 4]
    long = math.dist(a, b)
    S.wall(a, b, BELL, TOP, [arch(long / 2 + d, BELL + 0.9, 1.55, 4.0, 2) for d in (-1.35, 1.35)], kind="brick", strings=[(TOP - 0.9, 0.12, 0.16), (TOP - 0.25, 0.28, 0.35)])
    n = (b[1] - a[1]) / long, -(b[0] - a[0]) / long
    d = (b[0] - a[0]) / long, (b[1] - a[1]) / long
    # The slats of the belfry.
    for m in (-1.35, 1.35):
        for k in range(12):
            z = BELL + 1.1 + k * 0.38
            p, q = [(a[0] + d[0] * (long / 2 + m + s) - n[0] * 0.2, a[1] + d[1] * (long / 2 + m + s) - n[1] * 0.2, z) for s in (-0.72, 0.72)]
            S.beam("wood", p, q, 0.09, 0.07)
for u, v in corner:
    o = (-1 if u < 21 else 1, -1 if v < 1 else 1)
    if o[1] > 0:
        pier((u - o[0] * 0.55, v), (0, 1), 11.0, 1.05)
        pier((u, v - 0.55), (o[0], 0), 11.0, 1.05)
# The spire: it flares at its foot and has a small gabled opening on each side.
M, PEAK = (21.75, 1.4), 35.6
square = lambda r: [(M[0] - r, M[1] - r), (M[0] + r, M[1] - r), (M[0] + r, M[1] + r), (M[0] - r, M[1] + r)]
def ringed(r0, z0, r1, z1, kind="slate"):
    a, b = square(r0), square(r1)
    for i in range(4):
        j = (i + 1) % 4
        S.quad(kind, (*a[i], z0), (*a[j], z0), (*b[j], z1), (*b[i], z1))
S.prism("stone", square(3.72), TOP - 0.05, TOP + 0.12, bottom=True)
ringed(3.75, TOP + 0.12, 2.85, TOP + 1.7)
ringed(2.85, TOP + 1.7, 0.16, PEAK)
S.block("stone", M[0] - 0.24, M[1] - 0.24, M[0] + 0.24, M[1] + 0.24, PEAK - 0.7, PEAK + 0.1)
S.beam("metal", (*M, PEAK), (*M, PEAK + 1.9), 0.05, 0.05)
S.beam("metal", (M[0], M[1] - 0.45, PEAK + 1.3), (M[0], M[1] + 0.45, PEAK + 1.3), 0.05, 0.05)
for k in range(4):
    a = k * math.pi / 2
    f = lambda x, y, z: (M[0] + x * math.cos(a) - y * math.sin(a), M[1] + x * math.sin(a) + y * math.cos(a), z)
    r = lambda z: 2.85 - (z - TOP - 1.7) * (2.69 / (PEAK - TOP - 1.7))
    low, mid, high, w = TOP + 2.3, TOP + 4.0, TOP + 5.6, 0.62
    x = r(low) + 0.12
    face = [f(x, -w, low), f(x, w, low), f(x, w, mid), f(x, 0, high), f(x, -w, mid)]
    for i in range(1, 4):
        S.tri("stone", face[0], face[i], face[i + 1])
    S.quad("wood", f(x + 0.03, -0.3, low + 0.3), f(x + 0.03, 0.3, low + 0.3), f(x + 0.03, 0.3, mid - 0.1), f(x + 0.03, -0.3, mid - 0.1))
    S.tri("wood", f(x + 0.03, -0.3, mid - 0.1), f(x + 0.03, 0.3, mid - 0.1), f(x + 0.03, 0, mid + 0.5))
    for s in (-1, 1):
        q = [f(x, s * w, low), f(0.9, s * w, low), f(r(mid) - 0.15, s * w, mid), f(x, s * w, mid)]
        S.quad("slate", *(q if s > 0 else q[::-1]))
        S.quad("slate", *((f(x + 0.08, s * (w + 0.1), mid - 0.1), f(r(mid) - 0.4, s * (w + 0.1), mid - 0.1), f(r(high) - 0.25, 0, high + 0.08), f(x + 0.08, 0, high + 0.08))[::s]))
    S.beam("stone", f(x, 0, high), f(x, 0, high + 1.1), 0.07, 0.07)
    S.beam("stone", f(x, -0.28, high + 0.75), f(x, 0.28, high + 0.75), 0.06, 0.06)
# The low vestry east of the tower, with a five-sided end under a small pointed roof.
S.wall((31.0, 4.4), (25.2, 4.4), FOOT, 3.6, [arch(x, 1.3, 0.5, 1.2, hood=False) for x in (3.6, 4.5)], kind="brick", strings=[(1.1, 0.12, 0.16)])
S.wall((31.0, -2.3), (31.0, 4.4), FOOT, 3.6, [], kind="brick", gable=6.4)
S.ridge((25.2, 1.05), (30.9, 1.05), 3.5, 3.5, 6.3, kind="slate", rolls=0)
apse = [(32.0 + 2.5 * math.cos(math.radians(a)), 1.4 + 2.5 * math.sin(math.radians(a))) for a in (-112, -67, -22, 23, 68, 113)]
for a, b in zip(apse, apse[1:]):
    long = math.dist(a, b)
    S.wall(a, b, FOOT, 3.4, [arch(long / 2 + d, 1.4, 0.45, 1.0, hood=False) for d in (-0.38, 0.38)], kind="brick", strings=[(1.1, 0.12, 0.16), (3.2, 0.14, 0.2)])
S.cone("slate", [(31.7 + (u - 31.7) * 1.1, 1.4 + (v - 1.4) * 1.1) for u, v in apse], 3.4, (31.7, 1.4, 6.0))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
