"""The Dome in Worthing, a seaside cinema of 1911: cream walls with green arched windows, a tower of eight sides with a lead dome, and a glass front under a terrace.
The plan, the roofs, the tower and the dome are measured in the national laser scan. The windows, the railings, the little lantern and the colors follow openly licensed photos on Wikimedia Commons.

u runs east along the sea front and v north, away from the sea. Heights are above the ground there.
"""
import math, sys
from deco import Deco, arc
from gothic import Stone

TURN, FOOT = 8.2, -1.0
S = Deco(0, 0)
beam = lambda *a: Stone.beam(S, *a)
COLORS = {"paint": "#ecdcae", "paint white": "#efece2", "paint green": "#2f7566", "brick": "#8f7763", "roof tile": "#8d4b37", "lead": "#4c5159", "glass": "#39484c", "metal": "#e9e7df", "slate": "#6a6660", "wood": "#2f7566"}
W, E, FRONT, EAVES, RIDGE, MID = -7.6, 10.7, -13.2, 7.8, 10.8, -8.3
CREAM, GREEN, WHITE = "paint", "paint green", "paint white"


def arched(at, sill, wide, spring, lights=3, **k):
    return dict(dict(at=at, sill=sill, wide=wide, spring=spring, arch="round", lights=lights, sash=3, bar=0.09, stone=GREEN, hood=False), **k)


# The front range: five arched windows onto the terrace, and a clay roof with gable ends.
n = 5
S.wall((W, FRONT), (E, FRONT), FOOT, EAVES, [arched((E - W) * (k + 0.5) / n, 4.05, 1.95, 1.75) for k in range(n)], kind=CREAM, deep=0.3, strings=[(7.0, 0.12, 0.07)])
for k in range(n + 1):
    u = W + (E - W) * k / n
    S.block(CREAM, max(u - 0.16, W), FRONT - 0.09, min(u + 0.16, E), FRONT + 0.05, 3.8, 7.55)
side = [(9.9, 7.85), (4.9, RIDGE + 0.1), (0, 7.85)]
S.wall((E, FRONT), (E, -3.3), FOOT, 7.85, [dict(at=5.6, sill=5.0, wide=1.7, spring=1.1, arch="flat", lights=3, sash=1, stone=GREEN, bar=0.08), dict(at=8.4, sill=5.0, wide=1.3, spring=1.0, arch="flat", lights=2, sash=1, stone=GREEN, bar=0.08),
                                            dict(at=5.0, sill=8.3, wide=0.8, spring=0.8, arch="flat", lights=2, sash=1, stone=GREEN, bar=0.08), dict(at=7.0, sill=2.4, wide=4.2, spring=0.75, arch="flat", lights=5, sash=1, stone=GREEN, bar=0.08)],
       kind="brick", deep=0.18, gable=side)
S.wall((W, -3.3), (W, FRONT), FOOT, 7.85, kind="brick", gable=side)
over = 0.55
S.quad("roof tile", (W - 0.1, FRONT - over, EAVES - 0.1), (E + 0.12, FRONT - over, EAVES - 0.1), (E + 0.12, MID, RIDGE + 0.12), (W - 0.1, MID, RIDGE + 0.12))
S.quad("roof tile", (E + 0.12, -3.3, EAVES + 0.12), (W - 0.1, -3.3, EAVES + 0.12), (W - 0.1, MID, RIDGE + 0.12), (E + 0.12, MID, RIDGE + 0.12))
S.quad(WHITE, (W - 0.1, FRONT, EAVES - 0.32), (E + 0.12, FRONT, EAVES - 0.32), (E + 0.12, FRONT - over, EAVES - 0.16), (W - 0.1, FRONT - over, EAVES - 0.16))
beam(GREEN, (W - 0.1, FRONT - over - 0.05, EAVES - 0.13), (E + 0.12, FRONT - over - 0.05, EAVES - 0.13), 0.09, 0.09)
beam("roof tile", (W - 0.1, MID, RIDGE + 0.15), (E + 0.12, MID, RIDGE + 0.15), 0.12, 0.08)
for (v0, z0) in ((FRONT - over, EAVES - 0.16), (-3.3, EAVES + 0.05)):
    beam(GREEN, (E + 0.1, v0, z0), (E + 0.1, MID, RIDGE + 0.05), 0.06, 0.13)

