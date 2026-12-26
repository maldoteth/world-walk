"""What seaside piers have in common: a deck on iron legs, railings with lamps, glazed shelters and light halls.

u runs across the pier and v along it. Heights are above Ordnance Datum, as in the national laser scan, until `write` moves the model's zero to the foot of the legs.
"""
import math
import numpy as np
import shapely
from gothic import Stone


class Pier(Stone):
    def __init__(self, deck, sea):
        super().__init__()
        self.deck, self.sea = deck, sea

    def beam(self, kind, a, b, r=0.12, sides=4):
        """A straight bar from a to b."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / max(np.linalg.norm(b - a), 1e-6)
        p = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
        p /= np.linalg.norm(p)
        q = np.cross(d, p)
        ring = [(math.cos(2 * math.pi * (k + 0.5) / sides) * p + math.sin(2 * math.pi * (k + 0.5) / sides) * q) * r for k in range(sides)]
        for k in range(sides):
            m, n = ring[k], ring[(k + 1) % sides]
            self.quad(kind, tuple(a + m), tuple(a + n), tuple(b + n), tuple(b + m))

    def hall(self, u0, v0, u1, v1, high, roof="lead", low=None, bays=3.2, kind="paint", rise=0.0, top=True):
        """A light hall with a window in each bay, and a flat roof or one with a ridge along v."""
        low = self.deck if low is None else low
        for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
            long = math.dist(a, b)
            n = max(1, round(long / bays))
            self.wall(a, b, low, high, [dict(at=long * (k + 0.5) / n, sill=low + 0.7, wide=long / n * 0.66, spring=max(0.5, (high - low) * 0.42), arch="round", lights=2, bar=0.09, hood=False) for k in range(n)], kind=kind, deep=0.25,
                      strings=[(high - 0.35, 0.22, 0.2)])
        if top and rise:
            self.ridge(((u0 + u1) / 2, v0), ((u0 + u1) / 2, v1), (u1 - u0) / 2 - 0.05, high, high + rise, kind=roof)
            for v, a, b in ((v0, u0, u1), (v1, u1, u0)):
                self.tri(kind, (a, v, high), (b, v, high), ((u0 + u1) / 2, v, high + rise))
        elif top:
            self.block(roof, u0 - 0.2, v0 - 0.2, u1 + 0.2, v1 + 0.2, high - 0.05, high + 0.15)

    def room(self, plan, low, high, bays=2.6, sill=0.8, head=0.5, kind="paint", trim="paint", roof="lead", glass="glass", cap=0.25):
        """Walls around any plan, given counterclockwise, with upright panes in white frames and a flat roof."""
        self.prism(kind, plan, low, high, cap=roof)
        for a, b in zip(plan, [*plan[1:], plan[0]]):
            a, b = np.array(a, float), np.array(b, float)
            long = np.linalg.norm(b - a)
            if long < 0.9:
                continue
            d = (b - a) / long
            out = np.array([d[1], -d[0]])
            n = max(1, round(long / bays))
            for k in range(n):
                p, q = a + d * (long * k / n + 0.22), a + d * (long * (k + 1) / n - 0.22)
                if high - head - low - sill > 0.4 and np.linalg.norm(q - p) > 0.35:
                    z0, z1 = low + sill, high - head
                    m = (p + q) / 2
                    self.quad(glass, (*(p + out * 0.04), z0), (*(q + out * 0.04), z0), (*(q + out * 0.04), z1), (*(p + out * 0.04), z1))
                    for s, t in (((*p, z0), (*q, z0)), ((*p, z1), (*q, z1)), ((*p, z0), (*p, z1)), ((*q, z0), (*q, z1)), ((*m, z0), (*m, z1)), ((*p, z1 - (z1 - z0) * 0.28), (*q, z1 - (z1 - z0) * 0.28))):
                        s, t = np.array(s) + (*out * 0.06, 0), np.array(t) + (*out * 0.06, 0)
                        self.beam(trim, s, t, 0.05)
            if cap:
                self.beam(trim, (*(a + out * 0.06), high - 0.02), (*(b + out * 0.06), high - 0.02), cap / 2 + 0.05)

    def hip(self, kind, plan, low, a, b, top):
        """A sloping roof from the edges of a plan, given counterclockwise, up to a ridge from a to b."""
        a, b = np.array(a, float), np.array(b, float)
        up = [tuple(a) if np.hypot(*(np.array(p) - a)) <= np.hypot(*(np.array(p) - b)) else tuple(b) for p in plan]
        for p, q, m, n in zip(plan, [*plan[1:], plan[0]], up, up[1:] + up[:1]):
            self.tri(kind, (*p, low), (*q, low), (*n, top))
            if m != n:
                self.tri(kind, (*p, low), (*n, top), (*m, top))

    def cupola(self, at, r, low, tall, kind="lead", finial="gold"):
        """A small dome on a drum, with a spike."""
        self.turned([(r, low), (r, low + tall * 0.3), (r * 1.12, low + tall * 0.32), (r * 0.95, low + tall * 0.5), (r * 0.6, low + tall * 0.68), (r * 0.15, low + tall * 0.78)], kind, 14, at)
        self.turned([(r * 0.12, low + tall * 0.76), (r * 0.16, low + tall * 0.82), (0.04, low + tall * 0.88), (0, low + tall)], finial, 8, at)

    def lamps(self, line, every=9.0, deck=None, rail="paint", post="paint-green"):
        """The railing along an edge of the deck, with its lamps. The line has the deck on its left."""
        since, deck = every / 2, self.deck if deck is None else deck
        for a, b in zip(line, line[1:]):
            a, b = np.array([*a, deck], float), np.array([*b, deck], float)
            long = np.linalg.norm(b - a)
            d = (b - a) / long
            for z, r in ((1.12, 0.05), (0.62, 0.025), (0.2, 0.025)):
                self.beam(rail, a + (0, 0, z), b + (0, 0, z), r)
            n = max(1, round(long / 1.9))
            for k in range(n):
                q = a + d * long * k / n
                self.beam(rail, q, q + (0, 0, 1.12), 0.04, 3)
            while since < long:
                q = a + d * since
                self.beam(post, q, q + (0, 0, 3.7), 0.07, 5)
                self.turned([(0.05, deck + 3.7), (0.26, deck + 3.85), (0.3, deck + 4.1), (0.16, deck + 4.35), (0, deck + 4.42)], "lamp", 8, tuple(q[:2]))
                since += every
            since -= long

    def edge(self, outline, until=math.inf, kind="paint-green"):
        """The girder under the edge of the deck."""
        for a, b in zip(outline, [*outline[1:], outline[0]]):
            if min(a[1], b[1]) <= until:
                self.beam(kind, (*a, self.deck - 0.75), (*b, self.deck - 0.75), 0.42)

    def legs(self, outline, rows, apart=6.5, kind="metal-legs"):
        """Iron legs, in rows across the deck, with crossed ties."""
        floor, low, top = shapely.Polygon(outline).buffer(-0.7), self.sea + 2.2, self.deck
        for v in rows:
            row = shapely.LineString([(-90, v), (90, v)]).intersection(floor)
            for piece in getattr(row, "geoms", [row]):
                if piece.is_empty:
                    continue
                u0, _, u1, _ = piece.bounds
                n = max(1, round((u1 - u0) / apart))
                spots = [u0 + (u1 - u0) * k / n for k in range(n + 1)]
                for k, u in enumerate(spots):
                    self.beam(kind, (u, v, self.sea - 6), (u, v, top - 0.5), 0.24, 6)
                    if k:
                        w = spots[k - 1]
                        self.beam(kind, (w, v, low), (u, v, top - 1.5), 0.05, 3)
                        self.beam(kind, (u, v, low), (w, v, top - 1.5), 0.05, 3)
                        self.beam(kind, (w, v, top - 1.2), (u, v, top - 1.2), 0.14)
                        self.beam(kind, (w, v, low - 0.2), (u, v, low - 0.2), 0.08, 3)

    def shelter(self, u, v0, v1, tall=2.3, deck=None):
        """A glazed screen along the middle, with benches and a little roof on both sides."""
        n, z = max(1, round((v1 - v0) / 3)), self.deck if deck is None else deck
        for s in (1, -1):
            for k in range(n):
                a, b = v0 + (v1 - v0) * k / n, v0 + (v1 - v0) * (k + 1) / n
                f = [(u + s * 0.12, a + 0.08, z + 0.75), (u + s * 0.12, b - 0.08, z + 0.75), (u + s * 0.12, b - 0.08, z + tall - 0.2), (u + s * 0.12, a + 0.08, z + tall - 0.2)]
                self.quad("glass", *(f if s > 0 else f[::-1]))
                self.beam("paint", (u + s * 1.7, a, z), (u + s * 1.7, a, z + tall - 0.1), 0.06)
                self.beam("paint", (u, a, z + tall - 0.4), (u + s * 1.7, a, z + tall - 0.05), 0.05, 3)
            self.block("wood-deck", u + s * 0.2, v0, u + s * 0.75, v1, z + 0.4, z + 0.48)
        self.block("paint", u - 0.1, v0, u + 0.1, v1, z, z + tall)
        self.block("lead", u - 1.95, v0 - 0.2, u + 1.95, v1 + 0.2, z + tall - 0.05, z + tall + 0.15)

    def flag(self, u, v, low, high, kind="paint-red"):
        self.beam("paint", (u, v, low), (u, v, high), 0.06)
        for f in ([(u, v, high - 1.1), (u + 1.8, v, high - 1.1), (u + 1.8, v, high), (u, v, high)],):
            self.quad(kind, *f)
            self.quad(kind, *f[::-1])

    def write(self, path, turn=0.0, colors={}):
        for kind, faces in self.faces.items():
            self.faces[kind] = [tuple((p[0], p[1], p[2] - self.sea) for p in t) for t in faces]
        return super().write(path, turn, colors)
