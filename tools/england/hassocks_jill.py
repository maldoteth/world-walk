"""Jill, the white post mill of 1821 above Clayton: a boarded body with a bow-shaped roof that turns on a post, a tarred roundhouse under it, four sweeps with shutters, and the steps at the back with the fantail on wheels.
Size and direction come from the national laser scan. Boards, windows, steps and fantail follow openly licensed photos.

The sweeps face the way u points. Heights are above the ground beside it.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -14
S = Stone()
COLORS = {"paint": "#efede6", "paint boards": "#eceae2", "paint roof": "#e6e4dc", "wood": "#e4e1d8", "tar": "#2f2b29", "brick": "#8b5a45", "iron": "#33373b", "glass": "#333c44", "plank": "#b9b4a8"}
box = S.beam
BACK, FRONT, HALF, LOW, EAVES = -3.1, 3.1, 1.75, 3.3, 9.55
PROFILE = [(1.80, 9.45), (1.78, 10.0), (1.66, 10.7), (1.42, 11.35), (1.08, 11.95), (0.62, 12.5), (0.0, 12.95)]

# The roundhouse, with its tarred roof.
S.turned([(4.15, -1.5), (4.15, 2.45), (4.55, 2.45), (4.6, 2.6), (3.0, 3.75), (1.2, 4.5), (0, 4.6)], "tar", 32)
S.turned([(4.17, -1.5), (4.17, 2.3)], "brick", 32)
for t in (1.2, 2.6, 4.4, 5.6):
    d, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
    S.quad("paint", *[(*(d * 4.2 + s * x), z) for x, z in ((-0.4, 0.9), (0.4, 0.9), (0.4, 1.9), (-0.4, 1.9))])
    S.quad("glass", *[(*(d * 4.23 + s * x), z) for x, z in ((-0.3, 1.0), (0.3, 1.0), (0.3, 1.8), (-0.3, 1.8))])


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
        S.quad("paint boards", *q)
        S.quad("paint boards", (u, -out * width(z), z), (u, out * width(z), z), (u + out * 0.035, out * width(z), z), (u + out * 0.035, -out * width(z), z))
    if t <= EAVES + 0.05:
        for out in (1, -1):
            a, b = (FRONT, BACK) if out > 0 else (BACK, FRONT)
            S.quad("paint boards", (a, out * (HALF + 0.035), z), (b, out * (HALF + 0.035), z), (b, out * HALF, t), (a, out * HALF, t))
            S.quad("paint boards", (a, out * HALF, z), (b, out * HALF, z), (b, out * (HALF + 0.035), z), (a, out * (HALF + 0.035), z))
S.quad("tar", (BACK, HALF, LOW), (FRONT, HALF, LOW), (FRONT, -HALF, LOW), (BACK, -HALF, LOW))
# The bow-shaped roof, a little wider than the walls and with its edges folded over the gables.
a, b = BACK - 0.16, FRONT + 0.16
for (w0, z0), (w1, z1) in zip(PROFILE, PROFILE[1:]):
    w0, w1, z0, z1 = w0 + 0.09, w1 + (0.09 if w1 else 0), z0 + 0.03, z1 + 0.05
    S.quad("paint roof", (b, w0, z0), (a, w0, z0), (a, w1, z1), (b, w1, z1))
    S.quad("paint roof", (a, -w0, z0), (b, -w0, z0), (b, -w1, z1), (a, -w1, z1))
    for u, out in ((b, 1), (a, -1)):
        for s in (1, -1):
            q = [(u, s * w0, z0), (u, s * w1, z1), (u, s * max(0, w1 - 0.13), z1 - 0.05), (u, s * (w0 - 0.13), z0 - 0.02)]
            S.quad("paint", *(q if out * s > 0 else q[::-1]))
for x in (HALF + 0.02, -HALF - 0.02):
    for u in (BACK, FRONT):
        box("paint", (u, x, LOW - 0.1), (u, x, EAVES), 0.09, 0.09)


def pane(u, v, z, wide, tall, back):
    """A small window or shutter on the front or back wall."""
    out = -1 if back else 1
    put = lambda x, up, f: (u + out * f, v + x * out, z + up)
    S.quad("paint", put(-wide / 2 - 0.07, -0.07, 0.06), put(wide / 2 + 0.07, -0.07, 0.06), put(wide / 2 + 0.07, tall + 0.07, 0.06), put(-wide / 2 - 0.07, tall + 0.07, 0.06))
    S.quad("glass", put(-wide / 2, 0, 0.075), put(wide / 2, 0, 0.075), put(wide / 2, tall, 0.075), put(-wide / 2, tall, 0.075))


pane(BACK, 0, 11.55, 0.42, 0.42, True)
pane(BACK, 0.05, 5.95, 0.34, 0.34, True)
for s in (1, -1):
    for u, z, w, t in ((-1.6, 8.3, 0.4, 0.62), (0.9, 6.1, 0.3, 0.4), (1.7, 8.6, 0.3, 0.45)):
        q = lambda m, f: [(u + s * (w / 2 + m), s * (HALF + f), z - m), (u - s * (w / 2 + m), s * (HALF + f), z - m), (u - s * (w / 2 + m), s * (HALF + f), z + t + m), (u + s * (w / 2 + m), s * (HALF + f), z + t + m)]
        S.quad("paint", *q(0.07, 0.06))
        S.quad("glass", *q(0, 0.075))
# The door, its hood, and the wheel above it.
S.quad("wood", *[(BACK - 0.08, v, z) for v, z in ((0.55, 4.35), (-0.55, 4.35), (-0.55, 6.5), (0.55, 6.5))])
box("paint", (BACK - 0.3, -0.75, 6.75), (BACK - 0.3, 0.75, 6.75), 0.28, 0.05)
C = np.array([BACK - 0.32, -0.35, 9.2])
ring = lambda r, k, n=20: C + np.array([0, r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)])
for k in range(20):
    box("paint", ring(0.82, k), ring(0.82, k + 1), 0.06, 0.06)
for k in range(0, 20, 5):
    box("paint", ring(0.0, 0), ring(0.82, k), 0.05, 0.05)
box("iron", C, C + (0.4, 0, 0), 0.07, 0.07)

# The shaft and the four sweeps, tipped back a little. Each has shutters on one side of its arm and a narrow board on the other.
tip = math.radians(7)
hub = np.array([FRONT + 0.75, 0, 10.35])
axis = np.array([math.cos(tip), 0, math.sin(tip)])
box("wood", hub - axis * 1.6, hub + axis * 0.2, 0.24, 0.24)
box("iron", hub - axis * 0.14, hub + axis * 0.34, 0.4, 0.4)
side, up = np.array([0, 1.0, 0]), np.array([-math.sin(tip), 0, math.cos(tip)])
LONG = 9.4
for k in range(4):
    a = math.radians(47 + 90 * k)
    out, across = side * math.cos(a) + up * math.sin(a), -side * math.sin(a) + up * math.cos(a)
    at = lambda r, w, f=0.0: hub + axis * (0.1 + f) + out * r + across * w
    box("paint", at(0, 0), at(LONG, 0), 0.15, 0.12)
    for r in np.arange(1.9, LONG - 0.1, 0.29):
        q = [at(r, 0.1, -0.05), at(r + 0.25, 0.1, 0.07), at(r + 0.25, 1.45, 0.02), at(r, 1.45, -0.1)]
        S.quad("wood", *q)
        S.quad("wood", *q[::-1])
    q = [at(1.9, -0.34, 0.06), at(1.9, -0.06, 0.0), at(LONG, -0.06, 0.0), at(LONG, -0.34, 0.06)]
    S.quad("wood", *q)
    S.quad("wood", *q[::-1])
    for w in (1.45, 0.78):
        box("paint", at(1.8, w, -0.05), at(LONG, w, -0.05), 0.035, 0.05)
    for r in np.linspace(1.8, LONG, 8):
        box("paint", at(r, 0, -0.04), at(r, 1.47, -0.08), 0.04, 0.05)

# The steps up to the door, with rails.
top, foot = np.array([BACK - 0.1, 0, 4.35]), np.array([-8.3, 0, 0.55])
for s in (-0.62, 0.62):
    box("paint", top + (0, s, 0), foot + (0, s, 0), 0.05, 0.13)
    box("paint", top + (0, s, 1.0), foot + (0, s, 1.0), 0.04, 0.04)
    for t in np.linspace(0, 1, 7):
        p = top + (foot - top) * t + (0, s, 0)
        box("paint", p, p + (0, 0, 1.0), 0.035, 0.035)
for t in np.linspace(0.03, 0.98, 17):
    p = top + (foot - top) * t
    S.block("plank", p[0] - 0.13, -0.6, p[0] + 0.13, 0.6, p[2] - 0.03, p[2] + 0.02, cap="plank")
# The long pole at the back, and the carriage with the fantail that pushes the mill round into the wind.
box("paint", (-0.5, 0, 3.15), (-11.3, 0, 1.1), 0.13, 0.16)
F = np.array([-11.4, 0, 3.1])
for s in (-0.75, 0.75):
    box("paint", (-12.3, s, 0.5), F + (0, s * 0.3, 0), 0.07, 0.07)
    box("paint", (-10.4, s, 0.5), F + (0, s * 0.3, 0), 0.07, 0.07)
    box("paint", (-12.4, s, 0.5), (-10.2, s, 0.5), 0.07, 0.07)
    for u in (-12.2, -10.5):
        rim = lambda k: np.array([u + 0.5 * math.cos(k * math.pi / 7), s * 1.12, 0.5 + 0.5 * math.sin(k * math.pi / 7)])
        for k in range(14):
            box("iron", rim(k), rim(k + 1), 0.05, 0.06)
        for k in range(0, 7, 2):
            box("iron", rim(k), rim(k + 7), 0.025, 0.025)
for k in range(5):
    a = 2 * math.pi * k / 5 + 0.3
    o, c = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
    box("iron", F, F + o * 0.5, 0.04, 0.04)
    q = [F + o * 0.3 - c * 0.12 + (0, 0.05, 0), F + o * 1.65 - c * 0.42 + (0, 0.14, 0), F + o * 1.7 + c * 0.42 - (0, 0.14, 0), F + o * 0.3 + c * 0.12 - (0, 0.05, 0)]
    S.quad("wood", *q)
    S.quad("wood", *q[::-1])
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
