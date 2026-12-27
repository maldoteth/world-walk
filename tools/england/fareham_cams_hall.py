"""Cams Hall in Fareham: a house with a pale stone front of seven windows to the north, and red brick with a round tower to the water in the south, between two long wings.
The plan, the round tower, the roofs and the chimneys are measured in the national laser scan. Windows, columns, bands and colors follow openly licensed photographs on Wikimedia Commons. The windows in the ends of the wings are estimated.

u runs along the south front toward the east, v runs through the house to the north, and both halves mirror each other. Heights are above the lawn.
"""
import math, sys
from gothic import Stone
from homes import kit
from side import sides

TURN = 7.6
S = Stone()
Side = sides(S)
FOOT = -1.4
sash, _, _, house, _, _ = kit(S, FOOT)
COLORS = {"brick": "#a15c43", "brick trim": "#8f4b36", "stone": "#cbc0a8", "ashlar": "#bdbab0", "ashlar panel": "#a9a69c", "render": "#cdcac0", "slate": "#666c74", "lead": "#969a9c", "paint": "#efede6", "glass": "#36424c", "wood": "#2a2523", "metal": "#d9dad8", "red paint": "#7c2f2a", "roof tile": "#b9a47c"}
MAIN, WING, PART = 11.7, 26.7, 19.2
SOUTH, BACK, FACE = -4.3, 18.3, 18.7
IN, OUT, NORTH = -7.0, -9.1, 17.6


def both(a, b, high, windows=(), kind="brick", deco=None, deep=0.13, **k):
    """A wall on the east side and its mirror image on the west side. `deco` gets the wall, a function that mirrors a spot along it, and 1 or -1."""
    for s in (1, -1):
        p, q = (a, b) if s > 0 else ((-b[0], b[1]), (-a[0], a[1]))
        long = math.dist(p, q)
        at = (lambda x: x) if s > 0 else (lambda x: long - x)
        S.wall(p, q, FOOT, high, [dict(w, at=at(w["at"])) for w in windows], kind=kind, deep=deep, **k)
        if deco:
            deco(Side(p, q), at, s)


def lintel(w, x, z, wide=1.1):
    """The flat arch of bricks over a window, and its sill."""
    w.wedge("brick trim", [(x - wide / 2, z), (x + wide / 2, z), (x + wide / 2 + 0.14, z + 0.32), (x - wide / 2 - 0.14, z + 0.32)], 0.025)


def framed(w, x, sill, wide, tall, kind="stone", head=True, blocks=False):
    """A raised stone frame around an opening, with a cornice on top or with blocks across its sides."""
    h = wide / 2
    for s in (-1, 1):
        w.slab(kind, x + s * h, x + s * (h + 0.2), sill, sill + tall + 0.2, 0.08)
        if blocks:
            for i in range(5):
                z = sill + 0.1 + (tall - 0.1) * i / 5
                w.slab(kind, x + s * (h - 0.02), x + s * (h + 0.32), z, z + tall / 10, 0.15)
    w.slab(kind, x - h - 0.2, x + h + 0.2, sill + tall, sill + tall + 0.2, 0.08)
    if head:
        w.slab(kind, x - h - 0.26, x + h + 0.26, sill + tall + 0.2, sill + tall + 0.42, 0.12)
        w.slab(kind, x - h - 0.4, x + h + 0.4, sill + tall + 0.42, sill + tall + 0.56, 0.3)


def teeth(w, x0, x1, z, kind, tall=0.14, out=0.24, step=0.42):
    """The row of small blocks under a cornice."""
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + 0.08 + (x1 - x0 - 0.16) * i / n
        w.slab(kind, x - 0.08, x + 0.08, z, z + tall, out)


