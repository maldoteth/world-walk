"""St Michael's Church in Camberley, from 1851: grey stone, one great clay roof that sweeps down over both aisles, small gables over the aisle windows, and a brown stone tower whose broach spire is 36 meters tall.
The plan, every roof and the spire are measured in the national laser scan. The windows, buttresses and trim follow openly licensed photographs on Wikimedia Commons.

u runs along the nave toward the altar, v runs across it to the north. Heights are above the ground beside the nave.
"""
import math, sys
from gothic import Stone
from homes import kit
from side import sides

TURN = 0
S = Stone()
Side = sides(S)
FOOT = -2.4
house, dormer = (kit(S, FOOT)[i] for i in (3, 4))
COLORS = {"ashlar": "#a59d8b", "tower stone": "#9d8a68", "stone": "#c8bea4", "spire stone": "#a39a85", "roof tile": "#6d4a3c", "glass": "#2d333a", "wood": "#4a3527", "timber": "#4b3a2f", "metal": "#26282b", "gold": "#c9a04a", "lead": "#8f9396", "paint": "#d9d2c0"}
arch = lambda at, sill, wide, spring, lights=1, **k: dict(at=at, sill=sill, wide=wide, spring=spring, arch="point", lights=lights, stone="stone", bar=0.1, **k)

# The nave and its aisles under one roof. PROFILE goes from the south eaves over the ridge to the north eaves.
W, E = -10.2, 12.5
PROFILE = [(-11.8, 2.9), (-7.9, 5.65), (-3.35, 11.3), (1.2, 5.65), (5.1, 2.9)]
SV, NV = PROFILE[0][0], PROFILE[-1][0]
GABLES = (-7.0, -2.0, 3.3, 8.7)


def end(u, out, windows):
    """The west or east wall of the nave, with a stone coping along the whole roof line."""
    a, b = ((u, SV), (u, NV)) if out > 0 else ((u, NV), (u, SV))
    x = lambda v: v - SV if out > 0 else NV - v
    S.wall(a, b, FOOT, 2.9, [dict(w, at=x(w["at"])) for w in windows], kind="ashlar", gable=sorted(((x(v), z + 0.12) for v, z in PROFILE), reverse=True))
    for (v0, z0), (v1, z1) in zip(PROFILE, PROFILE[1:]):
        S.beam("stone", (u - out * 0.1, v0, z0 + 0.24), (u - out * 0.1, v1, z1 + 0.24), 0.24, 0.13)
    S.block("stone", u - 0.25, -3.6, u + 0.15, -3.1, 11.2, 11.95)


end(W, -1, [arch(-9.9, 1.3, 1.3, 1.5, 2), arch(3.2, 1.3, 1.3, 1.5, 2)])
end(E, 1, [arch(-9.4, 1.5, 1.4, 1.5, 2)])
for (v0, z0), (v1, z1) in zip(PROFILE, PROFILE[1:]):
    if v0 == SV:
        v0, z0 = v0 - 0.3, z0 - 0.21
    if v1 == NV:
        v1, z1 = v1 + 0.3, z1 - 0.21
    S.quad("roof tile", (W, v0, z0 + 0.12), (E, v0, z0 + 0.12), (E, v1, z1 + 0.12), (W, v1, z1 + 0.12))
S.beam("roof tile", (W, -3.35, 11.5), (E, -3.35, 11.5), 0.12, 0.1)

# The aisle walls. Each window stands in a gable of its own, and its small roof runs back into the big one.
for v, o in ((SV, -1), (NV, 1)):
    at = lambda u, out=0.0: (u, v + o * out)
    put = lambda p, q: (p, q) if o < 0 else (q, p)
    cuts = [W] + [c for g in GABLES for c in (g - 1.2, g + 1.2)] + [E]
    for k in range(0, len(cuts) - 1):
        a, b = put(at(cuts[k]), at(cuts[k + 1]))
        if k % 2:
            c, d = a, b
            a, b = put(at(cuts[k], 0.34), at(cuts[k + 1], 0.34))
            S.wall(c, a, FOOT, 2.75, [], kind="ashlar"), S.wall(b, d, FOOT, 2.75, [], kind="ashlar")
            S.wall(a, b, FOOT, 2.9, [arch(1.2, 1.15, 1.35, 1.7, 2)], kind="ashlar", gable=5.15)
        else:
            S.wall(a, b, FOOT, 2.9, [], kind="ashlar")
    for g in GABLES:
        back = 3.5
        for s in (-1, 1):
            q = [at(g + s * 1.42, 0.6) + (2.6,), at(g, 0.6) + (5.25,), at(g, -back) + (5.25,), at(g + s * 1.42, -0.2) + (2.95,)]
            S.quad("roof tile", *(q if s * o > 0 else q[::-1]))
            S.beam("stone", (*at(g + s * 1.4, 0.5), 2.62), (*at(g, 0.5), 5.28), 0.1, 0.08)
    for x in (W + 0.5, -4.5, 0.65, 6.0, E - 0.5):
        S.block("ashlar", x - 0.32, min(v, v + o * 0.75), x + 0.32, max(v, v + o * 0.75), FOOT, 0.02)
        S.buttress((x, v), (0, o), [(0.75, 1.5), (0.4, 2.3)], 0.64)
