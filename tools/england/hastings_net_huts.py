"""The net huts of Hastings: the tall black sheds on the Stade where the fishing families dried their nets and sails, and two old boats that stand between them.
Where each hut stands and how tall it is comes from the national laser scan. Boards, doors, hoists and colors follow openly licensed photos on Wikimedia Commons.

x runs east and y north. Heights are above the shingle.
"""
import math, random, sys
from gothic import Stone

S = Stone()
COLORS = {"tar": "#26272a", "board": "#33353a", "slate": "#4a4d50", "moss": "#7d7a45", "door": "#1d1e20", "iron": "#5a4a3e", "wood": "#5b4a3a", "hull": "#a3322a", "white": "#ece8dd", "keel": "#2d2a28", "deck": "#8d7a60", "paint": "#ece8dd"}
rand = random.Random(1834)

# West, south, east, north, and the height of the ridge.
HUTS = [
    (-37, 6.6, -33.8, 9.7, 5.6), (-37, 3.4, -33.8, 6.4, 5.7), (-33.4, 6.6, -30.6, 9.7, 8.3), (-33.4, 3.4, -30.2, 6.4, 7.5),
    (-37, 0, -33.6, 3, 6.7), (-33.3, 0, -30, 3, 5.6), (-36.8, -4.6, -33.6, -1.4, 7.8), (-33.3, -4.6, -30.1, -1.4, 7.7),
    (-36.8, -8.4, -33.6, -5.2, 6.3), (-33.3, -8.4, -30, -5.2, 6.4),
    (-14.4, 9.3, -11.5, 12.2, 6.4), (-11.2, 9.3, -8.5, 12, 5.1), (-14.4, 4.7, -11.3, 8, 8.2), (-11, 4.4, -8.2, 7.2, 8.1),
    (-14.6, 1.3, -11.4, 4.3, 8.4), (-11.1, 1.2, -7.6, 4.1, 8.9), (-14.3, -2.6, -11, 0.9, 8.9), (-10.7, -2.6, -7.6, 0.7, 5.7),
    (17, 12.1, 20.2, 15, 8.9), (20.6, 12, 23.8, 15, 6.4), (17, 8.7, 20.2, 11.8, 7.9), (20.9, 8.6, 24.6, 11.6, 8.7),
    (17, 5.4, 20.2, 8.4, 8.4), (20.6, 5.6, 23.9, 8.2, 5.6), (17.6, 1.9, 21, 5.1, 6.3), (21.3, 1.9, 24.7, 5.1, 6.3), (17.6, -1.6, 21, 1.6, 6.3), (21.3, -1.6, 24.7, 1.6, 6.4),
    (42.2, 4, 45.2, 6.6, 8), (42.2, 1, 45, 3.7, 7.7), (45.3, 1.5, 47.9, 4, 7.6), (45, -1.7, 48.6, 1.2, 8.1),
    (-52.2, -5.2, -48.9, -2.6, 7.8), (-52.2, -2.4, -48.9, 0.3, 8.4), (-52.2, 0.6, -48.9, 3.8, 5.3),
    (-115, 0.1, -111.8, 3.4, 7.8), (-114.6, -3.9, -111.6, -0.2, 3.3), (-114.8, -6.9, -111.6, -4.2, 6.8), (-114.8, -9.8, -111.6, -7.1, 7.1),
    (-103.2, 1.2, -99.9, 4.9, 3.7), (-99.6, 1.2, -96.2, 4.9, 3.7),
]


