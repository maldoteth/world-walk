"""The chapel of Lancing College, begun in 1868: one very tall French Gothic room on the edge of the Downs, held up by two rows of flying buttresses.
The plan, the ridge, the eaves and the tops of the buttresses are measured in the national laser scan. The pattern of the windows follows the usual look of the chapel.

u runs east along the chapel, v runs north, both from the middle. Heights are above the lawn to the north.
"""
import math, sys
from gothic import Stone

TURN = 2
S = Stone()
COLORS = {"ashlar": "#c3b490", "lead": "#8f9793", "slate": "#7d8480", "wood": "#5b4634"}
IN, OUT, W, E, FOOT = 6.6, 11.6, -42.4, 9.4, -3
EAVES, RIDGE, AISLE = 33.2, 42.2, 16.2
BAYS = 10
step = (E - W) / BAYS
mids = [W + step * (k + 0.5) for k in range(BAYS)]
sides = lambda u0, u1, v: ((u1, v), (u0, v)) if v > 0 else ((u0, v), (u1, v))
gothic = lambda at, sill, wide, spring, lights=1, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, **k)

for s in (1, -1):
    # The clerestory, almost all glass, under a pierced parapet.
    a, b = sides(W, E, s * IN)
    S.wall(a, b, AISLE, EAVES, [gothic(abs(q - a[0]), 21.6, 3.3, 7.2, 4, bar=0.17) for q in mids], strings=[(21.0, 0.26, 0.18), (EAVES - 0.45, 0.4, 0.3)], deep=0.8)
    S.parapet(a, b, EAVES, EAVES + 1.1)
    # The aisles, with their own tall windows.
    a, b = sides(W, E, s * OUT)
    S.wall(a, b, FOOT, AISLE, [gothic(abs(q - a[0]), 5.2, 2.9, 6.2, 3, bar=0.16) for q in mids], strings=[(1.2, 0.4, 0.28), (4.6, 0.28, 0.2), (AISLE - 0.4, 0.34, 0.26)], deep=0.8)
    S.parapet(a, b, AISLE, AISLE + 1.0)
    S.lean(a, b, OUT - IN, AISLE + 0.1, 20.2, "slate")
    for k in range(BAYS + 1):
        u = W + step * k
        S.buttress((u, s * OUT), (0, s), [(2.6, 5.6), (2.0, 13.4), (1.5, 22.4)], 1.3)
        S.block("ashlar", u - 0.65, min(s * (OUT - 0.6), s * (OUT + 1.5)), u + 0.65, max(s * (OUT - 0.6), s * (OUT + 1.5)), AISLE, 24.6)
        S.pinnacle(u, s * (OUT + 0.45), 24.6, 31.2, 0.72)
        S.flyer((u, s * (OUT - 0.4), 23.6), (u, s * (IN + 0.1), 30.4), 0.7, 0.8, 2.0)
        S.buttress((u, s * IN), (0, s), [(0.55, EAVES - 0.8)], 0.95)
        S.pinnacle(u, s * (IN + 0.25), EAVES, EAVES + 3.6, 0.36)
S.ridge((W, 0), (E, 0), IN - 0.2, EAVES + 0.1, RIDGE)

# The apse: five tall bays between deep buttresses.
R = 6.9
rim = [(E + R * math.sin(math.radians(t)) * 1.35, -R * math.cos(math.radians(t))) for t in range(0, 181, 30)]
for k, (a, b) in enumerate(zip(rim, rim[1:])):
    long = math.dist(a, b)
    S.wall(a, b, FOOT, EAVES, [gothic(long / 2, 4.8, long * 0.62, 7.4, 2, bar=0.16), gothic(long / 2, 18.2, long * 0.62, 10.6, 2, bar=0.16)], strings=[(1.2, 0.4, 0.28), (16.4, 0.3, 0.22), (EAVES - 0.45, 0.4, 0.3)], deep=0.8)
    S.parapet(a, b, EAVES, EAVES + 1.1)
