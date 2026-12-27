"""Holy Trinity in Gosport: a long brick church with a round apse and a small bell gable, and beside it the tall Italian bell tower that ships used to look out for.
The plan, the roofs and the tower's height are measured in the national laser scan. The brick arches, windows, clock, belfry and pinnacles follow openly licensed photographs on Wikimedia Commons.

u runs along the church toward the apse, v runs across it to the north. Heights are above the churchyard.
"""
import math, sys
from gothic import Stone
from side import sides

TURN, FOOT = 3.4, -1.0
S = Stone()
Side = sides(S)
COLORS = {"brick": "#98523f", "brick trim": "#834434", "stone": "#c9c1ac", "ashlar": "#c9c1ac", "slate": "#6a7076", "roof tile": "#5b4437", "glass": "#33414d", "wood": "#2f2a27", "metal": "#3a3d40", "gold": "#c69a45", "lead": "#8b9196"}
W, E, LOW, HIGH = -17.2, 16.6, -9.1, 7.7
MID = (LOW + HIGH) / 2
EAVES, RIDGE = 7.7, 11.7
arch = lambda at, sill, wide, spring, **k: dict(dict(at=at, sill=sill, wide=wide, spring=spring, arch="round", lights=1, stone="brick trim", hood=False, sash=4), **k)


def plinth(w, z=0.55):
    w.slab("stone", -0.1, w.long + 0.1, FOOT, z, 0.12)


# The west front: a tall middle with a low gable, and lower wings.
C0, C1, TALL, TOP = MID - 4.1, MID + 4.1, 10.5, 11.9
f = Side((W, C1), (W, C0))
S.wall(tuple(f.a), tuple(f.b), FOOT, TALL, [arch(4.1, 5.0, 1.15, 3.35, sash=9), arch(2.25, 5.0, 0.9, 2.55, sash=7), arch(5.95, 5.0, 0.9, 2.55, sash=7)], kind="brick", deep=0.6)
f.wedge("brick", [(0, TALL), (f.long, TALL), (4.1 + 2.7, TALL), (4.1, TOP), (4.1 - 2.7, TALL)], 0.0, -0.8)
for x, z, r in ((4.1, 8.35, 0.58), (2.25, 7.55, 0.45), (5.95, 7.55, 0.45)):
    f.hood("brick trim", x, z, r + 0.02, r + 0.34, 0.07)
f.slab("stone", 1.6, 6.6, 4.75, 5.0, 0.14)
for a, b in ((-0.02, 1.35), (6.85, 8.22)):
    f.slab("brick", a, b, FOOT, 10.1, 0.2)
f.corbels(1.6, 6.6, 9.75)
for s in (-1, 1):
    ring = [(4.1 + s * 2.95, TALL - 0.02), (4.1, TOP + 0.02), (4.1, TOP + 0.24), (4.1 + s * 2.95, TALL + 0.2)]
    f.wedge("stone", ring if s < 0 else ring[::-1], 0.32, -0.85)
    a, b = (-0.35, 1.3) if s < 0 else (6.9, 8.55)
    f.slab("stone", a, b, TALL, TALL + 0.2, 0.32, -0.85)
    f.slab("brick trim", a + 0.1, b - 0.1, TALL - 0.25, TALL, 0.24)
back = Side((W + 2.6, C0), (W + 2.6, C1))
for q in (Side((W, C0), (W + 2.6, C0)), Side((W + 2.6, C1), (W, C1)), back):
    S.wall(tuple(q.a), tuple(q.b), EAVES - 1, TALL, [], kind="brick")
S.prism("lead", [(W, C0), (W + 2.6, C0), (W + 2.6, C1), (W, C1)], TALL - 0.1, TALL + 0.05)
for lo, hi in ((HIGH, C1), (C0, LOW)):
    w = Side((W + 0.1, lo), (W + 0.1, hi))
    m = 1.95 if lo == HIGH else w.long - 1.95
    S.wall(tuple(w.a), tuple(w.b), FOOT, EAVES, [arch(m - 0.55, 1.5, 0.62, 1.5, sash=4), arch(m + 0.55, 1.5, 0.62, 1.5, sash=4)], kind="brick", deep=0.5)
    for d in (-0.55, 0.55):
        w.hood("brick trim", m + d, 3.0, 0.32, 0.52, 0.06, 10)
    w.slab("stone", m - 1.2, m + 1.2, 1.25, 1.5, 0.12)
    w.corbels(m - 1.25, m + 1.25, 6.75)
    w.slab("brick", 0 if lo == HIGH else w.long - 0.65, 0.65 if lo == HIGH else w.long, FOOT, 7.1, 0.18)
    w.cornice(EAVES), plinth(w)
