"""The Founder's Building of Royal Holloway in Egham, finished in 1886 after the chateau of Chambord: two courts between long brick ranges, with round turrets, cones, stacks and lanterns.
The ranges, ridges, pavilions, towers and turrets stand where the national laser scan and the map have them, at the heights measured there. The windows follow the description in the National Heritage List, entry 1028946, and their spacing is estimated.

u runs from the north-west gate to the south-east one, v runs across to the north-east, both from the octagon in the middle. Heights are above the lawns beside the long ranges.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -46.6
S = Stone()
COLORS = {"brick": "#a5523d", "ashlar": "#d8cdb4", "tile": "#94513c", "lead": "#8b918f", "glass": "#2b3238", "wood": "#4a3326", "copper": "#5d6a60"}
FOOT = -1.5
ring = lambda u, v, r, m=8, spin=None: [(u + r * math.cos((math.pi / m if spin is None else spin) + 2 * math.pi * k / m), v + r * math.sin((math.pi / m if spin is None else spin) + 2 * math.pi * k / m)) for k in range(m)]


class Face:
    """A flat wall seen from its right-hand side, with places given as (meters along, meters up, meters out)."""

    def __init__(self, a, b):
        self.a, self.long = np.array(a, float), math.dist(a, b)
        self.d = (np.array(b, float) - self.a) / self.long
        self.n = np.array([self.d[1], -self.d[0]])

    def at(self, x, z, out=0.0):
        return (*(self.a + self.d * x + self.n * out), z)

    def flat(self, kind, x0, z0, x1, z1, out=0.0):
        S.quad(kind, self.at(x0, z0, out), self.at(x1, z0, out), self.at(x1, z1, out), self.at(x0, z1, out))

    def box(self, kind, x0, z0, x1, z1, out, back=0.0, lid=True):
        self.flat(kind, x0, z0, x1, z1, out)
        S.quad(kind, self.at(x0, z0, back), self.at(x0, z0, out), self.at(x0, z1, out), self.at(x0, z1, back))
        S.quad(kind, self.at(x1, z0, out), self.at(x1, z0, back), self.at(x1, z1, back), self.at(x1, z1, out))
        if lid:
            S.quad(kind, self.at(x0, z1, out), self.at(x1, z1, out), self.at(x1, z1, back), self.at(x0, z1, back))
            S.quad(kind, self.at(x0, z0, back), self.at(x1, z0, back), self.at(x1, z0, out), self.at(x0, z0, out))

    def window(self, x, z, wide, tall, bars=1, sash=1, trim=0.17):
        """Panes in a stone frame that stands out from the bricks."""
        h = wide / 2
        self.flat("glass", x - h, z, x + h, z + tall, 0.03)
        self.box("ashlar", x - h - trim, z - 0.2, x + h + trim, z, 0.2)
        self.box("ashlar", x - h - trim, z + tall, x + h + trim, z + tall + 0.26, 0.17)
        for s in (-1, 1):
            e = sorted((x + s * h, x + s * (h + trim)))
            self.box("ashlar", e[0], z, e[1], z + tall, 0.14, lid=False)
        for k in range(1, bars + 1):
            q = x - h + wide * k / (bars + 1)
            self.flat("ashlar", q - 0.05, z, q + 0.05, z + tall, 0.09)
        for k in range(1, sash + 1):
            q = z + tall * k / (sash + 1)
            self.flat("ashlar", x - h, q - 0.05, x + h, q + 0.05, 0.08)

    def gable(self, x, z, wide, tall, back=1.6):
        """A stone gable over a window that breaks through the edge of the roof."""
        h = wide / 2
        S.tri("ashlar", self.at(x - h, z, 0.12), self.at(x + h, z, 0.12), self.at(x, z + tall, 0.12))
        S.quad("tile", self.at(x + h, z, 0.16), self.at(x + h, z, -back), self.at(x, z + tall, -back), self.at(x, z + tall, 0.16))
        S.quad("tile", self.at(x - h, z, -back), self.at(x - h, z, 0.16), self.at(x, z + tall, 0.16), self.at(x, z + tall, -back))


def wall(a, b, high, floors, step, bars=1, low=FOOT, bands=(), base=1.0, wide=1.25, posts=True, skip=()):
    """Bricks with rows of windows, stone bands and stone posts. `floors` holds (sill, height) pairs."""
    f = Face(a, b)
    f.flat("brick", 0, low, f.long, high)
    if base:
        f.box("ashlar", 0, low, f.long, base, 0.16)
    n = max(1, round(f.long / step))
    w = f.long / n
    for z in bands:
        f.box("ashlar", 0, z - 0.16, f.long, z + 0.16, 0.13)
    for k in range(n):
        for i, (z, tall) in enumerate(floors):
            if (k, i) not in skip:
                f.window(w * (k + 0.5), z, min(wide, w * 0.72), tall, bars)
    if posts:
        for k in range(n + 1):
            x = min(max(w * k, 0.16), f.long - 0.16)
            f.box("ashlar", x - 0.15, base, x + 0.15, high, 0.1, lid=False)
    return f, w, n


def edge(a, b, z, tall=1.0, kind="ashlar"):
    """The cornice and the stone rail along a roof."""
    f = Face(a, b)
    f.box("ashlar", -0.2, z - 0.55, f.long + 0.2, z, 0.42, -0.3)
    f.box("ashlar", 0, z, f.long, z + 0.18, 0.1, -0.25)
    f.box("ashlar", 0, z + tall - 0.2, f.long, z + tall, 0.14, -0.28)
    n = max(1, round(f.long / 1.25))
    for k in range(n + 1):
        x = min(max(f.long * k / n, 0.12), f.long - 0.12)
        f.box("ashlar", x - 0.11, z + 0.18, x + 0.11, z + tall - 0.2, 0.05, -0.18, lid=False)


def turret(u, v, r, high, tip, floors=(), bands=(), m=16, low=FOOT, away=None):
    """A round turret with windows on its outer side, a cornice and a cone of tiles with small lucarnes."""
    p = ring(u, v, r, m)
    for k in range(m):
        a, b = p[k], p[(k + 1) % m]
        f = Face(a, b)
        f.flat("brick", 0, low, f.long, high)
        for z in bands:
            f.box("ashlar", 0, z - 0.16, f.long, z + 0.16, 0.12)
        f.box("ashlar", 0, high - 0.6, f.long, high, 0.34, -0.3)
        if k % 2 == 0 and (away is None or f.n @ np.array(away) > -0.2):
            for z, tall in floors:
                f.flat("ashlar", 0.02, z - 0.18, f.long - 0.02, z + tall + 0.2, 0.05)
                f.flat("glass", f.long * 0.2, z, f.long * 0.8, z + tall, 0.08)
    S.turned([(r + 0.14, low), (r + 0.14, 0.95), (r - 0.02, 1.05)], "ashlar", m, (u, v))
    S.turned([(r + 0.42, high), (r * 0.62, high + (tip - high) * 0.4), (0.09, tip - 0.7)], "tile", m, (u, v))
    S.turned([(0.09, tip - 0.8), (0.24, tip - 0.5), (0.06, tip - 0.25), (0, tip)], "lead", 8, (u, v))
    for k in range(4):
        t = math.pi / 4 + math.pi / 2 * k
        o, z = np.array([math.cos(t), math.sin(t)]), high + 0.45
        s = np.array([-o[1], o[0]])
        c = np.array([u, v]) + o * r * 0.98
        f = Face(c - s * 0.4, c + s * 0.4)
        f.box("ashlar", 0, z - 0.3, 0.8, z + 1.0, 0.0, -0.9, lid=False)
        f.flat("glass", 0.2, z, 0.6, z + 0.8, 0.02)
        S.tri("ashlar", f.at(-0.08, z + 1.0, 0.02), f.at(0.88, z + 1.0, 0.02), f.at(0.4, z + 1.75, 0.02))
        S.quad("lead", f.at(0.88, z + 1.0, 0.02), f.at(0.88, z + 1.0, -1), f.at(0.4, z + 1.75, -1), f.at(0.4, z + 1.75, 0.02))
        S.quad("lead", f.at(-0.08, z + 1.0, -1), f.at(-0.08, z + 1.0, 0.02), f.at(0.4, z + 1.75, 0.02), f.at(0.4, z + 1.75, -1))


def stack(u, v, low, high, along=2.3, across=1.05):
    """A chimney of bricks with a stone foot, stone corners and a stone cap with shells."""
    S.block("ashlar", u - along / 2 - 0.12, v - across / 2 - 0.12, u + along / 2 + 0.12, v + across / 2 + 0.12, low, low + 0.7)
    S.block("brick", u - along / 2, v - across / 2, u + along / 2, v + across / 2, low, high - 0.8, top=False)
    for s in (-1, 1):
        for q in (-1, 1):
            c = (u + s * along / 2, v + q * across / 2)
            S.block("ashlar", c[0] - 0.13, c[1] - 0.13, c[0] + 0.13, c[1] + 0.13, low + 0.7, high - 0.8, top=False)
        f = Face((u - s * along / 2, v - s * across / 2), (u + s * along / 2, v - s * across / 2))
        x, z = along / 2, (low + high) / 2
        S.quad("ashlar", f.at(x, z - 0.6, 0.05), f.at(x + 0.4, z, 0.05), f.at(x, z + 0.6, 0.05), f.at(x - 0.4, z, 0.05))
    S.block("ashlar", u - along / 2 - 0.25, v - across / 2 - 0.25, u + along / 2 + 0.25, v + across / 2 + 0.25, high - 0.8, high - 0.35)
    S.block("ashlar", u - along / 2 + 0.1, v - 0.3, u + along / 2 - 0.1, v + 0.3, high - 0.35, high)


def lantern(u, v, r, low, neck, tip, m=8, kind="lead", ribs=True):
    """An open bell turret on eight posts, with curved ribs around it, and a small dome."""
    S.prism("ashlar", ring(u, v, r * 1.12, m), low, low + 0.8)
    for x, y in ring(u, v, r * 0.92, m):
        S.block("ashlar", x - 0.17 * r / 1.6, y - 0.17 * r / 1.6, x + 0.17 * r / 1.6, y + 0.17 * r / 1.6, low + 0.8, neck, top=False)
    S.prism("wood", ring(u, v, r * 0.7, m), low + 0.8, neck, top=False)
    S.prism("ashlar", ring(u, v, r * 1.16, m), neck, neck + 0.45, bottom=True)
    h = tip - neck - 0.45
    S.turned([(r * 1.02, neck + 0.45), (r * 1.0, neck + 0.45 + h * 0.18), (r * 0.8, neck + 0.45 + h * 0.36), (r * 0.42, neck + 0.45 + h * 0.5), (r * 0.26, neck + 0.45 + h * 0.56), (r * 0.26, neck + 0.45 + h * 0.72), (r * 0.36, neck + 0.45 + h * 0.74), (0.12, neck + 0.45 + h * 0.86), (0.07, tip - 0.3), (0, tip)], kind, 16, (u, v))


# The long ranges: four floors and an attic, with stacks on both sides of the ridge.
FLOORS = [(1.7, 2.1), (5.5, 2.3), (9.4, 2.2), (13.2, 1.9)]
BANDS = [4.9, 8.8, 12.6]
EAVES, RIDGE = 16.9, 21.2
STACKS = [17.4, 25.0, 44.0, 51.2]
for s in (1, -1):
    face = lambda a, b, out: ((a, out), (b, out)) if out * s < 45 else ((b, out), (a, out))
    mid = 45.0 * s
    for e in (1, -1):
        for lift, away in ((52.1, s), (38.4, -s)):
            # From the pavilion in the middle to the one on the corner: plain wall, a splayed bay, plain wall, the pavilion with two turrets, and the same again.
            stops = [6.4, 14.6, 20.4, 28.8, 38.0, 45.6, 51.0, 61.2]
            for k, (p, q) in enumerate(zip(stops, stops[1:])):
                deep = {1: 1.1, 3: 1.3, 5: 1.1}.get(k, 0)
                v = lift * s + away * deep
                a, b = (e * p, v), (e * q, v)
                if (b[0] - a[0]) * away > 0:
                    a, b = b, a
                if k in (1, 5):  # A bay with splayed sides.
                    d = 1.3 if b[0] > a[0] else -1.3
                    in_a, in_b, a, b = (a[0], v - away * deep), (b[0], v - away * deep), (a[0] + d, v), (b[0] - d, v)
                    for p0, p1 in ((in_a, a), (b, in_b)):
                        wall(p0, p1, EAVES + 1.2, FLOORS, 9, 0, bands=BANDS, wide=0.8, posts=False)
                        edge(p0, p1, EAVES + 1.2)
                    f, _, _ = wall(a, b, EAVES + 1.2, FLOORS, 9, 2, bands=BANDS, wide=2.1)
                    edge(a, b, EAVES + 1.2)
                    f.gable(f.long / 2, EAVES + 2.1, f.long * 0.86, 1.9, 3.4)
                    S.prism("lead", [in_a, a, b, in_b], EAVES + 1.0, EAVES + 1.15)
                elif k == 3:  # Flat, with stone columns in pairs and a turret at each end.
                    f, w, n = wall(a, b, EAVES + 1.6, FLOORS + [(16.4, 1.3)], 3.0, 1, bands=BANDS + [15.9], posts=False)
                    for x in (0.45, 0.95, f.long / 2 - 1.78, f.long / 2 + 1.78, f.long - 0.95, f.long - 0.45):
                        for z0, z1 in ((1.0, 4.7), (5.1, 8.6), (9.0, 12.4), (12.8, 15.7)):
                            f.box("ashlar", x - 0.16, z0, x + 0.16, z1, 0.34)
                    edge(a, b, EAVES + 1.6)
                    f.gable(f.long / 2, EAVES + 2.6, 5.0, 2.5, 4.0)
                    f.window(f.long / 2, EAVES + 2.8, 1.0, 1.0, 0, 0)
                    for u in (p + 0.4, q - 0.4):
                        S.block("brick", e * u - 0.02, v - away * deep, e * u + 0.02, v, FOOT, EAVES + 1.6)
                else:
                    f, w, n = wall(a, b, EAVES, FLOORS, 3.0, 1, bands=BANDS)
                    edge(a, b, EAVES)
                    for i in range(n):  # Attic windows.
                        if i % 2 == 0 or n < 3:
                            f.box("ashlar", w * (i + 0.5) - 0.8, EAVES, w * (i + 0.5) + 0.8, EAVES + 1.7, 0.1, -1.6, lid=False)
                            f.window(w * (i + 0.5), EAVES + 0.35, 0.9, 1.15, 0, 1, 0.1)
                            f.gable(w * (i + 0.5), EAVES + 1.7, 1.9, 1.15, 2.6)
        for u in STACKS:
            for v in (40.6, 49.6):
                stack(e * u, v * s, EAVES, 24.4)
        for v in (40.0, 50.2):
            for u in (31.2, 35.6):
                stack(e * u, v * s, EAVES + 0.6, 24.5, 1.5, 1.5)
    S.ridge((-62, mid), (62, mid), 6.2, EAVES + 0.15, RIDGE, "tile", rolls=0)
    S.block("lead", -62, min(38.7 * s, 51.8 * s), 62, max(38.7 * s, 51.8 * s), EAVES - 0.1, EAVES + 0.05)
    S.block("lead", -62, mid - 0.16, 62, mid + 0.16, RIDGE - 0.1, RIDGE + 0.12)

    # The pavilions in the middle and on the corners, one floor taller, each with four round turrets.
    for c in (-68.4, 0, 68.4):
        half_u, v0, v1, top = 6.5 if c == 0 else 6.9, 38.2, 52.4, 23.2
        lo, hi = min(v0 * s, v1 * s), max(v0 * s, v1 * s)
        corners = [(c - half_u, lo), (c + half_u, lo), (c + half_u, hi), (c - half_u, hi)]
        tall = FLOORS + [(17.4, 2.2), (20.6, 1.4)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            out = abs(m[1]) > 50 or abs(m[0]) > 70
            f, w, n = wall(a, b, top, tall if out or abs(m[1]) < 40 else tall[-2:], 3.4, 1, bands=BANDS + [16.6, 20.1], wide=1.4)
            edge(a, b, top)
            if out:  # A shallow stone porch of windows up the middle.
                f.box("brick", f.long / 2 - 2.1, FOOT, f.long / 2 + 2.1, top, 1.0)
                g = Face(f.at(f.long / 2 - 2.1, 0, 1.0)[:2], f.at(f.long / 2 + 2.1, 0, 1.0)[:2])
                for z, h in tall:
                    g.window(2.1, z, 2.3, h, 2)
                for z in BANDS + [16.6, 20.1]:
                    g.box("ashlar", 0, z - 0.16, 4.2, z + 0.16, 0.14)
                for x in (0.3, 3.9):
                    g.box("ashlar", x - 0.2, 1.0, x + 0.2, top, 0.22)
                edge(g.at(0, 0)[:2], g.at(4.2, 0)[:2], top)
                g.gable(2.1, top + 1.0, 3.8, 2.9, 3.6)
                g.window(2.1, top + 0.5, 1.1, 1.5, 1, 1)
        for u, v in corners:
            o = (u - c, v - mid)
            turret(u, v, 2.05, top + 0.9, 29.7, tall, BANDS + [16.6, 20.1], away=o)
        z0, w, d = top + 0.1, half_u - 0.6, (v1 - v0) / 2 - 0.6
        if c:  # A steep roof of tiles.
            for f0, f1, z, y in ((1, 0.42, z0, 29.4),):
                p, q = ([(c - w * k, mid - d * k), (c + w * k, mid - d * k), (c + w * k, mid + d * k), (c - w * k, mid + d * k)] for k in (f0, f1))
                for i in range(4):
                    S.quad("tile", (*p[i], z), (*p[(i + 1) % 4], z), (*q[(i + 1) % 4], y), (*q[i], y))
                S.prism("lead", q, y - 0.05, y + 0.3)
            lantern(c, mid, 1.0, 29.6, 30.6, 32.2)
        else:  # A dome of lead with a bell turret.
            for (k0, y0), (k1, y1) in zip([(1, z0), (0.97, 25.4), (0.86, 27.0), (0.66, 28.2), (0.36, 29.0)], [(0.97, 25.4), (0.86, 27.0), (0.66, 28.2), (0.36, 29.0), (0.2, 29.2)]):
                p, q = ([(c - w * k, mid - d * k), (c + w * k, mid - d * k), (c + w * k, mid + d * k), (c - w * k, mid + d * k)] for k in (k0, k1))
                for i in range(4):
                    S.quad("tile" if k0 > 0.7 else "lead", (*p[i], y0), (*p[(i + 1) % 4], y0), (*q[(i + 1) % 4], y1), (*q[i], y1))
            lantern(c, mid, 1.2, 28.9, 30.4, 32.4)
        for x, y in ((c - 3.4, mid - 4.4), (c + 3.4, mid - 4.4), (c - 3.4, mid + 4.4), (c + 3.4, mid + 4.4)):
            stack(x, y, top, 29.4, 1.9, 1.0)

# The ranges across the ends: tall windows in six bays on each side of a gate tower.
arched = lambda at, sill, wide, spring, lights=2, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="round", lights=lights, bar=0.16, panels=False, stone="ashlar", **k)
square = lambda at, sill, wide, spring, lights=4, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="flat", lights=lights, bar=0.16, panels=False, transoms=(0.55,), **k)
for e in (1, -1):
    rise = 0 if e > 0 else 3.4  # The ground is higher at the north-west gate.
    for s in (1, -1):
        for u, out in ((73.6, 1), (62.6, -1)):
            a, b = (e * u, s * 7.4), (e * u, s * 38.2)
            if (b[1] - a[1]) * e * out < 0:
                a, b = b, a
            f = Face(a, b)
            w = f.long / 6
            S.wall(a, b, FOOT, 15.8, [arched(w * (k + 0.5), 8.9, 2.5, 3.6, transoms=(0.5,)) for k in range(6)] + ([square(w * (k + 0.5), 3.0 + rise * 0.6, 3.0, 3.2 - rise * 0.35) for k in range(6)] if out > 0 else []), kind="brick", deep=0.5)
            for z in (8.2, 13.2):
                f.box("ashlar", 0, z - 0.2, f.long, z + 0.2, 0.18)
            f.box("ashlar", 0, FOOT, f.long, 1.0 + rise, 0.2)
            for k in range(7):
                x = min(max(w * k, 0.35), f.long - 0.35)
                f.box("ashlar", x - 0.34, 1.0 + rise, x + 0.34, 15.3, 0.4)
                S.pinnacle(*f.at(x, 0, 0.1)[:2], 15.8, 18.6, 0.3)
            edge(a, b, 15.8)
            if out > 0:
                for k in range(1, 6, 2):
                    p = f.at(w * k, 0, -1.5)
                    S.block("ashlar", p[0] - 0.7, p[1] - 1.1, p[0] + 0.7, p[1] + 1.1, 15.8, 16.6)
                    S.block("brick", p[0] - 0.55, p[1] - 0.95, p[0] + 0.55, p[1] + 0.95, 16.6, 19.6)
                    S.block("ashlar", p[0] - 0.75, p[1] - 1.15, p[0] + 0.75, p[1] + 1.15, 19.6, 20.2)
    S.ridge((e * 68.1, -38), (e * 68.1, 38), 5.3, 15.9, 18.3, "tile", rolls=0)
    # The gate tower: a high arch, a clock, four round turrets and an open crown.
    u0, u1, top = sorted((e * 61.6, e * 75.4))[0], sorted((e * 61.6, e * 75.4))[1], 22.6
    corners = [(u0, -7.3), (u1, -7.3), (u1, 7.3), (u0, 7.3)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        f = Face(a, b)
        front = abs(a[0] - b[0]) < 0.1
        m = f.long / 2
        S.wall(a, b, FOOT, top, [dict(at=m, sill=0.05 + rise, wide=4.2, spring=4.6 - rise * 0.35, arch="round", door=True), square(m, 10.6, 3.4, 3.2, 4), arched(m - 4.3, 10.4, 1.5, 2.7, 2), arched(m + 4.3, 10.4, 1.5, 2.7, 2), square(m - 4.3, 3.4 + rise * 0.6, 1.5, 2.9 - rise * 0.3, 2), square(m + 4.3, 3.4 + rise * 0.6, 1.5, 2.9 - rise * 0.3, 2)] if front else [square(m, 18.0, 2.4, 2.2, 3)], kind="brick", deep=0.7)
        for z in (8.6, 9.6, 15.4, 16.4):
            f.box("ashlar", 0, z - 0.18, f.long, z + 0.18, 0.22)
        edge(a, b, top)
        if front:
            for x in (m - 2.7, m + 2.7):
                f.box("ashlar", x - 0.42, FOOT, x + 0.42, top, 0.5)
            # The clock.
            c = f.at(m, 19.2)
            disc = lambda r, out: [f.at(m + r * math.cos(2 * math.pi * k / 24), 19.2 + r * math.sin(2 * math.pi * k / 24), out) for k in range(24)]
            for r, out, kind in ((1.75, 0.2, "ashlar"), (1.35, 0.26, "paint")):
                p = disc(r, out)
                for k in range(24):
                    S.tri(kind, f.at(m, 19.2, out), p[k], p[(k + 1) % 24])
            S.quad("wood", f.at(m - 0.05, 19.2, 0.3), f.at(m + 0.05, 19.2, 0.3), f.at(m + 0.05, 20.35, 0.3), f.at(m - 0.05, 20.35, 0.3))
            S.quad("wood", f.at(m, 19.15, 0.3), f.at(m + 0.75, 19.15, 0.3), f.at(m + 0.75, 19.25, 0.3), f.at(m, 19.25, 0.3))
            f.gable(m, top + 1.0, 5.4, 2.4, 1.0)
    S.block("lead", u0 + 0.3, -7, u1 - 0.3, 7, top - 0.2, top)
    c = e * 68.5
    for u, v in corners + [(e * 75.6, -3.2), (e * 75.6, 3.2)]:
        turret(u, v, 1.0, 21.6 if abs(v) > 5 else 9.8, 25.2 if abs(v) > 5 else 12.2, [(11, 1.6), (17.8, 1.6)] if abs(v) > 5 else (), (8.6, 9.6, 15.4, 16.4) if abs(v) > 5 else (8.6,), 12)
    S.prism("ashlar", ring(c, 0, 4.9), top, 25.4)
    S.prism("ashlar", ring(c, 0, 5.2), 25.4, 25.9)
    for k in range(8):  # Buttresses that lean in on the lantern, each under an urn.
        t = 2 * math.pi * k / 8 + math.pi / 8
        o = np.array([math.cos(t), math.sin(t)])
        x, y = np.array([c, 0]) + o * 4.4
        S.pinnacle(x, y, 25.9, 30.2, 0.36)
        S.flyer((x, y, 28.4), (*(np.array([c, 0]) + o * 2.4), 32.0), 0.45, 0.55, 1.4)
    lantern(c, 0, 2.9, 25.9, 32.6, 40.4)

# The low range between the courts, with the octagon over its middle.
for s in (1, -1):
    for u in (5.8, -5.8):
        a, b = (u, s * 5.2), (u, s * 38.2)
        if (b[1] - a[1]) * u < 0:
            a, b = b, a
        f = Face(a, b)
        w = f.long / 10
        sill = 5.4 if u > 0 else 8.3
        S.wall(a, b, FOOT, 12.4, [arched(w * (k + 0.5), sill, 1.7, 10.4 - sill, transoms=(0.5,) if u > 0 else ()) for k in range(10)], kind="brick", deep=0.45)
        f.box("ashlar", 0, sill - 0.6, f.long, sill - 0.2, 0.18)
        for k in range(11):
            x = min(max(w * k, 0.25), f.long - 0.25)
            f.box("ashlar", x - 0.24, sill - 0.2, x + 0.24, 11.9, 0.26)
        edge(a, b, 12.4, 0.9)
S.ridge((0, -38), (0, 38), 5.6, 12.4, 14.9, "tile", rolls=0)
for a, b in zip(ring(0, 0, 5.9), ring(0, 0, 5.9)[1:] + ring(0, 0, 5.9)[:1]):
    long = math.dist(a, b)
    S.wall(a, b, FOOT, 18.2, [arched(long / 2, 13.4, 1.7, 2.4), arched(long / 2, 5.6, 1.7, 3.6)], kind="brick", strings=(), deep=0.5)
    f = Face(a, b)
    for z in (12.6, 17.0):
        f.box("ashlar", 0, z - 0.2, long, z + 0.2, 0.2)
    edge(a, b, 18.2)
for x, y in ring(0, 0, 5.9):
    S.pinnacle(x, y, 12.0, 22.0, 0.5)
S.turned([(5.5, 18.3), (5.2, 20.2), (4.3, 22.0), (3.0, 23.2), (2.3, 23.5)], "tile", 8, (0, 0))
lantern(0, 0, 2.3, 23.3, 27.6, 34.0)

# The covered walks around the courts: round arches on stone piers. The north-west court lies higher.
for u, face, high, floor in ((9.2, 1, 4.1, 0.2), (59.2, -1, 4.1, 0.2), (-9.2, -1, 7.4, 1.8), (-59.0, 1, 7.4, 3.2)):
    for s in (1, -1):
        a, b = (u, s * 6.6), (u, s * 37.4)
        if (b[1] - a[1]) * face < 0:
            a, b = b, a
        n = 12
        w = math.dist(a, b) / n
        S.wall(a, b, FOOT, high - 0.9, [dict(at=w * (k + 0.5), sill=floor, wide=1.8, spring=min(2.0, high - 0.9 - floor - 1.25), arch="round", through=1.0) for k in range(n)], strings=[(high - 1.0, 0.3, 0.2)])
        edge(a, b, high - 0.9, 0.9)
        back = u - face * 3.1
        S.block("lead", min(u, back), s * 6.6, max(u, back), s * 37.4, high - 1.1, high - 0.9, bottom=True)
    f = Face(*(((u, -6.6), (u, 6.6)) if face > 0 else ((u, 6.6), (u, -6.6))))
    f.box("ashlar", 0, FOOT, f.long, floor + 0.6, 1.2, -3)
    for x in (1.0, 4.6, 8.6, 12.2):
        f.box("ashlar", x - 0.3, floor, x + 0.3, high + 0.6, 0.9, 0.3)
    f.box("ashlar", 0, high + 0.6, f.long, high + 1.4, 1.1, -3)
# The two statues, of the queen in one court and of Thomas and Jane Holloway in the other.
for u, floor in ((34.0, 0.1), (-34.0, 2.5)):
    S.block("ashlar", u - 1.9, -1.9, u + 1.9, 1.9, floor - 1, floor + 0.5)
    S.block("ashlar", u - 1.0, -1.0, u + 1.0, 1.0, floor + 0.5, floor + 3.0)
    S.turned([(0.62, floor + 3.0), (0.6, floor + 4.0), (0.42, floor + 4.6), (0.46, floor + 5.1), (0.16, floor + 5.4), (0.2, floor + 5.7), (0, floor + 5.95)], "ashlar", 10, (u, 0))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
