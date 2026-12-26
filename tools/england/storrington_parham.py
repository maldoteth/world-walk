"""Parham House: the Elizabethan house of 1577 below the Downs, with its great hall behind tall windows, the porch, the gabled wings on both sides and the brick chimneys along the east wall. Plan, roofs and chimneys are measured in the national laser scan. Windows and stonework follow openly licensed photos.

u runs along the south front, 9.6 degrees south of east, and v to its left, toward the courtyard. Heights are above the south lawn, which lies about 3 m higher than the courtyard.
"""
import math, sys
from gothic import Stone
from homes import kit

S = Stone()
RUBBLE, ROOF, FOOT, LAWN = "masonry sandstone", "slate horsham", -3.4, 1.15
COLORS = {RUBBLE: "#a5987a", "ashlar": "#c6bb9d", "ashlar porch": "#cfc7b0", ROOF: "#726a5d", "brick": "#7f5341", "lead": "#8e9296", "glass": "#2a3138", "wood": "#5b4836", "timber": "#4a3b30", "roof tile": "#7b4a3a", "paint": "#ece8dc", "metal": "#d8d8d4"}
SMALL = (-10.4, -4.6, 0.9)
sash, casement, front, house, dormer, stack = kit(S, FOOT)


def stone(at, sill, wide, tall, lights=2, rows=1):
    """A window with stone uprights and crossbars, and a dressed stone edge."""
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=lights, sash=rows, stone="ashlar", bar=0.13, mended=True)


def coping(a, b, eaves, top, kind="ashlar", thick=0.42, rise=0.32):
    """The raised stone edge of a gable from a to b, seen from its right-hand side."""
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    # `back` runs into the house, which lies to the left of a to b.
    at = lambda s, back, z: (a[0] + d[0] * s - d[1] * back, a[1] + d[1] * s + d[0] * back, z)
    for s0, z0, s1, z1 in ((long + 0.12, eaves - 0.1, long / 2, top), (long / 2, top, -0.12, eaves - 0.1)):
        f, g = -0.07, thick
        S.quad(kind, at(s0, f, z0 + rise), at(s1, f, z1 + rise), at(s1, g, z1 + rise), at(s0, g, z0 + rise))
        S.quad(kind, at(s0, f, z0 - 0.08), at(s1, f, z1 - 0.08), at(s1, f, z1 + rise), at(s0, f, z0 + rise))
        S.quad(kind, at(s1, g, z1 - 0.5), at(s0, g, z0 - 0.5), at(s0, g, z0 + rise), at(s1, g, z1 + rise))
    for s in (0.0, long):
        p = at(s, 0.15, 0)
        S.block(kind, p[0] - 0.3, p[1] - 0.3, p[0] + 0.3, p[1] + 0.3, eaves - 0.55, eaves + 0.42)
    p = at(long / 2, 0.15, 0)
    S.block(kind, p[0] - 0.17, p[1] - 0.17, p[0] + 0.17, p[1] + 0.17, top + 0.2, top + 0.85)


def wing(ring, eaves, top, sides={}, gables=(1, 3), **k):
    house(ring, eaves, top, RUBBLE, {i: (w, ()) for i, w in sides.items()}, roof=ROOF, edge="ashlar", over=k.pop("over", 0.12), **k)
    for i in gables:
        coping(ring[i], ring[(i + 1) % 4], eaves, top)


def bay(u0, u1, v0, v1, top, floors, sidelights=1):
    """A window bay two floors high in front of the wall at v1, with a lead roof behind a low edge."""
    long, deep = u1 - u0, v1 - v0
    wide = long - 0.9
    front((u0, v0), (u1, v0), FOOT, top, [stone(long / 2, z, wide, t, max(3, round(wide / 0.62)), r) for z, t, r in floors], "ashlar", None)
    for a, b in (((u1, v0), (u1, v1)), ((u0, v1), (u0, v0))):
        front(a, b, FOOT, top, [stone(deep / 2, z, min(deep - 0.4, 0.75 * sidelights), t, sidelights, r) for z, t, r in floors] if deep > 1.1 else [], "ashlar", None)
    S.block("ashlar", u0 - 0.12, v0 - 0.12, u1 + 0.12, v1, top, top + 0.4, cap="lead")
    for z, t, r in floors:
        S.block("ashlar", u0 - 0.07, v0 - 0.07, u1 + 0.07, v1, z + t + 0.22, z + t + 0.4)


