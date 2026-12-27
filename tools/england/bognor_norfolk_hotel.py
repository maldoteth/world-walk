"""The Royal Norfolk Hotel in Bognor Regis, from the 1830s: a long cream front of three floors on the sea, with small hoods over the tall windows, a blue iron balcony and a porch with white columns.
The plan, the roofs and the wings behind are measured in the national laser scan. The windows, the balcony and the porch follow openly licensed photographs on Wikimedia Commons.

u runs along the front toward the northeast, v runs through the house away from the sea. Heights are above the lawn.
"""
import math, sys
from gothic import Stone
from homes import kit
from side import sides

TURN = 31.7
S = Stone()
Side = sides(S)
FOOT = -1.0
house = kit(S, FOOT)[3]
COLORS = {"render": "#e6dfc8", "paint": "#efebdf", "blue paint": "#2c4a86", "roof tile": "#6d5646", "lead": "#8f9599", "glass": "#33404b", "gold": "#cf9f3c", "red paint": "#a8342c", "metal": "#2b3340", "wood": "#2c4a86"}
U0, U1, V0, V1 = -32.4, 27.6, -16.6, -4.6
TOP, DECK = 10.4, 3.9
BAYS = [-29.4, -26.1, -22.8, -19.5, -16.1, -12.6, -9.3, -4.9, -1.0, 2.8, 7.4, 10.9, 14.6, 17.9, 21.4, 24.6]
L, R, DOOR = -14.6, 12.9, -1.0
pane = lambda at, sill, tall, wide=1.0, bars=2, lights=2, **k: dict(dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=lights, sash=bars, stone="blue paint", bar=0.08, hood=False), **k)


def face(a, b, upper, middle, lower, hoods=True, doors=(), top=TOP):
    """A cream wall with three rows of sash windows, a band, a cornice with small blocks, and a plain wall above it."""
    w = Side(a, b)
    S.wall(a, b, FOOT, top, [pane(x, 7.4, 1.4) for x in upper] + [pane(x, 4.0, 2.35) for x in middle] + [pane(x, 0.55, 2.35) for x in lower if x not in doors] + [pane(x, 0.08, 2.9, 1.7, 3, 3) for x in doors], kind="render", deep=0.16)
    w.slab("render", 0, w.long, FOOT, 0.35, 0.06), w.slab("paint", 0, w.long, 3.42, 3.6, 0.07)
    w.slab("paint", -0.12, w.long + 0.12, 9.22, 9.34, 0.12), w.slab("paint", -0.42, w.long + 0.42, 9.56, 9.76, 0.42), w.slab("paint", -0.06, w.long + 0.06, top - 0.12, top + 0.03, 0.1)
    n = round(w.long / 0.55)
    for k in range(n + 1):
        x = 0.1 + (w.long - 0.2) * k / n
        w.slab("paint", x - 0.12, x + 0.12, 9.34, 9.56, 0.33)
    for x in upper:
        w.slab("paint", x - 0.62, x + 0.62, 7.28, 7.4, 0.1)
    for x in middle:
        w.slab("paint", x - 0.62, x + 0.62, 3.88, 4.0, 0.1)
        if hoods:
            # The hood: a small curved pediment on two brackets.
            w.slab("paint", x - 0.78, x + 0.78, 6.66, 6.78, 0.26)
            for s in (-1, 1):
                w.slab("paint", x + s * 0.6 - 0.08, x + s * 0.6 + 0.08, 6.42, 6.66, 0.18)
            ring = [(x + 0.76, 6.78), (x + 0.45, 6.97), (x, 7.06), (x - 0.45, 6.97), (x - 0.76, 6.78)]
            w.wedge("paint", ring, 0.22)
    for x in lower:
        if x not in doors:
            w.slab("paint", x - 0.62, x + 0.62, 0.43, 0.55, 0.1)
    return w


spots = [u - U0 for u in BAYS]
under = [u - U0 for u in BAYS if L < u < R and u != DOOR]
f = face((U0, V0), (U1, V0), spots, spots, [x for x in spots if x != DOOR - U0], doors=under)
face((U1, V0), (U1, V1), [2.6, 9.4], [], [])
face((U1, V1), (U0, V1), [3, 6.5, 14, 17, 38, 44, 50, 55], [3, 6.5, 50, 55], [3, 6.5, 50, 55], hoods=False)
face((U0, V1), (U0, V0), [2.2, 5.6, 10.2], [2.2, 10.2], [2.2, 10.2], hoods=False)
S.prism("lead", [(U0 + 0.35, V0 + 0.35), (U1 - 0.35, V0 + 0.35), (U1 - 0.35, V1 - 0.35), (U0 + 0.35, V1 - 0.35)], 9.8, 9.95)
for a, b in (((U0, V0), (U1, V0)), ((U1, V0), (U1, V1)), ((U1, V1), (U0, V1)), ((U0, V1), (U0, V0))):
    Side(a, b).slab("render", 0, math.dist(a, b), 9.9, TOP, -0.34)

