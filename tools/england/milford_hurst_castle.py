"""Hurst Castle, at the end of its long shingle spit: Henry VIII's round tower with three bastions from 1544, and the two long gun batteries that were added on both sides in the 1860s, with iron shields toward the sea and brick arches around the yards.
The plan is the outline on OpenStreetMap, checked against the laser scan of the Environment Agency, which also gives the heights of the tower, the roofs, the walls and the lookouts from the Second World War. The scan left out the two old harbor lights on the north wall, so their sizes come from openly licensed photos on Wikimedia Commons, like the shields, the arches and the colors.

u runs east and v north. Heights are above the sea until the last lines, which hang the castle from the middle of its west yard.
"""
import math, sys
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from gothic import Stone, polygons, triangles

S = Stone()
COLORS = {"ashlar": "#a7a194", "stone": "#989285", "concrete roof": "#a3a094", "concrete": "#b0aca1", "brick": "#8f5643", "metal shield": "#74483a", "metal": "#3b4147", "metal light": "#4a5056", "glass": "#2b3238", "wood": "#4b3a2d", "paint": "#ded9cd", "paint pole": "#e4e2dc"}
YARD = 3.3
OUTLINE = [(-80.0, -48.2), (40.5, -39.8), (43.5, -32.2), (47.0, -30.2), (53.5, -29.2), (56.5, -30.8), (68.5, -26.2), (75.5, -28.2), (137.5, 74.2), (141.0, 77.8), (148.5, 82.2), (159.0, 81.8), (163.5, 79.8), (167.5, 76.2), (174.0, 65.2), (175.5, 59.8), (176.5, 47.8), (176.0, 38.2), (174.0, 29.2), (171.0, 21.2), (139.0, -31.2), (132.0, -39.8), (120.5, -49.8), (107.5, -55.8), (87.5, -61.2), (81.5, -67.8), (81.5, -70.2), (78.5, -76.8), (75.0, -79.2), (67.5, -79.2), (62.0, -74.8), (61.0, -70.8), (-108.0, -82.8), (-126.5, -81.2), (-143.0, -76.8), (-156.0, -70.8), (-164.5, -65.2), (-174.5, -51.2), (-176.5, -43.8), (-176.5, -36.8), (-175.0, -31.2), (-171.5, -25.2), (-166.0, -20.2), (-161.5, -17.8), (-151.5, -16.2), (-146.5, -17.8)]
WEST = [(-80.5, -50.2), (-99.0, -41.2), (-102.0, -48.2), (-108.0, -45.8), (-123.0, -38.8), (-120.0, -32.2), (-125.5, -30.2), (-128.5, -36.2), (-137.0, -32.2), (-141.0, -40.2), (-143.5, -41.2), (-154.5, -36.8), (-155.5, -35.2), (-154.5, -31.2), (-158.5, -32.8), (-161.5, -37.2), (-161.0, -44.8), (-157.0, -50.8), (-153.5, -46.2), (-138.0, -56.8), (-140.5, -61.8), (-123.0, -66.8), (-111.0, -67.8), (-111.0, -64.2), (-96.0, -63.2), (-95.5, -67.2), (-68.5, -65.2), (-68.5, -61.6), (-59.5, -61.2), (-59.5, -64.8), (-46.5, -63.8), (-46.5, -60.2), (-37.5, -59.8), (-37.5, -63.2), (-17.5, -61.8), (-17.5, -58.3), (-8.0, -57.8), (-8.0, -60.8), (4.5, -60.2), (4.0, -56.2), (13.0, -55.8), (13.5, -59.2), (50.5, -57.2), (47.5, -52.2), (47.5, -49.8), (43.0, -49.8), (43.0, -52.8), (40.5, -55.8), (27.0, -56.2), (24.5, -53.8), (24.5, -50.8), (-14.5, -52.8), (-15.0, -45.8), (-17.0, -46.2), (-17.0, -49.8), (-29.0, -50.8), (-29.5, -46.8), (-44.0, -47.8), (-44.0, -53.2), (-50.0, -53.2), (-50.0, -48.2)]
EAST = [(132.0, 60.8), (117.5, 36.2), (120.5, 34.2), (117.5, 29.2), (114.5, 30.8), (113.5, 28.8), (117.5, 25.8), (110.5, 14.2), (108.0, 15.2), (102.0, 4.8), (104.5, 3.2), (99.5, -5.8), (97.5, -11.8), (101.0, -15.8), (95.5, -27.3), (97.0, -35.8), (97.0, -40.8), (96.0, -43.8), (113.5, -36.2), (115.5, -34.8), (113.0, -31.8), (119.0, -26.8), (121.5, -29.2), (125.5, -24.8), (135.0, -8.8), (132.0, -6.8), (132.0, -2.8), (135.5, 1.2), (140.0, -0.8), (143.0, 3.8), (139.0, 5.8), (139.0, 8.8), (143.0, 13.8), (147.5, 11.8), (157.5, 28.2), (159.0, 33.2), (153.5, 35.8), (155.0, 53.2), (161.0, 54.2), (159.0, 62.2), (157.0, 65.8), (149.5, 53.8), (147.0, 52.2), (144.5, 52.8)]
YARDS = [Polygon(WEST).buffer(0), Polygon(EAST).buffer(0)]
WHOLE = Polygon(OUTLINE)
FORT = WHOLE.difference(YARDS[0]).difference(YARDS[1])
REAR = shapely.union_all([LineString([(-146.5, -17.8), (-80, -48.2), (40.5, -39.8)]), LineString([(75.5, -28.2), (137.5, 74.2)])])
KEEP = (68.0, -48.0)
MOAT = Point(KEEP).buffer(14.6, 12)
RIM = WHOLE.exterior