def shafts(u, v, count, low, top, along="v", base=None, step=0.95):
    """Eight-sided brick chimneys in a row on one stone foot."""
    half, r = count * step / 2, 0.55
    du, dv = (half, r + 0.1) if along == "u" else (r + 0.1, half)
    S.block(RUBBLE, u - du, v - dv, u + du, v + dv, FOOT if base is None else base, low)
    S.block("ashlar", u - du - 0.1, v - dv - 0.1, u + du + 0.1, v + dv + 0.1, low, low + 0.25)
    for i in range(count):
        s = (i - (count - 1) / 2) * step
        stack(u + (s if along == "u" else 0), v + (0 if along == "u" else s), low + 0.2, top, 0.8, 0.8, sides=8, pots=1)


def main():
    pair = lambda *spots: [stone(x, z, 1.5, t, 2, 2) for x in spots for z, t in ((1.0, 2.1), (5.3, 1.9))]
    hall = [stone(x, 1.9, 2.5, 6.0, 4, 4) for x in (15.6, 18.9)]
    long = 46.5
    attic = [stone(u + 27.5, 8.65, 1.3, 1.5, 2, 1) for u in SMALL]
    wing([(-27.5, -5.6), (19.0, -5.6), (19.0, 4.4), (-27.5, 4.4)], 10.3, 14.5, {0: hall + attic + pair(26.6, 29.4, 34.9), 2: [stone(long - x, z, 1.4, 1.7, 2) for x in (28.6, 32.4) for z in (0.4, 4.2, 7.4)], 1: [stone(x, z, 1.6, 1.9, 2, 2) for x in (2.2, 7.7) for z in (0.6, 5.0)] + [stone(5.0, 10.0, 1.7, 1.5, 3, 1)], 3: [stone(x, z, 1.6, 1.9, 3, 2) for x in (2.6, 7.2) for z in (1.0, 5.2)]}, gables=(1,))
    # Small gables in the front, each with its attic window.
    for u in SMALL:
        wing([(u + 1.7, -5.7), (u + 1.7, -1.5), (u - 1.7, -1.5), (u - 1.7, -5.7)], 10.4, 12.7, {3: [stone(1.7, 8.65, 1.3, 1.5, 2, 1)]}, gables=(3,), low=8.0, skip=(1,))


