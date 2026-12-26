"""Marine Court in St Leonards, the long white block of flats of 1938 that was shaped like an ocean liner: round decks at both ends, a glass top deck, and a ballroom under tall windows at its bow.
The plan, the height of every deck and the steps at the east end are measured in the national laser scan. The pattern of windows and balconies, the brick, the shops and the colors follow openly licensed photos on Wikimedia Commons.

u runs east along the sea front and v north, away from the sea. Heights are above the pavement in front.
"""
import math, sys
import shapely
from deco import Deco, arc
from gothic import Stone

TURN, FOOT = 3.54, -1.5
S = Deco(0, 0)
beam = lambda *a: Stone.beam(S, *a)
COLORS = {"paint": "#eae7dd", "paint blue": "#2f6cc0", "brick": "#a07f50", "brick dark": "#6d5644", "lead": "#a09d96", "glass": "#46545e", "metal": "#dfe0dc", "wood": "#4a4440", "slate": "#75675d"}
WHITE, BLUE, BRICK, DARK = "paint", "paint blue", "brick", "brick dark"
FRONT, BACK, WEST, SHOP, BASE, H = -5.3, 8.1, -60.6, 4.0, 10.2, 2.85
MIDV = (FRONT + BACK) / 2


def nose(at, long, half, way, mid=MIDV, n=14, power=2.5):
    """A blunt round end, from the front side to the back one. `way` is 1 for an end in the east."""
    out = []
    for k in range(n + 1):
        t = math.pi * (k / n - 0.5)
        c, s = math.cos(t), math.sin(t)
        out.append((at + way * long * abs(c) ** (2 / power), mid + math.copysign(abs(s) ** (2 / power), s) * half))
    return out


def deck(west, east, front=FRONT, back=BACK, rw=6.0, re=5.5):
    """The outline of a deck, counterclockwise from its front west corner. A round end has a length, a square one has none."""
    half, mid = (back - front) / 2, (back + front) / 2
    a = nose(east - re, re, half, 1, mid) if re else [(east, front), (east, back)]
    b = nose(west + rw, rw, half, -1, mid)[::-1] if rw else [(west, back), (west, front)]
    return a + b


def inside(ring, by):
    return list(shapely.Polygon(ring).buffer(-by, join_style=2).exterior.coords)[:-1]


def band(line, low, high, thick=0.16, kind=WHITE):
    """A solid balcony front along a line, seen from both sides, with the outside on its right."""
    l = shapely.LineString(line)
    other = l.offset_curve(thick)
    back = list(other.coords)
    if len(back) != len(line):
        back = [other.interpolate(k / (len(line) - 1), normalized=True).coords[0] for k in range(len(line))]
    for (a, b), (c, d) in zip(zip(line, line[1:]), zip(back, back[1:])):
        S.quad(kind, (*a, low), (*b, low), (*b, high), (*a, high))
        S.quad(kind, (*d, low), (*c, low), (*c, high), (*d, high))
        S.quad(kind, (*a, high), (*b, high), (*d, high), (*c, high))
    for a, c, turn in ((line[0], back[0], 1), (line[-1], back[-1], -1)):
        q = [(*c, low), (*a, low), (*a, high), (*c, high)]
        S.quad(kind, *(q if turn > 0 else q[::-1]))


def part(ring, keep):
    """The pieces of an outline whose points satisfy a rule, each as one line."""
    n = len(ring)
    ok = [keep(*p) for p in ring]
    if all(ok):
        return [ring + ring[:1]]
    start = next(i for i in range(n) if not ok[i])
    out, now = [], []
    for k in range(1, n + 1):
        i = (start + k) % n
        if ok[i]:
            now.append(ring[i])
        elif now:
            out.append(now)
            now = []
    return [l for l in out + [now] if len(l) > 1]


