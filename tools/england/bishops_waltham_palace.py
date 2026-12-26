"""The ruins of Bishop's Waltham Palace, the house of the bishops of Winchester until 1644: the hall with its tall windows, the service rooms and kitchen, the west tower, and the long lodging range across the lawn.
Where the walls stand and how high they still are is measured in the national laser scan, with the trees taken off. The windows follow the usual look of the ruins.

x runs east and y runs north, from a spot on the hall's floor. Heights are above that floor.
"""
import sys
from gothic import Stone
from ruins import Ruins

S = Stone()
COLORS = {"stone": "#99927f", "ashlar": "#b7ab90", "glass": "#2a2f33"}
# The heights below were read from 36 m above the sea, and the hall's floor is 1.9 m above that.
broken = Ruins(S, 1644, 1.9, -4.0)
ruin = broken.wall
flat, low = "flat", "low"
slit = lambda x, sill, w=0.45, t=1.3: (x, sill, w, t, 1, 1, flat)
lancet = lambda x, sill, w=0.8, t=1.7: (x, sill, w, t, 1, 1, low)
door = lambda x, sill=-0.9, w=1.5, t=2.5: (x, sill, w, t, 1, 1, low)
tall = lambda x: (x, 1.4, 1.7, 5.3, 1, 1, low)

# The hall's west wall, over the moat, with its row of tall windows, and the notch where it broke.
ruin((-8.1, -20.6), (-0.4, 5.2), [10.4, 10.2, 10.5, 10.2, 10, 10.1, 10, 9.6, 9.8, 9.6], 1.5, [tall(4.6), tall(8.6), tall(12.6), tall(16.6), tall(20.6)], worn=0.25, step=0.45)
ruin((-0.4, 5.2), (1.9, 13.4), [9.6, 9.8, 9.4, 7.8, 4.4, 5.8], 1.5, [lancet(2.6, 2.2)], worn=0.4, step=0.45)
ruin((1.9, 13.4), (4.4, 22.4), [8.6, 9.4, 9, 6.4, 9.6, 9.8, 9.4, 9, 6], 1.4, [lancet(2.4, 2.4), lancet(6.2, 2.2, 0.7, 1.5)], step=0.45)
# The wall at the hall's south end, and the low line of its east wall.
ruin((-7.8, -20.0), (1.2, -22.3), [10.4, 11.2, 11, 10.6, 10.2, 10, 9.6, 7], 1.5, [(3.4, 0.2, 1.5, 2.7, 1, 1, low), lancet(6.6, 0.8), slit(3.2, 5.4)], worn=0.4, step=0.45)
ruin((1.6, -22.0), (9.2, 6.2), [3.0, 2.6, 2.4, 2.7, 2.5, 2.3, 2.6, 2.4, 2.5], 1.1, worn=0.15, step=0.45)

# The gable between the hall and the service rooms, and the walls beyond.
ruin((2.6, 16.8), (10.0, 14.9), [9.6, 10.6, 11.6, 13, 13.6, 13.2, 11.6, 9.4], 1.4, [lancet(2.2, 3.4, 0.7, 1.5), lancet(4.9, 4.6, 0.7, 1.7), slit(3.6, 7.4)], worn=0.3, step=0.3)
ruin((10.6, 14.8), (13.8, 13.9), [11.6, 10.4, 9.8, 7], 1.3, step=0.45)
ruin((10.8, 6.2), (14.1, 18.9), [3, 5.2, 5.6, 6.4, 6.8, 7, 9, 9.4, 9.2, 9, 8, 6], 1.3, [door(3.4, 0, 1.3, 2.2), lancet(8.6, 2.0)], step=0.45)
ruin((15.2, 22.0), (17.6, 31.0), [5, 8, 9, 6, 6.2, 8, 9, 9.2, 9.8, 10], 1.3, [door(3.8, 0, 1.3, 2.2), lancet(6.8, 2.2)], step=0.45)
ruin((5.6, 33.4), (17.8, 30.4), [10.2, 10.2, 10, 9.8, 10, 9.6, 10, 10.2, 10, 10, 9.6], 1.4, [lancet(3.0, 2.0), lancet(6.2, 2.0), lancet(9.4, 2.0), slit(4.6, 5.4), slit(8.0, 5.4)], step=0.45)
ruin((5.9, 28.2), (7.4, 34.0), [3, 6, 9.2, 10, 10, 10], 1.4, [lancet(3.6, 1.8)], step=0.45)

