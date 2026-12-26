"""Medmerry Mill in Selsey, a brick tower mill of about 1820 beside the beach, with a green copper dome and four white sails without their shutters.
Its width, its height and the way the sails face are measured in the national laser scan. The rest follows openly licensed photos.

The sails face the way u points. Heights are above the ground beside it.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = 14
S = Stone()
COLORS = {"brick": "#8b5040", "copper": "#6f9484", "paint": "#efeee9", "iron": "#33373b", "glass": "#3b454d", "wood": "#3a332c"}
LOW, HIGH, CURB = 4.0, 2.3, 10.5
wide = lambda z: LOW + (HIGH - LOW) * max(0, z) / CURB
m = 28

S.turned([(LOW + 0.06, -1.5), (LOW + 0.06, 0.4), (wide(0.4), 0.4), (wide(5), 5), (wide(CURB), CURB)], "brick", m)
# Arched white windows in three rows, and two doors.
for z, turns, tall in ((1.0, (1.1, 2.5, 4.2, 5.4), 1.5), (4.9, (0.9, 2.9, 4.4), 1.2), (8.1, (0.45, 3.4), 0.9)):
    for t in turns:
        d, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        put = lambda x, up, out=0.0: (*(d * (wide(z + up) + 0.04 + out) + s * x), z + up)
        half = tall * 0.36
        ring = [(-half, 0), (half, 0)] + [(half * math.cos(a), tall - half + half * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
        for grow, kind, out in ((1.0, "paint", 0.02), (0.84, "glass", 0.04)):
            at = [put(x * grow, tall / 2 + (up - tall / 2) * grow, out) for x, up in ring]
            for i in range(1, len(at) - 1):
                S.tri(kind, at[0], at[i], at[i + 1])
        for x in (-half / 3, half / 3):
            S.beam("paint", put(x, 0.05, 0.05), put(x, tall - 0.12, 0.05), 0.02, 0.02)
        S.beam("paint", put(-half * 0.9, tall * 0.5, 0.05), put(half * 0.9, tall * 0.5, 0.05), 0.02, 0.02)
for t in (0.15, 3.3):
    d, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
    put = lambda x, up, out=0.0: (*(d * (wide(up) + 0.1 + out) + s * x), up)
    S.quad("wood", put(-0.72, 0), put(0.72, 0), put(0.72, 2.35), put(-0.72, 2.35))
    S.quad("paint", put(-0.6, 0, 0.03), put(0.6, 0, 0.03), put(0.6, 2.2, 0.03), put(-0.6, 2.2, 0.03))
# The copper dome with its ball, and the glazed lookout at the back.
S.turned([(HIGH + 0.02, CURB - 0.5), (HIGH + 0.14, CURB - 0.45), (HIGH + 0.14, CURB + 0.7), (HIGH + 0.02, CURB + 1.0), (HIGH - 0.35, CURB + 1.7), (HIGH - 0.95, CURB + 2.2), (HIGH - 1.6, CURB + 2.45), (0.16, CURB + 2.55), (0.12, CURB + 2.65), (0.24, CURB + 2.8), (0.2, CURB + 3.0), (0, CURB + 3.08)], "copper", 32)
for z in (CURB + 0.05, CURB + 0.7):
    S.turned([(HIGH + 0.17, z), (HIGH + 0.17, z + 0.06)], "copper", 32)
S.block("wood", -(HIGH + 0.2), -0.7, -1.2, 0.7, CURB + 0.75, CURB + 2.15)
for y0, y1 in ((-0.6, -0.05), (0.05, 0.6)):
    S.quad("glass", (-(HIGH + 0.22), y1, CURB + 0.95), (-(HIGH + 0.22), y0, CURB + 0.95), (-(HIGH + 0.22), y0, CURB + 2.0), (-(HIGH + 0.22), y1, CURB + 2.0))
# The shaft and the sails, tipped back a little: bare white frames.
tip = math.radians(8)
hub = np.array([HIGH + 1.15, 0, CURB + 1.0])
axis = np.array([math.cos(tip), 0, math.sin(tip)])
S.beam("iron", hub - axis * 1.6, hub + axis * 0.35, 0.16, 0.16)
S.beam("iron", hub - axis * 0.12, hub + axis * 0.32, 0.36, 0.36)
side, up = np.array([0, 1.0, 0]), np.array([-math.sin(tip), 0, math.cos(tip)])
LONG = 8.4
for k in range(4):
    a = math.radians(38 + 90 * k)
    out, across = side * math.cos(a) + up * math.sin(a), -side * math.sin(a) + up * math.cos(a)
    at = lambda r, w, f=0.0: hub + axis * (0.1 + f) + out * r + across * w
    S.beam("paint", at(0, 0), at(LONG, 0), 0.12, 0.1)
    for w in (-0.42, 0.72, 1.4):
        S.beam("paint", at(1.5, w), at(LONG, w), 0.025, 0.03)
    for r in np.arange(1.5, LONG + 0.05, 0.69):
        S.beam("paint", at(r, -0.42), at(r, 1.4), 0.025, 0.035)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