def dense(ring, step=2.0):
    """The same outline with points at least every few meters, so a rule can cut it."""
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        k = max(1, math.ceil(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return out


# The main block has eight decks over its base, and three more that grow shorter toward the top.
FLOORS = [(BASE + H * k, BASE + H * (k + 1), WEST, 46.5 if k < 7 else 41.5, FRONT, 6.0) for k in range(8)] + [(33.0, 36.0, -23.2, 37.4, FRONT + 0.3, 0), (36.0, 39.0, -11.8, 33.2, -3.6, 0)]
A, B = -30.0, 29.5  # Between these the front is a flat wall with windows. Outside them are open decks.
SHAFTS = [(-41.4, 37.4), (-21.6, 40.3), (-3.2, 43.4), (14.2, 43.6)]
for f, (low, high, west, east, front, rw) in enumerate(FLOORS):
    ring = deck(west, east, front, BACK if low < 33 else 7.0, rw)
    S.prism("lead", ring, high - 0.02, high + 0.02)
    S.prism(WHITE, ring, low - 0.22, low + 0.03, bottom=True, cap="lead")
    core = inside(ring, 1.35)
    line = dense(ring, 1.5)
    # Behind the balconies: yellow brick at the west end, brown brick along the back, and glass doors on the decks.
    for a, b in zip(core, core[1:] + core[:1]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        long = math.dist(a, b)
        if m[1] < front + 1.5 and long > 20:
            for x0, x1 in ((a[0], max(a[0], A)), (min(b[0], B), b[0])):
                if x1 - x0 > 1:
                    k = max(1, round((x1 - x0) / 3.4))
                    S.wall((x0, a[1]), (x1, a[1]), low, high, [dict(at=(x1 - x0) * (i + 0.5) / k, sill=low + 0.1, wide=2.3, spring=2.15, arch="flat", lights=3, sash=1, stone=WHITE, bar=0.08) for i in range(k)], kind=DARK, deep=0.12)
        elif m[1] > 5 and long > 20:
            k = max(1, round(long / 3.6))
            S.wall(a, b, low, high, [dict(at=long * (i + 0.5) / k, sill=low + (0.1 if i % 2 else 0.95), wide=1.5 if i % 2 else 1.2, spring=2.1 if i % 2 else 1.2, arch="flat", lights=2, sash=1, stone=WHITE, bar=0.08) for i in range(k)], kind=DARK, deep=0.12)
        else:
            S.quad(BRICK if m[0] < -50 or m[0] > 25 and f % 2 else DARK, (*a, low), (*b, low), (*b, high), (*a, high))
            if m[0] > 25 and long > 1.0 and -4 < m[1] < 6.5:
                d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
                S.panes((a[0] + d[0] * 0.15, a[1] + d[1] * 0.15), (b[0] - d[0] * 0.15, b[1] - d[1] * 0.15), low + 0.9, low + 2.2, 0.9, 0)
    for l in part(line, lambda u, v: v > 5 or u > B + 1 or u < A - 1 if f < 8 else u > B - 3 or v > 5 or rw == 0 and v < -1 and f > 8):
        # The west end keeps bare brick between the balconies of its two sides, up to a white rim under the roof.
        pieces = [l] if f >= 7 or west > -50 else [p for p in part(l + [(0, 1e3)], lambda u, v: v < 500 and not (u < -58.0 and -2.6 < v < 5.0))]
        for p in pieces:
            band(p, low - 0.22, low + 1.08)
            if f in (3, 4, 6) and f < 8:
                # On some decks people have closed their balcony with glass.
                for q in part(p + [(0, 1e3)], lambda u, v: v < 500 and (u < -44 and v > 2 and f != 3 or v < 0 and (u < -33 or 31 < u < 41))):
                    for a, b in zip(q, q[1:]):
                        S.panes(a, b, low + 1.08, high - 0.25, 1.3, 0, 0.02)
    # The top rim of the roof.
    if f in (7, 8, 9):
        band(line + line[:1], high - 0.2, high + 0.75)
# Slabs that show between the balconies on the brick end.
for f in range(1, 7):
    z = BASE + H * f
    l = [p for p in dense(inside(deck(WEST, 46.5), 1.28), 1.2) if p[0] < -52]
    for p in part(l + [(0, 1e3)], lambda u, v: v < 500):
        band(p, z - 0.2, z + 0.02, 0.05)

# The flat front between the round ends: bays of a wide balcony, a window, a narrow balcony and another window.
WIDE = B - A
bays = 5
step = WIDE / bays
for f, (low, high, west, east, front, rw) in enumerate(FLOORS[:9]):
    a, b = max(A, west), B - (0 if f < 8 else 2.6)
    holes = []
    for k in range(bays):
        for j, (at, wide) in enumerate(((2.75, 4.3), (6.3, 1.45), (8.65, 2.0), (10.9, 1.2))):
            x = A + step * k + at - a
            if x - wide / 2 < 0.3 or x + wide / 2 > b - a - 0.3:
                continue
            open_ = j in (0, 2) and (f * 5 + k * 3 + j) % 3 == 0
            w = dict(at=x, sill=low + (1.0 if j in (0, 2) else 1.15), wide=wide, spring=1.5 if j in (0, 2) else 1.05, arch="flat", stone=WHITE, bar=0.07, sash=1, lights={0: 5, 1: 2, 2: 3, 3: 2}[j])
            if open_:
                w["through"] = 1.3
                S.quad(DARK, (a + x - wide / 2, front + 1.29, low), (a + x + wide / 2, front + 1.29, low), (a + x + wide / 2, front + 1.29, high), (a + x - wide / 2, front + 1.29, high))
                S.panes((a + x - wide * 0.3, front + 1.27), (a + x + wide * 0.3, front + 1.27), low + 0.1, low + 2.2, 1.2, 0)
            holes.append(w)
    S.wall((a, front), (b, front), low - 0.2, high + (0.0 if f != 8 else 0.4), holes, kind=WHITE, deep=0.16)
    for x, turn in ((a, 1), (b, -1)):
        # The sides of the flat front, where the decks begin.
        q = [(x, front, low - 0.2), (x, front + 1.36, low - 0.2), (x, front + 1.36, high), (x, front, high)]
        S.quad(WHITE, *(q[::-1] if turn > 0 else q))
S.block(WHITE, -23.2, FRONT + 0.3, -22.9, 7.0, 33, 36.6)

# The glass top deck under a wide flat roof.
top = deck(-12.0, 28.5, -2.0, 7.0, 0, 3.5)
for a, b in zip(top, top[1:] + top[:1]):
    if a[1] > 6.9 and b[1] > 6.9 or a[0] < -11.9 and b[0] < -11.9:
        S.quad(DARK, (*a, 39), (*b, 39), (*b, 42), (*a, 42))
    else:
        S.panes(a, b, 39.0, 41.7, 1.4, 0)
S.prism(WHITE, deck(-13.0, 30.0, -3.3, 7.4, 0, 4.5), 41.7, 42.05, bottom=True, cap="lead")
band(dense(deck(-11.8, 33.2, -3.6, 7.0, 0), 3) + [(-11.8, -3.6)], 38.8, 39.8)
S.block(WHITE, 15.5, 1.0, 20.0, 5.0, 42, 43.2, cap="lead")
for u in (-2.0, 6.0, 8.5):
    beam("metal", (u, 3.0, 42), (u, 3.0, 47.5), 0.05, 0.05)
S.block(DARK, -14.8, 1.5, -11.8, 7.0, 36, 39.4, cap="lead")

# Stair towers on the back, white, with a strip of glass up their side.
for u, z in SHAFTS:
    S.block(WHITE, u - 1.7, 5.5, u + 1.7, 9.2, FOOT, z, cap="lead")
    S.block(WHITE, u - 1.9, 5.4, u + 1.9, 9.4, z - 0.35, z, bottom=True, cap="lead")
    S.panes((u + 1.15, 9.22), (u + 0.1, 9.22), 4.0, z - 1.2, 1.1, round((z - 5) / 1.45))

# The base: shops under a blue canopy, and two floors of small windows, with the building's name on its front.
LOW, U1 = -6.9, 37.0
m = 27
S.wall((WEST + 0.3, LOW), (U1, LOW), SHOP, BASE + 0.35, [dict(at=(U1 - WEST - 0.3) * (k + 0.5) / m + 0.4 * (-1) ** k, sill=z, wide=1.7 if k % 4 else 1.0, spring=1.25, arch="flat", lights=2, sash=1, stone=WHITE, bar=0.07) for k in range(m) for z in (4.75, 7.65)], kind=WHITE, deep=0.16)
S.quad(WHITE, (WEST + 0.3, FRONT + 1.4, SHOP), (WEST + 0.3, LOW, SHOP), (WEST + 0.3, LOW, BASE + 0.35), (WEST + 0.3, FRONT + 1.4, BASE + 0.35))
S.block(WHITE, WEST + 0.2, LOW, WEST + 0.5, BACK - 1.2, FOOT, BASE)
S.prism("lead", [(WEST + 0.3, LOW), (U1, LOW), (U1, FRONT + 1.4), (WEST + 0.3, FRONT + 1.4)], BASE - 0.1, BASE)
band([(WEST + 0.3, LOW), (U1, LOW)], BASE, BASE + 0.35, 0.25)
S.prism(DARK, [(WEST + 0.3, FRONT), (44, FRONT), (44, BACK - 1.2), (WEST + 0.3, BACK - 1.2)], FOOT, BASE, top=False)
for f in range(2):
    z = SHOP + 0.35 + 2.9 * f
    S.block(WHITE, WEST + 4, BACK - 1.3, 40, BACK, z - 0.22, z, bottom=True, cap="lead")
    band([(40, BACK), (WEST + 4, BACK)], z - 0.22, z + 1.0)
    long = 40 - WEST - 4
    k = 28
    for i in range(k):
        x = 40 - long * (i + 0.5) / k
        S.panes((x + 0.7, BACK - 1.19), (x - 0.7, BACK - 1.19), z + 0.1, z + 2.1, 0.75, 0)
FONT = {"M": [(0, 0, 0, 1), (0, 1, 0.5, 0.35), (0.5, 0.35, 1, 1), (1, 1, 1, 0)], "A": [(0, 0, 0.5, 1), (0.5, 1, 1, 0), (0.2, 0.36, 0.8, 0.36)], "R": [(0, 0, 0, 1), (0, 1, 0.8, 0.95), (0.8, 0.95, 0.8, 0.55), (0.8, 0.55, 0, 0.5), (0.35, 0.5, 0.95, 0)],
        "I": [(0.5, 0, 0.5, 1)], "N": [(0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)], "E": [(0, 0, 0, 1), (0, 1, 0.85, 1), (0, 0.5, 0.7, 0.5), (0, 0, 0.85, 0)], "C": [(0.95, 0.85, 0.5, 1), (0.5, 1, 0.05, 0.7), (0.05, 0.7, 0.05, 0.3), (0.05, 0.3, 0.5, 0), (0.5, 0, 0.95, 0.15)],
        "O": [(0.5, 1, 0.05, 0.65), (0.05, 0.65, 0.05, 0.35), (0.05, 0.35, 0.5, 0), (0.5, 0, 0.95, 0.35), (0.95, 0.35, 0.95, 0.65), (0.95, 0.65, 0.5, 1)], "U": [(0, 1, 0, 0.3), (0, 0.3, 0.5, 0), (0.5, 0, 1, 0.3), (1, 0.3, 1, 1)], "T": [(0, 1, 1, 1), (0.5, 1, 0.5, 0)]}
x = -22.0
for letter in "MARINE COURT":
    if letter != " ":
        for a, b, c, d in FONT[letter]:
            beam("wood", (x + a * 0.82, LOW - 0.3, 9.35 + b * 1.15), (x + c * 0.82, LOW - 0.3, 9.35 + d * 1.15), 0.09, 0.07)
    x += 1.22

# The ballroom at the east end: a round wall of tall windows with blue panels, over a round shop.
MID, HALF, NORTH = 1.9, 8.9, 10.8
bow = nose(52.6, 11.2, HALF, 1, MID, 20, 2.25)
wall = [(41.6, bow[0][1]), *bow, (41.6, NORTH)]


def along(line, s):
    p = shapely.LineString(line).interpolate(s)
    return (p.x, p.y)


def even(line, k):
    """The same line cut into equal lengths, so each piece holds one window."""
    long = shapely.LineString(line).length
    return [along(line, long * i / k) for i in range(k + 1)]


bays = even(wall, 23)
for i, (a, b) in enumerate(zip(bays, bays[1:])):
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    if i < 19:
        S.wall(a, b, SHOP, 14.3, [dict(at=long / 2, sill=5.9, wide=1.45, spring=7.3, arch="flat", lights=3, stone=WHITE, bar=0.07)], kind=WHITE, deep=0.2)
        o, p = (long / 2 - 0.68, long / 2 + 0.68)
        put = lambda s, z, back=0.15: (a[0] + d[0] * s - d[1] * back, a[1] + d[1] * s + d[0] * back, z)
        S.quad(BLUE, put(o, 7.9), put(p, 7.9), put(p, 11.0), put(o, 11.0))
        for z in (6.7, 7.9, 9.45, 11.0, 12.1):
            beam(WHITE, put(o, z, 0.1), put(p, z, 0.1), 0.045, 0.04)
    else:
        S.quad(WHITE, (*a, FOOT), (*b, FOOT), (*b, 14.3), (*a, 14.3))
    S.beam("metal", (*a, 14.3), (*b, 14.3), 0.06)
ring = wall
S.prism("lead", ring, 13.4, 13.45)
band(ring, 13.4, 14.3, 0.2)
S.prism(WHITE, [(41.0, -4.4), *[(52.0 + (u - 52.6) * 0.8, MID + (v - MID) * 0.72) for u, v in bow], (41.0, 8.0)], 13.4, 16.0, cap="lead")
band([(41.0, -4.4), *[(52.0 + (u - 52.6) * 0.8, MID + (v - MID) * 0.72) for u, v in bow], (41.0, 8.0)], 16.0, 16.7)
S.prism(BRICK, [(47.6, 0.2), (52.4, 0.2), (52.4, 5.0), (47.6, 5.0)], 16.0, 17.6, top=False)
S.cone("slate", [(47.1, -0.3), (52.9, -0.3), (52.9, 5.5), (47.1, 5.5)], 17.6, (50, 2.6, 18.9))
S.block(WHITE, U1, LOW - 0.35, 41.6, 0, FOOT, 16.4, cap="lead")
S.block(WHITE, 40.5, 6.5, 42.0, NORTH, FOOT, 14.3)
# Shops all the way round, and the canopy over them.
walk = [(WEST + 0.3, LOW), (U1, LOW), (41.6, bow[0][1]), *bow[:-3]]
glass = shapely.LineString(walk).offset_curve(0.55)
S.block(BLUE, WEST + 0.3, LOW - 0.02, U1 + 5, LOW + 0.3, 3.55, SHOP)
n = 46
pts = even(list(glass.coords), n)
for i, (a, b) in enumerate(zip(pts, pts[1:])):
    S.panes(a, b, 0.35, 3.3, 1.55, 0)
    S.quad("wood", (*a, FOOT), (*b, FOOT), (*b, 0.35), (*a, 0.35))
    S.quad(WHITE, (*a, 3.3), (*b, 3.3), (*b, SHOP), (*a, SHOP))
    S.block(WHITE, a[0] - 0.2, a[1] - 0.2, a[0] + 0.2, a[1] + 0.2, FOOT, SHOP)
roof = [(WEST + 0.3, LOW), (41.6, LOW), *bow[:-3]]
rim = list(shapely.LineString(roof).offset_curve(-2.2).coords)
S.prism(WHITE, roof + rim[::-1], 3.92, 4.12, bottom=True, cap="lead")
rim = even(rim, 110)
for i, (a, b) in enumerate(zip(rim, rim[1:])):
    # The blue valance hangs in small waves.
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    for p, q, z0, z1 in ((a, m, 3.62, 3.5), (m, b, 3.5, 3.62)):
        S.quad(BLUE, (*p, z0), (*q, z1), (*q, 4.2), (*p, 4.2))
        S.quad(BLUE, (*q, z1), (*p, z0), (*p, 4.2), (*q, 4.2))

print(S.write(sys.argv[1], TURN, COLORS), "triangles")