# The west tower: four thick walls, broken open to the courtyard.
ruin((-13.4, -34.4), (-5.2, -36.6), [13, 15, 14.8, 14.6, 14.4, 15, 13.6, 10], 1.9, [lancet(4.2, 0.4, 1.2, 2.2), lancet(4.4, 5.2, 1.0, 2.2), lancet(4.4, 9.4, 0.9, 1.9)], worn=0.4, step=0.45)
ruin((-15.0, -43.4), (-13.0, -34.0), [14.6, 14.4, 14.8, 14.2, 14.4, 15, 14.6, 15.2, 15], 1.9, [lancet(4.9, 1.0, 0.9, 1.9), lancet(4.9, 5.4, 1.0, 2.2), lancet(4.9, 9.4, 0.9, 1.9)], worn=0.4, step=0.45)
ruin((-15.2, -42.7), (-6.8, -44.8), [14.8, 15, 14.8, 15.6, 16.6, 16.8, 16.2, 16], 1.9, [lancet(4.0, 5.2, 1.0, 2.2), lancet(5.0, 9.6, 0.9, 1.9)], worn=0.4, step=0.45)
ruin((-7.2, -45.0), (-4.9, -36.0), [16, 16, 15.4, 15, 11, 7, 7.2, 8, 8.4, 9], 1.8, [door(4.6, -1.2, 1.4, 2.4)], worn=0.6, step=0.45)
ruin((-6.6, -44.6), (-3.2, -45.6), [15, 10.6, 6], 1.4, step=0.45)

# The lodging range across the lawn: two long walls between two gables, with a gap in the middle of the west one.
ruin((73.4, 27.7), (81.4, 24.0), [7.6, 8.6, 10, 11.4, 12.4, 12.2, 10.6, 9.2, 8, 7.4], 1.1, [door(2.4), slit(4.4, 5.4), lancet(5.6, 1.4, 0.7, 1.4)], worn=0.2, step=0.3)
ruin((81.2, 24.6), (68.8, -6.6), [7.4, 7.4, 7.2, 7.4, 7.3, 7.4, 7.2, 6.4, 7.3, 7, 6, 7.2, 7.3, 7, 7.4, 7.3, 7.2], 1.0, [lancet(x, 0.6, 0.8, 1.5) for x in (4, 9, 14.5, 19, 24, 29.5)] + [slit(x, 3.4) for x in (6.4, 11.6, 17, 21.4, 26.6)], worn=0.25, step=0.45)
ruin((74.0, 27.6), (66.6, 12.4), [7.2, 7.3, 7, 7.3, 7.4, 7.3, 7, 7.2, 7.3, 7.2, 6.6], 1.0, [door(5.6), slit(2.6, 0.6), slit(9.4, 0.8), slit(12.6, 0.8), slit(8.0, 3.5), slit(12.0, 3.5)], worn=0.2, step=0.45)
ruin((65.3, 9.6), (59.5, -2.9), [5.6, 6.8, 7.2, 7.3, 7.2, 7, 7.3, 7.3, 7.2], 1.0, [door(2.2), slit(5.4, 0.8), slit(8.8, 0.8), slit(6.8, 3.5), slit(10.8, 3.5)], worn=0.2, step=0.45)
ruin((59.2, -2.7), (69.2, -6.8), [6.8, 7.8, 9.2, 10.4, 11.2, 11, 9.8, 8.6, 7.6, 7], 1.1, [door(5.0, -0.9, 1.3, 2.3), slit(5.2, 4.2), slit(3.0, 3.4)], worn=0.2, step=0.3)
# The wall across the inner court.
ruin((59.0, -2.6), (35.0, 1.4), [3.4, 2.9, 2.7, 3, 2.8, 2.6, 2.9, 2.7], 0.7, worn=0.12, step=0.7)
ruin((32.6, 1.8), (12.0, 5.4), [2.6, 2.8, 2.6, 2.9, 3, 3.2], 0.7, worn=0.12, step=0.7)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
