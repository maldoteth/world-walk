"""Palace House, Beaulieu: the great gatehouse of the abbey with its two gables, and the house that Arthur Blomfield built around it in the 1870s, with the round tower, the stair tower and the walled garden with its two turrets inside the moat. Plan, roofs and chimneys come from the Environment Agency's survey, and windows and stone from open photos on Wikimedia Commons and the entry in the National Heritage List.

u runs along the south side, 19 degrees north of east, and v to its left, away from the garden. Heights are above the garden.
"""
import math, sys
from gothic import Stone
from homes import dressed, kit

S = Stone()
RUBBLE, ROOF, FOOT = "masonry sandstone", "slate horsham", -1.6
COLORS = {RUBBLE: "#9d9179", "ashlar": "#b1a78c", ROOF: "#74736a", "brick patch": "#9d9179", "lead": "#8e9296", "glass": "#2a3138", "wood": "#4d3d30", "timber": "#2f2925", "roof tile": "#74736a", "plaster": "#d9d2c0", "metal": "#3c4043"}
sash, casement, front, house, dormer, stack = kit(S, FOOT)
stone, coping, wing = dressed(S, FOOT, RUBBLE, ROOF)


def pointed(at, sill, wide=1.5, tall=2.0, lights=2):
    """One of the abbey's own windows."""
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="point", lights=lights, sash=1, stone="ashlar", bar=0.13, mended=True)


def battlements(ring, low, high, thick=0.42, open_sides=()):
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        if i not in open_sides:
            S.parapet(a, b, low, high, thick, 1.5, kind="ashlar")


def box(u0, v0, u1, v1, top, sides={}, crown=0.8):
    """A part with a flat lead roof behind battlements."""
    ring = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for i in range(4):
        front(ring[i], ring[(i + 1) % 4], FOOT, top, sides.get(i, []), RUBBLE, "ashlar")
    S.block("ashlar", u0 - 0.1, v0 - 0.1, u1 + 0.1, v1 + 0.1, top - 0.25, top, cap="lead")
    battlements(ring, top, top + crown)


def chimney(u, v, low, top, count=1, along="u"):
    """Square stone shafts with molded heads."""
    for i in range(count):
        s = (i - (count - 1) / 2) * 1.0
        x, y = (u + s, v) if along == "u" else (u, v + s)
        at = lambda r, z0, z1: S.block("ashlar", x - r, y - r, x + r, y + r, z0, z1)
        at(0.42, low, top - 0.5)
        at(0.5, low, low + 0.5) if low > 0 else None
        at(0.52, top - 0.5, top - 0.3)
        at(0.64, top - 0.3, top)


def round_tower(u, v, r, top, tip, windows, sides=14, low=FOOT, spin=0.0, over=0.28, kind=RUBBLE):
    """A round tower with a tall stone roof. `windows` maps a side to what is in it."""
    p = [(u + r * math.cos(spin + 2 * math.pi * i / sides), v + r * math.sin(spin + 2 * math.pi * i / sides)) for i in range(sides)]
    for i in range(sides):
        front(p[i], p[(i + 1) % sides], low, top, windows.get(i, []), kind, "ashlar" if windows.get(i) else None, rim=0.2)
    S.turned([(r + 0.02, top - 0.5), (r + over, top - 0.12), (r + over, top)], "ashlar", 28, (u, v))
    S.turned([(r + over + 0.1, top), (r * 0.52, top + (tip - top) * 0.52), (0.0, tip)], ROOF, 28, (u, v))
    S.turned([(0.09, tip - 0.2), (0.16, tip + 0.1), (0.05, tip + 0.25), (0.03, tip + 1.0), (0.0, tip + 1.0)], "lead", 8, (u, v))