def gable(w, x, half, low, top, kind, inside, out=0.4):
    """A pediment: the sloping cornices with their blocks, and the field between them."""
    w.wedge(inside, [(x - half + 0.3, low), (x + half - 0.3, low), (x, top - 0.2)], 0.03, -0.4)
    rise = (top - low) / half
    for s in (-1, 1):
        at = lambda t, h: (x + s * t, low + (half - t) * rise + h)
        ring = [at(half + 0.35, -0.02), at(half + 0.35, 0.2), at(0, 0.2), at(0, -0.02)]
        w.wedge(kind, ring[::s], out)
        n = max(3, round(half / 0.45))
        for i in range(n):
            t = half * (i + 0.7) / n
            w.wedge(kind, [at(t + 0.08, -0.16), at(t + 0.08, 0), at(t - 0.08, 0), at(t - 0.08, -0.16)][::s], out - 0.14)


# The south side of the house: three rows of windows on each side of the round tower.
spots = [x - 4.35 for x in (5.85, 8.05, 10.2)]


def south(w, at, s):
    w.slab("stone", 0, w.long, FOOT, 0.35, 0.05), w.slab("stone", -0.02, w.long, 4.52, 4.88, 0.06)
    w.slab("stone", -0.1, w.long + 0.1, 11.3, 11.62, 0.1), w.slab("stone", -0.1, w.long + 0.1, 11.62, 12.05, 0.22, -0.35)
    for x in spots:
        lintel(w, at(x), 3.25), lintel(w, at(x), 7.25), lintel(w, at(x), 10.2)
        w.slab("stone", at(x) - 0.65, at(x) + 0.65, 0.9, 1.0, 0.08)
    w.hood("brick trim", at(spots[1]), 3.3, 1.02, 1.25, 0.05)
    x = at(0.12)
    w.slab("wood", x - 0.05, x + 0.05, 0, 11.4, 0.12)


both((4.35, SOUTH), (MAIN, SOUTH), 12.0, [sash(x, 1.0, 1.1, 2.25) for x in spots] + [sash(x, 5.0, 1.1, 2.25) for x in spots] + [sash(x, 9.25, 1.1, 0.95, sash=2) for x in spots], deco=south)

# The round tower, four floors high, with a stone frame around each tall window.
R, CV = 4.43, -3.95
spin = lambda a, r=R: (r * math.cos(math.radians(a)), CV + r * math.sin(math.radians(a)))
wide = 11.2
edges = [-184.5]
for c in (-150, -90, -30):
    a = edges[-1]
    n = max(1, round((c - wide - a) / 8))
    edges += [a + (c - wide - a) * (i + 1) / n for i in range(n)] + [c + wide]
edges += [edges[-1] + (4.5 - edges[-1]) * (i + 1) / 2 for i in range(2)]
for a, b in zip(edges, edges[1:]):
    p, q = spin(a), spin(b)
    x = math.dist(p, q) / 2
    if abs(b - a - 2 * wide) > 1e-6:
        S.wall(p, q, FOOT, 14.15, [], kind="brick")
        continue
    S.wall(p, q, FOOT, 14.15, [sash(x, 0.35, 1.12, 3.0, lights=3, sash=5), sash(x, 5.0, 1.12, 2.5), sash(x, 11.7, 1.12, 1.05, sash=2)], kind="brick", deep=0.13)
    w = Side(p, q)
    framed(w, x, 0.35, 1.12, 3.0, blocks=True), framed(w, x, 5.0, 1.12, 2.5), lintel(w, x, 12.75, 1.12)
    w.slab("stone", x - 1.05, x + 1.05, FOOT, 0.3, 0.55), w.slab("stone", x - 1.35, x + 1.35, FOOT, 0.12, 0.95)


def band(kind, z0, z1, out, a0=-184.5, a1=4.5, deep=0.3, m=30):
    turn = [a0 + (a1 - a0) * i / m for i in range(m + 1)]
    for a, b in zip(turn, turn[1:]):
        S.prism(kind, [spin(a, R + out), spin(b, R + out), spin(b, R - deep), spin(a, R - deep)], z0, z1, bottom=True)


