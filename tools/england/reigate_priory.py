"""Reigate Priory: a long ochre house of two floors between two wings, with a carved pediment, a clock on the roof, and an east side painted red with a tall white bay.
The plan, the roofs, the chimneys and the clock's place are measured in the national laser scan. Windows, carving and colors follow openly licensed photographs on Wikimedia Commons.

u runs along the front toward the east, v runs through the house to the north. Heights are above the lawn.
"""
import math, sys
from gothic import Stone
from homes import kit
from side import sides

TURN = 14.7
S = Stone()
Side = sides(S)
FOOT = -1.2
sash, _, _, house, dormer, stack = kit(S, FOOT)
COLORS = {"render": "#b7a16b", "red paint": "#a8392f", "brick": "#96503c", "brick trim": "#b9a878", "paint": "#efede6", "stone": "#c9b88d", "ashlar": "#cfc8b6", "roof tile": "#5d4338", "lead": "#8f959a", "glass": "#3b4751", "metal": "#23262a", "gold": "#d2a641", "timber": "#cfcabd", "copper": "#5f7f78"}
W0, W1, M0, M1, E0, E1, E2 = -24.2, -13.7, -13.7, 7.2, 7.2, 17.4, 18.3
SOUTH, FRONT, NORTH = -10.7, -3.4, 15.5
EAVES, MID = 8.35, -3.2
over = 0.55


def windows(spots, shut=()):
    """Tall windows with small panes on both floors. The lower ones have a heavy bar across."""
    return [sash(x, 4.45, 1.2, 2.5, lights=4, sash=6) for x in spots] + [sash(x, 0.75, 1.2, 2.45, lights=4, sash=5) for x in spots if x not in shut]


def trim(w, spots, ends=(0.5, 0.5), shut=()):
    """What stands out from the wall: the plinth, the cornice with its blocks, and the ledges of the windows."""
    w.slab("ashlar", 0, w.long, FOOT, 0.42, 0.06)
    a, b = -ends[0], w.long + ends[1]
    w.slab("paint", a * 0.3, w.long + ends[1] * 0.3, 7.3, 7.46, 0.14)
    w.slab("paint", a, b, 7.62, 7.84, 0.52)
    n = round((b - a) / 0.42)
    for i in range(n + 1):
        x = a + 0.12 + (b - a - 0.24) * i / n
        w.slab("paint", x - 0.09, x + 0.09, 7.46, 7.62, 0.42)
    for x in spots:
        for sill, tall in ((4.45, 2.5),) + (() if x in shut else ((0.75, 2.45),)):
            w.slab("paint", x - 0.7, x + 0.7, sill - 0.12, sill, 0.1)
            w.slab("lead", x - 0.82, x + 0.82, sill + tall + 0.16, sill + tall + 0.24, 0.17)
            for s in (-1, 1):
                w.slab("paint", x + s * 0.65 - 0.06, x + s * 0.65 + 0.06, sill, sill + tall + 0.1, 0.05)
            w.slab("paint", x - 0.71, x + 0.71, sill + tall, sill + tall + 0.1, 0.05)


def side(a, b, spots, ends=(0.5, 0.5), kind="render", more=(), shut=()):
    w = Side(a, b)
    S.wall(a, b, FOOT, EAVES, windows(spots, shut) + list(more), kind=kind, deep=0.14)
    trim(w, spots, ends, shut)
    return w


# The front between the wings.
bays = [MID + 2.85 * i - M0 for i in (-3, -2, -1, 1, 2, 3)]
door = MID - M0
f = side((M0, FRONT), (M1, FRONT), bays, (0, 0), more=[sash(door, 4.45, 1.2, 2.5, lights=4, sash=6), sash(door, 0.12, 1.75, 2.85, lights=2, sash=5, bar=0.2)])
f.slab("paint", door - 0.7, door + 0.7, 4.33, 4.45, 0.1)
f.slab("lead", door - 0.82, door + 0.82, 7.11, 7.19, 0.17)
f.slab("paint", door - 1.12, door - 0.9, 0.1, 3.1, 0.12), f.slab("paint", door + 0.9, door + 1.12, 0.1, 3.1, 0.12)
f.slab("ashlar", door - 1.5, door + 1.5, FOOT, 0.12, 0.7)
for s in (-1, 1):
    f.wedge("paint", [(door + s * 1.2 - 0.09, 2.6), (door + s * 1.2 + 0.09, 2.6), (door + s * 1.2 + 0.09, 3.1), (door + s * 1.2 - 0.09, 3.1)], 0.7)
