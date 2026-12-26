"""The Spinnaker Tower in Portsmouth, 170 meters tall: two concrete legs that become one shaft, two steel bows shaped like a sail, and three viewing decks.

Where the bows and legs stand, and how far they lean out at each height, follows what volunteers measured for OpenStreetMap (relation 11106560).
x runs east and y runs north from the middle of the shaft. Heights are above the quay. The number of ribs is an estimate.
"""
import math, sys
import numpy as np
from gothic import Stone

S = Stone()
W, GLASS = "paint", "glass"
# How far out from the shaft a bow stands (negative is behind it), at each height.
BOW = np.array([(-28.0, 0), (-23.5, 7), (-18, 14), (-12, 21), (-6.6, 28), (-1.2, 36.5), (3.6, 44), (8.4, 50.5), (12.8, 57), (16.6, 64), (19.0, 72), (20.0, 81), (19.2, 90), (16.8, 97.5), (13.2, 104.5), (9.0, 111), (4.6, 117.5), (1.2, 125), (0.4, 134)])
WAYS = [np.array([0.21, -0.978]), np.array([-0.785, -0.62])]


def smooth(points, n):
    """More points along the same path, by Catmull and Rom's curve."""
    p = np.vstack([2 * points[0] - points[1], points, 2 * points[-1] - points[-2]])
    out = []
    for k in range(len(points) - 1):
        a, b, c, d = p[k : k + 4]
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out + [points[-1]])


def skin(rings, kind, ends=True):
    """A surface through rings with the same number of corners, counterclockwise from above."""
    m = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            S.quad(kind, a[i], a[j], b[j], b[i])
    if ends:
        for ring, up in ((rings[0], False), (rings[-1], True)):
            for i in range(1, m - 1):
                S.tri(kind, *((ring[0], ring[i], ring[i + 1]) if up else (ring[0], ring[i + 1], ring[i])))


def oval(x, y, z, a, b, turn, m=14):
    c, s = math.cos(turn), math.sin(turn)
    return [(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c, z) for t in 2 * math.pi * np.arange(m) / m]


def sweep(path, wide, thick, kind, side):
    """A box beam along a path. `side` is the level direction across it."""
    path = np.asarray(path, float)
    go = np.gradient(path, axis=0)
    go /= np.linalg.norm(go, axis=1)[:, None]
    side = np.array([*side, 0.0])
    rings = []
    for k, (p, g) in enumerate(zip(path, go)):
        out = np.cross(side, g)
        out /= np.linalg.norm(out)
        w, t = (wide[k], thick[k]) if np.ndim(wide) else (wide, thick)
        rings.append([tuple(p + side * a * w / 2 + out * b * t / 2) for a, b in ((-1, -1), (-0.6, -1.25), (0.6, -1.25), (1, -1), (1, 1), (0.6, 1.25), (-0.6, 1.25), (-1, 1))])
    skin(rings, kind)
    skin([r[::-1] for r in rings], kind)


# The legs, side by side at the foot and one shaft from 70 meters up.
across = math.atan2(-3.3, 11.2)
d = np.array([math.cos(across), math.sin(across)])
for s in (1, -1):
    rings = []
    for z in np.linspace(0, 74, 20):
        t = z / 74
        off = 6.4 * (1 - t**1.5) + 1.3 * t
        rings.append(oval(*(d * s * off), z, 3.0 - 0.7 * t, 2.7 - 0.5 * t, across))
    skin(rings, W)
rings = [oval(0, 0, z, 3.6 * (1 - (z - 66) / 104) ** 0.62 + 0.16, 2.6 * (1 - (z - 66) / 104) ** 0.62 + 0.16, across) for z in np.linspace(66, 169, 26)]
skin(rings + [oval(0, 0, 170, 0.1, 0.1, across)], W)

