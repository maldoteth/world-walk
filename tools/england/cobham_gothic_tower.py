"""The Gothic Tower on the far edge of Painshill Park, Cobham, from the 1760s: four floors of brick with pointed windows, battlements on a row of small brick arches, and a round stair turret with a slate spire on its north corner.
Its height, its direction and the place of the turret are measured in the national laser scan. The four stages, the brick bands, the two-light windows and the turret's own battlements follow its entry on the National Heritage List, 1191694, and openly licensed photos.

u runs along the front, v to the back. Heights are above the ground beside the door.
"""
import math, sys
from gothic import Stone

TURN, HALF, EAVES = -33, 3.1, 16.9
S = Stone()
COLORS = {"brick": "#a86a4c", "band": "#92583f", "ashlar": "#cfc0a2", "paint": "#efede6", "slate": "#5c5a62", "lead": "#a3a5a4", "wood": "#e9e6dc", "gold": "#c39a45", "glass": "#3b4650", "plank": "#7d6b58"}
C = [(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]
FLOORS = [4.0, 7.95, 11.8]
TOP, R, AT = 19.1, 1.72, (-HALF + 0.5, HALF - 0.5)


def light(at, sill, wide, tall):
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="point", lights=2, bar=0.09, stone="paint", hood=False)


for k in range(4):
    a, b = C[k], C[(k + 1) % 4]
    mid = HALF
    holes = [light(mid, 1.65, 0.85, 1.1), light(mid, 5.35, 0.85, 1.1), light(mid, 9.25, 0.85, 1.1), light(mid, 13.1, 1.15, 1.85)]
    if k == 3:
        holes[0] = dict(at=mid, sill=0.05, wide=1.0, spring=1.75, arch="point", door=True, stone="paint", hood=False)
    S.wall(a, b, -1.5, EAVES, holes, kind="brick", deep=0.3)
    # Every opening has an arch of darker brick, and every floor a double band of it.
    d = ((b[0] - a[0]) / (2 * HALF), (b[1] - a[1]) / (2 * HALF))
    n = (d[1], -d[0])
    for z in FLOORS:
        for low, out in ((z, 0.07), (z + 0.2, 0.13)):
            p = [(a[0] - d[0] * out, a[1] - d[1] * out), (b[0] + d[0] * out, b[1] + d[1] * out)]
            S.prism("band", [(p[0][0] + n[0] * out, p[0][1] + n[1] * out), (p[1][0] + n[0] * out, p[1][1] + n[1] * out), (p[1][0] - n[0] * 0.1, p[1][1] - n[1] * 0.1), (p[0][0] - n[0] * 0.1, p[0][1] - n[1] * 0.1)], low, low + 0.13, bottom=True)
        for i in range(24):
            t = (i + 0.5) / 24 * 2 * HALF
            q = lambda s, o: (a[0] + d[0] * (t + s) + n[0] * o, a[1] + d[1] * (t + s) + n[1] * o)
            S.prism("band", [q(-0.06, 0.1), q(0.06, 0.1), q(0.06, -0.05), q(-0.06, -0.05)], z + 0.12, z + 0.21)
    # The row of small arches that carries the battlements.
    for i in range(12):
        t = (i + 0.5) / 12 * 2 * HALF
        q = lambda s, o: (a[0] + d[0] * (t + s) + n[0] * o, a[1] + d[1] * (t + s) + n[1] * o)
        S.cone("band", [q(-0.17, 0.3), q(0.17, 0.3), q(0.17, -0.05), q(-0.17, -0.05)], EAVES + 0.15, (*q(0, 0.02), EAVES - 0.42))
        for x, y in (((q(-0.17, 0.3)), q(0.17, 0.3)),):
            S.tri("band", (*q(0, 0.02), EAVES - 0.42), (*y, EAVES + 0.15), (*x, EAVES + 0.15))