band("stone", FOOT, 0.3, 0.05), band("stone", 4.52, 4.88, 0.07), band("stone", 10.6, 10.78, 0.1), band("stone", 10.78, 11.1, 0.28), band("stone", 11.45, 11.6, 0.06), band("brick trim", 13.25, 13.4, 0.08), band("stone", 13.4, 13.52, 0.16), band("stone", 14.15, 14.32, 0.08)
for i in range(62):
    a = -183 + 186 * i / 61
    S.prism("brick trim", [spin(a - 0.7, R + 0.12), spin(a + 0.7, R + 0.12), spin(a + 0.7, R - 0.05), spin(a - 0.7, R - 0.05)], 13.08, 13.25, bottom=True)

# The brick box behind the tower, its lead roof and the white rails.
T = 4.95
for a, b in (((T, CV - 0.35), (T, 5.9)), ((T, 5.9), (-T, 5.9)), ((-T, 5.9), (-T, CV - 0.35))):
    S.wall(a, b, 11.0, 14.15, [], kind="brick")
    Side(a, b).slab("stone", 0, math.dist(a, b), 14.15, 14.32, 0.08, -0.3)
for s in (-1, 1):
    a, b = ((s * R, CV - 0.35), (s * T, CV - 0.35))
    S.wall(*((a, b) if s > 0 else (b, a)), 11.0, 14.15, [], kind="brick")
S.prism("lead", [spin(-180 + 180 * i / 24, R - 0.1) for i in range(25)] + [(T - 0.05, CV), (T - 0.05, 5.85), (-T + 0.05, 5.85), (-T + 0.05, CV)], 13.9, 14.1)


def rail(line, z, tall=0.95, step=0.75):
    for a, b in zip(line, line[1:]):
        n = max(1, round(math.dist(a, b) / step))
        for h in (0.12, tall):
            S.beam("metal", (*a, z + h), (*b, z + h), 0.022, 0.022)
        for i in range(n):
            p = [a[k] + (b[k] - a[k]) * i / n for k in (0, 1)]
            S.beam("metal", (*p, z), (*p, z + tall), 0.018, 0.018)


rail([(-T + 0.2, 5.6), (-T + 0.2, CV)] + [spin(-180 + 7.5 * i, R - 0.12) for i in range(25)] + [(T - 0.2, CV), (T - 0.2, 5.6), (-T + 0.2, 5.6)], 14.3)
rail([(-MAIN + 0.25, 1.5), (-MAIN + 0.25, SOUTH + 0.25), (-4.9, SOUTH + 0.25)], 12.05)

# The north front: seven windows wide, with the middle three behind four Ionic columns over an arcade.
HALF = 4.95
outer = [MAIN - 9.35, MAIN - 6.3]


def pale(w, at, s):
    a, b = sorted((at(-0.1), at(w.long)))
    w.slab("ashlar", 0, w.long, FOOT, 0.85, 0.08), w.slab("ashlar", 0, w.long, 4.1, 4.5, 0.07), w.slab("ashlar", 0, w.long, 4.75, 4.88, 0.06)
    w.slab("ashlar", a, b, 11.1, 11.3, 0.08), teeth(w, 0, w.long, 11.42, "ashlar", 0.16, 0.3)
    a, b = sorted((at(-0.4), at(w.long)))
    w.slab("ashlar", a, b, 11.58, 11.78, 0.42), w.slab("ashlar", *sorted((at(0), at(w.long))), 11.78, 12.05, 0.1, -0.35)
    framed(w, at(outer[0]), 5.0, 1.1, 2.3, "ashlar"), framed(w, at(outer[0]), 1.35, 1.1, 2.0, "ashlar", True, True)
    for x in outer:
        for z in (9.12, 4.9, 1.23):
            w.slab("ashlar", at(x) - 0.68, at(x) + 0.68, z, z + 0.1, 0.12)