arc = [(door + 1.32 * math.cos(t), 3.1 + 0.75 * math.sin(t)) for t in [math.pi * k / 12 for k in range(13)]]
f.wedge("brick", [(x * 0.92 + door * 0.08, 3.1 + (z - 3.1) * 0.85) for x, z in arc], 0.05)
for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
    f.wedge("lead", [(x0, z0), (x0 * 0.9 + door * 0.1, 3.1 + (z0 - 3.1) * 0.83), (x1 * 0.9 + door * 0.1, 3.1 + (z1 - 3.1) * 0.83), (x1, z1)], 0.9)
f.slab("paint", door - 1.4, door - 0.95, 3.02, 3.14, 0.92), f.slab("paint", door + 0.95, door + 1.4, 3.02, 3.14, 0.92)

# The pediment with the arms between two busts, and its lead roof running back into the tiles.
HALF, TOP, BASE = 5.6, 11.45, 7.84
p = Side((M0, FRONT - 0.5), (M1, FRONT - 0.5))
p.wedge("render", [(door - HALF + 0.5, BASE), (door + HALF - 0.5, BASE), (door, TOP - 0.35)], 0.05, -0.4)
for s in (-1, 1):
    steep = math.hypot(HALF, TOP - BASE)
    d, up = (HALF / steep, (TOP - BASE) / steep)
    foot = lambda t, h: (door + s * (HALF + 0.35 - d * t + up * h), BASE + up * (t - 0.25) + d * h)
    long = steep + 0.25
    ring = [foot(0, 0), foot(long, 0), foot(long, 0.24), foot(0, 0.24)]
    p.wedge("paint", ring if s < 0 else ring[::-1], 0.5)
    ring = [foot(0.4, -0.3), foot(long - 0.2, -0.3), foot(long - 0.2, -0.16), foot(0.4, -0.16)]
    p.wedge("paint", ring if s < 0 else ring[::-1], 0.14)
    n = 15
    for i in range(1, n):
        t = 0.3 + (long - 0.7) * i / n
        ring = [foot(t, -0.16), foot(t + 0.17, -0.16), foot(t + 0.17, 0), foot(t, 0)]
        p.wedge("paint", ring if s < 0 else ring[::-1], 0.4)
    top = lambda t, h, v: (M0 + foot(t, h)[0], v, foot(t, h)[1])
    a, b, c, e = top(0, 0.25, FRONT - 1.0), top(long, 0.25, FRONT - 1.0), top(long, 0.25, 0.7), top(0, 0.25, FRONT - 0.4)
    S.quad("lead", *((a, b, c, e) if s < 0 else (e, c, b, a)))
p.wedge("paint", [(door - 0.4, TOP - 0.22), (door + 0.4, TOP - 0.22), (door, TOP + 0.13)], 0.49)
p.slab("stone", door - 0.85, door + 0.85, BASE, BASE + 0.42, 0.16), p.slab("stone", door - 0.95, door + 0.95, BASE + 0.42, BASE + 0.55, 0.22)
p.slab("stone", door - 0.8, door + 0.8, BASE + 0.55, BASE + 1.95, 0.1), p.slab("stone", door - 0.95, door + 0.95, BASE + 1.95, BASE + 2.08, 0.22)
p.disk("stone", door, BASE + 1.2, 0.36, 0.2, m=12), p.disk("stone", door, BASE + 1.2, 0.4, 0.15, 0.3, m=12)
for s in (-1, 1):
    p.wedge("stone", [(door + s * 0.52 - 0.16, BASE + 0.7), (door + s * 0.52 + 0.16, BASE + 0.7), (door + s * 0.44 + 0.12, BASE + 1.7), (door + s * 0.44 - 0.12, BASE + 1.7)], 0.19)
