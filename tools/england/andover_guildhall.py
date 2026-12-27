"""The Guildhall in Andover: a square hall of Bath stone on an arcade, with four Greek Doric columns and a clock in its pediment above the High Street.
Its size and heights are measured in the national laser scan. The windows, columns, clock and weathervane follow openly licensed photographs on Wikimedia Commons.

u runs east along the front, v runs north. Heights are above the square.
"""
import math, sys
from gothic import Stone
from homes import kit
from side import sides

TURN, FOOT = 5, -1.2
S = Stone()
Side = sides(S)
sash = kit(S, FOOT)[0]
COLORS = {"ashlar": "#bfb094", "stone": "#aea086", "paint": "#ece9e2", "lead": "#7f868c", "slate": "#686d72", "glass": "#3b454d", "metal": "#33363a", "gold": "#b58f45", "wood": "#2e2a28"}
U0, U1, V0, V1 = -10.25, 6.75, -6.7, 10.3
M = (U0 + U1) / 2
BAND, TOP = 5.05, 11.95


def arcade(w, spots, low=0.0, blind=(), high=BAND, wide=2.1, spring=3.0):
    """The round-arched openings of the ground floor in smooth blocks with deep joints."""
    r = wide / 2
    S.wall(tuple(w.a), tuple(w.b), FOOT, high, [dict(at=x, sill=low if i not in blind else spring - 0.1, wide=wide, spring=spring - low if i not in blind else 0.1, arch="round", lights=2, stone="paint", bar=0.12, hood=False) for i, x in enumerate(spots)], kind="ashlar", deep=0.5)
    # The blocks around each arch, seven to an arch.
    for x in spots:
        for k in range(7):
            a, b = (math.pi * (k + e) / 7 for e in (0.035, 0.965))
            reach = 0.72 if k != 3 else 0.86
            ring = [(x + (r + d) * math.cos(t), spring + (r + d) * math.sin(t)) for d, t in ((0.03, a), (reach, a), (reach, b), (0.03, b))]
            w.wedge("ashlar", ring, 0.06)
    # The courses between the arches.
    edges = [0.0] + [e for x in spots for e in (x - r, x + r)] + [w.long]
    for i in range(0, len(edges), 2):
        for k in range(5):
            z = 0.35 + k * 0.54
            if edges[i + 1] - edges[i] > 0.2:
                w.slab("ashlar", edges[i] - (0.06 if i == 0 else 0), edges[i + 1] + (0.06 if i == len(edges) - 2 else 0), z, z + 0.48, 0.06)
    w.slab("stone", -0.12, w.long + 0.12, FOOT, 0.32, 0.12)
    # White panels under the glass, and the fan above it.
    for i, x in enumerate(spots):
        if i not in blind:
            for s in (-1, 1):
                w.slab("paint", x + s * r * 0.5 - r * 0.45, x + s * r * 0.5 + r * 0.45, 0.02, 0.95, -0.24, -0.4)
            w.slab("paint", x - r + 0.02, x + r - 0.02, spring - 0.12, spring + 0.04, -0.2, -0.4)
        for k in range(1, 6):
            a = math.pi * k / 6
            S.beam("paint", w(x + 0.3 * math.cos(a), -0.26, spring + 0.3 * math.sin(a)), w(x + (r - 0.04) * math.cos(a), -0.26, spring + (r - 0.04) * math.sin(a)), 0.035, 0.035)


def upper(w, spots):
    """The tall windows of the hall in their stone frames, under a plain cornice."""
    S.wall(tuple(w.a), tuple(w.b), BAND, TOP, [dict(sash(x, 6.5, 1.37, 3.45), sash=6) for x in spots], kind="ashlar", deep=0.45)
    for x in spots:
        for s in (-1, 1):
            w.slab("ashlar", x + s * 0.86 - 0.17, x + s * 0.86 + 0.17, 6.4, 10.15, 0.05)
        w.slab("ashlar", x - 1.03, x + 1.03, 9.95, 10.2, 0.05)
        w.slab("stone", x - 1.1, x + 1.1, 6.25, 6.42, 0.16)
        w.slab("ashlar", x - 1.0, x + 1.0, 5.55, 6.25, 0.04)
    w.slab("stone", -0.2, w.long + 0.2, BAND - 0.02, BAND + 0.42, 0.2)
    w.slab("ashlar", -0.06, w.long + 0.06, 10.75, 10.9, 0.08)
    for out, z in ((0.14, 11.5), (0.3, 11.66), (0.5, 11.84)):
        w.slab("stone", -out, w.long + out, z, z + 0.2, out)
    w.slab("ashlar", -0.02, w.long + 0.02, 12.04, 12.5, 0.02, -0.4)
    w.slab("lead", -0.06, w.long + 0.06, 12.5, 12.56, 0.06, -0.44)