def wings():
    # West: a cross wing to the south, two roofs side by side to the north.
    wing([(-18.6, -16.0), (-18.6, -2.0), (-28.0, -2.0), (-28.0, -16.0)], 9.7, 14.3, {3: [stone(4.7, 9.9, 1.9, 1.7, 3, 1)], 0: [stone(x, z, 1.5, 1.9, 2, 2) for x in (4.0, 8.0) for z in (1.0, 5.2)], 2: [stone(x, z, 1.6, 1.9, 3, 2) for x in (3.5, 9.6) for z in (1.0, 5.2)]}, gables=(3,), skip=(1,))
    bay(-25.6, -21.0, -17.3, -16.0, 8.2, [(0.9, 2.5, 2), (4.9, 2.4, 2)])
    for a, b in ((-27.5, -21.6), (-22.2, -14.3)):
        m = (b - a) / 2
        wing([(b, 2.0), (b, 13.6), (a, 13.6), (a, 2.0)], 10.4, 14.2, {1: [stone(m, z, 1.7, t, 3, r) for z, t, r in ((0.2, 2.0, 2), (4.2, 2.0, 2), (9.0, 1.5, 1))], 2: [stone(x, z, 1.5, 1.9, 2, 2) for x in (2.4, 6.4) for z in (0.6, 4.8)] if a < -25 else [], 0: [stone(x, 8.6, 1.3, 1.4, 2) for x in (5.0, 9.0)] if a > -25 else []}, gables=(1,), skip=(3,))
    # East: one long wing with a gable at each end.
    wing([(18.8, -15.7), (18.8, 13.6), (9.3, 13.6), (9.3, -15.7)], 9.7, 14.4, {3: [stone(4.75, 9.9, 2.0, 1.8, 3, 1)], 1: [stone(4.75, z, 2.2, t, 4, r) for z, t, r in ((0.4, 2.2, 2), (4.8, 2.1, 2))] + [stone(4.75, 9.4, 1.7, 1.5, 3)],
         0: [stone(x, z, 1.6, 1.9, 2, 2) for x in (1.5, 12.3, 17.8, 21.1, 27.3) for z in (0.6, 5.0)] + [stone(x, -2.4, 1.4, 1.1, 2) for x in (21.1, 27.3)], 2: [stone(x, z, 1.5, 1.9, 2, 2) for x in (1.9, 5.0, 21.2, 25.6) for z in (0.8, 5.0)]})
    bay(11.4, 16.7, -16.8, -15.7, 8.6, [(0.9, 2.6, 2), (5.0, 2.6, 2)])
    S.block(RUBBLE, 11.6, -16.6, 16.5, -15.7, FOOT, 0.4)


def middle():
    # The bay of the great hall, and the smaller one by the east wing.
    wing([(-13.9, -9.1), (-13.9, -2.0), (-18.4, -2.0), (-18.4, -9.1)], 10.4, 13.2, {3: [stone(2.25, 1.9, 3.2, 6.0, 5, 4), stone(2.25, 9.2, 2.3, 1.6, 4, 1)], 0: [stone(1.8, 1.9, 1.6, 6.0, 3, 4)]}, gables=(3,), skip=(1,))
    wing([(8.3, -8.4), (8.3, -2.0), (4.4, -2.0), (4.4, -8.4)], 10.4, 13.4, {3: [stone(1.95, z, 1.8, t, 3, r) for z, t, r in ((1.0, 2.1, 2), (5.3, 1.9, 2), (9.2, 1.5, 1))]}, gables=(3,), skip=(1,))
    # The porch, in pale dressed stone.
    u0, u1, v0, v1, top = -7.2, -2.2, -10.0, -5.6, 8.9
    P = "ashlar porch"
    front((u0, v0), (u1, v0), FOOT, top, [dict(at=2.5, sill=0.15, wide=1.5, spring=2.5, arch="flat", lights=2, sash=4, stone="paint", bar=0.1), stone(2.5, 5.0, 2.0, 2.5, 3, 2)], P, None)
    front((u1, v0), (u1, v1), FOOT, top, [stone(2.2, 1.0, 1.0, 1.8, 2, 2), stone(2.2, 5.0, 1.4, 2.4, 2, 2)], P, None)
    front((u0, v1), (u0, v0), FOOT, top, [stone(2.2, 1.0, 1.0, 1.8, 2, 2), stone(2.2, 5.0, 1.4, 2.4, 2, 2)], P, None)
    S.block("ashlar", u0 - 0.15, v0 - 0.15, u1 + 0.15, v1, top, top + 0.22, cap="lead")
    S.block("ashlar", u0 - 0.12, v0 - 0.12, u1 + 0.12, v0 + 0.2, top + 0.2, top + 0.85)
    for u in (u0 - 0.12, u1 - 0.2):
        S.block("ashlar", u, v0, u + 0.32, v1, top + 0.2, top + 0.85)
    S.block("ashlar", u0 - 0.1, v0 - 0.12, u1 + 0.1, v1, 4.0, 4.3)
    for x in (1.25, 3.75):
        S.block("ashlar", u0 + x - 0.2, v0 - 0.22, u0 + x + 0.2, v0, FOOT, 3.0)
    S.block("ashlar", u0 + 0.9, v0 - 0.34, u1 - 0.9, v0, 3.0, 3.3)
    a, b, z, tip = u0 + 0.9, u1 - 0.9, 3.3, 4.05
    S.tri("ashlar", (a, v0 - 0.34, z), (b, v0 - 0.34, z), ((a + b) / 2, v0 - 0.34, tip))
    S.quad("ashlar", (b, v0 - 0.34, z), (b, v0, z), ((a + b) / 2, v0, tip), ((a + b) / 2, v0 - 0.34, tip))
    S.quad("ashlar", (a, v0, z), (a, v0 - 0.34, z), ((a + b) / 2, v0 - 0.34, tip), ((a + b) / 2, v0, tip))
    S.block("ashlar", u0 + 0.6, v0 - 1.0, u1 - 0.6, v0, FOOT, 0.12)