pair = lambda spots: [sash(x, z, 1.1, tall, sash=rows) for x in spots for z, tall, rows in ((1.35, 2.0, 4), (5.0, 2.3, 4), (9.22, 0.98, 2))]
both((MAIN, BACK), (HALF, BACK), 11.8, pair(outer), "ashlar", pale)
both((HALF, BACK), (HALF, FACE), 12.0, [], "ashlar")
bays = [HALF - 3.05, HALF, HALF + 3.05]
arch = lambda x: dict(at=x, sill=0.45, wide=1.95, spring=2.65, arch="round", lights=1, stone="ashlar", glass="ashlar panel", hood=False)
S.wall((HALF, FACE), (-HALF, FACE), FOOT, 11.8, [arch(x) for x in bays] + [sash(x, 5.0, 1.1, 2.3) for x in (bays[0], bays[2])] + [dict(at=bays[1], sill=5.0, wide=1.1, spring=2.2, arch="flat", lights=1, stone="ashlar", glass="ashlar panel")] + [dict(at=x, sill=9.15, wide=1.35, spring=0.85, arch="flat", lights=1, stone="ashlar", glass="stone") for x in bays], kind="ashlar", deep=0.42)
w = Side((HALF, FACE), (-HALF, FACE))


def pane(x, z, wide, tall, out, lights=3, rows=4):
    """A sash window drawn on a wall that lies further back."""
    h = wide / 2
    w.slab("glass", x - h, x + h, z, z + tall, out)
    for i in range(lights + 1):
        t = x - h + wide * i / lights
        r = 0.05 if i in (0, lights) else 0.02
        w.slab("paint", t - r, t + r, z, z + tall, out + 0.03)
    for i in range(rows + 1):
        t = z + tall * i / rows
        r = 0.05 if i in (0, rows) else 0.035 if i * 2 == rows else 0.02
        w.slab("paint", x - h, x + h, t - r, t + r, out + 0.03)


for x in (bays[0], bays[2]):
    pane(x, 1.35, 1.1, 2.0, -0.38), w.slab("ashlar", x - 0.68, x + 0.68, 1.22, 1.33, -0.25, -0.45)
w.slab("wood", bays[1] - 0.72, bays[1] + 0.72, 0.4, 3.05, -0.36, -0.45), w.slab("ashlar", bays[1] - 0.98, bays[1] + 0.98, 3.05, 3.2, -0.3, -0.45)
w.slab("ashlar", 0, w.long, 4.1, 4.5, 0.1), w.slab("ashlar", 0, w.long, 4.78, 4.9, 0.07)
for i, x in enumerate((0.42, 3.4, 6.5, 9.48)):
    # The piers with their deep joints, the columns on them, and their scrolls.
    for k in range(5):
        w.slab("ashlar", x - 0.42 if i else 0, x + 0.42 if i < 3 else w.long, 0.5 + k * 0.5, 0.92 + k * 0.5, 0.12)
    w.slab("ashlar", x - 0.45, x + 0.45, FOOT, 0.45, 0.16), w.slab("ashlar", x - 0.46, x + 0.46, 4.5, 4.95, 0.5)
    c = (HALF - x, FACE + 0.12)
    S.turned([(0.44, 4.95), (0.44, 5.05), (0.38, 5.14), (0.355, 5.2), (0.35, 7.0), (0.3, 10.0)], "ashlar", 18, c)
    w.slab("ashlar", x - 0.36, x + 0.36, 10.0, 10.14, 0.44), w.slab("ashlar", x - 0.42, x + 0.42, 10.24, 10.36, 0.5)
    w.slab("ashlar", x - 0.3, x + 0.3, 10.14, 10.24, 0.42)
    for t in (-1, 1):
        w.disk("ashlar", x + t * 0.34, 10.1, 0.15, 0.5, m=10), w.slab("ashlar", x + t * 0.34 - 0.12, x + t * 0.34 + 0.12, 9.98, 10.22, 0.47)