plinth(f)
# The gable that holds the bell.
f2 = Side((W - 0.05, MID + 1.0), (W - 0.05, MID - 1.0))
S.wall(tuple(f2.a), tuple(f2.b), TOP - 0.9, 14.3, [dict(at=1.0, sill=12.2, wide=0.95, spring=0.85, arch="round", through=0.75, stone="brick trim", hood=False)], kind="brick", deep=0.75, gable=14.8)
b2 = Side((W + 0.7, MID - 1.0), (W + 0.7, MID + 1.0))
S.wall(tuple(b2.a), tuple(b2.b), TOP - 0.9, 14.3, [dict(at=1.0, sill=12.2, wide=0.95, spring=0.85, arch="round", through=0.02, stone="brick trim", hood=False)], kind="brick", deep=0.02, gable=14.8)
for v in (MID - 1.0, MID + 1.0):
    s = 1 if v > MID else -1
    S.prism("brick", [(W - 0.05, v), (W + 0.7, v), (W + 0.7, v - s * 0.03), (W - 0.05, v - s * 0.03)][::s], TOP - 0.9, 14.3)
f2.slab("stone", -0.2, 2.2, 13.75, 13.95, 0.2, -0.95), f2.slab("stone", -0.15, 2.15, 11.95, 12.12, 0.15, -0.9)
for s in (-1, 1):
    ring = [(1.0 + s * 1.3, 14.1), (1.0, 14.8), (1.0, 15.0), (1.0 + s * 1.3, 14.3)]
    f2.wedge("stone", ring if s < 0 else ring[::-1], 0.25, -1.0)
S.turned([(0.34, 12.3), (0.24, 12.5), (0.18, 12.85), (0.0, 12.95)], "metal", 14, (W + 0.32, MID))
S.beam("metal", (W + 0.32, MID, 15.0), (W + 0.32, MID, 16.0), 0.03, 0.03), S.beam("gold", (W + 0.32, MID - 0.35, 15.7), (W + 0.32, MID + 0.35, 15.7), 0.03, 0.03)
# The porch.
P = 2.4
p = Side((W - P, MID + 1.85), (W - P, MID - 1.85))
S.wall(tuple(p.a), tuple(p.b), FOOT, 3.9, [arch(1.85, 0.0, 1.6, 2.1, door=True, stone="brick trim")], kind="brick", deep=0.7, gable=5.1)
p.hood("brick trim", 1.85, 2.1, 0.82, 1.2, 0.1)
for a, b in (((W, MID + 1.85), (W - P, MID + 1.85)), ((W - P, MID - 1.85), (W, MID - 1.85))):
    S.wall(a, b, FOOT, 3.9, [], kind="brick")
for x in (0.2, 3.5):
    p.slab("stone", x - 0.32, x + 0.32, FOOT, 2.0, 0.22)
p.slab("brick trim", -0.12, 3.82, 3.7, 3.92, 0.12)
for s in (-1, 1):
    ring = [(1.85 + s * 2.15, 3.85), (1.85, 5.2), (1.85, 5.42), (1.85 + s * 2.15, 4.07)]
    p.wedge("stone", ring if s < 0 else ring[::-1], 0.22, -P)
S.beam("stone", (W - P + 0.1, MID, 5.4), (W - P + 0.1, MID, 6.5), 0.08, 0.08), S.beam("stone", (W - P + 0.1, MID - 0.36, 6.05), (W - P + 0.1, MID + 0.36, 6.05), 0.08, 0.08)

