"""St Thomas on the Bourne in Farnham: a church of brown Bargate stone with a tall nave, a gabled chapel on each side, a hall, and a low modern front with a glazed timber porch.
Every wing, roof and height is measured in the national laser scan. The windows, the bell stack and the porch follow openly licensed photographs on Wikimedia Commons.

u runs along the nave toward the altar, v runs across it to the north. Heights are above the gravel.
"""
import math, sys
from gothic import Stone
from homes import kit

TURN = 24
S = Stone()
COLORS = {"ashlar": "#a5916a", "stone": "#c3a78c", "roof tile": "#7f5240", "glass": "#343c44", "wood": "#7a4527", "timber": "#5d4a3a", "lead": "#8f9396", "paint": "#ded8c9", "brick": "#a5916a"}
FOOT = -1.0
house = kit(S, FOOT)[3]
lancet = lambda at, sill, tall=2.0, wide=0.75: dict(at=at, sill=sill, wide=wide, spring=tall, arch="point", hood=False)
three = lambda m, sill, tall=2.2, gap=1.15: [lancet(m - gap, sill, tall * 0.85), lancet(m, sill, tall), lancet(m + gap, sill, tall * 0.85)]
ring = lambda u0, v0, u1, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def gabled(u0, v0, u1, v1, eaves, top, **k):
    """A wing with a clay roof. s, e, n and w hold the windows of its walls."""
    names = "senw"
    house(ring(u0, v0, u1, v1), eaves, top, "ashlar", {names.index(x): (w, ()) for x, w in k.items()}, edge="", over=0.25)
    # Dressed copings on both gables.
    m, half = (v0 + v1) / 2, (v1 - v0) / 2
    for u, o in ((u0, -1), (u1, 1)):
        for a in (v0, v1):
            S.beam("stone", (u + o * 0.02, a, eaves + 0.25), (u + o * 0.02, m, top + 0.3), 0.2, 0.14)


def flat(plan, top, windows={}, kind="ashlar"):
    """A low wing with a flat roof behind a small wall."""
    for i, a in enumerate(plan):
        b = plan[(i + 1) % len(plan)]
        S.wall(a, b, FOOT, top, windows.get(i, []), kind=kind)
    S.prism("lead", plan, top - 0.4, top - 0.25)
    S.prism("stone", [(u, v) for u, v in plan], top - 0.02, top + 0.06, bottom=False)
    n = len(plan)
    import shapely
    inner = shapely.Polygon(plan).buffer(-0.35, join_style=2)
    S.prism("lead", list(inner.exterior.coords)[:-1], top + 0.0, top + 0.07)


# The nave.
gabled(-10.6, -5.4, 19.6, 5.2, 7.7, 14.0, e=three(5.3, 7.6, 2.6, 1.35), w=three(5.3, 8.2, 2.0),
       s=[lancet(x, 6.0, 0.9, 0.6) for x in (1.8, 4.0, 6.2, 8.4)] + [lancet(27, 3.5, 2.6)], n=[lancet(30.2 - x, 6.05, 0.9, 0.6) for x in (1.8, 4.0, 6.2, 8.4)] + [lancet(1.9, 3.6, 2.6)])
# The aisles, with the chapels that rise beside the chancel.
flat(ring(-10.6, -8.8, 0.6, -5.2), 5.6, {0: [lancet(x, 1.9, 1.5) for x in (1.6, 4.3, 7.0, 9.6)]})
flat(ring(-10.6, 5.0, 1.0, 8.0), 5.7, {2: [lancet(x, 1.9, 1.5) for x in (1.6, 4.3, 7.0, 9.6)]})
gabled(0.6, -10.2, 13.6, -4.6, 8.6, 11.9, e=three(2.8, 5.0, 2.0, 1.0), s=[lancet(x + d, 4.7, 1.9) for x in (3.2, 9.4) for d in (-0.6, 0.6)], w=[lancet(2.8, 7.4, 1.0)])
gabled(1.0, 4.4, 17.2, 8.9, 7.1, 9.5, e=[lancet(2.25, 3.6, 2.0)], n=[lancet(x, 3.0, 1.8) for x in (2.2, 5.6, 9.0, 12.4, 14.4)], w=[])
# The stack with the bell beside the chapel.
S.block("ashlar", 11.6, -11.2, 13.4, -10.0, FOOT, 13.0)
S.wall((11.6, -11.2), (13.4, -11.2), 13.0, 13.05, kind="ashlar", gable=14.0), S.wall((13.4, -10.0), (11.6, -10.0), 13.0, 13.05, kind="ashlar", gable=14.0)
for a, b in (((11.5, 13.0), (12.5, 14.05)), ((12.5, 14.05), (13.5, 13.0))):
    S.quad("stone", (a[0], -11.3, a[1] + 0.06), (b[0], -11.3, b[1] + 0.06), (b[0], -9.9, b[1] + 0.06), (a[0], -9.9, a[1] + 0.06))
