"""St Mary's Church in Horsham: sandstone walls, one long roof of heavy Horsham stone over the nave and the chancel, five gables along the south aisle, and a tower whose shingled spire is 44 meters tall. The modern hall stands in front.
The plan and every roof are measured in the national laser scan. The windows, the spire's shape and the hall follow openly licensed photographs on Wikimedia Commons.

u runs along the nave toward the altar, v runs across it to the north. Heights are above the churchyard.
"""
import math, os, sys
from gothic import Stone
from homes import kit
from side import sides

TURN = -20
S = Stone()
Side = sides(S)
FOOT = -1.6
house = kit(S, FOOT)[3]
COLORS = {"ashlar": "#a58d64", "stone": "#bba983", "grey stone": "#8f8775", "slate": "#544b43", "shingle tile": "#47443f", "glass": "#2b3138", "wood": "#4a3527", "metal": "#25272a", "gold": "#c9a04a", "lead": "#8c97a0", "render": "#d8c08a", "paint": "#c9c1ac"}
arch = lambda at, sill, wide, spring, lights=1, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, stone="stone", bar=0.11, **k)
lancet = lambda at, sill, tall, wide=0.62: arch(at, sill, wide, tall, hood=False)


def roof(quads):
    for q in quads:
        S.quad("slate", *q)


def coping(points, u, out=1):
    """A stone edge along the top of an east or west gable."""
    for (v0, z0), (v1, z1) in zip(points, points[1:]):
        S.beam("stone", (u, v0, z0 + 0.12), (u, v1, z1 + 0.12), 0.26, 0.13)


