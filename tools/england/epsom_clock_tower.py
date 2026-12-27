"""The Clock Tower in Epsom, built in 1847 and 1848 on the site of the old watch house: a slim tower of pale brick with red bands, on a low red brick house with round gables that steps down along the High Street.
The outline and the 21 m are the open map's. The low house is measured in the national laser scan, which dropped the slim tower, so its stages follow open photos, scaled by that height.

u runs along the High Street to the east, v runs north, both from the middle of the tower. Heights are above the pavement.
"""
import math, sys
from gothic import Stone
from side import sides

TURN = 11.5
S = Stone()
Side = sides(S)
COLORS = {"brick": "#a65434", "brick trim": "#93402d", "brick pale": "#bda980", "stone": "#d3c7a9", "paint": "#efece2", "lead": "#a9adac", "slate": "#4a4f52", "wood": "#26241f", "paint-dark": "#23272a", "gold": "#c9a24a", "lamp": "#f4efe0"}
FOOT = -1.2
square = lambda w, d=None: [(-w, -(d or w)), (w, -(d or w)), (w, d or w), (-w, d or w)]
faces = lambda ring: [Side(a, b) for a, b in zip(ring, ring[1:] + ring[:1])]


def arc(half, rise, n=14):
    """A flat arch from -half to half that rises in the middle, as (along, up)."""
    r = (half * half + rise * rise) / (2 * rise)
    end = math.asin(min(1.0, half / r)) if rise <= half else math.pi - math.asin(half / r)
    return [(r * math.sin(t), r * math.cos(t) - (r - rise)) for t in (end * (2 * k / n - 1) for k in range(n + 1))]


def gable(side, x, z, half, rise, deep, tiers=((0.0, 0.16, "stone", 0.2), (0.16, 0.4, "brick trim", 0.12), (0.4, 0.52, "brick pale", 0.09))):
    """A round brick gable over a cornice, with its rings, and the round roof behind it."""
    top = arc(half, rise)
    S.wall(side(x - half, 0, 0)[:2], side(x + half, 0, 0)[:2], z, z, (), "brick", gable=[(half + u, z + h) for u, h in reversed(top)])
    for inner, outer, kind, out in tiers:
        rings = []
        for cut in (inner, outer):
            rings.append([(u * (half - cut) / half, max(0.0, h - cut * (0.45 + 0.55 * h / rise))) for u, h in top])
        for (p, q), (r, s) in zip(zip(*rings), list(zip(*rings))[1:]):
            side.wedge(kind, [(x + s[0], z + s[1]), (x + r[0], z + r[1]), (x + p[0], z + p[1]), (x + q[0], z + q[1])], out)
    for p, q in zip(top, top[1:]):
        S.quad("lead", side(x + p[0], 0.24, z + p[1] + 0.05), side(x + q[0], 0.24, z + q[1] + 0.05), side(x + q[0], -deep, z + q[1] + 0.05), side(x + p[0], -deep, z + p[1] + 0.05))
        S.quad("stone", side(x + p[0], 0.24, z + p[1] - 0.06), side(x + q[0], 0.24, z + q[1] - 0.06), side(x + q[0], 0.24, z + q[1] + 0.05), side(x + p[0], 0.24, z + p[1] + 0.05))


