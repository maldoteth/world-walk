"""Beachy Head Lighthouse, lit in 1902: a granite tower with a red band and a red lantern, in the sea below the cliffs.
Its light is 31 meters above high water (https://trinityhouse.co.uk/lighthouses-and-lightvessels/beachy-head-lighthouse). It is 8.5 meters wide at the door and 7.2 at the gallery, with the landing stage and the ladder to the door on its north side (https://historicengland.org.uk/listing/the-list/list-entry/1393889). The landing stage, the middle and the height of the lantern are measured in the national laser scan. The curve, bands and windows are in proportion to openly licensed photos on Wikimedia Commons. Zero is low water.
"""
import math, sys
from gothic import Stone

S = Stone()
M = 40
COLORS = {"paint": "#f3f0e8", "paint red": "#b3202c", "ashlar": "#a39479", "stone": "#6f6656", "dark": "#26282b", "glass": "#4d5d66", "metal": "#8f1c25", "concrete": "#756b5d", "lamp": "#fff1c9", "wood": "#5a1c22"}
# The side of the landing stage, counted from the east toward the north.
STAGE = 90.0
# Half its width at each height, a curve like a tree's trunk.
CURVE = [(0, 6.2), (3, 5.55), (6, 4.95), (9.6, 4.5), (14, 3.9), (19, 3.45), (24.2, 3.18), (29, 3.05), (32.2, 3.02)]


def R(z):
    for (z0, r0), (z1, r1) in zip(CURVE, CURVE[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return CURVE[-1][1]


# The foot is left as bare granite in steps, dark where the tide reaches.
levels = [0.6 * k for k in range(16)] + [9.6]
for z0, z1 in zip(levels, levels[1:]):
    r = R(z0)
    S.turned([(r, z0 if z0 else -2.5), (r, z1), (R(z1), z1)], "stone" if z1 < 4.5 else "ashlar", M)
S.turned([(R(z) + 0.02, z) for z in (9.6, 11.8, 14)], "paint", M)
S.turned([(R(z) + 0.02, z) for z in (14, 16.5, 19, 21.6, 24.2)], "paint red", M)
S.turned([(R(z) + 0.02, z) for z in (24.2, 27, 29.5, 32.2)] + [(3.2, 32.8), (3.45, 33.2)], "paint", M)
S.turned([(3.45, 33.2), (3.6, 33.25), (3.6, 34.0), (3.52, 34.1)], "paint red", M)
S.turned([(3.52, 34.1), (2.35, 34.12)], "paint", M)
S.turned([(2.4, 34.1), (2.4, 35.5), (2.5, 35.52), (2.5, 35.7), (2.32, 35.72)], "paint red", M)
S.turned([(2.28, 35.7), (2.28, 38.6)], "glass", 16)
S.turned([(0.0, 35.75), (0.95, 36.0), (1.0, 37.8), (0.0, 38.2)], "lamp", 12)
at = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z)
# The lantern's glazing bars cross like a net.
for k in range(16):
    a, b = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
    for z0, z1 in ((35.7, 37.15), (37.15, 38.6)):
        S.beam("metal", at(2.31, a, z0), at(2.31, b, z1), 0.035, 0.035)
        S.beam("metal", at(2.31, b, z0), at(2.31, a, z1), 0.035, 0.035)
S.turned([(2.45, 38.55), (2.5, 38.75), (2.3, 39.4), (1.85, 40.1), (1.25, 40.65), (1.12, 40.75), (1.12, 41.35), (1.25, 41.4), (1.0, 41.8), (0.35, 42.05), (0.12, 42.2), (0, 42.25)], "paint red", 24)
S.beam("dark", (0, 0, 42.1), (0, 0, 43), 0.04, 0.03)
S.beam("dark", (-0.35, 0, 42.75), (0.45, 0, 42.75), 0.03, 0.09)
for up in (0.4, 0.75, 1.1):
    for k in range(24):
        a, b = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        S.beam("metal", at(3.5, a, 34.05 + up), at(3.5, b, 34.05 + up), 0.03, 0.03)
for k in range(24):
    S.beam("metal", at(3.5, 2 * math.pi * k / 24, 34.0), at(3.5, 2 * math.pi * k / 24, 35.15), 0.035, 0.035)


def opening(deg, z, wide, high, kind="dark"):
    a = math.radians(deg)
    for grow, out, k in ((0.13, 0.05, "ashlar"), (0, 0.08, kind)):
        w, r0, r1 = (wide / 2 + grow) / R(z), R(z - grow) + out, R(z + high + grow) + out
        S.quad(k, at(r0, a - w, z - grow), at(r0, a + w, z - grow), at(r1, a + w, z + high + grow), at(r1, a - w, z + high + grow))


for z, turn in ((31.1, 0), (27.8, 45), (24.6, 0), (21.0, 45), (17.4, 0)):
    for k in range(4 if z > 30 else 2):
        opening(turn + STAGE + 40 + k * (90 if z > 30 else 180), z, 0.75, 1.05)
opening(STAGE + 5, 9.9, 0.95, 2.6, "wood")
# The landing stage, with its steps, rails and ladder.
c, s = math.cos(math.radians(STAGE)), math.sin(math.radians(STAGE))
to = lambda u, v, z: (u * c - v * s, u * s + v * c, z)
flat = lambda *p: [to(u, v, 0)[:2] for u, v in p]
S.prism("concrete", flat((0, -3.6), (10.4, -3.6), (10.4, 3.6), (0, 3.6)), -2.5, 7.0)
S.prism("concrete", flat((10.4, -3.4), (11.3, -3.4), (11.3, 2.0), (10.4, 2.0)), -2.5, 4.0)
for v in (-3.4, 3.4):
    for u in (6.3, 7.6, 8.9, 10.2):
        S.beam("metal", to(u, v, 7.0), to(u, v, 8.1), 0.03, 0.03)
    S.beam("metal", to(6.3, v, 8.1), to(10.2, v, 8.1), 0.03, 0.03)
for k in range(6):
    S.beam("metal", to(10.48, 2.5, 4.0 + 0.55 * k), to(10.48, 3.1, -0.5 + 0.55 * k), 0.03, 0.03)
for v in (2.5, 3.1):
    S.beam("metal", to(10.48, v, -1), to(10.48, v, 7.8), 0.035, 0.035)
# Iron rungs up to the door.
for k in range(11):
    a, z = math.radians(STAGE + 5), 7.1 + 0.27 * k
    S.beam("metal", at(R(z) + 0.18, a - 0.05, z), at(R(z) + 0.18, a + 0.05, z), 0.03, 0.03)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