# The long sides: seven wide arches between buttresses.
BAYS = 7
for w in (Side((W + 0.1, LOW), (E, LOW)), Side((E, HIGH), (W + 0.1, HIGH))):
    step = w.long / BAYS
    S.wall(tuple(w.a), tuple(w.b), FOOT, EAVES, [arch(step * (k + 0.5), 2.3, 1.9, 3.0, lights=3, sash=5) for k in range(BAYS)], kind="brick", deep=0.55)
    for k in range(BAYS):
        w.hood("brick trim", step * (k + 0.5), 5.3, 0.97, 1.32, 0.08)
        w.slab("stone", step * (k + 0.5) - 1.15, step * (k + 0.5) + 1.15, 2.08, 2.3, 0.14)
    for k in range(BAYS + 1):
        x = min(max(step * k, 0.4), w.long - 0.4)
        w.slab("brick", x - 0.4, x + 0.4, FOOT, 5.6, 0.55)
        w.wedge("stone", [(x - 0.45, 5.6), (x + 0.45, 5.6), (x + 0.45, 5.75), (x - 0.45, 5.75)], 0.6)
        w.wedge("stone", [(x - 0.4, 5.75), (x + 0.4, 5.75), (x + 0.4, 6.25), (x - 0.4, 6.25)], 0.3)
    w.corbels(0.2, w.long - 0.2, 6.95, 0.14, 0.7)
    w.cornice(EAVES), plinth(w)
S.ridge((W + 1.2, MID), (E, MID), (HIGH - LOW) / 2 + 0.28, EAVES - 0.02, RIDGE, kind="slate", rolls=0)
S.beam("lead", (W + 2.6, MID, RIDGE + 0.05), (E, MID, RIDGE + 0.05), 0.14, 0.1)
# The east end: one wide gable, the round apse, and a low vestry on each side of it.
e = Side((E, LOW), (E, HIGH))
S.wall(tuple(e.a), tuple(e.b), FOOT, EAVES, [arch(x, 5.4, 0.7, 1.05, sash=4) for x in (2.2, 3.35)], kind="brick", gable=RIDGE + 0.25)
for s in (-1, 1):
    m = e.long / 2
    ring = [(m + s * (m + 0.3), EAVES - 0.02), (m, RIDGE + 0.27), (m, RIDGE + 0.5), (m + s * (m + 0.3), EAVES + 0.22)]
    e.wedge("stone", ring if s < 0 else ring[::-1], 0.14, -0.4)
S.block("stone", E - 0.35, MID - 0.35, E + 0.25, MID + 0.35, RIDGE + 0.2, RIDGE + 1.1), S.beam("stone", (E, MID, RIDGE + 1.0), (E, MID, RIDGE + 1.7), 0.14, 0.14)
S.block("brick", E - 1.2, HIGH - 1.1, E + 0.1, HIGH - 0.1, 7, 10.2), S.block("stone", E - 1.3, HIGH - 1.2, E + 0.2, HIGH, 10.2, 10.4)
R, HUB = 3.7, E + 0.5
ring = lambda r, m=24: [(HUB + r * math.sin(math.pi * k / m), MID - r * math.cos(math.pi * k / m)) for k in range(m + 1)]
def bow(kind, r, z0, z1):
    q = [(E - 0.2, MID - r)] + ring(r) + [(E - 0.2, MID + r)]
    S.prism(kind, q, z0, z1, bottom=True)
bow("brick", R, FOOT, 8.6)
for r, z0, z1, kind in ((R + 0.12, 7.4, 7.55, "brick trim"), (R + 0.14, 8.25, 8.4, "brick trim"), (R + 0.3, 8.6, 8.8, "stone"), (R + 0.1, 4.2, 4.4, "stone")):
    bow(kind, r, z0, z1)
q = ring(R + 0.2)
for a, b in zip(q, q[1:]):
    S.tri("slate", (*a, 8.8), (*b, 8.8), (E, MID, 10.2))
for ang in (-52, 0, 52):
    a = math.radians(ang)
    g = Side(*((HUB + (R + 0.02) * math.cos(a) - s * 0.72 * -math.sin(a) * -1, MID + (R + 0.02) * math.sin(a) + s * 0.72 * math.cos(a)) for s in (-1, 1)))
    kind = "stone" if ang == 0 else "glass"
    g.slab(kind, 0.14, 1.3, 4.6, 7.0, 0.05, -0.3), g.slab("brick trim", 0.0, 1.44, 7.0, 7.3, 0.12, -0.3)