def gatehouse():
    u0, um, u1, v0, v1 = -12.9, -5.3, 2.4, -18.2, -3.0
    # Two roofs side by side, with the old chapel windows below them.
    wing([(um, v0), (um, v1), (u0, v1), (u0, v0)], 12.4, 15.9, {3: [stone(3.8, 12.7, 1.7, 1.35, 3), pointed(4.9, 6.4), stone(1.6, 0.4, 1.3, 1.9, 2, 2)], 2: [pointed(9.6, 6.6, 2.0, 2.3, 3), pointed(13.4, 0.9, 1.2, 1.6)], 1: [stone(3.8, 12.7, 1.6, 1.3, 3)]}, over=0.05)
    wing([(u1, v0), (u1, v1), (um, v1), (um, v0)], 12.4, 15.8, {3: [stone(3.85, 12.7, 1.7, 1.35, 3), pointed(2.8, 6.4), stone(6.2, 0.4, 1.3, 1.9, 2, 2)], 0: [pointed(3.4, 6.6), pointed(3.4, 0.8, 1.3, 1.7)]}, gables=(3,), over=0.05)
    # The corbels that carry the gables, and the canopied niche.
    for k in range(26):
        x = u0 + 0.3 + k * 0.585
        S.block("ashlar", x, v0 - 0.22, x + 0.28, v0, 11.75, 12.1)
    S.block("ashlar", u0 - 0.15, v0 - 0.24, u1 + 0.15, v0 + 0.1, 12.1, 12.35)
    for k in range(25):
        y = v0 + 0.3 + k * 0.585
        S.block("ashlar", u0 - 0.22, y, u0, y + 0.28, 11.75, 12.1)
    S.block("ashlar", u0 - 0.24, v0 - 0.15, u0 + 0.1, v1, 12.1, 12.35)
    S.block("ashlar", um - 0.5, v0 - 0.12, um + 0.5, v0, 6.2, 9.4)
    S.pinnacle(um, v0 - 0.12, 9.0, 11.4, 0.3)
    S.block(RUBBLE, um - 0.28, v0 - 0.3, um + 0.28, v0 - 0.1, 6.5, 8.2)
    # The old archway, closed by a window bay under a stone roof, between two tall buttresses.
    a, b, c, d = um - 1.9, um + 1.9, v0 - 1.1, v0
    front((a, c), (b, c), FOOT, 4.1, [stone(1.9, 0.7, 3.1, 2.9, 5, 2)], "ashlar", None)
    for p, q in (((b, c), (b, d)), ((a, d), (a, c))):
        front(p, q, FOOT, 4.1, [stone(0.55, 0.7, 0.65, 2.9, 1, 2)], "ashlar", None)
    for p, q, r, s in (((a - 0.15, c - 0.15), (b + 0.15, c - 0.15), (b - 0.9, d), (a + 0.9, d)),):
        S.quad(ROOF, (*p, 4.1), (*q, 4.1), (*r, 5.4), (*s, 5.4))
        S.tri(ROOF, (*q, 4.1), (b + 0.15, d, 4.1), (*r, 5.4))
        S.tri(ROOF, (a - 0.15, d, 4.1), (*p, 4.1), (*s, 5.4))
    for u in (um - 3.0, um + 3.0):
        S.buttress((u, v0), (0, -1), [(1.7, 2.4), (1.2, 5.2)], 1.0, "ashlar")
    for u in (u0 + 0.5, u1 - 0.5):
        S.buttress((u, v0), (0, -1), [(1.2, 2.0), (0.8, 4.6)], 0.95, "ashlar")
    # Behind it on the east stands the old corner turret, and its roof runs on to the later house.
    box(u1 - 0.1, -10.9, 5.1, -7.4, 10.9, {1: [stone(1.7, 6.8, 0.8, 1.3, 1), stone(1.7, 2.4, 0.8, 1.3, 1)], 0: [stone(1.3, 4.6, 0.7, 1.2, 1)]})
    wing([(1.8, v1 - 0.4), (1.8, 3.6), (-3.4, 3.6), (-3.4, v1 - 0.4)], 11.6, 14.6, {}, gables=(1,))


