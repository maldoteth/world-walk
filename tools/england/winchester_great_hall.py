"""The Great Hall of Winchester Castle, built from 1222. Plan, ridge and eaves are measured in the national laser scan, and the roof's tiles and lead in the aerial photo.

u runs east along the hall from its middle, v runs north. Heights are above the courtyard.
"""
import sys
from gothic import Stone

TURN = -3.2
S = Stone()
F, T = "stone", "slate"
COLORS = {"stone": "#a7a091", "ashlar": "#c6bba3", "slate": "#6e5348", "lead": "#aba69b"}
W, E, H, EAVES = -18.3, 18.0, 9.6, 9.7
STEP = (E - W) / 5
MIDS = [W + STEP * (k + 0.5) for k in range(5)]

for s in (1, -1):
    a, b = ((E, s * H), (W, s * H)) if s > 0 else ((W, s * H), (E, s * H))
    # Two tall lights under a round one in each bay. The middle one on the courtyard side is the door.
    window = dict(sill=3.4, wide=2.4, spring=3.7, arch="point", lights=2, transoms=[0.5], bar=0.24, panels=False)
    openings = [dict(at=abs(m - a[0]), **window) for m in MIDS if not (s > 0 and m == MIDS[2])]
    if s > 0:
        openings.append(dict(at=abs(MIDS[2] - a[0]), sill=0.05, wide=2.3, spring=2.6, arch="point", door=True))
        openings.append(dict(at=abs(MIDS[2] - a[0]), sill=5.6, wide=1.8, spring=1.9, arch="point", lights=2, bar=0.18, panels=False))
    S.wall(a, b, -1.6, EAVES, openings, kind=F, deep=0.95, strings=[(0.7, 0.35, 0.2), (3.1, 0.24, 0.14), (EAVES - 0.35, 0.3, 0.2)])
    S.parapet(a, b, EAVES, EAVES + 0.75, 0.5)
    for k in range(6):
        u = min(max(W + STEP * k, W + 0.7), E - 0.7)
        S.buttress((u, s * H), (0, s), [(1.35, 4.4), (0.8, 8.2)], 1.3)
    S.lean(a, b, 4.4, EAVES + 0.15, 12.3)
    # The steep tiled roof, in courses.
    n = 22
    for k in range(n):
        y0, y1, z0, z1 = 5.3 - 5.3 * k / n, 5.3 - 5.3 * (k + 1) / n, 12.2 + 6.0 * k / n, 12.2 + 6.0 * (k + 1) / n
        p = ((W + 0.5, s * y0, z0 + 0.05), (E - 0.5, s * y0, z0 + 0.05), (E - 0.5, s * y1, z1), (W + 0.5, s * y1, z1))
        q = ((W + 0.5, s * y0, z0 - 0.02), (E - 0.5, s * y0, z0 - 0.02), (E - 0.5, s * y0, z0 + 0.05), (W + 0.5, s * y0, z0 + 0.05))
        for f in (p, q):
            S.quad(T, *(f if s < 0 else f[::-1]))
S.block(T, W + 0.5, -0.16, E - 0.5, 0.16, 18.1, 18.35)
crown = [(2 * H, EAVES + 0.6), (H + 5.3, 12.7), (H, 18.9), (H - 5.3, 12.7), (0, EAVES + 0.6)]
light = lambda at, sill, wide, spring, n=2: dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=n, bar=0.17, panels=False)
S.wall((W, H), (W, -H), -1.6, EAVES, [light(H, 11.4, 2.0, 2.0), light(H - 5.6, 4.0, 1.6, 2.6), light(H + 5.6, 4.0, 1.6, 2.6)], kind=F, gable=crown, deep=0.9, strings=[(0.7, 0.35, 0.2), (10.3, 0.26, 0.16)])
S.wall((E, -H), (E, H), -1.6, EAVES, [light(H, 11.4, 2.0, 2.0), dict(at=H, sill=0.05, wide=2.6, spring=2.8, arch="point", door=True)], kind=F, gable=crown, deep=0.9, strings=[(0.7, 0.35, 0.2), (10.3, 0.26, 0.16)])
for u, t in ((W, 1), (E, -1)):
    c = [(H, EAVES + 0.6), (5.3, 12.7), (0, 18.9), (-5.3, 12.7), (-H, EAVES + 0.6)]
    for (v0, z0), (v1, z1) in zip(c, c[1:]):
        # The back of each gable, and the coping on it.
        for f, k in (((((u + t * 0.6, v0, 9), (u + t * 0.6, v0, z0), (u + t * 0.6, v1, z1), (u + t * 0.6, v1, 9))), F), (((u - t * 0.12, v0, z0), (u - t * 0.12, v1, z1), (u + t * 0.65, v1, z1), (u + t * 0.65, v0, z0)), "ashlar")):
            S.quad(k, *f)
            S.quad(k, *f[::-1])
    for s in (1, -1):
        S.buttress((u, s * (H - 0.7)), (-t, 0), [(1.3, 4.4), (0.8, 8.2)], 1.3)
        S.pinnacle(u + t * 0.3, s * (H - 0.4), EAVES + 0.6, EAVES + 2.6, 0.34)
    S.pinnacle(u + t * 0.27, 0, 18.7, 20.3, 0.16)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
