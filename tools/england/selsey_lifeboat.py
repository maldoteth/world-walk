"""Selsey Lifeboat Station, opened in 2017: a brick boathouse under two curved metal roofs, with a flint wing beside it.
Its outline, heights and direction are measured in the national laser scan. The front follows openly licensed photos.

u points out to sea, the way the big doors face, and v to the left of that. Heights are above the ground in front of the doors.
"""
import sys
import numpy as np
from gothic import Stone

TURN = -60
S = Stone()
COLORS = {"brick": "#7c4636", "slate": "#59636a", "metal": "#74808a", "stone": "#b7b1a3", "wood": "#8d5a2e", "paint": "#efeee9", "blue": "#1f3f86", "orange": "#e08a2c", "red": "#c9304a", "glass": "#36424c", "frame": "#7a3f22", "shutter": "#6d7a82"}
FRONT, BACK = 16.0, -8.6


def curve(v0, z0, v1, z1, rise, n=10):
    """A roof line from one eave to the other, bent upward in between."""
    return [(v0 + (v1 - v0) * t, z0 + (z1 - z0) * t + rise * 4 * t * (1 - t)) for t in np.linspace(0, 1, n + 1)]


def house(u0, u1, line, kind, over=0.6):
    """Walls below a curved roof that runs from u0 to u1."""
    v0, v1 = line[0][0] + over, line[-1][0] - over
    at = lambda v: float(np.interp(v, *zip(*line))) - 0.05
    tops = [(v, at(v)) for v in np.linspace(v0, v1, 11)]
    S.wall((u1, v0), (u1, v1), -1.5, 0, [], kind=kind, gable=[(v - v0, z) for v, z in tops[::-1]])
    S.wall((u0, v1), (u0, v0), -1.5, 0, [], kind=kind, gable=[(v1 - v, z) for v, z in tops])
    S.wall((u0, v0), (u1, v0), -1.5, at(v0), [], kind=kind)
    S.wall((u1, v1), (u0, v1), -1.5, at(v1), [], kind=kind)
    for (a, p), (b, q) in zip(line, line[1:]):
        w0, w1 = u0 - 0.3, u1 + 0.75
        S.quad("metal", (w0, a, p + 0.22), (w1, a, p + 0.22), (w1, b, q + 0.22), (w0, b, q + 0.22))
        S.quad("slate", (w0, b, q), (w1, b, q), (w1, a, p), (w0, a, p))
        S.quad("slate", (w1, a, p), (w1, b, q), (w1, b, q + 0.22), (w1, a, p + 0.22))
        S.quad("slate", (w0, b, q), (w0, a, p), (w0, a, p + 0.22), (w0, b, q + 0.22))
    for (v, z), way in ((line[0], 1), (line[-1], -1)):
        q = [(u0 - 0.3, v, z), (u0 - 0.3, v, z + 0.22), (u1 + 0.75, v, z + 0.22), (u1 + 0.75, v, z)]
        S.quad("slate", *q[::way])


def panel(v0, v1, z0, z1, kind, out=0.04, u=FRONT):
    S.quad(kind, (u + out, v0, z0), (u + out, v1, z0), (u + out, v1, z1), (u + out, v0, z1))


house(BACK, FRONT, curve(-13.1, 4.7, -4.7, 7.1, 0.45), "brick")
house(-2.6, FRONT + 0.35, curve(-5.4, 7.1, 4.6, 6.5, 0.85), "brick")
house(-2.0, FRONT - 0.4, curve(3.0, 5.0, 9.4, 3.8, 0.2), "stone", 0.5)
# The big doors under the blue sign.
M = FRONT + 0.35
panel(-3.0, 3.3, 0, 5.5, "slate", 0.03, M)
for k in range(8):
    v = -2.9 + k * 0.77
    panel(v, v + 0.73, 0.02, 5.4, "wood", 0.06, M)
    panel(v + 0.2, v + 0.53, 1.35, 2.1, "glass", 0.08, M)
panel(-3.1, 3.5, 5.62, 6.2, "blue", 0.1, M)
panel(-2.9, -0.1, 5.8, 6.02, "paint", 0.13, M)
panel(3.0, 3.35, 5.75, 6.1, "red", 0.13, M)
# The way in and the shop on the left, with gray panels above the bricks.
panel(-4.7, -3.75, 0, 2.15, "frame", 0.05, M)
panel(-4.55, -3.9, 0.15, 2.0, "glass", 0.07, M)
panel(-4.7, -3.8, 4.2, 5.0, "frame", 0.05, M)
panel(-4.6, -3.9, 4.28, 4.92, "glass", 0.07, M)
for k in range(5):
    v0, v1 = -12.45 + k * 1.41, -12.45 + (k + 1) * 1.41
    top = [float(np.interp(v, *zip(*curve(-13.1, 4.7, -4.7, 7.1, 0.45)))) - 0.08 for v in (v0 + 0.02, v1 - 0.02)]
    S.quad("slate", (FRONT + 0.05, v0 + 0.02, 3.75), (FRONT + 0.05, v1 - 0.02, 3.75), (FRONT + 0.05, v1 - 0.02, top[1]), (FRONT + 0.05, v0 + 0.02, top[0]))
panel(-10.2, -7.6, 3.85, 5.55, "frame", 0.08)
for i in range(2):
    for j in range(2):
        panel(-10.08 + i * 1.22, -8.94 + i * 1.22, 3.97 + j * 0.78, 4.67 + j * 0.78, "glass", 0.1)
panel(-11.6, -9.2, 2.6, 3.15, "blue", 0.08)
panel(-9.2, -8.3, 2.6, 3.15, "orange", 0.08)
for v in (-11.8, -9.6, -7.4):
    panel(v, v + 0.95, 1.95, 2.25, "frame", 0.06)
    panel(v + 0.06, v + 0.89, 2.0, 2.2, "glass", 0.08)
for v, kind in ((-11.6, "blue"), (-9.45, "red"), (-7.3, "blue")):
    panel(v, v + 0.65, 0.75, 1.6, kind, 0.06)
# The shutter of the small boathouse.
for k in range(9):
    panel(4.5, 8.0, k * 0.32, k * 0.32 + 0.3, "shutter", 0.05, FRONT - 0.4)
# Windows along the side toward the car park.
for u in (-6, -2.5, 1, 4.5, 8, 11.5):
    v = -12.5 - 0.04
    for kind, grow, out in (("frame", 0, 0), ("glass", 0.09, 0.02)):
        S.quad(kind, (u - 0.8 + grow, v - out, 2.0 + grow), (u + 0.8 - grow, v - out, 2.0 + grow), (u + 0.8 - grow, v - out, 3.3 - grow), (u - 0.8 + grow, v - out, 3.3 - grow))
# The mast with its lamps.
for v, tall in ((-2.4, 2.4), (-1.2, 3.0), (0.0, 2.4)):
    S.beam("slate", (FRONT + 0.7, v, 7.2), (FRONT + 0.7, v, 7.9 + tall), 0.04, 0.04)
S.beam("slate", (FRONT + 0.7, -2.4, 7.9), (FRONT + 0.7, 0, 7.9), 0.04, 0.04)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