def west():
    pair = lambda *at: [stone(x, z, 1.35, t, 2, 2) for x in at for z, t in ((2.3, 1.9), (6.1, 1.8))]
    # The main range, with its low roof behind battlements.
    a, b, c, d = -19.2, -9.8, -2.7, 14.8
    house([(b, c), (b, d), (a, d), (a, c)], 10.0, 12.3, RUBBLE, {2: ([stone(5.6, 2.3, 1.9, 1.9, 3, 2), stone(5.6, 6.1, 1.35, 1.8, 2, 2), stone(5.6, -0.6, 1.0, 1.2, 2), stone(15.0, 1.7, 1.9, 2.7, 3, 2), stone(15.0, 6.1, 1.35, 1.8, 2, 2)], ()), 1: (pair(3.0, 6.0), ())}, hips=(3.0, 3.0), roof=ROOF, edge="ashlar", over=0.0)
    S.parapet((a, d), (a, c), 9.8, 10.7, 0.42, 1.5, kind="ashlar")
    S.parapet((b, d), (a, d), 9.8, 10.7, 0.42, 1.5, kind="ashlar")
    # The narrow gable with its bay window.
    e, f = 2.1, 6.5
    wing([(-20.5, e), (-14.6, e), (-14.6, f), (-20.5, f)], 10.4, 13.3, {3: [stone(2.2, 9.7, 1.5, 1.5, 2, 2)]}, gables=(3,), skip=(1,))
    p, q, r, top = -21.6, e + 0.6, f - 0.6, 8.5
    ring = [(-20.5, r), (p, r - 0.8), (p, q + 0.8), (-20.5, q)]
    for i in range(3):
        long = math.dist(ring[i], ring[i + 1])
        front(ring[i], ring[i + 1], FOOT, top, [stone(long / 2, z, long - 0.42, t, 2 if i == 1 else 1, 2) for z, t in ((1.8, 2.8), (5.9, 2.0))], "ashlar", None)
    S.prism("ashlar", [(-20.4, r + 0.12), (p - 0.12, r - 0.75), (p - 0.12, q + 0.75), (-20.4, q - 0.12)], top, top + 0.35, cap="lead")
    S.prism("ashlar", [(-20.4, r + 0.06), (p - 0.07, r - 0.76), (p - 0.07, q + 0.76), (-20.4, q - 0.06)], 5.0, 5.25)
    # The wide gable beside the entrance.
    wing([(-21.4, -9.4), (-9.6, -9.4), (-9.6, -2.6), (-21.4, -2.6)], 10.7, 13.8, {3: [stone(3.4, 10.6, 1.9, 1.4, 3), stone(3.4, 6.0, 3.0, 2.5, 4, 2), stone(3.4, 1.3, 2.4, 2.1, 3, 2)], 0: [stone(4.6, 6.2, 1.2, 1.8, 2, 2)], 2: [stone(10.4, 6.2, 1.0, 1.8, 2, 2)]}, gables=(3,), skip=(1,))
    S.parapet((-21.4, -9.4), (-12.9, -9.4), 10.5, 11.3, 0.4, 1.5, kind="ashlar")
    at = {k: [stone(0.65, z, 0.95, t, 2, r) for z, t, r in ((0.0, 1.2, 1), (2.6, 1.8, 2), (6.9, 1.9, 2))] for k in (4, 6, 8)}
    round_tower(-17.8, 14.5, 2.95, 10.1, 14.7, at, spin=0.1)


