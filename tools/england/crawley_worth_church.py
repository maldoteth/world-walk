"""St Nicholas' Church in Worth, Crawley, built before the Norman Conquest: walls of golden rubble with thin upright strips of stone, a round east end under a tiled cone, two transepts of different heights, a timber porch, and a tower with a shingled spire beside the chancel.
The plan and every roof are measured in the national laser scan. The windows, the strips and the spire's shape follow openly licensed photographs on Wikimedia Commons.

u runs along the nave toward the altar, v runs across it to the north. Heights are above the churchyard at the porch.
"""
import math, sys
from gothic import Stone
from homes import kit
from side import sides

TURN = -18.4
S = Stone()
Side = sides(S)
FOOT = -2.4
house = kit(S, FOOT)[3]
COLORS = {"ashlar": "#a98c60", "stone": "#c9ba97", "slate": "#5d4c3f", "slate dark": "#544c41", "shingle tile": "#55524b", "glass": "#2b3138", "wood": "#4a3527", "timber": "#4a3a2c", "render": "#cfc3a4", "metal": "#2a2c2f", "gold": "#c9a04a", "lead": "#8c97a0", "paint": "#c9c1ac"}
arch = lambda at, sill, wide, spring, lights=1, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, stone="stone", bar=0.1, **k)
slit = lambda at, sill, tall, wide=0.46: dict(at=at, sill=sill, wide=wide, spring=tall, arch="round", stone="stone", hood=False)
STRING = 4.0


def strips(w, spots, low=FOOT, high=STRING, wide=0.34):
    """The upright strips of long and short stones that Saxon masons laid against a wall."""
    for x in spots:
        z, k = low, 0
        while z < high - 0.05:
            top = min(high, z + (0.95 if k % 2 == 0 else 0.3))
            half = wide / 2 + (0.0 if k % 2 == 0 else 0.07)
            w.slab("stone", x - half, x + half, z, top, 0.1)
            z, k = top, k + 1


def quoins(w, low, high):
    for x, s in ((0.0, 1), (w.long, -1)):
        k, z = 0, low
        while z < high - 0.2:
            long = 0.62 if k % 2 else 0.36
            w.slab("stone", min(x, x + s * long), max(x, x + s * long), z, min(z + 0.36, high), 0.03)
            z, k = z + 0.4, k + 1


def coping(a, b, thick=0.24):
    S.beam("stone", a, b, thick, 0.13)


# The nave: a steep tiled roof between two gables with stone edges.
W, E, S0, N0, EAVES, TOP = -14.4, 5.0, -7.55, 3.25, 7.75, 15.3
M = (S0 + N0) / 2
HALF = (N0 - S0) / 2
south = [slit(4.6, 5.3, 0.85, 0.52), slit(5.4, 5.3, 0.85, 0.52), arch(10.1, 2.1, 1.75, 2.6, 3)]
north = [slit(E - W - x, 5.3, 0.85, 0.52) for x in (4.1, 4.9, 7.9, 8.7)]
S.wall((W, S0), (E, S0), FOOT, EAVES, south, kind="ashlar")
S.wall((E, N0), (W, N0), FOOT, EAVES, north, kind="ashlar")
ends = [(HALF * 2, EAVES), (HALF, TOP), (0, EAVES)]
S.wall((W, N0), (W, S0), FOOT, EAVES, [arch(HALF, -0.5, 1.5, 1.75, door=True), arch(HALF, 5.2, 2.1, 2.5, 3), dict(at=HALF, sill=10.7, wide=0.95, spring=0.45, arch="round", stone="stone", hood=False)], kind="ashlar", gable=ends)
S.wall((E, S0), (E, N0), FOOT, EAVES, [], kind="ashlar", gable=ends)
S.ridge((W + 0.15, M), (E - 0.1, M), HALF + 0.35, EAVES - 0.45, TOP + 0.08, kind="slate", rolls=0)
S.beam("stone", (W, M, TOP + 0.16), (E, M, TOP + 0.16), 0.13, 0.09)
for u in (W + 0.05, E - 0.05):
    for v in (S0 - 0.15, N0 + 0.15):
        coping((u, v, EAVES + 0.05), (u, M, TOP + 0.38), 0.3)
        S.block("stone", u - 0.3, v - 0.25, u + 0.3, v + 0.25, EAVES - 0.75, EAVES + 0.2)
    S.block("stone", u - 0.16, M - 0.16, u + 0.16, M + 0.16, TOP + 0.3, TOP + 0.85)
    S.block("stone", u - 0.07, M - 0.08, u + 0.07, M + 0.08, TOP + 0.85, TOP + 1.6), S.block("stone", u - 0.06, M - 0.32, u + 0.06, M + 0.32, TOP + 1.15, TOP + 1.32)
