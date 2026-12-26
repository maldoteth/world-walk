"""Hythe Pier: 640 m of planks on iron legs across the mud of Southampton Water, with the oldest pier train in the world, the arched canopy at its end and the landing for the ferry.
Plan and heights are measured in the national laser scan. The railings, the train and the colors follow openly licensed photos on Wikimedia Commons.

u runs out along the pier and v to its left. Heights are above Ordnance Datum, until `write` moves the model's zero to the water.
"""
import math, sys
import numpy as np
from pier import Pier

SEA, TURN, DECK = 0.5, 47.66, 4.2
SHORE, HEAD, LAND, TRACK = -575.0, -25.0, 2.4, -1.9
MIDDLE = -290.0  # The model hangs from the middle, so people on the shore and on the ferry both see it up close.
S = Pier(DECK, SEA)
COLORS = {"paint": "#f1eee4", "paint-green": "#b9d0a4", "paint-dark": "#2f6a4a", "metal-legs": "#6e4a38", "metal-rail": "#6a5a50", "lead": "#5f6a63", "wood-deck": "#9a8d7c", "wood-dark": "#5d4f43", "glass": "#2c3a40", "lamp": "#ffe6b0", "paint-red": "#c23a33", "paint-blue": "#31507a", "slate": "#6b7074"}
CROSS = (TRACK, LAND)


def planks(u0, u1, v0, v1, z=DECK, kind="wood-deck", thick=0.12):
    S.block(kind, u0, v0, u1, v1, z - thick, z, bottom=True)


def rail(a, b, z=DECK, every=1.55):
    """The pale green railing. Its uprights curve outward like ribs. The line has the deck on its left."""
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    d = (b - a) / long
    n = np.array([d[1], -d[0]])
    at = lambda s, out, up: (*(a + d * s + n * out), z + up)
    for out, up, r in ((0.2, 1.18, 0.035), (0.24, 0.78, 0.018), (0.12, 0.42, 0.018), (0.02, 0.12, 0.018)):
        S.beam("paint-green", at(0, out, up), at(long, out, up), r)
    k = max(1, round(long / every))
    for i in range(k + 1):
        s = long * i / k
        S.beam("paint-green", at(s, 0, -0.1), at(s, 0.26, 0.62), 0.03, 3)
        S.beam("paint-green", at(s, 0.26, 0.62), at(s, 0.2, 1.18), 0.03, 3)


def legs(us, v0, v1, foot=SEA - 4):
    for i, u in enumerate(us):
        for v in (v0, v1):
            S.beam("metal-legs", (u, v, foot), (u, v, DECK - 0.55), 0.16, 6)
        S.beam("metal-legs", (u, v0, DECK - 0.72), (u, v1, DECK - 0.72), 0.13)
        S.beam("metal-legs", (u, v0, SEA + 0.7), (u, v1, DECK - 0.9), 0.035, 3)
        S.beam("metal-legs", (u, v1, SEA + 0.7), (u, v0, DECK - 0.9), 0.035, 3)
        if i % 2 and i + 1 < len(us):
            w = us[i + 1]
            for v in (v0, v1):
                S.beam("metal-legs", (u, v, SEA + 0.7), (w, v, DECK - 0.9), 0.03, 3)
                S.beam("metal-legs", (w, v, SEA + 0.7), (u, v, DECK - 0.9), 0.03, 3)


# The long deck: planks for people on the left, the track on open sleepers on the right.
WALK = -0.25
planks(SHORE, HEAD, WALK, LAND)
for v in (TRACK + 0.12, WALK + 0.05, LAND - 0.12):
    S.block("wood-dark", SHORE, v - 0.11, HEAD, v + 0.11, DECK - 0.55, DECK - 0.1, bottom=True)
for u in np.arange(SHORE + 0.4, HEAD, 0.95):
    S.block("wood-dark", u - 0.12, TRACK, u + 0.12, WALK, DECK - 0.14, DECK - 0.02, bottom=True)
for v in (-1.38, -0.77):
    S.beam("metal-rail", (SHORE, v, DECK + 0.03), (9, v, DECK + 0.03), 0.045)