# The nave and the chancel under one roof, with a row of small windows above the aisles.
W, E, S0, N0, EAVES, TOP = 4.0, 41.8, -3.25, 6.35, 11.35, 18.0
M = (S0 + N0) / 2
clear = [2.0 + 2.62 * k for k in range(14)]
S.wall((W, S0), (E, S0), FOOT, EAVES, [lancet(x, 9.1, 1.0, 0.55) for x in clear], kind="ashlar", strings=[(8.3, 0.08, 0.14)])
S.wall((E, N0), (W, N0), FOOT, EAVES, [lancet(E - W - x, 9.1, 1.0, 0.55) for x in clear], kind="ashlar", strings=[(8.3, 0.08, 0.14)])
S.wall((E, S0), (E, N0), FOOT, EAVES, [arch(M - S0, 2.7, 5.2, 6.1, 7), dict(at=M - S0, sill=14.6, wide=0.9, spring=0.2, arch="round", stone="stone", hood=False)], kind="ashlar", gable=TOP + 0.15)
coping([(S0, EAVES + 0.2), (M, TOP + 0.3), (N0, EAVES + 0.2)], E - 0.05)
S.ridge((W - 0.2, M), (E - 0.2, M), (N0 - S0) / 2 + 0.35, EAVES - 0.42, TOP, kind="slate", rolls=0)
S.beam("stone", (W, M, TOP + 0.08), (E - 0.3, M, TOP + 0.08), 0.14, 0.1)
S.block("stone", E - 0.2, M - 0.09, E + 0.06, M + 0.09, TOP + 0.3, TOP + 1.3), S.block("stone", E - 0.16, M - 0.36, E + 0.02, M + 0.36, TOP + 0.8, TOP + 0.98)
for v, o in ((S0, -1), (N0, 1)):
    # The buttresses beside the great east window, with a pinnacle on each.
    S.buttress((E, v), (1, 0), [(1.5, 4.0), (1.1, 8.0), (0.7, 11.6)], 1.15)
    S.block("ashlar", E, v - 0.57, E + 1.5, v + 0.57, FOOT, 0.02)
    eight = lambda r: [(E - 0.15 + r * math.cos(math.pi / 8 + k * math.pi / 4), v + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    S.prism("ashlar", eight(0.62), 8.0, 13.6), S.prism("stone", eight(0.74), 13.6, 13.8, bottom=True), S.prism("ashlar", eight(0.5), 13.8, 15.2), S.prism("stone", eight(0.62), 15.2, 15.35, bottom=True)
    S.cone("stone", eight(0.52), 15.35, (E - 0.15, v, 18.2))
    S.turned([(0.05, 17.8), (0.17, 17.95), (0.05, 18.15), (0.0, 18.5)], "stone", 8, (E - 0.15, v))

# The south aisle: a sloping roof against the nave, and five gables with a large window in each.
WALL = -11.9
gables = [(7.6, 12.0, 7.7, 2), (12.0, 16.4, 7.8, 2), (16.4, 20.8, 7.8, 2), (20.8, 25.8, 9.1, 4), (25.8, 29.6, 7.3, 2)]
for u0, u1, top, lights in gables:
    m, low = (u0 + u1) / 2, 4.75
    wide = 2.9 if lights == 4 else 1.7
    S.wall((u0, WALL), (u1, WALL), FOOT, low, [arch(m - u0, 1.75, wide, 2.6 if lights == 4 else 2.7, lights)], kind="ashlar", gable=top + 0.05, strings=[(1.3, 0.1, 0.16)])
    for u in (u0, u1):
        S.beam("stone", (u, WALL + 0.05, low + 0.12), (m, WALL + 0.05, top + 0.25), 0.2, 0.11)
    S.block("stone", m - 0.14, WALL - 0.1, m + 0.14, WALL + 0.2, top + 0.2, top + 0.75)
    back = -4.7
    roof([((u0, WALL + 0.15, low), (m, WALL + 0.15, top), (m, back, top), (u0, back, low))[::-1], ((u1, WALL + 0.15, low), (m, WALL + 0.15, top), (m, back, top), (u1, back, low))])
    S.beam("metal", (u0, WALL - 0.12, FOOT), (u0, WALL - 0.12, low), 0.07, 0.07)
roof([((W, S0, 7.9), (W, -9.0, 5.1), (E - 0.4, -9.0, 5.1), (E - 0.4, S0, 7.9))])
S.wall((W, WALL + 1.2), (7.6, WALL + 1.2), FOOT, 4.7, [], kind="ashlar"), S.wall((7.6, WALL + 1.2), (7.6, WALL), FOOT, 4.7, [], kind="ashlar")
S.prism("slate", [(W, WALL + 1.2), (7.6, WALL + 1.2), (7.6, -8.6), (W, -8.6)], 4.6, 4.72)
# Its east end: a lower chapel with a roof the other way, and the big window beside the chancel.
house([(29.6, -12.0), (35.8, -12.0), (35.8, -6.9), (29.6, -6.9)], 4.9, 7.1, "ashlar", {0: ([arch(1.7, 1.8, 1.2, 1.5, 2), arch(4.4, 1.8, 1.2, 1.5, 2)], ()), 1: ([arch(2.55, 1.9, 1.7, 1.8, 2)], ())}, edge="", over=0.25, roof="slate", skip=(2, 3))
S.wall((35.8, -7.6), (E - 0.4, -7.6), FOOT, 5.6, [arch(1.6, 2.0, 1.2, 1.9, 2), arch(4.1, 2.0, 1.2, 1.9, 2)], kind="ashlar")
S.wall((E - 0.4, -7.6), (E - 0.4, S0), FOOT, 5.6, [arch(2.1, 1.9, 2.3, 1.9, 4)], kind="ashlar", gable=[(4.35, 5.6), (4.35, 7.9), (0, 5.75)])
S.beam("stone", (E - 0.4, -7.7, 5.75), (E - 0.4, S0, 8.05), 0.22, 0.12)
S.buttress((E - 0.9, -7.6), (0, -1), [(0.9, 2.4), (0.45, 4.3)], 0.8), S.buttress((E - 0.4, -7.2), (1, 0), [(0.9, 2.4), (0.45, 4.3)], 0.8)

# The north aisle, the wide chapel along it with its roof of stone slabs, the porch door, and the vestry with a flat front.
roof([((E - 0.6, N0, 8.0), (E - 0.6, 11.1, 5.7), (W, 11.1, 5.7), (W, N0, 8.0))])
S.wall((11.6, 10.95), (W - 0.4, 10.95), FOOT, 5.75, [lancet(2.6, 1.9, 2.0, 0.8), lancet(5.6, 1.9, 2.0, 0.8)], kind="ashlar"), S.wall((W - 0.4, 10.95), (W - 0.4, N0), FOOT, 5.7, [], kind="ashlar", gable=[(4.6, 5.7), (4.6, 7.95), (0, 5.7)])
house([(11.6, 10.2), (26.8, 10.2), (26.8, 17.2), (11.6, 17.2)], 5.3, 10.2, "ashlar",
      {2: ([arch(12.6, 0.0, 1.7, 1.7, door=True), arch(10.3, 2.0, 0.85, 2.0), arch(8.4, 2.0, 0.85, 2.0), arch(5.4, 1.9, 1.8, 1.7, 2), arch(2.6, 2.6, 0.8, 0.9), arch(1.7, 2.6, 0.8, 0.9)], ()), 1: ([arch(3.5, 2.6, 2.0, 2.2, 3)], ()), 3: ([arch(3.5, 2.6, 2.0, 2.2, 3)], ())}, edge="", over=0.3, roof="slate", skip=(0,))
S.wall((35.2, 10.95), (26.8, 10.95), FOOT, 5.75, [lancet(3, 1.9, 1.8, 0.8), lancet(6, 1.9, 1.8, 0.8)], kind="ashlar")
VU0, VU1, VV0, VV1 = 35.2, 41.8, 7.2, 16.3
ring = [(VU0, VV0), (VU1, VV0), (VU1, VV1), (VU0, VV1)]
for i in range(1, 4):
    a, b = ring[i], ring[(i + 1) % 4]
    long = math.dist(a, b)
    S.wall(a, b, FOOT, 6.5, [lancet(long * 0.35, 3.9, 0.8, 0.55), dict(at=long * 0.35, sill=1.6, wide=0.6, spring=1.0, arch="flat", stone="stone", hood=False), lancet(long * 0.7, 3.9, 0.8, 0.55)], kind="grey stone", strings=[(5.6, 0.12, 0.16), (3.2, 0.06, 0.12)])
    Side(a, b).slab("grey stone", -0.12, long + 0.12, 6.4, 6.62, 0.12, -0.3)
S.cone("slate", [(VU0 + 0.3, VV0 + 0.3), (VU1 - 0.3, VV0 + 0.3), (VU1 - 0.3, VV1 - 0.3), (VU0 + 0.3, VV1 - 0.3)], 6.2, ((VU0 + VU1) / 2, 12.3, 8.1))
S.turned([(0.3, 7.9), (0.22, 8.1), (0.3, 8.3), (0.18, 8.5), (0.06, 8.7), (0.0, 8.95)], "lead", 10, ((VU0 + VU1) / 2, 12.3))
for at, out in (((VU0 + 0.5, VV1), (0, 1)), ((VU1 - 0.5, VV1), (0, 1)), ((VU1, VV1 - 0.5), (1, 0)), ((38.6, VV1), (0, 1))):
    S.buttress(at, out, [(1.0, 2.6), (0.5, 4.8)], 0.8, "grey stone")

# The tower: louvred windows, a clock on the north side, and heavy buttresses at the corners.
H, WALLS = 4.4, 17.0
corner = [(-H, -H), (H, -H), (H, H), (-H, H)]
bell = arch(H, 11.9, 1.7, 2.3, 2, sash=10)
extra = {0: [lancet(H, 7.4, 1.4, 0.7)], 1: [], 2: [], 3: [arch(H, -0.4, 2.0, 2.2, door=True), arch(H, 5.0, 2.4, 2.4, 3)]}
for i in range(4):
    a, b = corner[i], corner[(i + 1) % 4]
    S.wall(a, b, FOOT, WALLS, [bell] + extra[i], kind="ashlar", strings=[(10.9, 0.16, 0.24)])
    w = Side(a, b)
    for x in (0.0, w.long):
        s = 1 if x == 0 else -1
        for k in range(11):
            z = 11.3 + k * 0.52
            long = 0.75 if k % 2 else 0.5
            w.slab("stone", min(x, x + s * long), max(x, x + s * long), z, z + 0.4, 0.03)
    if i == 2:
        w.disk("metal", H, 8.6, 0.9, 0.1), w.disk("gold", H, 8.6, 0.93, 0.12, 0.85), w.disk("gold", H, 8.6, 0.54, 0.115, 0.5)
        for h in range(12):
            t = math.pi * h / 6
            p = lambda r, o: (H + r * math.sin(t) + o * math.cos(t), 8.6 + r * math.cos(t) - o * math.sin(t))
            w.wedge("gold", [p(0.58, 0.045), p(0.58, -0.045), p(0.82, -0.045), p(0.82, 0.045)], 0.125, 0.1)
        for t, r in ((math.radians(330), 0.45), (math.radians(300), 0.72)):
            p = lambda q, k: (H + q * math.sin(t) + k * math.cos(t), 8.6 + q * math.cos(t) - k * math.sin(t))
            w.wedge("gold", [p(-0.12, 0.05), p(-0.12, -0.05), p(r, -0.02), p(r, 0.02)], 0.14, 0.1)
for u, v in corner:
    su, sv = math.copysign(1, u), math.copysign(1, v)
    for at, out in (((u - su * 0.75, v), (0, sv)), ((u, v - sv * 0.75), (su, 0))):
        if out == (1, 0):
            continue
        S.buttress(at, out, [(1.1, 5.2), (0.75, 10.6)], 1.45)
        d, x = 1.1, 0.725
        S.block("ashlar", at[0] - (x if out[1] else 0) + min(0, out[0] * d), at[1] - (x if out[0] else 0) + min(0, out[1] * d), at[0] + (x if out[1] else 0) + max(0, out[0] * d), at[1] + (x if out[0] else 0) + max(0, out[1] * d), FOOT, 0.02)
S.block("stone", 3.0, 5.0, 4.2, 6.5, FOOT, 13.0), S.cone("stone", [(3.0, 5.0), (4.2, 5.0), (4.2, 6.5), (3.0, 6.5)], 13.0, (3.6, 5.2, 14.4))

# The spire: eight shingled sides that turn a little on the way up, and a half pyramid on each corner.
LOW, TIP, R = WALLS - 0.25, 44.0, H + 0.45
STEPS = 14
turn = lambda t: math.radians(7) * t ** 1.2
r = lambda z: R * (TIP - z) / (TIP - LOW)
at = lambda z, k: tuple(f(math.pi / 8 + k * math.pi / 4 + turn((z - LOW) / (TIP - LOW))) * r(z) / math.cos(math.pi / 8) for f in (math.cos, math.sin)) + (z,)
levels = [LOW + (TIP - LOW) * i / STEPS for i in range(STEPS)] + [TIP - 0.4]
for z0, z1 in zip(levels, levels[1:]):
    for k in range(8):
        S.quad("shingle tile", at(z0, k), at(z0, k + 1), at(z1, k + 1), at(z1, k))
for k in range(0, 8, 2):
    t = math.pi / 4 + k * math.pi / 4
    c = (math.copysign(R, math.cos(t)), math.copysign(R, math.sin(t)), LOW)
    z = LOW + 8.2
    a, b = at(z, k), at(z, k + 1)
    tip = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z)
    S.tri("shingle tile", at(LOW, k), c, tip), S.tri("shingle tile", c, at(LOW, k + 1), tip)
S.prism("wood", [(-R, -R), (R, -R), (R, R), (-R, R)], LOW - 0.12, LOW + 0.02, bottom=True)
S.turned([(0.18, TIP - 0.6), (0.24, TIP - 0.2), (0.1, TIP), (0.0, TIP + 0.1)], "lead", 10)
S.beam("metal", (0, 0, TIP), (0, 0, TIP + 1.7), 0.04, 0.04), S.beam("metal", (-0.5, 0, TIP + 1.35), (0.55, 0, TIP + 1.35), 0.03, 0.12)

# The modern hall in the churchyard: pale walls on a stone foot, a strip of glass under a wide metal roof, and a tall window in the corner.
HU0, HU1, HV0, HV1 = -2.4, 6.0, -19.6, -8.6
if os.environ.get("SIMPLE"):  # For OpenCities, which draws a building of a living architect as plain blocks.
    S.block("render", HU0, HV0, HU1, HV1, FOOT, 5.4)
    S.ridge(((HU0 + HU1) / 2, HV0), ((HU0 + HU1) / 2, HV1), (HU1 - HU0) / 2, 5.4, 7.2, kind="lead", hip=(4.2, 4.2))
else:
    ring = [(HU0, HV0), (HU1, HV0), (HU1, HV1), (HU0, HV1)]
    for i in range(4):
        a, b = ring[i], ring[(i + 1) % 4]
        long = math.dist(a, b)
        S.wall(a, b, FOOT, 0.9, [], kind="ashlar")
        S.wall(a, b, 0.9, 5.3, [dict(at=long / 2, sill=0.95, wide=0.8, spring=4.2, arch="flat", lights=1, sash=6, stone="metal", hood=False)] + [dict(at=x, sill=1.4, wide=0.8, spring=0.95, arch="flat", stone="metal", hood=False) for x in (long * 0.18, long * 0.82)], kind="render", deep=0.12)
        w = Side(a, b)
        w.slab("glass", 0.15, long - 0.15, 4.65, 5.25, 0.03)
        for k in range(9):
            x = 0.15 + (long - 0.3) * k / 8
            w.slab("metal", x - 0.04, x + 0.04, 4.62, 5.28, 0.07)
    e = 0.95
    S.prism("lead", [(HU0 - e, HV0 - e), (HU1 + e, HV0 - e), (HU1 + e, HV1 + e), (HU0 - e, HV1 + e)], 5.3, 5.48, bottom=True)
    S.ridge(((HU0 + HU1) / 2, HV0 - e), ((HU0 + HU1) / 2, HV1 + e), (HU1 - HU0) / 2 + e, 5.48, 7.2, kind="lead", rolls=0.6, hip=(4.6, 4.6))
    S.block("ashlar", -2.0, HV1, 6.4, -4.3, FOOT, 5.4), S.block("lead", -2.2, HV1, 6.6, -4.3, 5.4, 5.55)
S.write(sys.argv[1], TURN, COLORS)