# The hall behind it, long and brick, with green windows and drainpipes, and a flat aisle on its west side.
A, B, NORTH, LOW, TOP, CREST = -6.8, 10.7, 26.2, 6.7, 11.4, 1.1
for a, b, c, z, t in (((B, -3.3), (B, 17.2), None, LOW, TOP), ((B - 0.6, 17.2), (B - 0.6, NORTH), None, 5.8, 10.3)):
    long = b[1] - a[1]
    m = round(long / 2.9)
    S.wall(a, b, FOOT, z, [dict(at=long * (k + 0.5) / m, sill=4.6, wide=1.5, spring=0.95, arch="flat", lights=3, sash=1, stone=GREEN, bar=0.08) for k in range(m)]
           + [arched(long * (k + 0.5) / m, 0.9, 1.2, 1.7, 2) if k % 3 else dict(at=long * (k + 0.5) / m, sill=0.05, wide=1.3, spring=2.3, arch="flat", lights=1, door=True, stone=GREEN, hood=False) for k in range(m)], kind="brick", deep=0.16, strings=[(3.7, 0.14, 0.06)])
    for k in range(m + 1):
        v = a[1] + long * k / m
        S.block("brick", a[0], v - 0.22, a[0] + 0.14, v + 0.22, FOOT, z - 0.1)
        if k % 2:
            beam(GREEN, (a[0] + 0.22, v + 0.3, FOOT), (a[0] + 0.22, v + 0.3, z), 0.055, 0.055)
    beam(GREEN, (a[0] + 0.3, a[1], z), (b[0] + 0.3, b[1], z), 0.09, 0.09)
    w = A if z == LOW else -8.0
    S.quad("slate", (a[0] + 0.3, a[1], z), (b[0] + 0.3, b[1], z), (CREST, b[1], t), (CREST, a[1], t))
    S.quad("slate", (w - 0.2, b[1], z), (w - 0.2, a[1], z), (CREST, a[1], t), (CREST, b[1], t))
    beam("slate", (CREST, a[1], t + 0.03), (CREST, b[1], t + 0.03), 0.14, 0.08)
    S.wall((w, b[1]), (w, a[1]), FOOT, z, kind="brick")
    S.wall((a[0], b[1]), (w, b[1]), FOOT, z, kind="brick", gable=[(a[0] - w, z), (a[0] - CREST, t), (0, z)])
    S.wall((w, a[1]), (a[0], a[1]), 5, z, kind="brick", gable=[(a[0] - w, z), (CREST - w, t), (0, z)])
S.prism("brick", [(-10.6, 3.4), (A, 3.4), (A, 16.9), (-10.6, 16.9)], FOOT, 6.75, cap="slate")
S.prism(CREAM, [(-14.6, -1.8), (W, -1.8), (W, 2.6), (-14.6, 2.6)], FOOT, 3.7, cap="slate")

# The glass front under the terrace, with a round porch in the middle on two columns.
OUT, DECK, CU, R = -17.7, 3.75, 1.3, 2.7
S.prism(CREAM, [(W, FRONT), (W, OUT + 0.25), (E, OUT + 0.25), (E, FRONT)], 2.95, DECK, bottom=True, cap="slate")
bow = arc((CU, OUT + 0.6), R, 198, 342, 14)
S.prism(CREAM, [(CU + R, OUT + 1.0), (CU - R, OUT + 1.0), *bow], 2.95, DECK, bottom=True, cap="slate")
for line, z, out in (([(W, OUT + 0.25), (bow[0][0], OUT + 0.25), *bow, (bow[-1][0], OUT + 0.25), (E, OUT + 0.25), (E, FRONT)], DECK, 0.12), ([(W, OUT + 0.25), (bow[0][0], OUT + 0.25), *bow, (bow[-1][0], OUT + 0.25), (E, OUT + 0.25), (E, FRONT)], 2.95, 0.07)):
    for p, q in zip(line, line[1:]):
        beam(CREAM if z > 3 else GREEN, (*p, z), (*q, z), out, 0.09)
rail = [(W, OUT + 0.4), (bow[0][0], OUT + 0.4), *arc((CU, OUT + 0.6), R - 0.12, 198, 342, 14), (bow[-1][0], OUT + 0.4), (E - 0.15, OUT + 0.4), (E - 0.15, FRONT - 0.1)]


def balusters(line, z, tall=1.0, step=0.42, ball=0.045, closed=False):
    """A white railing: posts close together under one thick rail."""
    for p, q in zip(line, line[1:] + ([line[0]] if closed else [])):
        beam(WHITE, (*p, z + tall), (*q, z + tall), 0.06, 0.05)
        beam(WHITE, (*p, z + 0.12), (*q, z + 0.12), 0.04, 0.04)
        k = max(1, round(math.dist(p, q) / step))
        for i in range(k):
            u, v = p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k
            beam(WHITE, (u, v, z), (u, v, z + tall), ball, ball)


balusters(rail, DECK)
SHOP = OUT + 0.75
for a, b in ((W, CU - 2.2), (CU + 2.2, E)):
    # Shop windows between slim cream piers, on a green plinth.
    m = 3
    step = (b - a) / m
    for k in range(m):
        S.panes((a + step * k + 0.18, SHOP), (a + step * (k + 1) - 0.18, SHOP), 0.65, 2.95, 1.0, 1)
        S.block(GREEN, a + step * k, SHOP, a + step * (k + 1), SHOP + 0.2, FOOT, 0.65)
        beam(WHITE, (a + step * k, SHOP - 0.08, 2.35), (a + step * (k + 1), SHOP - 0.08, 2.35), 0.05, 0.05)
    for k in range(m + 1):
        S.block(CREAM, a + step * k - 0.18, SHOP - 0.14, a + step * k + 0.18, SHOP + 0.2, FOOT, 2.95)
