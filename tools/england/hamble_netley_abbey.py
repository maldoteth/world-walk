"""The ruins of Netley Abbey, a house of white monks founded in 1239: the church with its great east window, the south transept, the cloister and the ranges around it.
Where the walls stand and how high they still are is measured in the national laser scan. The windows follow openly licensed photos.

x runs along the church, toward its east window, and y across it. Heights are above the floor of the nave, and the ground falls away to the south.
"""
import math, sys
import numpy as np
from gothic import Stone
from ruins import Ruins

TURN = 9.3
S = Stone()
COLORS = {"stone": "#a39c89", "ashlar": "#bfb49b", "glass": "#2a2f33", "slab": "#8f8b80"}
broken = Ruins(S, 1239, 0, -4.0)
point, flat = "point", "flat"


def ruin(a, b, tops, thick=1.3, windows=(), worn=0.3, step=0.45):
    broken.wall(a, b, tops, thick, windows, worn=worn, step=step)


lancet = lambda x, sill, w=0.75, t=2.6: (x, sill, w, t, 1, 1, point)
three = lambda x, sill, t=2.7: [lancet(x + d, sill, 0.66, t + (0.5 if not d else 0)) for d in (-1.05, 0, 1.05)]
door = lambda x, sill=0.0, w=1.5, t=2.9: (x, sill, w, t, 1, 1, point)
slit = lambda x, sill, w=0.45, t=1.2: (x, sill, w, t, 1, 1, flat)
square = lambda x, sill, w=1.5, t=2.1: (x, sill, w, t, 2, 2, flat)

# The west front: a tall middle with its great window, whose stone bars are gone, between the lower ends of the aisles.
ruin((-37.4, -7.5), (-37.4, -3.2), [8.6, 8.7, 9.6, 10.1], 1.7, [lancet(2.2, 2.6, 1.1, 3.6)])
ruin((-37.4, -3.2), (-37.4, 7.9), [13.4, 15.0, 14.9, 14.8, 15.1, 15.1, 15.0, 14.7, 14.8, 13.2], 1.9, [(5.6, 3.8, 5.4, 6.3, 1, 1, point), door(5.6, 0, 1.9, 3.1)], worn=0.5)
ruin((-37.4, 7.9), (-37.4, 12.4), [9.4, 8.2, 8.4, 5.6], 1.7, [lancet(2.3, 2.6, 1.1, 3.4)])
for y in (-3.1, 7.8):
    S.buttress((-38.3, y), (-1, 0), [(1.5, 9.0), (0.9, 13.2)], 1.5, kind="stone")
# The north aisle: a tall end by the west front, then little more than its foot.
ruin((-37.4, 11.6), (-31, 11.6), [8.4, 8.3, 7.5, 7.4, 6.8, 5.0], 1.4, three(3.0, 3.6, 2.2), worn=0.5)
ruin((-31, 11.5), (-4.6, 11.3), [3.0, 2.5, 2.4, 2.1, 2.1, 4.6, 1.9, 4.2, 4.8, 2.5, 2.4, 1.8, 1.7, 1.9, 2.2, 1.8, 2.1, 2.6, 3.4], 1.3, worn=0.4)
ruin((-4.6, 11.5), (-1.0, 11.5), [8.3, 7.8, 6.0], 1.4, [lancet(1.7, 3.4, 0.9, 2.4)], worn=0.6)
# The south aisle, whole to its top. Its windows sit high, because the cloister's roof once leaned on the wall below them.
ruin((-37.4, -7.0), (-1.4, -6.7), [8.8, 8.8, 8.7, 8.7, 8.6, 8.8, 8.9, 8.8, 8.8, 8.8, 8.9, 8.8, 8.9], 1.5, [w for x in np.arange(3.2, 34, 4.45) for w in three(x, 4.7, 1.9)] + [door(1.9, 0, 1.3, 2.6), door(34.4, 0, 1.4, 2.8)], worn=0.12)
for x in np.arange(-37.0, -2, 4.45):
    S.block("ashlar", x + 0.65, -6.25, x + 1.15, -5.9, 0, 6.4, cap="ashlar")
