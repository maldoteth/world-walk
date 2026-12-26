"""The chapel of the Royal Victoria Hospital at Netley, from 1863: red brick with white stone, a tower that turns from square to eight sides, an open lantern and a dome of green copper. It is all that is left of the hospital, which was a quarter of a mile long.
Its floor plan, its direction and its heights are measured in the national laser scan. The windows, the arcades, the stone bands and the shape of the lantern follow openly licensed photos on Wikimedia Commons. The windows of the end wall are the three seen from inside.

u runs along the chapel, away from the tower, and v across it. Heights are above the grass.
"""
import math, sys
from gothic import Stone

TURN = 42.3
S = Stone()
COLORS = {"brick": "#a14a36", "ashlar": "#d9cfb6", "slate": "#565b61", "copper": "#83b3a0", "copper-dark": "#5c8f7d", "glass": "#262d31", "lead": "#8d908f", "wood": "#8f9384", "metal": "#34393a"}
MID, END, START, SIDE, EAVES, RIDGE = -0.25, 23.0, -9.0, 10.15, 12.0, 16.9
BAY = (END - START) / 8


def arched(at, sill, wide, spring, **more):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="round", stone="ashlar", **more)


# The long sides: eight arches on flat piers, a tall window in each, and a deep stone band under the roof.
for s in (-1, 1):
    a, b = ((START, MID - SIDE), (END, MID - SIDE)) if s < 0 else ((END, MID + SIDE), (START, MID + SIDE))
    S.wall(a, b, -1.0, EAVES, [arched(BAY * (k + 0.5), 2.9, 1.25, 4.9, lights=2, bar=0.08, hood=False) for k in range(8)], kind="brick", deep=0.45)
    out = lambda d: MID + s * (SIDE + d)
    strip = lambda kind, u0, u1, d, low, high: S.block(kind, u0, min(out(-0.05), out(d)), u1, max(out(-0.05), out(d)), low, high, bottom=True)
    strip("ashlar", START - 0.1, END + 0.1, 0.32, 10.5, 10.75)
    strip("ashlar", START, END, 0.14, 10.75, 11.45)
    strip("ashlar", START - 0.2, END + 0.2, 0.5, 11.45, EAVES + 0.1)
    strip("brick", START, END, 0.3, -1.0, 1.1)
    strip("ashlar", START, END, 0.36, 1.1, 1.3)
    for k in range(9):
        u = START + BAY * k
        w = 0.62 if 0 < k < 8 else 0.8
        u = min(max(u, START + w), END - w)
        strip("brick", u - w, u + w, 0.24, 1.3, 7.3)
        strip("ashlar", u - w - 0.12, u + w + 0.12, 0.34, 7.3, 7.65)
        strip("brick", u - w, u + w, 0.24, 7.65, 10.5)
    for k in range(8):
        m, r = START + BAY * (k + 0.5), BAY / 2 - 0.62
        strip("ashlar", m - 0.85, m + 0.85, 0.2, 2.6, 2.9)
        # A ring of stone over every window, in line with the piers, and brick above it.
        n, y0, y1 = 12, out(0.24), out(0.0)
        ring = [(math.cos(math.pi * i / n), math.sin(math.pi * i / n)) for i in range(n + 1)]
        face = lambda kind, y, *p: S.quad(kind, *[(q[0], y, q[1]) for q in (p if s < 0 else p[::-1])])
        for (c0, z0), (c1, z1) in zip(ring, ring[1:]):
            inner = [(m + c0 * r, 7.6 + z0 * r), (m + c1 * r, 7.6 + z1 * r)]
            outer = [(m + c0 * (r + 0.36), 7.6 + z0 * (r + 0.36)), (m + c1 * (r + 0.36), 7.6 + z1 * (r + 0.36))]
            face("ashlar", out(0.32), inner[1], inner[0], outer[0], outer[1])
            face("brick", out(0.24), outer[1], outer[0], (outer[0][0], 10.5), (outer[1][0], 10.5))
            p = [(inner[0][0], out(0.32), inner[0][1]), (inner[1][0], out(0.32), inner[1][1]), (inner[1][0], y1, inner[1][1]), (inner[0][0], y1, inner[0][1])]
            S.quad("ashlar", *(p if s > 0 else p[::-1]))
# The two gables, with a stone coping, and the slate roof between them.
gable = lambda up=0.0: RIDGE + up
S.wall((END, MID - SIDE), (END, MID + SIDE), -1.0, EAVES, [arched(SIDE - 4.6, 3.4, 1.5, 5.0, lights=2, bar=0.08), arched(SIDE, 3.4, 1.9, 6.4, lights=2, bar=0.08), arched(SIDE + 4.6, 3.4, 1.5, 5.0, lights=2, bar=0.08)], kind="brick", deep=0.45, gable=gable(), strings=((2.4, 0.3, 0.2), (EAVES - 0.8, 0.5, 0.3)))
S.wall((START, MID + SIDE), (START, MID - SIDE), -1.0, EAVES, [arched(1.9, 3.4, 1.2, 3.8, lights=2, bar=0.08), arched(2 * SIDE - 1.9, 3.4, 1.2, 3.8, lights=2, bar=0.08)], kind="brick", deep=0.45, gable=gable())
for u in (START, END):
    for s in (-1, 1):
        S.beam("ashlar", (u, MID + s * (SIDE + 0.55), EAVES + 0.12), (u, MID, RIDGE + 0.4), 0.42, 0.24)
        S.block("ashlar", u - 0.5, MID + s * (SIDE + 0.2) - 0.55, u + 0.5, MID + s * (SIDE + 0.2) + 0.55, EAVES - 0.1, EAVES + 0.75)
