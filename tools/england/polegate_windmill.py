"""Polegate Windmill, built in 1817: four floors of brick, a wooden stage around the first floor, a domed cap that a fantail turns into the wind, and four sails with white shutters.
The height of the tower is known (45 feet to the cap). Its width comes from the national laser scan. The kind of sails and cap follow its entry on the National Heritage List, 1043086, and the parts that are missing today are drawn whole.

The sails face the way u points. Heights are above the ground beside it.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -135
S = Stone()
COLORS = {"brick": "#8a4a38", "paint": "#efede6", "wood": "#e4e1d8", "metal": "#d9dad6", "iron": "#33373b", "glass": "#333c44", "plank": "#8d8375", "stone": "#d9d4c6"}
LOW, HIGH, CURB = 4.1, 2.75, 13.72
wide = lambda z: LOW + (HIGH - LOW) * max(0, z) / CURB
m = 28
around = lambda r, k, n=m: (r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n))


def box(kind, a, b, half, thick):
    """A straight beam between two points, with a width across it and a depth along the sails' axis."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    x = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 0, 1.0])
    y = np.cross(d, x)
    y /= np.linalg.norm(y)
    x = np.cross(y, d)
    c = [y * half + x * thick, -y * half + x * thick, -y * half - x * thick, y * half - x * thick]
    for i in range(4):
        j = (i + 1) % 4
        S.quad(kind, a + c[i], b + c[i], b + c[j], a + c[j])
    S.quad(kind, *(a + q for q in c))
    S.quad(kind, *(b + q for q in c[::-1]))


# The tower, narrower toward the top.
S.turned([(wide(0) + 0.05, -1.5), (wide(0) + 0.05, 0.3), (wide(0.3), 0.3), (wide(6), 6), (wide(CURB), CURB)], "brick", m)
S.turned([(HIGH + 0.16, CURB - 0.35), (HIGH + 0.2, CURB), (0, CURB)], "stone", m)
# Windows and doors, a little in front of the sloping wall.
for z, turns in ((1.1, (0.5, 3.5)), (4.7, (1.6, 4.9)), (8.0, (0.4, 2.5, 4.4)), (11.0, (1.4, 3.6, 5.6))):
    for t in turns:
        d, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        r0, r1 = wide(z) + 0.03, wide(z + 1.3) + 0.03
        put = lambda x, up, out=0.0: (*(d * (r0 + (r1 - r0) * up / 1.3 + out) + s * x), z + up)
        S.quad("paint", put(-0.52, -0.06, 0.02), put(0.52, -0.06, 0.02), put(0.52, 1.36, 0.02), put(-0.52, 1.36, 0.02))
        for i in range(2):
            for j in range(3):
                x, up = -0.42 + i * 0.44, 0.03 + j * 0.43
                S.quad("glass", put(x, up, 0.04), put(x + 0.4, up, 0.04), put(x + 0.4, up + 0.38, 0.04), put(x, up + 0.38, 0.04))
for t in (2.0, 5.1):
    d, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
    put = lambda x, up: (*(d * (wide(up) + 0.06) + s * x), up)
    S.quad("paint", put(-0.62, 0), put(0.62, 0), put(0.62, 2.2), put(-0.62, 2.2))
# The stage: planks, a rail and slanting supports.
Z, R = 4.1, wide(4.1) + 1.5
for k in range(m):
    a, b, c, d = around(R, k), around(R, k + 1), around(wide(Z), k + 1), around(wide(Z), k)
    S.quad("plank", (*d, Z), (*a, Z), (*b, Z), (*c, Z))
    S.quad("plank", (*c, Z - 0.1), (*b, Z - 0.1), (*a, Z - 0.1), (*d, Z - 0.1))
    S.quad("paint", (*a, Z - 0.16), (*b, Z - 0.16), (*b, Z), (*a, Z))
    for up in (0.5, 1.0):
        box("paint", (*a, Z + up), (*b, Z + up), 0.035, 0.035)
    if k % 2 == 0:
        box("paint", (*a, Z), (*a, Z + 1.05), 0.045, 0.045)
        box("paint", (*around(wide(2.4), k), 2.4), (*around(R - 0.15, k), Z - 0.1), 0.06, 0.06)