S.beam("metal-rail", (SHORE, TRACK + 0.14, DECK + 0.12), (HEAD, TRACK + 0.14, DECK + 0.12), 0.04)
rail((HEAD, LAND), (SHORE, LAND))
rail((SHORE, TRACK), (HEAD, TRACK))
legs(np.arange(SHORE + 10, HEAD, 6.1), TRACK + 0.2, LAND - 0.2)
# White posts keep people off the track, and the lamps stand among them.
for i, u in enumerate(np.arange(SHORE + 4, HEAD, 3.05)):
    tall = 5.2 if i % 8 == 0 else 1.05
    S.beam("paint", (u, WALK, DECK), (u, WALK, DECK + tall), 0.07 if tall > 2 else 0.05, 5)
    if tall > 2:
        S.beam("paint", (u, WALK, DECK + 5.1), (u, WALK + 0.75, DECK + 5.25), 0.045, 4)
        S.block("metal-rail", u - 0.17, WALK + 0.35, u + 0.17, WALK + 1.0, DECK + 5.2, DECK + 5.36, bottom=True)
        S.block("lamp", u - 0.13, WALK + 0.4, u + 0.13, WALK + 0.95, DECK + 5.13, DECK + 5.2, bottom=True)


def coach(u0, long, cab=0, motor=False):
    """A narrow coach with open sides and a rounded roof, or the little electric engine."""
    v0, v1, z = -1.78, -0.4, DECK + 0.1
    S.block("metal-rail", u0 + 0.1, v0 + 0.2, u0 + long - 0.1, v1 - 0.2, z, z + 0.3, bottom=True)
    for w in (0.8, long - 0.8):
        for v in (-1.38, -0.77):
            S.turned([(0.01, z - 0.04), (0.22, z - 0.04), (0.22, z + 0.02), (0.01, z + 0.02)], "metal-rail", 8, (u0 + w, v))
    if motor:
        S.prism("paint-dark", [(u0, v0 + 0.1), (u0 + long, v0 + 0.1), (u0 + long, v1 - 0.1), (u0, v1 - 0.1)], z + 0.25, z + 1.15)
        S.prism("metal-rail", [(u0 + 0.5, v0 + 0.3), (u0 + long - 0.5, v0 + 0.3), (u0 + long - 0.5, v1 - 0.3), (u0 + 0.5, v1 - 0.3)], z + 1.15, z + 1.4)
        return
    n = max(3, round(long / 1.05))
    corners = [(u0, v0), (u0 + long, v0), (u0 + long, v1), (u0, v1)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        side = math.dist(a, b)
        k = n if side > 2 else 2
        S.wall(a, b, z + 0.25, z + 2.05, [dict(at=side * (i + 0.5) / k, sill=z + 1.08, wide=side / k * 0.78, spring=0.72, arch="flat", hood=False) for i in range(k)], kind="paint-dark", deep=0.06)
        S.beam("paint", (*a, z + 1.0), (*b, z + 1.0), 0.03, 3)
    arc = [(v0 - 0.08 + (v1 - v0 + 0.16) * i / 6, z + 2.05 + 0.24 * math.sin(math.pi * i / 6)) for i in range(7)]
    for (a, za), (b, zb) in zip(arc, arc[1:]):
        S.quad("lead", (u0 - 0.1, a, za), (u0 + long + 0.1, a, za), (u0 + long + 0.1, b, zb), (u0 - 0.1, b, zb))
    for u, turn in ((u0 - 0.1, 1), (u0 + long + 0.1, -1)):
        for (a, za), (b, zb) in zip(arc, arc[1:]):
            f = [(u, a, z + 2.05), (u, b, z + 2.05), (u, b, zb), (u, a, za)]
            S.quad("paint-dark", *(f if turn < 0 else f[::-1]))


# The train is on its way to the ferry.
u = -345.0
coach(u, 3.2, motor=True)
for long in (5.4, 5.4, 5.4, 5.9):
    u += 3.6 if u == -345.0 else 5.75
    coach(u, long)

# The pier head: a wider deck, a green workshop beside the track, white rooms, and the arch that says where you are.
planks(HEAD, 14, -8.6, 6.9)
S.block("wood-dark", HEAD, -8.6, 14, -8.2, DECK - 0.6, DECK - 0.1, bottom=True)
S.block("wood-dark", HEAD, 6.5, 14, 6.9, DECK - 0.6, DECK - 0.1, bottom=True)
for v in (-8.2, -3.2, 1.7):
    legs(np.arange(HEAD + 1, 14, 4.2), v, v + 4.7)
rail((HEAD, -8.6), (14, -8.6))
rail((14, -8.6), (14, 3.0))
rail((9, 6.9), (HEAD, 6.9))
shed = dict(wide=0.95, spring=0.85, arch="flat", hood=False, lights=2)


def hut(u0, v0, u1, v1, eaves, top, kind, windows):
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
        long = math.dist(a, b)
        k = round(long / 3.0) if long > 4.5 else 1
        S.wall(a, b, DECK, eaves, [dict(shed, at=long * (i + 0.5) / k, sill=DECK + 1.25) for i in range(k)] if windows else [], kind=kind, deep=0.12)
    m = (v0 + v1) / 2
    S.ridge((u0, m), (u1, m), (v1 - v0) / 2 + 0.25, eaves, top, kind="lead")
    for u, s in ((u0, 1), (u1, -1)):
        f = [(u, v1, eaves), (u, v0, eaves), (u, m, top)]
        S.tri(kind, *(f if s > 0 else f[::-1]))


hut(-6.4, -7.0, 9.2, -2.4, 7.0, 7.75, "paint-dark", True)
hut(HEAD + 0.6, -6.3, -6.8, -2.5, 6.9, 7.45, "paint-dark", True)
hut(HEAD + 0.6, 2.7, -7.2, 5.2, 6.7, 7.2, "paint", True)
m = 12
arc = [(-2.5 + 5.2 * i / m, 6.85 + 1.0 * math.sin(math.pi * i / m)) for i in range(m + 1)]
for (a, za), (b, zb) in zip(arc, arc[1:]):
    glass = "paint" if not 4 <= arc.index((a, za)) <= 7 else "glass"
    S.quad(glass, (HEAD, a, za), (-7, a, za), (-7, b, zb), (HEAD, b, zb))
    S.quad("paint", (HEAD, b, zb - 0.06), (-7, b, zb - 0.06), (-7, a, za - 0.06), (HEAD, a, za - 0.06))
for u, s in ((HEAD - 0.12, 1), (-6.9, -1)):
    # The white boards at both ends, cut to an arch.
    for i in range(m):
        (a, za), (b, zb) = arc[i], arc[i + 1]
        low = lambda v: 5.6 + 1.35 * math.sqrt(max(0.0, 1 - ((v - 0.1) / 2.6) ** 2))
        f = [(u, a, low(a)), (u, b, low(b)), (u, b, zb + 0.28), (u, a, za + 0.28)]
        S.quad("paint", *f)
        S.quad("paint", *f[::-1])
    S.quad("paint-blue", *[(u - 0.05 * s, v, z) for v, z in ((-0.85, 7.35), (1.05, 7.35), (1.05, 7.62), (-0.85, 7.62))][:: -s])
for u in np.arange(HEAD + 0.4, -7, 3.6):
    for v in (-2.45, 2.65):
        S.beam("paint", (u, v, DECK), (u, v, 6.9), 0.08)
        S.beam("metal-rail", (u, v, 6.1), (u, v + (0.8 if v < 0 else -0.8), 6.95), 0.04, 3)

# The landing: stairs and a sloping bridge down to the floating stage where the ferry ties up.
planks(5, 14, 6.9, 12.5)
legs(np.arange(6, 14.5, 4), 7.4, 12.0)
rail((14, 3.0), (14, 12.5))
rail((5, 12.5), (5, 6.9))
STAGE = SEA + 1.35
a, b = (9.3, 12.4, DECK), (9.3, 21.0, STAGE)
S.quad("wood-deck", (8.2, *a[1:]), (10.4, *a[1:]), (10.4, *b[1:]), (8.2, *b[1:]))
S.quad("wood-dark", (10.4, a[1], a[2] - 0.2), (8.2, a[1], a[2] - 0.2), (8.2, b[1], b[2] - 0.2), (10.4, b[1], b[2] - 0.2))
for u in (8.2, 10.4):
    for up in (0.15, 0.65, 1.12):
        S.beam("paint", (u, a[1], a[2] + up), (u, b[1], b[2] + up), 0.05)
    for t in np.linspace(0, 1, 7):
        v, z = a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
        S.beam("paint", (u, v, z), (u, v, z + 1.12), 0.04, 3)
S.block("metal-rail", 4.5, 17.5, 21.5, 27.5, SEA - 0.4, STAGE, bottom=True)
S.block("wood-deck", 4.5, 17.5, 21.5, 27.5, STAGE - 0.05, STAGE + 0.03)
for u, v in ((4.2, 17.2), (4.2, 27.8), (21.8, 17.2), (21.8, 27.8), (13, 27.9)):
    S.beam("metal-legs", (u, v, SEA - 4), (u, v, 6.6), 0.24, 8)
    S.cone("paint", [(u + 0.3 * math.cos(q), v + 0.3 * math.sin(q)) for q in np.arange(0, 6.28, 0.785)], 6.6, (u, v, 7.0))
S.room([(14, 18), (20.2, 18), (20.2, 27), (14, 27)], STAGE, 5.4, bays=1.9, sill=0.95, head=0.4, trim="paint", roof="lead")
S.faces = {kind: [tuple((p[0] - MIDDLE, p[1], p[2]) for p in face) for face in faces] for kind, faces in S.faces.items()}
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
