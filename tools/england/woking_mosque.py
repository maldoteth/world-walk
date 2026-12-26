"""The Shah Jahan Mosque in Woking, built in 1889. Plan, dome and heights are measured in the national laser scan, and the colors in the Surrey photo.

u runs along the front, v runs out of it, both from the middle of the dome. Heights are above the path.
"""
import math, sys
from gothic import Stone

TURN = 47
S = Stone()
P, B, G = "paint", "stone", "gold"
HALL, BACK, FRONT, TOP = 5.7, -5.4, 4.6, 7.6


def panel(at, sill, wide, spring, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", stone=k.pop("stone", B), hood=False, **k)


def minaret(u, v, low, r=0.42, tall=2.4):
    S.turned([(r, low), (r, low + tall * 0.42), (r * 1.5, low + tall * 0.47), (r * 1.5, low + tall * 0.52), (r * 0.9, low + tall * 0.53)], P, 12, (u, v))
    S.onion((u, v), r * 1.15, low + tall * 0.53, tall * 0.47, "copper", 14)


corners = [(-HALL, BACK), (HALL, BACK), (HALL, FRONT), (-HALL, FRONT)]
for a, b in zip(corners, corners[1:] + corners[:1]):
    long = math.dist(a, b)
    windows = [panel(long * t, 1.5, 1.35, 2.4, lights=2, bar=0.12, panels=False) for t in (0.2, 0.5, 0.8)] + [panel(long * t, 5.4, 0.7, 0.8) for t in (0.2, 0.5, 0.8)]
    S.wall(a, b, 0, TOP, windows, kind=P, deep=0.35, strings=[(0.5, 0.4, 0.12), (4.9, 0.18, 0.12), (TOP - 0.12, 0.24, 0.2)])
    S.crest(a, b, TOP)
S.block("lead", -HALL, BACK, HALL, FRONT, TOP - 0.3, TOP + 0.05)
for u, v in corners:
    minaret(u * 0.97, v * 0.96, TOP - 0.2)
# The drum and the great green dome.
S.turned([(3.75, TOP), (3.75, TOP + 0.7), (3.95, TOP + 0.75), (3.95, TOP + 0.95), (3.4, TOP + 1.0), (3.4, TOP + 1.5)], P, 32)
S.onion((0, 0), 3.65, TOP + 1.45, 4.1, "copper", 40, 0.93)
# The front: a tall gateway between two lower wings.
f0, f1 = FRONT, FRONT + 1.9
S.wall((2.7, f1), (-2.7, f1), 0, 9.0, [panel(2.7, 0.05, 2.9, 3.9, door=True)], kind=P, deep=1.3, strings=[(8.5, 0.22, 0.18), (7.2, 0.16, 0.1), (0.5, 0.4, 0.1)])
S.wall((-2.7, f1), (-2.7, f0), 0, 9.0, kind=P)
S.wall((2.7, f0), (2.7, f1), 0, 9.0, kind=P)
S.wall((-2.7, f0), (2.7, f0), 7, 9.0, kind=P)
S.block("lead", -2.7, f0, 2.7, f1, 8.7, 9.02)
S.crest((2.7, f1), (-2.7, f1), 9.0)
for s in (1, -1):
    minaret(s * 2.5, f1 - 0.15, 8.8, 0.4, 3.0)
    a, b = ((8.2, f1 - 0.5), (2.7, f1 - 0.5)) if s > 0 else ((-2.7, f1 - 0.5), (-8.2, f1 - 0.5))
    S.wall(a, b, 0, 4.6, [panel(5.5 * t, 0.9, 1.0, 1.9, glass=B if t == 0.5 else "glass") for t in (0.2, 0.5, 0.8)], kind=P, deep=0.35, strings=[(4.45, 0.22, 0.16), (0.5, 0.4, 0.1)])
    e = (s * 8.2, f0, s * 8.2, f1 - 0.5)
    S.wall(*((e[:2], e[2:]) if s > 0 else (e[2:], e[:2])), 0, 4.6, kind=P)
    S.wall(*(((-2.7, f0), (8.2, f0)) if s < 0 else ((2.7, f0), (8.2, f0))) if s > 0 else ((-8.2, f0), (-2.7, f0)), 0, 4.6, kind=P)
    S.block("lead", s * 2.7, f0, s * 8.2, f1 - 0.5, 4.3, 4.62)
    S.crest(a, b, 4.6)
    minaret(s * 7.9, f1 - 0.75, 4.4, 0.36, 2.6)
S.block("lead", -4.5, f1, 4.5, f1 + 1.4, 0, 0.2)
print(S.write(sys.argv[1], TURN, {"paint": "#ece7da", "stone": "#6f9fb8", "copper": "#3f8f7c", "gold": "#d8ad42", "lead": "#a9a69c"}), "triangles")