def big(shape, least=2.0):
    return [p for p in polygons(shape.buffer(-0.12, join_style=2).buffer(0.12, join_style=2)) if p.area > least]


def port(at, wide=3.5):
    return dict(at=at, sill=4.7, wide=wide, spring=2.5, arch="flat", stone="ashlar", glass="metal shield", hood=False)


def arch(at, k):
    return dict(at=at, sill=YARD - 0.2, wide=3.5, spring=2.3, arch="round", stone="ashlar", glass="glass" if k % 4 else "wood")


def mass(shape, roof, guns=True, raise_by=0.0, thick=1.2, kind="ashlar", yard="brick", cover="concrete roof", low=-4.0):
    """One part of the fort: what each side looks like depends on whether it faces the sea, the land or a yard."""
    for p in big(shape):
        ring = list(shapely.geometry.polygon.orient(p).exterior.coords)
        assert not p.interiors, "cut this part in two"
        for a, b in zip(ring, ring[1:]):
            long, mid = math.dist(a, b), Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if long < 0.05:
                continue
            n = max(1, round(long / 7.2))
            spots = [long * (k + 0.5) / n for k in range(n)]
            if min(y.exterior.distance(mid) for y in YARDS) < 0.3:
                S.wall(a, b, low, roof, [arch(x, k) for k, x in enumerate(spots)] if long > 5.2 and roof > 8 else [dict(at=x, sill=YARD + 0.9, wide=1.1, spring=1.2, arch="low", stone="ashlar") for x in spots] if long > 3 else [], kind=yard, deep=0.7, strings=((roof - 0.2, 0.36, 0.14),))
            elif REAR.distance(mid) < 0.3:
                S.wall(a, b, low, roof, [dict(at=x, sill=5.6, wide=0.28, spring=1.1, arch="flat", stone="ashlar", hood=False) for x in spots], kind=kind, deep=0.5, strings=((roof - 0.25, 0.4, 0.16),))
            elif RIM.distance(mid) < 0.3:
                S.wall(a, b, low, roof + raise_by, [port(x) for x in spots] if guns and long > 4.6 else [], kind=kind, deep=0.45, strings=((roof - 0.9, 0.35, 0.18),))
            else:
                S.wall(a, b, low, roof, kind=kind)
        for t in triangles(p):
            t = t if shapely.LinearRing(t).is_ccw else t[::-1]
            S.tri(cover, *[(*q, roof) for q in t])
        if raise_by:
            for edge in big(p.intersection(RIM.difference(REAR.buffer(0.4)).buffer(thick, cap_style=2, join_style=2)), 0.5):
                S.prism(kind, edge.exterior.coords[:-1], roof - 0.1, roof + raise_by)


