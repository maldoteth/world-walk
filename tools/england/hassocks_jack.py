"""Jack, the tower mill of 1866 beside Jill above Clayton: five floors of tarred brick, a white domed cap, and the frame of its fantail. Its sweeps are gone.
The tower is 44 feet to the cap, 22 feet 8 inches wide at the foot and 13 feet at the top, as its page on Wikipedia says after the mills' own records, and the national laser scan agrees. Cap and frame follow openly licensed photos.

The front of the cap faces the way u points. Heights are above the ground beside it.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -135
S = Stone()
COLORS = {"brick": "#4b3f39", "paint": "#efede6", "wood": "#e4e1d8", "iron": "#33373b", "glass": "#333c44", "plank": "#b9b4a8"}
LOW, HIGH, CURB = 3.45, 1.98, 13.41
wide = lambda z: LOW + (HIGH - LOW) * max(0, z) / CURB
box = S.beam
S.turned([(LOW, -2.0), (LOW, 0), (HIGH, CURB)], "brick", 32)
for z, turns in ((0.0, (0.6,)), (3.6, (0.4, 2.4, 4.6)), (6.4, (1.4, 3.6, 5.6)), (9.1, (0.4, 2.4, 4.6)), (11.4, (1.4, 3.6))):
    for t in turns:
        d, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        tall = 2.1 if not z else 1.2
        put = lambda x, up, out: (*(d * (wide(z + up) + out) + s * x), z + up)
        S.quad("paint", put(-0.5, -0.07 if z else 0, 0.05), put(0.5, -0.07 if z else 0, 0.05), put(0.5, tall + 0.07, 0.05), put(-0.5, tall + 0.07, 0.05))
        for i in range(2 if z else 0):
            for j in range(2):
                x, up = -0.41 + i * 0.43, 0.02 + j * 0.6
                S.quad("glass", put(x, up, 0.075), put(x + 0.39, up, 0.075), put(x + 0.39, up + 0.55, 0.075), put(x, up + 0.55, 0.075))
# The cap: a drum, a dome and a small ball.
S.turned([(HIGH + 0.32, CURB - 0.25), (HIGH + 0.36, CURB), (HIGH + 0.36, CURB + 0.55), (HIGH + 0.22, CURB + 1.15), (HIGH - 0.15, CURB + 1.75), (HIGH - 0.75, CURB + 2.25), (HIGH - 1.45, CURB + 2.55), (0.12, CURB + 2.68), (0.12, CURB + 2.95), (0.0, CURB + 3.0)], "paint", 32)
S.turned([(HIGH, CURB - 0.25), (HIGH + 0.32, CURB - 0.25)], "paint", 32)
# The end of the shaft, where the sweeps hung.
box("iron", (HIGH - 0.4, 0, CURB + 0.95), (HIGH + 1.0, 0, CURB + 1.05), 0.2, 0.2)
box("iron", (HIGH + 0.75, 0, CURB + 1.03), (HIGH + 1.1, 0, CURB + 1.06), 0.34, 0.34)
# The stage and frame of the fantail behind the cap.
B, Z = -(HIGH + 1.9), CURB + 0.05
S.block("plank", B, -1.1, -HIGH, 1.1, Z - 0.08, Z)
for s in (-1.1, 1.1):
    box("paint", (B, s, Z), (-HIGH + 0.4, s, Z), 0.08, 0.1)
    for u in (B, (B - HIGH) / 2):
        box("paint", (u, s, Z), (u, s, Z + 1.05), 0.05, 0.05)
    box("paint", (B, s, Z + 1.0), (-HIGH, s, Z + 1.0), 0.04, 0.04)
    box("paint", (B, s, Z + 0.5), (-HIGH, s, Z + 0.5), 0.03, 0.03)
    box("paint", (-HIGH + 0.2, s * 0.9, Z + 0.3), (B + 0.55, s * 0.35, Z + 3.7), 0.08, 0.08)
    box("paint", (B, s * 0.9, Z), (B + 0.55, s * 0.35, Z + 3.7), 0.08, 0.08)
box("paint", (B, -1.1, Z + 1.0), (B, 1.1, Z + 1.0), 0.04, 0.04)
box("paint", (B + 0.55, -0.42, Z + 3.7), (B + 0.55, 0.42, Z + 3.7), 0.09, 0.09)
box("paint", (B + 0.3, -0.75, Z + 1.9), (B + 0.3, 0.75, Z + 1.9), 0.05, 0.05)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
