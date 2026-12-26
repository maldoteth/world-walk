"""The ruins of Cowdray House in Midhurst, a Tudor palace that burned down in 1793: the gatehouse, the walls of the hall, the chapel and the great chamber, and the kitchen tower, which still has a roof.
Where the walls stand and how high they still are is measured in the national laser scan. The windows follow the usual look of the ruins.

x runs east and y runs north, from the middle of the courtyard. Heights are above the grass.
"""
import math, sys
import numpy as np
from gothic import Stone
from ruins import Ruins

S = Stone()
COLORS = {"stone": "#a3967c", "ashlar": "#b3a68b", "slate": "#767169", "wood": "#4b3a2b", "glass": "#2a2f33"}
FOOT = -1.2
# 10.4 is the ground in the scan, above the level its heights were read from.
broken = Ruins(S, 1793, 10.4, FOOT)
ruin, tower = broken.wall, broken.tower


flat = "flat"
two = lambda x, sill, w=1.7, t=2.0: (x, sill, w, t, 2, 2, flat)
great = lambda x, sill=2.6, w=3.2, t=6.2: (x, sill, w, t, 4, 3, flat)
church = lambda x, sill=3.0, w=2.2, t=6.0: (x, sill, w, t, 3, 3, "low")

# The west side of the court: the gatehouse between eight-sided turrets.
NW, SW, NE, SE = (-23.4, 7.0), (-26.3, -0.6), (-14.2, 3.6), (-16.9, -3.2)
ruin(SW, NW, [25, 26, 25.5, 26, 26.4], 1.5, [(4.06, 0.0, 3.2, 4.4, 1, 1, "low"), (4.06, 5.6, 2.8, 2.6, 4, 2, flat), (4.06, 10.4, 2.8, 2.4, 4, 2, flat)][:3], worn=0.25)
ruin(SE, NE, [24, 17, 14, 15, 21], 1.3, [(3.7, 0.0, 3.0, 2.6, 1, 1, "low")])
ruin(SW, SE, [25.4, 24.4, 22, 20, 24], 1.2, [two(3.6, 1.6), two(3.6, 6), two(6.4, 6)])
ruin(NW, NE, [22, 15, 13, 13.6, 18], 1.1)
tower(*NW, 1.9, 27.0, (2, 7, 12), 0.7)
tower(*SW, 1.9, 27.0, (2, 7, 12), 0.7)
tower(*NE, 2.1, 23.4, (2, 7))
tower(*SE, 2.4, 26.8, (2, 7, 12))
# North and south of it, along the front.
ruin((-16.8, 25.6), (-12.4, 24.6), [16.4, 15.6, 13], 1.1, [two(1.8, 1.2, 1.4, 1.8)])
ruin((-16.8, 25.4), (-17.2, 21.5), [15, 13, 12], 1.0)
ruin((-17.2, 21.5), (-21.0, 9.6), [12.6, 13, 12.2, 12, 11.8, 14, 19], 1.0)
ruin((-26.8, -1.6), (-27.6, -6.4), [22, 21, 19, 17], 1.2, [two(2.3, 1.4)])
ruin((-27.6, -6.4), (-29.0, -11.6), [13, 12.4, 12, 14], 1.0)
ruin((-29.0, -11.6), (-31.8, -18.4), [20, 22, 21.4, 18, 20], 1.2, [two(2.4, 1.4), two(5.2, 1.4), two(2.4, 6.2, 1.7, 2.2), two(5.0, 6.2, 1.7, 1.4)])
ruin((-31.8, -18.4), (-33.2, -23.0), [20.4, 22.6, 23], 1.3, [two(2.4, 1.6), two(2.4, 6.4)])
ruin((-33.2, -23.0), (-24.4, -25.0), [23.4, 24.8, 24.4, 22.4, 19], 1.3, [two(2.6, 1.6), two(6.0, 1.6), two(2.6, 7), two(6.0, 7)])
tower(-32.9, -22.6, 1.7, 24.6, (2, 7, 11))