def rim_wall(shape, low, high, thick, kind="ashlar"):
    """A breastwork all around a bastion."""
    for p in big(shape):
        for part in big(p.difference(p.buffer(-thick, join_style=2)).difference(box(-1e3, -1e3, p.centroid.x, 1e3)), 0.2) + big(p.difference(p.buffer(-thick, join_style=2)).intersection(box(-1e3, -1e3, p.centroid.x, 1e3)), 0.2):
            S.prism(kind, part.exterior.coords[:-1], low, high)


def turned_box(at, long, wide, turn):
    return shapely.affinity.rotate(box(at[0] - long / 2, at[1] - wide / 2, at[0] + long / 2, at[1] + wide / 2), turn)


def slab(kind, shape, low, high, **k):
    for p in big(shape, 0.2):
        S.prism(kind, p.exterior.coords[:-1], low, high, **k)


# The west battery.
west = FORT.intersection(box(-200, -100, 40.5, 0))
end = west.intersection(box(-200, -100, -146, 0))
rest = west.difference(box(-200, -100, -146, 0))
back = max((p for p in polygons(rest)), key=lambda p: p.centroid.y)
front = min((p for p in polygons(rest)), key=lambda p: p.centroid.y)
mass(end.intersection(box(-200, -46, 0, 0)), 9.3, raise_by=0.6)
mass(end.intersection(box(-200, -100, 0, -46)), 9.3, raise_by=0.9)
for u0, u1, roof in ((-146, -40, 9.3), (-40, 41, 9.3)):
    mass(front.intersection(box(u0, -100, u1, 0)), roof, raise_by=0.6)
strip = REAR.buffer(1.3, join_style=2)
mass(back.intersection(strip), 9.8, yard="stone", cover="ashlar")
for u0, u1, roof in ((-146, -124.2, 8.2), (-124.2, -90, 7.1), (-51, -43, 6.0), (-31, -16.5, 7.7), (-15.6, 24.5, 7.3), (24.5, 40.5, 9.7)):
    mass(back.difference(strip).intersection(box(u0, -100, u1, 0)), roof, cover="slate" if roof < 8 else "concrete roof")
COLORS["slate"] = "#6d7074"

# The middle: Henry's tower inside its dry moat, with a bastion to the northwest, the south and the east.
middle = FORT.intersection(box(40.5, -100, 1000, 100)).difference(MOAT)
northwest = middle.intersection(box(40.5, -50.5, 57.5, 0))
north = middle.intersection(Polygon([(57.5, -20), (57.5, -40), (74, -40), (80, -26), (70, -20)]))
south = middle.intersection(box(61, -100, 82, -58))
southwest = middle.intersection(box(40.5, -100, 61, -50.5))
east_ring = middle.intersection(Point(KEEP).buffer(19, 12)).difference(shapely.union_all([northwest, north, south, southwest]))
mass(northwest, 10.35, guns=False, kind="stone", yard="stone")
rim_wall(northwest, 10.3, 11.75, 1.1, "stone")
mass(north, 7.6, guns=False, kind="stone", yard="stone")
rim_wall(north, 7.5, 8.8, 1.0, "stone")
mass(south, 10.9, guns=False, kind="stone", yard="stone")
rim_wall(south, 10.8, 12.1, 1.5, "stone")
mass(southwest, 9.7, guns=False, yard="brick")
mass(east_ring, 7.4, guns=False, kind="stone", yard="stone")
for spot, r in (((47.6, -39.5), 1.0), ((71, -74), 1.2)):
    S.turned([(r * 2.6, 10.2), (r * 2.6, 11.2), (r * 1.4, 11.4), (0, 11.4)], "concrete", 20, spot)
# A gun pit in concrete on the corner of the west battery.
pit = Point(51.5, -65).buffer(7.6, 8).intersection(southwest.buffer(-0.6)).difference(Point(50.2, -67.5).buffer(3.4, 8)).difference(box(47, -72, 53.4, -67.5))
slab("concrete", pit, 9.6, 12.7)

