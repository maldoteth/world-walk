"""The Pavilion Theatre in Worthing, where the pier meets the promenade: the long lead dome with its lantern, the round entrance with its columns, the low curved wings with their two square pavilions, and the lounge beside it.
Plan and heights are measured in the national laser scan. Doors, windows, columns, round windows and colors follow openly licensed photos on Wikimedia Commons.

u runs along the promenade to the east and v toward the town. Heights are above the pier's deck.
"""
import math, sys
import numpy as np
from gothic import Stone

S = Stone()
TURN = 12.0
COLORS = {"plaster": "#f1e7d3", "paint": "#fbf8f0", "ashlar": "#fbf8f0", "lead": "#878b8a", "lead-rib": "#6f7473", "glass": "#36424a", "step": "#d9d4c8", "slate": "#9a9d9c", "sash": "#fbf8f0", "metal": "#e9e9e4", "panel": "#c9b893"}
FOOT, PROMENADE = 0.35, -1.4


def rounded(w, s, e, n, r, k=5):
    """A rectangle with round corners, counterclockwise."""
    out = []
    for cx, cy, a in ((e - r, s + r, -90), (e - r, n - r, 0), (w + r, n - r, 90), (w + r, s + r, 180)):
        out += [(cx + r * math.cos(math.radians(a + 90 * i / k)), cy + r * math.sin(math.radians(a + 90 * i / k))) for i in range(k + 1)]
    return out