def room(u0, u1, v, top, open_to=(), doors=()):
    """One step of the low house: red brick with darker bands, a dark foot and a stone edge. `open_to` are the sides that show."""
    ring = [(u0, -v), (u1, -v), (u1, v), (u0, v)]
    S.prism("brick", ring, FOOT, top, top=False)
    S.prism("lead", ring, top, top + 0.02)
    for k, side in enumerate(faces(ring)):
        if k not in open_to:
            continue
        side.slab("paint-dark", -0.07, side.long + 0.07, FOOT, 0.42, 0.07)
        for z in [0.62 + 0.42 * i for i in range(int((top - 0.75) / 0.42) + 1)]:
            side.slab("brick trim", -0.05, side.long + 0.05, z, z + 0.17, 0.05)
        side.slab("brick trim", -0.12, side.long + 0.12, top - 0.3, top - 0.14, 0.12)
        side.slab("stone", -0.22, side.long + 0.22, top - 0.14, top + 0.06, 0.22)
        if k in doors:
            m = side.long / 2
            side.slab("brick pale", m - 0.78, m + 0.78, 0, min(top - 0.3, 2.0), 0.1)
            side.slab("wood", m - 0.55, m + 0.55, 0, min(top - 0.42, 1.88), 0.115)
    return faces(ring)


# The low house, highest in the middle.
ends = 1.5
room(-8.15, -6.6, ends, 2.05, (0, 2, 3), (3,)), room(6.6, 8.15, ends, 2.05, (0, 1, 2), (1,))
room(-6.6, -2.47, 2.08, 2.5, (0, 2, 3)), room(2.47, 6.6, 2.08, 2.5, (0, 1, 2))
middle = room(-2.47, 2.47, 2.72, 3.35, (0, 1, 2, 3))
gable(Side((-8.15, ends), (-8.15, -ends)), ends, 2.05, 1.3, 0.72, 1.55)
gable(Side((8.15, -ends), (8.15, ends)), ends, 2.05, 1.3, 0.72, 1.55)
gable(Side((-6.6, 2.08), (-6.6, -2.08)), 2.08, 2.5, 1.75, 0.92, 4.1)
gable(Side((6.6, -2.08), (6.6, 2.08)), 2.08, 2.5, 1.75, 0.92, 4.1)
for side in middle:
    gable(side, side.long / 2, 3.35, 2.0, 1.25, 2.4)
# Small windows along the wings, and globe lamps on the corners of the middle.
for s in (1, -1):
    for u0 in (-6.6, 2.47):
        side = Side((u0, -2.08), (u0 + 4.13, -2.08)) if s > 0 else Side((u0 + 4.13, 2.08), (u0, 2.08))
        for x in (1.1, 3.0):
            side.slab("stone", x - 0.42, x + 0.42, 1.05, 1.95, 0.07)
            side.slab("wood", x - 0.3, x + 0.3, 1.15, 1.87, 0.085)
    for u in (-2.2, 2.2):
        S.turned([(0.1, 3.36), (0.05, 3.55), (0.04, 4.1), (0.1, 4.16), (0.0, 4.2)], "paint-dark", 8, at=(u, 2.42 * s))
        S.turned([(0.0, 4.16), (0.13, 4.22), (0.19, 4.36), (0.13, 4.5), (0.0, 4.56)], "lamp", 12, at=(u, 2.42 * s))

# The foot of the tower, with a white panel between stone corners.
S.prism("brick trim", square(1.66), 3.3, 6.35)
for side in faces(square(1.66)):
    w = side.long
    side.slab("stone", -0.14, w + 0.14, 4.35, 4.75, 0.14)
    for x0, x1 in ((-0.1, 0.42), (w - 0.42, w + 0.1)):
        side.slab("stone", x0, x1, 4.75, 6.3, 0.1)
    side.slab("paint", 0.72, w - 0.72, 4.95, 6.1, 0.05)
    side.slab("stone", -0.16, w + 0.16, 6.25, 6.45, 0.16)
    side.slab("stone", -0.08, w + 0.08, 6.45, 6.62, 0.08)