def back():
    # The flat-roofed part in the corner of the courtyard, and the low rooms beyond it.
    rows = lambda xs, floors: [stone(x, z, 1.5, t, 2, 2) for x in xs for z, t in floors]
    front((-0.6, 4.0), (-0.6, 13.2), FOOT, 8.0, rows((2.0, 4.6, 7.2), ((-1.2, 1.9), (2.4, 1.8), (5.4, 1.6))), RUBBLE, "ashlar")
    front((-0.6, 13.2), (-14.4, 13.2), FOOT, 8.0, rows((1.8, 5.0, 8.2), ((2.4, 1.8), (5.4, 1.6))), RUBBLE, "ashlar")
    S.block("ashlar", -14.4, 4.2, -0.45, 13.35, 8.0, 8.35, cap="lead")
    S.block(RUBBLE, -18.2, 13.2, -10.2, 19.2, FOOT, 5.8, cap="lead")
    S.block(RUBBLE, -10.2, 13.2, -1.6, 19.0, FOOT, 1.8, cap="lead")
    S.block("ashlar", -18.35, 13.2, -10.05, 19.35, 5.8, 6.1, cap="lead")
    house([(5.0, 13.0), (11.8, 13.0), (11.8, 19.4), (5.0, 19.4)], 1.0, 3.0, RUBBLE, {2: ([casement(x, -1.4, 1.2, 1.2) for x in (1.8, 5.0)], ())}, roof=ROOF, edge=None, over=0.15)
    S.block(RUBBLE, -2.2, 19.2, 3.6, 21.8, FOOT, 2.0, cap="lead")


def chimneys():
    for v, count, top in ((-10.4, 4, 15.2), (-6.0, 2, 14.9), (8.2, 3, 15.2)):
        shafts(19.0, v, count, 10.8, top)
    shafts(18.0, 3.0, 2, 11.2, 14.8, "u", 8.0)
    shafts(16.4, 12.0, 2, 11.8, 15.2, "u", 8.0)
    shafts(5.4, 3.0, 3, 11.8, 15.2, "u", 8.0)
    shafts(9.9, -6.0, 1, 11.6, 14.6, "u", 8.0)
    shafts(-28.0, -9.6, 3, 10.4, 14.8)
    shafts(-23.4, -4.6, 1, 13.6, 16.2, "u", 10.0)
    shafts(-12.8, 2.6, 1, 11.6, 15.6, "u", 8.0)
    shafts(-19.9, -7.2, 1, 11.2, 14.6, "u", 8.0)
    shafts(-1.6, 0.4, 1, 13.2, 16.0, "u", 10.0)
    S.turned([(0.06, 14.4), (0.04, 20.6), (0.0, 20.7)], "metal", 6, (14.05, -14.6))


main()
wings()
middle()
back()
chimneys()
if __name__ == "__main__":
    S.faces = {k: [tuple((q[0], q[1], q[2] + LAWN) for q in t) for t in f] for k, f in S.faces.items()}
    print(S.write(sys.argv[1], -9.6, COLORS), "triangles")
