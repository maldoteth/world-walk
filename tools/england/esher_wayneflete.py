"""Wayneflete's Tower in Esher, the gatehouse of a bishop's palace of about 1470: three floors of brick with a turret of four floors on every corner.
The plan and the heights are measured in the national laser scan. The turrets, the battlements, the ogee windows, the quatrefoils and the porch follow its entry on the National Heritage List, 1286940. Which side the porch is on is a guess.

u runs roughly east, v roughly north. Heights are above the lawn.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -8
S = Stone()
COLORS = {"brick": "#8f4a37", "blue": "#5b4a50", "ashlar": "#cfc3a6", "lead": "#868c90", "wood": "#4b3a2b", "glass": "#35414a"}
FOOT, TOP, TALL, HU, HV, R = -1.5, 13.4, 16.0, 4.35, 4.0, 1.75
ogee = lambda at, sill, wide, tall, **k: {**dict(at=at, sill=sill, wide=wide, spring=tall, arch="point", lights=2, bar=0.12), **k}
corners = [(-HU, -HV), (HU, -HV), (HU, HV), (-HU, HV)]


def diaper(a, b, low, high, step=1.5):
    """Lozenges of dark blue bricks on a wall."""
    a, b = np.array(a, float), np.array(b, float)
    long = float(np.hypot(*(b - a)))
    d = (b - a) / long
    n = np.array([d[1], -d[0]]) * 0.012
    put = lambda x, z: (*(a + d * x + n), z)
    many = max(1, round(long / step))
    w = long / many
    for i in range(many):
        for j in range(int((high - low) / (w * 1.3))):
            x, z = w * (i + 0.5), low + w * 1.3 * (j + 0.5)
            h, t, q = w * 0.5, w * 0.65, 0.13
            for p, r in (((x - h, z), (x, z + t)), ((x, z + t), (x + h, z)), ((x + h, z), (x, z - t)), ((x, z - t), (x - h, z))):
                in_ = lambda s: (x + (s[0] - x) * (1 - q), z + (s[1] - z) * (1 - q))
                S.quad("blue", *(put(*c) for c in (r, p, in_(p), in_(r))))


for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
    long = math.dist(a, b)
    holes = [ogee(long / 2 + x, z, 1.05, 1.5) for z in (5.4, 9.6) for x in (-1.5, 1.5)]
    holes.append(dict(at=long / 2, sill=0.05, wide=1.6, spring=2.0, arch="point", door=True) if k == 1 else ogee(long / 2, 1.2, 1.3, 1.7))
    S.wall(a, b, FOOT, TOP, holes, kind="brick", strings=[(0.6, 0.3, 0.2), (4.5, 0.26, 0.18), (8.7, 0.26, 0.18), (12.7, 0.26, 0.18)], deep=0.4)
    S.parapet(a, b, TOP, TOP + 1.15, 0.45, notch=1.3, kind="ashlar")
S.prism("lead", corners, TOP - 0.4, TOP)
for u, v in corners:
    m = 8
    ring = [(u + R * math.cos(math.pi / 8 + 2 * math.pi * j / m), v + R * math.sin(math.pi / 8 + 2 * math.pi * j / m)) for j in range(m)]
    for j in range(m):
        a, b = ring[j], ring[(j + 1) % m]
        long = math.dist(a, b)
        mid = ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - v)
        outer = mid[0] * u > -0.5 and mid[1] * v > -0.5
        holes = [ogee(long / 2, z, 0.62, 1.2, lights=1) for z in (1.4, 5.6, 9.8)] if outer and j % 2 == 0 else []
        S.wall(a, b, FOOT, TALL, holes, kind="brick", strings=[(0.6, 0.3, 0.2), (4.5, 0.26, 0.18), (8.7, 0.26, 0.18), (12.7, 0.26, 0.18), (15.6, 0.34, 0.24)], deep=0.3)
        if outer:
            if j % 2:
                diaper(a, b, 0.9, 12.4, 1.3)
            # The four-lobed windows of the top floor.
            n = (mid[0] / math.hypot(*mid), mid[1] / math.hypot(*mid))
            t = (-n[1], n[0])
            spot = lambda x, z, o: (u + mid[0] + n[0] * o + t[0] * x, v + mid[1] + n[1] * o + t[1] * x, z)
            for q, kind, o in ((0.34, "ashlar", 0.05), (0.24, "glass", 0.08)):
                for cx, cz in ((0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2)):
                    rim = [spot(cx + q * math.cos(i * math.pi / 5), 14.3 + cz + q * math.sin(i * math.pi / 5), o) for i in range(10)]
                    for i in range(1, 9):
                        S.tri(kind, rim[0], rim[i], rim[i + 1])
        S.parapet(a, b, TALL, TALL + (1.1 if j % 2 else 0.55), 0.35, kind="ashlar")
    S.prism("lead", ring, TALL - 0.4, TALL)
# The porch, with its steep gable.
u = HU + 1.5
S.wall((u, -1.5), (u, 1.5), FOOT, 3.0, [dict(at=1.5, sill=0.05, wide=1.7, spring=1.9, arch="point", glass="wood", bar=0.1)], kind="ashlar", gable=5.4, deep=0.8)
for s in (1, -1):
    a, b = ((HU, -1.5), (u, -1.5)) if s < 0 else ((u, 1.5), (HU, 1.5))
    S.wall(a, b, FOOT, 3.0, kind="ashlar")
    S.quad("lead", *((HU, s * 1.5, 3.0), (u, s * 1.5, 3.0), (u, 0, 5.4), (HU, 0, 5.4))[::-s])
S.pinnacle(u - 0.1, 0, 5.2, 6.6, 0.16)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