# The tower: 12 sides, two rows of gun loops and a rounded breastwork.
R, N = 10.9, 24
spot = lambda r, k: (KEEP[0] + r * math.cos(2 * math.pi * k / N), KEEP[1] + r * math.sin(2 * math.pi * k / N))
for k in range(N):
    a, b = spot(R, k), spot(R, k + 1)
    long = math.dist(a, b)
    holes = [dict(at=long / 2, sill=z, wide=w, spring=h, arch="low", stone="ashlar", hood=False) for z, w, h in (((5.0, 0.9, 0.9), (9.6, 1.1, 1.2)) if k % 2 else ((7.6, 0.6, 1.0),))]
    S.wall(a, b, 0, 13.9, holes, kind="stone", deep=0.8, strings=((12.6, 0.35, 0.2),))
S.turned([(R, 13.8), (R - 0.1, 14.3), (R - 0.5, 14.7), (R - 1.1, 14.8), (R - 1.5, 14.6), (R - 1.6, 13.2)], "ashlar", N, KEEP)
S.turned([(R - 1.5, 13.2), (0, 13.35)], "concrete roof", N, KEEP)
S.turned([(2.3, 13.2), (2.3, 14.9), (2.55, 14.95), (2.55, 15.1), (0, 15.3)], "ashlar", 16, KEEP)
S.turned([(0.11, 15.2), (0.07, 24.0), (0.16, 24.05), (0.0, 24.2)], "paint pole", 8, KEEP)
# A bridge over the moat from the north bastion.
S.beam("wood", (66, -33.3, 7.5), (67, -37.3, 7.5), 1.2, 0.18)

# The east battery.
east = FORT.intersection(box(40.5, -100, 1000, 100)).difference(MOAT).difference(shapely.union_all([northwest, north, south, southwest, east_ring]))
behind = Polygon([(75.5, -27.0), (60, -20), (120, 90), (138.4, 74.9), *EAST[:18], (86, -40.5)]).buffer(0)
back = east.intersection(behind)
front = east.difference(behind)
mass(front.intersection(box(-1e3, -100, 1e3, 13)), 8.7, raise_by=0.5)
mass(front.intersection(box(-1e3, 13, 1e3, 100)), 8.6, raise_by=0.4)
mass(back.intersection(strip), 8.9, yard="stone", cover="ashlar")
for v0, v1, roof in ((-60, -12, 8.5), (-12, 4, 7.0), (4, 27, 6.6), (27, 100, 6.2)):
    mass(back.difference(strip).intersection(box(0, v0, 1e3, v1)), roof, cover="slate" if roof < 8 else "concrete roof")