for u in (0.0, 8.2):
    dormer((u, -8.0), (0, -1), 6.1, 1.7, 1.25, 1.9, "timber"), dormer((u, 1.3), (0, 1), 6.1, 1.7, 1.25, 1.9, "timber")

# The chancel, with its tall east window, and the vestry on the north side.
CE = 21.3
box = [(E - 1, -6.4), (CE, -6.4), (CE, 0.9), (E - 1, 0.9)]
house(box, 5.75, 9.9, "ashlar", {0: ([arch(x, 2.7, 0.62, 1.5, hood=False) for x in (3.0, 5.2, 7.4)], ()), 1: ([arch(3.65, 3.1, 2.3, 2.6, 3)], ()), 2: ([arch(x, 2.7, 0.62, 1.5, hood=False) for x in (1.6, 3.2)], ())}, edge="", over=0.25)
e = Side((CE, -6.4), (CE, 0.9))
e.slab("stone", 0, e.long, 2.75, 2.9, 0.1)
Side((E, -6.4), (CE, -6.4)).slab("stone", 0, CE - E, 2.4, 2.53, 0.08)
for v in (-6.4, 0.9):
    S.beam("stone", (CE + 0.05, v, 5.95), (CE + 0.05, -2.75, 10.12), 0.22, 0.13)
    o = 1 if v > 0 else -1
    for at, out in (((CE - 0.4, v), (0, o)), ((CE, v - o * 0.4), (1, 0))):
        S.buttress(at, out, [(1.2, 2.3), (0.65, 4.6)], 0.75)
        p = [(at[0] + out[0] * d - out[1] * w, at[1] + out[1] * d + out[0] * w) for d, w in ((0, -0.375), (1.2, -0.375), (1.2, 0.375), (0, 0.375))]
        S.prism("ashlar", p, FOOT, 0.02)
house([(17.5, 0.5), (17.5, 7.0), (11.1, 7.0), (11.1, 0.5)], 3.9, 7.35, "ashlar",
      {0: ([dict(at=3.2, sill=1.7, wide=1.0, spring=1.2, arch="flat", lights=2, hood=False)], ()), 1: ([dict(at=x, sill=1.6, wide=1.25, spring=1.6, arch="flat", lights=2, hood=False) for x in (2.0, 4.4)] + [dict(at=3.2, sill=4.75, wide=0.6, spring=0.35, arch="round", hood=False)], ()),
       2: ([dict(at=1.8, sill=1.7, wide=1.0, spring=1.2, arch="flat", lights=2, hood=False)], ())}, edge="", over=0.25)
for u in (11.1, 17.5):
    S.beam("stone", (u, 7.05, 4.1), (14.3, 7.05, 7.55), 0.2, 0.12)
# The low hall on the north side of the nave.
flat = lambda *x: [dict(at=k, sill=0.9, wide=1.3, spring=1.1, arch="flat", lights=3, hood=False, stone="paint") for k in x]
house([(-10.6, 6.3), (4.4, 6.3), (4.4, 16.4), (-10.6, 16.4)], 2.65, 4.15, "ashlar", {1: (flat(3, 7), ()), 2: (flat(2, 5, 8, 11), ()), 3: (flat(3, 7), ())}, edge="", over=0.3)
S.block("ashlar", -8.6, NV - 0.2, 4.3, 6.4, FOOT, 2.6), S.block("lead", -8.6, NV, 4.3, 6.4, 2.6, 2.68)

# The tower: brown rubble with pale corners, louvred openings in pairs, and a clock over the south door.
U0, U1, V0, V1, TOP = -15.3, -9.5, -6.6, -0.8, 16.7
M = (U1 - U0) / 2
bells = [arch(M + s * 0.82, 12.2, 1.05, 2.3, 2, sash=9) for s in (-1, 1)]
tower = dict(kind="tower stone", strings=[(3.4, 0.14, 0.18), (10.4, 0.16, 0.2), (11.9, 0.1, 0.14)])
corner = [(U0, V0), (U1, V0), (U1, V1), (U0, V1)]
more = {0: [arch(M, -0.95, 1.6, 1.9, door=True), arch(M, 5.1, 0.6, 1.2)], 3: [arch(M, 4.1, 2.2, 2.7, 3)], 2: [arch(M, 5.1, 0.6, 1.2)], 1: []}
for i in range(4):
    a, b = corner[i], corner[(i + 1) % 4]
    S.wall(a, b, FOOT, TOP, bells + more[i], **tower)
    w = Side(a, b)
    for x in (0.0, w.long):
        s = 1 if x == 0 else -1
        for k in range(22):
            z = FOOT + 1.4 + k * 0.8
            if z < TOP - 0.8:
                long = 0.62 if k % 2 else 0.4
                w.slab("stone", min(x, x + s * long), max(x, x + s * long), z, z + 0.36, 0.035)
    n = 11
    for k in range(n):
        x = 0.25 + (w.long - 0.5) * k / (n - 1)
        w.slab("stone", x - 0.1, x + 0.1, TOP - 0.32, TOP - 0.02, 0.2)
    w.slab("stone", -0.32, w.long + 0.32, TOP - 0.02, TOP + 0.2, 0.32)
    if i in (0, 2):
        w.disk("metal", M, 9.0, 0.68, 0.1), w.disk("gold", M, 9.0, 0.7, 0.12, 0.63), w.disk("gold", M, 9.0, 0.42, 0.115, 0.39)
        for h in range(12):
            t = math.pi * h / 6
            p = lambda r, o: (M + r * math.sin(t) + o * math.cos(t), 9.0 + r * math.cos(t) - o * math.sin(t))
            w.wedge("gold", [p(0.44, 0.035), p(0.44, -0.035), p(0.6, -0.035), p(0.6, 0.035)], 0.125, 0.1)
        for t, r in ((math.radians(300), 0.34), (math.radians(60), 0.52)):
            p = lambda q, k: (M + q * math.sin(t) + k * math.cos(t), 9.0 + q * math.cos(t) - k * math.sin(t))
            w.wedge("gold", [p(-0.08, 0.035), p(-0.08, -0.035), p(r, -0.015), p(r, 0.015)], 0.14, 0.1)