for x in bays:
    # The keystones, and a garland in the panel over each window.
    w.wedge("ashlar", [(x - 0.13, 3.98), (x + 0.13, 3.98), (x + 0.19, 4.4), (x - 0.19, 4.4)], 0.14)
    for k in range(7):
        t = math.pi * (k + 0.5) / 7
        w.disk("ashlar", x + 0.42 * math.cos(t), 9.72 - 0.26 * math.sin(t), 0.075, -0.34, m=6)
    w.slab("ashlar", x - 0.68, x + 0.68, 4.9, 5.0, 0.12)
framed(w, bays[0], 5.0, 1.1, 2.3, "ashlar"), framed(w, bays[2], 5.0, 1.1, 2.3, "ashlar"), framed(w, bays[1], 5.0, 1.1, 2.2, "ashlar", False)
gable(w, bays[1], 0.85, 7.45, 7.95, "ashlar", "ashlar", 0.3), w.slab("ashlar", bays[1] - 1.05, bays[1] + 1.05, 7.36, 7.48, 0.3)
w.slab("ashlar", -0.05, w.long + 0.05, 10.36, 10.62, 0.42), w.slab("ashlar", -0.05, w.long + 0.05, 10.62, 11.3, 0.36), teeth(w, 0, w.long, 11.42, "ashlar", 0.16, 0.56)
w.slab("ashlar", -0.05, w.long + 0.05, 11.3, 11.44, 0.42), w.slab("ashlar", -0.35, w.long + 0.35, 11.58, 11.78, 0.7)
gable(w, HALF, HALF, 11.78, 13.5, "ashlar", "ashlar", 0.7)
for s in (1, -1):
    ring = [(s * (HALF + 0.35), FACE + 0.7, 11.88), (0, FACE + 0.7, 13.72), (0, 14.6, 13.72), (s * (HALF + 0.35), 17.6, 11.88)]
    S.quad("slate", *(ring if s > 0 else ring[::-1]))

# The sides of the house over the wings, the slates and the chimneys.
both((MAIN, SOUTH), (MAIN, BACK), 12.0, [sash(20.2, 9.3, 1.0, 0.95, sash=2)], "render", lambda w, at, s: (w.slab("ashlar", 0, w.long, 11.58, 11.78, 0.25), w.slab("ashlar", 0, w.long, 11.78, 12.05, 0.1, -0.35)))
U, V0, V1, A, B0, B1 = MAIN - 0.35, SOUTH + 0.35, BACK - 0.35, 8.1, -0.7, 14.5
for a, b, c, d in (((-U, V0), (U, V0), (A, B0), (-A, B0)), ((U, V0), (U, V1), (A, B1), (A, B0)), ((U, V1), (-U, V1), (-A, B1), (A, B1)), ((-U, V1), (-U, V0), (-A, B0), (-A, B1))):
    S.quad("slate", (*a, 11.85), (*b, 11.85), (*c, 13.75), (*d, 13.75)), S.beam("lead", (*a, 11.88), (*d, 13.78), 0.11, 0.05), S.beam("lead", (*d, 13.78), (*c, 13.78), 0.11, 0.05)
S.prism("lead", [(-A, B0), (A, B0), (A, B1), (-A, B1)], 13.0, 13.7)
S.turned([(1.1, 13.7), (1.1, 14.0), (0.9, 14.25), (0.0, 14.45)], "metal", 14, (1.2, 10.5))


