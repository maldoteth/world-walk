"""Farnham Castle: the round keep with its broken gate tower, Bishop Fox's brick tower of the 1470s, and the bishops' palace around its courtyard. Plan and heights are measured in the national laser scan. Windows, brickwork and battlements follow openly licensed photos on Wikimedia Commons.

u runs along the south front, 24 degrees north of east, and v to its left, toward the keep. Heights are above the south lawn.
"""
import math, sys
import numpy as np
import shapely
from gothic import Stone, opening, polygons, triangles

S = Stone()
RUBBLE, PLINTH, FLINT, COPING = "masonry keep", "masonry plinth", "masonry palace", "masonry coping"
COLORS = {RUBBLE: "#a89f8a", PLINTH: "#6b665b", FLINT: "#b9b09a", COPING: "#8f8877", "ashlar": "#c3b797", "brick": "#7c4838", "brick patch": "#8a5644", "roof tile": "#714637", "slate": "#5f6266", "lead": "#8e9296",
          "plaster": "#dccda6", "paint": "#ece8dc", "timber": "#4a3b30", "wood": "#5b4836", "shingle roof": "#8f8676", "grass": "#6d8447", "glass": "#2d343a", "plaster dial": "#e6dfca"}
SPOT, GROUND, FOOT = (0.0, -46.0), 100.2 - 100, -1.5
rough = np.random.default_rng(1138)


# Openings

def sash(at, sill, wide=1.15, tall=1.9, **k):
    """A white sash window with small panes."""
    return dict(dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=3, sash=4, stone="paint", bar=0.1), **k)


def casement(at, sill, wide=1.2, tall=1.3, lights=2):
    """A low window with stone uprights."""
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=lights, sash=1, stone="ashlar", bar=0.16)


def front(a, b, low, high, windows, kind, edge="brick patch", rim=0.42, patches=(), **k):
    """A wall with brick around each window, and patches of brick where it was mended."""
    S.wall(a, b, low, high, windows, kind=kind, **k)
    if not edge:
        return
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    holes = shapely.union_all([opening(w) for w in windows]) if windows else shapely.Polygon()
    around = shapely.union_all([opening(w).buffer(rim, join_style=2) for w in windows if w.get("stone") != "ashlar" or w.get("mended")] + [shapely.box(*p) for p in patches])
    top = high if k.get("gable") is None else high
    for part in polygons(around.difference(holes).intersection(shapely.box(0.02, low, long - 0.02, top))):
        for t in triangles(part):
            t = t if shapely.LinearRing(t).is_ccw else t[::-1]
            S.tri(edge, *[(*(a + d * p[0] + n * 0.035), p[1]) for p in t])


def house(ring, eaves, top, kind, sides={}, hips=(0, 0), roof="roof tile", edge="brick patch", low=FOOT, over=0.3, skip=()):
    """A wing with four walls, counterclockwise, and a ridge from the middle of its last side to the middle of its second."""
    p = [np.array(q, float) for q in ring]
    for i in range(4):
        a, b = p[i], p[(i + 1) % 4]
        if i in skip:
            continue
        end = hips[1] if i == 1 else hips[0]
        gable = [(math.dist(a, b), eaves), (math.dist(a, b) / 2, top), (0, eaves)] if i in (1, 3) and not end else None
        windows, patches = sides.get(i, ((), ()))
        front(a, b, low, eaves, windows, kind, edge, patches=patches, **({"gable": gable} if gable else {}))
    r0, r1 = (p[3] + p[0]) / 2, (p[1] + p[2]) / 2
    along = (r1 - r0) / math.dist(r0, r1)
    across = np.array([along[1], -along[0]])
    half = abs(float((p[0] - r0) @ across))
    drop = (top - eaves) / half * over
    o0, o1 = (0 if hips[0] else over), (0 if hips[1] else over)
    k0, k1 = r0 + along * (hips[0] - o0), r1 - along * (hips[1] - o1)
    e0, e1 = hips[0] and over, hips[1] and over
    c = [p[0] + across * over - along * (o0 + e0), p[1] + across * over + along * (o1 + e1), p[2] - across * over + along * (o1 + e1), p[3] - across * over - along * (o0 + e0)]
    z = eaves - drop
    for t in (0.0, 0.16):
        S.quad(roof, (*c[0], z + t), (*c[1], z + t), (*k1, top + t), (*k0, top + t))
        S.quad(roof, (*c[2], z + t), (*c[3], z + t), (*k0, top + t), (*k1, top + t))
        if hips[1]:
            S.tri(roof, (*c[1], z + t), (*c[2], z + t), (*k1, top + t))
        if hips[0]:
            S.tri(roof, (*c[3], z + t), (*c[0], z + t), (*k0, top + t))
    for i, j in ((0, 1), (2, 3)) + (((1, 2),) if hips[1] else ()) + (((3, 0),) if hips[0] else ()):
        S.quad("timber", (*c[i], z), (*c[j], z), (*c[j], z + 0.16), (*c[i], z + 0.16))
    for q, k, w in ((c[1], k1, c[2]), (c[3], k0, c[0])):
        S.quad(roof, (*q, z), (*k, top), (*k, top + 0.16), (*q, z + 0.16))
        S.quad(roof, (*k, top), (*w, z), (*w, z + 0.16), (*k, top + 0.16))