S.turned([(0.42, RIDGE + 0.4), (0.3, RIDGE + 0.8), (0.45, RIDGE + 1.1), (0.35, RIDGE + 1.5), (0, RIDGE + 1.7)], "ashlar", 10, (END, MID))
for s in (-1, 1):
    y, e = MID + s * (SIDE + 0.45), EAVES - 0.1
    p = [(START, y, e), (END, y, e), (END, MID, RIDGE), (START, MID, RIDGE)]
    S.quad("slate", *(p if s < 0 else p[::-1]))
for u in (0.5, 8.0, 15.5):
    S.block("lead", u - 1.2, MID - 0.6, u + 1.2, MID + 0.6, RIDGE - 0.4, RIDGE + 0.45)

# The tower: square up to its shoulders, then eight sides.
AT, H, SHOULDER, EIGHT, TOP = (-10.2, MID), 6.2, 16.8, 21.0, 26.5
K = math.tan(math.pi / 8)
corner = lambda sx, sy, h=H: (AT[0] + sx * h, AT[1] + sy * h)
octagon = lambda h: [(AT[0] + x * h, AT[1] + y * h) for x, y in ((-K, -1), (K, -1), (1, -K), (1, K), (K, 1), (-K, 1), (-1, K), (-1, -K))]
C = [corner(-1, -1), corner(1, -1), corner(1, 1), corner(-1, 1)]
for k in range(4):
    a, b = C[k], C[(k + 1) % 4]
    holes = [dict(at=H, sill=18.1, wide=1.3, spring=0.65, arch="round", stone="ashlar", hood=False)]
    if k != 1:
        holes += [arched(H - 1.55, 0.0, 1.7, 2.9, door=True), arched(H + 1.55, 0.0, 1.7, 2.9, door=True)] if k != 3 else [arched(H - 2.8, 1.2, 1.3, 2.4), arched(H + 2.8, 1.2, 1.3, 2.4), arched(H, 0.0, 1.9, 2.9, door=True)]
        holes += [arched(H + x, 6.7, 1.0, 2.1, hood=False) for x in (-1.35, 0, 1.35)]
        if k == 3:
            holes += [arched(H - 3.6, 7.0, 1.0, 2.3), arched(H + 3.6, 7.0, 1.0, 2.3)]
    S.wall(a, b, -1.0, SHOULDER, holes, kind="brick", deep=0.5, gable=[(2 * H, SHOULDER), (H + H * K, EIGHT), (H - H * K, EIGHT), (0, SHOULDER)], strings=((5.4, 0.35, 0.18), (6.45, 0.25, 0.22), (11.0, 0.4, 0.25)) if k != 1 else ())
    # The stone slope over each corner, with steps of stone beside it.
    x, y = b
    o = octagon(H)
    p, q = o[(2 * k + 1) % 8], o[(2 * k + 2) % 8]
    S.tri("ashlar", (*b, SHOULDER), (*q, EIGHT), (*p, EIGHT))
    for e in (p, q):
        d = ((e[0] - b[0]), (e[1] - b[1]))
        for i in range(9):
            t = (i + 0.5) / 9
            m = (b[0] + d[0] * t, b[1] + d[1] * t)
            z = SHOULDER + (EIGHT - SHOULDER) * t
            S.block("ashlar", m[0] - 0.32, m[1] - 0.32, m[0] + 0.32, m[1] + 0.32, z - 0.24, z + 0.3, bottom=True)


def ring(kind, low, high, bottom, top=None):
    """Eight sides between two heights, `bottom` and `top` wide from the middle."""
    a, b = octagon(bottom), octagon(top or bottom)
    for k in range(8):
        j = (k + 1) % 8
        S.quad(kind, (*a[k], low), (*a[j], low), (*b[j], high), (*b[k], high))


def shelf(kind, z, h):
    o = octagon(h)
    for k in range(1, 7):
        S.tri(kind, (*o[0], z), (*o[k], z), (*o[k + 1], z))


def under(kind, z, h):
    o = octagon(h)
    for k in range(1, 7):
        S.tri(kind, (*o[0], z), (*o[k + 1], z), (*o[k], z))