S.prism(CREAM, [(E - 0.2, SHOP), (E, SHOP), (E, FRONT), (E - 0.2, FRONT)], FOOT, 2.95)
S.prism(CREAM, [(W, SHOP), (W + 0.2, SHOP), (W + 0.2, FRONT), (W, FRONT)], FOOT, 2.95)
# The way in lies further back, dark behind the columns.
S.prism("wood", [(CU - 2.2, SHOP + 1.6), (CU + 2.2, SHOP + 1.6), (CU + 2.2, SHOP + 1.8), (CU - 2.2, SHOP + 1.8)], FOOT, 2.95)
S.panes((CU - 1.9, SHOP + 1.58), (CU + 1.9, SHOP + 1.58), 0.3, 2.5, 0.95, 1)
for s in (-1, 1):
    S.block(CREAM, CU + s * 2.2 - 0.05, SHOP, CU + s * 2.2 + 0.05, SHOP + 1.7, FOOT, 2.95)
    at = (CU + s * 1.5, OUT - 1.25)
    S.turned([(0.34, FOOT), (0.34, 0.25), (0.23, 0.4), (0.21, 2.6), (0.34, 2.8), (0.34, 2.96)], CREAM, 14, at)

# The tower: eight sides, with two rows of arched windows, a white railing, a lead dome and a small open lantern.
TU, TV, FLAT = 1.35, -8.45, 4.75
r = FLAT / math.cos(math.pi / 8)
corner = lambda rad: [(TU + rad * math.cos(math.pi * (k + 0.5) / 4), TV + rad * math.sin(math.pi * (k + 0.5) / 4)) for k in range(8)]
ring = corner(r)
wide = math.dist(ring[0], ring[1])
for a, b in zip(ring, ring[1:] + ring[:1]):
    S.wall(a, b, 7.2, 16.3, [arched(wide / 2, 9.3, 1.9, 1.15), arched(wide / 2, 12.95, 1.9, 1.25)], kind=CREAM, deep=0.32, strings=[(12.2, 0.2, 0.1), (15.7, 0.16, 0.1)])
    for p in (a, b):
        c = (p[0] - TU, p[1] - TV)
        k = 1 / math.hypot(*c)
        beam(CREAM, (p[0] + c[0] * k * 0.02, p[1] + c[1] * k * 0.02, 7.2), (p[0] + c[0] * k * 0.02, p[1] + c[1] * k * 0.02, 16.2), 0.13, 0.13)
S.prism(CREAM, corner(r + 0.4), 16.2, 16.42, bottom=True)
S.prism(GREEN, corner(r + 0.55), 16.42, 16.56, bottom=True)
S.prism("lead", corner(r + 0.42), 16.56, 16.66)
balusters(corner(r + 0.3), 16.62, 0.85, 0.45, 0.05, closed=True)
dome = [(4.55, 16.6), (4.5, 17.5), (4.28, 18.4), (3.85, 19.3), (3.15, 20.1), (2.25, 20.75), (1.2, 21.2), (0.7, 21.3)]
S.turned(dome, "lead", 32, (TU, TV))
for k in range(16):
    c, s = math.cos(math.pi * k / 8), math.sin(math.pi * k / 8)
    for (r0, z0), (r1, z1) in zip(dome, dome[1:]):
        beam("lead", (TU + r0 * c, TV + r0 * s, z0), (TU + r1 * c, TV + r1 * s, z1), 0.05, 0.07)
S.turned([(0.95, 21.15), (0.95, 21.5), (0.8, 21.55)], WHITE, 16, (TU, TV))
S.turned([(0.8, 21.55), (0.0, 21.56)], WHITE, 16, (TU, TV))
for k in range(8):
    c, s = math.cos(math.pi * (k + 0.5) / 4), math.sin(math.pi * (k + 0.5) / 4)
    beam(WHITE, (TU + 0.66 * c, TV + 0.66 * s, 21.5), (TU + 0.66 * c, TV + 0.66 * s, 22.75), 0.09, 0.09)
S.turned([(0.3, 21.5), (0.3, 22.7)], "lead", 10, (TU, TV))
S.turned([(0.0, 22.68), (0.92, 22.7), (0.95, 22.85), (0.75, 22.95), (0.7, 23.2), (0.45, 23.55), (0.1, 23.8)], WHITE, 16, (TU, TV))
S.turned([(0.07, 23.7), (0.06, 25.0), (0.02, 26.6)], WHITE, 6, (TU, TV))

print(S.write(sys.argv[1], TURN, COLORS), "triangles")
