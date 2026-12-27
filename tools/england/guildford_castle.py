"""Guildford Castle: the great tower on the side of its mound, from the 1130s. Its plan, walls and every height come from the national laser scan.
Buttresses, windows and doors stand where the national list of historic buildings puts them.

u runs along the south side toward the east, v toward the north, both from the middle of the tower. Heights are above the ground there.
"""
import math, sys
from shapely.geometry import LineString
from shapely.ops import unary_union
from gothic import Stone, opening

S = Stone()
COLORS = {"stone": "#aa9a7d", "stone dark": "#94836a", "ashlar": "#cbbfa5", "brick": "#9c5a42", "lead": "#8f9091", "wood": "#6a5139", "glass": "#2c3135"}
FOOT, WALK, FLOOR = -4.6, 16.0, 12.2
EAST, NORTH, THICK = 7.0, 6.55, 2.2
CORNERS = [(-EAST, -NORTH), (EAST, -NORTH), (EAST, NORTH), (-EAST, NORTH)]
# The mound falls away under the east side, so the sloping foot of each wall ends at its own height: south, east, north, west.
PLINTH = [2.7, 0.9, 1.9, 3.2]


def pair(at, sill, spring=1.25, open=True):
    """Two narrow round arches side by side."""
    return [dict(at=at + s * 0.5, sill=sill, wide=0.72, spring=spring, arch="round", hood=False, **({"through": THICK} if open else {})) for s in (-1, 1)]


