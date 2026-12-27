"""Hastings Pier: the wide new deck on its old iron legs, the timber visitor center with steps up to its roof, and the huts.
Plan and heights are measured in the national laser scan. Colors and windows are typical.

u runs across the pier, v runs along it toward the town.
"""
import math, os, sys
import numpy as np
from pier import Pier

SEA, TURN, DECK = -1.6, 11.0, 8.5
# With SIMPLE the parts from after the fire are plain blocks, because their designers' rights still run.
SIMPLE = os.environ.get("SIMPLE")
S = Pier(DECK, SEA)
COLORS = {"paint": "#f2efe7", "paint-blue": "#4a83a8", "paint-green": "#5b666b", "paint-red": "#b5453a", "paint-yellow": "#e3b94a", "metal-legs": "#4e5a60", "lead": "#b9bcba", "wood-deck": "#b19c7f", "wood": "#7d6247", "glass": "#3c4c55", "lamp": "#ffe6b0", "gold": "#cfa23c"}
outline = [(-26.5, 110.1), (-22.6, 53.8), (-9.2, 54.8), (-6.3, -0.8), (0.9, -8.3), (4.7, -62.5), (-0.2, -79.4), (3.7, -140.8), (13.2, -147.2), (30, -146.9), (36, -145), (41.6, -140), (38.5, -77.3), (31.7, -62.2), (27.8, -6.4), (33.3, 1.2), (29.9, 56.8), (43.8, 57.7), (40.6, 114.4), (50, 124), (-36, 120)]
S.prism("wood-deck", outline, DECK - 0.35, DECK, bottom=True)
S.edge(outline, 112)
S.legs(outline, np.arange(-144, 112, 9.2), 7.4)
S.lamps(outline[:19], 12)

# The visitor center, clad in the boards that were saved from the fire, with a terrace on top.
house = [(10, -35), (21, -35), (19, 0), (6.8, 0)]
if SIMPLE:
    S.prism("wood", house, DECK, 12.4)
else:
    S.room(house, DECK, 12.4, bays=3.0, sill=0.5, kind="wood", trim="wood", roof="wood-deck")
    S.room([(9.4, -21), (20.2, -21), (19.8, -14.5), (8.7, -14.5)], 12.4, 15.4, bays=2.6, sill=0.4, kind="wood", trim="wood")
    for k in range(12):
        z = 12.4 - (k + 1) * (12.4 - DECK) / 13
        S.block("wood-deck", 6.6, 0.02 + k * 0.5, 19.2, 0.02 + (k + 1) * 0.5, DECK, z)
    for line in ([(19, 0), (19.7, -14)], [(20.3, -21.5), (21, -35), (10, -35), (9.2, -21.5)], [(8.6, -14), (6.8, 0)]):
        S.lamps(line, 99, 12.4)

# Huts along both sides, in their bright colors.
bright = ["paint-red", "paint-yellow", "paint-blue"]
for u, spots in ((-5.6, (14.6, 20, 25.4, 30.8, 36.2, 41.6)), (27.4, (12.4, 17.6, 22.8, 28, 33.2))):
    for k, v in enumerate(spots):
        c = bright[k % 3]
        S.room([(u - 1.7, v - 1.8), (u + 1.7, v - 1.8), (u + 1.7, v + 1.8), (u - 1.7, v + 1.8)], DECK, 10.5, bays=3.0, kind=c, roof=c, cap=0)
        S.ridge((u - 1.9, v), (u + 1.9, v), 2.0, 10.45, 11.3, kind="lead", rolls=99)
        for s in (1, -1):
            f = [(u + s * 1.7, v - s * 1.8, 10.5), (u + s * 1.7, v + s * 1.8, 10.5), (u + s * 1.7, v, 11.25)]
            S.tri(c, *f)
for (u0, u1, v0, v1, high), c in zip(((-21, -15.4, 100, 106, 11.4), (-20, -12.6, 67, 73, 11.2), (34.4, 38.8, 87, 98, 11.2), (35.2, 40.6, 61, 72, 11.1)), ("paint", "paint", "paint-blue", "paint-red")):
    S.room([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], DECK, high, bays=2.0, kind=c, trim="paint")
# The long curved canopy near the entrance.
if SIMPLE:
    S.prism("paint", [(-14.4, 85), (-7, 65.5), (-3.6, 66.6), (-9.4, 86), (-6.6, 108.4), (-11.4, 109.4)], DECK, DECK + 4.2)
else:
    line = [(-9, 109), (-11, 101), (-12, 93), (-12, 85), (-10.6, 77), (-8.4, 71), (-5.4, 65.5)]
    arc = [(2.7 * math.cos(a), DECK + 5.1 * math.sin(a) ** 0.8) for a in np.linspace(0, math.pi, 11)]
    rings = []
    for k, p in enumerate(line):
        a, b = np.array(line[max(k - 1, 0)]), np.array(line[min(k + 1, len(line) - 1)])
        side = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
        rings.append([(p[0] + side[0] * w, p[1] + side[1] * w, z) for w, z in arc])
    for m, n in zip(rings, rings[1:]):
        for i in range(len(arc) - 1):
            S.quad("paint", m[i], n[i], n[i + 1], m[i + 1])
            S.quad("paint", m[i + 1], n[i + 1], n[i], m[i])
    for m in rings:
        for p, q in zip(m, m[1:]):
            S.beam("paint-green", p, q, 0.09, 4)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