# The front door, the porch on white columns and the royal arms over it.
d = DOOR - U0
f.wedge("blue paint", [(d + 1.15, 0.08), (d + 1.15, 2.15), *[(d + 1.15 * math.cos(t), 2.15 + 1.15 * math.sin(t)) for t in [math.pi * k / 10 for k in range(11)]], (d - 1.15, 0.08)], 0.05)
f.hood("paint", d, 2.15, 1.15, 1.32, 0.1)
for k in range(1, 6):
    t = math.pi * k / 6
    f.wedge("glass", [(d + 0.35 * math.cos(t), 2.2 + 0.35 * math.sin(t)), (d + 1.0 * math.cos(t - 0.2), 2.2 + 1.0 * math.sin(t - 0.2)), (d + 1.0 * math.cos(t + 0.2), 2.2 + 1.0 * math.sin(t + 0.2))], 0.07)
for x in (-0.75, 0, 0.75):
    f.slab("glass", d + x - 0.28, d + x + 0.28, 0.9, 1.95, 0.07)
PORCH, OUT = 2.35, 2.9
f.slab("paint", d - PORCH - 0.2, d + PORCH + 0.2, FOOT, 0.1, OUT + 0.3)
for x in (-1, 1):
    for out in (OUT - 0.25, 0.3):
        at = f(d + x * (PORCH - 0.3), out, 0)[:2]
        S.turned([(0.3, 0.1), (0.3, 0.22), (0.23, 0.28), (0.21, 1.6), (0.18, 3.1), (0.26, 3.2), (0.3, 3.3)], "paint", 14, at)
f.slab("paint", d - PORCH, d + PORCH, 3.3, 3.7, OUT), f.slab("paint", d - PORCH - 0.16, d + PORCH + 0.16, 3.7, DECK + 0.04, OUT + 0.16)


