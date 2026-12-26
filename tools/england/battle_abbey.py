"""The great gatehouse of Battle Abbey, rebuilt in 1338 at the foot of the High Street, with its older west wing and the Tudor courthouse to the east.
The plan comes from the map, and the heights are measured in the national laser scan. The openings follow the usual look of its two fronts.

u runs from the west wing to the courthouse, v runs out to the street. Heights are above the green.
"""
import math, sys
from gothic import Stone

TURN = 15
S = Stone()
COLORS = {"ashlar": "#b7a583", "stone": "#a8987b", "lead": "#8d908d", "tile": "#8a5a45", "wood": "#4b3a2b"}
point = lambda at, sill, wide, spring, lights=1, **k: {**dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, bar=0.12), **k}
flat = lambda at, sill, wide, spring, lights=1, **k: {**dict(at=at, sill=sill, wide=wide, spring=spring, arch="flat", lights=lights, bar=0.13, panels=False), **k}
FOOT = -1.5
W, E, SOUTH, NORTH, TOP, CREST = -8.9, 2.4, -5.4, 4.5, 15.9, 17.3


def octagon(u, v, r):
    return [(u + r * math.cos(math.pi / 8 + math.pi / 4 * k), v + r * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]


def turret(u, v, r, high, crest, bands=(), slits=(), skip=()):
    """An eight-sided turret with arrow slits, bands and its own battlements."""
    ring = octagon(u, v, r)
    for k in range(8):
        a, b = ring[k], ring[(k + 1) % 8]
        long = math.dist(a, b)
        open_ = [] if k in skip or k % 2 else [point(long / 2, z, 0.2, 0.9, glass="wood", hood=False) for z in slits]
        S.wall(a, b, FOOT, high, open_, strings=[(z, 0.24, 0.16) for z in bands], deep=0.35)
        S.parapet(a, b, high - 0.1, crest, 0.34, notch=long)
    S.prism("lead", ring, high - 0.2, high)


def panels(a, b, z, tall, count, skip=()):
    """A row of blind arches that stands out a little from a wall."""
    (ax, ay), (bx, by) = a, b
    long = math.dist(a, b)
    d = ((bx - ax) / long, (by - ay) / long)
    n = (d[1], -d[0])
    step = long / count
    at = lambda x, up, out: (ax + d[0] * x + n[0] * out, ay + d[1] * x + n[1] * out, up)
    for k in range(count + 1):
        x = min(max(step * k, 0.07), long - 0.07)
        S.prism("ashlar", [at(x - 0.07, 0, 0)[:2], at(x - 0.07, 0, 0.13)[:2], at(x + 0.07, 0, 0.13)[:2], at(x + 0.07, 0, 0)[:2]], z, z + tall)
    for k in range(count):
        m, h = step * (k + 0.5), step / 2 - 0.05
        rise = [(h * math.cos(math.pi * j / 8), h * 1.25 * math.sin(math.pi * j / 8)) for j in range(9)]
        for (x0, y0), (x1, y1) in zip(rise, rise[1:]):
            low = z + tall - h * 1.3
            S.quad("ashlar", at(m + x1, low + y1, 0.12), at(m + x0, low + y0, 0.12), at(m + x0, z + tall + 0.06, 0.12), at(m + x1, z + tall + 0.06, 0.12))


# The gate itself: a high arch for carts, a low one for people on foot, and two floors above.
wide = E - W
CART, WALK = -4.3, 0.1
for a, b, out in (((E, NORTH), (W, NORTH), 1), ((W, SOUTH), (E, SOUTH), -1)):
    along = lambda u: abs(u - a[0])
    S.wall(a, b, FOOT, TOP, [point(along(CART), 0.02, 3.8, 3.0, door=True), point(along(WALK), 0.02, 1.5, 1.7, door=True), point(along(-5.1), 7.9, 1.45, 2.1, 2), point(along(-1.4), 7.9, 1.45, 2.1, 2), point(along(-5.1), 12.2, 1.2, 1.5, 2), point(along(-1.4), 12.2, 1.2, 1.5, 2)],
           strings=[(7.1, 0.3, 0.26), (11.5, 0.26, 0.2), (TOP - 0.2, 0.34, 0.3)], deep=0.9)
    S.parapet(a, b, TOP, CREST, 0.5, notch=1.65)
    for lo, hi, n in ((-7.1, -5.95, 2), (-4.25, -2.25, 3), (-0.55, 0.85, 2)):
        p, q = ((hi, a[1]), (lo, a[1])) if out > 0 else ((lo, a[1]), (hi, a[1]))
        panels(p, q, 7.5, 3.5, n)
for a, b in (((E, SOUTH), (E, NORTH)), ((W, NORTH), (W, SOUTH))):
    S.wall(a, b, FOOT, TOP, [point(3.2, 13.2, 0.5, 1.0), point(6.6, 13.2, 0.5, 1.0)], strings=[(TOP - 0.2, 0.34, 0.3)])
    S.parapet(a, b, TOP, CREST, 0.5, notch=1.65)
S.block("lead", W + 0.3, SOUTH + 0.3, E - 0.3, NORTH - 0.3, TOP - 0.3, TOP - 0.05)
for u, v in ((W, NORTH + 1.1), (E, NORTH + 1.1), (W - 0.3, SOUTH - 1.3), (E - 0.1, SOUTH - 1.3)):
    turret(u, v, 1.75, 18.8, 20.2, bands=(1.0, 7.1, 11.5, 15.7, 18.6), slits=(3.6, 8.6, 12.8, 16.6))

# The porter's lodge to the west, older than the gate.
u0, u1, v0, v1, top = -21.0, W, -6.0, 4.7, 10.2
S.wall((u1, v1), (u0, v1), FOOT, top, [point(2.6, 6.2, 1.2, 1.5, 2), point(6.2, 6.2, 1.2, 1.5, 2), point(9.6, 6.2, 1.2, 1.5, 2), point(4.4, 1.6, 0.8, 1.3), point(8.4, 1.6, 0.8, 1.3)], strings=[(0.9, 0.26, 0.2), (5.3, 0.26, 0.2), (top - 0.2, 0.3, 0.24)])
S.wall((u0, v1), (u0, v0), FOOT, top, [point(3.0, 6.2, 1.2, 1.5, 2), point(7.4, 6.2, 1.2, 1.5, 2), point(5.2, 1.6, 0.8, 1.3)], strings=[(0.9, 0.26, 0.2), (5.3, 0.26, 0.2), (top - 0.2, 0.3, 0.24)])
S.wall((u0, v0), (u1, v0), FOOT, top, [point(2.4, 6.2, 1.2, 1.5, 2), point(6.0, 6.2, 1.2, 1.5, 2), point(9.4, 6.2, 1.2, 1.5, 2), dict(at=6.0, sill=0.02, wide=1.2, spring=1.7, arch="point", door=True)], strings=[(0.9, 0.26, 0.2), (5.3, 0.26, 0.2), (top - 0.2, 0.3, 0.24)])
for a, b in (((u1, v1), (u0, v1)), ((u0, v1), (u0, v0)), ((u0, v0), (u1, v0))):
    S.parapet(a, b, top, top + 1.2, 0.45, notch=1.6)
S.ridge((u0 + 0.5, (v0 + v1) / 2), (u1, (v0 + v1) / 2), (v1 - v0) / 2 - 0.5, top, top + 1.5, "lead")
for u, v in ((-21.0, 1.6), (-21.0, -5.7), (-20.9, 4.6)):
    turret(u, v, 0.95, 13.8, 14.7, bands=(5.3, 10.1, 13.6), slits=(8.0, 11.6))
S.block("ashlar", -15.6, -1.3, -14.4, -0.1, top, 13.6)

# The courthouse to the east: two tall floors with wide square windows, under battlements.
u0, u1, v0, v1, top = E, 25.4, -7.0, 4.7, 9.4
rows = lambda xs: [flat(x, 1.3, 2.0, 2.0, 3, transoms=(0.5,)) for x in xs] + [flat(x, 5.5, 2.2, 2.3, 4, transoms=(0.5,)) for x in xs]
bands = [(0.9, 0.26, 0.2), (4.7, 0.28, 0.22), (top - 0.2, 0.32, 0.26)]
long = u1 - u0
S.wall((u1, v1), (u0, v1), FOOT, top, rows([3.6, 8.2, 12.8, 17.4]), strings=bands, deep=0.45)
S.wall((u0, v0), (u1, v0), FOOT, top, rows([5.4, 10.0, 19.2]) + [flat(14.6, 5.5, 2.2, 2.3, 4, transoms=(0.5,)), dict(at=14.6, sill=0.02, wide=1.7, spring=1.9, arch="low", door=True)], strings=bands, deep=0.45)
S.wall((u1, v0), (u1, v1), FOOT, top, rows([3.4, 8.2]), strings=bands, deep=0.45)
for a, b in (((u1, v1), (u0, v1)), ((u0, v0), (u1, v0)), ((u1, v0), (u1, v1))):
    S.parapet(a, b, top, top + 1.2, 0.45, notch=1.7)
S.ridge((u0, (v0 + v1) / 2), (u1 - 0.5, (v0 + v1) / 2), (v1 - v0) / 2 - 0.5, top, 12.6, "lead", hip=(0, 5))
turret(25.0, 3.8, 1.35, 12.6, 13.7, bands=(4.7, 9.2, 12.4), slits=(6.4, 10.4))
turret(24.9, -3.4, 1.25, 17.0, 18.1, bands=(9.2, 13.0, 16.8), slits=(10.8, 14.6))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
