"""Odiham Castle, or King John's Castle: what is left of an eight-sided flint keep from 1214, beside the Basingstoke Canal at North Warnborough.
The plan, the thickness and every height come from the national laser scan. The holes where the windows and the beams were follow openly licensed photos on Wikimedia Commons.

u runs east and v north, in meters from 51.2612700, -0.9615986. Heights in the lists are above the sea.
"""
import math, sys
from gothic import Stone
from ruins import Ruins

GROUND, MIDDLE, OUT = 77.5, (0.0, 17.8), 7.4
S = Stone()
COLORS = {"stone": "#8f897c", "ashlar": "#a59c88"}
R = Ruins(S, 1214, GROUND, -0.6)
corner = lambda k: tuple(MIDDLE[i] + OUT / math.cos(math.pi / 8) * f(math.radians(45 * k - 22.5)) for i, f in enumerate((math.cos, math.sin)))
# Each side, against the clock from the east: its heights, and the holes in it as (along, sill, width, height).
SIDES = [
    ([89.6, 88.6, 87.6, 88.6, 90.0, 89.8, 89.6], [(1.5, 1.0, 1.1, 1.9), (4.4, 5.2, 1.3, 2.2)]),
    ([89.4, 88.4, 84.6, 80.8, 80.2, 80.0], []),
    ([81.5, 87.4, 89.2, 88.0, 88.4, 89.8, 86.0], [(2.4, 4.8, 1.2, 2.3), (4.6, 0.6, 1.2, 2.2)]),
    ([83.4, 80.2, 79.8, 80.2], []),
    ([80.4, 79.2, 79.0, 79.6, 81.0], []),
    ([82.4, 85.6, 87.2, 88.6, 88.8], [(4.0, 4.6, 1.2, 2.2)]),
    ([89.2, 90.1, 90.0, 89.9, 90.2, 90.3, 89.2], [(1.9, 5.0, 1.2, 2.4), (3.3, 0.7, 1.3, 2.0), (4.8, 5.2, 1.1, 2.1)]),
    ([89.2, 87.6, 87.8, 89.0, 90.2], [(3.0, 1.0, 1.3, 2.4), (3.4, 5.6, 1.1, 1.9)]),
]
for k, (tops, holes) in enumerate(SIDES):
    R.wall(corner(k), corner(k + 1), tops, 2.5, [(x, z, w, t, 1, 1, "low") for x, z, w, t in holes], worn=0.4, step=0.75)
    # The corner between this side and the last, as high as the lower of the two.
    top = min(tops[0], SIDES[k - 1][0][-1]) - 0.5
    x, y = corner(k)
    S.prism("stone", [(x + 1.33 * math.cos(math.radians(a)), y + 1.33 * math.sin(math.radians(a))) for a in range(0, 360, 45)], -0.6, top - GROUND)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