def stack(u, v, low, top, wide, long, pots, along=True):
    ring = lambda k: [(u - long / 2 - k, v - wide / 2 - k), (u + long / 2 + k, v - wide / 2 - k), (u + long / 2 + k, v + wide / 2 + k), (u - long / 2 - k, v + wide / 2 + k)]
    S.prism("render", ring(0), low, top), S.prism("render", ring(0.08), top - 0.42, top - 0.3, bottom=True), S.prism("render", ring(0.1), top - 0.12, top, bottom=True)
    for i in range(pots):
        t = (i - (pots - 1) / 2) * 0.48
        S.turned([(0.15, top), (0.12, top + 0.75), (0.15, top + 0.8), (0.0, top + 0.8)], "roof tile", 9, (u + t, v) if along else (u, v + t))


stack(MAIN - 0.35, 1.2, 8.5, 14.6, 1.5, 0.75, 2, False), stack(5.4, 6.3, 12.5, 15.0, 0.75, 1.1, 2), stack(-3.2, 6.3, 12.5, 14.7, 0.7, 1.1, 2)

# The south side of the wings: three windows between the house and the end, which has a pediment.
EAVES = 8.62


def bands(w, a, b):
    w.slab("stone", 0, w.long, FOOT, 0.32, 0.05), w.slab("stone", 0, w.long, 4.05, 4.45, 0.06), w.slab("stone", 0, w.long, 4.86, 5.0, 0.08)
    teeth(w, 0, w.long, 8.3, "stone", 0.14, 0.18, 0.36)
    w.slab("stone", a, b, 8.44, 8.62, 0.3)


def near(w, at, s):
    bands(w, *sorted((at(0), at(w.long)))), w.slab("stone", 0, w.long, 8.62, 9.05, 0.08, -0.3)
    for x in (1.3, 3.75, 6.2):
        lintel(w, at(x), 3.25), lintel(w, at(x), 7.25), w.slab("stone", at(x) - 0.65, at(x) + 0.65, 0.9, 1.0, 0.08)


def end(w, at, s):
    bands(w, -0.3, w.long + 0.3), gable(w, 3.75, 3.75, 8.62, 10.4, "stone", "brick", 0.3)
    for x in (2.0, 5.5):
        lintel(w, at(x), 3.25, 1.3), lintel(w, at(x), 7.25, 1.3), w.slab("stone", at(x) - 0.75, at(x) + 0.75, 0.9, 1.0, 0.08)


rows = lambda spots, wide: [sash(x, z, wide, 2.25) for x in spots for z in (1.0, 5.0)]
both((MAIN, IN), (PART, IN), 9.0, rows((1.3, 3.75, 6.2), 1.1), deco=near)
both((PART, OUT), (WING, OUT), EAVES, rows((2.0, 5.5), 1.3), deco=end)
both((PART, IN), (PART, OUT), EAVES, deco=lambda w, at, s: bands(w, 0, w.long)), both((MAIN, SOUTH), (MAIN, IN), 9.0, deco=lambda w, at, s: bands(w, 0, w.long))
long = NORTH - OUT
six = [2.6 + (long - 5.2) * i / 6 for i in range(7)]
both((WING, OUT), (WING, NORTH), 9.0, rows(six, 1.1), deco=lambda w, at, s: (bands(w, 0, w.long), w.slab("stone", 0, w.long, 8.62, 9.05, 0.08, -0.3), [lintel(w, at(x), z) for x in six for z in (3.25, 7.25)]))

# The north side of the wings: pale stone without windows, with arches, niches and doors under a small pediment.
MID = (WING - MAIN) / 2
niche = lambda x, sill, wide, spring, arch="round", glass="ashlar panel": dict(at=x, sill=sill, wide=wide, spring=spring, arch=arch, lights=1, stone="ashlar", glass=glass, hood=False)
door = lambda x: dict(at=x, sill=0.4, wide=1.25, spring=2.6, arch="flat", lights=1, stone="ashlar", door=True)