# The banded shaft: three strips on each side, with two tall panels between them.
LOW, HIGH, BAND = 6.62, 13.5, 0.264
S.prism("brick pale", square(1.4), LOW, 14.2)
for side in faces(square(1.4)):
    w = side.long
    strips = ((-0.1, 0.52), (w / 2 - 0.25, w / 2 + 0.25), (w - 0.52, w + 0.1))
    rows = round((HIGH - 0.85 - LOW) / BAND)
    for k in range(rows):
        for x0, x1 in strips:
            side.slab("brick pale" if k % 2 else "brick trim", x0, x1, LOW + k * BAND, LOW + (k + 1) * BAND, 0.1)
    for p, q in zip(strips, strips[1:]):
        x, half = (p[1] + q[0]) / 2, (q[0] - p[1]) / 2
        for z0, z1 in ((7.15, 9.35), (10.1, 12.35)):
            side.slab("wood", x - 0.075, x + 0.075, z0, z1, 0.02)
        side.slab("stone", x - half, x + half, 9.62, 9.74, 0.04)
        side.hood("brick trim", x, HIGH - 0.9, half, half + 0.24, 0.1, 8)
    # Over the panels the wall is one again.
    top = HIGH - 0.85
    for x in (0, 1):
        x0, x1 = strips[x][1], strips[x + 1][0]
        m, r = (x0 + x1) / 2, (x1 - x0) / 2
        side.wedge("brick pale", [(m + r * math.cos(t), top - 0.05 + r * math.sin(t)) for t in (math.pi * k / 8 for k in range(8, 4, -1))] + [(m, top + r), (m, HIGH + 0.1), (x0, HIGH + 0.1)][0:3][::1], 0.06)
        side.wedge("brick pale", [(x1, HIGH + 0.1), (m, HIGH + 0.1), (m, top + r)] + [(m + r * math.cos(t), top - 0.05 + r * math.sin(t)) for t in (math.pi * k / 8 for k in range(3, -1, -1))], 0.06)
    for x0, x1 in strips:
        side.slab("brick pale", x0, x1, top, HIGH + 0.1, 0.1)
    side.slab("brick pale", -0.1, w + 0.1, HIGH, 14.2, 0.1)

# The clock stage: a pattern of red bricks, stone corners on corbels, a clock on each side and round gables over them.
W, AXIS = 1.5, 15.62
S.prism("brick pale", square(W), 13.62, AXIS + 0.1)
for side in faces(square(W)):
    w, m = side.long, side.long / 2
    for row, (z, n) in enumerate(((13.95, 4), (14.25, 5), (14.55, 4))):
        for k in range(n):
            side.wedge("brick trim", [(m + (k - (n - 1) / 2) * 0.5 + dx, z + dz) for dx, dz in ((0.17, 0), (0, 0.1), (-0.17, 0), (0, -0.1))], 0.03)
    for x0, x1 in ((-0.14, 0.34), (w - 0.34, w + 0.14)):
        side.slab("stone", x0, x1, 14.55, 15.75, 0.14)
        side.slab("stone", x0 - 0.06, x1 + 0.06, 14.35, 14.6, 0.2)
        side.slab("stone", x0, x1, 14.15, 14.35, 0.1)
        side.slab("stone", x0 - 0.1, x1 + 0.1, 15.75, 15.95, 0.24)
        side.slab("stone", x0 - 0.16, x1 + 0.16, 15.95, 16.08, 0.3)
    R = 1.27
    top = [(m + R * math.cos(math.pi * k / 20), AXIS + R * math.sin(math.pi * k / 20)) for k in range(21)]
    side.wedge("brick pale", top, 0.0, -0.05)
    side.hood("brick trim", m, AXIS, 0.76, 1.04, 0.05, 20)
    side.hood("stone", m, AXIS, 1.04, 1.32, 0.26, 20)
    side.disk("brick trim", m, AXIS, 1.0, 0.04, 0.7)
    side.disk("gold", m, AXIS, 0.74, 0.06), side.disk("paint", m, AXIS, 0.69, 0.075), side.disk("paint-dark", m, AXIS, 0.43, 0.08, 0.4)
    for k in range(12):
        t = math.pi * k / 6
        c, s, a = math.cos(t), math.sin(t), 0.035 if k % 3 else 0.055
        S.quad("paint-dark", *(side(m + c * r - s * o, 0.085, AXIS + s * r + c * o) for r, o in ((0.46, -a), (0.66, -a), (0.66, a), (0.46, a))))
    for angle, size, half in ((52, 0.36, 0.035), (128, 0.56, 0.025)):
        t = math.radians(angle)
        c, s = math.cos(t), math.sin(t)
        S.quad("paint-dark", *(side(m + c * r - s * o, 0.095, AXIS + s * r + c * o) for r, o in ((-0.1, -half), (size, -half * 0.4), (size, half * 0.4), (-0.1, half))))
    # The round roof behind each gable runs to the middle.
    for k in range(20):
        p, q = ((m + 1.345 * math.cos(math.pi * (k + i) / 20), AXIS + 1.345 * math.sin(math.pi * (k + i) / 20)) for i in (0, 1))
        S.quad("lead", side(p[0], 0.26, p[1]), side(p[0], -W, p[1]), side(q[0], -W, q[1]), side(q[0], 0.26, q[1]))
