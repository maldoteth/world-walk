"""The Wish Tower in Eastbourne, Martello tower number 73: a drum of rendered brick from about 1805 that leans inward, with a gun platform behind a parapet and a door up a wooden stair.
Heights, width and middle are measured in the national laser scan. The render, windows, door and stair follow openly licensed photos on Wikimedia Commons. The sides that the small windows and the door face are read from the photos and are close, not exact.
"""
import math, sys
from gothic import Stone

S = Stone()
M, C = 48, (0.0, -1.1)
COLORS = {"stone": "#b09d7c", "concrete": "#8d8272", "dark": "#2b2a28", "wood": "#5d3a30", "paint": "#5b7a94", "metal": "#8a8d8c", "ashlar": "#a89a80", "paint blue": "#27459b", "lamp": "#fff3d6"}
BASE, TOP, DECK = -1.2, 8.1, 6.55
R = lambda z: 6.75 - 0.75 * max(0, z) / TOP
at = lambda r, a, z: (C[0] + r * math.sin(a), C[1] + r * math.cos(a), z)
S.turned([(R(0), BASE), (R(0), 0), (R(3), 3), (R(6.9), 6.9)], "stone", M, C)
# The rim is dark with weather.
S.turned([(R(6.9), 6.9), (R(TOP) + 0.01, TOP - 0.15), (R(TOP) - 0.12, TOP), (R(TOP) - 1.5, TOP - 0.05), (R(TOP) - 1.7, TOP - 0.3), (R(TOP) - 1.75, DECK)], "concrete", M, C)
S.turned([(R(TOP) - 1.7, DECK), (0.0, DECK)], "concrete", M, C)
S.turned([(0.9, DECK), (0.9, DECK + 0.35), (0.25, DECK + 0.38), (0.2, DECK + 0.6), (0, DECK + 0.6)], "metal", 14, C)


def patch(kind, a, low, high, wide, out, arch=True):
    """A flat piece that follows the drum, with a low arch on top."""
    r = lambda z: R(z) + out
    half, n = wide / 2, 6
    rise = lambda t: high + (0.22 * wide * (1 - (2 * t - 1) ** 2) if arch else 0)
    for k in range(n):
        t, q = k / n, (k + 1) / n
        x, y = a + (t - 0.5) * wide / R(low), a + (q - 0.5) * wide / R(low)
        S.quad(kind, at(r(low), y, low), at(r(low), x, low), at(r(rise(t)), x, rise(t)), at(r(rise(q)), y, rise(q)))


for deg in (100, 172, 238):
    a = math.radians(deg)
    patch("ashlar", a, 3.75, 4.9, 1.05, 0.03)
    patch("dark", a, 3.85, 4.85, 0.75, 0.05)
    for x in (-0.18, 0, 0.18):
        S.beam("metal", at(R(3.9) + 0.07, a + x / 6.3, 3.88), at(R(4.9) + 0.07, a + x / 6.3, 4.95), 0.015, 0.015)
# The door is on the landward side, above the ground, with a stair that runs along the wall.
a = math.radians(318)
patch("ashlar", a, 2.55, 4.75, 1.5, 0.03)
patch("paint", a, 2.6, 4.6, 1.05, 0.05)
side = lambda t, r: at(r, a - t / 7.4, 0)[:2]
for x0, x1, z0, z1 in [(0.9, -0.9, 2.5, 2.5)] + [(-0.9 - 0.3 * k, -1.2 - 0.3 * k, 2.32 - 0.19 * k, 2.32 - 0.19 * k) for k in range(12)]:
    p, q, r, s = side(x0, 6.55), side(x1, 6.55), side(x1, 7.9), side(x0, 7.9)
    S.quad("wood", (*p, z0), (*q, z0), (*r, z0), (*s, z0))
    S.quad("wood", (*s, z0), (*r, z0), (*q, z0), (*p, z0))
    S.quad("wood", (*s, z0 - 0.2), (*r, z0 - 0.2), (*r, z0), (*s, z0))
for r in (6.75, 7.9):
    p, q, e = side(0.9, r), side(-0.9, r), side(-4.5, r)
    for up in (0.55, 1.05):
        S.beam("wood", (*p, 2.5 + up), (*q, 2.5 + up), 0.035, 0.035)
        S.beam("wood", (*q, 2.5 + up), (*e, 0.2 + up), 0.035, 0.035)
    for t, z in ((0.9, 2.5), (-0.9, 2.5), (-2.1, 1.73), (-3.3, 0.97), (-4.5, 0.2)):
        S.beam("wood", (*side(t, r), -0.3), (*side(t, r), z + 1.05), 0.05, 0.05)
for x0, x1 in ((0.9, -0.9),):
    p, q = side(x0, 7.9), side(x1, 7.9)
S.beam("wood", (*side(0.9, 6.75), 3.55), (*side(0.9, 7.9), 3.55), 0.035, 0.035)
# The flagpole.
S.beam("paint", (C[0] - 1.5, C[1] + 2.5, DECK), (C[0] - 1.5, C[1] + 2.5, TOP + 6.5), 0.05, 0.03)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