def entrance():
    # The low rooms in front, with a timber porch over the moat.
    door = dict(at=1.8, sill=0.85, wide=1.4, spring=1.6, arch="low", lights=1, stone="ashlar", mended=True)
    box(-20.6, -17.8, -12.9, -9.3, 5.0, {0: [stone(3.4, 1.0, 3.9, 2.9, 6, 2)], 3: [door, stone(5.2, 1.2, 1.5, 2.4, 2, 2)]}, 0.75)
    a, b, c, d, z = -23.6, -20.7, -12.5, -9.7, 3.0
    S.block("wood", a - 3.2, c, b, d, 0.45, 0.85)
    for v in (c, d - 0.12):
        S.block("timber", a - 3.2, v, a, v + 0.12, 1.65, 1.8)
        for k in range(12):
            S.block("timber", a - 3.2 + k * 0.28, v, a - 3.12 + k * 0.28, v + 0.1, 0.85, 1.65)
    m = (c + d) / 2
    for v in (c, d - 0.2):
        S.block(RUBBLE, a, v, b, v + 0.2, FOOT, 1.6)
        S.block("plaster", a, v + 0.05, b, v + 0.15, 1.6, z)
        for k in range(6):
            x = a + (b - a - 0.14) * k / 5
            S.block("timber", x, v - 0.02, x + 0.14, v + 0.22, 1.6, z)
        S.block("timber", a, v - 0.02, b, v + 0.22, z - 0.1, z + 0.12)
        S.block("timber", a, v - 0.03, a + 0.2, v + 0.23, 0.0, z)
    S.tri("plaster", (a + 0.05, d, z + 0.1), (a + 0.05, c, z + 0.1), (a + 0.05, m, 4.75))
    S.tri("plaster", (a + 0.05, c, z + 0.1), (a + 0.05, d, z + 0.1), (a + 0.05, m, 4.75))
    for v in (c + 0.55, m - 0.07, d - 0.7):
        S.block("timber", a - 0.03, v, a + 0.12, v + 0.14, z, z + 0.15 + 1.75 * (1 - abs(v + 0.07 - m) / 1.4))
    S.ridge((a - 0.35, m), (b, m), (d - c) / 2 + 0.3, z - 0.1, 4.9, ROOF, 0)
    S.ridge((a - 0.35, m), (b, m), (d - c) / 2 + 0.3, z - 0.22, 4.78, "timber", 0)


def north():
    rows = lambda *at: [stone(x, z, 1.35, t, 2, 2) for x in at for z, t in ((1.9, 1.9), (5.8, 1.8))]
    # Two long roofs side by side, and a wing across their east end.
    house([(-12.0, 5.4), (8.3, 5.4), (8.3, 14.6), (-12.0, 14.6)], 9.0, 11.7, RUBBLE, {2: (rows(1.8, 4.6) + [stone(x, 5.8, 1.35, 1.8, 2, 2) for x in (7.4, 10.4, 13.4)] + rows(17.0), ())}, roof=ROOF, edge="ashlar", over=0.0)
    S.parapet((8.3, 14.6), (-15.0, 14.6), 8.8, 9.7, 0.42, 1.5, kind="ashlar")
    house([(-3.0, -2.4), (16.0, -2.4), (16.0, 5.6), (-3.0, 5.6)], 9.0, 12.0, RUBBLE, {0: (rows(12.6, 15.8), ())}, roof=ROOF, edge="ashlar", over=0.0, skip=(2,))
    S.parapet((7.9, -2.4), (14.8, -2.4), 8.8, 9.7, 0.42, 1.5, kind="ashlar")
    box(8.2, 5.0, 11.6, 10.0, 8.6, {2: rows(1.7)})
    box(11.4, 4.6, 15.2, 13.0, 8.9, {2: rows(1.9)})
    big = [stone(4.6, z, 2.5, t, 4, 2) for z, t in ((1.6, 2.3), (5.6, 2.2))] + [stone(4.6, 9.6, 1.5, 1.3, 3)]
    wing([(24.0, -4.6), (24.0, 13.2), (14.8, 13.2), (14.8, -4.6)], 9.2, 12.6, {0: rows(2.6, 6.2, 9.8), 1: [w for w in big if w["sill"] > 5], 3: big, 2: rows(16.3)}, over=0.05)
    round_tower(23.6, 14.2, 2.75, 8.0, 12.4, {k: [stone(0.6, z, 0.9, 1.7, 2, 2) for z in (1.9, 5.4)] for k in (0, 2, 4, 13)}, spin=0.1)
    box(-6.8, 14.4, 3.2, 23.0, 3.6, {1: [stone(x, 0.7, 1.9, 2.0, 3, 2) for x in (2.4, 6.0)], 2: [stone(x, 0.7, 1.9, 2.0, 3, 2) for x in (2.2, 5.0, 7.8)], 3: [stone(x, 0.7, 1.9, 2.0, 3, 2) for x in (2.6, 6.2)]}, 0.7)
    # The stair tower is higher than all the rest.
    slits = [stone(3.2, z, 1.2, 1.7, 2, 2) for z in (2.0, 5.8, 9.6, 13.4)]
    box(1.4, -4.4, 7.9, 2.4, 16.6, {0: slits, 1: slits[2:], 2: slits[3:], 3: slits[3:]}, 1.0)
    S.turned([(0.06, 16.6), (0.04, 22.4), (0.0, 22.5)], "metal", 6, (4.6, -1.0))


