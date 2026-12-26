"""The old water tower in New Milton, built around 1900: eight sides of orange brick with battlements, and a round stair turret on its west side.
The plan, the turret and the heights are measured in the national laser scan. The floors, the pairs of windows and the buttresses follow its entry on the National Heritage List, 1274943.

u runs east, v runs north. Heights are above the ground beside it.
"""
import math, sys
from gothic import Stone

S = Stone()
COLORS = {"brick": "#9d6149", "stone": "#b9a88c", "lead": "#7f868b", "wood": "#4b3a2b", "glass": "#33404a", "paint": "#e9e6dd"}
FOOT, TOP, R = -1.5, 24.9, 7.3
corner = lambda k, r=R: (r * math.cos(math.radians(45 * k)), r * math.sin(math.radians(45 * k)))
pane = lambda at, sill, wide, tall, **k: dict(at=at, sill=sill, wide=wide, spring=tall, arch="low", lights=2, sash=4, bar=0.08, stone="paint", hood=False, **k)
for k in range(8):
    a, b = corner(k), corner(k + 1)
    long = math.dist(a, b)
    d, n = ((b[0] - a[0]) / long, (b[1] - a[1]) / long), ((b[1] - a[1]) / long, (a[0] - b[0]) / long)
    pairs = [(long / 2 + s * 1.05, sill, 0.95, tall) for sill, tall in ((8.4, 1.9), (14.0, 1.9)) for s in (-1, 1)] + [(long / 2 + s * 1.35, 19.2, 0.8, 1.5) for s in (-1, 0, 1)]
    ground = [dict(at=long / 2, sill=0.1, wide=1.7, spring=2.5, arch="low", door=True, stone="brick", hood=False)] if k == 6 else [(long / 2 + s * 1.05, 2.4, 0.95, 1.9) for s in (-1, 1)]
    holes = [w if isinstance(w, dict) else pane(*w) for w in ground + pairs]
    S.wall(a, b, FOOT, TOP, holes, kind="brick", strings=[(0.9, 0.3, 0.2), (6.6, 0.34, 0.2), (12.2, 0.22, 0.12), (17.8, 0.22, 0.12)], deep=0.45)
    # Brick drips over the windows.
    put = lambda x, o, z: (a[0] + d[0] * x + n[0] * o, a[1] + d[1] * x + n[1] * o, z)
    for w in holes:
        z, h = w["sill"] + w["spring"] + w["wide"] * 0.3, w["wide"] / 2 + 0.18
        for x0, x1, z0, z1 in ((w["at"] - h, w["at"] + h, z, z + 0.2), (w["at"] - h, w["at"] - h + 0.14, z - 0.55, z), (w["at"] + h - 0.14, w["at"] + h, z - 0.55, z)):
            S.prism("brick", [put(x0, -0.05, 0)[:2], put(x1, -0.05, 0)[:2], put(x1, 0.13, 0)[:2], put(x0, 0.13, 0)[:2]], z0, z1, bottom=True)
    # The battlements stand out on small brackets.
    c, e = corner(k, R + 0.42), corner(k + 1, R + 0.42)
    many = round(long / 0.72)
    for i in range(many):
        x = long * (i + 0.5) / many
        S.prism("brick", [put(x - 0.17, 0, 0)[:2], put(x + 0.17, 0, 0)[:2], put(x + 0.17, 0.4, 0)[:2], put(x - 0.17, 0.4, 0)[:2]], TOP - 1.15, TOP - 0.45, bottom=True)
    S.wall(c, e, TOP - 0.45, TOP + 0.1, kind="brick")
    S.quad("brick", (*b, TOP - 0.45), (*a, TOP - 0.45), (*c, TOP - 0.45), (*e, TOP - 0.45))
    S.parapet(c, e, TOP, TOP + 1.25, 0.4, notch=1.25, kind="brick")
    # A slim buttress on every corner, from the band over the ground floor to the top.
    o = corner(k, 1.0)
    t = (-o[1] * 0.42, o[0] * 0.42)
    for z0, z1, out in ((FOOT, 6.6, 0.5), (6.6, TOP - 0.4, 0.32)):
        p = corner(k, R - 0.3)
        q = corner(k, R + out)
        S.prism("brick", [(p[0] - t[0], p[1] - t[1]), (q[0] - t[0], q[1] - t[1]), (q[0] + t[0], q[1] + t[1]), (p[0] + t[0], p[1] + t[1])], z0, z1)
S.prism("lead", [corner(k, R + 0.1) for k in range(8)], TOP - 0.4, TOP + 0.05)
# The cover of the tank.
S.turned([(4.6, TOP), (4.6, TOP + 1.2), (0, TOP + 1.7)], "lead", 24)
# The stair turret.
m, r, at = 16, 1.75, (-R - 0.55, 0.1)
ring = [(at[0] + r * math.cos(2 * math.pi * j / m), at[1] + r * math.sin(2 * math.pi * j / m)) for j in range(m)]
for j in range(m):
    a, b = ring[j], ring[(j + 1) % m]
    S.wall(a, b, FOOT, 28.2, [dict(at=math.dist(a, b) / 2, sill=z, wide=0.24, spring=1.1, arch="flat", hood=False, stone="brick") for z in (3, 8.6, 14.2, 19.8, 25.6)] if j in (4, 8, 11) else [], kind="brick", strings=[(6.6, 0.34, 0.2), (27.4, 0.3, 0.2)], deep=0.3)
    S.parapet(a, b, 28.2, 29.4 if j % 2 else 28.7, 0.3, kind="brick")
S.prism("lead", ring, 27.8, 28.2)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