for x, z in ((door - 2.35, BASE), (door + 2.35, BASE), (door, BASE + 2.08)):
    p.slab("stone", x - 0.32, x + 0.32, z, z + 0.3, 0.16)
    p.slab("stone", x - 0.27, x + 0.27, z + 0.3, z + 0.85, 0.06), p.hood("stone", x, z + 0.75, 0.0, 0.3, 0.09, 8)
    p.slab("ashlar", x - 0.17, x + 0.17, z + 0.3, z + 0.6, 0.18), p.disk("ashlar", x, z + 0.72, 0.13, 0.17, m=10)

# The two wings toward the lawn, and the rest of the west side.
two = [3.75, 7.4]
side((W0, SOUTH), (W1, SOUTH), two), side((E0, SOUTH), (E1, SOUTH), [2.85, 6.5])
side((W1, SOUTH), (W1, FRONT), [], (0.5, 0)), side((E0, FRONT), (E0, SOUTH), [], (0, 0.5), more=[sash(1.0, 4.9, 0.5, 1.4, lights=2, sash=4), sash(1.0, 1.1, 0.5, 1.4, lights=2, sash=4)])
side((W0, NORTH), (W0, SOUTH), [3.0, 6.5, 22.6], (0, 0.5), shut=[22.6])
rear = lambda a, b, spots: S.wall(a, b, FOOT, EAVES, [sash(x, 4.7, 1.1, 1.9) for x in spots] + [sash(x, 1.0, 1.1, 2.0) for x in spots], kind="brick", deep=0.14)
rear((-6.4, NORTH), (W0, NORTH), [2.6, 5.4, 9.5, 13, 16]), rear((1.4, NORTH), (-6.4, NORTH), [2.3, 5.5]), rear((1.4, 12.6), (1.4, NORTH), []), rear((11.3, 12.6), (1.4, 12.6), [4.3, 7.5])

# The east side: red, with a wall that hides the roof, a white bay on two floors and the garden door.
S.wall((E1, SOUTH), (E1, -9.6), FOOT, EAVES, [], kind="render")
e = Side((E1, SOUTH), (E1, -1.6))
S.wall((E1, -9.6), (E1, -1.6), FOOT, 9.2, [sash(5.6, 4.0, 1.25, 2.3, lights=4, sash=5)], kind="red paint", deep=0.14, )
trim(e, [], (0.5, 0))
S.quad("red paint", (E1 - 0.4, -1.6, 7.8), (E1 - 0.4, -9.6, 7.8), (E1 - 0.4, -9.6, 9.2), (E1 - 0.4, -1.6, 9.2))
S.block("ashlar", E1 - 0.45, -9.65, E1 + 0.05, -1.55, 9.2, 9.28)
S.quad("red paint", (E1 - 0.4, -9.6, 7.8), (E1, -9.6, 7.8), (E1, -9.6, 9.2), (E1 - 0.4, -9.6, 9.2))
S.wall((E1, -1.6), (E2, -1.6), FOOT, 9.4, [], kind="red paint")
g = Side((E2, -1.6), (E2, 12.0))
small = sash(10.6, 4.9, 1.05, 1.6, lights=3, sash=4)
S.wall((E2, -1.6), (E2, 1.6), FOOT, 9.4, [], kind="red paint"), S.wall((E2, 5.6), (E2, 12.0), FOOT, 9.4, [dict(small, at=3.4), sash(3.4, 0.12, 1.5, 2.15, lights=2, sash=3, arch="round")], kind="red paint", deep=0.16)
S.block("ashlar", E2 - 0.4, -1.65, E2 + 0.05, 12.0, 9.4, 9.48)
S.quad("red paint", (E2 - 0.4, 12.0, 7.8), (E2 - 0.4, -1.6, 7.8), (E2 - 0.4, -1.6, 9.4), (E2 - 0.4, 12.0, 9.4))
bay = [(E2, 1.6), (E2 + 1.15, 2.5), (E2 + 1.15, 4.7), (E2, 5.6)]
for a, b in zip(bay, bay[1:]):
    long = math.dist(a, b)
    lights = 6 if long > 2 else 3
    S.wall(a, b, FOOT, 9.85, [sash(long / 2, 4.35, long - 0.3, 2.75, lights=lights, sash=5), sash(long / 2, 0.55, long - 0.3, 2.45, lights=lights, sash=5)], kind="red paint", deep=0.1)
    w = Side(a, b)
    for z in (4.2, 7.12, 0.42, 3.02):
        w.slab("paint", 0, long, z, z + 0.14, 0.07)
    w.slab("ashlar", 0, long, FOOT, 0.4, 0.05), w.slab("ashlar", 0, long, 9.85, 9.93, 0.05)