def dormer(at, out, sill, wide=1.5, tall=1.25, deep=2.4, kind="paint"):
    """A small window with its own pointed roof, looking toward `out`."""
    o = np.array(out, float) / math.hypot(*out)
    s = np.array([-o[1], o[0]])
    at = np.array(at, float)
    a, b = at - s * wide / 2, at + s * wide / 2
    S.wall(a, b, sill - 0.5, sill + tall + 0.1, [dict(at=wide / 2, sill=sill, wide=wide - 0.3, spring=tall - 0.1, arch="flat", lights=2, sash=2, stone="paint", bar=0.1)], kind=kind, deep=0.12, gable=sill + tall + 0.1 + wide * 0.42)
    for p, q in ((b, b - o * deep), (a - o * deep, a)):
        S.quad("lead", (*p, sill - 0.5), (*q, sill - 0.5), (*q, sill + tall + 0.1), (*p, sill + tall + 0.1))
    crown, z = sill + tall + 0.24 + wide * 0.42, sill + tall + 0.02
    f, g = at + o * 0.18, at - o * deep
    w = s * (wide / 2 + 0.16)
    S.quad("roof tile", (*(f + w), z), (*(g + w), z), (*g, crown), (*f, crown))
    S.quad("roof tile", (*(g - w), z), (*(f - w), z), (*f, crown), (*g, crown))


