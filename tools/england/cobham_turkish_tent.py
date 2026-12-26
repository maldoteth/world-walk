"""The Turkish Tent in Painshill Park, Cobham, put up again in the 1990s: white drapes with a blue fringe that hang from a blue crown, under a striped dome with a gold crescent.
Its size, its shape and the way it opens, toward the lake, are measured in the national laser scan. The colors, the crown and the drapes follow openly licensed photos.

u points out of the opening. Heights are above the ground around it.
"""
import math, sys
import numpy as np
import shapely
from gothic import Stone

TURN = 0
S = Stone()
COLORS = {"paint": "#f0ece0", "canvas": "#ebe6d8", "blue": "#2352a4", "gold": "#caa040", "render": "#dcd8cc", "stone": "#b5a68f", "wood": "#dedacd"}
CROWN, R, FOOT = 3.12, 2.25, 5.1
OPEN = 50
at = lambda a, r: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def both(kind, *q):
    """Cloth that is seen from both sides, 5 cm thick."""
    p = np.array(q, float)
    n = np.cross(p[1] - p[0], p[3] - p[0]) + np.cross(p[3] - p[2], p[1] - p[2])
    n *= 0.025 / max(np.linalg.norm(n), 1e-9)
    S.quad(kind, *(p + n))
    S.quad(kind, *(p - n)[::-1])


# The gravel floor.
S.turned([(4.4, -0.7), (4.4, 0.05), (0, 0.07)], "stone", 32)
# The wall at the back, seven flat pieces around the seat, and a flat ceiling.
turns = np.linspace(OPEN + 6, 360 - OPEN - 6, 8)
for a, b in zip(turns[:-1], turns[1:]):
    p, q = at(a, 2.05), at(b, 2.05)
    both("render", (*p, 0), (*q, 0), (*q, CROWN), (*p, CROWN))
S.prism("render", [at(a, 2.1) for a in range(0, 360, 15)], CROWN - 0.04, CROWN + 0.02, bottom=True)
for a in (turns[0], turns[-1]):
    S.turned([(0.09, 0), (0.09, CROWN)], "paint", 10, at(a, 2.1))
# The drapes: out from the crown in a hollow curve, with soft folds. At the opening they are tied back.
angles = np.linspace(OPEN, 360 - OPEN, 61)
steps = np.linspace(0, 1, 13)


def cloth(a, t):
    near = max(0, 1 - min(a - OPEN, 360 - OPEN - a) / 26)
    foot = FOOT + 0.12 * math.cos(math.radians(a * 8))
    r = R - 0.06 + (foot - R) * t
    z = (CROWN - 0.05) * ((1 - t) ** 1.55) + 0.03
    # The front edges hang from a rope and do not reach the ground until far out.
    z += near * 0.55 * math.sin(math.pi * min(1, t * 1.02)) * (1 - t * 0.35)
    r += 0.05 * math.sin(math.radians(a * 24)) * t * (1 - t) * 4
    return (*at(a, r), z)


for a, b in zip(angles[:-1], angles[1:]):
    for t0, t1 in zip(steps[:-1], steps[1:]):
        both("canvas", cloth(a, t0), cloth(a, t1), cloth(b, t1), cloth(b, t0))
# A blue hem with a fringe along both front edges.
for a, s in ((OPEN, -1), (360 - OPEN, 1)):
    for t0, t1 in zip(steps[:-1], steps[1:]):
        p, q = cloth(a, t0), cloth(a, t1)
        d = (*at(a + s * 90, 0.05), 0)
        w = lambda e, k: (e[0] + d[0] * k, e[1] + d[1] * k, e[2] - 0.17 * (k > 0) + 0.02)
        both("blue", w(p, 0), w(q, 0), w(q, 1), w(p, 1))
    # The pole that holds it up, and the rosette where it is tied.
    top, foot = cloth(a, 0.42), at(a - s * 7, 3.0)
    for k in range(6):
        c, e = [(0.035 * math.cos(math.pi * (k + i) / 3), 0.035 * math.sin(math.pi * (k + i) / 3)) for i in (0, 1)]
        S.quad("wood", (foot[0] + c[0], foot[1] + c[1], 0), (foot[0] + e[0], foot[1] + e[1], 0), (top[0] + e[0], top[1] + e[1], top[2]), (top[0] + c[0], top[1] + c[1], top[2]))
    S.turned([(0, top[2] - 0.12), (0.12, top[2] - 0.05), (0.15, top[2] + 0.03), (0.1, top[2] + 0.12), (0, top[2] + 0.15)], "paint", 10, top[:2])
# Blue pegs with a ball and a spike hold the foot of the cloth.
for a in np.linspace(OPEN + 3, 360 - OPEN - 3, 12):
    u, v = at(a, FOOT + 0.12)
    S.turned([(0.05, -0.2), (0.05, 0.1), (0.14, 0.18), (0.17, 0.3), (0.12, 0.42), (0.05, 0.47), (0.07, 0.53), (0.02, 0.75), (0, 0.75)], "blue", 10, (u, v))