S.prism("lead", bay, 9.3, 9.4)
S.quad("red paint", (E2, 5.6, 9.3), (E2, 1.6, 9.3), (E2, 1.6, 9.85), (E2, 5.6, 9.85))
g.slab("ashlar", 0, 3.2, FOOT, 0.4, 0.05), g.slab("ashlar", 7.2, 10.2, FOOT, 0.4, 0.05), g.slab("ashlar", 11.8, g.long, FOOT, 0.4, 0.05)
g.hood("paint", 10.6, 2.27, 0.75, 0.87, 0.06), g.slab("ashlar", 9.7, 11.5, FOOT, 0.12, 0.7)
for x in (7.35, 12.9):
    g.slab("paint", x, x + 0.1, 0.4, 9.0, 0.12)
S.block("lead", E1 - 0.4, -1.6, E2 - 0.4, 12.0, 7.9, 8.0)

# Roofs: brown clay tiles with lead along the corners.
bare = dict(skip=(0, 1, 2, 3), over=over)
house([(-19, FRONT), (12, FRONT), (12, 7.0), (-19, 7.0)], EAVES, 13.05, "render", **bare)
house([(W1, SOUTH), (W1, NORTH), (W0, NORTH), (W0, SOUTH)], EAVES, 12.95, "render", hips=(5.6, 5.4), **bare)
house([(E1, SOUTH), (E1, 12.4), (E0, 12.4), (E0, SOUTH)], EAVES, 12.1, "render", hips=(5.2, 0), **bare)
for u, half, top in ((-9.4, 3.1, 11.25), (-2.5, 3.6, 11.6)):
    house([(u + half, 5), (u + half, NORTH), (u - half, NORTH), (u - half, 5)], 8.3, top, "brick", skip=(0, 2, 3), over=0.2, low=8.0)
S.block("lead", W1 - 1, 6.5, E0 + 1, 12.6, 8.0, 8.15), S.block("lead", W1 - 1, 12.0, -5.5, NORTH - 0.05, 8.0, 8.15)
for u0, u1, top in ((W0, W1, 12.95), (E0, E1, 12.1)):
    m = (u0 + u1) / 2
    deep = 5.6 if u0 == W0 else 5.2
    drop = EAVES - (top - EAVES) / ((u1 - u0) / 2) * over
    for u, s in ((u0, -1), (u1, 1)):
        S.beam("lead", (u + s * over, SOUTH - over, drop + 0.2), (m, SOUTH + deep, top + 0.2), 0.13, 0.08)
S.beam("lead", (W1 + 0.4, FRONT - 0.6, 7.98), (-18.7, 1.7, 13.0), 0.1, 0.08), S.beam("lead", (E0 - 0.4, FRONT - 0.6, 7.98), (11.0, 0.35, 12.1), 0.1, 0.08)

# The low rooms on the west side.
low = lambda ring, top, spots: [(S.wall(a, b, FOOT, top, [sash(x, 1.2, 1.1, 1.9) for x in spots.get(i, ())], kind="render", deep=0.12), Side(a, b).slab("ashlar", -0.08, math.dist(a, b) + 0.08, top - 0.12, top + 0.1, 0.12)) for i, (a, b) in enumerate(zip(ring, ring[1:]))] + [S.prism("lead", ring, top - 0.1, top)]
low([(W0, 5.0), (-32.4, 5.0), (-32.4, -3.6), (W0, -3.6)], 5.55, {0: (2, 5), 1: (2, 4.3, 6.6), 2: (1.6,)})
low([(-28.3, -3.6), (-28.3, -10.4), (W0, -10.4)], 4.5, {0: (3.4,), 1: (2.05,)})