def hut(w, s, e, n, top, k):
    """Overlapping boards, darker and lighter in turn, under a steep roof whose ridge runs one way or the other."""
    w, s, e, n = w + 0.05, s + 0.05, e - 0.05, n - 0.05
    along = k % 3 != 0  # the gable looks at the sea and the road, or to the sides
    half = ((e - w) if along else (n - s)) / 2
    rise = half * rand.uniform(0.8, 1.0) if top > 4.5 else half * 0.55
    eaves = top - rise
    corners = [(w, s), (e, s), (e, n), (w, n)]
    rows = max(6, round(eaves / 0.42))
    for a, b in zip(corners, corners[1:] + corners[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        long = math.hypot(dx, dy)
        out = (dy / long * 0.05, -dx / long * 0.05)
        for i in range(rows):
            z0, z1 = eaves * i / rows, eaves * (i + 1) / rows
            S.quad("board" if i % 2 else "tar", (a[0] + out[0], a[1] + out[1], z0), (b[0] + out[0], b[1] + out[1], z0), (b[0], b[1], z1), (a[0], a[1], z1))
    mx, my = (w + e) / 2, (s + n) / 2
    o = 0.18
    cover = "moss" if k % 5 == 2 else "slate"
    if along:
        S.tri("board", (w, s, eaves), (e, s, eaves), (mx, s, top)); S.tri("board", (e, n, eaves), (w, n, eaves), (mx, n, top))
        d = o * rise / half
        S.quad(cover, (w - o, s - o, eaves - d), (mx, s - o, top), (mx, n + o, top), (w - o, n + o, eaves - d))
        S.quad(cover, (mx, s - o, top), (e + o, s - o, eaves - d), (e + o, n + o, eaves - d), (mx, n + o, top))
        faces = [((mx, s), (0, -1)), ((mx, n), (0, 1))]
    else:
        S.tri("board", (e, s, eaves), (e, n, eaves), (e, my, top)); S.tri("board", (w, n, eaves), (w, s, eaves), (w, my, top))
        d = o * rise / half
        S.quad(cover, (w - o, s - o, eaves - d), (e + o, s - o, eaves - d), (e + o, my, top), (w - o, my, top))
        S.quad(cover, (w - o, my, top), (e + o, my, top), (e + o, n + o, eaves - d), (w - o, n + o, eaves - d))
        faces = [((e, my), (1, 0)), ((w, my), (-1, 0))]
    # A door on each floor, one above the other, and the beam that the nets were pulled up by.
    (x, y), (ox, oy) = faces[k % 2]
    ax, ay = -oy, ox
    z = 0.1
    while z + 1.75 < eaves:
        door(x + ox * 0.09, y + oy * 0.09, ax, ay, 0.42, z, z + 1.7)
        z += 2.35
    if top > 7:
        S.beam("wood", (x, y, top - 0.65), (x + ox * 0.8, y + oy * 0.8, top - 0.65), 0.07, 0.14)


def door(x, y, ax, ay, half, low, high):
    a, b = (x - ax * half, y - ay * half), (x + ax * half, y + ay * half)
    S.quad("door", (*a, low), (*b, low), (*b, high), (*a, high))
    for z in (low + 0.3, high - 0.35):
        S.quad("iron", (a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], z + 0.05), (a[0], a[1], z + 0.05))


def boat(x, y, turn, long=8.4, wide=2.9, color="hull"):
    """A clinker-built beach boat with a round bow, propped up on the shingle."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    at = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)
    stations = [(-0.5, 0.62), (-0.42, 0.8), (-0.2, 0.98), (0.05, 1.0), (0.28, 0.86), (0.42, 0.5), (0.5, 0.04)]
    levels = [(0.35, 0.12, "keel"), (0.7, 0.62, "keel"), (1.15, 0.88, color), (1.55, 0.97, "white"), (1.75, 1.0, "white")]
    sheer = lambda t: 0.75 * abs(t * 2) ** 2.2
    for (t0, w0), (t1, w1) in zip(stations, stations[1:]):
        for (z0, p0, _), (z1, p1, kind) in zip(levels, levels[1:]):
            for side in (1, -1):
                q = [at(t0 * long, side * w0 * p0 * wide / 2, z0 + sheer(t0) * p0), at(t1 * long, side * w1 * p0 * wide / 2, z0 + sheer(t1) * p0),
                     at(t1 * long, side * w1 * p1 * wide / 2, z1 + sheer(t1) * p1), at(t0 * long, side * w0 * p1 * wide / 2, z1 + sheer(t0) * p1)]
                S.quad(kind, *(q if side < 0 else q[::-1]))
        z = 1.5
        S.quad("deck", at(t0 * long, -w0 * wide / 2, z + sheer(t0)), at(t1 * long, -w1 * wide / 2, z + sheer(t1)), at(t1 * long, w1 * wide / 2, z + sheer(t1)), at(t0 * long, w0 * wide / 2, z + sheer(t0)))
    w = 0.62 * wide / 2
    S.quad(color, at(-long / 2, w * 0.12, 1.1), at(-long / 2, -w * 0.12, 1.1), at(-long / 2, -w, 2.5), at(-long / 2, w, 2.5))
    S.beam("keel", at(-long / 2, 0, 0.3), at(long * 0.46, 0, 0.3), 0.09, 0.3)
    a, b = at(-2.9, -0.8, 0), at(-1.1, 0.8, 0)
    plan = [at(u, v, 0)[:2] for u, v in ((-2.9, -0.8), (-1.1, -0.8), (-1.1, 0.8), (-2.9, 0.8))]
    S.prism("white", plan, 1.6, 3.5, cap=color)
    S.beam("wood", at(0.9, 0, 1.5), at(0.9, 0, 6.6), 0.08, 0.16)
    for u in (-2.2, 1.6):
        for side in (1, -1):
            S.beam("wood", at(u, side * 1.7, 0), at(u, side * 1.15, 1.3), 0.07, 0.14)


for k, h in enumerate(HUTS):
    hut(*h, k)
boat(-22, 6.2, 82)
boat(-24.5, -3.5, 100, 7.2, 2.6, "wood")

print(S.write(sys.argv[1], 0, COLORS), "triangles")
