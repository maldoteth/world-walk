"""Wings, windows, dormers and chimneys of old houses, for the models of castles and manors here. `kit(S)` gives them for one model."""
import math
import numpy as np
import shapely
from gothic import opening, polygons, triangles


def kit(S, foot=-1.5):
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

    def house(ring, eaves, top, kind, sides={}, hips=(0, 0), roof="roof tile", edge="brick patch", low=foot, over=0.3, skip=()):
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

    return sash, casement, front, house, dormer, stack


def dressed(S, foot, wall, roof):
    """Windows, gables and wings of a manor in rubble with dressed stone edges."""
    house = kit(S, foot)[3]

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
        house(ring, eaves, top, wall, {i: (w, ()) for i, w in sides.items()}, roof=roof, edge="ashlar", over=k.pop("over", 0.12), **k)
        for i in gables:
            coping(ring[i], ring[(i + 1) % 4], eaves, top)

    return stone, coping, wing