def blank(w, at, s):
    w.slab("ashlar", 0, w.long, FOOT, 0.7, 0.06)
    w.slab("ashlar", 0, w.long, 7.0, 7.12, 0.06), teeth(w, 0, w.long, 7.25, "ashlar", 0.13, 0.2, 0.36), w.slab("ashlar", -0.2, w.long + 0.2, 7.38, 7.55, 0.3), w.slab("ashlar", 0, w.long, 7.55, 8.05, 0.06, -0.3)
    for x in (1.85, w.long - 1.85):
        framed(w, x, 0.4, 1.25, 2.6, "ashlar"), w.hood("ashlar", x, 4.75, 1.3, 1.5, 0.08), w.disk("ashlar panel", x, 5.0, 0.66, 0.03, m=22), w.disk("ashlar", x, 5.0, 0.8, 0.09, 0.66, m=22)
        for t in (-1.6, 1.6):
            w.slab("ashlar", x + t - 0.2, x + t + 0.2, 4.55, 4.75, 0.1)
    for t in (-2.75, 2.75):
        w.slab("ashlar", MID + t - 1.05, MID + t + 1.05, 4.1, 4.3, 0.18), w.slab("ashlar", MID + t - 0.62, MID + t + 0.62, 1.2, 1.32, 0.2)
        S.turned([(0.1, 1.32), (0.2, 1.42), (0.12, 1.55), (0.27, 1.95), (0.2, 2.2), (0.0, 2.3)], "stone", 10, (*w(MID + t, -0.12, 0)[:2],))
    w.hood("ashlar", MID, 4.3, 1.42, 1.62, 0.18)
    for x in (MID - 3.8, MID + 3.8):
        w.slab("ashlar", x - 0.22, x + 0.22, 0, 7.3, 0.12)
    gable(w, MID, 3.9, 7.55, 9.0, "ashlar", "ashlar", 0.34)
    for t in (-1, 1):
        p = [w(MID + t * 4.25, 0.34, 7.65), w(MID, 0.34, 9.22), w(MID, -4.0, 9.22), w(MID + t * 4.25, -0.8, 7.65)]
        S.quad("slate", *(p[::-1] if t > 0 else p))


both((WING, NORTH), (MAIN, NORTH), 7.6, [door(1.85), door(2 * MID - 1.85), niche(MID, 0.5, 2.8, 3.8), niche(MID - 2.75, 1.32, 0.85, 1.7), niche(MID + 2.75, 1.32, 0.85, 1.7), niche(MID - 2.75, 4.95, 1.3, 0.75, "flat"), niche(MID + 2.75, 4.95, 1.3, 0.75, "flat")], "ashlar", blank, deep=0.4)

# The roofs of the wings: lead between low slopes of slate.
bare = dict(skip=(0, 1, 2, 3), roof="slate", over=0.12)
for s in (1, -1):
    box = lambda u0, u1, v0, v1: [(min(s * u0, s * u1), v0), (max(s * u0, s * u1), v0), (max(s * u0, s * u1), v1), (min(s * u0, s * u1), v1)]
    S.prism("lead", box(MAIN, WING - 0.3, IN + 0.3, 14.6), 8.5, 8.7)
    a = box(PART, WING - 0.1, OUT + 0.02, 1.6)
    house([a[1], a[2], a[3], a[0]], EAVES + 0.05, 10.45, "brick", hips=(0, 3.4), **bare)
    house(box(MAIN, PART + 2.4, -5.8, -0.9), 8.7, 10.25, "brick", hips=(0, 0), **bare)
    house(box(PART - 3.9, PART + 3.9, 5.2, 12.2), 8.7, 10.4, "brick", hips=(3.3, 3.3), **bare)
    p = box(MAIN, WING - 0.3, 14.4, NORTH - 0.3)
    S.quad("slate", (*p[0], 9.05), (*p[1], 9.05), (*p[2], 7.75), (*p[3], 7.75)), S.quad("slate", (*p[1], 9.05), (*p[0], 9.05), (*p[0], 8.5), (*p[1], 8.5))
S.write(sys.argv[1], TURN, COLORS)