# Swags over the opening.
swags = np.linspace(-OPEN - 2, OPEN + 2, 6)
for a, b in zip(swags[:-1], swags[1:]):
    n = 10
    for i in range(n):
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        drop = lambda x: 0.16 + 0.34 * math.sin(math.pi * (x - a) / (b - a))
        p, q = at(x0, R + 0.03), at(x1, R + 0.03)
        both("canvas", (*p, CROWN - drop(x0)), (*q, CROWN - drop(x1)), (*q, CROWN + 0.02), (*p, CROWN + 0.02))
        both("blue", (*at(x0, R + 0.05), CROWN - drop(x0) - 0.09), (*at(x1, R + 0.05), CROWN - drop(x1) - 0.09), (*at(x1, R + 0.05), CROWN - drop(x1) + 0.02), (*at(x0, R + 0.05), CROWN - drop(x0) + 0.02))
# The blue crown: a band with small arches below and leaves above, and eight taller spikes.
m = 48
for k in range(m):
    a, b = 360 * k / m, 360 * (k + 1) / m
    r = R + 0.1
    p, q = at(a, r), at(b, r)
    both("blue", (*p, CROWN - 0.02), (*q, CROWN - 0.02), (*q, CROWN + 0.24), (*p, CROWN + 0.24))
    c = at((a + b) / 2, r)
    for u in ((p, q, c),):
        S.tri("blue", (*u[0], CROWN + 0.24), (*u[1], CROWN + 0.24), (*u[2], CROWN + 0.38))
        S.tri("blue", (*u[1], CROWN + 0.24), (*u[0], CROWN + 0.24), (*u[2], CROWN + 0.38))
        S.tri("blue", (*u[1], CROWN), (*u[0], CROWN), (*u[2], CROWN - 0.12))
        S.tri("blue", (*u[0], CROWN), (*u[1], CROWN), (*u[2], CROWN - 0.12))
S.turned([(R - 0.02, CROWN), (R + 0.16, CROWN + 0.03), (R + 0.16, CROWN + 0.08), (R + 0.1, CROWN + 0.1)], "blue", m)
S.turned([(R + 0.1, CROWN + 0.2), (R + 0.16, CROWN + 0.22), (R + 0.02, CROWN + 0.26), (R - 0.3, CROWN + 0.24)], "blue", m)
for k in range(8):
    u, v = at(22.5 + 45 * k, R + 0.05)
    S.turned([(0.06, CROWN + 0.2), (0.05, CROWN + 0.45), (0.1, CROWN + 0.52), (0.04, CROWN + 0.62), (0.05, CROWN + 0.68), (0, CROWN + 0.8)], "blue", 8, (u, v))
# The dome, white with blue leaves down its ribs, a blue cap and a gold crescent on top.
dome = [(1.62, CROWN + 0.22), (1.52, CROWN + 0.4), (1.25, CROWN + 0.68), (0.9, CROWN + 0.95), (0.55, CROWN + 1.2), (0.3, CROWN + 1.42), (0.18, CROWN + 1.62)]
S.turned(dome, "paint", 32)
S.turned([(1.6, CROWN + 0.2), (1.72, CROWN + 0.24), (1.7, CROWN + 0.32), (1.56, CROWN + 0.36)], "blue", 32)
for k in range(8):
    a = 45 * k
    for (r0, z0), (r1, z1) in zip(dome[:-1], dome[1:]):
        for i in range(2):
            s0, s1 = i / 2, (i + 1) / 2
            f = lambda s: (r0 + (r1 - r0) * s + 0.02, z0 + (z1 - z0) * s + 0.015)
            (x0, y0), (x1, y1) = f(s0), f(s1)
            w0, w1 = min(9, 0.09 / x0 * 57), min(16, 0.045 / x1 * 57)
            S.quad("blue", (*at(a - w0, x0), y0), (*at(a + w0, x0), y0), (*at(a + w1, x1), y1), (*at(a - w1, x1), y1))
top = CROWN + 1.42
S.turned([(0.34, top - 0.1), (0.36, top), (0.2, top + 0.16), (0.12, top + 0.3)], "blue", 16)
S.turned([(0.12, top + 0.28), (0.2, top + 0.34), (0.2, top + 0.4), (0.08, top + 0.5), (0.13, top + 0.62), (0.05, top + 0.78), (0.09, top + 0.88), (0.03, top + 0.96), (0.03, top + 1.2), (0, top + 1.2)], "gold", 14)
moon = shapely.Point(1, top + 1.4).buffer(0.24, 12).difference(shapely.Point(1, top + 1.5).buffer(0.2, 12))
S.cutout("gold", (0, -1), (0, 1), moon, 0.06)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
