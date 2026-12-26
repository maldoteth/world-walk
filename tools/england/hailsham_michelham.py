"""Michelham Priory near Hailsham, founded in 1229 on an island in a moat: the hall range of the canons, the prior's taller lodging across it and the west wing that was added after the Dissolution.
The plan, the ridges, the eaves and the chimneys are measured in the national laser scan. The windows, the blocked arches, the dormers and the chimney breasts follow its entry on the National Heritage List, 1353289.

u runs east, v runs north. Heights are above the lawn.
"""
import sys
from gothic import Stone

TURN = 0
S = Stone()
COLORS = {"ashlar": "#aa9f88", "stone": "#b5a98d", "slate": "#8a5743", "wood": "#5a4634", "glass": "#3a434b", "brick": "#8f5946", "pot": "#b06d4c", "blocked": "#978c75"}
FOOT = -1.0
light = lambda at, sill, n=3, tall=1.35, **k: dict(at=at, sill=sill, wide=0.62 * n, spring=tall, arch="flat", lights=n, bar=0.13, panels=False, **k)
door = lambda at, wide=1.3, tall=1.7: dict(at=at, sill=0, wide=wide, spring=tall, arch="point", door=True)
blind = lambda at, sill, wide, tall: dict(at=at, sill=sill, wide=wide, spring=tall, arch="point", glass="blocked")


def roof(u0, u1, v0, v1, eaves, ridge, along="u", ends=(0, 0), out=0.35):
    """A tiled roof with its ridge in the middle. `ends` is how far each end slopes back, 0 for a gable."""
    put = (lambda p, q, z: (p, q, z)) if along == "u" else (lambda p, q, z: (q, p, z))
    a0, a1, b0, b1 = (u0, u1, v0 - out, v1 + out) if along == "u" else (v0, v1, u0 - out, u1 + out)
    mid = (b0 + b1) / 2
    drop = eaves - out * (ridge - eaves) / ((b1 - b0) / 2 - out)
    e0, e1 = a0 - (out if ends[0] else 0.12), a1 + (out if ends[1] else 0.12)
    quads = [[(e0, b0, drop), (e1, b0, drop), (e1 - ends[1], mid, ridge), (e0 + ends[0], mid, ridge)], [(e1, b1, drop), (e0, b1, drop), (e0 + ends[0], mid, ridge), (e1 - ends[1], mid, ridge)]]
    tris = ([[(e0, b1, drop), (e0, b0, drop), (e0 + ends[0], mid, ridge)]] if ends[0] else []) + ([[(e1, b0, drop), (e1, b1, drop), (e1 - ends[1], mid, ridge)]] if ends[1] else [])
    for f in quads + tris:
        p = [put(*q) for q in (f if along == "u" else f[::-1])]
        (S.quad if len(p) == 4 else S.tri)("slate", *p)
        under = [(x, y, z - 0.1) for x, y, z in p[::-1]]
        (S.quad if len(p) == 4 else S.tri)("wood", *under)


def dormer(u, v, sill, side, wide=1.7, back=2.6, kind="stone"):
    """A small gabled window in the roof. `side` is -1 when it looks south."""
    a, b = ((u - wide / 2, v), (u + wide / 2, v)) if side < 0 else ((u + wide / 2, v), (u - wide / 2, v))
    S.wall(a, b, sill - 1.0, sill + 1.25, [light(wide / 2, sill, 2, 1.0)], kind=kind, gable=sill + 2.2, deep=0.2)
    for s in (-1, 1):
        x = u + s * wide / 2
        p, q = ((x, v), (x, v - side * back)) if s * -side > 0 else ((x, v - side * back), (x, v))
        S.wall(p, q, sill - 1.0, sill + 1.25, kind=kind)
        e = [(u + s * (wide / 2 + 0.15), v + side * 0.15, sill + 1.12), (u, v + side * 0.15, sill + 2.3), (u, v - side * (back + 1.2), sill + 2.3), (u + s * (wide / 2 + 0.15), v - side * back, sill + 1.12)]
        S.quad("slate", *(e if s * side > 0 else e[::-1]))


def chimney(u, v, w, d, low, high, pots=2, kind="ashlar"):
    S.block(kind, u - w / 2, v - d / 2, u + w / 2, v + d / 2, low, high)
    S.block(kind, u - w / 2 - 0.12, v - d / 2 - 0.12, u + w / 2 + 0.12, v + d / 2 + 0.12, high - 0.4, high - 0.2, bottom=True)
    for i in range(pots):
        S.turned([(0.16, high), (0.12, high + 0.6), (0, high + 0.6)], "pot", 8, (u + (i - (pots - 1) / 2) * 0.55, v))


