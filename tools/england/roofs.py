"""Finds the real roof of every building in the laser scan: gables, hips, slopes and flat roofs with their true ridges, and the chimneys on them.

Each outline is tried whole first. Where one simple roof doesn't fit, it is cut in two along its own walls, and each half is tried again.
Everything here is in meters east and north of the town's center.
"""
import math
import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon, box
from scipy import ndimage

FLAT, HIP, GABLE, SLOPE = 0, 1, 3, 4
FAR = 2.0  # A height this far off, such as a branch over the roof, counts no more than this.


def longest(ring):
    d = np.roll(ring, -1, 0) - ring
    k = np.argmax((d**2).sum(1))
    return math.atan2(d[k, 1], d[k, 0])


def straight(t, z):
    """Low end and rise of heights along t from 0 to 1, without minding a few that are far off."""
    w = np.ones_like(z)
    for _ in range(4):
        s, st, sz = w.sum(), (w * t).sum(), (w * z).sum()
        stt, stz = (w * t * t).sum(), (w * t * z).sum()
        d = s * stt - st * st
        if d < 1e-6:
            return None
        k = (s * stz - st * sz) / d
        a = (sz - k * st) / s
        w = 1 / np.maximum(0.15, np.abs(z - a - k * t))
    return a, k


def off(r):
    return np.minimum(np.abs(r), FAR).mean()


def fits(u, v, z, span):
    """The best simple roof over points given along (u) and across (v) the outline. Returns cost, kind, turned, eaves, rise and the heights it gives."""
    u0, u1, v0, v1 = span
    level = np.median(z)
    best = (off(z - level), FLAT, 0, level, 0.0, np.full_like(z, level))
    long_u = u1 - u0 >= v1 - v0
    for ridge_u in (True, False):
        c, lo, hi = (v, v0, v1) if ridge_u else (u, u0, u1)
        half = (hi - lo) / 2
        if half < 1.2:
            continue
        t = 1 - np.minimum(1, np.abs(c - (lo + hi) / 2) / half)
        got = straight(t, z)
        if got and 0.5 < got[1] < half * 2.2:
            m = got[0] + got[1] * t
            cost = off(z - m) + 0.02
            if cost < best[0]:
                best = (cost, GABLE, int(ridge_u != long_u), got[0], got[1], m)
    a, b, ca, cb = (u, v, (u0 + u1) / 2, (v0 + v1) / 2) if long_u else (v, u, (v0 + v1) / 2, (u0 + u1) / 2)
    la, lb = ((u1 - u0) / 2, (v1 - v0) / 2) if long_u else ((v1 - v0) / 2, (u1 - u0) / 2)
    if lb >= 1.5:
        ridge = la - lb if la > lb * 1.4 else 0
        t = np.minimum(1 - np.abs(b - cb) / lb, (la - np.abs(a - ca)) / max(la - ridge, 0.1)).clip(0, 1)
        got = straight(t, z)
        if got and 0.5 < got[1] < lb * 2.2:
            m = got[0] + got[1] * t
            cost = off(z - m) + 0.03
            if cost < best[0]:
                best = (cost, HIP, 0, got[0], got[1], m)
    A, w = np.stack([np.ones_like(u), u, v], 1), np.ones_like(z)
    for _ in range(4):
        try:
            p = np.linalg.solve((A * w[:, None]).T @ A + np.eye(3) * 1e-6, (A * w[:, None]).T @ z)
        except np.linalg.LinAlgError:
            break
        w = 1 / np.maximum(0.15, np.abs(z - A @ p))
    m = A @ p
    slope = math.hypot(p[1], p[2])
    if 0.06 < slope < 1.6:
        cost = off(z - m) + 0.03
        if cost < best[0]:
            best = (cost, SLOPE, (p[1], p[2]), 0.0, slope, m)
    return best


def cut(poly, angle, at, along):
    """Both sides of an outline, cut across one of its own directions."""
    c, s, B = math.cos(angle), math.sin(angle), 500
    out = []
    for a, b in ((at - B, at), (at, at + B)):
        half = [(a, -B), (b, -B), (b, B), (a, B)] if along else [(-B, a), (B, a), (B, b), (-B, b)]
        got = poly.intersection(Polygon([(x * c - y * s, x * s + y * c) for x, y in half]))
        parts = got.geoms if hasattr(got, "geoms") else [got]
        out.append([p for p in parts if p.geom_type == "Polygon" and p.area > 1.5])
    return out