w = Side((W, S0), (E, S0))
strips(w, [0.18, 3.1, 6.6]), quoins(w, STRING, EAVES), w.slab("stone", 0, 8.6, STRING, STRING + 0.2, 0.14)
w = Side((E, N0), (W, N0))
strips(w, [w.long - 0.18, w.long - 3.1, w.long - 6.4, w.long - 9.6]), quoins(w, STRING, EAVES), w.slab("stone", 8.3, w.long, STRING, STRING + 0.2, 0.14)
w = Side((W, N0), (W, S0))
strips(w, [0.18, 2.2, w.long - 2.2, w.long - 0.18]), quoins(w, STRING, EAVES)
w.slab("stone", 0, HALF - 1.5, STRING, STRING + 0.2, 0.14), w.slab("stone", HALF + 1.5, w.long, STRING, STRING + 0.2, 0.14)
for u, v0, v1 in ((-9.4, S0 - 0.02, S0 + 0.3), (-9.9, N0 - 0.3, N0 + 0.02), (-6.1, N0 - 0.3, N0 + 0.02)):
    # The bulging stone post between each pair of Saxon windows.
    S.turned([(0.17, 5.25), (0.17, 5.37), (0.1, 5.42), (0.17, 5.85), (0.1, 6.28), (0.17, 6.33), (0.24, 6.46), (0.24, 6.62)], "stone", 10, (u, S0 - 0.04 if v0 < 0 else N0 + 0.04))

# The chancel and its round end.
R, CU, CE, CT = 4.2, 12.1, 7.35, 12.95
S.wall((E, M - R), (CU, M - R), FOOT, CE, [slit(1.9, 5.0, 1.55), slit(1.62, 1.35, 1.35, 0.5), slit(2.2, 1.35, 1.35, 0.5)], kind="ashlar")
S.wall((CU, M + R), (E, M + R), FOOT, CE, [], kind="ashlar")
S.ridge((E - 0.1, M), (CU, M), R + 0.38, CE - 0.3, CT, kind="slate dark", rolls=0)
S.beam("stone", (E, M, CT + 0.05), (CU, M, CT + 0.05), 0.12, 0.08)
N = 14
p = lambda k, r: (CU + r * math.cos(math.pi * (k / N - 0.5)), M + r * math.sin(math.pi * (k / N - 0.5)))
for k in range(N):
    a, b = p(k, R), p(k + 1, R)
    S.wall(a, b, FOOT, CE, [slit(math.dist(a, b) / 2, 5.0, 1.55)] if k in (1, 4, 7, 10) else [], kind="ashlar", deep=0.3)
    Side(a, b).slab("stone", -0.02, math.dist(a, b) + 0.02, STRING, STRING + 0.2, 0.14)
    if k % 2 == 0:
        strips(Side(a, b), [0.0])
    c, d = p(k, R + 0.38), p(k + 1, R + 0.38)
    for q in range(4):
        # A tiled cone, a little hollow toward its foot.
        f = lambda s, k: (CU + (p(k, R + 0.38)[0] - CU) * (1 - s), M + (p(k, R + 0.38)[1] - M) * (1 - s), CE - 0.3 + (CT - CE + 0.3) * (s - 0.045 * math.sin(math.pi * s)))
        S.quad("slate dark", f(q / 4, k), f(q / 4, k + 1), f((q + 1) / 4, k + 1), f((q + 1) / 4, k)) if q < 3 else S.tri("slate dark", f(q / 4, k), f(q / 4, k + 1), (CU, M, CT))
    S.quad("metal", (*c, CE - 0.42), (*d, CE - 0.42), (*d, CE - 0.28), (*c, CE - 0.28)), S.quad("ashlar", (*a, CE - 0.3), (*c, CE - 0.42), (*d, CE - 0.42), (*b, CE - 0.3))