# The choir, and the great east window: two lights under a round one.
ruin((12.5, 11.4), (28.4, 11.4), [6.4, 8.0, 5.9, 6.8, 8.1, 8.0, 8.2, 8.0, 8.3, 8.4, 8.5, 9.0], 1.4, [w for x in (3.0, 7.2, 11.6) for w in (lancet(x - 0.7, 2.6, 0.9, 3.0), lancet(x + 0.7, 2.6, 0.9, 3.0))])
ruin((14.2, -6.8), (28.4, -6.8), [4.4, 4.8, 8.0, 8.2, 8.2, 8.3, 8.2, 8.2, 8.4, 8.4, 8.7], 1.4, [w for x in (5.0, 9.4) for w in (lancet(x - 0.7, 2.6, 0.9, 3.0), lancet(x + 0.7, 2.6, 0.9, 3.0))])
ruin((28.2, -7.6), (28.2, -3.0), [8.1, 8.4, 9.6, 10.2], 1.7, [lancet(2.6, 2.4, 0.9, 3.4), lancet(3.8, 2.4, 0.6, 3.0)])
ruin((28.2, -3.0), (28.2, 7.8), [13.0, 14.2, 14.6, 14.9, 15.1, 14.5, 15.4, 15.1, 14.3, 13.4], 1.9, [(5.4, 2.7, 6.0, 7.35, 1, 1, point)], worn=0.5)
ruin((28.2, 7.8), (28.2, 12.4), [9.8, 9.4, 8.6, 8.1], 1.7, [lancet(2.0, 2.4, 0.9, 3.4)])
for y in (-2.8, 7.6):
    S.buttress((29.1, y), (1, 0), [(1.6, 8.6), (0.9, 13.4)], 1.5, kind="stone")
for y in (-7.2, 12.0):
    S.buttress((29.0, y), (1, 0), [(1.2, 7.4)], 1.4, kind="stone")
MID, X = 2.4, 28.2
bar = lambda p, q, r=0.13: S.beam("ashlar", (X, *p), (X, *q), r, r)
bar((MID, 2.7), (MID, 8.4), 0.17)
for s in (-1, 1):
    # Each light has a pointed head that springs from the middle post.
    arc = [(MID + s * (0.1 + 1.4 * (1 - math.cos(t))), 8.0 + 2.4 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)]
    out = [(MID + s * (2.95 - 1.45 * (1 - math.cos(t))), 8.0 + 2.4 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)]
    for line in (arc, out):
        for p, q in zip(line, line[1:]):
            bar(p, q)
rim = lambda k, r=1.05: (MID + r * math.sin(k * math.pi / 10), 11.35 + r * math.cos(k * math.pi / 10))
for k in range(20):
    bar(rim(k), rim(k + 1))
# The crossing: only the feet of the piers, and stones that fell with the vault.
for x, y, h in ((-1.6, 7.6, 0.7), (8.6, 7.6, 1.0), (8.6, -2.6, 1.0), (-1.6, -2.6, 0.8)):
    S.turned([(1.5, -1), (1.5, h * 0.6), (1.25, h), (0, h)], "ashlar", 12, at=(x, y))
