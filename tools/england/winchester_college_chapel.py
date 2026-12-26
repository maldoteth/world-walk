"""Winchester College Chapel, finished in 1395, with its tower and the hall in the same range. Plan, ridge, eaves and tower are measured in the national laser scan.

u runs east along the chapel, v runs north. Heights are above the courtyard.
"""
import math, sys
from gothic import Stone

TURN = -18.3
S = Stone()
COLORS = {"ashlar": "#c3b89f", "lead": "#a6a196", "stone": "#a39c8c"}
W, E, N, D, EAVES = -14.8, 45.2, 4.4, -8.4, 18.2
bays = 9
STEP = (E - W) / bays
MIDS = [W + STEP * (k + 0.5) for k in range(bays)]
M = (N + D) / 2


def big(at, wide, sill=5.0, spring=6.2, lights=3, **k):
    return dict(at=at, sill=sill, wide=wide, spring=spring, arch="low", lights=lights, transoms=[0.5], bar=0.17, **k)


for s, v in ((1, N), (-1, D)):
    a, b = ((E, v), (W, v)) if s > 0 else ((W, v), (E, v))
    # The courtyard side has only its upper windows, since the hall's stairs and the cloister lean on it.
    spots = [m for m in MIDS if not (s < 0 and 13.5 < m < 22.5)]
    S.wall(a, b, 0, EAVES, [big(abs(m - a[0]), 4.0) for m in spots], strings=[(0.9, 0.4, 0.24), (4.2, 0.26, 0.16), (EAVES - 0.5, 0.32, 0.24)], deep=0.75)
    S.parapet(a, b, EAVES, EAVES + 1.3, 0.45, notch=1.9)
    for k in range(bays + 1):
        u = W + STEP * k
        if s < 0 and 14 < u < 22:
            continue
        S.buttress((u, v), (0, s), [(2.4 if s < 0 else 1.5, 6.4), (1.5 if s < 0 else 1.0, 12.0), (0.7, 16.0)], 1.05)
        S.pinnacle(u, v - s * 0.1, EAVES + 1.1, EAVES + 4.0, 0.3)
S.ridge((W, M), (E, M), (N - D) / 2 - 0.2, EAVES + 0.2, 20.2)
for u, a, b in ((W, (W, N), (W, D)), (E, (E, D), (E, N))):
    long = N - D
    S.wall(a, b, 0, EAVES + 0.6, [big(long / 2, 7.4, 4.6, 7.6, 7, major=0)], gable=21.4, strings=[(0.9, 0.4, 0.24), (3.8, 0.26, 0.16)], deep=0.85)
    t = 1 if u == W else -1
    for p, q in ((D, M), (M, N)):
        z = lambda v: 21.4 - (21.4 - EAVES - 0.6) * abs(v - M) / (long / 2)
        f = ((u + t * 0.6, p, z(p)), (u + t * 0.6, q, z(q)), (u - t * 0.12, q, z(q)), (u - t * 0.12, p, z(p)))
        S.quad("ashlar", *f)
        S.quad("ashlar", *f[::-1])
        g = ((u + t * 0.6, p, EAVES), (u + t * 0.6, p, z(p)), (u + t * 0.6, q, z(q)), (u + t * 0.6, q, EAVES))
        S.quad("ashlar", *g)
        S.quad("ashlar", *g[::-1])
    for v, out in ((N - 0.5, 1), (D + 0.5, -1)):
        S.buttress((u, v), (-t, 0), [(2.0, 6.4), (1.3, 12.0), (0.7, 16.0)], 1.05)
        S.pinnacle(u + t * 0.4, v, EAVES + 0.6, EAVES + 5.0, 0.42)
    S.pinnacle(u + t * 0.25, M, 20.8, 23.2, 0.2)
# The tower on the south side.
u0, u1, v0, v1, top = 14.9, 21.3, -14.9, -8.4, 31.0
for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
    long = math.dist(a, b)
    S.wall(a, b, 0, top, [dict(at=long / 2, sill=22.6, wide=2.9, spring=3.4, arch="low", lights=2, bar=0.2, glass="wood", transoms=[0.5]), dict(at=long / 2, sill=13.4, wide=1.9, spring=2.4, arch="low", lights=2, bar=0.15), dict(at=long / 2, sill=4.0, wide=1.9, spring=3.0, arch="low", lights=2, bar=0.15)],
           strings=[(0.9, 0.4, 0.24), (10.8, 0.3, 0.2), (20.8, 0.3, 0.2), (29.6, 0.34, 0.26)], deep=0.7)
    S.parapet(a, b, top, top + 1.4, 0.45, pierced=True)
for u, su in ((u0, -1), (u1, 1)):
    for v, sv in ((v0, -1), (v1, 1)):
        S.buttress((u - su * 0.6, v), (0, sv), [(1.3, 11.0), (0.9, 21.0), (0.5, 28.8)], 1.1)
        S.buttress((u, v - sv * 0.6), (su, 0), [(1.3, 11.0), (0.9, 21.0), (0.5, 28.8)], 1.1)
        ring = lambda r: [(u + r * math.cos(math.pi / 8 + math.pi / 4 * k), v + r * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
        S.prism("ashlar", ring(0.85), 26, top + 2.3)
        S.cone("ashlar", ring(0.95), top + 2.3, (u, v, top + 5.6))
        S.pinnacle(u, v, top + 5.0, top + 6.3, 0.12)
S.block("lead", u0 + 0.3, v0 + 0.3, u1 - 0.3, v1 - 0.3, top - 0.1, top + 0.2)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