S.prism("brick", [(E, MID - 4.2), (E + 4.6, MID - 4.2), (E + 4.6, MID + 4.2), (E, MID + 4.2)], FOOT, 4.1, cap="lead"), S.prism("stone", [(E + 4.3, MID - 4.2), (E + 4.72, MID - 4.2), (E + 4.72, MID + 4.2), (E + 4.3, MID + 4.2)], 4.1, 4.3)
for s in (-1, 1):
    v0, v1 = sorted((MID + s * 4.2, MID + s * 9.4))
    g = Side((E + 4.9, v0), (E + 4.9, v1))
    S.wall(tuple(g.a), tuple(g.b), FOOT, 4.1, [arch(2.6, 1.2, 1.15, 1.2, sash=4)], kind="brick", gable=5.7)
    g.hood("brick trim", 2.6, 2.4, 0.6, 1.0, 0.08)
    for a, b in (((E - 1.0, v0), (E + 4.9, v0)), ((E + 4.9, v1), (E - 1.0, v1))):
        S.wall(a, b, FOOT, 4.1, [arch(3.4, 1.2, 0.8, 1.2, sash=4)], kind="brick")
    S.wall((E - 1.0, v1), (E - 1.0, v0), FOOT, 4.1, [], kind="brick", gable=5.7)
    S.ridge((E - 1.0, (v0 + v1) / 2), (E + 4.8, (v0 + v1) / 2), 2.8, 4.0, 5.6, kind="slate", rolls=0)
    for k in (-1, 1):
        r = [(2.6 + k * 2.9, 3.95), (2.6, 5.75), (2.6, 5.95), (2.6 + k * 2.9, 4.15)]
        g.wedge("stone", r if k < 0 else r[::-1], 0.14, -0.3)

# The bell tower.
T = (-13.8, 11.4)
square = lambda r: [(T[0] - r, T[1] - r), (T[0] + r, T[1] - r), (T[0] + r, T[1] + r), (T[0] - r, T[1] + r)]
BASE, BELL, HEAD, TIP = 6.4, 23.8, 30.7, 35.8
def stage(r0, r1, z0, z1):
    """One stage of the shaft, a little narrower at its top."""
    a, b = square(r0), square(r1)
    for i in range(4):
        j = (i + 1) % 4
        S.quad("brick", (*a[i], z0), (*a[j], z0), (*b[j], z1), (*b[i], z1))
S.prism("stone", square(3.15), FOOT, 1.1)
low = square(2.95)
for i in range(4):
    g = Side(low[i], low[(i + 1) % 4])
    door = i == 3
    S.wall(tuple(g.a), tuple(g.b), 1.1, BASE, [arch(g.long / 2, 1.1 if door else 2.4, 1.3 if door else 0.6, 1.3 if door else 1.5, stone="stone", door=door, sash=1)], kind="brick", deep=0.5)
    for z in (1.9, 2.7, 3.5, 4.3, 5.1):
        for a, b in ((-0.04, g.long / 2 - 0.95), (g.long / 2 + 0.95, g.long + 0.04)):
            g.slab("brick trim", a, b, z, z + 0.22, 0.05)
    g.hood("stone", g.long / 2, 2.4 if door else 3.9, 0.66 if door else 0.32, 1.05 if door else 0.62, 0.12)