w = Side((E, M - R), (CU, M - R))
w.slab("stone", 0, w.long, STRING, STRING + 0.2, 0.14), strips(w, [0.6, 3.3, 5.4])
S.beam("metal", (CU + 0.3, M - R - 0.16, FOOT), (CU + 0.3, M - R - 0.16, CE - 0.4), 0.06, 0.06), S.block("metal", CU + 0.12, M - R - 0.32, CU + 0.48, M - R, CE - 0.75, CE - 0.4)
S.turned([(0.24, CT - 0.15), (0.2, CT + 0.15), (0.12, CT + 0.25), (0.25, CT + 0.5), (0.25, CT + 0.62), (0.1, CT + 0.85), (0.0, CT + 0.95)], "stone", 10, (CU, M))
S.beam("metal", (CU, M, CT + 0.8), (CU, M, CT + 1.75), 0.03, 0.03), S.beam("metal", (CU, M - 0.28, CT + 1.4), (CU, M + 0.28, CT + 1.4), 0.03, 0.06)

# The transepts: the south one with the large window, and the lower one to the north.
for ring, eaves, top, side, windows in (
        ([(-1.95, S0 + 0.1), (-1.95, -13.2), (4.45, -13.2), (4.45, S0 + 0.1)], 4.35, 8.0, {1: ([arch(3.2, 1.2, 2.15, 2.3, 3)], ())}, 0),
        ([(3.75, N0 - 0.1), (3.75, 10.45), (-3.05, 10.45), (-3.05, N0 - 0.1)], 4.2, 8.55, {1: ([arch(3.4, 1.5, 1.3, 2.0, 2)], ()), 2: ([slit(3.5, 1.6, 1.5)], ())}, 0)):
    house(ring, eaves, top, "ashlar", side, edge="", roof="slate", over=0.28, skip=(3,))
    (u0, v0), (u1, v1) = ring[1], ring[2]
    m = (u0 + u1) / 2
    out = math.copysign(0.02, v0)
    for u in (u0, u1):
        t = math.copysign(0.2, u - m)
        coping((u + t, v0 + out, eaves + 0.02), (m, v0 + out, top + 0.42), 0.32), S.block("stone", u - 0.02 if t > 0 else u - 0.3, v0 - 0.3, u + 0.3 if t > 0 else u + 0.02, v0 + 0.3, eaves - 0.55, eaves + 0.12)
    S.block("stone", m - 0.15, v0 - 0.3, m + 0.15, v0 + 0.3, top + 0.35, top + 0.8)
    g = Side(ring[1], ring[2])
    quoins(g, FOOT, eaves)
w = Side((-3.05, 10.45), (-3.05, N0))
strips(w, [0.2, 2.4, 5.4]), w.slab("stone", 0, w.long, 3.3, 3.48, 0.12)
w = Side((-1.95, S0), (-1.95, -13.2))
strips(w, [2.0], high=4.0)

# The porch of oak and plaster on low stone walls.
P0, P1, PV = -8.15, -4.85, -10.5
house([(P0, S0 + 0.1), (P0, PV), (P1, PV), (P1, S0 + 0.1)], 2.0, 3.6, "render", {1: ([arch(1.65, -0.3, 1.45, 1.35, door=True)], ())}, edge="", roof="slate", over=0.32, skip=(3,))
S.block("stone", P0 - 0.12, PV - 0.12, P0 + 0.5, S0, FOOT, 0.75), S.block("stone", P1 - 0.5, PV - 0.12, P1 + 0.12, S0, FOOT, 0.75)
m = (P0 + P1) / 2
y = PV - 0.08
for a, b in (((P0 + 0.12, 0.75), (P0 + 0.12, 2.0)), ((P1 - 0.12, 0.75), (P1 - 0.12, 2.0)), ((P0, 2.05), (P1, 2.05)), ((m - 0.86, -0.3), (m - 0.86, 2.0)), ((m + 0.86, -0.3), (m + 0.86, 2.0)), ((m, 2.05), (m, 3.4)), ((m - 0.75, 2.05), (m - 0.4, 3.1)), ((m + 0.75, 2.05), (m + 0.4, 3.1)), ((P0 + 0.6, 2.6), (P1 - 0.6, 2.6))):
    S.beam("timber", (a[0], y, a[1]), (b[0], y, b[1]), 0.09, 0.08)
