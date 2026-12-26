"""The Princess Anne, the last of the giant hovercraft that carried cars over the English Channel until 2000. It stands on its slack rubber skirt at the Hovercraft Museum in Lee-on-the-Solent.
The position, the length and the heights of the hull, the cabin, the pylons and the fins come from the national laser scan. The windows, the ribs, the bow door, the propellers and the colors follow openly licensed photos on Wikimedia Commons.

u runs from the stern to the bow and v to port, from the middle of the hull. Heights are above the ground.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = 306
S = Stone()
COLORS = {"paint": "#dcdbd3", "paint shade": "#c3c2b9", "paint red": "#b5362b", "paint orange": "#cf4a30", "paint black": "#222426", "paint skirt": "#2b2b2c", "glass": "#20262b", "metal": "#8b8d8d", "paint yellow": "#d9a32e"}
WIDE = 10.3
# The outline of the hull on one side, from the stern to the bow.
SIDE = [(-26.7, 0), (-26.7, 8.6), (-26.2, 9.6), (-25.2, 10.2), (-24, WIDE), (-18, WIDE), (-12, WIDE), (-6, WIDE), (0, WIDE), (6, WIDE), (12, WIDE), (15, 10.05), (17.5, 9.45), (19.7, 8.4), (21.6, 7.0), (23.1, 5.3), (24.0, 3.7)]


def smooth(line, step=0.75):
    out = [np.array(line[0], float)]
    for a, b in zip(line, line[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, round(math.dist(a, b) / step))
        out += [a + (b - a) * k / n for k in range(1, n + 1)]
    return out


HALF = smooth(SIDE)


def roof(v):
    return 5.1 - 0.72 * (abs(v) / 9.2) ** 2


def outward(line, k):
    a, b = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
    d = (b - a) / max(1e-6, math.dist(a, b))
    return np.array([-d[1], d[0]])


def skin(levels, kind, line=HALF, first=1):
    """A band around both sides of the hull: (how far outside the outline, height) pairs, from the bottom up."""
    for (o0, z0), (o1, z1) in zip(levels, levels[1:]):
        for k in range(first, len(line) - 1):
            n0, n1 = outward(line, k), outward(line, k + 1)
            p = [(*(line[k] + n0 * o0), z0), (*(line[k + 1] + n1 * o0), z0), (*(line[k + 1] + n1 * o1), z1), (*(line[k] + n0 * o1), z1)]
            m = [(x, -y, z) for x, y, z in p]
            S.quad(kind, p[1], p[0], p[3], p[2])
            S.quad(kind, m[0], m[1], m[2], m[3])


# The skirt hangs slack and lies in folds on the ground.
rng = np.random.default_rng(4)
fold = np.interp(np.arange(len(HALF)), np.arange(0, len(HALF), 3), rng.uniform(-0.25, 0.3, len(range(0, len(HALF), 3))))
fold[:3] = 0
for side in (1, -1):
    rows = [(0.02, 2.02, 0), (0.22, 1.75, 0.2), (0.42, 1.2, 0.5), (0.72, 0.6, 0.9), (1.05, 0.18, 1.2), (1.35, 0.02, 1.3), (1.4, -0.3, 1.3)]
    for (o0, z0, f0), (o1, z1, f1) in zip(rows, rows[1:]):
        for k in range(len(HALF) - 1):
            at = lambda j, o, f, z: (*((HALF[j] + outward(HALF, j) * (o + f * fold[j if side > 0 or j < 3 else len(HALF) + 1 - j] * 0.8)) * (1, side)), z)
            a, b, c, d = at(k, o0, f0, z0), at(k + 1, o0, f0, z0), at(k + 1, o1, f1, z1), at(k, o1, f1, z1)
            S.quad("paint skirt", *((a, b, c, d) if side > 0 else (d, c, b, a)))
# Over the bow the skirt is one deep curtain.
for v0, v1 in zip(np.linspace(-4.6, 4.6, 11), np.linspace(-4.6, 4.6, 11)[1:]):
    for (o0, z0), (o1, z1) in zip([(0.1, 2.02), (0.5, 1.6), (0.75, 0.8), (1.15, 0.2), (1.45, -0.3)], [(0.5, 1.6), (0.75, 0.8), (1.15, 0.2), (1.45, -0.3)]):
        bulge = lambda v: 23.2 + 1.5 * (1 - (v / 4.61) ** 2) ** 0.5
        S.quad("paint skirt", (bulge(v0) + o1, v0, z1), (bulge(v1) + o1, v1, z1), (bulge(v1) + o0, v1, z0), (bulge(v0) + o0, v0, z0))

# The hull: a red band, white ribs, the window band and the rounded edge of the roof.
skin([(0.02, 1.95), (0.02, 2.5)], "paint red", first=0)
skin([(0.10, 2.5), (0.0, 3.1), (-0.12, 3.95), (-0.35, 4.2), (-0.85, 4.38), (-1.2, 4.42)], "paint", first=0)
for z in (2.56, 2.7, 2.84, 2.98):
    skin([(0.02, z), (0.13, z + 0.02), (0.13, z + 0.055), (0.0, z + 0.075)], "paint shade", first=0)
for z in (1.98, 2.46):
    skin([(0.0, z), (0.14, z), (0.14, z + 0.06), (0.0, z + 0.06)], "paint shade" if z > 2 else "paint black", first=0)
inner = [p + outward(HALF, k) * -1.2 for k, p in enumerate(HALF)]
for a, b in zip(inner, inner[1:]):
    n = 6
    for k in range(-n, n):
        t0, t1 = k / n, (k + 1) / n
        q = [(a[0], a[1] * t0), (b[0], b[1] * t0), (b[0], b[1] * t1), (a[0], a[1] * t1)]
        z = [roof(v) if abs(t) < 1 else 4.42 for (u, v), t in zip(q, (t0, t0, t1, t1))]
        S.quad("paint", *[(u, v, h) for (u, v), h in zip(q, z)])
# Seams across the roof.
for u in np.arange(-24, 22, 3.0):
    edge = np.interp(u, [p[0] for p in inner[4:]], [p[1] for p in inner[4:]])
    for v0, v1 in zip(np.linspace(-edge, edge, 9), np.linspace(-edge, edge, 9)[1:]):
        S.quad("paint shade", (u, v0, roof(v0) + 0.02), (u + 0.09, v0, roof(v0) + 0.02), (u + 0.09, v1, roof(v1) + 0.02), (u, v1, roof(v1) + 0.02))

# Along the sides: windows with rounded corners, doors, life rafts in white drums, and rails.
walk = [0.0]
for a, b in zip(HALF, HALF[1:]):
    walk.append(walk[-1] + math.dist(a, b))
spot = lambda s: np.array([np.interp(s, walk, [p[i] for p in HALF]) for i in (0, 1)])


def on(s, out, z, side):
    d = spot(min(s + 0.2, walk[-1])) - spot(max(s - 0.2, 0))
    d /= math.hypot(*d)
    p = spot(s) + np.array([-d[1], d[0]]) * out
    return (p[0], p[1] * side, z)


def pane(s, wide, low, high, side, kind="glass", out=0.05, r=0.13):
    shape = [(-wide / 2 + r, low), (wide / 2 - r, low), (wide / 2, low + r), (wide / 2, high - r), (wide / 2 - r, high), (-wide / 2 + r, high), (-wide / 2, high - r), (-wide / 2, low + r)]
    lean = lambda z: out - 0.12 * (z - 3.1) / 0.85
    q = [on(s + x, lean(z), z, side) for x, z in shape]
    for k in range(1, len(q) - 1):
        S.tri(kind, *((q[0], q[k], q[k + 1]) if side < 0 else (q[0], q[k + 1], q[k])))


start = walk[next(k for k, p in enumerate(HALF) if p[0] >= -23.4)]
doors = (start + 13.6, start + 33.2)
s = start
while s < walk[-1] - 3.4:
    for side in (1, -1):
        if any(abs(s - d) < 0.85 for d in doors):
            continue
        pane(s, 1.12, 3.1, 3.92, side, "paint shade", 0.035)
        pane(s, 0.98, 3.17, 3.85, side)
    s += 1.24
for d in doors:
    for side in (1, -1):
        pane(d, 1.2, 2.5, 4.0, side, "paint shade", 0.13, 0.1)
        pane(d, 1.06, 2.56, 3.94, side, "paint", 0.15, 0.1)
        pane(d, 0.4, 3.3, 3.75, side, "glass", 0.17, 0.08)
for side in (1, -1):
    for x in (6, 12.4, 19.5, 26.5, 31, 36.5):
        a, b = np.array(on(start + x - 0.6, 0.42, 2.42, side)), np.array(on(start + x + 0.6, 0.42, 2.42, side))
        d = (b - a) / 6
        for k in range(12):
            t0, t1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
            n = np.array([-d[1], d[0], 0]) / math.hypot(d[0], d[1])
            ring = lambda p, t, r: tuple(p + n * r * math.cos(t) + np.array([0, 0, r * math.sin(t)]))
            for i in range(6):
                r = 0.33 if i in (1, 4) else 0.3
                S.quad("paint shade" if i in (1, 4) else "paint", ring(a + d * i, t1, r), ring(a + d * i, t0, r), ring(a + d * (i + 1), t0, r), ring(a + d * (i + 1), t1, r))
            for p, turn in ((a, 1), (b, -1)):
                S.tri("paint shade", tuple(p), *((ring(p, t0, 0.3), ring(p, t1, 0.3)) if turn > 0 else (ring(p, t1, 0.3), ring(p, t0, 0.3))))
    # The platform by the forward door, with its white rail.
    line = [on(start + x, 0.85, 0, side) for x in np.linspace(30.5, 37, 8)]
    for p, q in zip(line, line[1:]):
        for z in (2.5, 2.95, 3.25):
            S.beam("paint", (p[0], p[1], z), (q[0], q[1], z), 0.025, 0.025)
        S.beam("paint", (p[0], p[1], 2.05), (p[0], p[1], 3.25), 0.025, 0.025)
        a, b = on(start + 30.5, 0, 0, side), on(start + 37, 0, 0, side)
    for p, q, i, j in zip(line, line[1:], np.linspace(30.5, 37, 8), np.linspace(30.5, 37, 8)[1:]):
        c, d = on(start + j, 0, 0, side), on(start + i, 0, 0, side)
        f = [(p[0], p[1], 2.08), (q[0], q[1], 2.08), (c[0], c[1], 2.08), (d[0], d[1], 2.08)]
        S.quad("metal", *(f if side < 0 else f[::-1]))

# The bow door leans out over the skirt, with ribs down its front.
B, T, H = 24.0, 26.75, 3.75
front = lambda z: B + 0.75 + (T - B - 0.75) * min(1, (z - 2.0) / 2.5)
for z0, z1 in ((2.0, 3.2), (3.2, 4.5), (4.5, 4.8), (4.8, 5.02)):
    u0, u1 = front(z0) - (0.25 if z0 >= 4.8 else 0), front(z1) - (0.25 if z1 > 4.7 else 0) - (0.3 if z1 > 5 else 0)
    S.quad("paint", (u0, -H, z0), (u0, H, z0), (u1, H, z1), (u1, -H, z1))
    for s in (1, -1):
        p = [(20.5, s * H, z0), (u0, s * H, z0), (u1, s * H, z1), (20.5, s * H, z1)]
        S.quad("paint", *(p if s < 0 else p[::-1]))
S.quad("paint", (20.5, -H, 5.02), (front(5) - 0.55, -H, 5.02), (front(5) - 0.55, H, 5.02), (20.5, H, 5.02))
S.quad("paint black", (B - 1, H, 2.0), (front(2), H, 2.0), (front(2), -H, 2.0), (B - 1, -H, 2.0))
for v in np.arange(-H + 0.22, H, 0.3):
    S.beam("paint shade", (front(2.05) + 0.02, v, 2.05), (front(3.75) + 0.02, v, 3.75), 0.045, 0.05)
for v in (-3.0, -1.5, 0, 1.5, 3.0):
    u0, u1 = front(4.0) + 0.03, front(4.45) + 0.03
    S.quad("glass", (u0, v - 0.13, 4.0), (u0, v + 0.13, 4.0), (u1, v + 0.13, 4.45), (u1, v - 0.13, 4.45))
S.block("paint red", 23.6, -H - 0.1, 24.9, H + 0.1, 1.92, 2.1, bottom=True)

# The control cabin, high over the bow, with windows all around.
c, hull = 0.0, 5.0
plan = lambda g: [(18.6 + g * 0.3, -1.6 + g), (22.3 - g * 1.5, -1.6 + g), (23.5 - g * 2.2, -0.8 + g * 0.5), (23.5 - g * 2.2, 0.8 - g * 0.5), (22.3 - g * 1.5, 1.6 - g), (18.6 + g * 0.3, 1.6 - g)]
low, sill, top = plan(0), plan(0.05), plan(0.28)
for k in range(6):
    j = (k + 1) % 6
    S.quad("paint", (*low[k], hull - 0.4), (*low[j], hull - 0.4), (*sill[j], 6.25), (*sill[k], 6.25))
    S.quad("paint", (*sill[k], 6.25), (*sill[j], 6.25), (*top[j], 7.2), (*top[k], 7.2))
    a, b, a2, b2 = (np.array(p, float) for p in (sill[k], sill[j], top[k], top[j]))
    long = math.dist(a, b)
    if k == 5:
        continue
    d = (b - a) / long
    n = np.array([d[1], -d[0]]) * 0.03
    count = max(1, round(long / 1.15))
    for i in range(count):
        t0, t1 = (i + 0.08) / count, (i + 0.92) / count
        S.quad("glass", (*(a + (b - a) * t0 + n), 6.33), (*(a + (b - a) * t1 + n), 6.33), (*(a2 + (b2 - a2) * t1 + n), 7.1), (*(a2 + (b2 - a2) * t0 + n), 7.1))
lid = [(u + (0.12 if u > 21 else -0.1), v * 1.08) for u, v in plan(0.26)]
S.prism("paint", lid, 7.2, 7.42, bottom=True)
S.prism("paint shade", plan(0.5), 7.42, 7.6)
S.block("paint", 18.9, -0.6, 20.1, 0.6, 7.5, 8.15)
S.turned([(0.22, 8.1), (0.16, 8.9), (0.3, 8.95), (0.3, 9.05), (0, 9.1)], "paint", 10, (19.5, 0))
S.beam("paint black", (19.5, -1.15, 9.2), (19.5, 1.15, 9.2), 0.12, 0.09)
S.turned([(0.05, 9.0), (0.05, 9.9), (0.12, 9.9), (0.12, 10.15), (0, 10.2)], "metal", 8, (19.0, 0.35))
for v in (-0.9, 0.9):
    S.turned([(0.02, 7.5), (0.015, 9.6)], "metal", 5, (21.6, v))
# The mast with the lamps, in the middle of the roof.
S.beam("paint orange", (3.4, 0, 5.0), (3.4, 0, 7.4), 0.2, 0.14)
S.beam("paint orange", (3.4, -0.95, 7.35), (3.4, 0.95, 7.35), 0.12, 0.1)
for v in (-0.8, 0.8):
    S.turned([(0.09, 7.4), (0.09, 7.65), (0, 7.68)], "paint yellow", 8, (3.4, v))
S.turned([(0.05, 7.4), (0.05, 8.3), (0.13, 8.3), (0.13, 8.55), (0, 8.6)], "metal", 8, (3.4, 0))
for u, v in ((4.6, 3.6), (4.6, -3.6), (-3.5, 3.4), (-3.5, -3.4), (15.9, 3.2), (15.9, -3.2), (-13.0, 3.3), (-13.0, -3.3)):
    S.block("paint shade", u - 0.9, v - 0.6, u + 0.9, v + 0.6, 4.7, 5.35)
    S.block("paint black", u - 0.7, v - 0.4, u + 0.7, v + 0.4, 5.35, 5.38)
for v in (-2.2, 2.2):
    # The walkway over the roof.
    for u0 in np.arange(-22, 17, 3.0):
        S.beam("metal", (u0, v, roof(v)), (u0, v, roof(v) + 0.75), 0.02, 0.02)
        S.beam("metal", (u0, v, roof(v) + 0.75), (u0 + 3, v, roof(v) + 0.75), 0.02, 0.02)


def loft(kind, rings, cap=True):
    for a, b in zip(rings, rings[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            S.quad(kind, a[k], a[j], b[j], b[k])
    if cap:
        t = rings[-1]
        for k in range(1, len(t) - 1):
            S.tri(kind, t[0], t[k], t[k + 1])


def leaf(u, v, z, long, thick, turn=0.0, n=12):
    """A section like that of a wing, rounded in front and slim behind."""
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        x, y = math.cos(t) / 2, math.sin(t) / 2 * (0.75 + 0.35 * math.cos(t))
        x, y = x * long, y * thick
        out.append((u + x * math.cos(turn) - y * math.sin(turn), v + x * math.sin(turn) + y * math.cos(turn), z))
    return out


def propeller(u, v, turn, first):
    """A pylon with its four-bladed propeller, more than six meters across."""
    loft("paint orange", [leaf(u, v, z, long, thick, turn) for z, long, thick in ((4.3, 3.6, 1.35), (4.9, 3.3, 1.2), (6.2, 2.9, 1.05), (7.3, 2.7, 1.0), (7.9, 2.75, 1.05), (8.25, 2.3, 0.8), (8.4, 1.4, 0.4))])
    a = np.array([-math.cos(turn), -math.sin(turn), 0.0])
    side, up = np.array([a[1], -a[0], 0.0]), np.array([0, 0, 1.0])
    m = np.array([u, v, 7.85])
    rings = []
    for x, r in ((0.2, 0.5), (1.6, 0.47), (1.7, 0.36), (1.85, 0.42), (2.35, 0.4), (2.65, 0.24), (2.78, 0.05)):
        rings.append([tuple(m + a * x + side * r * math.cos(t) + up * r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]])
    loft("paint orange", rings)
    for k in range(4):
        t = math.radians(first + 90 * k)
        out, over = side * math.cos(t) + up * math.sin(t), -side * math.sin(t) + up * math.cos(t)
        shape = [(0.35, 0.16, 48), (0.8, 0.2, 44), (1.2, 0.34, 38), (1.8, 0.42, 31), (2.4, 0.42, 26), (2.8, 0.38, 23), (3.05, 0.28, 21), (3.2, 0.1, 20)]
        row = []
        for r, w, bend in shape:
            b = math.radians(bend)
            chord, flat = over * math.cos(b) + a * math.sin(b), -over * math.sin(b) + a * math.cos(b)
            p = m + a * 2.1 + out * r
            row.append([p + chord * w, p + flat * 0.05, p - chord * w, p - flat * 0.05])
        for (r0, *_), (r1, *_), p, q in zip(shape, shape[1:], row, row[1:]):
            for i in range(4):
                j = (i + 1) % 4
                S.quad("paint orange" if r0 > 3.0 else "paint black", *(tuple(x) for x in (p[j], p[i], q[i], q[j])))


for u, v, turn, first in ((12.5, 6.9, -7, 88), (12.5, -6.9, -14, 72), (-20.6, 6.9, -8, 80), (-20.6, -6.9, -8, 97)):
    propeller(u, v, math.radians(turn), first)
for v in (6.9, -6.9):
    # The fins lean back over the stern.
    loft("paint", [leaf(-24.6 - 2.6 * t, v, 4.3 + 5.9 * t, 4.0 - 1.5 * t, 0.62 - 0.28 * t, 0.0) for t in (0, 0.1, 0.35, 0.6, 0.85, 0.97, 1.0)])
    for z in (6.1, 7.0):
        t = (z - 4.3) / 5.9
        loft("paint red", [leaf(-24.6 - 2.6 * q, v, 4.3 + 5.9 * q, 4.03 - 1.5 * q, 0.65 - 0.28 * q) for q in (t, t + 0.06)], cap=False)
# The stern: two doors for the cars, and the round outlets of the gas turbines.
S.quad("paint shade", (-26.73, 3.6, 2.1), (-26.73, -3.6, 2.1), (-26.73, -3.6, 4.35), (-26.73, 3.6, 4.35))
for v in np.arange(-3.5, 3.6, 0.35):
    S.beam("paint", (-26.76, v, 2.15), (-26.76, v, 4.3), 0.03, 0.03)
for v in (-7.6, -5.9, 5.9, 7.6):
    for r0, r1, x0, x1, kind in ((0.62, 0.62, -26.6, -26.95, "paint red"), (0.62, 0.48, -26.95, -26.95, "metal"), (0.48, 0.0, -26.93, -26.93, "paint black")):
        for k in range(16):
            t0, t1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
            p = lambda x, r, t: (x, v + r * math.cos(t), 3.35 + r * math.sin(t))
            S.quad(kind, p(x0, r0, t0), p(x1, r1, t0), p(x1, r1, t1), p(x0, r0, t1))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
