"""Arundel Castle: the keep on its mound, the gatehouse and barbican, the ranges around the quadrangle, Bevis Tower and the walls of the two baileys.
Every wall line, tower and height is measured in the national laser scan. The windows follow the usual look of the fronts of 1890 to 1903.

u runs down the quadrangle from the keep to the river, v runs across it toward the north-east. Heights are above 27 m over the sea, a meter under the quadrangle.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -55
S = Stone()
COLORS = {"ashlar": "#b3a88f", "stone": "#9c9686", "lead": "#868c90", "slate": "#6d7278", "wood": "#4b3a2b", "glass": "#36414a"}
point = lambda at, sill, wide, spring, lights=1, **k: {**dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, bar=0.12), **k}
square = lambda at, sill, wide, spring, lights=2, **k: {**dict(at=at, sill=sill, wide=wide, spring=spring, arch="flat", lights=lights, bar=0.13, panels=False), **k}


def rows(long, levels, step=4.4, edge=2.2):
    """Windows in even columns, with the same kinds of window on every floor. A level is (sill, width, height, lights, kind)."""
    n = max(1, int((long - 2 * edge) / step) + 1)
    gap = (long - 2 * edge) / max(1, n - 1)
    spots = [edge + gap * i for i in range(n)] if n > 1 else [long / 2]
    return [kind(x, sill, wide, tall, lights) for x in spots for sill, wide, tall, lights, kind in levels if wide + 0.8 < min(gap if n > 1 else long, long)]


def block(ring, foot, top, crest=1.1, windows={}, kind="ashlar", bands=(), roof="lead", notch=1.7, bare=()):
    """A flat-roofed building with battlements. The corners run counterclockwise, `windows` holds the floors of each side, and `bare` the sides that stand against another building."""
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        long = math.dist(a, b)
        if k in bare:
            S.wall(a, b, foot, top, [], kind=kind)
        else:
            levels = windows.get(k, windows.get("all", ()))
            S.wall(a, b, foot, top, levels(long) if callable(levels) else rows(long, levels), kind=kind, strings=[(z, 0.24, 0.16) for z in (*bands, top - 0.1)], deep=0.45)
        S.parapet(a, b, top - 0.1, top + crest, 0.45, notch=notch, kind=kind)
    S.prism(roof, ring, top - 0.5, top - 0.1)


def octagon(u, v, r, m=8, spin=0.5):
    return [(u + r * math.cos(2 * math.pi * (k + spin) / m), v + r * math.sin(2 * math.pi * (k + spin) / m)) for k in range(m)]


def turret(u, v, r, foot, top, crest=0.9, m=8, kind="ashlar", slits=(), bands=()):
    ring = octagon(u, v, r, m)
    block(ring, foot, top, crest, {k: (lambda long: [point(long / 2, z, 0.22, 0.9, hood=False) for z in slits]) for k in range(0, m, 2)} if slits else {}, kind, bands, notch=2 * math.pi * r / m)


def chimney(u, v, low, top, wide=1.1, deep=0.8, pots=2):
    S.block("ashlar", u - wide / 2, v - deep / 2, u + wide / 2, v + deep / 2, low, top)
    S.block("ashlar", u - wide / 2 - 0.12, v - deep / 2 - 0.12, u + wide / 2 + 0.12, v + deep / 2 + 0.12, top - 0.5, top - 0.25)
    for i in range(pots):
        S.turned([(0.17, top), (0.13, top + 0.7), (0, top + 0.7)], "ashlar", 8, (u + (i - (pots - 1) / 2) * 0.45, v))


def pier(at, out, foot, top, wide=1.3, deep=0.9, kind="ashlar"):
    """A buttress that steps back once on its way up."""
    at, out = np.array(at, float), np.array(out, float)
    side = np.array([-out[1], out[0]]) * wide / 2
    S.prism(kind, [at - side, at - side + out * deep, at + side + out * deep, at + side], foot, 0.1)
    S.buttress(at, out, [(deep, max(1, top * 0.5)), (deep * 0.6, top)], wide, kind)


def curtain(path, thick=2.0, kind="stone", step=5.5):
    """A castle wall with a walk behind its battlements, stepping up and down with the land. Each spot is (u, v, top, foot)."""
    line = [np.array(p, float) for p in path]
    left, right = [], []
    for i, p in enumerate(line):
        d = sum((q / np.hypot(*q) for q in ([line[i][:2] - line[i - 1][:2]] if i else []) + ([line[i + 1][:2] - line[i][:2]] if i + 1 < len(line) else [])), np.zeros(2))
        n = np.array([-d[1], d[0]]) / np.hypot(*d) * thick / 2
        left.append(p[:2] + n)
        right.append(p[:2] - n)
    for i in range(len(line) - 1):
        k = max(1, round(np.hypot(*(line[i + 1][:2] - line[i][:2])) / step))
        for j in range(k):
            f, g, m = j / k, (j + 1) / k, (j + 0.5) / k
            mix = lambda s, t: s[i] * (1 - t) + s[i + 1] * t
            top, foot = mix([p[2] for p in line], m), min(mix([p[3] for p in line], f), mix([p[3] for p in line], g)) - 1.5
            a, b, c, d = mix(right, f), mix(right, g), mix(left, g), mix(left, f)
            S.prism(kind, [a, b, c, d], foot, top)
            for p, q in ((a, b), (c, d)):
                S.parapet(p, q, top, top + 1.2, 0.4, notch=1.8, kind=kind)


house = [(2.2, 1.3, 1.5, 2, point), (6.6, 1.5, 1.9, 2, point), (11.2, 1.3, 1.2, 2, square)]
river = [(-1.6, 0.9, 1.0, 1, point), (2.4, 1.5, 1.7, 2, point), (6.8, 1.7, 2.1, 3, point), (11.4, 1.4, 1.2, 2, square)]
slits = lambda *zs: (lambda long: [point(long / 2, z, 0.3, 1.3, hood=False) for z in zs])

# The long north-east range, with the library over the yard.
block([(-88.5, 33.4), (-66, 32), (-30, 32.6), (-29, 35), (-15, 35.5), (-15, 36), (-3, 36), (-3, 48.6), (-16.5, 49), (-17.2, 45.8), (-40, 45.4), (-56, 45), (-84, 44.4), (-88.5, 44.2)], -2.5, 15,
      windows={0: house, 1: house, 3: house, 7: river, 9: river, 10: river, 11: river}, bands=(5.9, 10.4), bare=(2, 4, 5, 6, 8, 12, 13))
block([(-71, 27.6), (-66.2, 27.4), (-66, 33), (-70.8, 33)], -0.5, 15.6, windows={0: [(6.4, 2.0, 2.2, 3, point), (11.2, 1.6, 1.3, 2, point)], 1: slits(3, 8), 3: slits(3, 8)}, bands=(5.9, 10.4), bare=(2,))
S.wall((-70.2, 27.35), (-67.0, 27.25), -0.5, 5.2, [point(1.6, 0.9, 2.0, 2.0, door=True)], strings=[(5.1, 0.25, 0.2)])
for u, v, hi in ((-55, 45.6, 16.8), (-43.5, 44.9, 19), (-22, 46.2, 17.5), (-31, 45.6, 17), (-68, 44.9, 16.6), (-76, 44.8, 16.4)):
    block([(u - 1.3, v - 0.6), (u + 1.3, v - 0.6), (u + 1.3, v + 1.2), (u - 1.3, v + 1.2)], -2.5, hi, 0.8, {2: slits(3, 7.5, 12)}, bands=(5.9, 10.4), notch=0.9)
for u, v in ((-60.5, 37.4), (-52, 38.5), (-38, 38.5), (-26, 40), (-15, 41), (-75, 38.5), (-31.8, 33.4), (-47, 33.2)):
    chimney(u, v, 14, 18.2, 1.9, 0.9, 3)
# The tower at the end toward the keep, and the one over the river.
block([(-88.8, 41), (-82, 41), (-82, 48.4), (-88.8, 48.4)], -1.5, 21, windows={"all": [(3, 1.0, 1.3, 1, point), (8, 1.4, 1.7, 2, point), (16.4, 1.4, 1.8, 2, point)]}, bands=(6.6, 15.2))
turret(-86.2, 33.2, 1.7, -0.5, 18.3, slits=(4, 9, 14.6), bands=(5.9, 10.4, 15))
block([(-2.8, 36.6), (7.4, 36.6), (7.4, 47), (-2.8, 47)], -3, 19, windows={0: [(16, 1.5, 1.7, 2, point)], 1: [*river, (16, 1.6, 1.6, 2, point)], 2: [*river, (16, 1.6, 1.6, 2, point)], 3: [(16, 1.5, 1.7, 2, point)]}, bands=(5.9, 10.4, 15.4))
turret(5.9, 45.6, 1.9, -3, 23, slits=(3, 8, 13, 19.6), bands=(5.9, 10.4, 15.4, 19))
for u, v in ((-2.6, 46.6), (-2.6, 37), (7.2, 37)):
    turret(u, v, 0.9, 15, 20.6, 0.7, 6)

# The south-east range, its porch tower on the yard, and the lower rooms behind it.
block([(-15.2, 22), (-1.2, 22), (-1.2, 36.4), (-15.2, 36.4)], -1, 16, windows={3: house}, bands=(5.9, 10.4), bare=(0, 1, 2))
block([(-1.4, 15.8), (8.7, 15.8), (8.7, 37), (-1.4, 37)], -3.5, 14.8, windows={1: river}, bands=(5.9, 10.4), bare=(0, 2, 3))
for u, v, hi in ((-10, 31.4, 21), (-1.6, 28.4, 19.6), (4, 20, 18), (4.5, 29, 18), (-9.4, 35, 18.6)):
    chimney(u, v, 14, hi, 1.9, 1.0, 3)
block([(-15.8, 11.4), (-5, 11.4), (-5, 22.4), (-15.8, 22.4)], -1, 20, windows={1: [(17, 1.5, 1.5, 2, point)], 2: [(17, 1.5, 1.5, 2, point)], 3: lambda long: [point(long / 2, 0.9, 2.6, 2.4, door=True), point(long / 2, 6.6, 2.6, 2.6, 3), *(point(x, 12, 1.4, 1.8, 2) for x in (3, 8)), *(point(x, 16.6, 1.4, 1.6, 2) for x in (3, 8))]}, bands=(5.9, 10.8, 15.6), bare=(0,))
for u, v, r, hi in ((-15.8, 11.6, 1.5, 22), (-15.8, 22.2, 1.5, 21.4), (-9.8, 21.8, 1.3, 24.4), (-9.6, 11.8, 1.1, 22.6), (-5, 22, 0.9, 21.6)):
    turret(u, v, r, -1 if u < -15 else 15, hi, 0.8, slits=(3, 8, 13, 18) if u < -15 else (), bands=(5.9, 10.8, 15.6, 19.8) if u < -15 else (19.8,))
block([(-15, 1.4), (-5, 1.4), (-5, 11.6), (-15, 11.6)], -1, 16, windows={3: house, 0: house}, bands=(5.9, 10.4), bare=(1, 2))
# The dining room, once the chapel, with its great window over the town.
S.wall((-5, 3.4), (20.4, 3.4), -8, 18.2, [*rows(25.4, [(9.4, 2.0, 4.2, 3, point), (3.2, 1.3, 1.6, 2, point)], 4.6, 9.8)], strings=[(8.4, 0.3, 0.2), (18, 0.3, 0.22)])
S.wall((20.4, 12.8), (-5, 12.8), -8, 18.2, [*rows(25.4, [(10.2, 1.8, 3.6, 2, point)], 4.6, 5)], strings=[(18, 0.3, 0.22)])
S.wall((20.4, 3.4), (20.4, 12.8), -10, 18.2, [point(4.7, 7.6, 4.4, 5.0, 5), point(2.6, 1.0, 1.2, 1.7), point(6.8, 1.0, 1.2, 1.7), point(4.7, 19, 0.9, 0.8)], gable=22.9, strings=[(6.4, 0.3, 0.24)], deep=0.7)
S.wall((-5, 12.8), (-5, 3.4), 10, 18.2, gable=22.9)
S.ridge((-5, 8.1), (20.1, 8.1), 4.6, 18.2, 22.6, "lead")
for a, b in (((-5, 3.4), (20.4, 3.4)), ((20.4, 12.8), (-5, 12.8))):
    S.parapet(a, b, 18.1, 19.2, 0.4, notch=1.7)
turret(20, 13.8, 1.5, -10, 21.6, slits=(2, 8, 14, 19), bands=(6.4, 12, 18))
turret(20.2, 3.2, 1.6, -10, 23.6, slits=(2, 8, 14, 20), bands=(6.4, 12, 18, 21))
for u in (-0.4, 4.2, 9.6, 14.6):
    pier((u, 3.4), (0, -1), -8, 15.5)
block([(8.6, 12.6), (18.4, 12.6), (18.4, 16), (8.6, 16)], -6, 18, windows={2: [(3, 1.2, 1.6, 2, point), (9, 1.4, 2.2, 2, point)]}, bands=(8.4,), bare=(0, 3))
chimney(9.4, 14, 17, 22.6, 1.5, 1.2, 3)

# The south corner: a cross range and the great round tower of the drawing room.
block([(-6, -12), (9.6, -12), (9.6, 3.6), (-6, 3.6)], -10, 16.4, windows={1: river, 0: river}, bands=(5.9, 10.4), bare=(2, 3))
for u, v in ((3.4, -5.6), (-1, 0)):
    chimney(u, v, 15.5, 19.6, 1.8, 1.0, 3)
turret(-4.4, -13.2, 1.7, -8, 21.4, slits=(2, 8, 13, 18), bands=(5.9, 10.4, 16))
ring = octagon(11.6, -12.2, 7.1, 16)
block(ring, -13.5, 26.4, 1.4, {k: (lambda long: [point(long / 2, z, 1.2, t, 1, hood=k % 4 == 0) for z, t in ((-3, 1.2), (2.6, 1.8), (8.2, 2.2), (14.2, 1.8), (20, 1.8))]) for k in range(8, 24, 2)} | {k - 16: (lambda long: [point(long / 2, z, 1.2, t) for z, t in ((-3, 1.2), (2.6, 1.8), (8.2, 2.2), (14.2, 1.8), (20, 1.8))]) for k in range(16, 20, 2)}, bands=(-4.2, 1.6, 7, 13, 19, 25), notch=1.4)
turret(4.6, -12.4, 2.0, -9, 30.4, slits=(3, 9, 15, 21, 27), bands=(13, 19, 25.4, 29.6))

# The Barons' Hall, with its row of tall windows and the porch on the yard.
A, B = np.array([-44.6, -14.4]), np.array([-4.2, -6.6])
d = (B - A) / np.hypot(*(B - A))
n = np.array([-d[1], d[0]])
long = float(np.hypot(*(B - A)))
out0, out1, in0, in1 = A - n * 8, B - n * 8, A + n * 8, B + n * 8
S.wall(out0, out1, -9, 17, [*(point(x, 6.4, 2.8, 5.0, 3, transoms=(0.5,)) for x in np.linspace(6, long - 7, 6)), *(point(x, -2, 1.2, 1.5) for x in np.linspace(6, long - 7, 6))], strings=[(5.2, 0.32, 0.24), (16.8, 0.32, 0.24)], deep=0.8)
S.wall(in1, in0, -1, 17, [*(point(x, 7.2, 2.6, 4.2, 3, transoms=(0.5,)) for x in np.linspace(18, long - 6, 4)), *(point(x, 1.8, 1.2, 1.6, 2) for x in np.linspace(18, long - 6, 4))], strings=[(5.9, 0.32, 0.24), (16.8, 0.32, 0.24)], deep=0.8)
S.wall(out1, in1, 10, 17, gable=22)
S.wall(in0, out0, 10, 17, [point(8, 17.4, 1.2, 1.2)], gable=22)
S.ridge(A, B, 7.6, 17, 21.7, "slate", rolls=0)
for a, b in ((out0, out1), (in1, in0)):
    S.parapet(a, b, 16.9, 18.1, 0.45, notch=1.7)
for x in np.linspace(6, long - 7, 6)[:-1] + (long - 13) / 10:
    pier(out0 + d * x, -n, -9, 15.8, 1.4, 1.4)
for x in np.linspace(18, long - 6, 4)[:-1] + (long - 24) / 6:
    pier(in1 - d * x, n, -1, 15.8, 1.3, 1.0)
u, v = A + d * long * 0.55
S.block("wood", u - 0.7, v - 0.7, u + 0.7, v + 0.7, 21, 23.4)
S.cone("lead", octagon(u, v, 1.1), 23.4, (u, v, 26.4))
block([(-24.4, -3.4), (-14.4, -1.4), (-15, 2.0), (-25, 0.2)], -0.8, 16.6, windows={2: lambda long: [point(long / 2, 0.9, 2.4, 2.2, door=True), point(long / 2, 6.6, 2.4, 2.6, 3), point(2.2, 11.8, 1.2, 1.6, 2), point(long - 2.2, 11.8, 1.2, 1.6, 2)], 1: slits(3, 8, 12), 3: slits(3, 8, 12)}, bands=(5.9, 10.4), bare=(0,))
turret(-42.6, -7.4, 1.8, -1, 22.4, slits=(3, 8, 13, 19), bands=(5.9, 10.4, 16.6))

# The rooms between the hall and the chapel, and the lower range on to the gatehouse.
block([(-53.4, -23), (-44, -21.4), (-41, -3.6), (-53.8, -5.6)], -4, 15.6, windows={2: house, 0: river}, bands=(5.9, 10.4), bare=(1,))
turret(-53, -5.4, 1.4, -1, 18, slits=(3, 8, 13), bands=(5.9, 10.4, 15.4))
block([(-82, -23.6), (-54, -26.2), (-52.4, -10.2), (-80, -13.8)], -4.5, 12, windows={0: [(-0.6, 1.0, 1.2, 1, point), (3.2, 1.6, 2.0, 2, point), (7.8, 1.6, 1.8, 2, point)], 2: [(1.8, 1.4, 1.8, 2, point), (6.6, 1.6, 2.4, 2, point)]}, bands=(2.2, 6.4), bare=(1, 3))
for u, v in ((-70.4, -21), (-63, -14), (-75, -17)):
    chimney(u, v, 11.4, 15.8, 1.6, 0.9, 2)
# The tall round tower toward the town, with its stair turret.
block(octagon(-46.8, -28.8, 6.2, 14), -8, 24.4, 1.4, {k: (lambda long: [point(long / 2, z, 1.2, t, 1) for z, t in ((-2, 1.2), (3.2, 1.8), (8.6, 2.2), (14.4, 1.8), (19.4, 1.6))]) for k in (6, 8, 10, 12)}, bands=(-3.4, 2, 7.4, 13, 18.4, 23.2), notch=1.4)
turret(-42.4, -24, 2.3, -6, 31.4, slits=(3, 9, 15, 21, 27.4), bands=(7.4, 13, 18.4, 23.2, 26.6, 30.6))
# The terrace below the hall.
block([(-22.4, -30), (-13, -27.6), (-13.8, -20), (-24.6, -22)], -9, 6, 1.0, windows={0: [(-1.2, 1.4, 1.8, 2, point)], 3: [(-1.2, 1.4, 1.8, 2, point)]}, kind="stone", bare=(1, 2))
block([(-13, -27.4), (-1.6, -24.6), (-2.6, -16.4), (-14.4, -18.6)], -9, 11, 1.0, windows={0: [(-2, 1.4, 1.8, 2, point), (5.6, 1.6, 2, 2, point)]}, bands=(4,), bare=(1, 2))
block([(-1.6, -25), (6.6, -23), (5.8, -17), (-2.6, -18.6)], -11, 5.2, 1.0, windows={0: [(-2, 1.4, 1.8, 2, point)], 1: [(-2, 1.4, 1.8, 2, point)]}, kind="stone", bare=(2, 3))
curtain([(-20.5, -30, -3.5, -7), (-20, -34.5, -3.5, -8), (-11.6, -32.6, -3.5, -8), (-10, -36, -3.5, -9), (-4, -39, -3.5, -10), (2, -37, -3.5, -11), (5, -31, -3.5, -11), (6.2, -24, -3.5, -11)], 0.9)

# The gatehouse of the first castle, with its later top.
block([(-95.6, -14.6), (-83.6, -23), (-79, -15.2), (-90.4, -8)], -2.5, 18, 1.2, {0: lambda long: [point(long / 2, 0.8, 3.0, 2.4, door=True), point(long / 2, 8, 1.6, 2, 2), point(4, 13.4, 1.0, 1.7), point(long - 4, 13.4, 1.0, 1.7)], 2: lambda long: [point(long / 2, 1.2, 3.0, 2.4, door=True), point(long / 2, 8, 1.6, 2, 2), point(4, 13.4, 1.0, 1.7), point(long - 4, 13.4, 1.0, 1.7)], 1: slits(5, 13), 3: slits(5, 13)}, "stone", (6.6, 12.4))
turret(-94.6, -14, 1.7, -2, 22.4, kind="stone", slits=(5, 10, 15, 19.6), bands=(12.4, 17.8))
turret(-84.4, -21.6, 1.9, -2, 22.2, kind="stone", slits=(5, 10, 15, 19.6), bands=(12.4, 17.8))
turret(-84.6, -17.4, 1.3, 16, 22.8, 0.7, kind="stone", bands=(21,))
# The barbican: two towers, and a passage between walls.
for ring, plain in (([(-107, -30), (-102.6, -34), (-98.6, -29.4), (-103, -25.6)], 2), ([(-100.4, -36.6), (-96, -40.6), (-91.6, -36.2), (-96, -32.4)], 2)):
    block(ring, -7, 12.6, 1.2, {"all": slits(-1, 4.4, 9)}, "stone", (3.4, 8.4))
S.prism("lead", [(-101, -31.5), (-97.6, -34.8), (-87, -22.4), (-92.4, -17.4)], 9.2, 9.6)
S.wall((-102, -32.4), (-98.4, -35.8), -6, 10, [point(2.5, 0.2, 2.8, 2.6, door=True), point(2.5, 7, 0.9, 1.1)], kind="stone", deep=1.2)
S.parapet((-102, -32.4), (-98.4, -35.8), 10, 11.2, 0.5, notch=1.6, kind="stone")
for a, b in (((-97.4, -35.2), (-86.4, -22.6)), ((-92.8, -17.2), (-101.4, -30.8))):
    S.wall(a, b, -6, 10.6, [point(5, 6, 0.3, 1.2, hood=False), point(11, 6, 0.3, 1.2, hood=False)], kind="stone")
    S.parapet(a, b, 10.6, 11.7, 0.45, notch=1.7, kind="stone")
turret(-90.6, -28.6, 1.3, -5, 13.2, kind="stone", slits=(3, 8))
turret(-97, -23.4, 1.2, -5, 10.6, kind="stone", slits=(3, 8))
# The bridge over the ditch.
S.prism("stone", [(-103.6, -33.4), (-100, -36.8), (-115, -49), (-118, -45.8)], -7, 0.3)
for a, b in (((-117.6, -45.6), (-103.4, -33.2)), ((-100, -37), (-114.8, -49.2))):
    S.parapet(a, b, 0.2, 1.5, 0.4, kind="stone")

# The keep: a round shell on top of the mound, with flat buttresses, its well tower and the stair tower.
c, m = (-139.4, 2.6), 40
wall = lambda r, k: (c[0] + r * math.cos(2 * math.pi * k / m), c[1] + r * math.sin(2 * math.pi * k / m))
for k in range(m):
    S.wall(wall(12.2, k), wall(12.2, k + 1), 14.5, 26.4, [point(0.95, 21.4, 0.8, 1.2, hood=False)] if k % 5 == 2 else [], kind="stone", strings=[(26.2, 0.26, 0.18)])
    S.wall(wall(9.4, k + 1), wall(9.4, k), 18.5, 26.4, [point(0.74, 20, 0.7, 1.4, hood=False)] if k % 5 == 2 else [], kind="stone")
    S.parapet(wall(12.2, k), wall(12.2, k + 1), 26.3, 27.9, 0.6, notch=1.9, kind="stone")
    S.quad("stone", (*wall(9.4, k), 26.4), (*wall(12.2, k), 26.4), (*wall(12.2, k + 1), 26.4), (*wall(9.4, k + 1), 26.4))
    if k % 4 == 0:
        a = 2 * math.pi * k / m
        o, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        p = np.array(c) + o * 12.0
        S.prism("ashlar", [p - t * 0.9, p + o * 0.65 - t * 0.9, p + o * 0.65 + t * 0.9, p + t * 0.9], 14.5, 24.8)
block([(-128.6, -3.2), (-120.8, -3.4), (-120.8, 5.2), (-128.6, 6.8)], 12, 31, 1.3, {1: lambda long: [point(long / 2, 26, 1.4, 1.8, 2), point(long / 2, 20.4, 0.5, 1.4, hood=False)], 0: slits(27), 2: slits(20, 27), 3: slits(28)}, "stone", (24.6,))
turret(-122, -2.6, 1.3, 13, 32.6, kind="stone", slits=(20, 26), bands=(24.6, 30.8))
block([(-129.4, -5.6), (-125.4, -9.4), (-120.4, -6), (-121.4, -2.6), (-128.4, -2.6)], 11, 25, 1.2, {1: lambda long: [point(long / 2, 15.4, 1.5, 1.8, door=True), point(long / 2, 20.6, 1.0, 1.6)], 0: slits(20)}, "stone", (19.4,), bare=(3, 4))

# The walls that climb the mound from the gatehouse and from Bevis Tower.
curtain([(-95.4, -12.4, 12.4, 1), (-101, -11.4, 10.6, 3), (-109, -8.2, 11.4, 7), (-114, -5.8, 14.4, 10), (-120.6, -3.6, 17.4, 14)], 2.4)
curtain([(-151, -4.4, 20, 15.4), (-156, -6.2, 16.8, 12), (-161, -8.6, 13.4, 9), (-166, -10.8, 12, 5), (-171, -13, 12, 2.6)], 2.2)
block([(-181.4, -17), (-172, -14.6), (-171, -10.6), (-179.6, -12.2)], -1, 12, 1.1, {"all": slits(4, 8)}, "stone")
curtain([(-180, -15, 10.6, 1.6), (-185.4, -18.4, 11, 4)], 2.0)
# Bevis Tower.
block([(-191.6, -28.4), (-184, -27.4), (-183.6, -19.2), (-191.4, -19.2)], 0, 21, 1.3, {0: [(6.4, 0.9, 1.5, 1, point), (12, 1.3, 1.8, 2, point), (16.8, 1.3, 1.8, 2, point)], 1: [(6.4, 0.9, 1.5, 1, point), (12, 1.3, 1.8, 2, point), (16.8, 1.3, 1.8, 2, point)], 2: [(12, 1.3, 1.8, 2, point), (16.8, 1.3, 1.8, 2, point)]}, "stone", (10.8, 15.8), bare=(3,))
turret(-191, -20.4, 1.7, 5, 24.4, kind="stone", slits=(12, 17, 21.6), bands=(15.8, 20.8))
turret(-189.6, -28.6, 1.5, 0, 22, kind="stone", slits=(6, 12, 17), bands=(10.8, 15.8, 20.8))
turret(-183.8, -26.8, 1.5, 0, 22.6, kind="stone", slits=(6, 12, 17), bands=(10.8, 15.8, 20.8))
# Around the outer bailey.
curtain([(-192.6, -20.4, 18.4, 8), (-201, -20.6, 19, 9), (-212, -20.6, 18.6, 10), (-222, -19.6, 18.6, 10.4), (-233, -17.4, 19, 11), (-240, -13.6, 18, 11), (-250, -7.4, 19, 12), (-258, -1.4, 19.6, 13), (-265, 4.6, 21, 14), (-268.4, 9, 21, 14), (-269.6, 16, 21, 14), (-269.8, 28, 21, 14), (-268.6, 40, 20, 13), (-263, 48.6, 16, 11), (-255, 52.4, 12.6, 9), (-245, 53.4, 11.4, 8), (-232, 53.6, 11, 7), (-220, 53.4, 11.4, 6), (-200, 53, 11.4, 6), (-182, 52.4, 10.6, 5), (-166, 51.6, 12, 4), (-150, 50.8, 10.8, 4), (-130, 50.2, 11, 3), (-119, 48.6, 11.6, 3), (-107.6, 44.2, 10.4, 3), (-88.4, 43.6, 10.4, 2)], 2.0)
block([(-241, -20.6), (-235.6, -21.6), (-233.6, -16), (-239, -14.6)], 6, 21.4, 1.2, {"all": slits(13, 18)}, "stone", (20,))
block([(-272.4, 3.6), (-267.8, 0.6), (-263, 6), (-267.4, 10)], 10, 26, 1.2, {"all": slits(17, 22)}, "stone", (20.6,))
block([(-275.4, 40.4), (-270.4, 37.6), (-265.8, 43), (-270.8, 47)], 9, 23, 1.2, {"all": slits(15, 19.6)}, "stone", (20,))
block([(-226, 53), (-217, 53), (-217, 59.4), (-226, 59.4)], 3, 15, 1.1, {"all": slits(7.6, 12)}, "stone", (11,))

# Everything so far is around the middle of the scan. The model itself starts from the lawn in the quadrangle.
LAWN = np.array([-50, 15, 1.0])
for kind in S.faces:
    S.faces[kind] = [np.asarray(t, float) - LAWN for t in S.faces[kind]]
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