# The domed cap with a small ball on top.
S.turned([(HIGH + 0.38, CURB - 0.1), (HIGH + 0.4, CURB + 0.35), (HIGH + 0.3, CURB + 1.1), (HIGH - 0.05, CURB + 1.9), (HIGH - 0.7, CURB + 2.6), (HIGH - 1.5, CURB + 3.1), (0.25, CURB + 3.55), (0.12, CURB + 3.7), (0.2, CURB + 3.85), (0.12, CURB + 4.05), (0, CURB + 4.1)], "metal", 32)
S.turned([(HIGH + 0.42, CURB - 0.2), (HIGH + 0.42, CURB + 0.02)], "paint", 32)
# The shaft and the four sails, tipped back a little.
tip = math.radians(8)
hub = np.array([HIGH + 1.35, 0, CURB + 1.25 + math.sin(tip) * 1.2])
axis = np.array([math.cos(tip), 0, math.sin(tip)])
box("iron", hub - axis * 1.6, hub + axis * 0.35, 0.16, 0.16)
box("iron", hub - axis * 0.12, hub + axis * 0.3, 0.42, 0.42)
side, up = np.array([0, 1.0, 0]), np.array([-math.sin(tip), 0, math.cos(tip)])
LONG = 9.6
for k in range(4):
    a = math.radians(45 + 90 * k)
    out, across = side * math.cos(a) + up * math.sin(a), -side * math.sin(a) + up * math.cos(a)
    at = lambda r, w, f=0.0: hub + axis * (0.12 + f) + out * r + across * w
    box("paint", at(0, 0), at(LONG, 0), 0.13, 0.1)
    # Rows of shutters on both sides of the arm, slightly twisted.
    for w0, w1 in ((-1.15, -0.12), (0.12, 1.15)):
        for r in np.arange(1.7, LONG - 0.1, 0.3):
            f = -0.06 * (w1 + w0)
            q = [at(r, w0, f), at(r + 0.27, w0, f + 0.1), at(r + 0.27, w1, f + 0.1), at(r, w1, f)]
            S.quad("wood", *q)
            S.quad("wood", *q[::-1])
        for w in (w0, w1):
            box("paint", at(1.6, w), at(LONG, w), 0.03, 0.04)
        for r in np.linspace(1.6, LONG, 6):
            box("paint", at(r, w0), at(r, w1), 0.03, 0.05)
# The fantail behind the cap, on a white frame.
F = np.array([-(HIGH + 2.3), 0, CURB + 3.2])
for s in (-0.7, 0.7):
    box("paint", (-(HIGH - 0.3), s, CURB + 0.1), F + (0, s * 0.35, 0), 0.07, 0.07)
    box("paint", (-(HIGH - 0.6), s, CURB + 1.9), F + (0, s * 0.35, 0), 0.05, 0.05)
    box("paint", (-(HIGH - 0.3), s, CURB + 0.1), (F[0], s, CURB + 0.1), 0.07, 0.07)
    box("paint", (F[0], s, CURB + 0.1), F + (0, s * 0.35, 0), 0.05, 0.05)
for k in range(8):
    a = 2 * math.pi * k / 8
    o, c = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
    box("paint", F, F + o * 0.7, 0.03, 0.03)
    q = [F + o * 0.45 - c * 0.13 + (0, 0.05, 0), F + o * 1.5 - c * 0.3 + (0, 0.1, 0), F + o * 1.5 + c * 0.3 - (0, 0.1, 0), F + o * 0.45 + c * 0.13 - (0, 0.05, 0)]
    S.quad("wood", *q)
    S.quad("wood", *q[::-1])
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