o = octagon(H)
for k in range(8):
    a, b = o[k], o[(k + 1) % 8]
    long = math.dist(a, b)
    straight = k % 2 == 0
    S.wall(a, b, EIGHT, TOP, [dict(at=long / 2, sill=23.1, wide=2.0, spring=0.05, arch="round", stone="ashlar", hood=False)] if straight else [], kind="ashlar" if straight else "brick", deep=0.4)
    if straight:
        continue
    # Stones of two lengths up both edges of the brick sides.
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    for i in range(10):
        w, z = (1.15 if i % 2 else 0.7), EIGHT + i * 0.55
        for p, g in ((a, 1), (b, -1)):
            q = [(p[0] + g * d[0] * x + n[0] * y, p[1] + g * d[1] * x + n[1] * y) for x, y in ((0, 0.05), (w, 0.05), (w, -0.1), (0, -0.1))]
            S.prism("ashlar", q if g > 0 else q[::-1], z + 0.02, z + 0.53, bottom=True)
# A deep cornice, a skirt of copper, a parapet, then the open lantern with an arch in every side.
under("ashlar", TOP, H + 0.6)
ring("ashlar", TOP, TOP + 0.35, H + 0.35, H + 0.6)
ring("ashlar", TOP + 0.35, TOP + 0.75, H + 0.6)
ring("copper", TOP + 0.75, 28.4, H + 0.55, 5.25)
ring("ashlar", 28.4, 28.75, 5.3)
shelf("ashlar", 28.75, 5.3)
ring("ashlar", 28.75, 29.6, 5.0)
ring("copper", 29.6, 29.85, 5.1)
shelf("copper", 29.85, 5.1)
L, LOW, HIGH = 4.45, 29.85, 34.4
o = octagon(L)
for k in range(8):
    a, b = o[k], o[(k + 1) % 8]
    long = math.dist(a, b)
    S.wall(a, b, LOW, HIGH, [arched(long / 2, LOW + 0.35, 1.75, 2.1, hood=True)], kind="ashlar", deep=0.6)
    S.turned([(0.34, LOW), (0.34, LOW + 0.35), (0.25, LOW + 0.45), (0.22, HIGH - 0.5), (0.36, HIGH - 0.2), (0.36, HIGH)], "ashlar", 10, a)
under("ashlar", HIGH, 5.0)
ring("ashlar", HIGH, HIGH + 0.4, 4.75, 5.0)
ring("copper", HIGH + 0.4, HIGH + 0.8, 5.05)
shelf("copper", HIGH + 0.8, 5.05)
ring("ashlar", HIGH + 0.8, HIGH + 1.45, 4.35)
ring("copper", HIGH + 1.45, HIGH + 1.7, 4.55)
shelf("copper", HIGH + 1.7, 4.55)
# The dome, with a rib on every edge.
BASE, R, TALL = HIGH + 1.7, 4.25, 5.1
curve = [(R * math.cos(t) ** 0.9 if t < 1.55 else 0.7, BASE + TALL * math.sin(t)) for t in [math.pi / 2 * i / 10 for i in range(10)]]
curve[-1] = (0.85, BASE + TALL - 0.05)
for (h0, z0), (h1, z1) in zip(curve, curve[1:]):
    ring("copper", z0, z1, h0, h1)
    for p, q in zip(octagon(h0), octagon(h1)):
        S.beam("copper-dark", (*p, z0), (*q, z1), 0.09, 0.09)
# The little stone turret on top, its ball and its rod.
Z = BASE + TALL - 0.1
S.turned([(0.95, Z), (0.95, Z + 0.45), (0.7, Z + 0.55), (0.7, Z + 0.7)], "ashlar", 12, AT)
S.turned([(0.3, Z + 0.7), (0.3, Z + 2.0)], "metal", 8, AT)
for k in range(8):
    t = math.pi * (k + 0.5) / 4
    S.turned([(0.1, Z + 0.7), (0.08, Z + 2.0)], "ashlar", 6, (AT[0] + 0.55 * math.cos(t), AT[1] + 0.55 * math.sin(t)))
S.turned([(0.78, Z + 2.0), (0.78, Z + 2.25), (0.55, Z + 2.5), (0.5, Z + 2.9), (0.25, Z + 3.2), (0.16, Z + 3.5), (0.36, Z + 3.75), (0.36, Z + 3.95), (0.12, Z + 4.25), (0.05, Z + 4.4), (0.03, Z + 5.4), (0, Z + 5.4)], "ashlar", 12, AT)
S.beam("metal", (AT[0] - 0.4, AT[1], Z + 5.0), (AT[0] + 0.4, AT[1], Z + 5.0), 0.03, 0.03)

# The low visitors' building beside the tower.
S.block("brick", -18.4, MID - 20.9, -5.2, MID - 8.6, -1.0, 3.7)
S.block("ashlar", -18.7, MID - 21.2, -4.9, MID - 8.4, 3.7, 4.05, bottom=True, cap="lead")
for a, b in (((-18.4, MID - 20.9), (-5.2, MID - 20.9)), ((-18.4, MID - 8.6), (-18.4, MID - 20.9))):
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    for i in range(int(long // 2.4)):
        x = 0.6 + i * 2.4
        q = lambda x, z: (a[0] + d[0] * x + n[0] * 0.04, a[1] + d[1] * x + n[1] * 0.04, z)
        S.quad("glass", q(x, 0.2), q(x + 1.9, 0.2), q(x + 1.9, 3.0), q(x, 3.0))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