# The clock: a dark box on the ridge, an open white lantern with a bell, a curved lead roof, a ball and a vane.
CU, CV, R = -3.0, 1.9, 0.8
box = lambda r: [(CU - r, CV - r), (CU + r, CV - r), (CU + r, CV + r), (CU - r, CV + r)]
S.prism("metal", box(R), 11.6, 14.62)
for r, z0, z1 in ((R + 0.1, 14.62, 14.78), (R + 0.04, 15.78, 15.9), (R + 0.28, 15.9, 16.0)):
    S.prism("paint", box(r), z0, z1, bottom=True)
for su in (-1, 1):
    for sv in (-1, 1):
        S.block("paint", CU + su * (R - 0.08) - 0.09, CV + sv * (R - 0.08) - 0.09, CU + su * (R - 0.08) + 0.09, CV + sv * (R - 0.08) + 0.09, 12.0, 15.8)
for a, b in zip(box(R), box(R)[1:] + box(R)[:1]):
    w = Side(a, b)
    w.disk("gold", R, 13.78, 0.66, 0.05), w.disk("metal", R, 13.78, 0.61, 0.06), w.disk("gold", R, 13.78, 0.36, 0.07, 0.33, m=24)
    for h in range(12):
        t = math.pi * h / 6
        p = lambda r, o: (R + r * math.sin(t) + o * math.cos(t), 13.78 + r * math.cos(t) - o * math.sin(t))
        w.wedge("gold", [p(0.4, -0.035), p(0.4, 0.035), p(0.57, 0.035), p(0.57, -0.035)][::-1], 0.08, 0.06)
    for t, r, o in ((math.radians(305), 0.33, 0.04), (math.radians(60), 0.5, 0.03)):
        p = lambda q, k: (R + q * math.sin(t) + k * math.cos(t), 13.78 + q * math.cos(t) - k * math.sin(t))
        w.wedge("gold", [p(-0.08, -o), p(-0.08, o), p(r, o * 0.4), p(r, -o * 0.4)][::-1], 0.1, 0.06)
    # A diamond of white bars in each opening of the lantern.
    c = 15.28
    pts = [(R, c - 0.5), (2 * R - 0.2, c), (R, c + 0.5), (0.2, c)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        S.beam("paint", w(x0, -0.08, z0), w(x1, -0.08, z1), 0.045, 0.09)
S.turned([(0.06, 15.0), (0.3, 15.02), (0.2, 15.2), (0.13, 15.45), (0.0, 15.5)], "copper", 14, (CU, CV))
S.turned([(1.42, 16.0), (0.95, 16.18), (0.55, 16.45), (0.28, 16.8), (0.14, 16.95)], "lead", 4, (CU, CV))
S.turned([(0.05, 16.9), (0.24, 17.0), (0.3, 17.2), (0.24, 17.4), (0.03, 17.5)], "paint", 14, (CU, CV))
S.turned([(0.03, 17.45), (0.03, 18.9), (0.0, 18.95)], "metal", 6, (CU, CV))
S.beam("metal", (CU - 0.42, CV, 18.0), (CU + 0.42, CV, 18.0), 0.02, 0.04), S.beam("metal", (CU, CV - 0.42, 18.0), (CU, CV + 0.42, 18.0), 0.02, 0.04)
S.beam("metal", (CU - 0.4, CV, 18.62), (CU + 0.45, CV, 18.62), 0.02, 0.2)

# Chimneys, and the dormer behind the red wall.
for u, v, top, wide, long, pots in ((-19.0, 6.0, 15.1, 0.9, 1.7, 2), (-9.4, 7.3, 15.0, 0.9, 1.9, 4), (-1.0, 7.2, 13.9, 0.8, 1.6, 3), (6.4, 6.2, 13.7, 0.8, 1.8, 4), (15.5, -6.9, 13.3, 1.0, 1.3, 2), (14.1, 6.0, 13.6, 0.9, 1.3, 2)):
    stack(u, v, 8.5, top, wide, long, 4, pots)
dormer((16.0, 2.6), (1, 0), 9.0, 1.7, 1.2, 2.6)
S.write(sys.argv[1], TURN, COLORS)
