"""Pevensey Castle: the walls of a Roman shore fort from about 290, and in its south-east corner the inner castle that the Normans and Peter of Savoy built, with three great drum towers, a broken gatehouse and the lumps of its keep.
Every line, height and break comes from the national laser scan. The bands of red tile, the slits and the arches follow openly licensed photos on Wikimedia Commons.

u runs east and v north, in meters from 50.8193, 0.3330. Heights in the lists are above the sea.
"""
import math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from gothic import Stone, polygons
from ruins import Ruins

HUNG = (0, 110)  # Low ground outside the north wall. The model hangs from here, because nothing may stand lower than its own spot.
SEA = 4.8  # The ground there.
S = Stone()
COLORS = {"stone": "#a89c83", "ashlar": "#b8ab8c", "brick": "#97664f", "wood": "#7d6b53", "metal": "#3d3f3e"}
rough = np.random.default_rng(290)


def slit(at, sill, tall=1.7, wide=0.22):
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", stone="ashlar", hood=False)


def mitred(line, half):
    """The points of a line moved to its right and to its left, so walls meet at their corners."""
    p = np.array(line, float)
    d = np.diff(p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.hypot(*d.T)[:, None]
    out = []
    for i in range(len(p)):
        a, b = n[max(i - 1, 0)], n[min(i, len(n) - 1)]
        m = (a + b) / np.linalg.norm(a + b)
        out.append(m * half / max(m @ a, 0.5))
    return p + out, p - out


def rampart(points, thick, foot, worn=0.4, step=1.7, bands=(), kind="stone"):
    """A broken wall along (u, v, height above the sea), seen from outside on its right. `foot` is the ground outside, and `bands` say how far above it the red tiles run."""
    points = np.array(points, float)
    legs = np.hypot(*np.diff(points[:, :2], axis=0).T)
    along = np.concatenate([[0], np.cumsum(legs)])
    at = np.unique(np.concatenate([np.linspace(0, along[-1], max(2, int(along[-1] / step)) + 1), along]))
    at = at[np.concatenate([[True], np.diff(at) > 0.25])]
    line = np.stack([np.interp(at, along, points[:, k]) for k in (0, 1)], 1)
    top = np.interp(at, along, points[:, 2]) - SEA
    # The outer edge has lost more of its facing than the core behind it.
    outer, inner = mitred(line, thick / 2)
    high = lambda: top + (rough.random(len(at)) - 0.6) * worn * 2
    zo, zi, zm = high() - 0.25, high() - 0.15, high() + 0.2
    low = np.interp(at, [0, along[-1]], foot) - SEA - 1.6 if isinstance(foot, (tuple, list)) else np.full(len(at), foot - SEA - 1.6)
    mid = (outer + inner) / 2 + (rough.random((len(at), 2)) - 0.5) * thick * 0.25
    q = lambda p, z, i: (*p[i], z[i])
    for i in range(len(at) - 1):
        j = i + 1
        S.quad(kind, q(outer, low, i), q(outer, low, j), q(outer, zo, j), q(outer, zo, i))
        S.quad(kind, q(inner, low, j), q(inner, low, i), q(inner, zi, i), q(inner, zi, j))
        S.quad(kind, q(outer, zo, i), q(outer, zo, j), q(mid, zm, j), q(mid, zm, i))
        S.quad(kind, q(mid, zm, i), q(mid, zm, j), q(inner, zi, j), q(inner, zi, i))
        for band in bands:
            z = low[i] + 1.6 + band
            if z + 0.6 < min(zo[i], zo[j]):
                e = (outer[j] - outer[i]) / np.linalg.norm(outer[j] - outer[i])
                o = np.array([e[1], -e[0]]) * 0.03
                a, b = outer[i] + o, outer[j] + o
                S.quad("brick", (*a, z), (*b, z), (*b, z + 0.2), (*a, z + 0.2))
    for i, s in ((0, 1), (len(at) - 1, -1)):
        ring = [q(outer, low, i), q(outer, zo, i), q(mid, zm, i), q(inner, zi, i), q(inner, low, i)][::s]
        for a, b in zip(ring[1:], ring[2:]):
            S.tri(kind, ring[0], a, b)


def bastion(u, v, facing, r, top, foot, bands=()):
    """A solid Roman tower that stands out from the wall like a D."""
    m, t = 14, math.radians(facing)
    z0, long = foot - SEA - 1.6, r * 1.5
    d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
    c = np.array([u, v], float)
    ring = [c - n * r - d * long] + [c + d * r * math.cos(a) + n * r * math.sin(a) for a in np.linspace(-math.pi / 2, math.pi / 2, m)] + [c + n * r - d * long]
    z = [top - SEA - rough.random() * 0.8 for _ in ring]
    for i in range(len(ring) - 1):
        a, b = ring[i], ring[i + 1]
        S.quad("stone", (*a, z0), (*b, z0), (*b, z[i + 1]), (*a, z[i]))
        S.tri("stone", (*a, z[i]), (*b, z[i + 1]), (*(c - d * r * 0.4), top - SEA + 0.3))
        e = (b - a) / max(np.linalg.norm(b - a), 1e-6)
        o = np.array([e[1], -e[0]]) * 0.03
        for band in bands:
            h = z0 + 1.6 + band
            if h + 0.6 < min(z[i], z[i + 1]):
                S.quad("brick", (*(a + o), h), (*(b + o), h), (*(b + o), h + 0.2), (*(a + o), h + 0.2))
    S.quad("stone", (*ring[-1], z0), (*ring[0], z0), (*ring[0], z[0]), (*ring[-1], z[-1]))


def drum(u, v, r, tops, floor, foot, slits, thick=2.1):
    """A round tower, hollow inside. `tops` are its heights all the way round, from the east and against the clock."""
    m = 26
    turn = lambda k: 2 * math.pi * k / m
    ring = lambda q, k: (u + q * math.cos(turn(k)), v + q * math.sin(turn(k)))
    high = [float(np.interp(k / m * len(tops), range(len(tops) + 1), [*tops, tops[0]])) - SEA - rough.random() * 0.35 for k in range(m)]
    z0 = foot - SEA - 1.6
    for k in range(m):
        a, b, ha, hb = ring(r, k), ring(r, k + 1), high[k], high[(k + 1) % m]
        long = math.dist(a, b)
        cuts = [slit(long / 2, z - SEA) for turnto, z in slits if abs((math.degrees(turn(k + 0.5)) - turnto + 180) % 360 - 180) < 180 / m and z - SEA + 2.2 < min(ha, hb)]
        S.wall(a, b, z0, 0, cuts, kind="stone", deep=0.7, gable=[(long, hb), (0, ha)])
        c, d = ring(r - thick, k), ring(r - thick, k + 1)
        S.quad("stone", (*d, floor - SEA - 0.3), (*c, floor - SEA - 0.3), (*c, ha - 0.15), (*d, hb - 0.15))
        S.quad("stone", (*a, ha), (*b, hb), (*d, hb - 0.15), (*c, ha - 0.15))
    # Its foot spreads out toward the moat, with a line of smooth stone above.
    S.turned([(r + 1.5, z0), (r + 1.0, foot - SEA + 0.6), (r + 0.02, foot - SEA + 3.4)], "stone", m, (u, v))
    S.turned([(r, foot - SEA + 3.3), (r + 0.16, foot - SEA + 3.45), (r + 0.16, foot - SEA + 3.65), (r, foot - SEA + 3.8)], "ashlar", m, (u, v))
    S.turned([(r - thick + 0.05, floor - SEA), (0, floor - SEA)], "stone", m, (u, v))


LETTERS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def lump(rows, west, north, foot, cut=None, most=99):
    """Broken masonry from rows of letters: one a meter, each a height in steps of 0.35 m from 9 m above the sea. `cut` is a passage to leave open, and what stands above `most` is drawn as walls instead."""
    cells = {(west + i, north - j): 9 + 0.35 * LETTERS.index(c) for j, row in enumerate(rows) for i, c in enumerate(row) if c != "."}
    cells = {k: z if z < most else 14.6 for k, z in cells.items()}
    shape = unary_union([box(u, v - 1, u + 1, v) for u, v in cells]).buffer(0.01)
    shape = shape.buffer(-0.45).buffer(0.75).buffer(-0.35).simplify(0.22)
    if cut is not None:
        shape = shape.difference(cut)
    spots = np.array([(u + 0.5, v - 0.5) for u, v in cells])
    highs = np.array(list(cells.values()))

    def up(p):
        far = np.hypot(*(spots - p).T)
        near = np.argsort(far)[:4]
        w = 1 / (far[near] + 0.15) ** 2
        return float((highs[near] * w).sum() / w.sum()) - SEA

    for part in polygons(shape):
        if part.area < 1.2:
            continue
        part = shapely.geometry.polygon.orient(part.segmentize(1.6))
        height = {}
        z = lambda p: height.setdefault((round(p[0], 3), round(p[1], 3)), up(p) + (rough.random() - 0.5) * 0.35)
        inside = [q + (rough.random(2) - 0.5) * 0.5 for q in spots if part.contains(shapely.Point(q)) and part.exterior.distance(shapely.Point(q)) > 0.75]
        edge = np.concatenate([np.asarray(r.coords)[:-1] for r in (part.exterior, *part.interiors)])
        net = shapely.delaunay_triangles(shapely.MultiPoint([*map(tuple, edge), *map(tuple, inside)]))
        for t in net.geoms:
            if part.contains(t.representative_point()):
                c = np.asarray(t.exterior.coords)[:3]
                c = c if shapely.LinearRing(c).is_ccw else c[::-1]
                S.tri("stone", *[(*p, z(p)) for p in c])
        for r in (part.exterior, *part.interiors):
            c = np.asarray(r.coords)
            for a, b in zip(c, c[1:]):
                S.quad("stone", (*a, foot - SEA - 1.2), (*b, foot - SEA - 1.2), (*b, z(b)), (*a, z(a)))


# The Roman wall, still up to 7 m high and more than 3 m thick. Three lines of red tile hold its facing together.
TILES = (1.7, 4.1, 6.3)
rampart([(119.5, 6, 13.2), (126, 19, 13.6), (129.4, 26.4, 12.5), (132.6, 41.9, 14.7), (133.5, 61.8, 16.7), (131.4, 73.6, 16.6), (127.3, 85, 16.8), (119.1, 93.9, 16.3), (109.8, 101.2, 15.2), (102.9, 105.2, 16.1), (92.3, 109.4, 14.8), (76.6, 112.4, 15.3), (61.3, 108, 13.6), (46.9, 101.1, 12.5), (32.3, 94.7, 12.7), (21.8, 89.4, 12.1), (7.2, 82.6, 12.1), (-10, 72.5, 11.6), (-14, 70, 8.0)], 3.3, (8.6, 4.8), bands=TILES)
rampart([(-68, 34.8, 8.4), (-69.9, 33.6, 11.1), (-79.9, 27.2, 12.2), (-92.3, 17.3, 11.9), (-104.8, 7.5, 13.1), (-115, -4.7, 12.4), (-122.9, -18.1, 12.1), (-126, -33.4, 14.4), (-126, -45.2, 12.2), (-123.5, -56.8, 12.3), (-121.8, -64.6, 14.3), (-119.1, -75.9, 16.2), (-114.4, -86.6, 15.4), (-109.5, -97.5, 16.5)], 3.3, (5.0, 8.4), bands=TILES)
rampart([(-101.5, -107, 16.4), (-91.7, -110.3, 15.7), (-83.2, -112.4, 16), (-78.8, -112.2, 13.6), (-76.5, -112, 9.2)], 3.3, 8.2, bands=TILES)
for u, v, facing, top, foot in ((134.6, 58.8, 0, 16.9, 9.0), (114.2, 99.4, 48, 16.0, 8.4), (75, 113, 92, 15.6, 6.8), (25.8, 93.6, 116, 12.9, 5.2), (-121.6, -10.6, 150, 12.9, 4.9), (-127.8, -41.8, 180, 14.2, 5.7), (-122.9, -68.8, 194, 16.0, 7.0)):
    bastion(u, v, facing, 2.8, top, foot, TILES)
# The west gate, between two larger towers.
bastion(-111.3, -98.0, 205, 3.6, 17.2, 8.4, TILES)
bastion(-102.4, -109.0, 205, 3.6, 17.0, 8.4, TILES)

# The inner castle: walls 2 m thick above the moat, and three drum towers with slits on each floor.
curtain = lambda points, foot: rampart(points, 2.1, foot, worn=0.22, step=2.2)
curtain([(100.2, 20.6, 20.3), (97.5, 20, 20.2), (80, 20, 20.3), (63.5, 19.5, 20.2)], 9.6)
curtain([(127.6, 16.6, 15.2), (126, 17, 17.5), (118, 18.2, 19.5), (108.6, 19.7, 23.5)], 9.4)
curtain([(56.2, 13.6, 20.2), (54.4, 6, 20.3), (50, -9, 20.1), (45.8, -22.4, 20.0)], 9.4)
curtain([(48.6, -41.6, 17.6), (55.6, -46, 19.0), (66.4, -52.6, 20.2)], 9.2)
curtain([(75, -55, 21), (87, -53.2, 20.4), (98.6, -50.4, 19.2), (110.8, -40.4, 18), (115.4, -32.4, 17.4)], 9.2)
drum(58.9, 18.7, 5.9, [24.5, 24.7, 24.6, 24.8, 24.7, 24.8, 24.7, 24.7, 24.5, 24.6, 24.1, 24.4], 20.3, 9.4, [(a, z) for a in (60, 118, 176, 234) for z in (12.0, 16.6, 21.0)])
drum(104.3, 23.6, 5.4, [24.9, 25.0, 25.1, 25.1, 25.1, 25.1, 25.0, 24.8, 20.6, 20.3, 23.9, 24.7], 17.8, 9.4, [(a, z) for a in (8, 58, 108, 158) for z in (12.0, 16.4, 20.8)])
drum(70.6, -57.2, 5.7, [22.0, 21.7, 21.6, 21.8, 23.8, 24.7, 24.8, 24.8, 24.9, 24.8, 24.4, 23.1], 17.3, 9.2, [(a, z) for a in (180, 232, 284, 336) for z in (11.8, 16.2, 20.4)])

GATE = """
........LUVN......
........PVUM......
.......ITVTL......
......JRWVSI......
KOTTSTVaZWQJ......
.efhgggebWQLJJ....
.orqpnlhcVPLJJ....
mttsqngeSNKII.....
morghWLIH.........
dofK..............
epkO......HH......
dqlcQMMMMOPPOJKI..
NieaYUSSSVTTRRRK..
LUWYUVUTUUTTSSSK..
.ILTNRTTSSSSSSSJ..
...KIKTSSSSSSSSI..
....HKSTSTSSSSSL..
...IOQSTTUURSSSQ..
..KQUVTTRQPMTQON..
..OUVUSOKI..KI....
.JQSQLKH..........
.HOOI.............
..J........LKK....
...........OPPMJJ.
...........MRROK..
...........KRTUQMK
............RVVVUS
.............UVWWV
.............JQVWW""".split()
# The gate passage, under a vault. Beside it stands what is left of a tower: two walls with holes where the windows were.
lump(GATE, 38, -18, 9.2, cut=box(41.5, -35.6, 54.5, -32.2), most=20.8)
R = Ruins(S, 1254, SEA, 9.0 - SEA - 1.4)
gap = lambda at, z, wide, tall: (at, z - SEA, wide, tall, 1, 1, "low")
R.wall((39.4, -23.0), (39.4, -30.6), [25.6, 27.6, 28.2, 28.4, 27.8, 26.6, 22.6], 1.9, [gap(2.5, 21.4, 1.5, 2.3), gap(5.6, 21.0, 1.1, 2.0), gap(3.4, 15.0, 1.7, 2.6)], worn=0.35, step=0.8)
R.wall((48.4, -23.8), (38.8, -23.8), [19.6, 21.4, 23.0, 25.4, 26.8, 27.8, 27.2], 1.9, [gap(6.3, 20.4, 1.3, 2.4), gap(3.2, 15.4, 1.2, 2.0)], worn=0.35, step=0.8)
R.wall((38.9, -30.2), (42.6, -31.4), [23.4, 22.6, 21.0, 20.2], 1.7, [], worn=0.3, step=0.7)
for a, b, deep in (((43.0, -31.9), (43.0, -35.9), 1), ((53.4, -35.9), (53.4, -31.9), 1)):
    S.wall(a, b, 12.2 - SEA, 19.1 - SEA, [dict(at=2.0, sill=13.2 - SEA, wide=3.0, spring=2.2, arch="round", stone="ashlar", hood=True, through=1.0)], kind="stone", deep=1.0)
S.prism("stone", [(43.0, -35.7), (53.4, -35.7), (53.4, -32.1), (43.0, -32.1)], 17.6 - SEA, 19.1 - SEA, bottom=True)

KEEP = """
................IJJJ.............
................KMLKJH...........
...............JMNNLKJ...........
...............LNOOMKJ...........
..............KMOPOMLK...........
..............MOPONMLH...........
.............JNOPOONM............
.............JNOOPPPM............
.........JK..KNOOPPOJ............
.........LM..LNOOOPOL............
.........NNK.LNOOPONLKJJ.........
........JNNLJMNOOPOMLLKJ.........
........JNNLKMNOOOOMMLLJ.........
........ILLLKMOOJKJILLLJ.........
...........JLNOO.................
.....JIJ...JLNON.................
...HKLLMKJIKMOPM.................
..JKMMMPPNMMNPPL.................
..LLNOPRSQPPPQPI.................
..LMPSTTTSRRRRP..................
..KMPTUUUTTTTSQ..................
..KMOSUUVVWWUTN..................
...LNOPVXXYXVN...................
.....HIKTWXXTK...................
........LSVVRJ..........H........
........KTVVQI.........IJJI......
........NTVXQI........IJKKJ......
.IIIKLNOTWZbSI......HLMLKKJ......
INOPQTTWXbccYMJ.....JPRPNMJ......
LNORTUYaccccbURPMK..KSUVUSOJ.....
LNOQSXcccccccZVUUTMKOTVVVUTQOMH..
LNOPTZccccccfeYXXWUTTUUUUUUUVVO..
KMNQSZccXZYehgcYXWVUUUUTTTTTVWS..
..JMLLWSJ.LTYbZYWVVUUUTTTTTTUWN..
.............KVVVUUUUTTTTTTTTTK..
.............JQUUUUUUTSQRRRRQO...
.............MSUUUUUUURK.MN......
............MSUUUUUUVSM..........
............NTUUUUUUUO...........
............NUUUUUUUSK...........
...........HLSUUUTUVO............
............HLNPSRUUL............
................MORR.............
................KNOL.............""".split()
lump(KEEP, 96, 10, 12.8)

# The low walls of the chapel in the courtyard are part of the lumps. The wooden bridge leads over the moat to the gate.
deck = lambda u: 13.2 + (u - 24) * 0.045 - SEA
for u in np.arange(24, 43.5, 2.2):
    e = min(u + 2.2, 43.4)
    S.prism("wood", [(u, -38.3), (e, -38.3), (e, -34.0), (u, -34.0)], deck(u) - 0.22, deck(u), bottom=True)
    for v in (-38.2, -34.1):
        S.block("wood", u - 0.07, v - 0.07, u + 0.07, v + 0.07, 8.2 - SEA, deck(u) + 1.15)
        for h in (0.55, 1.05):
            S.beam("wood", (u, v, deck(u) + h), (e, v, deck(e) + h), 0.05, 0.05)
S.faces = {kind: [tuple((x - HUNG[0], y - HUNG[1], z) for x, y, z in face) for face in faces] for kind, faces in S.faces.items()}
print(S.write(sys.argv[1], 0, COLORS), "triangles")
