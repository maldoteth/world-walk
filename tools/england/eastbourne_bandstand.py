"""Eastbourne Bandstand, opened in 1935: a stage under a blue dome with a spike, in the bend of a walkway on columns, and rows of deck chairs between it and the promenade's balcony.
The plan and all heights are measured in the national laser scan. Colors, columns, railings, lamps and chairs follow openly licensed photos on Wikimedia Commons. The floor under the chairs rises a little toward the promenade, because the map's ground does.

u runs along the promenade to the north-east and v away from the sea. Heights are above Ordnance Datum, until the end of this file moves the model's zero to the floor in front of the stage.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN, ZERO = 54.0, 6.2
S = Stone()
COLORS = {"brick": "#a07a68", "ashlar": "#d8c9ab", "stone": "#cfc4ae", "copper": "#3aa0a6", "paint blue": "#27459b", "paint": "#f2efe6", "paint purple": "#6d3566", "wood": "#56332a", "metal": "#4a5a6b", "glass": "#33414b", "concrete": "#b9a894", "dark": "#4b3f4c", "paint green": "#4f9a7c", "lamp": "#fff3d6"}
MID = -0.7
half = lambda pts: [(MID + x, y) for x, y in pts] + [(MID - x, y) for x, y in pts[::-1]]


def smooth(pts, times=2):
    for _ in range(times):
        out = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            out += [(x0 * 0.75 + x1 * 0.25, y0 * 0.75 + y1 * 0.25), (x0 * 0.25 + x1 * 0.75, y0 * 0.25 + y1 * 0.75)]
        pts = out + [pts[-1]]
    return pts


# From the promenade around the sea side and back: the outer and the inner edge of the walkway.
OUT = smooth([(30.6, 11.3), (30.8, 3), (29.6, -3), (25.5, -8), (18, -12.2), (9, -13.4), (0, -14.4), (-9, -13.4), (-18, -12.2), (-25.5, -8), (-29.6, -3), (-30.8, 3), (-30.6, 11.3)])
IN = smooth([(22.6, 11.3), (22.6, 4), (21, -0.8), (17, -4.2), (11, -5.0), (5, -5.0), (-5, -5.0), (-11, -5.0), (-17, -4.2), (-21, -0.8), (-22.6, 4), (-22.6, 11.3)])
OUT, IN = [(MID + x, y) for x, y in OUT], [(MID + x, y) for x, y in IN]
DECK, UNDER = 9.5, 8.45
floor = lambda v: 6.62 + 0.115 * max(0.0, v)
middle = lambda v: DECK + 0.075 * max(0.0, v - 11.3)


def along(line, step, start=0.0):
    """Places every `step` meters on a line, with the way it runs there."""
    left = start
    for a, b in zip(line, line[1:]):
        long = math.dist(a, b)
        while left < long:
            yield (a[0] + (b[0] - a[0]) * left / long, a[1] + (b[1] - a[1]) * left / long), ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
            left += step
        left -= long


def rail(line, z):
    for a, b in zip(line, line[1:]):
        za, zb = z(a[1]), z(b[1])
        for up, r in ((1.08, 0.04), (0.6, 0.022), (0.16, 0.022)):
            S.beam("paint blue", (*a, za + up), (*b, zb + up), r, r)
    for p, _ in along(line, 0.62):
        S.beam("paint blue", (*p, z(p[1])), (*p, z(p[1]) + 1.08), 0.022, 0.022)


def lamp(p, z):
    S.beam("paint blue", (*p, z), (*p, z + 3.4), 0.055, 0.055)
    S.turned([(0.05, z + 3.35), (0.22, z + 3.5), (0.24, z + 3.72), (0.12, z + 3.95), (0, z + 3.98)], "lamp", 8, p)


def column(p, low, high, r=0.24, kind="ashlar", m=10):
    S.turned([(r * 1.35, low), (r * 1.35, low + 0.16), (r, low + 0.24), (r * 0.9, high - 0.42), (r * 1.3, high - 0.26), (r * 1.45, high)], kind, m, p)


# The walkway. Its line runs with the arena on the left, so the sea is on the right of OUT.
OUT, IN = OUT[::-1], IN[::-1]
n = min(len(OUT), len(IN))
pick = lambda line, t: next((p for p, _ in along(line, 1e9, t * sum(math.dist(a, b) for a, b in zip(line, line[1:])) * 0.99999)), line[-1])
ways = [(pick(OUT, k / 60), pick(IN, k / 60)) for k in range(61)]
for (a, c), (b, d) in zip(ways, ways[1:]):
    S.quad("concrete", (*a, DECK), (*b, DECK), (*d, DECK), (*c, DECK))
    S.quad("dark", (*c, UNDER), (*d, UNDER), (*b, UNDER), (*a, UNDER))
    S.quad("ashlar", (*a, UNDER - 0.1), (*b, UNDER - 0.1), (*b, DECK + 0.12), (*a, DECK + 0.12))
    S.quad("ashlar", (*d, UNDER - 0.1), (*c, UNDER - 0.1), (*c, DECK + 0.12), (*d, DECK + 0.12))
    # The rooms under it stand back from both edges.
    q = lambda o, i, t: (o[0] + (i[0] - o[0]) * t, o[1] + (i[1] - o[1]) * t)
    S.quad("stone", (*q(a, c, 0.45), 4.0), (*q(b, d, 0.45), 4.0), (*q(b, d, 0.45), UNDER), (*q(a, c, 0.45), UNDER))
    S.quad("dark", (*q(b, d, 0.62), 5.4), (*q(a, c, 0.62), 5.4), (*q(a, c, 0.62), UNDER), (*q(b, d, 0.62), UNDER))
for line, low, off in ((OUT, 4.0, 0.42), (IN, 5.6, -0.42)):
    for p, d in along(line, 3.9, 1.6):
        spot = (p[0] - d[1] * off, p[1] + d[0] * off)
        if line is IN and abs(spot[0] - MID) < 7:
            continue
        column(spot, low, UNDER, 0.2, m=8)
rail(OUT, lambda v: DECK + 0.1)
gap = [k for k, p in enumerate(IN) if abs(p[0] - MID) < 6.2]
rail(IN[: gap[0]], lambda v: DECK + 0.1)
rail(IN[gap[-1] + 1 :], lambda v: DECK + 0.1)
for p, d in along(OUT, 9.0, 2.0):
    lamp((p[0] - d[1] * 0.5, p[1] + d[0] * 0.5), DECK)

# The floor with its deck chairs, all of which look at the stage.
rows = np.arange(-6.5, 11.4, 1.0)
inside = [(u, v) for u, v in IN]
for v0, v1 in zip(rows, rows[1:]):
    w = 22.8 if v0 > 1 else 22.8 - 0.32 * (1 - v0) ** 1.35
    S.quad("concrete" if round(v0) % 3 else "brick", (MID - w, v0, floor(v0)), (MID + w, v0, floor(v0)), (MID + w, v1, floor(v1)), (MID - w, v1, floor(v1)))
STAGE = (MID - 0.5, -2.5)
for row, v in enumerate(np.arange(1.2, 10.8, 1.02)):
    for u in np.arange(-19.5, 19.6, 0.68):
        if abs(abs(u) - 7.6) < 0.75 or math.hypot(u, v - STAGE[1]) < 7.6 or abs(u) > 20 - max(0, 2.5 - v) * 1.5:
            continue
        x, z = MID + u, floor(v)
        S.quad("paint purple", (x - 0.27, v - 0.42, z + 0.44), (x + 0.27, v - 0.42, z + 0.44), (x + 0.27, v + 0.12, z + 0.34), (x - 0.27, v + 0.12, z + 0.34))
        S.quad("paint purple", (x - 0.27, v + 0.12, z + 0.34), (x + 0.27, v + 0.12, z + 0.34), (x + 0.27, v + 0.42, z + 0.98), (x - 0.27, v + 0.42, z + 0.98))
        S.quad("paint purple", (x + 0.27, v + 0.13, z + 0.33), (x - 0.27, v + 0.13, z + 0.33), (x - 0.27, v + 0.43, z + 0.97), (x + 0.27, v + 0.43, z + 0.97))
        for e in (-0.27, 0.27):
            S.beam("wood", (x + e, v + 0.4, z), (x + e, v - 0.42, z + 0.44), 0.02, 0.02)

# The promenade side: a terrace over the back of the arena, and a covered balcony with a green wall.
A, B = MID - 40, MID + 40
S.quad("concrete", (MID - 31, 11.3, middle(11.3)), (MID + 31, 11.3, middle(11.3)), (MID + 31, 19.6, middle(19.6)), (MID - 31, 19.6, middle(19.6)))
S.quad("ashlar", (MID - 22.7, 11.3, UNDER - 0.1), (MID + 22.7, 11.3, UNDER - 0.1), (MID + 22.7, 11.3, DECK + 0.12), (MID - 22.7, 11.3, DECK + 0.12))
S.quad("dark", (MID - 22.7, 12.6, 6.5), (MID + 22.7, 12.6, 6.5), (MID + 22.7, 12.6, UNDER), (MID - 22.7, 12.6, UNDER))
S.quad("dark", (MID - 22.7, 12.6, UNDER), (MID + 22.7, 12.6, UNDER), (MID + 22.7, 11.3, UNDER), (MID - 22.7, 11.3, UNDER))
for u in np.arange(MID - 21, MID + 21.5, 4.2):
    column((u, 11.55), 7.2, UNDER, 0.2, m=8)
rail([(MID - 22.6, 11.4), (MID + 22.6, 11.4)], lambda v: DECK + 0.1)
for u in (MID - 31, MID + 31):
    p, q = sorted((u, u - math.copysign(0.3, u - MID)))
    S.block("ashlar", p, 11.3, q, 19.6, 5.5, DECK + 0.7)
W, TOP = 26.0, 13.35
S.block("concrete", MID - W, 19.5, MID + W, 27.0, TOP - 0.18, TOP)
S.block("ashlar", MID - W, 19.35, MID + W, 19.75, TOP - 0.85, TOP + 0.1, bottom=True)
S.quad("paint", (MID + W, 19.75, TOP - 0.3), (MID - W, 19.75, TOP - 0.3), (MID - W, 22.4, TOP - 0.3), (MID + W, 22.4, TOP - 0.3))
S.wall((MID - W, 22.4), (MID + W, 22.4), 9.8, TOP - 0.2, [dict(at=2 + k * 4, sill=11.1, wide=2.6, spring=1.3, arch="flat", lights=4, stone="paint", hood=False) for k in range(13)], kind="paint green", deep=0.1)
for a, b in (((MID - W, 27.0), (MID - W, 19.5)), ((MID + W, 19.5), (MID + W, 27.0)), ((MID + W, 27.0), (MID - W, 27.0))):
    S.wall(a, b, 8.5, TOP, kind="ashlar")
for u in np.linspace(MID - W + 0.6, MID + W - 0.6, 14):
    column((u, 19.7), middle(19.6), TOP - 0.85, 0.17, "paint", 8)
rail([(MID - W, 27.0), (MID - W, 19.5), (MID + W, 19.5), (MID + W, 27.0)], lambda v: TOP + 0.08)
for u in np.linspace(MID - W + 1, MID + W - 1, 6):
    lamp((u, 19.9), TOP)

# The bandstand. Its front is round and its back, toward the sea, has five flat sides.
at = lambda r, a: (STAGE[0] + r * math.cos(a), STAGE[1] + r * math.sin(a))
FLOOR, HEAD, EDGE = 8.0, 12.25, 13.45
m = 40
S.turned([(5.95, 5.8), (5.95, 6.85), (5.7, 6.9), (5.7, 7.65), (5.9, 7.7), (5.9, 8.05), (5.5, 8.05)], "stone", m, STAGE)
S.turned([(5.97, 6.5), (5.97, 6.8)], "metal", m, STAGE)
S.turned([(5.92, 7.72), (5.92, 8.0)], "metal", m, STAGE)
S.prism("wood", [at(5.6, 2 * math.pi * k / m) for k in range(m)], FLOOR - 0.1, FLOOR + 0.02)
for k in range(7):
    column(at(5.05, math.pi * (k + 0.35) / 6.7), FLOOR, HEAD, 0.3, m=14)
S.turned([(4.6, HEAD), (5.5, HEAD), (5.5, HEAD + 0.4), (5.62, HEAD + 0.45), (5.62, HEAD + 0.8), (5.95, HEAD + 1.0), (5.95, EDGE)], "ashlar", m, STAGE)
S.turned([(6.1, EDGE), (5.7, EDGE + 0.36), (5.0, EDGE + 0.58), (3.9, EDGE + 0.74), (3.35, EDGE + 0.78)], "copper", m, STAGE)
S.turned([(3.1, EDGE + 0.7), (3.1, EDGE + 1.02)], "ashlar", m, STAGE)
S.turned([(3.4, EDGE + 1.02), (3.1, EDGE + 1.3), (2.2, EDGE + 1.6), (1.0, EDGE + 1.78), (0.5, EDGE + 1.82)], "copper", m, STAGE)
S.turned([(0.5, EDGE + 1.8), (0.42, EDGE + 2.05), (0.2, EDGE + 2.2), (0.16, EDGE + 2.5), (0.0, EDGE + 3.9)], "metal", 10, STAGE)
S.prism("wood", [at(5.4, 2 * math.pi * k / m) for k in range(m)], HEAD + 0.02, HEAD + 0.06, bottom=True)
back = [at(5.95, math.pi + math.pi * k / 5) for k in range(6)]
for k, (a, b) in enumerate(zip(back, back[1:])):
    long = math.dist(a, b)
    S.wall(a, b, 5.4, EDGE + 0.15, [dict(at=long / 2, sill=10.6, wide=0.95, spring=1.5, arch="flat", lights=3, rows=4, bar=0.05, stone="paint blue", hood=False)] if k in (0, 1, 3, 4) else [dict(at=long / 2, sill=9.6, wide=1.2, spring=2.1, arch="flat", lights=1, door=True, hood=False)], kind="ashlar", deep=0.2)
    S.quad("ashlar", (*a, EDGE + 0.15), (*b, EDGE + 0.15), (*at(5.2, math.pi + math.pi * (k + 1) / 5), EDGE + 0.3), (*at(5.2, math.pi + math.pi * k / 5), EDGE + 0.3))
# Inside, a wooden shell with tall windows.
inner = [at(4.7, math.pi + math.pi * k / 5) for k in range(6)][::-1]
for a, b in zip(inner, inner[1:]):
    long = math.dist(a, b)
    S.wall(a, b, FLOOR, HEAD + 0.05, [dict(at=long / 2 + x, sill=9.3, wide=0.8, spring=2.6, arch="flat", lights=2, rows=5, bar=0.05, stone="wood", hood=False) for x in (-0.6, 0.6)], kind="wood", deep=0.12)
for s in (1, -1):
    # Steps from the floor up to the walkway on both sides.
    for k in range(10):
        u = STAGE[0] + s * (6.4 + 0.3 * k)
        p, q = sorted((u, u + s * 0.32))
        S.block("stone", p, -5.0, q, -3.7, 5.8, 9.4 - 0.32 * k)
S.faces = {kind: [tuple((p[0], p[1], p[2] - ZERO) for p in face) for face in faces] for kind, faces in S.faces.items()}
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