for u, v in rim:
    d = math.hypot((u - E) / 1.35, v) or 1
    o = ((u - E) / 1.35 / d, v / d)
    S.buttress((u, v), o, [(3.8, 9.0), (3.0, 19.0), (2.1, 30.0)], 1.25)
    S.pinnacle(u + o[0] * 1.2, v + o[1] * 1.2, 30.4, 37.6, 0.72)
for a, b in zip(rim, rim[1:]):
    S.tri("lead", (*a, EAVES + 0.1), (*b, EAVES + 0.1), (E, 0, RIDGE))

# The west front: a gable over the great rose, with a stair turret on each side, and the porch of three arches from 2022.
S.wall((W, IN + 0.6), (W, -IN - 0.6), FOOT, EAVES, [gothic(IN + 0.6 + x, 7.6, 2.2, 4.6, 2, bar=0.15) for x in (-3.6, 0, 3.6)], gable=RIDGE + 1.1, strings=[(6.8, 0.3, 0.22), (15.6, 0.34, 0.26)], deep=0.8)
S.wall((W + 0.9, -IN - 0.6), (W + 0.9, IN + 0.6), AISLE, EAVES, gable=RIDGE + 1.1)
for s in (1, -1):
    a, b = ((W, OUT), (W, IN + 0.6)) if s > 0 else ((W, -IN - 0.6), (W, -OUT))
    S.wall(a, b, FOOT, AISLE, [gothic(math.dist(a, b) / 2, 5.2, 2.2, 6.0, 2, bar=0.15)], gable=[(math.dist(a, b), AISLE + (0 if s < 0 else 4.4)), (0, AISLE + (4.4 if s < 0 else 0))], strings=[(1.2, 0.4, 0.28)], deep=0.8)
    S.prism("ashlar", [(W + 0.4 + 1.55 * math.cos(math.pi / 8 + math.pi / 4 * k), s * (IN + 0.9) + 1.55 * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)], FOOT, 35.6)
    S.pinnacle(W + 0.4, s * (IN + 0.9), 35.6, 41.4, 1.35, 8)
MID, ROSE = 24.6, 4.9
at = lambda r, t, u: (u, -r * math.sin(t), MID + r * math.cos(t))
N = 40
turn = lambda k: 2 * math.pi * k / N
for k in range(N):
    t, q = turn(k), turn(k + 1)
    S.tri("glass", at(0, 0, W - 0.06), at(ROSE, q, W - 0.06), at(ROSE, t, W - 0.06))
    for r0, r1, out in ((ROSE - 0.1, ROSE + 0.55, 0.42), (2.9, 3.12, 0.22), (1.0, 1.25, 0.26)):
        S.quad("ashlar", at(r0, t, W - out), at(r0, q, W - out), at(r1, q, W - out), at(r1, t, W - out))
        S.quad("ashlar", at(r1, t, W - out), at(r1, q, W - out), at(r1, q, W), at(r1, t, W))
        S.quad("ashlar", at(r0, q, W - out), at(r0, t, W - out), at(r0, t, W), at(r0, q, W))
for k in range(20):
    t = 2 * math.pi * k / 20
    r0, h = (1.15, 0.1) if k % 2 == 0 else (3.0, 0.075)
    e = lambda r, x: (W - 0.2, -(r * math.sin(t) + x * math.cos(t)), MID + r * math.cos(t) - x * math.sin(t))
    S.quad("ashlar", e(r0, -h), e(r0, h), e(ROSE, h), e(ROSE, -h))
P0 = W - 5.2
arches = [dict(at=x, sill=0.05, wide=2.7, spring=2.7, arch="point", glass="wood") for x in (2.4, 6.0, 9.6)]
S.wall((P0, 6.0), (P0, -6.0), FOOT, 6.6, arches, strings=[(6.2, 0.4, 0.26)], deep=1.2)
S.wall((W, 6.0), (P0, 6.0), FOOT, 6.6, strings=[(6.2, 0.4, 0.26)])
S.wall((P0, -6.0), (W, -6.0), FOOT, 6.6, strings=[(6.2, 0.4, 0.26)])
S.block("lead", P0, -6, W, 6, 6.5, 6.62)
S.write(sys.argv[1], TURN, COLORS)