for u in (1, -1):
    for v in (1, -1):
        S.turned([(0.2, 16.08), (0.09, 16.2), (0.22, 16.42), (0.2, 16.55), (0.08, 16.68), (0.0, 16.8)], "brick trim", 10, at=(1.5 * u, 1.5 * v))

# The open lantern with eight arches, under a hollow lead spire with a vane.
eight = lambda r: [(r * math.cos(math.pi * (k / 4 + 1 / 8)), r * math.sin(math.pi * (k / 4 + 1 / 8))) for k in range(8)]
S.prism("stone", eight(1.3), 16.5, 17.12)
for a, b in zip(eight(1.12), eight(1.12)[1:] + eight(1.12)[:1]):
    long = math.dist(a, b)
    S.wall(a, b, 17.1, 18.55, [dict(at=long / 2, sill=17.22, wide=0.46, spring=0.62, arch="round", glass="wood", stone="brick trim", hood=False)], "brick pale", deep=0.16)
    side = Side(a, b)
    side.slab("brick trim", 0, long, 17.12, 17.22, 0.04)
    side.slab("brick trim", 0, long, 18.2, 18.3, 0.04)
    for k in range(5):
        side.slab("brick trim" if k % 2 else "stone", long * (k + 0.22) / 5, long * (k + 0.78) / 5, 18.36, 18.62, 0.26)
S.prism("brick trim", eight(1.5), 18.6, 18.72, bottom=True)
S.prism("slate", eight(1.62), 18.72, 18.84, bottom=True)
steps = [(1.64, 18.84), (1.12, 19.2), (0.74, 19.62), (0.46, 20.1), (0.27, 20.6), (0.17, 21.0)]
for (r0, z0), (r1, z1) in zip(steps, steps[1:]):
    p, q = eight(r0), eight(r1)
    for k in range(8):
        j = (k + 1) % 8
        S.quad("slate", (*p[k], z0), (*p[j], z0), (*q[j], z1), (*q[k], z1))
S.turned([(0.0, 20.95), (0.13, 21.02), (0.18, 21.15), (0.13, 21.28), (0.0, 21.35)], "gold", 12)
S.turned([(0.035, 21.3), (0.03, 23.5), (0.0, 23.55)], "paint-dark", 6)
for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    S.beam("paint-dark", (0, 0, 22.1), (0.62 * u, 0.62 * v, 22.1), 0.025, 0.05)
    S.block("gold", 0.68 * u - 0.09, 0.68 * v - 0.09, 0.68 * u + 0.09, 0.68 * v + 0.09, 22.02, 22.2, bottom=True)
S.block("gold", -0.6, -0.02, 0.6, 0.02, 23.0, 23.07, bottom=True)
S.block("gold", -0.72, -0.02, -0.36, 0.02, 22.9, 23.18, bottom=True)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
