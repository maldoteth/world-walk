"""The two grandstands of Epsom Downs, where the Derby is run: the Queen's Stand of 1992, with white decks like a ship, and the Duchess's Stand of 2009, with a long curved roof over a terrace of steps.
The plan, the decks, the roofs and the steps are measured in the national laser scan. The windows, columns and colors follow openly licensed photos on Wikimedia Commons. No open photo shows the backs, so they are plain.

u runs along the course and v away from it. Heights are above the ground behind the Queen's Stand.
"""
import math, sys
from deco import Deco, arc
from gothic import Stone

TURN, FOOT = -4.3, -2.5
S = Deco(0, 0)
beam = lambda *a: Stone.beam(S, *a)
COLORS = {"paint": "#eeeeea", "lead": "#a9adb0", "glass": "#4a6470", "glass rail": "#8fb0c4", "metal": "#d9dcdd", "metal dark": "#5c6268", "concrete": "#a8a49c", "wood": "#4a4a4c", "brick": "#9c5a44"}
WHITE, RAIL, STEEL, DARK = "paint", "glass rail", "metal", "metal dark"


def both(kind, a, b, c, d):
    S.quad(kind, a, b, c, d)
    S.quad(kind, d, c, b, a)


def fence(line, z, tall=1.05):
    """A clear balustrade with a thin steel rail."""
    for a, b in zip(line, line[1:]):
        both(RAIL, (*a, z), (*b, z), (*b, z + tall), (*a, z + tall))
        beam(STEEL, (*a, z + tall), (*b, z + tall), 0.045, 0.045)


# The Queen's Stand. Five decks, each with a glass front set back behind its balcony, and white bands around the sides.
W, E, F, B = -21.6, 26.2, -17.2, 16.6
COLS = [-21.0, -17.6, -10.2, -2.8, 4.4, 11.8, 19.4, 25.6]
LEVELS = [5.6, 9.2, 12.8, 16.4, 20.0]


def around(w, e, f, b, r=2.4):
    return [*arc((e - r, f + r), r, -90, 0, 5), (e, b), (w, b), *arc((w + r, f + r), r, 180, 270, 5)]


S.prism(WHITE, [(W + 1.5, F + 2.6), (E - 1.5, F + 2.6), (E - 1.5, B - 0.4), (W + 1.5, B - 0.4)], FOOT, 5.4, top=False)
for i, z in enumerate(LEVELS):
    ring = around(W, E, F, B)
    S.prism(WHITE, ring, z - 0.5, z, bottom=True, cap="lead")
    fence([(COLS[0] + 1.4, F + 0.1), (COLS[-1] - 1.4, F + 0.1)], z)
    # White bands wrap the sides and end in a round nose beside the front.
    for s, x in ((-1, W), (1, E)):
        nose = arc((x - s * 1.2, F + 0.9), 2.3, 270, 180 if s < 0 else 360, 6)
        line = [(x - s * 1.4, F - 1.4), *nose, (x + s * 1.1, B - 0.5)]
        for a, b in zip(line, line[1:]):
            both(WHITE, (*a, z - 0.55), (*b, z - 0.55), (*b, z + 1.0), (*a, z + 1.0))
        for up in (z - 0.02, z - 0.5):
            S.prism("lead" if up > z - 0.1 else WHITE, [(x - s * 1.5, F - 1.35), *nose, (x + s * 1.05, B - 0.5), (x - s * 1.5, B - 0.5)], up, up + 0.02, bottom=True)
    if i < 4:
        low, high = z, z + 3.1
        S.panes((W + 1.2, F + 2.6), (E - 1.2, F + 2.6), low, high, 1.85, 0)
        for a, b in (((E - 1.2, F + 2.6), (E - 1.2, B - 0.4)), ((W + 1.2, B - 0.4), (W + 1.2, F + 2.6))):
            S.panes(a, b, low + 0.2, high, 2.7, 0)
        S.quad(WHITE, (E - 1.2, B - 0.4, low), (W + 1.2, B - 0.4, low), (W + 1.2, B - 0.4, high), (E - 1.2, B - 0.4, high))
        S.panes((E - 3, B - 0.38), (W + 3, B - 0.38), low + 1.0, low + 2.3, 2.4, 0)