def rail(x0, z0, x1, z1):
    """Iron railings between two spots on the balcony: bars with a row of small diamonds, painted blue."""
    a, b = f(x0, z0, 0), f(x1, z1, 0)
    long = math.dist(a, b)
    at = lambda t, z: (a[0] + (b[0] - a[0]) * t / long, a[1] + (b[1] - a[1]) * t / long, z)
    for z, h in ((DECK + 0.12, 0.05), (DECK + 0.68, 0.03), (DECK + 0.98, 0.06)):
        S.beam("blue paint", at(0, z), at(long, z), 0.025, h)
    n = max(1, round(long / 0.27))
    for k in range(n + 1):
        t = long * k / n
        S.beam("blue paint", at(t, DECK), at(t, DECK + 1.0), 0.014, 0.014)
    for k in range(max(1, n // 2)):
        t, q = long * (2 * k) / n, long * (2 * k + 2) / n
        S.beam("blue paint", at(t, DECK + 0.68), at(q, DECK + 0.98), 0.012, 0.02), S.beam("blue paint", at(t, DECK + 0.98), at(q, DECK + 0.68), 0.012, 0.02)


# The balcony on thin blue columns.
DEEP = 1.75
l, r = L - U0, R - U0
f.slab("paint", l, r, DECK - 0.28, DECK - 0.06, DEEP), f.slab("lead", l, r, DECK - 0.06, DECK, DEEP + 0.06)
rail(l, 0, l, DEEP), rail(l, DEEP, d - PORCH, DEEP), rail(d + PORCH, DEEP, r, DEEP), rail(r, DEEP, r, 0)
rail(d - PORCH, DEEP, d - PORCH, OUT), rail(d - PORCH, OUT, d + PORCH, OUT), rail(d + PORCH, OUT, d + PORCH, DEEP)
for x in [l + 0.2 + (d - PORCH - l - 0.6) * k / 4 for k in range(5)] + [d + PORCH + 0.4 + (r - d - PORCH - 0.6) * k / 5 for k in range(6)]:
    at = f(x, DEEP - 0.15, 0)
    S.turned([(0.1, FOOT), (0.1, 0.15), (0.05, 0.2), (0.05, 3.1), (0.1, 3.2), (0.1, DECK - 0.28)], "blue paint", 8, at[:2])
    for s in (-1, 1):
        S.beam("blue paint", f(x, DEEP - 0.15, 3.0), f(x + s * 0.5, DEEP - 0.15, DECK - 0.3), 0.02, 0.05)
for z, out in ((DECK + 0.1, OUT + 0.05),):
    f.wedge("paint", [(d - 0.42, z), (d + 0.42, z), (d + 0.36, z + 0.95), (d, z + 1.2), (d - 0.36, z + 0.95)], out + 0.03, out - 0.05)
    f.disk("red paint", d, z + 0.55, 0.26, out + 0.05, m=12), f.disk("gold", d, z + 0.55, 0.31, out + 0.045, 0.26, m=12)
z = TOP
f.slab("paint", d - 1.0, d + 1.0, z, z + 0.16, 0.05, -0.3), f.disk("gold", d, z + 0.75, 0.42, 0.02, m=14), f.disk("red paint", d, z + 0.75, 0.3, 0.05, m=14)
f.wedge("gold", [(d - 0.2, z + 1.15), (d + 0.2, z + 1.15), (d + 0.26, z + 1.5), (d - 0.26, z + 1.5)], 0.02, -0.2)
f.wedge("gold", [(d - 0.95, z + 0.16), (d - 0.45, z + 0.16), (d - 0.5, z + 1.2), (d - 0.82, z + 1.25)], 0.02, -0.18), f.wedge("paint", [(d + 0.45, z + 0.16), (d + 0.95, z + 0.16), (d + 0.82, z + 1.25), (d + 0.5, z + 1.2)], 0.02, -0.18)

# Low tiled roofs behind the parapet, and the white box on top.
bare = dict(skip=(0, 1, 2, 3), over=0.1)
for u0, u1, m in ((-31.6, -23.2, -13.2), (-21.0, -15.4, -13.2), (-12.8, 11.9, -13.2), (14.6, 26.8, -13.2), (-31.6, -22.6, -7.9), (-20.8, -16.2, -7.9), (-14.0, -8.6, -7.9), (5.4, 11.2, -7.9), (13.6, 26.0, -7.9)):
    house([(u0, m - 2.45), (u1, m - 2.45), (u1, m + 2.45), (u0, m + 2.45)], 10.05, 11.5, "render", hips=(2.3, 2.3), **bare)
S.block("paint", -3.9, -8.4, 0.2, -3.6, 9.9, 13.3), S.block("blue paint", -4.05, -8.55, 0.35, -3.45, 13.3, 13.44), S.block("lead", -4.0, -8.5, 0.3, -3.5, 13.44, 13.52)
Side((-3.9, -8.4), (0.2, -8.4)).slab("blue paint", 2.4, 3.4, 11.9, 12.9, 0.03)
S.beam("metal", (-1.0, -5, 13.5), (-1.0, -5, 15.0), 0.03, 0.03), S.beam("metal", (-1.8, -5, 14.8), (-0.2, -5, 14.8), 0.02, 0.02)

# The lower wing at the east end, and the wings behind.
E1 = 33.0
g = Side((U1, -14.2), (E1, -14.2))
S.wall((U1, -14.2), (E1, -14.2), FOOT, 7.4, [pane(1.6, 4.0, 2.2), pane(3.8, 4.0, 2.2), pane(2.7, 0.1, 2.9, 2.2, 3, 3)], kind="render", deep=0.16)
S.wall((E1, -14.2), (E1, -4.2), FOOT, 7.4, [pane(x, z, 1.7) for x in (2, 5, 8) for z in (0.7, 4.0)], kind="render", deep=0.16), S.wall((E1, -4.2), (U1, -4.2), FOOT, 7.4, [pane(2.7, 4.0, 1.7)], kind="render", deep=0.16)
S.prism("lead", [(U1, -14.2), (E1, -14.2), (E1, -4.2), (U1, -4.2)], 7.0, 7.12)
for a, b in (((U1, -14.2), (E1, -14.2)), ((E1, -14.2), (E1, -4.2)), ((E1, -4.2), (U1, -4.2))):
    Side(a, b).slab("paint", -0.05, math.dist(a, b) + 0.05, 7.3, 7.45, 0.08, -0.3), Side(a, b).slab("paint", -0.2, math.dist(a, b) + 0.2, 6.7, 6.85, 0.2)
wing = lambda u0, u1, v1, eaves, top, rows, spots: house([(u1, V1 - 0.2), (u1, v1), (u0, v1), (u0, V1 - 0.2)], eaves, top, "render", {0: ([pane(x, z, 1.5) for x in spots for z in rows], ()), 1: ([pane((u1 - u0) / 2 + s, z, 1.5) for s in (-1.5, 1.5) for z in rows], ()), 2: ([pane(x, z, 1.5) for x in spots for z in rows], ())}, edge="", over=0.2, skip=(3,))
wing(-4.6, 2.4, 9.2, 9.3, 11.0, (0.8, 3.9, 7.0), (3.0, 6.5, 10.0)), wing(-18.6, -11.2, 9.6, 5.2, 7.4, (0.8, 3.3), (3.0, 7.0, 11.0)), wing(8.6, 16.6, 9.8, 5.9, 7.7, (0.8, 3.6), (3.0, 7.0, 11.0))
S.write(sys.argv[1], TURN, COLORS)