class Finder:
    def __init__(self, scan, half):
        self.scan, self.half = scan, half

    def points(self, poly):
        x0, y0, x1, y1 = poly.bounds
        c = np.arange(max(0, math.floor(x0 + self.half)), min(self.half * 2, math.ceil(x1 + self.half)))
        r = np.arange(max(0, math.floor(self.half - y1)), min(self.half * 2, math.ceil(self.half - y0)))
        if not len(c) or not len(r):
            return None
        X, Y = np.meshgrid(c + 0.5 - self.half, self.half - r - 0.5)
        inner = poly.buffer(-0.55)
        use = shapely.contains_xy(inner if inner.area > 8 else poly, X, Y)
        if use.sum() < 5:
            return None
        rr, cc = np.nonzero(use)
        z = self.scan["last"][r[0] + rr, c[0] + cc]
        ok = ~np.isnan(z)
        return X[use][ok], Y[use][ok], z[ok].astype(np.float64)

    def split(self, poly, x, y, z, left, out, size):
        """Adds the roofs of one outline to `out`."""
        ring = np.asarray(poly.exterior.coords)[:-1]
        angle = longest(ring)
        co, si = math.cos(angle), math.sin(angle)
        ru, rv = ring[:, 0] * co + ring[:, 1] * si, ring[:, 1] * co - ring[:, 0] * si
        u, v = x * co + y * si, y * co - x * si
        span = (ru.min(), ru.max(), rv.min(), rv.max())
        whole = fits(u, v, z, span)
        # An outline far from a rectangle can't carry a ridge from end to end.
        full = poly.area / max(1e-6, (span[1] - span[0]) * (span[3] - span[2]))
        cost = whole[0] + (0.25 * (0.75 - full) if whole[1] in (GABLE, HIP) and full < 0.75 else 0)
        n = len(z)
        if left > 0 and n >= 14 and cost > 0.2:
            best = None
            for w, r, along in ((u, ru, True), (v, rv, False)):
                lo, hi = r.min(), r.max()
                if hi - lo < 4:
                    continue
                spots = np.linspace(lo + 1.8, hi - 1.8, min(16, max(2, int((hi - lo) / 1.4))))
                for at in np.unique(np.round(np.concatenate([r[(r > lo + 1.8) & (r < hi - 1.8)], spots]), 1)):
                    a = w < at
                    k = a.sum()
                    if k < 6 or n - k < 6:
                        continue
                    pa = (span[0], at, span[2], span[3]) if along else (span[0], span[1], span[2], at)
                    pb = (at, span[1], span[2], span[3]) if along else (span[0], span[1], at, span[3])
                    total = 0
                    for side, sp in ((a, pa), (~a, pb)):
                        su, sv = u[side], v[side]
                        # The outline may be narrower on this side of the cut.
                        sp = (max(sp[0], su.min() - 1), min(sp[1], su.max() + 1), max(sp[2], sv.min() - 1), min(sp[3], sv.max() + 1))
                        total += fits(su, sv, z[side], sp)[0] * side.sum()
                    # A cut at a real corner of the outline is likelier than one in the middle of a wall.
                    total += 0 if np.abs(r - at).min() < 0.15 else 0.8
                    if best is None or total < best[0]:
                        best = (total, at, along)
            if best and cost * n - best[0] > max(2.2, 0.05 * n):
                sides = cut(poly, angle, best[1], best[2])
                if all(sides):
                    for piece in sides[0] + sides[1]:
                        got = shapely.contains_xy(piece, x, y)
                        if got.sum() >= 5:
                            self.split(piece, x[got], y[got], z[got], left - 1, out, size)
                        else:
                            out.append((piece, None))
                    return
        out.append((poly, (whole, angle)))


def rows_of(poly, fit):
    """How OpenCities writes one roof: kind, eaves, rise and turn, with its outline. The turn of a slope is the way it faces, along a wall where it nearly is."""
    ring = np.asarray(shapely.geometry.polygon.orient(poly).exterior.coords)[:-1]
    (_, kind, turned, eaves, rise, _), angle = fit
    if kind == FLAT:
        return ring, kind, eaves, 0, 0
    if kind == SLOPE:
        # Uphill in the outline's own directions, turned back to east and north, then faced downhill.
        gu, gv = turned
        gx, gy = gu * math.cos(angle) - gv * math.sin(angle), gu * math.sin(angle) + gv * math.cos(angle)
        bearing = math.degrees(math.atan2(-gx, -gy)) % 360
        wall = -math.degrees(angle) % 90
        turn = (bearing - wall + 45) % 90 - 45
        if abs(turn) < 16:
            bearing = (bearing - turn) % 360
        return ring, kind, None, rise, round(bearing)
    return ring, kind, eaves, rise, turned