S.prism("stone", square(3.1), BASE, BASE + 0.45, bottom=True)
stage(2.62, 2.42, BASE + 0.45, BELL)
for i in range(4):
    a, b = square(2.62), square(2.42)
    w0, w1 = Side(a[i], a[(i + 1) % 4]), Side(b[i], b[(i + 1) % 4])
    lean = lambda x, out, z: tuple(p + (q - p) * (z - BASE - 0.45) / (BELL - BASE - 0.45) for p, q in zip(w0(w0.long / 2 + x, out, z), w1(w1.long / 2 + x, out, z)))
    def strip(kind, x0, x1, z0, z1, out):
        p = [lean(x0, out, z0), lean(x1, out, z0), lean(x1, out, z1), lean(x0, out, z1)]
        r = [lean(x0, 0, z0), lean(x1, 0, z0), lean(x1, 0, z1), lean(x0, 0, z1)]
        S.quad(kind, *p)
        for k in range(4):
            S.quad(kind, p[k], r[k], r[(k + 1) % 4], p[(k + 1) % 4])
    # Flat piers up the corners and the middle, bands of small arches, and slits between them.
    for x0, x1 in ((-2.45, -1.7), (1.7, 2.45)):
        strip("brick", x0, x1, BASE + 0.45, BELL - 0.6, 0.2)
    for x in (-0.75, 0.75):
        strip("brick", x - 0.2, x + 0.2, BASE + 0.45, 20.4, 0.14)
    for z in (12.6, 18.4, 22.9):
        strip("brick trim", -1.75, 1.75, z, z + 0.28, 0.2)
        for k in range(7):
            x = -1.5 + 0.5 * k
            strip("brick trim", x - 0.1, x + 0.1, z - 0.4, z, 0.17)
    for z0, z1 in ((8.6, 11.6), (14.0, 16.8), (19.2, 20.0)):
        strip("glass", -0.19, 0.19, z0, z1, 0.03), strip("stone", -0.34, 0.34, z0 - 0.2, z0, 0.08)
    # The clock.
    g = Side(square(2.52)[i], square(2.52)[(i + 1) % 4])
    m = g.long / 2
    g.disk("metal", m, 21.5, 0.95, 0.12), g.disk("gold", m, 21.5, 0.98, 0.14, 0.86), g.disk("gold", m, 21.5, 0.5, 0.14, 0.45)
    for k in range(12):
        t = math.pi * k / 6
        S.beam("gold", g(m + 0.6 * math.cos(t), 0.15, 21.5 + 0.6 * math.sin(t)), g(m + 0.8 * math.cos(t), 0.15, 21.5 + 0.8 * math.sin(t)), 0.04, 0.02)
    for t, long in ((math.radians(100), 0.72), (math.radians(35), 0.48)):
        S.beam("gold", g(m, 0.17, 21.5), g(m + long * math.cos(t), 0.17, 21.5 + long * math.sin(t)), 0.045, 0.02)
S.prism("stone", square(2.72), BELL - 0.1, BELL + 0.3, bottom=True), S.prism("brick trim", square(2.6), BELL - 0.45, BELL - 0.1, bottom=True)
top = square(2.4)
for i in range(4):
    g = Side(top[i], top[(i + 1) % 4])
    m = g.long / 2
    S.wall(tuple(g.a), tuple(g.b), BELL + 0.3, HEAD - 0.5, [dict(at=m, sill=BELL + 0.7, wide=2.3, spring=3.4, arch="round", lights=3, stone="stone", bar=0.16, hood=False)], kind="brick", deep=0.7)
    g.hood("brick trim", m, BELL + 4.1, 1.17, 1.55, 0.1, 18)
    for x0, x1 in ((-0.03, 0.8), (g.long - 0.8, g.long + 0.03)):
        g.slab("brick", x0, x1, BELL + 0.3, HEAD - 0.8, 0.16)
        g.slab("stone", x0 - 0.02, x1 + 0.02, BELL + 3.9, BELL + 4.15, 0.2)
    # The slats behind the three openings.
    for k in range(9):
        z = BELL + 0.95 + 0.36 * k
        S.beam("wood", g(m - 1.1, -0.62, z), g(m + 1.1, -0.62, z), 0.12, 0.05)
    g.corbels(0.9, g.long - 0.9, HEAD - 0.75, 0.16, 0.42)
S.prism("brick trim", square(2.55), HEAD - 0.55, HEAD - 0.3, bottom=True), S.prism("stone", square(2.78), HEAD - 0.3, HEAD, bottom=True)
S.prism("brick", square(2.45), HEAD, HEAD + 0.5)
for su in (-1, 1):
    for sv in (-1, 1):
        u, v = T[0] + su * 2.05, T[1] + sv * 2.05
        S.block("brick", u - 0.42, v - 0.42, u + 0.42, v + 0.42, HEAD, HEAD + 1.5), S.block("stone", u - 0.52, v - 0.52, u + 0.52, v + 0.52, HEAD + 1.5, HEAD + 1.68)
        S.cone("stone", [(u - 0.46, v - 0.46), (u + 0.46, v - 0.46), (u + 0.46, v + 0.46), (u - 0.46, v + 0.46)], HEAD + 1.68, (u, v, HEAD + 2.9))
S.turned([(1.95, HEAD + 0.5), (1.85, HEAD + 0.75), (0.12, TIP), (0.0, TIP)], "roof tile", 20, T)
S.beam("metal", (*T, TIP - 0.1), (*T, TIP + 1.7), 0.04, 0.04), S.beam("metal", (T[0], T[1] - 0.4, TIP + 1.1), (T[0], T[1] + 0.4, TIP + 1.1), 0.04, 0.04)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
