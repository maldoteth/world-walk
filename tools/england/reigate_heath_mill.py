"""Reigate Heath Windmill, a post mill of about 1765 with a chapel in its round base: a body of black boards with a pointed bow roof, four white sweeps without cloth, a base of light brick under a dark skirt, and steep steps with a long tail pole at the back.
Size, place and direction come from the national laser scan. Boards, door, sweeps, steps and base follow openly licensed photographs on Wikimedia Commons.

The sweeps face the way u points. Heights are above the ground beside it.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = 187.4
S = Stone()
COLORS = {"paint": "#efede6", "tar boards": "#3a322c", "tar roof": "#342e2a", "wood": "#4b3f36", "skirt": "#54463c", "brick": "#b0805f", "iron": "#33373b", "glass": "#333c44", "plank": "#5d5046"}
box = S.beam
BACK, FRONT, HALF, LOW, EAVES = -2.75, 2.85, 1.75, 4.75, 10.0
PROFILE = [(1.77, 9.95), (1.74, 10.4), (1.65, 10.85), (1.42, 11.4), (1.08, 11.95), (0.66, 12.45), (0.3, 12.78), (0.0, 12.98)]

# The round base of light brick, with its skirt of dark boards and white windows.
R = 3.55
S.turned([(R, -1.5), (R, 3.0)], "brick", 40)
S.turned([(R + 0.16, 2.86), (R + 0.18, 2.98), (2.0, 4.5), (1.45, 4.62), (1.45, 4.95), (0, 4.95)], "skirt", 40)
for k in range(40):
    a = 2 * math.pi * (k + 0.5) / 40
    d = np.array([math.cos(a), math.sin(a)])
    box("wood", (*(d * (R + 0.19)), 3.0), (*(d * 2.02), 4.52), 0.025, 0.02)
for t in (130, 232, 20, 300):
    t = math.radians(t)
    d, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
    put = lambda x0, x1, z0, z1, f: [(*(d * (R + f) + s * x), z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    S.quad("paint", *put(-0.55, 0.55, 1.65, 2.75, 0.04)), S.quad("glass", *put(-0.48, 0.48, 1.72, 2.68, 0.06))
    for x in (-0.24, 0, 0.24):
        S.quad("paint", *put(x - 0.02, x + 0.02, 1.72, 2.68, 0.075))
    for z in (2.02, 2.36):
        S.quad("paint", *put(-0.48, 0.48, z, z + 0.04, 0.075))


def width(z):
    """Half the width of the body at some height."""
    if z <= PROFILE[0][1]:
        return HALF
    for (w0, z0), (w1, z1) in zip(PROFILE, PROFILE[1:]):
        if z <= z1:
            return w0 + (w1 - w0) * (z - z0) / (z1 - z0)
    return 0.0


# Boards that lap over one another, on all four sides.
step = 0.2
for z in np.arange(LOW, PROFILE[-1][1] - 0.02, step):
    t = min(z + step, PROFILE[-1][1])
    for u, out in ((FRONT, 1), (BACK, -1)):
        q = [(u + out * 0.035, -out * width(z), z), (u + out * 0.035, out * width(z), z), (u, out * width(t), t), (u, -out * width(t), t)]
        S.quad("tar boards", *q)
        S.quad("tar boards", (u, -out * width(z), z), (u, out * width(z), z), (u + out * 0.035, out * width(z), z), (u + out * 0.035, -out * width(z), z))
    if t <= EAVES + 0.05:
        for out in (1, -1):
            a, b = (FRONT, BACK) if out > 0 else (BACK, FRONT)
            S.quad("tar boards", (a, out * (HALF + 0.035), z), (b, out * (HALF + 0.035), z), (b, out * HALF, t), (a, out * HALF, t))
            S.quad("tar boards", (a, out * HALF, z), (b, out * HALF, z), (b, out * (HALF + 0.035), z), (a, out * (HALF + 0.035), z))
S.quad("tar", (BACK, HALF, LOW), (FRONT, HALF, LOW), (FRONT, -HALF, LOW), (BACK, -HALF, LOW))
# The bow-shaped roof, a little wider than the walls and with its edges folded over the gables.
a, b = BACK - 0.16, FRONT + 0.16
for (w0, z0), (w1, z1) in zip(PROFILE, PROFILE[1:]):
    w0, w1, z0, z1 = w0 + 0.09, w1 + (0.09 if w1 else 0), z0 + 0.03, z1 + 0.05
    S.quad("tar roof", (b, w0, z0), (a, w0, z0), (a, w1, z1), (b, w1, z1))
    S.quad("tar roof", (a, -w0, z0), (b, -w0, z0), (b, -w1, z1), (a, -w1, z1))
    for u, out in ((b, 1), (a, -1)):
        for s in (1, -1):
            q = [(u, s * w0, z0), (u, s * w1, z1), (u, s * max(0, w1 - 0.13), z1 - 0.05), (u, s * (w0 - 0.13), z0 - 0.02)]
            S.quad("tar boards", *(q if out * s > 0 else q[::-1]))
for x in (HALF + 0.02, -HALF - 0.02):
    for u in (BACK, FRONT):
        box("tar boards", (u, x, LOW - 0.35), (u, x, EAVES), 0.09, 0.09)


def pane(u, v, z, wide, tall, back):
    """A small window or shutter on the front or back wall."""
    out = -1 if back else 1
    put = lambda x, up, f: (u + out * f, v + x * out, z + up)
    S.quad("paint", put(-wide / 2 - 0.07, -0.07, 0.06), put(wide / 2 + 0.07, -0.07, 0.06), put(wide / 2 + 0.07, tall + 0.07, 0.06), put(-wide / 2 - 0.07, tall + 0.07, 0.06))
    S.quad("glass", put(-wide / 2, 0, 0.075), put(wide / 2, 0, 0.075), put(wide / 2, tall, 0.075), put(-wide / 2, tall, 0.075))


pane(BACK, 0, 11.0, 0.4, 0.26, True)
# The door, its hood, and the beams under the floor.
S.quad("wood", *[(BACK - 0.08, v, z) for v, z in ((0.42, 5.1), (-0.42, 5.1), (-0.42, 6.75), (0.42, 6.75))])
box("tar boards", (BACK - 0.16, -0.6, 6.85), (BACK - 0.16, 0.6, 6.85), 0.16, 0.05)
for v in (-1.05, 1.05):
    box("wood", (BACK, v, LOW - 0.15), (FRONT, v, LOW - 0.15), 0.16, 0.16)
box("wood", (BACK - 0.02, -HALF, LOW), (BACK - 0.02, HALF, LOW), 0.12, 0.1)

# The shaft and the four sweeps, tipped back a little: white arms with open frames.
tip = math.radians(7)
hub = np.array([FRONT + 0.7, 0, 10.35])
axis = np.array([math.cos(tip), 0, math.sin(tip)])
box("wood", hub - axis * 1.6, hub + axis * 0.2, 0.22, 0.22)
box("iron", hub - axis * 0.14, hub + axis * 0.34, 0.36, 0.36)
side, up = np.array([0, 1.0, 0]), np.array([-math.sin(tip), 0, math.cos(tip)])
LONG = 8.7
for k in range(4):
    a = math.radians(44 + 90 * k)
    out, across = side * math.cos(a) + up * math.sin(a), -side * math.sin(a) + up * math.cos(a)
    at = lambda r, w, f=0.0: hub + axis * (0.1 + f) + out * r + across * w
    box("paint", at(0, 0), at(LONG - 0.3, 0), 0.14, 0.11)
    for w, f in ((-0.62, 0.09), (0.92, -0.12)):
        box("paint", at(1.9, w, f), at(LONG, w, f), 0.035, 0.035)
    for r in np.linspace(1.9, LONG, 11):
        box("paint", at(r, -0.62, 0.09), at(r, 0.92, -0.12), 0.035, 0.035)

# The steps up to the door, with rails, and the long pole at the back that turned the mill into the wind.
top, foot = np.array([BACK - 0.05, 0, 5.05]), np.array([-7.3, 0, 0.0])
for v in (-0.72, 0.72):
    box("wood", top + (0, v, 0), foot + (0, v, 0), 0.06, 0.16)
    box("wood", top + (0.35, v, 0.9), foot + (0.9, v, 1.0), 0.05, 0.05)
    box("wood", foot + (0.9, v, 0.4), foot + (0.9, v, 1.05), 0.05, 0.05)
for t in np.linspace(0.03, 0.97, 18):
    p = top + (foot - top) * t
    S.block("plank", p[0] - 0.12, -0.68, p[0] + 0.12, 0.68, p[2] - 0.03, p[2] + 0.02, cap="plank")
box("wood", (-1.0, 0, 4.6), (-9.0, 0, 2.0), 0.13, 0.15)
box("wood", (-8.6, 0, -0.8), (-8.6, 0, 2.1), 0.09, 0.09)
S.write(sys.argv[1], TURN, COLORS)