for u in COLS:
    S.turned([(0.24, 2.5), (0.24, 20)], WHITE, 12, (u, F + 0.55))
# Stairs run down the west side in front of the glass.
for z0, z1, v0, v1 in ((9.2, 5.6, -4, 4), (12.8, 9.2, 4, -4), (16.4, 12.8, -4, 4), (5.6, 0.6, -13, -3)):
    a, b = (W - 0.4, v0, z0), (W - 0.4, v1, z1)
    both(WHITE, (a[0], a[1], z0 - 0.3), (b[0], b[1], z1 - 0.3), (b[0], b[1], z1 + 0.9), (a[0], a[1], z0 + 0.9))
    S.quad("concrete", (W + 1, v0, z0), (W - 0.4, v0, z0), (W - 0.4, v1, z1), (W + 1, v1, z1))
    S.quad("concrete", (W - 0.4, v0, z0 - 0.05), (W + 1, v0, z0 - 0.05), (W + 1, v1, z1 - 0.05), (W - 0.4, v1, z1 - 0.05))
# The top of the stand: glass rooms under a flat roof, with a lower roof tipped up on each side.
S.panes((-17.6, -13.6), (23.4, -13.6), 20, 22.4, 1.9, 0)
for a, b in (((23.4, -13.6), (23.4, 8.4)), ((-17.6, 8.4), (-17.6, -13.6))):
    S.panes(a, b, 20, 22.2, 2.4, 0)
S.quad(WHITE, (23.4, 8.4, 20), (-17.6, 8.4, 20), (-17.6, 8.4, 24.8), (23.4, 8.4, 24.8))
S.panes((-10.2, -16.2), (11.8, -16.2), 20, 23.2, 1.85, 1)
for a, b in (((11.8, -16.2), (11.8, -13.4)), ((-10.2, -13.4), (-10.2, -16.2))):
    S.quad(WHITE, (*a, 20), (*b, 20), (*b, 23.4), (*a, 23.4))
S.prism(WHITE, [(-10.8, -17.0), (12.4, -17.0), (12.4, -12.0), (-10.8, -12.0)], 23.3, 23.65, bottom=True, cap="lead")
fence([(-10.6, -12.2), (-10.6, -16.9), (12.2, -16.9), (12.2, -12.2)], 23.65)
S.panes((-11.6, -12.0), (19.6, -12.0), 23.6, 25.2, 2.0, 0)
for low_, high_, (a, z0), (b, z1) in ((0, 0, (-21.4, 21.9), (-11.6, 24.3)), (0, 0, (26.4, 22.5), (18.6, 24.6))):
    f, k = -16.4, 8.8
    p = [(a, f, z0), (b, f, z1), (b, k, z1), (a, k, z0)]
    p = p if a < b else p[::-1]
    S.quad("lead", *(((x, y, z + 0.28) for x, y, z in p)))
    S.quad(WHITE, *p[::-1])
    for q, r in zip(p, p[1:] + p[:1]):
        S.quad(WHITE, q, r, (r[0], r[1], r[2] + 0.28), (q[0], q[1], q[2] + 0.28))
    for v in (-13, -5, 3):
        beam(STEEL, (a + (2.4 if a < b else -2.4), v, 20), (a + (2.4 if a < b else -2.4), v, z0 + 0.5), 0.09, 0.09)
S.prism(WHITE, around(-13.4, 21.4, -15.4, 9.2, 1.2), 25.2, 25.55, bottom=True, cap="lead")
S.block(WHITE, 3.5, -11, 12.5, -5, 25.5, 26.7, cap="lead")
S.block("lead", 13.0, 0.5, 17.0, 6.5, 25.5, 27.0)
for u, v, z in ((-2.0, 4, 34), (9.0, 4, 32)):
    beam(WHITE, (u, v, 25.5), (u, v, z), 0.06, 0.06)
