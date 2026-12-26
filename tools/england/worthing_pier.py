"""Worthing Pier: the deck on its iron legs, the amusement hall halfway, and the rounded Southern Pavilion at the end.
Plan and heights are measured in the national laser scan. Colors and windows are typical.

u runs across the pier, v runs along it toward the town.
"""
import math, sys
import numpy as np
from pier import Pier

SEA, TURN, DECK = -1.6, 12.0, 6.5
S = Pier(DECK, SEA)
COLORS = {"paint": "#f5efdf", "paint-blue": "#3d7fa6", "paint-green": "#3d7fa6", "paint-red": "#b8352f", "metal-legs": "#4e5a60", "lead": "#c9c8c2", "wood-deck": "#a08c72", "glass": "#3c4c55", "lamp": "#ffe6b0", "gold": "#cfa23c"}
sea_end = [(4.8, -69), (2.9, -75.3), (-0.7, -78.1), (-6.2, -79.5), (-5.5, -112.3), (-3, -117.4), (0.4, -120.7), (8, -123.4), (17.5, -122.3), (25.4, -116.3), (27.8, -109.7), (26.2, -78.7), (20, -76.8), (16.6, -73.6), (15.6, -70.8)]
east = [(14.1, 1.6), (17.6, 6), (17.2, 30.6), (13.6, 34.9), (12.3, 108.3), (19.5, 116), (23.7, 121.2), (23.6, 130.4), (29.8, 137.8), (29.8, 152.1), (41, 155), (41, 168), (25, 168)]
west = [(-1.9, 164), (-23.9, 166.6), (-42.8, 159.4), (-41.5, 148.9), (-36.7, 137.6), (-32.8, 134.3), (-16.8, 134.9), (-10.3, 129.5), (-10.6, 120.8), (-6.2, 115.3), (1, 108.2), (2.8, 34.7), (-1.3, 29.9), (-0.9, 5.3), (3.4, 1.3)]
outline = sea_end + east + west
S.prism("wood-deck", outline, DECK - 0.35, DECK, bottom=True)
S.edge(outline, 150)
S.legs(outline, np.arange(-119, 150, 8.6), 5.6)
S.lamps(west[4:] + sea_end + east[:9])
for v0, v1 in ((-66, 1), (37, 100)):
    S.shelter(8.4, v0, v1, 2.1)


def rounded(u0, u1, v0, v1, r0, r1, n=9):
    """A plan with round ends, `r0` and `r1` meters deep."""
    m, h = (u0 + u1) / 2, (u1 - u0) / 2
    low = [(m - h * math.cos(a), v0 + r0 - r0 * math.sin(a)) for a in np.linspace(0, math.pi, n)] if r0 else [(u0, v0), (u1, v0)]
    high = [(m + h * math.cos(a), v1 - r1 + r1 * math.sin(a)) for a in np.linspace(0, math.pi, n)] if r1 else [(u1, v1), (u0, v1)]
    return low + high


def band(plan, z, r=0.16, kind="paint-blue"):
    for a, b in zip(plan, [*plan[1:], plan[0]]):
        S.beam(kind, (*a, z), (*b, z), r)


S.room([(4.6, 103.4), (10.2, 103.4), (10.2, 107.6), (4.6, 107.6)], DECK, 8.9, bays=1.8, trim="paint-blue")
# The hall halfway, with a round glass front to the sea and a stepped one to the town.
hall = [(2.5, 5), (13, 5), (13, 27), (2.5, 27)]
S.room(hall, DECK, 11.0, bays=2.6)
band(hall, 11.0)
S.room(rounded(4.4, 11.2, 1.6, 5, 3.2, 0), DECK, 9.5, bays=1.6, sill=0.5, trim="paint-blue")
face = rounded(3.2, 12.4, 27, 32.6, 0, 4)
S.room(face, DECK, 12.6, bays=1.8, head=2.0, trim="paint-blue")
band(face, 12.6)
S.prism("paint-blue", [(7.4, 28.4), (8.2, 28.4), (8.2, 32.9), (7.4, 32.9)], 12, 15.2)
S.flag(7.8, 30, 15, 19)
for u in (2.9, 12.6):
    S.prism("paint", [(u - 0.9, 6), (u + 0.9, 6), (u + 0.9, 9), (u - 0.9, 9)], 11, 11.8)
# The Southern Pavilion: two floors with round ends, balconies along its sides and a sun deck to the south.
body = rounded(3, 17, -112.4, -79.6, 6.4, 6.2)
S.room(body, DECK, 9.6, bays=2.2, head=0.3)
S.room(body, 9.6, 13.0, bays=2.2, sill=1.0)
band(body, 9.75, 0.2)
band(body, 13.0, 0.2)
top = rounded(5, 16, -105.4, -87.6, 0, 2.6)
S.room(top, 13.0, 14.6, bays=2.2, sill=0.3, head=0.35, trim="paint-blue")
for u0, u1 in ((1.3, 3.1), (16.9, 20)):
    S.room([(u0, -108.6), (u1, -108.6), (u1, -88), (u0, -88)], DECK, 9.8, bays=2.4)
    edge = u0 if u0 < 3 else u1
    S.lamps([(edge, -88), (edge, -108.6)] if u0 < 3 else [(edge, -108.6), (edge, -88)], 99, 9.8)
S.room([(1.3, -108.8), (20.6, -108.8), (20.6, -104.4), (1.3, -104.4)], DECK, 13.0, bays=2.2, sill=3.6)
deck = [(10 + 9 * math.cos(a), -108.4 + 7.4 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 15)]
S.prism("paint", deck, 9.7, 10.0, bottom=True)
S.lamps(deck, 99, 10.0, "paint-blue")
for u, v in deck[1:-1:2]:
    S.beam("paint", (u * 0.98 + 0.2, v + 0.3, DECK), (u * 0.98 + 0.2, v + 0.3, 9.8), 0.12, 6)
S.flag(10.5, -96, 14.5, 21, "paint-blue")
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