o = HALF + 0.3
D = [(-o, -o), (o, -o), (o, o), (-o, o)]
S.prism("brick", D, EAVES + 0.15, EAVES + 0.95, bottom=True)
for k in range(4):
    a, b = D[k], D[(k + 1) % 4]
    S.parapet(a, b, EAVES + 0.95, TOP, 0.45, notch=1.05, kind="brick")
    d = ((b[0] - a[0]) / (2 * o), (b[1] - a[1]) / (2 * o))
    n = (d[1], -d[0])
    m = round(2 * o / 1.05)
    for i in range(m):
        q = lambda s, w: (a[0] + d[0] * s + n[0] * w, a[1] + d[1] * s + n[1] * w)
        u0, u1 = 2 * o * (i + 0.19) / m, 2 * o * (i + 0.81) / m
        S.prism("ashlar", [q(u0, 0.17), q(u1, 0.17), q(u1, -0.38), q(u0, -0.38)], TOP - 0.02, TOP + 0.12, bottom=True)
# The stair turret.
S.turned([(R, -1.5), (R, TOP + 0.6), (R + 0.08, TOP + 0.7), (R + 0.08, TOP + 0.85), (R + 0.28, TOP + 1.25), (R + 0.28, TOP + 1.95), (R - 0.05, TOP + 1.95), (R - 0.05, TOP + 1.7), (0, TOP + 1.75)], "brick", 24, AT)
for z in FLOORS:
    S.turned([(R, z), (R + 0.12, z + 0.05), (R + 0.12, z + 0.3), (R, z + 0.34)], "band", 24, AT)
for i in range(16):
    t0, t1 = 2 * math.pi * (i + 0.2) / 16 * 1.0, 2 * math.pi * (i + 0.8) / 16
    if i % 2:
        continue
    t0, t1 = 2 * math.pi * (i - 0.1) / 16, 2 * math.pi * (i + 1.1) / 16
    q = lambda t, r: (AT[0] + r * math.cos(t), AT[1] + r * math.sin(t))
    piece = [q(t0, R + 0.28), q((t0 + t1) / 2, R + 0.29), q(t1, R + 0.28), q(t1, R - 0.05), q(t0, R - 0.05)]
    S.prism("brick", piece, TOP + 1.9, TOP + 2.45)
    S.prism("ashlar", [q(t0 - 0.02, R + 0.34), q((t0 + t1) / 2, R + 0.35), q(t1 + 0.02, R + 0.34), q(t1 + 0.02, R - 0.1), q(t0 - 0.02, R - 0.1)], TOP + 2.45, TOP + 2.56, bottom=True)
six = [(AT[0] + 1.5 * math.cos(math.pi / 4 * k), AT[1] + 1.5 * math.sin(math.pi / 4 * k)) for k in range(8)]
tip = TOP + 5.3
S.cone("slate", six, TOP + 1.75, (*AT, tip))
for u, v in six:
    # Lead over the eight edges of the spire.
    d = (u - AT[0], v - AT[1])
    side = (-d[1] / 1.5 * 0.07, d[0] / 1.5 * 0.07)
    e = lambda s, t, up: (AT[0] + d[0] * (1 - t) * 1.03 + side[0] * s, AT[1] + d[1] * (1 - t) * 1.03 + side[1] * s, TOP + 1.77 + (tip - TOP - 1.75) * t + up)
    S.quad("lead", e(-1, 0, 0.02), e(1, 0, 0.02), e(1, 1, 0.02), e(-1, 1, 0.02))
S.turned([(0.16, tip - 0.35), (0.12, tip - 0.05), (0.27, tip + 0.18), (0.27, tip + 0.3), (0.1, tip + 0.5), (0.035, tip + 0.6), (0.03, tip + 1.9), (0, tip + 1.9)], "lead", 12, AT)
from shapely.geometry import Polygon
from shapely.affinity import translate
S.cutout("gold", (AT[0] - 0.6, AT[1]), (AT[0] + 0.6, AT[1]), translate(Polygon([(0.0, 0.12), (0.6, 0), (1.1, 0.05), (0.95, 0.2), (1.1, 0.38), (0.6, 0.34)]), 0, tip + 1.35), 0.04)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