def chimneys():
    for u, v, low, top, count, along in ((-15.7, 5.6, 11.0, 16.6, 2, "u"), (-10.9, 8.4, 9.0, 15.8, 3, "v"), (-1.2, 8.8, 10.0, 15.4, 3, "v"), (6.8, 9.8, 10.0, 14.4, 2, "v"), (19.2, 13.0, 10.0, 16.4, 3, "u"), (19.0, 4.0, 10.5, 16.6, 3, "u"), (15.4, 2.2, 9.5, 14.8, 2, "v"), (-8.9, -4.0, 13.0, 17.9, 2, "u"), (-3.0, -4.0, 12.5, 18.0, 2, "v"), (-3.4, -10.2, 13.0, 18.0, 2, "u"), (1.2, -9.2, 11.5, 18.2, 2, "u"), (-18.3, -3.6, 10.0, 15.8, 1, "u")):
        chimney(u, v, low, top, count, along)


def garden():
    # Walls along the moat, with a round turret at each corner.
    window = lambda *k: {i: [stone(0.7, 0.5, 0.75, 1.2, 2, 2)] for i in k}
    for u, k in ((-20.8, (0, 3, 6, 9)), (22.6, (0, 4, 7, 10))):
        round_tower(u, -34.6, 3.2, 2.5, 6.4, window(*k), spin=0.2, over=0.35)
    wall = lambda u0, v0, u1, v1, top: S.block(RUBBLE, u0, v0, u1, v1, FOOT, top)
    wall(-21.0, -31.8, -20.4, -17.8, 0.9)
    wall(-17.8, -34.9, -2.2, -34.3, 1.6)
    wall(1.0, -34.9, 19.6, -34.3, 1.6)
    wall(22.3, -31.6, 22.9, -4.0, 1.2)
    # The iron gate over the moat.
    for u in (-2.2, 0.6):
        S.block("ashlar", u - 0.3, -35.05, u + 0.6, -34.15, FOOT, 2.5)
        S.turned([(0.0, 2.5), (0.42, 2.75), (0.3, 3.1), (0.0, 3.25)], "ashlar", 10, (u + 0.15, -34.6))
    for k in range(13):
        S.block("metal", -1.55 + k * 0.165, -34.63, -1.51 + k * 0.165, -34.59, 0.1, 2.1)
    for z in (0.2, 1.2, 2.0):
        S.block("metal", -1.6, -34.64, 0.6, -34.58, z, z + 0.05)


for part in (gatehouse, west, entrance, north, chimneys, garden):
    part()
if __name__ == "__main__":
    print(S.write(sys.argv[1], 19, COLORS), "triangles")
