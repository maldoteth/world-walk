"""Hastings Castle, the ruins on the cliff that William of Normandy's first castle in England grew into: the curtain walls, the west tower, and the tall broken wall of its church with the chancel arch.
Where the walls stand and how high they still are is measured in the national laser scan. The arch, the openings and the colors follow openly licensed photos on Wikimedia Commons.

x runs east and y north. Heights are above the map's ground in the middle of the castle green. The ground falls to the west and rises to the north, so each wall has its own foot.
"""
import math, sys
import numpy as np
from gothic import Stone
from homes import kit
from ruins import Ruins

S = Stone()
COLORS = {"stone": "#8d8069", "ashlar": "#b9a37b", "glass": "#3a4147", "paint": "#e9e6dc", "wood": "#4d463d", "lead": "#d5d2c8", "timber": "#e9e6dc"}
broken = Ruins(S, 1070, 0, -8.0)


def ruin(line, tops, foot, thick=1.5, windows=(), worn=0.22, step=0.55):
    """A wall along two corners or more, with its heights spread evenly over the whole of it."""
    broken.foot = foot
    at = [0]
    for a, b in zip(line, line[1:]):
        at.append(at[-1] + math.dist(a, b))
    read = lambda d: float(np.interp(d, np.linspace(0, at[-1], len(tops)), tops))
    for (a, b), (d0, d1) in zip(zip(line, line[1:]), zip(at, at[1:])):
        k = max(2, round((d1 - d0) / 1.0))
        broken.wall(a, b, [read(d0 + (d1 - d0) * i / k) for i in range(k + 1)], thick, windows, worn=worn, step=step)


# The west curtain, on the edge over the town.
ruin([(-70, -11.9), (-69.4, -5.6), (-65.6, 2.5), (-58.8, 8.8), (-48.8, 14.4), (-46.8, 15.4)], [-0.5, 0.7, 1.1, 2.2, 2.8, 2.1, 1.5, 1.2, 1.0, 1.1, 0.5, 1.0, 1.3, 1.6, 1.9, 2.1, 2.2, 2.4, 3.1, 3.2], -9, 1.7)
ruin([(-41.6, 17.2), (-36.3, 18.5), (-31.3, 24.4), (-21.9, 32.6)], [3.5, 3.6, 3.2, 2.6, 2.1, 2.2, 0.4, 0.5, 1.0, 1.8, 1.9, 2.5, 2.9, 3.6, 3.9, 4.2, 4.9, 5.2], -5, 1.5)
# The west tower: a tall face toward the green with one small window, and lower sides.
ruin([(-44.9, 10.6), (-41.6, 12.7)], [6.7, 7.2, 7.1, 6.6, 5.2], -6, 2.0, [(1.9, 4.5, 0.7, 1.3, 1, 1, "round")], 0.3, 0.45)
ruin([(-44.4, 11.0), (-47.2, 15.6)], [6.9, 5.4, 4.6, 5.9, 5.6, 5.3], -6, 1.7)
ruin([(-47.4, 15.3), (-41.0, 17.5)], [5.4, 5.2, 4.3, 3.3, 3.3, 3.6, 3.4], -6, 1.7)
ruin([(-41.9, 12.6), (-41.2, 17.0)], [4.6, 2.2, 0.9, 1.0, 2.6, 3.4], -6, 1.3)

