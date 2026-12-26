"""Builds stone buildings from walls with real window openings, tracery, buttresses, pinnacles and lead roofs, and writes them as one .glb file.

Plans are in meters along the building (u), to its left (v) and up (z). `turn` says which way u runs, in degrees from east toward north.
"""
import json, math, struct
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

COLORS = {"ashlar": "#bdb39d", "stone": "#b3a992", "lead": "#a29d92", "glass": "#2c3339", "wood": "#4a3626", "slate": "#5d6166", "flint": "#9a948a", "tile": "#94604a", "lamp": "#e9c98a", "paint": "#e9e4d8", "brick": "#9a6652"}


def polygons(shape):
    return [p for p in getattr(shape, "geoms", [shape]) if p.geom_type == "Polygon" and p.area > 1e-4]


def triangles(poly):
    return [np.asarray(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(poly).geoms]


class Stone:
    def __init__(self):
        self.faces = {}

    def tri(self, kind, a, b, c):
        self.faces.setdefault(kind, []).append((a, b, c))

    def quad(self, kind, a, b, c, d):
        self.tri(kind, a, b, c)
        self.tri(kind, a, c, d)

    # Blocks

    def prism(self, kind, plan, low, high, top=True, bottom=False, cap=None):
        """A block over an outline, with its corners counterclockwise."""
        ring = np.asarray(shapely.geometry.polygon.orient(Polygon(plan)).exterior.coords)[:-1]
        for a, b in zip(ring, np.roll(ring, -1, 0)):
            self.quad(kind, (*a, low), (*b, low), (*b, high), (*a, high))
        for on, z, flip in ((top, high, False), (bottom, low, True)):
            if on:
                for t in triangles(Polygon(ring)):
                    p = [(*q, z) for q in (t if (shapely.LinearRing(t).is_ccw != flip) else t[::-1])]
                    self.tri(cap or kind, *p)

    def block(self, kind, u0, v0, u1, v1, low, high, **k):
        self.prism(kind, box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1)).exterior.coords[:-1], low, high, **k)

    def beam(self, kind, a, b, half, thick):
        """A straight beam between two points, with a width across it and a depth along the sails' axis."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        x = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 0, 1.0])
        y = np.cross(d, x)
        y /= np.linalg.norm(y)
        x = np.cross(y, d)
        c = [y * half + x * thick, -y * half + x * thick, -y * half - x * thick, y * half - x * thick]
        for i in range(4):
            j = (i + 1) % 4
            self.quad(kind, a + c[i], b + c[i], b + c[j], a + c[j])
        self.quad(kind, *(a + q for q in c))
        self.quad(kind, *(b + q for q in c[::-1]))

    def cone(self, kind, plan, low, tip):
        ring = np.asarray(shapely.geometry.polygon.orient(Polygon(plan)).exterior.coords)[:-1]
        for a, b in zip(ring, np.roll(ring, -1, 0)):
            self.tri(kind, (*a, low), (*b, low), tip)

    def turned(self, profile, kind, m=36, at=(0, 0)):
        """A round shape from (radius, height) pairs, from the bottom up."""
        spot = lambda r, z, k: (at[0] + max(r, 0.01) * math.cos(2 * math.pi * k / m), at[1] + max(r, 0.01) * math.sin(2 * math.pi * k / m), z)
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            for k in range(m):
                self.quad(kind, spot(r0, z0, k), spot(r0, z0, k + 1), spot(r1, z1, k + 1), spot(r1, z1, k))

    def onion(self, at, r, low, tall, kind, m=28, neck=0.8, finial="gold"):
        """A dome that swells over its foot and ends in a point, with a finial. `r` is its widest radius."""
        shape = [(neck, 0), (0.93, 0.07), (1.0, 0.18), (0.985, 0.28), (0.9, 0.4), (0.74, 0.52), (0.54, 0.63), (0.35, 0.73), (0.2, 0.82), (0.1, 0.91), (0.04, 1.0)]
        self.turned([(r * a, low + tall * b) for a, b in shape], kind, m, at)
        if finial:
            top, s = low + tall, min(r * 0.11 + 0.05, 0.12 + r * 0.03)
            self.turned([(s * 0.35, top - tall * 0.05), (s * 0.35, top + s), (s, top + s * 2), (s, top + s * 2.8), (s * 0.3, top + s * 3.8), (s * 0.65, top + s * 4.6), (s * 0.2, top + s * 5.6), (0, top + s * 9)], finial, 10, at)

    def crest(self, a, b, z, kind="paint", step=0.62, tall=1.0):
        """A row of pointed leaves along the top of a wall, seen from the right-hand side of a to b."""
        long = math.dist(a, b)
        d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
        n, count = (d[1], -d[0]), max(1, round(long / step))
        w = long / count
        shape = [(-0.4, 0), (0.4, 0), (0.36, 0.34), (0.16, 0.5), (0, 0.78), (-0.16, 0.5), (-0.36, 0.34)]
        for i in range(count):
            m = (a[0] + d[0] * w * (i + 0.5), a[1] + d[1] * w * (i + 0.5))
            put = lambda p, out: (m[0] + d[0] * p[0] * w + n[0] * out, m[1] + d[1] * p[0] * w + n[1] * out, z + p[1] * tall)
            f, r = [put(p, 0.05) for p in shape], [put(p, -0.17) for p in shape]
            for j in range(1, len(f) - 1):
                self.tri(kind, f[0], f[j], f[j + 1])
                self.tri(kind, r[0], r[j + 1], r[j])
            for j in range(len(f)):
                q = (j + 1) % len(f)
                self.quad(kind, f[j], r[j], r[q], f[q])

    def pinnacle(self, u, v, low, high, wide=0.5, sides=4, kind="ashlar"):
        """A square or eight-sided shaft with a steep cap, small gables at its foot and a finial."""
        spin = math.pi / sides
        ring = lambda r: [(u + r * math.cos(spin + 2 * math.pi * k / sides), v + r * math.sin(spin + 2 * math.pi * k / sides)) for k in range(sides)]
        r, neck = wide / math.cos(spin) / 1, low + (high - low) * 0.42
        self.prism(kind, ring(r), low, neck)
        self.prism(kind, ring(r * 1.22), neck, neck + 0.16)
        self.cone(kind, ring(r * 0.98), neck + 0.16, (u, v, high - 0.25))
        self.prism(kind, ring(r * 0.42), high - 0.62, high - 0.42)
        # Crockets up the edges.
        n = max(2, int((high - neck) / 0.7))
        for k in range(sides):
            for i in range(1, n):
                t = i / n
                q = r * 0.98 * (1 - t)
                a = spin + 2 * math.pi * k / sides
                x, y, z, s = u + q * math.cos(a), v + q * math.sin(a), neck + 0.16 + (high - 0.25 - neck - 0.16) * t, 0.07 + 0.05 * wide
                self.prism(kind, [(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)], z - s, z + s)

    def buttress(self, at, out, steps, wide=1.0, kind="ashlar"):
        """A stepped pier against a wall. `at` is the middle of its back, `out` the way it stands out, `steps` a list of (depth, top), the deepest first."""
        o, side, low = np.array(out, float), np.array([-out[1], out[0]], float), 0.0
        at = np.array(at, float)
        for k, (deep, top) in enumerate(steps):
            next_deep = steps[k + 1][0] if k + 1 < len(steps) else 0.05
            a, b, c, d = at + side * wide / 2, at - side * wide / 2, at - side * wide / 2 + o * deep, at + side * wide / 2 + o * deep
            self.prism(kind, [a, b, c, d], low, top, top=False)
            slope = min(1.6, (deep - next_deep) * 1.5)
            e, f = at - side * wide / 2 + o * next_deep, at + side * wide / 2 + o * next_deep
            # The weathered slope on each step.
            self.quad(kind, (*c, top), (*d, top), (*f, top + slope), (*e, top + slope))
            self.quad(kind, (*c, top), (*e, top + slope), (*e, top), (*e, top))
            self.quad(kind, (*d, top), (*f, top), (*f, top + slope), (*f, top + slope))
            low = top

    def flyer(self, a, b, wide=0.7, thick=0.9, bend=1.6, kind="ashlar"):
        """A flying half arch from spot a (outer, low) up to spot b (inner, high)."""
        a, b = np.array(a, float), np.array(b, float)
        flat = (b - a)[:2]
        long = np.hypot(*flat)
        side = np.array([-flat[1], flat[0]]) / long * wide / 2
        n = 8
        top = [a + (b - a) * k / n for k in range(n + 1)]
        low = [p - np.array([0, 0, thick + bend * (1 - math.sin(math.pi / 2 * (k / n))) * 1.0]) for k, p in enumerate(top)]
        s3 = np.array([*side, 0])
        for k in range(n):
            t0, t1, l0, l1 = top[k], top[k + 1], low[k], low[k + 1]
            self.quad(kind, t0 - s3, t1 - s3, t1 + s3, t0 + s3)
            self.quad(kind, l0 + s3, l1 + s3, l1 - s3, l0 - s3)
            self.quad(kind, l0 - s3, l1 - s3, t1 - s3, t0 - s3)
            self.quad(kind, t0 + s3, t1 + s3, l1 + s3, l0 + s3)

    # Walls

    def wall(self, a, b, low, high, windows=(), kind="ashlar", deep=0.55, gable=None, strings=()):
        """A wall from a to b, seen from its right-hand side. `gable` is (height at the middle), or a list of (along, up) corners for its top.

        Each window is a dict: at (meters along to its middle), sill, wide, spring, arch ("point", "low", "round"), lights, and more, see `window`."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.hypot(*(b - a))
        d = (b - a) / long
        n = np.array([d[1], -d[0]])
        put = lambda p, back=0.0: (*(a + d * p[0] - n * back), p[1])
        crown = [(long, high), (0, high)] if gable is None else [(long, high), (long / 2, gable), (0, high)] if isinstance(gable, (int, float)) else gable
        face = Polygon([(0, low), (long, low), *crown])
        holes = []
        for w in windows:
            hole = opening(w)
            holes.append(hole)
            self.window(w, hole, put, deep)
        solid = face.difference(unary_union(holes)) if holes else face
        for part in polygons(solid):
            for t in triangles(part):
                t = t if shapely.LinearRing(t).is_ccw else t[::-1]
                self.tri(kind, *[put(p) for p in t])
        # String courses run along the wall between its openings.
        for z, tall, out in strings:
            self.bar(LineString([(0, z), (long, z)]).difference(unary_union(holes).buffer(0.12)) if holes else LineString([(0, z), (long, z)]), tall, out, put, kind)

    def cutout(self, kind, a, b, shape, thick):
        """An upright board from a to b with any outline and any holes, seen from both sides. `shape` holds (along, up) in meters."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.hypot(*(b - a))
        n = np.array([d[1], -d[0]]) * thick / 2
        put = lambda p, side: (*(a + d * p[0] + n * side), p[1])
        for part in polygons(shape):
            part = shapely.geometry.polygon.orient(part)
            for t in triangles(part):
                t = t if shapely.LinearRing(t).is_ccw else t[::-1]
                self.tri(kind, *[put(p, 1) for p in t])
                self.tri(kind, *[put(p, -1) for p in t[::-1]])
            for ring in (part.exterior, *part.interiors):
                c = np.asarray(ring.coords)
                for p, q in zip(c[:-1], c[1:]):
                    self.quad(kind, put(p, -1), put(q, -1), put(q, 1), put(p, 1))

    def bar(self, lines, tall, out, put, kind):
        for l in getattr(lines, "geoms", [lines]):
            if l.is_empty or l.length < 0.2:
                continue
            (x0, z), (x1, _) = l.coords[0], l.coords[-1]
            h = tall / 2
            self.quad(kind, put((x0, z - h), -out * 0.4), put((x1, z - h), -out * 0.4), put((x1, z + h * 0.3), -out), put((x0, z + h * 0.3), -out))
            self.quad(kind, put((x0, z + h * 0.3), -out), put((x1, z + h * 0.3), -out), put((x1, z + h), 0), put((x0, z + h), 0))
            self.quad(kind, put((x0, z - h), 0), put((x1, z - h), 0), put((x1, z - h), -out * 0.4), put((x0, z - h), -out * 0.4))

    def window(self, w, hole, put, deep):
        """Splayed sides, glass, tracery and a hood over the arch. With `through`, it is an open passage that many meters deep."""
        kind, door = w.get("stone", "ashlar"), w.get("door")
        inner = hole.buffer(-min(0.18, w["wide"] * 0.08), join_style=2)
        inner = max(polygons(inner), key=lambda p: p.area)
        out_ring = np.asarray(shapely.geometry.polygon.orient(hole).exterior.coords)
        # Sides, straight in from the wall and then the narrower opening.
        for p, q in zip(out_ring[:-1], out_ring[1:]):
            self.quad(kind, *(put(e, w.get("through", deep)) for e in (q, p)), put(p), put(q))
        for part in polygons(hole.difference(inner)) if "through" not in w else ():
            for t in triangles(part):
                t = t if shapely.LinearRing(t).is_ccw else t[::-1]
                self.tri(kind, *[put(p, deep * 0.5) for p in t])
        for t in triangles(hole) if "through" not in w else ():
            t = t if shapely.LinearRing(t).is_ccw else t[::-1]
            self.tri("wood" if door else w.get("glass", "glass"), *[put(p, deep) for p in t])
        bars = None if "through" in w else tracery(w, inner)
        if bars is not None:
            for part in polygons(bars):
                for t in triangles(part):
                    t = t if shapely.LinearRing(t).is_ccw else t[::-1]
                    self.tri(kind, *[put(p, deep * 0.62) for p in t])
                for ring in (part.exterior, *part.interiors):
                    c = np.asarray(ring.coords)
                    if ring is part.exterior and not ring.is_ccw or ring is not part.exterior and ring.is_ccw:
                        c = c[::-1]
                    for p, q in zip(c[:-1], c[1:]):
                        self.quad(kind, put(p, deep), put(q, deep), put(q, deep * 0.62), put(p, deep * 0.62))
        if w.get("hood", True) and w.get("arch") != "flat":
            z = w["sill"] + w["spring"]
            rim = hole.buffer(0.24, join_style=2).difference(hole.buffer(0.04, join_style=2)).intersection(box(-1e3, z - 0.15, 1e3, 1e3))
            for part in polygons(rim):
                for t in triangles(part):
                    t = t if shapely.LinearRing(t).is_ccw else t[::-1]
                    self.tri(kind, *[put(p, -0.14) for p in t])
                c = np.asarray(shapely.geometry.polygon.orient(part).exterior.coords)
                for p, q in zip(c[:-1], c[1:]):
                    self.quad(kind, put(p, 0), put(q, 0), put(q, -0.14), put(p, -0.14))

    # Roofs and edges

    def ridge(self, a, b, half, eaves, top, kind="lead", rolls=0.75, hip=(0, 0)):
        """A roof with its ridge from a to b, with the raised rolls that lead roofs have."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.hypot(*(b - a))
        d = (b - a) / long
        n = np.array([d[1], -d[0]])
        ra, rb = a + d * hip[0], b - d * hip[1]
        for s in (1, -1):
            p, q, r, t = (*(a + n * half * s), eaves), (*(b + n * half * s), eaves), (*rb, top), (*ra, top)
            self.quad(kind, *((p, q, r, t) if s > 0 else (q, p, t, r)))
            if rolls:
                k, slope = int(long / rolls), np.array([*(-n * s * half), top - eaves])
                for i in range(1, k):
                    at = a + d * long * i / k
                    lo = np.array([*(at + n * half * s), eaves])
                    e, up = np.array([*d, 0]) * 0.045, np.array([0, 0, 0.09])
                    hi = lo + slope
                    if hip[0] and long * i / k < hip[0] or hip[1] and long * (1 - i / k) < hip[1]:
                        continue
                    self.tri(kind, *((lo - e, lo + up, hi + up) if s > 0 else (lo + up, lo - e, hi + up)))
                    self.tri(kind, *((lo - e, hi + up, hi - e) if s > 0 else (hi + up, lo - e, hi - e)))
                    self.tri(kind, *((lo + up, lo + e, hi + e) if s > 0 else (lo + e, lo + up, hi + e)))
                    self.tri(kind, *((lo + up, hi + e, hi + up) if s > 0 else (hi + e, lo + up, hi + up)))
        if hip[0]:
            self.tri(kind, (*(a - n * half), eaves), (*(a + n * half), eaves), (*ra, top))
        if hip[1]:
            self.tri(kind, (*(b + n * half), eaves), (*(b - n * half), eaves), (*rb, top))

    def lean(self, a, b, deep, low, high, kind="lead", rolls=0.75):
        """A roof that leans on a taller wall: from its outer edge a-b (seen from the right) up and in by `deep`."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.hypot(*(b - a))
        d = (b - a) / long
        n = np.array([d[1], -d[0]])
        self.quad(kind, (*a, low), (*b, low), (*(b - n * deep), high), (*(a - n * deep), high))
        for i in range(1, int(long / rolls)):
            at = a + d * rolls * i
            lo, hi = np.array([*at, low]), np.array([*(at - n * deep), high])
            e, up = np.array([*d, 0]) * 0.045, np.array([0, 0, 0.09])
            self.quad(kind, lo - e, lo + up, hi + up, hi - e)
            self.quad(kind, lo + up, lo + e, hi + e, hi + up)

    def parapet(self, a, b, low, high, thick=0.45, notch=None, kind="ashlar", pierced=False):
        """A low wall along a roof edge, plain or with battlements every `notch` meters."""
        a, b = np.array(a, float), np.array(b, float)
        long = np.hypot(*(b - a))
        d = (b - a) / long
        n = np.array([d[1], -d[0]])
        strip = lambda p, q, lo, hi: self.prism(kind, [a + d * p + n * 0.12, a + d * q + n * 0.12, a + d * q - n * (thick - 0.12), a + d * p - n * (thick - 0.12)], lo, hi)
        if notch:
            mid = low + (high - low) * 0.55
            strip(0, long, low, mid)
            k = max(1, round(long / notch))
            for i in range(k):
                strip(long * (i + 0.22) / k, long * (i + 0.78) / k, mid, high)
        elif pierced:
            strip(0, long, low, low + 0.22)
            strip(0, long, high - 0.2, high)
            k = max(1, round(long / 0.75))
            for i in range(k + 1):
                x = min(max(long * i / k, 0.1), long - 0.1)
                strip(x - 0.09, x + 0.09, low + 0.22, high - 0.2)
        else:
            strip(0, long, low, high - 0.14)
            self.prism(kind, [a + n * 0.2, b + n * 0.2, b - n * (thick - 0.06), a - n * (thick - 0.06)], high - 0.14, high)

    def write(self, path, turn=0.0, colors={}):
        """One glTF file with a material for each kind of surface, with east as +X, up as +Y and north as -Z."""
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        blob, meshes, views, accessors, materials = b"", [], [], [], []
        for kind, faces in self.faces.items():
            t = np.asarray(faces, float)
            p = np.stack([t[..., 0] * c - t[..., 1] * s, t[..., 2], -(t[..., 0] * s + t[..., 1] * c)], -1)
            n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            l = np.linalg.norm(n, axis=1)
            p, n = p[l > 1e-7], (n / np.maximum(l, 1e-9)[:, None])[l > 1e-7]
            pos, nor = p.reshape(-1, 3).astype("<f4"), np.repeat(n, 3, 0).astype("<f4")
            for data in (pos, nor):
                views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": data.nbytes})
                blob += data.tobytes()
            accessors.append({"bufferView": len(views) - 2, "componentType": 5126, "count": len(pos), "type": "VEC3", "min": pos.min(0).tolist(), "max": pos.max(0).tolist()})
            accessors.append({"bufferView": len(views) - 1, "componentType": 5126, "count": len(nor), "type": "VEC3"})
            hexed = colors.get(kind, COLORS.get(kind, "#cfc6b2"))
            rgb = [((int(hexed[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (1, 3, 5)]
            materials.append({"name": kind, "pbrMetallicRoughness": {"baseColorFactor": [*rgb, 1], "metallicFactor": 0, "roughnessFactor": 0.9}})
            meshes.append({"attributes": {"POSITION": len(accessors) - 2, "NORMAL": len(accessors) - 1}, "material": len(materials) - 1})
        head = json.dumps({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "meshes": [{"primitives": meshes}], "materials": materials, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accessors}).encode()
        head += b" " * (-len(head) % 4)
        open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(head) + len(blob)) + struct.pack("<II", len(head), 0x4E4F534A) + head + struct.pack("<II", len(blob), 0x004E4942) + blob)
        return sum(len(f) for f in self.faces.values())


def arch(wide, kind):
    """The curve over an opening from its right spring to its left one, as (along, up) from the middle of the spring line."""
    h = wide / 2
    if kind == "flat":
        return [(h, 0), (-h, 0)]
    if kind == "round":
        return [(h * math.cos(math.pi * k / 14), h * math.sin(math.pi * k / 14)) for k in range(15)]
    if kind == "ogee":
        # Out like a bow at the foot, then in and up to a thin point.
        rise = wide * 0.92
        right = [(h * ((1 - t) ** 3 + 3 * t * (1 - t) ** 2 + 0.3 * t * t * (1 - t)), rise * (1.5 * t * (1 - t) ** 2 + 1.8 * t * t * (1 - t) + t**3)) for t in (k / 10 for k in range(11))]
        return right + [(-p, q) for p, q in right[-2::-1]]
    # Two arcs whose middles lie on the spring line. The further out they are, the steeper the point.
    r = {"point": 1.0, "low": 0.62, "tall": 1.35}[kind] * wide
    x = h - r
    end = math.acos(max(-1, min(1, -x / r)))
    right = [(x + r * math.cos(end * k / 8), r * math.sin(end * k / 8)) for k in range(9)]
    if kind == "low":
        rise = wide * 0.36 / right[-1][1]
        right = [(p, q * rise) for p, q in right]
    return right + [(-p, q) for p, q in right[-2::-1]]


def opening(w):
    top = [(w["at"] + p, w["sill"] + w["spring"] + q) for p, q in arch(w["wide"], w.get("arch", "point"))]
    h = w["wide"] / 2
    return Polygon([(w["at"] - h, w["sill"]), (w["at"] + h, w["sill"]), *top]).buffer(0)


def tracery(w, inner):
    """Upright bars with small arches between them, crossed by transoms, as Perpendicular windows have. None for a single light."""
    lights, bar = w.get("lights", 1), w.get("bar", 0.13)
    if lights < 2 and not w.get("transoms"):
        return None
    x0, low, x1, top = inner.bounds
    if w.get("sash"):
        # Plain square panes, with a thicker bar where the two halves of a sash window meet.
        ups = [LineString([(x0 + (x1 - x0) * k / lights, low), (x0 + (x1 - x0) * k / lights, top)]).buffer(bar * 0.4, cap_style=2) for k in range(1, lights)]
        rows = w["sash"]
        across = [LineString([(x0, low + (top - low) * k / rows), (x1, low + (top - low) * k / rows)]).buffer(bar * (0.8 if k * 2 == rows else 0.4), cap_style=2) for k in range(1, rows)]
        return unary_union([*ups, *across, inner.difference(inner.buffer(-bar, join_style=2))]).intersection(inner)
    z0, step = w["sill"], (x1 - x0) / lights
    lines, spring = [], z0 + w["spring"] - step * 0.35
    major = w.get("major", 0)
    for k in range(1, lights):
        x = x0 + step * k
        lines.append(LineString([(x, z0), (x, top)]).buffer(bar * (0.95 if major and k % major == 0 else 0.5), cap_style=2))
    heads = [spring] + [z0 + (spring - z0) * t for t in w.get("transoms", ())]
    for z in heads:
        for k in range(lights):
            mid = x0 + step * (k + 0.5)
            curve = [(mid + p, z + q) for p, q in arch(step, "point")]
            lines.append(LineString(curve).buffer(bar * 0.42, cap_style=2))
        if z != spring:
            lines.append(LineString([(x0, z + step * 0.95), (x1, z + step * 0.95)]).buffer(bar * 0.5, cap_style=2))
    # Above the lights, twice as many narrow panels.
    if w.get("arch", "point") != "flat" and w.get("panels", True):
        z = spring + step * 0.87
        for k in range(lights):
            x = x0 + step * (k + 0.5)
            lines.append(LineString([(x, z), (x, top)]).buffer(bar * 0.36, cap_style=2))
        z += step * 1.0
        while z < top - step * 0.4:
            for k in range(lights * 2):
                mid = x0 + step / 2 * (k + 0.5)
                lines.append(LineString([(mid + p, z + q) for p, q in arch(step / 2, "point")]).buffer(bar * 0.32, cap_style=2))
            z += step * 1.35
    rim = inner.difference(inner.buffer(-bar * 0.5, join_style=2))
    return unary_union(lines + [rim]).intersection(inner)