south, east, north, west = Side((U0, V0), (U1, V0)), Side((U1, V0), (U1, V1)), Side((U1, V1), (U0, V1)), Side((U0, V1), (U0, V0))
FIVE = [8.5 + x for x in (-6.5, -3.2, 0, 3.2, 6.5)]
arcade(south, FIVE), arcade(east, FIVE), arcade(west, FIVE), arcade(north, [FIVE[0], FIVE[4]], blind=(0, 1))
for w in (south, east, north, west):
    upper(w, FIVE)
# The front: four columns on the band, their beam and the pediment with the clock.
f = south
f.slab("stone", 8.5 - 5.5, 8.5 + 5.5, BAND - 0.02, BAND + 0.42, 0.72)
for x in (-4.72, -1.57, 1.57, 4.72):
    at = f(8.5 + x, 0.34, 0)[:2]
    flutes = 20
    for k in range(9):
        z0, z1 = (BAND + 0.42 + 5.0 * (k + e) / 9 for e in (0, 1))
        r0, r1 = (0.46 - 0.1 * ((k + e) / 9) ** 1.5 for e in (0, 1))
        for j in range(flutes):
            p, m, q = (2 * math.pi * (j + e) / flutes for e in (0, 0.5, 1))
            spot = lambda r, a, z, cut=1.0: (at[0] + r * cut * math.cos(a), at[1] + r * cut * math.sin(a), z)
            S.quad("ashlar", spot(r0, p, z0), spot(r0, m, z0, 0.93), spot(r1, m, z1, 0.93), spot(r1, p, z1))
            S.quad("ashlar", spot(r0, m, z0, 0.93), spot(r0, q, z0), spot(r1, q, z1), spot(r1, m, z1, 0.93))
    S.turned([(0.36, 10.44), (0.4, 10.5), (0.56, 10.66), (0.58, 10.7)], "ashlar", 28, at)
    f.slab("ashlar", 8.5 + x - 0.6, 8.5 + x + 0.6, 10.7, 10.86, 0.94, -0.02)
f.slab("ashlar", 8.5 - 5.25, 8.5 + 5.25, 10.86, 11.55, 0.8)
for x in (-4.7, -1.57, 1.57, 4.7):
    # The small wreaths on the beam.
    f.disk("stone", 8.5 + x, 11.2, 0.2, 0.84, 0.12, 14)
for out, z in ((0.9, 11.55), (1.15, 11.7), (1.3, 11.84)):
    f.slab("stone", 8.5 - 4.5 - out, 8.5 + 4.5 + out, z, z + 0.2, out)
half, low, apex = 5.85, 12.04, 13.75
tympanum = [(8.5 - 5.3, low), (8.5 + 5.3, low), (8.5, apex - 0.2)]
S.tri("ashlar", *(f(x, 0.82, z) for x, z in tympanum))
for s in (-1, 1):
    a, b = (8.5 + s * half, low - 0.06), (8.5, apex)
    for out, thick, up in ((1.05, 0.16, 0.0), (1.32, 0.13, 0.16)):
        c = [f(a[0], out, a[1] + up), f(b[0], out, b[1] + up), f(b[0], out, b[1] + up + thick), f(a[0], out, a[1] + up + thick)]
        r = [f(a[0], -0.4, a[1] + up), f(b[0], -0.4, b[1] + up), f(b[0], -0.4, b[1] + up + thick), f(a[0], -0.4, a[1] + up + thick)]
        flip = 1 if s < 0 else -1
        S.quad("stone", *c[::flip])
        S.quad("lead" if up else "stone", *(c[3], c[2], r[2], r[3])[::flip])
        S.quad("stone", *(c[1], c[0], r[0], r[1])[::flip])
clock = (8.5, 12.82)
f.disk("stone", *clock, 0.68, 1.0, 0.52), f.disk("stone", *clock, 0.68, 0.92), f.disk("paint", *clock, 0.53, 0.97)
for k in range(12):
    a = math.pi * k / 6
    S.beam("metal", f(clock[0] + 0.38 * math.cos(a), 0.99, clock[1] + 0.38 * math.sin(a)), f(clock[0] + 0.48 * math.cos(a), 0.99, clock[1] + 0.48 * math.sin(a)), 0.02, 0.01)
for a, long in ((math.radians(-20), 0.4), (math.radians(150), 0.27)):
    S.beam("metal", f(*clock[:1], 1.0, clock[1]), f(clock[0] + long * math.cos(a), 1.0, clock[1] + long * math.sin(a)), 0.03, 0.01)