# The east side of the court: the hall, with its row of tall windows, and the porch in front of it.
ruin((12.4, -20.6), (15.0, -10.4), [21.4, 22.2, 22.6, 22, 22], 1.3, [great(2.4), great(6.6)], worn=0.3)
ruin((15.0, -10.4), (16.9, -2.4), [22, 21.6, 22.6, 22.4, 21], 1.3, [great(2.6), great(6.3, w=2.4)], worn=0.3)
ruin((16.9, -2.4), (18.2, 0.6), [18, 14, 16, 21], 1.2)
ruin((18.2, 0.6), (20.6, 9.0), [22.6, 21, 19, 21.6, 22.4], 1.2, [two(2.4, 1.6), two(6, 1.6), two(2.4, 6.4), two(6.2, 6.4)])
ruin((18.0, -3.2), (21.8, -4.4), [17, 20.4, 19], 1.1)
PORCH = [(12.6, -14.0), (8.0, -13.4), (6.6, -20.0), (11.2, -20.8)]
for (a, b), door in zip(zip(PORCH, PORCH[1:]), (0, 1, 0)):
    ruin(a, b, [15.8, 16.2, 16], 0.9, [(math.dist(a, b) / 2, 0.0, 2.4, 3.6, 1, 1, "low")] if door else [two(2.3, 1.2, 1.5, 2)], "ashlar", worn=0.1)
S.prism("slate", PORCH, 4.6, 4.9, bottom=True)
for x, y in ((8.0, -13.4), (6.6, -20.0)):
    tower(x, y, 0.85, 17.2, (), 0.5)

# The great chamber and the parlor at the north end, around a tall chimney wall.
ruin((21.4, 14.2), (21.8, 18.4), [22, 25, 26], 1.2, [two(2.1, 1.6), two(2.1, 6.4, 1.8, 2.8)])
ruin((21.8, 18.4), (24.0, 20.6), [26, 26, 25], 1.2, [two(1.5, 6.4, 1.4, 2.8)])
ruin((24.0, 20.6), (30.4, 19.8), [25.6, 24, 23.4, 24.6], 1.2, [two(1.9, 1.6, 1.9, 2.4), two(4.6, 1.6, 1.9, 2.4), two(1.9, 6.4, 1.9, 2.8), two(4.6, 6.4, 1.9, 2.8)])
ruin((30.4, 19.8), (30.8, 12.0), [22, 18, 18, 14, 15], 1.1, [two(2.4, 1.2), two(5.0, 1.0, 1.4, 1.6)])
ruin((21.6, 13.0), (29.8, 11.0), [21, 27, 30, 29.6, 25, 19], 1.5, [(6.6, 0.0, 1.3, 2.3, 1, 1, "low"), two(1.6, 5.4, 1.3, 2)], worn=0.3)
ruin((20.8, 9.2), (21.6, 13.2), [22, 18, 20], 1.1)
ruin((30.8, 18.4), (33.6, 17.4), [18, 14, 17], 1.0)
ruin((33.4, 18.2), (38.4, 17.8), [18, 22, 21, 14], 1.1, [two(2.4, 1.4, 1.6, 2.6)])
ruin((35.4, 17.8), (36.6, 14.6), [21, 19, 14], 1.0)
ruin((29.0, 11.2), (28.4, 4.0), [21, 16, 14.6, 15], 1.0)
ruin((19.8, 4.6), (27.6, 2.6), [20, 20.4, 18.6, 16, 15], 1.1, [two(2.2, 1.6), two(5.0, 1.4, 1.6, 1.8), (2.2, 6.0, 1.6, 1.8, 2, 1, flat)])
ruin((28.0, 2.0), (33.4, 0.8), [17.6, 19.6, 20, 17], 1.1, [two(2.6, 1.4)])
ruin((33.2, 3.0), (33.4, -1.2), [13, 14.6, 12.6], 0.9)