bands = [(0.4, 0.3, 0.12)]
# The west wing.
S.wall((-29.8, -30.8), (-19.4, -30.8), FOOT, 6.2, [light(2.0, 1.0), light(7.6, 1.0, 4), light(2.0, 3.9), light(7.6, 3.9, 4)], strings=bands)
S.wall((-29.8, -20.6), (-29.8, -30.8), FOOT, 6.2, [light(5.1, 1.0, 4), light(5.1, 3.9, 4), light(5.1, 7.4, 3, 1.1)], gable=11.6, strings=bands)
S.wall((-19.4, -20.6), (-29.8, -20.6), FOOT, 6.2, [light(2.6, 0.9, 4, 1.7), light(7.6, 0.9, 4, 1.7), light(2.6, 3.7, 4, 1.7), light(7.6, 3.7, 4, 1.7)], strings=bands)
roof(-29.8, -18, -30.8, -20.6, 6.2, 11.7)
dormer(-24.6, -20.7, 6.6, 1, 2.6, 2.4)
dormer(-27, -29.9, 7.0, -1), dormer(-22.4, -29.9, 7.0, -1)
# The prior's lodging runs north to south across it, three floors and an attic.
S.wall((-17.6, -11.2), (-17.6, -31), FOOT, 8.4, [light(3.2, 1.0, 2), light(7.2, 1.0, 2), light(3.2, 3.9, 3), light(7.2, 3.9, 3), light(3.2, 6.6, 2, 1.0), light(7.2, 6.6, 2, 1.0)], strings=bands)
S.wall((-6.0, -31), (-6.0, -11.2), FOOT, 8.4, [light(13.2, 1.0, 2), light(17.4, 1.0, 2), light(13.2, 3.9, 3), light(17.4, 3.9, 3), light(13.2, 6.6, 2, 1.0), light(17.4, 6.6, 2, 1.0)], strings=bands)
S.wall((-6.0, -11.2), (-17.6, -11.2), FOOT, 8.4, [blind(5.8, 0.1, 2.6, 1.5), *[dict(at=x, sill=4.0, wide=1.7, spring=1.6, arch="point", lights=2) for x in (2.4, 5.8, 9.2)], light(5.8, 8.4, 3, 1.3), light(5.8, 11.6, 2, 0.9)], gable=15.2, strings=bands)
S.wall((-17.6, -31), (-6.0, -31), FOOT, 8.4, [door(3.4), light(8.4, 1.0, 3), light(2.6, 3.9), light(8.6, 3.9), light(2.6, 6.7, 3, 1.1), light(8.6, 6.7, 3, 1.1), light(5.8, 10.2, 3, 1.2)], gable=15.2, strings=bands)
roof(-17.6, -6.0, -31, -11.2, 8.4, 15.4, "v")
for v in (-14, -11.2 - 1.2):
    S.buttress((-17.6 if v < -13 else -6.0, v), (-1 if v < -13 else 1, 0), [(1.0, 2.4), (0.6, 5.0)], 0.9)
# The hall range to the east, with its row of blocked arches.
E = 23.4
S.wall((-6.0, -30.6), (E, -30.6), FOOT, 5.4, [light(2.4, 0.9), door(6.2, 1.5, 1.7), light(9.4, 0.9), blind(13.2, 0.1, 2.0, 1.3), light(17.4, 0.9), blind(21.4, 0.1, 2.0, 1.3), light(25.4, 0.9), *[light(x, 3.4, 3, 1.25) for x in (2.4, 9.4, 17.4, 25.4)], blind(13.2, 3.2, 1.5, 0.7), blind(21.4, 3.2, 1.5, 0.7)], strings=bands)
S.wall((E, -30.6), (E, -20.4), FOOT, 5.4, [light(5.1, 0.9, 4), light(5.1, 3.4, 4, 1.25)], strings=bands)
S.wall((E, -20.4), (-6.0, -20.4), FOOT, 5.4, [*[blind(x, 0.1, 2.0, 1.4) for x in (11.6, 14.4, 17.2, 20)], light(3.4, 0.9), light(25.6, 0.9), *[light(x, 3.4, 3, 1.25) for x in (3.4, 8, 14.4, 20, 25.6)]], strings=bands)
roof(-7, E, -30.6, -20.4, 5.4, 11.4, ends=(0, 4.6))
for u in (-3, 6.4, 11.4, 16.2):
    dormer(u, -29.6, 6.3, -1)
for u in (-1.6, 12.2):
    S.buttress((u, -20.4), (0, 1), [(1.1, 2.2), (0.6, 4.2)], 0.9)
# Two chimney breasts on the south side: one from the ground, one that starts above the door.
S.block("ashlar", 1.4 - 0.4, -31.5, 1.4 + 1.6, -30.5, FOOT, 7.6)
S.block("ashlar", 1.35, -31.4, 2.65, -30.4, 7.6, 12.6)
S.block("ashlar", -15.0, -31.8, -13.0, -30.9, 3.2, 11)
S.prism("ashlar", [(-14.8, -31.4), (-13.2, -31.4), (-13.2, -30.9), (-14.8, -30.9)], 2.7, 3.2, bottom=True)
chimney(-14.0, -31.3, 1.7, 1.0, 11, 15.6)
chimney(2.0, -30.9, 1.4, 1.0, 12, 13)
chimney(1.8, -25.5, 1.8, 1.0, 9, 13, 3)
chimney(-24.6, -25.6, 2.2, 1.0, 9, 13.4, 3)
chimney(-11.8, -20, 1.0, 2.0, 12, 17, 2)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