# The low roof behind the parapet, and the roof of the portico that runs into it.
inside = [(U0 + 0.4, V0 + 0.4), (U1 - 0.4, V0 + 0.4), (U1 - 0.4, V1 - 0.4), (U0 + 0.4, V1 - 0.4)]
S.prism("lead", inside, 11.8, 12.02)
eaves = [(U0 + 0.9, V0 + 0.9), (U1 - 0.9, V0 + 0.9), (U1 - 0.9, V1 - 0.9), (U0 + 0.9, V1 - 0.9)]
r0, r1 = (M, V0 + 7.2, 14.0), (M, V1 - 7.2, 14.0)
S.tri("slate", (*eaves[0], 12.0), (*eaves[1], 12.0), r0), S.tri("slate", (*eaves[2], 12.0), (*eaves[3], 12.0), r1)
S.quad("slate", (*eaves[1], 12.0), (*eaves[2], 12.0), r1, r0), S.quad("slate", (*eaves[3], 12.0), (*eaves[0], 12.0), r0, r1)
back = lambda x, z: (M + x, V0 + 5.4, z)
front = lambda x, z: (M + x, V0 - 0.2, z)
for s in (-1, 1):
    q = [front(s * 5.5, 12.1), front(0, 13.86), back(0, 13.86), back(s * 5.5, 12.1)]
    S.quad("slate", *q[::-s])
S.block("stone", U1 - 3.2, V1 - 3.4, U1 - 2.4, V1 - 2.0, 12.0, 14.3)
# The weathervane with its little ship, and the flagpole.
v = (M, V0 - 0.3)
S.beam("metal", (*v, 13.8), (*v, 16.3), 0.045, 0.045)
for a, b in (((-0.6, 0), (0.6, 0)), ((0, -0.6), (0, 0.6))):
    S.beam("metal", (v[0] + a[0], v[1] + a[1], 14.6), (v[0] + b[0], v[1] + b[1], 14.6), 0.025, 0.025)
S.beam("gold", (v[0] - 0.7, v[1], 15.25), (v[0] + 0.75, v[1], 15.25), 0.03, 0.03)
S.turned([(0.0, 14.1), (0.12, 14.2), (0.0, 14.32)], "gold", 10, v)
hull = [(-0.42, 15.45), (0.42, 15.45), (0.55, 15.7), (-0.6, 15.8)]
sails = [(-0.36, 15.82), (0.36, 15.78), (0.28, 16.5), (-0.28, 16.5)]
for ring in (hull, sails):
    p = [(v[0] + x, v[1], z) for x, z in ring]
    S.quad("gold", *p), S.quad("gold", *p[::-1])
S.beam("paint", (M + 0.9, V0 + 1.2, 12.5), (M + 0.9, V0 + 1.2, 20.5), 0.05, 0.05)
# The entrance at the back: a low block with three arches under its own pediment.
P = 3.0
w0, w1, w2 = Side((M + 5.35, V1), (M + 5.35, V1 + P)), Side((M + 5.35, V1 + P), (M - 5.35, V1 + P)), Side((M - 5.35, V1 + P), (M - 5.35, V1))
arcade(w1, [5.35 - 3.3, 5.35, 5.35 + 3.3], blind=(0, 2), high=4.8, wide=1.9, spring=2.9)
for w in (w0, w2):
    arcade(w, [], high=4.8)
for w in (w0, w1, w2):
    for out, z in ((0.12, 4.42), (0.3, 4.6)):
        w.slab("stone", -out, w.long + out, z, z + 0.2, out)
peak = 6.2
S.tri("ashlar", w1(-0.1, 0.02, 4.8), w1(10.8, 0.02, 4.8), w1(5.35, 0.02, peak - 0.12))
for s in (-1, 1):
    a, b = (5.35 + s * 5.7, 4.72), (5.35, peak)
    flip = 1 if s < 0 else -1
    c = [w1(a[0], 0.34, a[1]), w1(b[0], 0.34, b[1]), w1(b[0], 0.34, b[1] + 0.2), w1(a[0], 0.34, a[1] + 0.2)]
    r = [w1(a[0], -P, a[1]), w1(b[0], -P, b[1]), w1(b[0], -P, b[1] + 0.2), w1(a[0], -P, a[1] + 0.2)]
    S.quad("stone", *c[::flip]), S.quad("lead", *(c[3], c[2], r[2], r[3])[::flip]), S.quad("stone", *(c[1], c[0], r[0], r[1])[::flip])
# The door between the arches, and two steps at the front.
for x0, z in ((9.2, 0.16), (8.9, 0.3)):
    S.block("stone", M - x0 + 0.7, V0 - 0.9 + (0.45 if z > 0.2 else 0), M + x0 - 0.7, V0 + 0.1, FOOT, z)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