for (u, v), (su, sv) in zip(corner, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
    for at, out in (((u - su * 0.45, v), (0, sv)), ((u, v - sv * 0.45), (su, 0))):
        if out == (1, 0):
            continue
        S.buttress(at, out, [(1.15, 3.4), (0.75, 7.2), (0.4, 10.2)], 0.85, "tower stone")
        p = [(at[0] + out[0] * d - out[1] * w, at[1] + out[1] * d + out[0] * w) for d, w in ((0, -0.425), (1.15, -0.425), (1.15, 0.425), (0, 0.425))]
        S.prism("tower stone", p, FOOT, 0.02)

# The spire: eight sides, with a half pyramid on each corner of the tower, bands, and a small louvred window on four sides.
CU, CV, LOW, TIP, R = (U0 + U1) / 2, (V0 + V1) / 2, TOP + 0.2, 35.3, 3.05
r = lambda z: R * (TIP - z) / (TIP - LOW)
at = lambda z, k, more=0.0: (CU + (r(z) + more) / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), CV + (r(z) + more) / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4))
for k in range(8):
    S.tri("spire stone", (*at(LOW, k), LOW), (*at(LOW, k + 1), LOW), (CU, CV, TIP))
    if k % 2 == 0:
        t = math.pi / 4 + k * math.pi / 4
        c = (CU + math.copysign(R + 0.12, math.cos(t)), CV + math.copysign(R + 0.12, math.sin(t)), LOW)
        z = LOW + 4.4
        tip = (CU + r(z) * math.cos(t), CV + r(z) * math.sin(t), z)
        S.tri("spire stone", (*at(LOW, k), LOW), c, tip), S.tri("spire stone", c, (*at(LOW, k + 1), LOW), tip)
S.prism("spire stone", [(CU - R - 0.12, CV - R - 0.12), (CU + R + 0.12, CV - R - 0.12), (CU + R + 0.12, CV + R + 0.12), (CU - R - 0.12, CV + R + 0.12)], TOP, LOW + 0.02)
for z in (25.3, 30.6):
    for lift, more in ((0.0, 0.07), (0.32, 0.12)):
        S.prism("stone", [at(z + lift, k, more) for k in range(8)], z + lift, z + lift + 0.14, bottom=True)
for su, sv in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    d, half, z0, z1, top = r(18.0) + 0.05, 0.62, 18.0, 20.9, 22.2
    p = lambda out, x: (CU + su * out - sv * x, CV + sv * out + su * x)
    S.wall(p(d, -half), p(d, half), z0, z1, [arch(half, 18.7, 0.78, 1.5, 2, sash=6, hood=False)], kind="stone", deep=0.3, gable=top)
    for s in (-1, 1):
        q = [(*p(d, s * half), z0), (*p(r(z1) - 0.1, s * half), z0), (*p(r(z1) - 0.1, s * half), z1), (*p(d, s * half), z1)]
        S.quad("spire stone", *(q if s > 0 else q[::-1]))
        q = [(*p(d + 0.12, s * (half + 0.12)), z1 - 0.2), (*p(r(z1) - 0.2, s * (half + 0.12)), z1 - 0.2), (*p(r(top) - 0.2, 0), top + 0.08), (*p(d + 0.12, 0), top + 0.08)]
        S.quad("spire stone", *(q if s > 0 else q[::-1])), S.quad("spire stone", *(q[::-1] if s > 0 else q))
S.turned([(0.16, TIP - 0.8), (0.22, TIP - 0.4), (0.1, TIP - 0.1), (0.0, TIP + 0.1)], "stone", 10, (CU, CV))
S.beam("metal", (CU, CV, TIP), (CU, CV, TIP + 1.3), 0.035, 0.035), S.beam("metal", (CU - 0.3, CV, TIP + 0.9), (CU + 0.3, CV, TIP + 0.9), 0.03, 0.03)
S.write(sys.argv[1], TURN, COLORS)