# The chapel, with its three-sided end toward the river.
ruin((24.4, -10.8), (30.4, -12.0), [20.4, 18.4, 13.6, 14], 1.1, [church(2.2, 2.4, 1.9, 4.6)])
ruin((30.4, -12.0), (37.4, -14.0), [14, 14.6, 17.6, 20, 22.6], 1.1, [church(5.2, 2.2, 1.7, 5.0)])
ruin((37.4, -14.0), (40.0, -16.4), [23, 22, 21.6], 1.1, [church(1.8, 2.4, 1.6, 6.2)], worn=0.3)
ruin((40.0, -16.4), (40.4, -20.4), [21.6, 21, 21], 1.1, [church(2.0, 2.4, 2.1, 6.2)], worn=0.3)
ruin((40.4, -20.4), (38.2, -22.6), [21, 20.6, 21], 1.1, [church(1.6, 2.4, 1.6, 6.0)], worn=0.3)
ruin((38.2, -22.6), (30.0, -21.4), [21.4, 20, 17.4, 19.6, 19], 1.1, [church(2.2, 2.2, 1.9, 5.2), church(5.8, 2.2, 1.9, 4.8)])
ruin((30.0, -21.4), (26.0, -20.4), [15, 12, 13], 1.0)
ruin((22.8, -19.0), (24.4, -10.8), [14.6, 18.6, 17, 15.4, 19], 1.1, [(4.2, 0.0, 1.7, 2.8, 1, 1, "low")])
ruin((32.8, -6.4), (38.4, -7.4), [12, 15.6, 17.8, 18], 1.0, [two(4, 1.4, 1.4, 1.8)])
ruin((38.4, -7.4), (37.6, -13.6), [18, 17.4, 18.6, 22], 1.0, [two(3, 1.4)])

# The rooms between the hall and the kitchen.
ruin((12.6, -21.2), (24.8, -24.8), [21.4, 19, 18.4, 18, 15, 14.4], 1.1, [(3, 0.0, 1.5, 2.6, 1, 1, "low"), (6.4, 0.0, 1.5, 2.6, 1, 1, "low"), two(3.2, 4.6, 1.5, 1.8), two(6.6, 4.4, 1.5, 1.6)])
ruin((25.2, -24.0), (26.2, -28.4), [15, 17, 20.4], 1.1, [two(2.6, 1.3)])
ruin((26.2, -28.4), (24.6, -36.0), [20.4, 17, 16, 18, 22], 1.1, [two(2, 1.6, 1.5, 2.2), two(5.2, 1.4, 1.5, 2)])
ruin((8.4, -28.6), (22.4, -33.2), [15.4, 14.4, 17.6, 18, 15, 13.4, 17], 1.1, [two(3, 1.0, 1.4, 1.6), two(6.2, 1.4, 1.6, 2.2), (10.6, 0.0, 1.4, 2.0, 1, 1, "low")])
ruin((14.2, -25.0), (13.6, -29.6), [12, 14, 14], 0.9)

# The kitchen tower: six sides, still with its roof, and a turret.
K, R = np.array([20.3, -42.4]), 7.5
ring = [tuple(K + R * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])) for a in range(-14, 346, 60)]
for k in range(6):
    a, b = ring[k], ring[(k + 1) % 6]
    long = math.dist(a, b)
    S.wall(a, b, FOOT, 14.2, [dict(at=x, sill=s, wide=1.3, spring=t, arch="flat", lights=2, sash=2, bar=0.14, hood=False) for x, s, t in ((long * 0.3, 2.0, 1.8), (long * 0.7, 2.0, 1.8), (long * 0.3, 8.6, 1.9), (long * 0.7, 8.6, 1.9))] if k % 2 else [dict(at=long / 2, sill=4.2, wide=2.0, spring=5.4, arch="flat", lights=3, sash=4, bar=0.16, hood=False)], kind="stone", strings=[(1.0, 0.3, 0.2), (13.0, 0.34, 0.26)], deep=0.7)
    S.parapet(a, b, 14.2, 15.4, 0.5, notch=1.5, kind="stone")
    S.tri("slate", (*a, 13.4), (*b, 13.4), (*K, 14.6))
u, v = K + (R - 0.2) * np.array([math.cos(math.radians(46)), math.sin(math.radians(46))])
tower(u, v, 1.5, 27.0, (3, 8, 13), 0.7)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
