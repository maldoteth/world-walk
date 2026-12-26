"""The De La Warr Pavilion in Bexhill, of 1935: a long white hall by the sea, with its round glass staircase and the decks in front of its windows.
Plan and heights are measured in the national laser scan and the open map. The openings of the theater and the thin rails follow what is usual for the house.

u runs east, v runs north, both from a spot behind the staircase. Heights are above the terrace.
"""
import math, sys
from pier import Pier

S = Pier(0, -3)
COLORS = {"paint": "#ddd6c6", "paint-floor": "#c4bdae", "lead": "#b8b6b0", "glass": "#53646c", "metal": "#e9e6de", "metal-dark": "#5c6468", "wood": "#7a5a3c"}
MID = (-9.0, -38.6)  # The middle of the round staircase.
arc = lambda at, r, a, b, n: [(at[0] + r * math.cos(math.radians(a + (b - a) * k / n)), at[1] + r * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]


def panes(a, b, low, high, bays, bars=1, out=0.05):
    """A glass front from a to b with slim upright bars, and level ones between them."""
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    o = (d[1] * out, -d[0] * out)
    at = lambda s, z, k=1: (a[0] + d[0] * s + o[0] * k, a[1] + d[1] * s + o[1] * k, z)
    S.quad("glass", at(0, low), at(long, low), at(long, high), at(0, high))
    n = max(1, round(long / bays))
    for k in range(n + 1):
        S.beam("metal", at(long * k / n, low, 2), at(long * k / n, high, 2), 0.05)
    for k in range(bars + 1):
        z = low + (high - low) * (k + 1) / (bars + 1)
        S.beam("metal", at(0, z, 2), at(long, z, 2), 0.045)


def rail(line, z, posts=2.0):
    """The thin steel rails of a ship's deck."""
    for a, b in zip(line, line[1:]):
        n = max(1, round(math.dist(a, b) / posts))
        for h in (0.35, 0.65, 1.0):
            S.beam("metal", (*a, z + h), (*b, z + h), 0.03 if h < 1 else 0.045)
        for k in range(n):
            p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            S.beam("metal", (*p, z), (*p, z + 1.0), 0.03)


def block(u0, v0, u1, v1, high, low=-4.0):
    """White walls with a low edge around the flat roof."""
    S.block("paint", u0, v0, u1, v1, low, high - 0.35, cap="lead")
    for a in ((u0, v0, u1, v0 + 0.35), (u0, v1 - 0.35, u1, v1), (u0, v0, u0 + 0.35, v1), (u1 - 0.35, v0, u1, v1)):
        S.block("paint", *a, high - 0.4, high)


# The theater, with the higher tower over its stage and the dressing rooms behind it.
block(-51, -35, -13, -11.5, 11.4)
S.ridge((-51, -23.2), (-13, -23.2), 9.5, 11.0, 12.1, rolls=99)
block(-61, -32, -51, -17, 15.2)
block(-61, -35, -51, -32, 11.4)
block(-61, -17, -51, -11, 11.2)
block(-67, -35, -61, -11, 4.6)
for k in range(6):
    u = -48.6 + k * 5.9
    panes((u, -35), (u + 4.6, -35), 0.1, 3.0, 1.15)
    panes((u, -35), (u + 4.6, -35), 4.6, 9.2, 1.15, bars=3)
for k in range(5):
    u = -19 - k * 6.4
    panes((u, -11.5), (u - 3.4, -11.5), 6.0, 8.2, 1.1)
for k in range(3):
    panes((-54.5 - 0.1, -35), (-52.4, -35), 1.0 + k * 3.4, 2.8 + k * 3.4, 1.0, bars=0)

# The entrance hall in the middle.
block(-13, -35, 1, -12, 11.2)
panes((1, -24.9), (1, -12), 8.7, 10.4, 1.3, bars=0)
panes((-14.6 + 1.7, -35), (-13 + 0.2, -35), 0.1, 3.0, 1.2)

# The round staircase toward the sea, all glass from the ground to the roof, with a deck around it at each floor.
glass = [(MID[0] - 4, -35), *arc(MID, 4, 180, 360, 18), (MID[0] + 4, -35)]
for low, high in ((0.05, 3.15), (3.55, 7.05), (7.45, 10.7)):
    for a, b in zip(glass, glass[1:]):
        panes(a, b, low, high, 1.3 if a[0] == b[0] else 9, bars=2, out=0.02)
S.prism("paint", [(MID[0] - 4.05, -34.9), *arc(MID, 4.05, 180, 360, 18), (MID[0] + 4.05, -34.9)], 10.7, 11.2, bottom=True, cap="lead")
S.turned([(0.18, 0), (0.18, 10.7)], "metal", 10, MID)
for k in range(66):
    # The stair winds up around a steel lamp.
    a, z = math.radians(k * 16), 0.16 * (k + 1)
    p, q = (MID[0] + 1.0 * math.cos(a), MID[1] + 1.0 * math.sin(a)), (MID[0] + 2.9 * math.cos(a), MID[1] + 2.9 * math.sin(a))
    b = a + math.radians(16)
    r, s = (MID[0] + 2.9 * math.cos(b), MID[1] + 2.9 * math.sin(b)), (MID[0] + 1.0 * math.cos(b), MID[1] + 1.0 * math.sin(b))
    S.prism("paint-floor", [p, q, r, s], z - 0.14, z, bottom=True)
for z in (3.15, 7.05):
    deck = [(MID[0] - 6.7, -35), *arc(MID, 6.7, 183, 345, 18), (MID[0] + 6.6, -35)]
    S.prism("paint", deck, z, z + 0.4, bottom=True, cap="paint-floor")
    rail(deck if z > 5 else deck[:-2], z + 0.4)

# The paved terrace it stands on. The lawn toward the sea is lower, so the terrace ends in a low wall with steps in front of the staircase.
S.block("paint-floor", -52, -46.5, 51, -34, -4, 0.05)
S.block("paint", -52, -46.9, -12.5, -46.5, -4, 0.75)
S.block("paint", -5.5, -46.9, 51, -46.5, -4, 0.75)
for k in range(20):
    S.block("paint-floor", -12.5, -46.5 - 0.34 * (k + 1), -5.5, -46.5 - 0.34 * k, -4, 0.05 - 0.17 * (k + 1))

# Two long floors of windows to the east, behind their deck, with a sun terrace on the roof.
S.block("paint", 1, -36, 49, -25, -4, 7.75, cap="paint-floor")
for low, high in ((0.1, 3.1), (3.95, 7.0)):
    panes((1.2, -36), (48.8, -36), low, high, 1.36)
    panes((49, -35.7), (49, -25.4), low, high, 1.4)
    panes((48.2, -25), (4, -25), low + 0.9, high, 1.36)
S.prism("paint", [(MID[0] + 6.4, -38.4), (49.6, -38.4), (49.6, -36), (MID[0] + 6.4, -36)], 3.15, 3.55, bottom=True, cap="paint-floor")
rail([(MID[0] + 6.5, -38.3), (49.5, -38.3), (49.5, -36.1)], 3.55, 2.4)
for k in range(12):
    S.beam("metal", (1.5 + k * 4.35, -38.1, 0), (1.5 + k * 4.35, -38.1, 3.2), 0.07, 8)
rail([(1.3, -35.8), (48.8, -35.8), (48.8, -25.2), (1.3, -25.2)], 7.75, 2.4)
# Shelters on the roof terrace.
S.block("paint", 1, -31.5, 9, -27.5, 7.75, 10.2, cap="lead")
panes((1.4, -31.5), (8.6, -31.5), 8.0, 9.7, 1.2, bars=0)
S.block("paint", 9, -31.8, 46, -29.2, 10.0, 10.2, bottom=True)
for k in range(10):
    S.beam("metal", (10 + k * 3.95, -31.6, 7.75), (10 + k * 3.95, -31.6, 10.0), 0.05)

# The way in from the town: a wide canopy, and above it a second round window with its own stair.
north = [(2, -12), *[(-1.5 + 3.5 * math.cos(math.radians(a)), -12 + 4.8 * math.sin(math.radians(a))) for a in range(15, 180, 15)], (-5, -12)]
for a, b in zip(north, north[1:]):
    panes(a, b, 3.5, 10.6, 9, bars=4, out=0.02)
S.prism("paint", north, 10.6, 11.2, bottom=True, cap="lead")
S.prism("paint", north, 3.05, 3.5, bottom=True)
S.block("paint", -14, -12, 5, -7.6, 3.05, 3.4, bottom=True)
panes((0.6, -12), (-12.6, -12), 0.1, 3.0, 1.2)
for u in (-13, -8.5, 0.5, 4.3):
    S.beam("metal", (u, -8.2, 0), (u, -8.2, 3.05), 0.09, 8)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