# The front terrace, with steps of seats on both sides of a glass hall, and the winner's rooms below.
S.prism(WHITE, [(-21, F + 2), (-21, -23.6), (26.4, -23.6), (26.4, F + 2)], FOOT, 2.6, cap="concrete")
fence([(-21, -17), (-21, -23.5), (26.4, -23.5), (26.4, -17)], 2.6)
S.panes((-10.2, F + 1.4), (11.8, F + 1.4), 2.6, 5.1, 1.85, 0)
for a, b in ((-20.4, -10.2), (11.8, 25.8)):
    n = 7
    for k in range(n):
        S.block(WHITE, a, F + 1.6, b, F - 3.6 + 0.62 * k, 2.6 + 2.9 * k / n, 2.6 + 2.9 * (k + 1) / n)
    for u in (a, b):
        both(WHITE, (u, F + 0.6, 2.6), (u, F - 4.0, 2.6), (u, F - 4.0, 3.7), (u, F + 0.6, 6.5))
S.panes((-13.4, -23.66), (7.6, -23.66), -1.4, 1.5, 2.1, 0)
S.block("metal dark", -14.0, -26.2, 8.2, -23.6, 1.7, 2.05, bottom=True)
for u in range(-13, 9, 5):
    beam(WHITE, (u, -26.0, -2), (u, -26.0, 1.8), 0.08, 0.08)

# The Duchess's Stand. Its roof is one long wing: highest over the steps, and curving down at the back and at the east end.
A, Z = 41.0, 130.2
PROFILE = [(21.2, 16.4), (19.0, 17.6), (15.8, 18.8), (11.8, 20.0), (7.8, 20.7), (3.8, 21.2), (-0.2, 21.4), (-8.0, 21.45), (-14.0, 21.75), (-22.6, 22.35)]


def front(u):
    """How far the roof reaches toward the course: least at its two ends."""
    t = (u - (A + Z) / 2) / ((Z - A) / 2)
    return -22.7 + 5.2 * abs(t) ** 2.6


def drop(u):
    """How far the roof sinks at the east end."""
    return 0 if u < 121 else 10.5 * ((u - 121) / 11.5) ** 2.7


us = [A + (121 - A) * k / 10 for k in range(11)] + [123, 125, 127, 128.6, 130, 131.2, 132.2]
grid = []
for u in us:
    f = front(min(u, Z))
    grid.append([(u, v if v > -8 else -8 + (v + 8) * (f + 8) / (-14.6), z - drop(u)) for v, z in PROFILE])
for g, h in zip(grid, grid[1:]):
    for (p, q), (r, s) in zip(zip(g, g[1:]), zip(h, h[1:])):
        S.quad("lead", q, s, r, p)
        d = lambda c: (c[0], c[1], c[2] - (0.35 if c[1] < -13.9 else 0.75))
        S.quad(DARK, d(p), d(r), d(s), d(q))
    S.quad(DARK, (*g[-1][:2], g[-1][2] - 0.35), (*h[-1][:2], h[-1][2] - 0.35), h[-1], g[-1])
    S.quad(DARK, (*h[0][:2], h[0][2] - 0.75), (*g[0][:2], g[0][2] - 0.75), g[0], h[0])
for g, turn in ((grid[0], 1), (grid[-1], -1)):
    for p, q in zip(g, g[1:]):
        r = [p, q, (*q[:2], q[2] - 0.7), (*p[:2], p[2] - 0.7)]
        S.quad(DARK, *(r if turn > 0 else r[::-1]))
# Ribs under the roof, each on a column in the glass front.
for u in [A + 4 + 8.05 * k for k in range(11)]:
    f = front(u)
    beam(WHITE, (u, -9.4, 9.9), (u, -9.4, 21.0 - drop(u)), 0.17, 0.17)
    beam(STEEL, (u, -9.4, 20.5 - drop(u)), (u, f + 0.6, 21.6 - drop(u)), 0.12, 0.22)
    beam(STEEL, (u, -9.4, 17.6), (u, f + 6.0, 21.1 - drop(u)), 0.08, 0.08)
EAST = 126.4
for z in (9.9, 13.4, 16.9):
    # Three floors look out over the course from behind glass balconies.
    S.panes((A + 1.2, -7.8), (EAST, -7.8), z, z + (3.0 if z < 16 else 3.6), 2.0, 0)
    S.prism(WHITE, [(A + 0.8, -10.0), (EAST, -10.0), (EAST, -6), (A + 0.8, -6)], z - 0.4, z, bottom=True, cap="concrete")
    fence([(A + 0.9, -9.9), (EAST, -9.9)], z)