for x, y, w, h, t in ((1.6, 2.2, 1.9, 0.9, 0.4), (4.2, 0.4, 1.4, 0.8, 1.0), (3.4, 3.4, 1.1, 0.6, 0.1), (-9, 1.2, 1.2, 0.5, 0.7)):
    c, s = math.cos(t), math.sin(t)
    S.prism("ashlar", [(x + (p * c - q * s) * w / 2, y + (p * s + q * c) * w * 0.35) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -0.3, h, cap="ashlar")

# The south transept, the tallest part that still stands: arches to its chapels, a passage, and windows in threes.
ruin((8.8, -16.4), (8.8, -5.4), [14.1, 14.0, 14.1, 14.0, 13.7, 14.1, 14.1, 14.0, 13.6], 1.7, [(3.0, 0, 3.0, 6.2, 1, 1, point), (7.6, 0, 3.0, 6.2, 1, 1, point), *three(3.0, 9.9), *three(7.6, 9.9)], worn=0.35)
ruin((-1.8, -16.2), (9.4, -16.2), [14.3, 15.6, 16.2, 17.0, 17.3, 16.6, 16.0, 15.0, 14.0], 1.7, [(5.4, 11.4, 1.9, 3.9, 1, 1, point), door(7.6, 0, 1.2, 2.4), door(2.2, 3.9, 1.1, 2.2)], worn=0.35)
ruin((-1.4, -16.2), (-1.4, -4.4), [15.0, 14.1, 14.0, 14.0, 14.1, 14.1, 14.1, 14.0, 13.0], 1.7, [lancet(3.6, 7.6, 1.0, 4.4), lancet(7.4, 7.6, 1.0, 4.4), door(2.2, 0, 1.3, 2.6)], worn=0.35)
S.buttress((-1.4, -4.2), (0, 1), [(0.8, 12.0)], 1.7, kind="stone")
S.buttress((8.8, -5.2), (0, 1), [(0.8, 12.0)], 1.7, kind="stone")
# Its two chapels keep their vault and the room above it, and the book room beside it keeps its own.
S.block("stone", 9.6, -22.0, 13.0, -5.8, 7.0, 8.0, cap="slab")
S.block("stone", 9.7, -11.2, 13.0, -10.6, -2, 7.1)
S.block("stone", 9.7, -16.6, 13.0, -16.0, -2, 7.1)
ruin((13.4, -22.2), (13.4, -5.4), [8.1, 8.2, 8.3, 8.4, 8.4, 8.3, 8.3], 1.1, [lancet(x + d, 2.2, 0.8, 2.8) for x in (3.0, 8.4, 13.8) for d in (-0.7, 0.7)], worn=0.12)
ruin((9.4, -5.6), (13.6, -5.6), [8.4, 8.3, 8.0], 1.1, [lancet(2.1, 2.4, 0.9, 3.0)], worn=0.12)
ruin((13.6, -22.0), (6.8, -22.0), [8.1, 8.1, 8.0, 8.2, 6.4], 1.1, [door(3.4, -0.9, 1.2, 2.3), slit(3.4, 5.0)], worn=0.15)
S.block("stone", -1.0, -21.8, 9.2, -16.8, 3.0, 3.9, cap="slab")
ruin((6.8, -22.0), (-1.0, -22.0), [5.9, 4.1, 3.9, 3.9, 3.9], 1.0, [door(4.0, -1.0, 1.4, 2.6)], worn=0.12)

# The cloister: the west wall, and the long wall of the east range with the doors of the chapter house.
ruin((-37.2, -8.0), (-37.2, -53.0), [6.4, 4.2, 3.0, 5.0, 4.9, 4.9, 4.2, 4.7, 4.1, 4.7, 4.7, 4.7, 4.8, 1.9, 2.9, 3.2, 5.7, 5.8, 5.0, 4.0, 4.2, 4.0, 2.9, 3.2, 3.7, 5.3, 5.5, 3.1, 3.9, 3.7, 3.4, 4.1, 4.5], 1.0, [door(18.6, -0.6, 1.3, 2.2), door(33.0, -0.8, 1.3, 2.2)])
ruin((-1.6, -17.0), (-1.6, -43.6), [6.2, 4.9, 5.7, 7.9, 6.5, 5.6, 5.0, 5.8, 7.7, 7.7, 5.0, 5.2, 7.2, 7.6, 7.6, 5.2, 4.6, 7.6, 7.6], 1.2, [door(2.6, -0.5, 1.3, 2.4), door(7.4, -0.6, 1.5, 2.8), (9.9, -0.6, 2.1, 3.3, 1, 1, point), door(12.4, -0.6, 1.5, 2.8), door(17.6, -0.6, 1.4, 2.5), door(23.4, -0.6, 1.4, 2.5), slit(6.0, 4.4, 0.8, 1.5), slit(12.6, 4.4, 0.8, 1.5), slit(18.6, 4.4, 0.8, 1.5), slit(24.0, 4.4, 0.8, 1.5)])
ruin((-1.6, -43.6), (-1.6, -70.0), [7.6, 7.7, 7.7, 7.7, 5.0, 6.8, 7.7, 7.8, 7.9, 7.9, 5.4, 5.2, 7.6, 7.5, 7.6, 5.0, 5.8, 7.9, 7.3, 7.9], 1.2, [w for x in np.arange(2.6, 25, 3.8) for w in (lancet(x, -0.4, 0.8, 1.9), slit(x + 1.2, 4.3, 0.8, 1.5))])
ruin((10.0, -22.0), (9.9, -34.0), [7.4, 5.4, 6.7, 6.2, 6.0, 5.4, 5.4, 4.1, 3.6], 1.1, [(3.0, -0.2, 1.8, 3.6, 2, 1, point), (6.2, -0.2, 1.8, 3.6, 2, 1, point), (9.2, -0.2, 1.4, 2.6, 2, 1, point)])
ruin((9.9, -32.8), (1.6, -32.8), [5.1, 3.8, 3.8, 3.5, 3.4, 3.3], 1.0, [door(5.4, -1.1, 1.3, 2.3)])
S.block("stone", 4.4, -38.4, 6.4, -33.2, 2.7, 3.6, cap="slab")
S.block("stone", 4.4, -38.4, 4.9, -33.2, -3, 2.8)
ruin((7.4, -38.0), (-1.0, -38.0), [3.8, 3.4, 2.9, 3.0, 3.3, 1.6], 1.0, [door(4.4, -1.1, 1.3, 2.2)])
ruin((7.0, -39.2), (7.0, -32.8), [3.9, 3.8, 3.7, 3.7, 3.8], 1.0, [door(3.2, -1.1, 1.3, 2.3)])
ruin((7.2, -39.0), (7.3, -60.0), [4.6, 7.9, 5.2, 3.8, 1.2, 3.8, 3.4, 6.8, 5.2, 4.4, 5.5, 5.0, 4.8, 3.4, 7.0, 7.7], 1.1, [lancet(x, -0.2, 0.8, 1.9) for x in (2.0, 9.8, 13.8, 17.0)])
# The dining room and kitchen, across the south side of the cloister.
ruin((-37.0, -43.6), (-1.6, -43.6), [5.6, 7.3, 7.8, 7.7, 7.7, 5.2, 5.0, 6.3, 7.9, 7.1, 7.9, 6.3, 5.0, 5.2, 7.6, 7.8, 7.0, 7.3, 7.4, 4.8, 6.4, 7.6, 7.8, 7.8, 6.9, 7.6], 1.2, [door(17.8, -0.6, 1.7, 3.0), door(29.5, -0.6, 1.3, 2.4), *[square(x, 2.6, 1.5, 2.0) for x in (4.4, 12.2, 21.6, 25.6, 32.6)], door(8.6, -0.6, 1.3, 2.4)])
ruin((-37.0, -50.8), (-22.4, -50.8), [4.5, 2.4, 3.9, 3.4, 3.6, 4.3, 4.3, 4.0, 3.0, 4.0, 4.6], 1.0, [slit(4.2, 0.6, 0.7, 1.3), slit(9.0, 0.6, 0.7, 1.3)])
ruin((-22.4, -50.8), (-1.6, -50.5), [4.2, 3.5, 3.7, 3.2, 2.1, 2.3, 2.6, 2.8, 0.9, 0.5, 1.8, 1.4, 3.1, 3.2, 5.0], 1.0)
ruin((-22.4, -43.6), (-22.4, -51.0), [6.9, 4.3, 4.9, 4.5, 4.5, 4.6], 0.9, [door(3.6, -0.8, 1.2, 2.2)])
# The low rooms west of the cloister.
ruin((-43.0, -31.6), (-37.2, -31.6), [2.5, 2.3, 2.6, 4.0, 5.0], 0.9)
ruin((-43.0, -36.6), (-37.2, -36.6), [2.6, 2.3, 2.4, 2.8, 4.0], 0.9)
ruin((-43.0, -31.2), (-43.4, -49.0), [1.6, 2.4, 2.1, 1.7, 4.3, 5.3, 5.2, 4.7, 5.1, 4.3, 3.2, 1.0, 0.6], 0.9)

# The monks' last building to the south, over the stream, with its vault still on.
S.prism("stone", [(3.2, -68.6), (20.0, -66.0), (19.6, -58.6), (3.2, -61.0)], 2.6, 3.5, cap="slab")
ruin((0.0, -61.2), (20.2, -58.2), [3.6, 2.6, 3.7, 3.9, 4.9, 7.4, 7.7, 7.7, 7.5, 7.5, 6.2, 6.7, 7.1, 7.4, 7.9], 1.1, [door(3.2, -2.2, 1.3, 2.3), door(12.0, -2.2, 1.3, 2.4), lancet(9.6, 4.2, 0.8, 1.8), lancet(13.0, 4.0, 0.8, 1.6), lancet(17.2, 4.2, 0.8, 1.8)])
ruin((20.4, -57.6), (20.9, -67.4), [6.5, 9.4, 10.4, 11.2, 10.3, 7.4, 7.7], 1.2, [(4.6, 4.0, 1.9, 4.2, 2, 1, point), lancet(4.6, -1.4, 0.9, 2.2)], worn=0.2)
ruin((-1.6, -70.2), (21.5, -66.8), [7.9, 8.8, 10.9, 11.6, 10.1, 8.6, 7.7, 7.7, 4.6, 4.9, 7.3, 7.6, 6.3, 4.6, 3.8, 7.5, 7.7], 1.2, [(4.4, 4.4, 1.7, 4.2, 2, 1, point), lancet(4.4, -1.4, 0.9, 2.2), lancet(9.2, 4.3, 0.8, 1.8), lancet(15.4, 4.2, 0.8, 1.8), *[lancet(x, -2.2, 0.8, 1.9) for x in (8.4, 12.0, 15.6, 19.2)]])
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