# The hall and the low rooms that join it to the church.
flat([(6.6, -14.4), (18.8, -14.4), (18.8, -5.2), (13.6, -5.2), (13.6, -11.2), (6.6, -11.2)], 3.55, {1: [dict(at=x, sill=1.0, wide=1.5, spring=1.2, arch="flat", lights=3, sash=2, hood=False) for x in (2.4, 6.4)], 5: [lancet(1.6, 1.0, 1.2)]})
gabled(7.6, -20.8, 19.2, -14.2, 6.6, 10.4, w=three(3.3, 4.2, 1.8, 1.05), e=three(3.3, 4.2, 1.8, 1.05), s=[dict(at=x, sill=1.2, wide=1.6, spring=1.6, arch="flat", lights=3, sash=2, hood=False) for x in (2.2, 5.8, 9.4)])
# The modern front, one floor high, with lanterns on its roof.
flat([(-22.4, -21.6), (-10.4, -21.6), (-10.4, 6.9), (-22.4, 6.9)], 3.95,
     {0: [lancet(x, 0.9, 1.4) for x in (2, 4.6, 7.4, 10)], 1: [lancet(x, 0.9, 1.4) for x in (1.6, 3.4, 5.2, 7, 8.8, 10.6)], 2: [lancet(x, 0.9, 1.4) for x in (2.5, 6, 9.5)],
      3: [lancet(x, 0.9, 1.4) for x in (1.9, 2.9, 12.0, 13.0, 15.6, 16.6, 19.2, 20.2, 23.8, 24.8)]})
for v, r in ((-0.4, 3.0), (-12.4, 2.7)):
    eight = [(-16.4 + r * math.cos(math.pi / 8 + k * math.pi / 4), v + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    S.prism("glass", eight, 3.7, 4.5, top=False)
    for p in eight:
        S.block("wood", p[0] - 0.09, p[1] - 0.09, p[0] + 0.09, p[1] + 0.09, 3.7, 4.55)
    S.cone("lead", [(-16.4 + (u + 16.4) * 1.1, v + (w - v) * 1.1) for u, w in eight], 4.5, (-16.4, v, 5.75))
# The porch: posts and glass on eight sides.
r = 3.5
porch = [(-23.2 + r * math.cos(math.pi / 8 + k * math.pi / 4), -0.4 + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
S.prism("glass", porch, FOOT, 5.0, top=False)
for i, p in enumerate(porch):
    q = porch[(i + 1) % 8]
    S.block("wood", p[0] - 0.13, p[1] - 0.13, p[0] + 0.13, p[1] + 0.13, FOOT, 5.1)
    for z in (0.35, 2.35, 3.6, 4.95):
        S.beam("wood", (*p, z), (*q, z), 0.07, 0.1)
    for t in (1 / 3, 2 / 3):
        m = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        S.block("wood", m[0] - 0.06, m[1] - 0.06, m[0] + 0.06, m[1] + 0.06, FOOT, 5.0)
S.prism("wood", [(-23.2 + (u + 23.2) * 1.08, -0.4 + (v + 0.4) * 1.08) for u, v in porch], 5.0, 5.18, bottom=True)
S.cone("lead", [(-23.2 + (u + 23.2) * 1.05, -0.4 + (v + 0.4) * 1.05) for u, v in porch], 5.18, (-23.2, -0.4, 5.9))
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