slit = lambda at, sill, tall=1.1: dict(at=at, sill=sill, wide=0.24, spring=tall, arch="round", hood=False)
W, D = 2 * EAST, 2 * NORTH
# Along each side from its left end, as seen from outside. Openings in the middle go through the buttress there.
SIDES = [
    # South: the brick window of the 1500s, a deep round arch over it on the right, and a pair at the top.
    ([dict(at=4.1, sill=6.2, wide=2.1, spring=1.5, arch="flat", lights=3, bar=0.16, stone="brick"), dict(at=10.0, sill=8.6, wide=1.3, spring=1.7, arch="round"), slit(3.6, 3.3)], pair(W / 2, 13.0)),
    # East: a pair on each floor, in the buttress.
    ([*pair(D / 2, 6.6, 1.6, False), slit(3.4, 2.2)], pair(D / 2, 13.0)),
    # North: slits below, a dressed arch in the middle and a pair at the top.
    ([slit(3.6, 2.6), slit(10.6, 3.4), slit(8.9, 5.2), dict(at=10.1, sill=7.4, wide=1.25, spring=1.7, arch="round")], pair(4.0, 13.0)),
    # West: the first door, high above the court and long blocked, and the one that people use today.
    ([dict(at=9.3, sill=5.0, wide=1.35, spring=2.2, arch="point", door=True), dict(at=5.0, sill=1.5, wide=1.3, spring=2.0, arch="round", door=True), slit(3.2, 8.4)], pair(4.2, 13.0)),
]
for k, (holes, top) in enumerate(SIDES):
    a, b = CORNERS[k], CORNERS[(k + 1) % 4]
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    put = lambda p, back=0.0: (a[0] + d[0] * p[0] - n[0] * back, a[1] + d[1] * p[0] - n[1] * back, p[1])
    S.wall(a, b, FOOT, WALK, [*holes, *top], kind="stone", deep=0.9)
    # Slanting foot.
    p = PLINTH[k]
    S.quad("ashlar", put((-0.55, FOOT), -0.55), put((long + 0.55, FOOT), -0.55), put((long + 0.55, p - 0.9), -0.55), put((-0.55, p - 0.9), -0.55))
    S.quad("ashlar", put((-0.55, p - 0.9), -0.55), put((long + 0.55, p - 0.9), -0.55), put((long, p), 0), put((0, p), 0))
    # Flat buttresses of dressed stone at both ends and in the middle. The one on the west has mostly gone.
    for x0, x1 in [(-0.32, 2.0), (long - 2.0, long + 0.32), (long / 2 - 1.15, long / 2 + 1.15)]:
        middle = x0 > 2.5 and x1 < long - 2.5
        high = 6.0 if middle and k == 3 else WALK
        cuts = [(FOOT, high)]
        if middle and k < 2:
            # Left open where the paired arches are.
            cuts = [(FOOT, 6.4), (9.0, 12.8), (14.9, WALK)] if k == 1 else [(FOOT, 12.8), (14.9, WALK)]
        for lo, hi in cuts:
            S.prism("ashlar", [put((x, 0), y)[:2] for x, y in ((x0, -0.32), (x1, -0.32), (x1, 0.05), (x0, 0.05))], lo, hi, bottom=lo > 0)
    # Bands of stones laid on a slant, like the bones of a herring.
    gaps = unary_union([opening(h) for h in [*holes, *top]]).buffer(0.25)
    for z in (4.6, 6.0, 10.9, 11.7):
        for x0, x1 in ((2.05, long / 2 - 1.2), (long / 2 + 1.2, long - 2.05)):
            left = LineString([(x0, z), (x1, z)]).difference(gaps)
            for l in getattr(left, "geoms", [left]):
                if l.length > 0.4:
                    (p0, _), (p1, _) = l.coords[0], l.coords[-1]
                    S.quad("stone dark", put((p0, z), -0.02), put((p1, z), -0.02), put((p1, z + 0.42), -0.02), put((p0, z + 0.42), -0.02))
    # The inner face over the floor of the top room, with the same openings, and the walk on the wall.
    S.wall(put((long - THICK, 0), THICK)[:2], put((THICK, 0), THICK)[:2], FLOOR - 0.2, WALK, [{**h, "at": long - THICK - h["at"], "through": 0.02} for h in top], kind="stone")
    S.quad("stone", put((0, WALK), 0), put((long, WALK), 0), put((long - THICK, WALK), THICK), put((THICK, WALK), THICK))
    # Battlements: three broad ones between the corners, worn to different heights.
    S.parapet(put((-0.2, 0))[:2], put((long + 0.2, 0))[:2], WALK - 0.02, WALK + 0.75, 0.6, kind="stone")
    for m, (x0, x1) in enumerate(((-0.2, 2.2), (3.2, 4.8), (long / 2 - 0.9, long / 2 + 0.9), (long - 4.8, long - 3.2), (long - 2.2, long + 0.2))):
        S.prism("stone", [put((x, 0), y)[:2] for x, y in ((x0, -0.12), (x1, -0.12), (x1, 0.48), (x0, 0.48))], WALK + 0.7, WALK + (1.65, 1.5, 1.7, 1.45, 1.65)[m] + (0.45 if k > 1 else 0))
S.block("lead", THICK - EAST - 0.05, THICK - NORTH - 0.05, EAST - THICK + 0.05, NORTH - THICK + 0.05, FLOOR - 0.3, FLOOR)
# The head of the stairs, in the corner to the north-west.
S.block("stone", -EAST + 0.4, NORTH - 2.4, -EAST + 4.6, NORTH - 0.4, WALK, WALK + 1.75)
S.block("lead", -EAST + 0.3, NORTH - 2.5, -EAST + 4.7, NORTH - 0.3, WALK + 1.75, WALK + 1.9)
# The privy that hangs from the south side on its brackets.
S.block("ashlar", 1.9, -NORTH - 0.95, 3.7, -NORTH + 0.05, 11.3, 14.2)
S.quad("ashlar", (1.9, -NORTH - 0.95, 14.2), (3.7, -NORTH - 0.95, 14.2), (3.7, -NORTH, 14.9), (1.9, -NORTH, 14.9))
for u in (2.0, 2.65, 3.3):
    S.beam("ashlar", (u + 0.15, -NORTH + 0.02, 10.5), (u + 0.15, -NORTH - 0.85, 11.3), 0.14, 0.28)
print(S.write(sys.argv[1], 11.0, COLORS), "triangles")