def stack(u, v, low, top, wide=1.0, long=1.0, sides=4, pots=2):
    """A brick chimney with a wider head."""
    if sides == 4:
        ring = lambda k: [(u - long / 2 * k, v - wide / 2 * k), (u + long / 2 * k, v - wide / 2 * k), (u + long / 2 * k, v + wide / 2 * k), (u - long / 2 * k, v + wide / 2 * k)]
    else:
        ring = lambda k: [(u + wide / 2 * k * math.cos(2 * math.pi * i / sides), v + wide / 2 * k * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
    S.prism("brick", ring(1), low, top - 0.5)
    S.prism("brick", ring(1.2), top - 0.7, top - 0.45)
    S.prism("brick", ring(1.32), top - 0.45, top)
    for i in range(pots):
        x = u + (i - (pots - 1) / 2) * long / max(pots, 1) * 0.9
        S.turned([(0.16, top), (0.13, top + 0.45), (0.0, top + 0.45)], "roof tile", 8, (x, v))


def arches(a, b, z, kind="brick", step=0.62, deep=0.3, tall=0.9):
    """The row of small brackets under Bishop Fox's battlements."""
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    count = max(1, round(long / step))
    for i in range(count):
        m = a + d * long * (i + 0.5) / count
        for w, lo, hi, out in ((0.15, z, z + tall, deep), (0.12, z - tall * 0.45, z, deep * 0.55)):
            S.prism(kind, [m - d * w, m + d * w, m + d * w + n * out, m - d * w + n * out][::-1], lo, hi, bottom=True)


# The keep: a round wall on a sloping foot, filled up to its lawn. Corners, the height of the broken top, and the ground outside are from the scan.

RING = [(-26.5, 22.0, 17.4), (-25.0, 22.5, 17.7), (-21.5, 16.0, 17.5), (-18.5, 15.0, 17.6), (-17.5, 13.0, 17.6), (-14.5, 12.0, 17.6), (-14.0, 11.0, 17.6), (-7.0, 10.6, 17.9), (0.0, 10.5, 18.6), (4.0, 10.7, 20.2), (4.2, 11.2, 20.6), (8.3, 11.6, 21.0), (15.2, 19.2, 21.0),
        (16.5, 21.5, 20.6), (16.6, 23.5, 18.4), (17.0, 25.0, 16.8), (15.0, 26.5, 15.3), (14.5, 29.0, 15.2), (16.0, 32.0, 14.9), (18.5, 34.0, 15.4), (19.5, 37.5, 17.0), (21.5, 38.5, 16.5), (21.5, 41.5, 16.6), (19.0, 42.5, 16.7), (14.5, 50.0, 17.4), (12.5, 51.0, 17.4), (9.5, 54.5, 17.3),
        (4.0, 56.0, 17.2), (2.5, 58.0, 15.8), (0.5, 57.5, 15.5), (-1.5, 58.5, 16.2), (-4.0, 57.0, 17.5), (-6.5, 58.0, 17.2), (-9.5, 57.0, 17.5), (-13.0, 56.5, 17.7), (-15.5, 55.5, 17.8), (-18.5, 52.0, 17.5), (-21.5, 51.0, 17.5), (-25.0, 48.0, 16.8), (-29.0, 39.5, 16.8), (-28.5, 37.0, 17.3), (-29.5, 35.5, 16.6),
        (-28.5, 34.0, 17.4), (-29.0, 32.0, 17.2), (-28.0, 31.5, 17.2), (-28.0, 29.0, 17.3), (-30.0, 27.5, 18.0), (-30.0, 26.5, 18.0)]
LAWN = 15.9


def keep():
    p = np.array([r[:2] for r in RING])
    tops = np.array([r[2] for r in RING])
    count = len(p)
    normal = []
    for i in range(count):
        d = p[(i + 1) % count] - p[i - 1]
        normal.append(np.array([d[1], -d[0]]) / np.hypot(*d))
    normal = np.array(normal)
    inner = shapely.Polygon(p).buffer(-2.1, join_style=2)
    knee = 11.4
    for i in range(count):
        j = (i + 1) % count
        a, b = p[i], p[j]
        # The sloping foot, in rough courses.
        z0, z1, s0, s1 = FOOT + 3, knee, 1.9, 0.25
        for k in range(3):
            t0, t1 = k / 3, (k + 1) / 3
            o0, o1 = s0 + (s1 - s0) * t0, s0 + (s1 - s0) * t1
            h0, h1 = z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1
            S.quad(PLINTH, (*(a + normal[i] * o0), h0), (*(b + normal[j] * o0), h0), (*(b + normal[j] * o1), h1), (*(a + normal[i] * o1), h1))
        S.quad(COPING, (*(a + normal[i] * 0.25), knee), (*(b + normal[j] * 0.25), knee), (*b, knee + 0.3), (*a, knee + 0.3))
        # The wall above it, broken off at the top.
        long = math.dist(a, b)
        n = max(1, round(long / 0.9))
        d = (b - a) / long
        for k in range(n):
            q, r = a + d * long * k / n, b if k == n - 1 else a + d * long * (k + 1) / n
            m0, m1 = normal[i] + (normal[j] - normal[i]) * k / n, normal[i] + (normal[j] - normal[i]) * (k + 1) / n
            z = tops[i] + (tops[j] - tops[i]) * (k + 0.5) / n + (rough.random() - 0.5) * 0.45
            qi, ri = q - m0 * 1.7, r - m1 * 1.7
            S.quad(RUBBLE, (*q, knee + 0.25), (*r, knee + 0.25), (*r, z), (*q, z))
            S.quad(RUBBLE, (*q, z), (*r, z), (*ri, z - 0.15), (*qi, z - 0.15))
            S.quad(RUBBLE, (*ri, LAWN - 1.4), (*qi, LAWN - 1.4), (*qi, z - 0.15), (*ri, z - 0.15))
            for e, f, flip in ((q, qi, 1), (r, ri, 0)):
                c = [(*e, z - 0.6), (*e, z), (*f, z - 0.15), (*f, z - 0.75)]
                S.quad(RUBBLE, *(c if flip else c[::-1]))
    for part in polygons(shapely.Polygon(p - normal * 1.6)):
        for t in triangles(part.buffer(0)):
            t = t if shapely.LinearRing(t).is_ccw else t[::-1]
            S.tri("grass", *[(*q, LAWN) for q in t])
    # Flat strips of stone against the wall, on the side of the car park.
    for (x0, y0), (x1, y1), t in (((-14.0, 11.0), (-7.0, 10.6), 0.25), ((-14.0, 11.0), (-7.0, 10.6), 0.8), ((-25.0, 22.5), (-21.5, 16.0), 0.55), ((-29.0, 39.5), (-28.5, 37.0), 0.5), ((-25.0, 48.0), (-29.0, 39.5), 0.4), ((14.5, 50.0), (19.0, 42.5), 0.4), ((14.5, 50.0), (19.0, 42.5), 0.75)):
        a, b = np.array([x0, y0]), np.array([x1, y1])
        d = (b - a) / math.dist(a, b)
        n = np.array([d[1], -d[0]])
        n = n if n @ (a - np.array([-5.0, 34.0])) > 0 else -n
        m = a + (b - a) * t
        S.prism(COPING, [m - d * 0.6 - n * 0.2, m + d * 0.6 - n * 0.2, m + d * 0.6 + n * 0.42, m - d * 0.6 + n * 0.42], knee - 1.4, 15.6)


def gate():
    """The wall of the keep's gate tower, which still stands to its top, with the steps up to its door."""
    a, b = np.array([8.3, 11.6]), np.array([15.2, 19.2])
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    sill = 12.4
    door = dict(at=4.5, sill=sill, wide=1.9, spring=2.0, arch="round", through=2.6, stone="ashlar")
    slit = dict(at=4.7, sill=18.1, wide=0.55, spring=1.2, arch="flat", through=1.4, stone="ashlar")
    pair = dict(at=4.4, sill=21.7, wide=1.7, spring=1.35, arch="flat", through=1.4, stone="ashlar")
    low = [dict(at=2.2, sill=16.6, wide=0.3, spring=1.1, arch="flat", stone="ashlar", glass="wood"), dict(at=7.8, sill=18.6, wide=0.3, spring=1.1, arch="flat", stone="ashlar", glass="wood")]
    crown = [(long, 23.6), (long - 0.5, 24.3), (6.0, 24.1), (3.0, 23.9), (0.0, 23.7)]
    o = n * 0.35
    S.wall(a + o, b + o, 4, 20, [door, slit, pair, *low], kind=RUBBLE, gable=crown, strings=[(20.9, 0.3, 0.14)])
    back = [(0.0, 23.7), (3.0, 23.9), (6.0, 24.1), (long - 0.5, 24.3), (long, 23.6)]
    ai, bi = a - n * 1.05, b - n * 1.05
    fire = lambda x: dict(at=x, sill=19.4, wide=1.9, spring=1.4, arch="flat", stone="ashlar", glass="brick")
    turn = lambda w: {**w, "at": long - w["at"], "through": 0.02}
    S.wall(bi, ai, 14, 20, [turn(slit), turn(pair), fire(long - 2.0), fire(long - 7.4)], kind="brick", gable=[(long - x, z) for x, z in back], deep=0.7)
    for (x0, z0), (x1, z1) in zip(back, back[1:]):
        S.quad(COPING, (*(a + o + d * x0), z0), (*(a + o + d * x1), z1), (*(ai + d * x1), z1), (*(ai + d * x0), z0))
    S.quad(RUBBLE, (*(b + o), 4), (*bi, 4), (*bi, 23.6), (*(b + o), 23.6))
    S.quad(RUBBLE, (*ai, 4), (*(a + o), 4), (*(a + o), 23.7), (*ai, 23.7))
    # Brick on both sides of the top window, its stone post, and the brackets over the door.
    for x0, x1, z0, z1 in ((1.9, 3.3, 21.1, 23.7), (5.6, 7.1, 21.6, 24.0), (8.0, 9.2, 21.6, 24.1), (0.1, 1.0, 21.2, 23.5)):
        p, q = a + o + d * x0 + n * 0.03, a + o + d * x1 + n * 0.03
        S.quad("brick", (*p, z0), (*q, z0), (*q, z1), (*p, z1))
    m = a + o + d * 4.4 - n * 0.25
    S.prism("ashlar", [m - d * 0.1 - n * 0.12, m + d * 0.1 - n * 0.12, m + d * 0.1 + n * 0.12, m - d * 0.1 + n * 0.12], 21.7, 23.05)
    for k in range(6):
        m = a + o + d * (3.2 + k * 0.52)
        S.prism("ashlar", [m - d * 0.14, m + d * 0.14, m + d * 0.14 + n * 0.4, m - d * 0.14 + n * 0.4][::-1], 16.0, 16.4, bottom=True)
    # The tall pier at its west end, with the chimney of the lost rooms.
    pier = [(4.1, 11.1), (8.4, 11.3), (8.6, 12.6), (7.4, 14.0), (4.0, 13.6)]
    S.prism(RUBBLE, pier, 4, 24.2, cap=COPING)
    for x0, z0, x1, z1 in ((4.9, 20.6, 6.6, 23.8), (7.2, 21.6, 8.2, 24.0)):
        p, q = np.array([4.1, 11.1]), np.array([8.4, 11.3])
        e = (q - p) / math.dist(p, q)
        f = np.array([e[1], -e[0]]) * 0.03
        S.quad("brick", (*(p + e * (x0 - 4.1) + f), z0), (*(p + e * (x1 - 4.1) + f), z0), (*(p + e * (x1 - 4.1) + f), z1), (*(p + e * (x0 - 4.1) + f), z1))
    # Rooms behind, broken off at different heights.
    for plan, z in (([(1.0, 12.4), (4.4, 13.5), (6.4, 18.4), (3.6, 17.4)], 17.7), ([(4.4, 13.5), (8.0, 13.6), (10.4, 16.4), (8.6, 20.0), (6.4, 18.4)], 18.6), ([(8.6, 20.0), (10.4, 16.4), (14.0, 20.3), (12.6, 22.8)], 19.5), ([(12.6, 22.8), (14.0, 20.3), (15.8, 22.0), (15.0, 24.2)], 18.2)):
        S.prism(RUBBLE, plan, LAWN - 1, z)
    # The steps, between two walls.
    foot, head, half = np.array([18.4, 2.0]), a + o + d * 4.5, 1.45
    run = math.dist(foot, head)
    e = (head - foot) / run
    s = np.array([-e[1], e[0]])
    steps, start = 26, 7.4
    for k in range(steps):
        p, q, z = foot + e * run * k / steps, foot + e * run * (k + 1) / steps, start + (sill - start) * (k + 1) / steps
        S.prism("ashlar", [p - s * half, q - s * half, q + s * half, p + s * half][::-1], 4, z)
    for side, high0, high1, kind in ((1, 1.2, 1.3, "brick"), (-1, 1.5, 3.4, RUBBLE)):
        p, q = foot + s * side * (half + 0.3), head + s * side * (half + 0.3) - e * 0.2
        w, z0, z1 = s * 0.32, start + high0, sill + high1
        for a1, b1, h0, h1 in ((p - w, q - w, z0, z1), (q + w, p + w, z1, z0)):
            S.wall(a1, b1, 4, 4, (), kind=kind, gable=[(run - 0.2, h1), (0, h0)])
        S.quad(COPING, (*(p - w), z0), (*(q - w), z1), (*(q + w), z1), (*(p + w), z0))
        S.quad(kind, (*(p + w), 4), (*(p - w), 4), (*(p - w), z0), (*(p + w), z0))


def shelter():
    """The open wooden roof over the well tower inside the keep."""
    c = [np.array(q) for q in ((-14.2, 36.3), (-7.2, 43.2), (2.0, 34.0), (-5.0, 27.1))]
    r0, r1 = (c[0] + c[1]) / 2, (c[2] + c[3]) / 2
    for t in (0, 0.14):
        S.quad("shingle roof", (*c[3], 18.4 + t), (*c[2], 18.4 + t), (*c[2], 18.4 + t), (*c[3], 18.4 + t))
        S.quad("shingle roof", (*c[0], 18.4 + t), (*c[3], 18.4 + t), (*r1, 21.4 + t), (*r0, 21.4 + t))
        S.quad("shingle roof", (*c[2], 18.4 + t), (*c[1], 18.4 + t), (*r0, 21.4 + t), (*r1, 21.4 + t))
    for a, b in ((c[0], c[3]), (c[1], c[2])):
        a, b = a * 0.93 + (r0 + r1) / 2 * 0.07, b * 0.93 + (r0 + r1) / 2 * 0.07
        for k in range(5):
            p = a + (b - a) * k / 4
            S.beam("wood", (*p, LAWN), (*p, 18.7), 0.13, 0.13)
            m = r0 + (r1 - r0) * k / 4
            S.beam("wood", (*p, 18.55), (*m, 18.55), 0.09, 0.12)
            S.beam("wood", (*p, 18.6), (*m, 21.2), 0.08, 0.1)
        S.beam("wood", (*a, 18.6), (*b, 18.6), 0.12, 0.12)
    S.beam("wood", (*r0, 21.25), (*r1, 21.25), 0.1, 0.1)
    base = shapely.Polygon(c).buffer(-0.9, join_style=2)
    S.prism("ashlar", list(base.exterior.coords)[:-1], LAWN - 0.3, LAWN + 0.12)


# Bishop Fox's Tower

def octagon(u, v, r):
    return [(u + r * math.cos(math.pi / 8 + math.pi / 4 * k), v + r * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]


def turret(u, v, r, top, sides, windows={}):
    ring = octagon(u, v, r)
    for k in sides:
        a, b = ring[k], ring[(k + 1) % 8]
        S.wall(a, b, FOOT, top - 1.4, windows.get(k, ()), kind="brick", strings=[(top - 3.6, 0.26, 0.16), (top - 1.75, 0.22, 0.14)])
        arches(a, b, top - 3.35, step=0.5, deep=0.16, tall=0.3)
        S.parapet(a, b, top - 1.45, top, 0.5, notch=1.25 if r > 2 else 0.95, kind="brick")
    S.prism("lead", ring, top - 2.0, top - 1.5)
    return ring


def dial(a, b, x, z, wide=1.7, tall=2.1):
    """One of the painted sundials on the tower."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / math.dist(a, b)
    n = np.array([d[1], -d[0]])
    m = a + d * x
    for grow, out, kind in ((0.09, 0.05, "timber"), (0.0, 0.07, "plaster dial")):
        p, q = m - d * (wide / 2 + grow) + n * out, m + d * (wide / 2 + grow) + n * out
        S.quad(kind, (*p, z - grow), (*q, z - grow), (*q, z + tall + grow), (*p, z + tall + grow))
    for k in range(9):
        t = math.radians(200 + 17.5 * k)
        c = m + n * 0.085
        r0, r1 = 0.3, min(wide * 0.44 / max(abs(math.cos(t)), 0.01), tall * 0.74 / max(abs(math.sin(t)), 0.01))
        S.beam("timber", (*(c + d * math.cos(t) * r0), z + tall * 0.84 + math.sin(t) * r0), (*(c + d * math.cos(t) * r1), z + tall * 0.84 + math.sin(t) * r1), 0.018, 0.018)


def fox():
    top, mid = 19.2, 18.0
    big, small = (-10.9, -42.6, 3.55), (-2.6, -44.0, 2.45)
    west = [sash(1.55, z, 1.1, 2.0) for z in (4.6, 8.3, 12.0)]
    ring = turret(*big, top, (3, 4, 5, 6), {3: west})
    other = turret(*small, top, (4, 5, 6, 7, 0))
    # South front with the door up its steps.
    a, b = (ring[7][0] - 0.35, -44.7), (-4.75, -44.7)
    long = math.dist(a, b)
    door = dict(at=long - 1.35, sill=2.4, wide=1.9, spring=1.8, arch="low", deep=1.6, stone="brick", glass="wood", door=True)
    S.wall(a, b, FOOT, mid - 1.4, [door, *[sash(x, z, 1.1, 1.95) for x in (0.95, long - 0.95) for z in (8.1, 11.9)]], kind="brick", strings=[(15.0, 0.26, 0.16)])
    arches(a, b, 15.6)
    S.parapet((a[0], a[1] - 0.3), (b[0], b[1] - 0.3), mid - 1.5, mid, 0.5, notch=1.15, kind="brick")
    for k in range(9):
        z = 2.4 * (9 - k) / 9
        S.block("ashlar", b[0] - 2.35, a[1] - 0.3 * k - 0.35, b[0] - 0.35, a[1] - 0.3 * k + 1.0, FOOT, z)
    dial(ring[5], ring[6], 1.35, 7.3)
    dial(other[4], other[5], 0.95, 7.0, 1.5, 1.9)
    # West front, toward the drive.
    a, b = (-14.2, -34.6), (-14.2, -41.4)
    S.wall(a, b, FOOT, mid - 1.4, [sash(1.5, z, 1.05, 1.9) for z in (4.4, 8.0, 11.7)] + [sash(4.9, z, 0.95, 1.9) for z in (4.6, 8.1)] + [dict(at=5.6, sill=0.0, wide=0.9, spring=1.7, arch="flat", stone="paint", glass="paint")], kind="brick", strings=[(15.0, 0.26, 0.16)])
    arches(a, b, 15.6)
    S.parapet((a[0] - 0.3, a[1]), (b[0] - 0.3, b[1]), mid - 1.5, mid, 0.5, notch=1.15, kind="brick")
    # East front, with the slim stair turret at its corner.
    turret(2.0, -41.0, 1.45, 18.6, (5, 6, 7, 0, 1))
    a, b = (3.55, -40.6), (3.55, -34.8)
    S.wall(a, b, FOOT, mid - 1.4, [sash(3.0, z, 1.0, 1.6) for z in (2.9, 5.9, 9.3)] + [sash(1.0, 9.9, 0.6, 1.5, lights=2), sash(4.9, 10.2, 0.8, 1.7, lights=2)], kind="brick", strings=[(15.0, 0.26, 0.16)])
    S.parapet(a, b, mid - 1.5, mid, 0.5, notch=1.15, kind="brick")
    a, b = (-0.7, -43.1), (1.0, -42.0)
    S.wall(a, b, FOOT, mid - 1.4, (), kind="brick")
    S.parapet(a, b, mid - 1.5, mid, 0.5, notch=1.0, kind="brick")
    a, b = (3.55, -34.8), (-14.2, -34.6)
    S.wall(a, b, FOOT, mid - 1.4, [sash(x, 14.2, 1.0, 1.3) for x in (4.5, 7.5, 15.5)], kind="brick")
    S.parapet(a, b, mid - 1.5, mid - 0.4, 0.5, kind="brick")
    S.prism("lead", [(-14.1, -44.6), (-4.0, -44.6), (3.4, -41.4), (3.4, -34.9), (-14.1, -34.7)], 15.8, 16.3)
    S.ridge((-11.5, -39.4), (1.6, -39.4), 3.4, 16.3, 18.3, "roof tile", 0, (2.6, 2.6))
    stack(-8.7, -38.4, 16, 20.6, 0.95, 1.5)
    S.beam("paint", (-3.6, -41.4, 16.3), (-3.6, -41.4, 24.6), 0.05, 0.05)
    for t, (z0, z1), kind in (((0.0, 1.7), (23.3, 24.4), "paint"), ((0.0, 1.7), (23.76, 23.94), "brick flag"), ((0.76, 0.94), (23.3, 24.4), "brick flag")):
        for y in (-0.02, 0.02) if kind == "paint" else (-0.03, 0.03):
            q = [(-3.6 + t[0], -41.4 + y, z0), (-3.6 + t[1], -41.4 + y, z0), (-3.6 + t[1], -41.4 + y, z1), (-3.6 + t[0], -41.4 + y, z1)]
            S.quad(kind, *(q if y < 0 else q[::-1]))


COLORS["brick flag"] = "#b3202a"


def palace():
    # The long south range, of old stone mended with brick.
    a, b = (3.6, -35.8), (40.4, -35.8)
    x = lambda k: 1.75 + 3.36 * k
    tops = [sash(x(k), 10.7, 1.15, 1.95) for k in range(11)]
    tall = [dict(at=x(k), sill=5.0, wide=2.1, spring=3.3, arch="flat", lights=3, sash=3, stone="ashlar", bar=0.2, mended=True) for k in (5.45, 6.5, 8.0, 9.05)]
    middle = [sash(x(k), 5.4, 1.15, 2.1) for k in (1, 2, 4, 10)]
    low = [dict(at=x(5.45), sill=0.5, wide=0.95, spring=1.5, arch="round", stone="paint", glass="paint"), dict(at=x(1.4), sill=0.9, wide=0.9, spring=0.7, arch="round", stone="brick"), dict(at=x(9.6), sill=0.8, wide=0.9, spring=0.7, arch="round", stone="brick")]
    S_ring = [a, b, (40.4, -28.4), (3.6, -28.4)]
    patches = [(x(3.7), 5, x(4.3), 13.4), (x(7.62), 8.8, x(8.4), 13.6), (x(5.5), 0.2, x(7.2), 2.6), (x(8.5), 0.4, x(9.7), 3.0), (x(1.6), 8.6, x(2.4), 9.6), (0.05, 3.8, 1.2, 5.6), (35.2, 9.0, 36.75, 13.6), (x(9.7), 0.4, x(10.4), 1.9)]
    house(S_ring, 14.0, 17.2, FLINT, {0: (tops + tall + middle + low, patches), 1: ([sash(2.0, 5.4), sash(5.4, 5.4), sash(2.0, 10.7), sash(5.4, 10.7)], [(0.05, 3.5, 7.35, 4.4)])}, skip=(2, 3))
    S.wall((40.4, -28.4), (3.6, -28.4), 3, 14.0, (), kind=FLINT)
    S.parapet((3.6, -35.95), (40.4, -35.95), 13.7, 14.75, 0.45, notch=1.5, kind="brick")
    for k in range(7):
        dormer((9.0 + 4.3 * k, -34.5), (0, -1), 14.75, 1.15, 0.9, 1.6)
    for u, v, z, w, l, n in ((1.4, -30.2, 20.4, 1.1, 1.6, 2), (6.5, -29.6, 21.6, 1.1, 2.2, 3), (19.0, -28.6, 18.9, 0.9, 0.9, 1), (24.5, -28.2, 17.6, 0.8, 1.2, 2), (31.6, -28.0, 18.9, 0.9, 1.4, 2), (36.0, -27.4, 19.6, 1.0, 1.4, 2), (39.4, -28.0, 18.8, 0.9, 1.0, 1)):
        stack(u, v, 12, z, w, l, pots=n)

    # The great hall, whose brick front looks onto the courtyard.
    a, b = (13.3, -17.2), (-6.4, -17.2)
    bay = math.dist(a, b) / 6
    upper = [dict(at=bay * (k + 0.5), sill=10.4, wide=1.45, spring=1.85, arch="flat", lights=2, sash=2, stone="paint", bar=0.18) for k in range(6)]
    lower = [dict(at=bay * (k + 0.5), sill=4.7, wide=1.9, spring=2.6, arch="round", lights=4, sash=6, stone="paint", bar=0.07) for k in range(1, 6)]
    door = [dict(at=1.1, sill=4.0, wide=1.2, spring=2.3, arch="round", stone="paint", door=True)]
    S.wall(a, b, 2, 13.4, upper + lower + door, kind="brick", strings=[(9.9, 0.22, 0.12), (13.0, 0.3, 0.2)])
    S.parapet(a, b, 13.3, 14.3, 0.45, kind="brick")
    for w in upper:
        # Brick arches over the upper windows, and white stone around the lower ones.
        S.bar(shapely.LineString([(w["at"] - 0.95, 12.65), (w["at"] + 0.95, 12.65)]), 0.2, 0.12, lambda p, back=0.0: (a[0] - p[0], a[1] + (-back), p[1]), "brick")
    for w in lower:
        rim = opening(w).buffer(0.34, join_style=2).difference(opening(w)).intersection(shapely.box(-9, 4.4, 99, 99))
        for part in polygons(rim):
            for t in triangles(part):
                t = t if shapely.LinearRing(t).is_ccw else t[::-1]
                S.tri("paint", *[(a[0] - p[0], a[1] + 0.05, p[1]) for p in t])
        S.block("paint", a[0] - w["at"] - 0.16, a[1], a[0] - w["at"] + 0.16, a[1] + 0.14, 8.15, 8.75)
    S.prism("lead", [(-6.4, -29.0), (13.3, -29.0), (13.3, -17.4), (-6.4, -17.4)], 13.0, 13.5)
    S.ridge((-6.2, -24.0), (13.2, -24.0), 5.3, 13.5, 19.2, "roof tile", 0, (4.4, 2.6))
    for k in range(5):
        dormer((10.0 - 3.15 * k, -19.4), (0, 1), 14.35, 1.6, 1.25, 2.2, "roof tile")
    S.wall((-6.4, -17.2), (-6.4, -34.8), FOOT, 14.0, [sash(4.0, 10.4), sash(8.0, 10.4)], kind="brick")

    # The wing between the hall and the south range.
    house([(13.4, -31.5), (21.9, -31.5), (21.9, -14.0), (13.4, -14.0)][1:] + [(13.4, -31.5)], 13.6, 17.6, FLINT, skip=(1, 3), low=3)

    # The Norman hall and chapel, with stone gables.
    west = [dict(at=4.4, sill=9.0, wide=2.3, spring=2.3, arch="low", lights=4, sash=4, stone="paint", bar=0.08), dict(at=4.4, sill=4.6, wide=1.8, spring=1.7, arch="low", lights=2, stone="ashlar", panels=False)]
    east = [dict(at=4.4, sill=8.4, wide=2.6, spring=3.4, arch="point", lights=3, stone="ashlar"), dict(at=2.0, sill=5.2, wide=1.0, spring=1.6, arch="round", stone="ashlar")]
    house([(13.3, -18.0), (31.3, -18.0), (31.3, -9.2), (13.3, -9.2)], 14.4, 19.4, FLINT, {3: (west, ()), 1: (east, ()), 0: ([dict(at=x, sill=9.4, wide=1.1, spring=2.0, arch="round", stone="ashlar") for x in (11.0, 14.0)], ())}, low=2)
    S.beam("ashlar", (31.2, -13.6, 19.4), (31.2, -13.6, 20.6), 0.09, 0.09)
    S.beam("ashlar", (31.2, -14.0, 20.2), (31.2, -13.2, 20.2), 0.08, 0.08)
    house([(14.0, -9.2), (30.6, -9.2), (30.6, -1.6), (14.0, -1.6)], 13.6, 17.3, FLINT, {1: ([dict(at=3.8, sill=8.6, wide=2.0, spring=3.0, arch="point", lights=3, stone="ashlar")], ()), 2: ([dict(at=x, sill=8.8, wide=1.1, spring=2.2, arch="round", stone="ashlar") for x in (3.0, 6.4, 9.8)], ())}, low=2, skip=(0, 3))

    # East side of the courtyard.
    a, b, c, d = (13.0, -17.2), (17.8, -16.0), (14.6, 5.0), (9.2, 4.0)
    long = math.dist(d, a)
    face = [sash(5.0, 8.8, 1.4, 2.5, mended=True), sash(10.6, 9.0, 1.4, 2.5), dict(at=15.4, sill=8.9, wide=1.9, spring=2.5, arch="round", lights=3, sash=5, stone="paint", bar=0.09), dict(at=12.6, sill=4.7, wide=1.2, spring=1.9, arch="round", stone="paint", glass="paint"), dict(at=16.2, sill=4.4, wide=1.5, spring=2.0, arch="point", stone="ashlar", glass="wood", deep=1.0), casement(18.6, 6.6, 0.4, 1.2, 1), dict(at=7.4, sill=5.0, wide=1.2, spring=1.5, arch="flat", stone="ashlar", lights=2)]
    house([d, a, b, c], 13.2, 16.8, FLINT, {0: (face, ()), 3: ([casement(2.6, 9.0)], ())}, hips=(2.6, 0), low=2, skip=(1, 2))
    S.wall(b, c, 3, 13.2, [casement(18, 9.4)], kind=FLINT)

    # West side: a timber-framed range with one plastered wall toward the car park.
    a, b, c, d = (-18.4, 2.8), (-23.6, -15.4), (-15.9, -17.4), (-10.6, 1.0)
    long = math.dist(a, b)
    drive = [casement(long * t, 10.6, 1.05, 1.15) for t in (0.22, 0.4, 0.59, 0.7)] + [casement(long * t, 7.9, w, 1.4, n) for t, w, n in ((0.22, 1.3, 2), (0.41, 1.0, 2), (0.505, 0.5, 1), (0.61, 0.7, 1), (0.71, 1.3, 2))]
    house([a, b, c, d], 12.8, 16.2, "plaster", {0: (drive, ()), 3: ([], ())}, edge=None, low=2, skip=(2,))
    p, q = np.array(c), np.array(d)
    long = math.dist(p, q)
    court = [casement(long * (k + 0.5) / 6, 10.5, 1.9, 1.3, 4) for k in range(6)] + [casement(long * (k + 0.5) / 5, 5.6, 1.4, 1.5, 3) for k in (0, 1, 3)] + [dict(at=long * 0.5, sill=4.1, wide=1.3, spring=2.2, arch="low", stone="timber", door=True)]
    S.wall(p, q, 2, 12.8, court, kind="plaster", deep=0.25)
    e = (q - p) / long
    n = np.array([e[1], -e[0]])
    holes = shapely.union_all([opening(w).buffer(0.08) for w in court])
    bars = [shapely.box(0, z, long, z + 0.24) for z in (8.6, 9.9, 12.1)] + [shapely.box(x - 0.1, 8.6, x + 0.1, 12.6) for x in np.linspace(0.1, long - 0.1, 25)]
    for part in polygons(shapely.union_all(bars).difference(holes)):
        for t in triangles(part):
            t = t if shapely.LinearRing(t).is_ccw else t[::-1]
            S.tri("timber", *[(*(p + e * s[0] + n * 0.05), s[1]) for s in t])
    stack(-15.4, 2.0, 11, 19.6, 1.7, 1.7, 8, 0)
    for k in range(4):
        S.turned([(0.17, 19.6), (0.15, 20.1), (0, 20.1)], "roof tile", 8, (-15.4 + 0.4 * math.cos(k * math.pi / 2), 2.0 + 0.4 * math.sin(k * math.pi / 2)))
    stack(-19.6, -14.4, 11, 18.7, 1.4, 1.4, 8, 1)

    # The low link to the keep, with a wide arch for carts.
    a, b, c, d = (-15.6, 11.4), (-18.0, 2.6), (-11.4, 1.2), (-9.2, 10.4)
    long = math.dist(a, b)
    way = lambda x: dict(at=x, sill=3.6, wide=3.2, spring=1.9, arch="low", through=6.4, stone="timber")
    house([a, b, c, d], 9.8, 13.0, FLINT, {0: ([way(long - 2.2), casement(2.4, 7.4, 1.1, 1.5), casement(long - 2.2, 7.5, 1.1, 1.4), casement(1.8, 4.6, 1.0, 1.1), dict(at=3.9, sill=4.0, wide=0.9, spring=2.0, arch="flat", stone="timber", door=True)], [(0.05, 6.8, 1.6, 9.4), (long - 4.4, 3.2, long - 0.05, 6.9), (long - 1.4, 6.9, long - 0.05, 9.6)]), 2: ([way(2.2), casement(4.6, 7.4), casement(7.4, 7.4)], ())}, low=2)

    # The southwest corner, with a small round-ended bay.
    a, b, c, d = (-23.4, -21.0), (-7.0, -24.6), (-6.4, -17.0), (-22.2, -13.8)
    house([a, b, c, d], 11.8, 15.3, FLINT, {2: ([casement(x, 9.8, 1.1, 1.1) for x in (4.2, 7.4, 9.6)] + [dict(at=6.2, sill=4.2, wide=1.6, spring=2.0, arch="round", stone="brick", glass="paint"), dict(at=3.0, sill=5.2, wide=0.8, spring=1.7, arch="round", stone="ashlar")], [(0.05, 3, 4.8, 11.6)]), 3: ([casement(3.4, 9.2)], ())}, hips=(3.6, 3.4), low=FOOT, skip=(1,))
    ring = octagon(-23.6, -14.6, 1.9)
    for k in range(8):
        S.wall(ring[k], ring[(k + 1) % 8], 1, 8.2, [casement(0.73, 6.3, 0.8, 1.1)] if k in (3, 4) else (), kind=FLINT)
    S.cone("roof tile", octagon(-23.6, -14.6, 2.25), 8.1, (-23.6, -14.6, 11.2))

    # The low room beside Fox's Tower, with its row of arches.
    a, b, c, d = (-26.4, -36.0), (-14.0, -36.0), (-14.0, -22.6), (-26.4, -22.6)
    house([d, a, b, c], 7.6, 12.6, "plaster stone", {0: ([dict(at=x, sill=3.8, wide=1.2, spring=1.5, arch="point", stone="ashlar") for x in (2.4, 5.1, 7.8, 10.5)], ()), 1: ([dict(at=x, sill=3.7, wide=1.25, spring=1.7, arch="point", stone="ashlar") for x in (1.7, 4.0, 6.3, 8.6, 10.9)], ())}, hips=(6.0, 6.0), edge=None)
    for u in (-22.0, -19.0):
        dormer((u, -33.6), (0, -1), 9.2, 1.9, 1.0, 1.9)
    S.block(FLINT, -14.0, -34.6, -6.4, -23.0, FOOT, 9.6)
    S.block(PLINTH, -25.8, -40.8, -14.2, -36.0, FOOT, 2.6, cap="grass")

    # Service rooms in the southeast corner.
    house([(27.6, -17.8), (33.4, -28.6), (39.6, -28.6), (33.0, -17.8)], 10.8, 13.4, FLINT, {2: ([dict(at=x, sill=6.4, wide=1.0, spring=1.6, arch="round", stone="ashlar", glass="wood") for x in (3.0, 6.2, 9.4)], ())}, low=2)
    S.block("brick", 21.9, -28.6, 31.0, -25.6, 2, 13.0, cap="lead")


COLORS["plaster stone"] = "#c6b894"
keep()
gate()
shelter()
fox()
palace()
if __name__ == "__main__":
    S.faces = {k: [tuple((q[0] - SPOT[0], q[1] - SPOT[1], q[2] - GROUND) for q in t) for t in f] for k, f in S.faces.items()}
    print(S.write(sys.argv[1], 24, COLORS), "triangles")