for s in (-1, 1):
    # The carved boards along the edges of its roof.
    S.beam("timber", (m + s * (P1 - m + 0.35), PV - 0.34, 1.72), (m, PV - 0.34, 3.68), 0.05, 0.15)

# The tower beside the chancel: two louvred windows on every side under a tall spire.
TU, TV, H, WALLS = 7.45, 4.5, 2.72, 16.1
corner = [(TU - H, TV - H), (TU + H, TV - H), (TU + H, TV + H), (TU - H, TV + H)]
bell = [arch(H - 0.62, 12.6, 0.78, 1.5, sash=10), arch(H + 0.62, 12.6, 0.78, 1.5, sash=10)]
extra = {0: [], 1: [slit(H, 11.1, 0.7, 0.3), slit(H, 6.2, 1.5, 0.42)], 2: [slit(H, 11.1, 0.7, 0.3), slit(H, 6.2, 1.5, 0.42)], 3: [slit(H, 11.1, 0.7, 0.3)]}
for i in range(4):
    a, b = corner[i], corner[(i + 1) % 4]
    S.wall(a, b, FOOT, WALLS, bell + extra[i], kind="ashlar", strings=[(4.6, 0.1, 0.18), (12.2, 0.12, 0.22)])
    w = Side(a, b)
    quoins(w, FOOT, 4.5), quoins(w, 4.8, 12.1), quoins(w, 12.45, WALLS - 0.3)
    w.corbels(0.1, w.long - 0.1, WALLS - 0.02, 0.2, 0.55)
    w.slab("stone", -0.2, w.long + 0.2, WALLS - 0.04, WALLS + 0.1, 0.24, -0.4)
    if i == 1:
        w.slab("ashlar", 1.7, 3.6, FOOT, 1.2, 0.9), w.wedge("slate", [(1.55, 1.2), (3.75, 1.2), (3.75, 1.35), (1.55, 1.35)], 1.0), w.slab("wood", 2.2, 3.1, FOOT, 0.7, 0.93)

# The spire starts as a square roof and turns into eight sides on the way up.
LOW, BREAK, TIP = WALLS + 0.05, WALLS + 3.0, 25.7
B = H + 0.4
r = lambda z: B * (TIP - z) / (TIP - LOW) * (0.93 if z > LOW + 0.1 else 1)
at = lambda z, k: tuple(c + f(math.pi / 8 + k * math.pi / 4) * r(z) / math.cos(math.pi / 8) for c, f in ((TU, math.cos), (TV, math.sin))) + (z,)
levels = [LOW, BREAK] + [BREAK + (TIP - 0.35 - BREAK) * i / 6 for i in range(1, 7)]
for z0, z1 in zip(levels, levels[1:]):
    for k in range(8):
        S.quad("shingle tile", at(z0, k), at(z0, k + 1), at(z1, k + 1), at(z1, k))
for k in range(0, 8, 2):
    t = math.pi / 4 + k * math.pi / 4
    c = (TU + math.copysign(B, math.cos(t)), TV + math.copysign(B, math.sin(t)), LOW)
    a, b = at(BREAK + 1.6, k), at(BREAK + 1.6, k + 1)
    tip = tuple((x + y) / 2 for x, y in zip(a, b))
    S.tri("shingle tile", at(LOW, k), c, tip), S.tri("shingle tile", c, at(LOW, k + 1), tip)
S.prism("timber", [(TU - B, TV - B), (TU + B, TV - B), (TU + B, TV + B), (TU - B, TV + B)], LOW - 0.1, LOW + 0.02, bottom=True)
S.turned([(0.16, TIP - 0.55), (0.2, TIP - 0.2), (0.09, TIP), (0.0, TIP + 0.1)], "lead", 10, (TU, TV))
S.beam("metal", (TU, TV, TIP), (TU, TV, TIP + 1.6), 0.035, 0.035), S.beam("metal", (TU - 0.42, TV, TIP + 0.85), (TU + 0.42, TV, TIP + 0.85), 0.03, 0.06), S.beam("gold", (TU - 0.3, TV, TIP + 1.5), (TU + 0.35, TV, TIP + 1.5), 0.02, 0.14)
S.write(sys.argv[1], TURN, COLORS)