# The church. One wall still stands to its full height at the tower, and slopes down over the wide pointed arch of the chancel.
ruin([(-21.4, 33.9), (-14.6, 24.4)], [11.3, 11.9, 11.0, 9.5, 8.8, 8.1, 7.7, 7.2, 6.9, 5.6, 3.9, 3.0], -3, 1.6, [(6.1, 0.4, 3.1, 4.9, 1, 1, "point")], 0.3, 0.42)
ruin([(-22.2, 33.7), (-15.0, 35.1)], [10.4, 11.2, 11.4, 9.4, 8.6, 8.6, 8.4, 5.6], -3, 1.7, [(5.0, 1.3, 1.5, 3.4, 1, 1, "round")], 0.35, 0.42)
ruin([(-22.4, 34.2), (-21.6, 31.8)], [6.8, 10.6, 10.2, 5.8], -3, 1.3)
ruin([(-20.5, 41.0), (-16.6, 36.0)], [2.3, 2.6, 3.2, 3.6, 3.9, 5.0], -3, 1.1)
ruin([(-19.6, 38.4), (-9.0, 38.3)], [2.4, 3.4, 3.7, 4.6, 4.9, 5.3, 5.2, 4.6, 5.4, 5.6, 5.4, 4.8], -3, 1.1, [(6.2, 1.8, 1.1, 2.0, 1, 1, "round")])
ruin([(-8.8, 38.0), (-11.9, 47.5)], [4.6, 5.0, 5.9, 6.0, 5.3, 5.1, 4.8, 3.6, 3.5, 4.4, 4.2], -1, 1.2)
# The foot of the chancel's walls.
ruin([(-11.8, 31.9), (-7.8, 25.0), (-12.5, 22.4), (-14.4, 24.2)], [3.6, 3.9, 3.9, 3.9, 3.9, 3.9, 3.6, 3.6, 3.4, 3.3, 3.2, 3.2, 3.1, 2.9], -2, 1.3, worn=0.18)
ruin([(-14.8, 35.0), (-11.8, 31.9)], [5.2, 4.0, 3.5], -2, 1.2)
ruin([(-31, 21.5), (-18.5, 20.5)], [0.2, 0.3, 0.2, 0.5, 0.9, 1.2], -4, 0.8, worn=0.08)

# The north curtain, on the edge of the ditch, with the stump of a round tower, and the long east curtain with the gate at its end.
ruin([(-5.0, 51.3), (-3.1, 44.4), (5.0, 47.5), (16.3, 51.3), (23.8, 45.6)], [5.2, 5.6, 6.4, 7.8, 10.4, 11.4, 11.4, 11.3, 11.0, 10.7, 10.6, 11.3, 12.0, 12.4, 12.8, 12.9, 12.6, 12.0, 11.0, 10.9, 10.7, 10.6, 10.9, 11.2, 11.6, 12.9, 13.4, 13.6, 12.6], 1, 1.5, worn=0.3)
ruin([(33.8, 33.1), (39.4, 26.3), (45.6, 15.6), (46.9, 10.6), (49.4, 0), (49.8, -5)], [8.8, 8.9, 8.6, 8.4, 8.7, 8.8, 9.2, 9.6, 9.8, 9.3, 8.6, 8.2, 8.1, 7.8, 8.1, 8.0, 7.3, 6.8, 7.7, 7.6, 7.5, 7.4, 7.3, 7.1, 6.2, 6.2, 5.6, 4.9, 3.6], -1, 1.6)
ruin([(53.0, 22.0), (54.0, 8.0)], [5.2, 6.0, 6.2, 6.4, 6.6, 6.6, 6.6, 6.0, 6.8, 6.7, 6.1, 5.9, 6.4, 6.3], 1, 1.2)
ruin([(12.0, 25.4), (26.5, 17.5)], [4.9, 4.7, 5.2, 5.4, 5.0, 4.7, 5.3, 5.2, 4.9, 5.1, 5.2, 5.6, 5.6], 1, 0.9, worn=0.12)

# The white hut on the green, where visitors watch the castle's story.
sash, casement, front, house, dormer, stack = kit(S, -1.5)
house([(17.6, 3.3), (27.9, -4.0), (31.7, 0.1), (21.4, 7.2)], 4.3, 6.6, "paint", roof="lead", edge=None)
S.quad("wood", (20.2, 1.35, -1), (21.3, 0.57, -1), (21.3, 0.57, 3.5), (20.2, 1.35, 3.5))

print(S.write(sys.argv[1], 0.0, COLORS), "triangles")