curve = smooth(BOW, 4)
for way in WAYS:
    path = np.column_stack([curve[:, :1] * way, curve[:, 1]])
    t = np.linspace(0, 1, len(path))
    girth = 1.5 + 1.5 * np.sin(math.pi * np.clip(t * 1.05, 0, 1)) ** 0.8
    sweep(path, girth * 0.85, girth, W, (-way[1], way[0]))

out = lambda z: float(np.interp(z, curve[:, 1], curve[:, 0]))
angles = [math.atan2(w[1], w[0]) for w in WAYS]
lo, hi = sorted(a % (2 * math.pi) for a in angles)


def arc(z, more=0.0, n=14):
    """The curved front between the two bows at one height."""
    r = out(z) + more
    return [(r * (1 + 0.07 * math.sin(math.pi * k / n)) * math.cos(lo + (hi - lo) * k / n), r * (1 + 0.07 * math.sin(math.pi * k / n)) * math.sin(lo + (hi - lo) * k / n), z) for k in range(n + 1)]


for z in np.arange(50.5, 96, 4.1):
    p = np.array(arc(z))
    for a, b in zip(p, p[1:]):
        flat = (b - a)[:2] / np.hypot(*(b - a)[:2])
        n = np.array([flat[1], -flat[0]])
        S.prism(W, [a[:2] - n * 0.3, b[:2] - n * 0.3, b[:2] + n * 0.3, a[:2] + n * 0.3], z - 0.16, z + 0.16, bottom=True)

# Three decks behind sloping glass, and the roof over them.
for z, top in ((99.0, 103.6), (104.6, 109.0), (110.0, 113.6)):
    low, high = [(*p[:2], z) for p in arc(z)], [(*p[:2], top) for p in arc(top)]
    floor = [(0.0, 0.0), *[p[:2] for p in arc(z, 0.35)]]
    S.prism(W, floor, z - 0.75, z, bottom=True)
    for k in range(len(low) - 1):
        S.quad(GLASS, low[k], low[k + 1], high[k + 1], high[k])
    for k in range(0, len(low), 2):
        p, q = np.array(low[k]), np.array(high[k])
        side = np.array([-p[1], p[0]]) / np.hypot(*p[:2]) * 0.09
        ring = lambda e: [(e[0] - side[0], e[1] - side[1], e[2]), (e[0] * 1.012 - side[0], e[1] * 1.012 - side[1], e[2]), (e[0] * 1.012 + side[0], e[1] * 1.012 + side[1], e[2]), (e[0] + side[0], e[1] + side[1], e[2])]
        skin([ring(p), ring(q)], W)
        skin([ring(p)[::-1], ring(q)[::-1]], W)
    for way in WAYS:
        # The decks' two sides, back to the shaft.
        r0, r1 = out(z), out(top)
        f = ((way[0] * 1.5, way[1] * 1.5, z), (way[0] * r0, way[1] * r0, z), (way[0] * r1, way[1] * r1, top), (way[0] * 1.5, way[1] * 1.5, top))
        S.quad(GLASS, *f)
        S.quad(GLASS, *f[::-1])
edge = arc(113.6, 0.3)
for a, b in zip(edge, edge[1:]):
    S.tri(W, a, b, (0, 0, 123.0))
for way in WAYS:
    r = out(113.6) + 0.3
    f = ((0, 0, 113), (way[0] * r, way[1] * r, 113.6), (0, 0, 123.0))
    S.tri(W, *f)
    S.tri(W, *f[::-1])
S.prism(W, [(0.0, 0.0), *[p[:2] for p in edge]], 113.3, 113.6, bottom=True)
# The low round entrance at the foot.
base = [(15.5 * math.cos(a) - 1, 13.5 * math.sin(a) + 3) for a in 2 * math.pi * np.arange(28) / 28]
S.prism(GLASS, base, 0, 4.2)
S.prism(W, [(x * 1.05, y * 1.05) for x, y in base], 4.2, 5.0, bottom=True)
print(S.write(sys.argv[1], 0, {"paint": "#eef0ee", "glass": "#3f5a66"}), "triangles")