# Lookouts and gun pits in concrete from the Second World War, on the roof of the west battery.
def lookout(at, long, wide, turn, low, high):
    shape = turned_box(at, long, wide, turn)
    ring = list(shapely.geometry.polygon.orient(shape).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        l = math.dist(a, b)
        S.wall(a, b, low, high, [dict(at=l / 2, sill=high - 1.35, wide=l - 0.9, spring=0.65, arch="flat", stone="concrete", hood=False)], kind="concrete", deep=0.35)
    slab("concrete", shape.buffer(0.35, join_style=2), high, high + 0.22, bottom=True)


slab("concrete", Point(-144.6, -24.6).buffer(4.2, 2), 9.2, 10.8)
lookout((-144.5, -24.6), 4.2, 4.0, -25, 10.7, 13.9)
slab("concrete", turned_box((-162.8, -53.4), 8.6, 3.6, -37), 9.2, 13.3)
slab("concrete", turned_box((-154.0, -59.2), 5.0, 4.6, -35), 9.2, 12.8)
slab("concrete", turned_box((-143.6, -64.6), 10.4, 4.4, 2), 9.2, 13.2)
slab("concrete", shapely.union_all([turned_box((-107.2, -74), 6.4, 5.4, 10), turned_box((-101.6, -79.3), 5.4, 5.0, 5), turned_box((-102, -75), 5, 6, 0)]), 9.2, 12.7)
S.turned([(5.6, 9.3), (5.6, 11.9), (0, 11.9)], "concrete", 16, (-98.6, -73.4))
T = (-100.6, -74.0)
S.turned([(2.6, 11.8), (2.6, 17.1)], "concrete", 20, T)
S.turned([(2.35, 17.1), (2.35, 18.3)], "glass", 20, T)
for k in range(10):
    a = 2 * math.pi * k / 10
    S.beam("concrete", (T[0] + 2.45 * math.cos(a), T[1] + 2.45 * math.sin(a), 17.0), (T[0] + 2.45 * math.cos(a), T[1] + 2.45 * math.sin(a), 18.4), 0.16, 0.16)
S.turned([(2.4, 18.3), (2.95, 18.35), (2.95, 18.65), (0, 18.85)], "concrete", 20, T)
for at in ((-108.0, -79.4), (-122, -76.5), (-86, -76.0), (-60, -74.0), (20, -67.5)):
    S.turned([(3.1, 9.2), (3.1, 10.6), (2.6, 10.6), (2.6, 9.6), (0, 9.6)], "concrete", 20, at)
slab("concrete roof", shapely.affinity.rotate(box(-25.5, -69.6, -2.5, -62.6), 4), 9.2, 10.7)
for u, v in ((-70, -70), (-50, -69), (-33, -68), (8, -64.5), (30, -64)):
    S.block("brick", u - 0.6, v - 0.45, u + 0.6, v + 0.45, 9.2, 10.9)
    S.turned([(0.17, 10.9), (0.14, 11.5), (0, 11.5)], "brick", 8, (u, v))


def rail(at, r, z, m=16, tall=1.05):
    for h in (0.5, tall):
        for k in range(m):
            a, b = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
            S.beam("metal", (at[0] + r * math.cos(a), at[1] + r * math.sin(a), z + h), (at[0] + r * math.cos(b), at[1] + r * math.sin(b), z + h), 0.03, 0.03)
    for k in range(m):
        a = 2 * math.pi * k / m
        S.beam("metal", (at[0] + r * math.cos(a), at[1] + r * math.sin(a), z), (at[0] + r * math.cos(a), at[1] + r * math.sin(a), z + tall), 0.03, 0.03)


# The two old harbor lights on the north wall: one of stone from 1866, and one of iron from 1911.
L = (-26.6, -47.9)
S.turned([(2.95, 0), (2.95, 12.7), (3.2, 12.9), (3.45, 13.3), (3.45, 13.5), (0, 13.5)], "ashlar", 28, L)
for k in range(8):
    a, b = (2 * math.pi * (k + d) / 8 + math.pi / 8 for d in (0, 1))
    p, q = ((L[0] + 2.45 * math.cos(x), L[1] + 2.45 * math.sin(x)) for x in (a, b))
    l = math.dist(p, q)
    S.wall(p, q, 13.5, 16.3, [dict(at=l / 2, sill=14.4, wide=l - 0.3, spring=1.6, arch="flat", stone="metal", hood=False, lights=2, bar=0.06)], kind="metal", deep=0.12)
S.turned([(2.6, 16.3), (2.95, 16.35), (2.95, 16.6), (0, 17.15)], "metal", 8 * 3, L)
rail(L, 3.3, 13.5)
L = (-47.2, -50.4)
S.turned([(3.3, 5.8), (3.2, 14.5), (4.4, 14.55), (4.4, 14.75), (0, 14.75)], "metal light", 24, L)
S.turned([(3.0, 14.75), (2.1, 18.9), (2.35, 19.0), (2.35, 19.3), (1.5, 20.2), (0.4, 20.7), (0.35, 21.0), (0, 21.1)], "metal light", 24, L)
S.turned([(2.62, 16.6), (2.36, 17.9)], "glass", 24, L)
rail(L, 4.25, 14.75, 18)

for kind, faces in S.faces.items():
    S.faces[kind] = [tuple((x + 60, y + 57, z - YARD) for x, y, z in f) for f in faces]
print(f"{S.write(sys.argv[1], 0, COLORS)} triangles")