S.prism(WHITE, [(A + 1.0, -7.4), (EAST + 0.4, -7.4), (EAST + 0.4, 20.0), (A + 1.0, 20.0)], FOOT + 1, 15.9, top=False)
for u, turn in ((A + 1.0, 1), (EAST + 0.4, -1)):
    # The end walls reach up to the curve of the roof.
    side = [(v, z - drop(u) - 0.5) for v, z in PROFILE if -10 < v < 20]
    side = [(20.0, 16.4)] + side + [(-7.4, 20.9 - drop(u))]
    for (v0, z0), (v1, z1) in zip(side, side[1:]):
        q = [(u, v0, 15.9), (u, v1, 15.9), (u, v1, max(z1, 15.9)), (u, v0, max(z0, 15.9))]
        S.quad(WHITE, *(q if turn > 0 else q[::-1]))
for v in (-3, 1.5, 6, 10.5):
    for z in (4.5, 8.2, 12.0):
        S.panes((EAST + 0.42, v), (EAST + 0.42, v + 2.0), z, z + 1.5, 1.0, 0)
        S.panes((A + 0.98, v + 2.0), (A + 0.98, v), z, z + 1.5, 1.0, 0)
for z in (4.0, 8.0, 12.0):
    S.panes((EAST - 2, 20.03), (96.5, 20.03), z, z + 1.8, 2.4, 0)
    S.panes((72.5, 20.03), (A + 3, 20.03), z, z + 1.8, 2.4, 0)
S.block(WHITE, 73.2, 12.0, 96.2, 25.6, FOOT + 1, 20.2, cap="lead")
for z in (2.0, 6.0, 10.0, 14.0):
    S.panes((94, 25.63), (75.4, 25.63), z, z + 2.2, 2.3, 0)
# The terrace: concrete steps with rails to lean on, cut by three stairs with white walls, and a white wall along each end.
steps, V0, V1, Z0, Z1 = 17, -25.6, -9.6, 1.6, 9.6
rise, tread = (Z1 - Z0) / steps, (V1 - V0) / steps
for k in range(steps):
    z, v = Z0 + rise * k, V0 + tread * k
    S.quad("concrete", (A + 1.4, v, z - (3 if not k else 0)), (124.6, v, z - (3 if not k else 0)), (124.6, v, z + rise), (A + 1.4, v, z + rise))
    S.quad("concrete", (A + 1.4, v, z + rise), (124.6, v, z + rise), (124.6, v + tread, z + rise), (A + 1.4, v + tread, z + rise))
    if k % 3 == 1:
        for i in range(24):
            u = A + 3 + 3.42 * i + (k % 2) * 1.2
            beam(STEEL, (u, v + 0.3, z + rise + 1.0), (u + 1.9, v + 0.3, z + rise + 1.0), 0.04, 0.04)
            for e in (0.1, 1.8):
                beam(STEEL, (u + e, v + 0.3, z + rise), (u + e, v + 0.3, z + rise + 1.0), 0.035, 0.035)
for u, thick in ((A + 1.2, 0.4), (62.0, 0.3), (64.4, 0.3), (83.0, 0.3), (85.4, 0.3), (104.0, 0.3), (106.4, 0.3), (124.6, 0.5)):
    low = 1.1 if thick > 0.35 else 0.9
    for x, turn in ((u - thick / 2, 1), (u + thick / 2, -1)):
        q = [(x, V1, 0), (x, V0, 0), (x, V0, Z0 + low), (x, V1, Z1 + low)]
        S.quad(WHITE, *(q if turn > 0 else q[::-1]))
    S.quad(WHITE, (u - thick / 2, V0, Z0 + low), (u + thick / 2, V0, Z0 + low), (u + thick / 2, V1, Z1 + low), (u - thick / 2, V1, Z1 + low))
    S.quad(WHITE, (u - thick / 2, V0, 0), (u + thick / 2, V0, 0), (u + thick / 2, V0, Z0 + low), (u - thick / 2, V0, Z0 + low))
# A low link between the two stands.
S.block(WHITE, 26.4, -16.0, 30.4, -2.0, FOOT, 5.8, cap="lead")
S.panes((26.8, -16.02), (30.0, -16.02), 0.6, 4.6, 1.6, 1)

print(S.write(sys.argv[1], TURN, COLORS), "triangles")