def spread(ring, step):
    """The same line with corners at least every `step` meters."""
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        k = max(1, round(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return out


def shell(rings, ribs=True):
    """A lead roof between rings of equal length, each a list of corners with its height, with a standing seam at every corner."""
    n = len(rings[0][0])
    for (p, z0), (q, z1) in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            S.quad("lead", (*p[i], z0), (*p[j], z0), (*q[j], z1), (*q[i], z1))
            if ribs and math.dist(p[i], q[i]) > 0.05:
                S.beam("lead-rib", (*p[i], z0 + 0.03), (*q[i], z1 + 0.03), 0.045, 0.12)


def ring_wall(plan, low, high, every, window, kind="plaster", deep=0.3, skip=()):
    """Walls around a plan, with a window in the middle of every bay that is wide enough."""
    for i, (a, b) in enumerate(zip(plan, plan[1:] + plan[:1])):
        long = math.dist(a, b)
        k = int(long // every)
        S.wall(a, b, low, high, [dict(window, at=long * (m + 0.5) / k) for m in range(k)] if k and i not in skip else (), kind, deep)


def band(plan, z, tall=0.35, out=0.22, kind="paint"):
    """A molding that stands out from the walls."""
    c = np.mean(plan, 0)
    n = len(plan)
    wide = []
    for i in range(n):
        a, b, d = np.array(plan[i - 1]), np.array(plan[i]), np.array(plan[(i + 1) % n])
        t = (b - a) / max(1e-6, np.hypot(*(b - a))) + (d - b) / max(1e-6, np.hypot(*(d - b)))
        t /= max(1e-6, np.hypot(*t))
        wide.append((b[0] + t[1] * out, b[1] - t[0] * out))
    S.prism(kind, wide, z, z + tall, bottom=True)


def porthole(at, out, r=0.85):
    """A round window in a stone ring, standing upright out of the curve of a dome."""
    out = np.array(out, float) / np.hypot(*out)
    side = np.array([-out[1], out[0]])
    o = np.array(at[:2])
    ring = lambda q, d: [(*(o + side * q * math.cos(a) + out * d), at[2] + q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
    outer, inner, back = ring(r, 0.35), ring(r * 0.62, 0.35), ring(r * 1.02, -1.2)
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        S.quad("paint", outer[i], outer[j], inner[j], inner[i])
        S.quad("paint", back[i], back[j], outer[j], outer[i])
    glass = ring(r * 0.62, 0.28)
    for i in range(1, n - 1):
        S.tri("glass", glass[0], glass[i], glass[i + 1])
    for a in (0, math.pi / 2):
        p = [(*(o + side * r * 0.6 * math.cos(a + t) + out * 0.31), at[2] + r * 0.6 * math.sin(a + t)) for t in (0, math.pi)]
        S.beam("paint", p[0], p[1], 0.03, 0.06)


SASH = dict(sill=1.5, wide=1.25, spring=3.1, arch="flat", lights=3, sash=2, bar=0.05, glass="glass", stone="paint")
DOOR = dict(sill=0.45, wide=1.5, spring=3.1, arch="flat", lights=2, sash=3, bar=0.05, glass="glass", stone="paint")

# The auditorium, with its long lead dome.
hall = rounded(-19, -11.2, 18.6, 10.7, 7.6)
ring_wall(hall, FOOT, 5.2, 3.4, dict(SASH))
band(hall, 4.75, 0.5, 0.3)
steps = [(0, 5.2), (0.55, 6.6), (1.35, 7.9), (2.5, 9.0), (3.9, 9.8), (5.6, 10.3)]
rings = []
for back, z in steps:
    plan = rounded(-19 + back, -11.2 + back, 18.6 - back, 10.7 - back, 7.6 - back)
    # The same number of seams on every ring, so they run straight up.
    full = []
    base = spread(rounded(-19, -11.2, 18.6, 10.7, 7.6), 1.15)
    for x, y in base:
        cx, cy = min(max(x, -11.4), 11.0), min(max(y, -3.6), 3.1)
        d = math.hypot(x - cx, y - cy)
        f = (d - back) / d if d else 0
        full.append((cx + (x - cx) * f, cy + (y - cy) * f))
    rings.append((full, z))
shell(rings)
# The lantern along its ridge, with crossed bars over louvers.
lantern = rounded(-12.6, -5.2, 12.6, 4.7, 2.6, 3)
S.prism("lead-rib", rounded(-13.4, -5.7, 13.4, 5.2, 3, 3), 10.0, 10.35)
S.prism("glass", lantern, 10.3, 11.75, top=False)
for a, b in zip(lantern, lantern[1:] + lantern[:1]):
    k = max(1, round(math.dist(a, b) / 1.3))
    for i in range(k):
        p, q = [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in (i, i + 1)]
        S.beam("lead", (*p, 10.35), (*p, 11.75), 0.07, 0.14)
        S.beam("lead", (*p, 10.45), (*q, 11.65), 0.04, 0.08); S.beam("lead", (*q, 10.45), (*p, 11.65), 0.04, 0.08)
S.prism("lead-rib", rounded(-13, -5.6, 13, 5.1, 2.8, 3), 11.75, 11.95, bottom=True)
S.ridge((-12.2, -0.25), (12.2, -0.25), 4.9, 11.95, 12.9, "lead", 1.2, (4, 4))
for u in (-8, 8):
    porthole((u, 9.3, 7.55), (0, 1), 1.15); porthole((u, -9.8, 7.55), (0, -1), 1.15)
porthole((-17.7, -0.25, 7.55), (-1, 0), 1.15); porthole((17.3, -0.25, 7.55), (1, 0), 1.15)

# The round entrance: glass doors between tall columns, a parapet with a post over each, and a ribbed dome with round windows.
CU, CV, R = 0.0, 14.0, 6.1
ang = lambda k: math.radians(-22.5 + 22.5 * k)
drum = [(CU + R * math.cos(ang(k)), CV + R * math.sin(ang(k))) for k in range(0, 11)]
for k, (a, b) in enumerate(zip(drum, drum[1:])):
    long = math.dist(a, b)
    S.wall(a, b, PROMENADE, 4.9, [dict(DOOR, at=long / 2, wide=1.35)] if k % 2 else [], "plaster", 0.35)
    m = ((a[0] + b[0]) / 2 - CU, (a[1] + b[1]) / 2 - CV)
    if k % 2:
        t = np.array(m) / np.hypot(*m)
        S.block("paint", *(np.array([CU, CV]) + t * (R + 0.12) - 0.3), *(np.array([CU, CV]) + t * (R + 0.12) + 0.3), 3.45, 3.95)
for k in range(0, 11):
    x, y = CU + (R + 0.34) * math.cos(ang(k)), CV + (R + 0.34) * math.sin(ang(k))
    if k % 2:
        continue
    S.turned([(0.42, 0.3), (0.42, 0.55), (0.3, 0.7), (0.26, 4.1), (0.4, 4.35), (0.42, 4.5)], "paint", 10, (x, y))
    S.block("paint", x - 0.32, y - 0.32, x + 0.32, y + 0.32, 4.5, 5.75)
    S.turned([(0.2, 5.75), (0.3, 6.05), (0.22, 6.35), (0.02, 6.6)], "paint", 8, (x, y))
round_ = lambda r, k=32: [(CU + r * math.cos(2 * math.pi * i / k), CV + r * math.sin(2 * math.pi * i / k)) for i in range(k)]
S.prism("paint", round_(R + 0.55), 4.5, 4.75, bottom=True)
S.prism("paint", round_(R + 0.3), 4.75, 5.45)
S.prism("paint", round_(R + 0.5), 5.45, 5.6, bottom=True)
dome = [(6.0, 5.6), (5.75, 6.5), (5.1, 7.3), (4.0, 8.05), (2.4, 8.6), (0.5, 8.85)]
shell([(round_(r), z) for r, z in dome])
S.turned([(0.55, 8.8), (0.5, 9.0), (0.08, 9.1), (0.05, 10.2), (0.0, 10.25)], "lead-rib", 10, (CU, CV))
for a in (22.5, 67.5, 112.5, 157.5):
    a = math.radians(a)
    porthole((CU + 5.3 * math.cos(a), CV + 5.3 * math.sin(a), 6.9), (math.cos(a), math.sin(a)), 0.85)
# The steps around it, and the rails down them.
for i in range(6):
    r = R + 1.1 + 0.42 * i
    plan = [(CU + r * math.cos(t), CV + r * math.sin(t)) for t in np.linspace(math.radians(18), math.radians(162), 19)]
    S.prism("step", [(CU + 5, CV + 0.8), *plan, (CU - 5, CV + 0.8)], PROMENADE - 0.4, 0.42 - 0.2 * i)
for a in (62, 78, 102, 118):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    p, q = (CU + (R + 1.2) * c, CV + (R + 1.2) * s), (CU + (R + 3.5) * c, CV + (R + 3.5) * s)
    S.beam("metal", (*p, 1.4), (*q, 0.25), 0.03, 0.06)
    S.beam("metal", (*p, 0.42), (*p, 1.4), 0.03, 0.06); S.beam("metal", (*q, -0.8), (*q, 0.25), 0.03, 0.06)

# The low curved wings, and a square pavilion with a hipped roof at the end of each.
for side in (-1, 1):
    x0, x1 = (21, 28.5) if side > 0 else (20.8, 29)
    face = [(7.5, 10.6), (12.6, 11.2), (16.2, 12.6), (18.8, 14.9), (20.6, 18)]
    back = [(21.8, 14.6), (20.6, 6), (18.4, 3)]
    plan = [(side * u, v) for u, v in face + back]
    for i, (a, b) in enumerate(zip(plan, plan[1:] + plan[:1])):
        if side > 0:
            a, b = b, a
        long = math.dist(a, b)
        n = int(long // 1.9) if i < 4 else int(long // 3)
        S.wall(a, b, PROMENADE, 3.1, [dict(at=long * (m + 0.5) / n, sill=1.0, wide=0.85, spring=1.3, arch="flat", lights=2, sash=2, bar=0.04, glass="glass", stone="paint") for m in range(n)] if n else [], "plaster", 0.2)
    ring = plan if side < 0 else plan[::-1]
    S.prism("slate", ring, 3.0, 3.1)
    band(ring, 2.75, 0.45, 0.16)
    lodge = [(x0, 14.4), (x1, 14.4), (x1, 22), (x0, 22)]
    lodge = lodge if side > 0 else [(-u, v) for u, v in lodge][::-1]
    ring_wall(lodge, PROMENADE, 3.9, 2.4, dict(sill=0.7, wide=1.2, spring=2.7, arch="flat", lights=2, sash=3, bar=0.05, glass="glass", stone="paint"))
    band(lodge, 3.6, 0.4, 0.25)
    mid = (side * (x0 + x1) / 2, 18.2)
    ring = spread(lodge, 1.3)
    shell([(ring, 4.0), ([(mid[0] + (u - mid[0]) * 0.55, mid[1] + (v - mid[1]) * 0.55) for u, v in ring], 4.75), ([(mid[0] + (u - mid[0]) * 0.05, mid[1] + (v - mid[1]) * 0.05) for u, v in ring], 5.15)])

# The lounge to the west, with tall windows toward the beach.
lounge = [(-39.4, -8), (-20.4, -8), (-20.4, 6), (-39.4, 6)]
ring_wall(lounge, FOOT, 5.0, 3.1, dict(sill=0.9, wide=2.3, spring=3.4, arch="flat", lights=3, sash=3, bar=0.06, glass="glass", stone="paint"))
band(lounge, 4.7, 0.4, 0.25)
S.ridge((-39.4, -1), (-20.4, -1), 7.1, 5.1, 6.6, "slate", 1.6, (6, 6))
foyer = [(-45.6, 4), (-36, 4), (-36, 15.2), (-45.6, 15.2)]
ring_wall(foyer, FOOT, 4.7, 2.9, dict(sill=1.4, wide=1.0, spring=1.9, arch="flat", lights=1, bar=0.05, glass="panel", stone="paint"))
S.prism("slate", foyer, 4.6, 4.7); band(foyer, 4.45, 0.4, 0.2)
porch = [(-36.4, 5.6), (-31.4, 5.6), (-31.4, 11.8), (-36.4, 11.8)]
ring_wall(porch, FOOT, 5.1, 3, dict(sill=0.5, wide=1.6, spring=3.0, arch="flat", lights=2, sash=3, bar=0.05, glass="glass", stone="paint"))
S.prism("slate", porch, 5.0, 5.1); band(porch, 4.9, 0.35, 0.2)
link = [(-31.6, 5.6), (-18, 5.6), (-18, 13.4), (-31.6, 13.4)]
ring_wall(link, FOOT, 3.0, 3, dict(sill=1.1, wide=1.0, spring=1.3, arch="flat", lights=2, sash=2, bar=0.05, glass="glass", stone="paint"))
S.prism("slate", link, 2.9, 3.02); band(link, 2.75, 0.4, 0.15)
side_ = [(-20.6, -5.5), (-18.2, -5.5), (-18.2, 5.8), (-20.6, 5.8)]
S.prism("plaster", side_, FOOT, 3.6, cap="slate")

# The stage toward the sea, under a round roof, with its dressing rooms.
a, b, s, n = -6.6, 7.6, -20, -9.5
S.wall((a, s), (b, s), FOOT, 6.0, [], "plaster", 0.3)
S.wall((b, s), (b, n), FOOT, 6.0, [], "plaster", 0.3); S.wall((a, n), (a, s), FOOT, 6.0, [], "plaster", 0.3)
S.prism("paint", [(a - 0.2, s - 0.2), (b + 0.2, s - 0.2), (b + 0.2, n), (a - 0.2, n)], 5.6, 6.0, bottom=True)
arc = [(0.5 + 7.1 * math.cos(t), 6.0 + 4.6 * math.sin(t)) for t in np.linspace(0, math.pi, 13)]
for (u0, z0), (u1, z1) in zip(arc, arc[1:]):
    S.quad("lead", (u0, s + 1.6 * (z0 - 6) / 4.6, z0), (u0, n, z0), (u1, n, z1), (u1, s + 1.6 * (z1 - 6) / 4.6, z1))
    S.beam("lead-rib", (u1, s + 1.6 * (z1 - 6) / 4.6, z1 + 0.03), (u1, n, z1 + 0.03), 0.045, 0.12)
    if 0 < z0 - 6 or 0 < z1 - 6:
        S.tri("lead", (0.5, s, 6.0), (u0, s + 1.6 * (z0 - 6) / 4.6, z0), (u1, s + 1.6 * (z1 - 6) / 4.6, z1))
porthole((0.5, s + 0.6, 7.9), (0, -1), 1.0)
for w, e in ((-12.2, -6.6), (7.6, 13.2)):
    room = [(w, -18), (e, -18), (e, -9.5), (w, -9.5)]
    ring_wall(room, FOOT, 4.9, 2.7, dict(sill=1.6, wide=1.1, spring=2.2, arch="flat", lights=2, sash=2, bar=0.05, glass="glass", stone="paint"))
    S.prism("slate", room, 4.8, 4.92); band(room, 4.7, 0.35, 0.15)
rear = [(-6.6, -25), (7.6, -25), (7.6, -20), (-6.6, -20)]
ring_wall(rear, FOOT, 4.4, 2.6, dict(sill=2.4, wide=1.4, spring=1.4, arch="flat", lights=3, sash=2, bar=0.05, glass="glass", stone="paint"))
S.prism("slate", rear, 4.3, 4.42); band(rear, 4.2, 0.35, 0.15)
apse = [(-6.4, -25), *[(0.5 + 6.9 * math.cos(t), -26 + 6.2 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 9)], (7.4, -25)]
ring_wall(apse, FOOT, 2.6, 2, dict(sill=1.0, wide=1.3, spring=1.1, arch="flat", lights=2, sash=2, bar=0.05, glass="glass", stone="paint"))
S.prism("slate", apse, 2.5, 2.62); band(apse, 2.45, 0.3, 0.12)

print(S.write(sys.argv[1], TURN, COLORS), "triangles")
