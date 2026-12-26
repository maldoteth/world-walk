"""HMS Victory in her dry dock, rigged as she was at Trafalgar.

Place, length, width and the height of each deck are measured in the national laser scan. The hull's curves, gun ports, masts and yards follow her published dimensions and the usual proportions of a first-rate ship.
u runs forward from the middle of the ship, v to her port side. Heights are above the quay.
"""
import math, sys
import numpy as np
from gothic import Stone

TURN = -67.7
S = Stone()
COLORS = {"paint-black": "#24262a", "paint-ochre": "#d9b173", "ashlar": "#d9b173", "copper": "#7d5a46", "wood-deck": "#a08c6c", "wood-mast": "#c79a58", "wood-yard": "#2b2826", "rope": "#2f2a26", "metal-gun": "#1d1f21", "glass": "#4b5a60",
          "paint": "#e8e2d2", "gold": "#c9a24a", "wood-boat": "#c9b288", "paint-red": "#8f2f2a", "paint-blue": "#2e4a78", "lamp": "#e9c98a"}
STERN, STEM = -29.5, 28.0


def beam(kind, a, b, r=0.12, r2=None, sides=4):
    a, b = np.array(a, float), np.array(b, float)
    r2 = r if r2 is None else r2
    d = (b - a) / max(np.linalg.norm(b - a), 1e-6)
    p = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
    p /= np.linalg.norm(p)
    q = np.cross(d, p)
    ring = [math.cos(2 * math.pi * (k + 0.5) / sides) * p + math.sin(2 * math.pi * (k + 0.5) / sides) * q for k in range(sides)]
    for k in range(sides):
        m, n = ring[k], ring[(k + 1) % sides]
        S.quad(kind, tuple(a + m * r), tuple(a + n * r), tuple(b + n * r2), tuple(b + m * r2))


def half(u, z):
    """Half the ship's width at a spot along her and a height: full at the waterline, leaning in above it, fine below at both ends."""
    wide = np.interp(z, [-8.4, -7.6, -5.5, -3, -0.7, 1.2, 3.4, 5.6, 7.6, 9.6], [0.5, 3.0, 6.2, 7.5, 7.9, 7.85, 7.4, 6.75, 6.35, 6.1])
    fine = np.interp(z, [-8.4, -5.5, -2.5, -0.7, 1.5, 9], [2.0, 1.7, 1.25, 1.0, 0.8, 0.66])
    t = np.clip((u - 6) / (STEM - 6), 0, 1)
    front = (1 - t ** (3.4 / fine)) ** 0.62
    s = np.clip((-u - 4) / (-STERN - 4), 0, 1)
    tail = 1 - s**2.2 * np.interp(z, [-8.4, -4, -1, 1.5, 9.6], [0.96, 0.9, 0.6, 0.3, 0.2])
    return float(max(0.18, wide * front * tail))


def rail(u):
    """The top of her side: high at the poop, lower in the waist, a little higher at the bow."""
    return float(np.interp(u, [STERN, -19.2, -19.0, -6.2, -6.0, 9.8, 10.0, STEM], [9.7, 9.4, 8.2, 7.9, 7.4, 7.5, 8.0, 8.4]))


# The hull, plank by plank from bow to stern, in the colors of each band.
rows = [("copper", -8.4, -7.4), ("copper", -7.4, -5.8), ("copper", -5.8, -4.0), ("copper", -4.0, -2.3), ("copper", -2.3, -0.7), ("paint-black", -0.7, 0.35), ("paint-ochre", 0.35, 1.85), ("paint-black", 1.85, 2.65), ("paint-ochre", 2.65, 4.05), ("paint-black", 4.05, 4.85), ("paint-ochre", 4.85, 6.15), ("paint-black", 6.15, None)]
stations = np.concatenate([np.linspace(STERN, 8, 26), np.linspace(9.5, 24, 14), 28 - 4 * np.cos(np.linspace(0, math.pi / 2, 8))[1:]])
sheer = lambda u: 0.55 * ((u - 2) / 30) ** 2
for a, b in zip(stations, stations[1:]):
    for kind, z0, z1 in rows:
        ends = [(u, z0 + sheer(u), (rail(u) if z1 is None else z1) + sheer(u) * (z1 is not None)) for u in (a, b)]
        for s in (1, -1):
            f = [(ends[0][0], s * half(a, ends[0][1]), ends[0][1]), (ends[1][0], s * half(b, ends[1][1]), ends[1][1]), (ends[1][0], s * half(b, ends[1][2]), ends[1][2]), (ends[0][0], s * half(a, ends[0][2]), ends[0][2])]
            S.quad(kind, *(f if s < 0 else f[::-1]))
            if z1 is None:  # The inside of her bulwarks.
                g = [(p[0], p[1] - s * 0.28, p[2]) for p in f]
                g = [(g[0][0], g[0][1], g[0][2] - 0.4), (g[1][0], g[1][1], g[1][2] - 0.4), g[2], g[3]]
                S.quad("paint-ochre", *(g[::-1] if s < 0 else g))
                S.quad("paint-black", *((f[3], f[2], g[2], g[3]) if s < 0 else (g[3], g[2], f[2], f[3])))
for kind, z0, z1 in rows[2:]:  # The two sides meet at her stem.
    top = rail(STEM) if z1 is None else z1 + sheer(STEM)
    S.quad(kind, (STEM, -0.2, z0 + sheer(STEM)), (STEM, 0.2, z0 + sheer(STEM)), (STEM, 0.2, top), (STEM, -0.2, top))
# Decks.
for u0, u1, z in ((STERN, -19.1, 8.3), (-19.1, -6, 6.65), (-6, 10, 6.2), (10, 26.8, 6.95)):
    n = max(2, round((u1 - u0) / 2))
    line = np.linspace(u0, u1, n + 1)
    for a, b in zip(line, line[1:]):
        S.quad("wood-deck", (a, -half(a, z) + 0.2, z), (b, -half(b, z) + 0.2, z), (b, half(b, z) - 0.2, z), (a, half(a, z) - 0.2, z))
for u, low, high, face in ((-19.1, 6.65, 8.3, 1), (-6, 6.2, 6.65, 1), (10, 6.2, 6.95, -1)):
    w = half(u, high) - 0.2
    f = [(u, -w, low), (u, w, low), (u, w, high), (u, -w, high)]
    S.quad("paint", *(f if face > 0 else f[::-1]))
for k in range(17):  # The poop's rail.
    v = -5.2 + 10.4 * k / 16
    beam("paint", (-19.1, v, 8.3), (-19.1, v, 9.2), 0.05)
beam("paint", (-19.1, -5.3, 9.25), (-19.1, 5.3, 9.25), 0.08)
# Guns behind open ports, whose lids are black outside.
for z, spots, long in ((0.72, np.linspace(-23.6, 20.6, 15), 1.5), (2.98, np.linspace(-25.2, 21.2, 15), 1.4), (5.12, np.linspace(-23.8, 20.4, 15), 1.2), (7.05, (-17.4, -14.6, -11.8, -9.0), 0.9)):
    for u in spots:
        zz = z + sheer(u)
        for s in (1, -1):
            p = lambda du, dz, out: (u + du, s * (half(u + du, zz + dz) + out), zz + dz)
            f = [p(-0.5, 0, 0.03), p(0.5, 0, 0.03), p(0.5, 0.9, 0.03), p(-0.5, 0.9, 0.03)]
            S.quad("paint-black", *(f if s < 0 else f[::-1]))
            if z < 7:
                lid = [p(-0.52, 0.95, 0.04), p(0.52, 0.95, 0.04), p(0.52, 1.25, 0.86), p(-0.52, 1.25, 0.86)]
                S.quad("paint-black", *lid)
                S.quad("paint-red", *lid[::-1])
            mid = half(u, zz + 0.45)
            beam("metal-gun", (u, s * (mid - 0.2), zz + 0.42), (u, s * (mid + long), zz + 0.5), 0.2, 0.15, 7)
# The stern: three rows of windows across and around both corners.
w = lambda z: half(STERN, z)
back = STERN - 0.05
for low, high, lean0, lean1 in ((-0.7, 2.6, 0, 0.7), (2.6, 4.9, 1.0, 1.4), (4.9, 7.1, 1.6, 2.0), (7.1, 9.8, 2.1, 2.5)):
    a, b = back - lean0, back - lean1
    out = 0 if low < 2 else 0.75
    f = [(a, w(low) + out, low), (a, -w(low) - out, low), (b, -w(high) - out, high), (b, w(high) + out, high)]
    S.quad("paint-black" if low < 2 else "paint-ochre", *f)
    S.quad("paint-black", (b, w(high) + out, high), (b, -w(high) - out, high), (STERN + 1, -w(high) - out, high + 0.02), (STERN + 1, w(high) + out, high + 0.02))
    if low > 2:
        n = 9
        for k in range(n):
            m = -(w(low) + 0.2) + 2 * (w(low) + 0.2) * (k + 0.5) / n
            at = lambda t, dv: (a + (b - a) * t - 0.05, m + dv, low + (high - low) * t)
            if high < 9:
                S.quad("glass", at(0.3, 0.5), at(0.3, -0.5), at(0.84, -0.48), at(0.84, 0.48))
                for dv in (-0.5, -0.17, 0.17, 0.5):
                    beam("paint", at(0.3, dv), at(0.84, dv * 0.96), 0.035)
                for t in (0.3, 0.57, 0.84):
                    beam("paint", at(t, 0.5), at(t, -0.5), 0.04)
        for t in (0.02, 0.98):
            beam("paint-black", (a + (b - a) * t - 0.05, w(low) + 0.75, low + (high - low) * t), (a + (b - a) * t - 0.05, -w(low) - 0.75, low + (high - low) * t), 0.13)
        for s in (1, -1):  # The galleries at her quarters.
            q = lambda u, z, more=0.0: (u, s * (half(max(u, STERN), z) + 0.75 + more), z)
            f = [q(a, low), q(STERN + 3.4, low), q(STERN + 3.4, high), q(b, high)]
            S.quad("paint-ochre", *(f if s < 0 else f[::-1]))
            g = [(STERN + 3.4, s * (half(STERN + 3.4, low) + 0.75), low), (STERN + 5.0, s * half(STERN + 5, low), low), (STERN + 5.0, s * half(STERN + 5, high), high), (STERN + 3.4, s * (half(STERN + 3.4, high) + 0.75), high)]
            S.quad("paint-ochre", *(g if s < 0 else g[::-1]))
            for k in range(4):
                u = a + (STERN + 3.4 - a) * (k + 0.5) / 4
                if high < 9:
                    h = [q(u - 0.42, low + 0.6, 0.16), q(u + 0.42, low + 0.6, 0.16), q(u + 0.42, high - 0.35, 0.16), q(u - 0.42, high - 0.35, 0.16)]
                    S.quad("glass", *(h if s < 0 else h[::-1]))
                    beam("paint", q(u, low + 0.6, 0.18), q(u, high - 0.35, 0.18), 0.04)
            beam("paint-black", q(a, low + 0.05, 0.03), q(STERN + 3.4, low + 0.05, 0.03), 0.1)
for v in (-3.4, 0, 3.4):  # Her three lanterns.
    c = (back - 2.9, v)
    beam("metal-gun", (back - 2.3, v, 9.6), (*c, 10.6), 0.06)
    S.turned([(0.16, 10.5), (0.42, 10.9), (0.46, 11.8), (0.2, 12.2)], "lamp", 8, c)
    S.turned([(0.5, 11.8), (0.24, 12.3), (0, 12.6)], "metal-gun", 8, c)
# Rudder, keel and stem.
S.block("copper", STERN - 1.7, -0.22, STERN + 0.4, 0.22, -8.6, 1.2)
S.block("copper", STERN + 0.5, -0.25, 22, 0.25, -8.9, -8.2)
stem = [(20, -8.8), (25.4, -7.2), (27.6, -4.4), (28.6, -0.6), (30.2, 2.2), (32.6, 4.4), (34.6, 6.2), (34.0, 7.0), (31.4, 5.8), (28.6, 4.6), (27.6, 2.0), (26.6, -2), (24, -6)]
for s in (1, -1):
    import shapely
    from gothic import triangles
    for t in triangles(shapely.Polygon(stem)):
        q = [(p[0], s * 0.24, p[1]) for p in t]
        area = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[2][0] - t[0][0]) * (t[1][1] - t[0][1])
        S.tri("paint-black", *(q if (area > 0) == (s < 0) else q[::-1]))
for a, b in zip(stem, stem[1:]):
    S.quad("paint-black", (a[0], -0.24, a[1]), (b[0], -0.24, b[1]), (b[0], 0.24, b[1]), (a[0], 0.24, a[1]))
    S.quad("paint-black", (a[0], 0.24, a[1]), (b[0], 0.24, b[1]), (b[0], -0.24, b[1]), (a[0], -0.24, a[1]))
for s in (1, -1):  # The rails of her head, and the figurehead: a shield with a crown between two figures.
    for z0, z1 in ((7.6, 6.6), (6.4, 5.7), (5.2, 4.8)):
        line = [(26.4 + (34 - 26.4) * t, s * (3.6 * (1 - t) ** 1.3 + 0.25), z0 + (z1 - z0) * t - 1.0 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 7)]
        for a, b in zip(line, line[1:]):
            beam("paint-ochre", a, b, 0.11)
    beam("paint", (34.2, s * 0.6, 5.6), (34.5, s * 0.55, 7.2), 0.24, 0.16, 6)
S.turned([(0.1, 6.2), (0.5, 6.5), (0.55, 7.3), (0.1, 7.6)], "paint-blue", 10, (34.9, 0))
S.turned([(0.3, 7.6), (0.45, 7.9), (0.3, 8.2), (0, 8.3)], "gold", 10, (34.8, 0))
# Masts, tops, yards and rigging: name, place, the heights of its parts, and the yards as (height, length).
MASTS = [
    (20.0, 0.46, 24.0, 40.5, 55.0, [(21.0, 27.2), (35.5, 19.4), (46.8, 12.6), (52.0, 9.0)]),
    (-3.6, 0.5, 27.5, 45.5, 62.0, [(24.0, 31.0), (40.0, 22.0), (52.6, 14.0), (58.6, 10.0)]),
    (-19.0, 0.34, 21.0, 34.0, 46.0, [(18.8, 22.4), (29.8, 15.2), (39.0, 10.0)]),
]
for u, r, top, cap, truck, yards in MASTS:
    lean = lambda z: u - 0.02 * z * (u < 10)
    beam("wood-mast", (u, 0, 2), (lean(top + 4), 0, top + 4), r, r * 0.78, 12)
    for z in np.arange(9, top - 1, 1.5):
        S.turned([(r * 1.04, z), (r * 1.06, z + 0.05), (r * 1.06, z + 0.3), (r * 1.04, z + 0.35)], "paint-black", 12, (lean(z), 0))
    beam("wood-mast", (lean(top) + 0.7, 0, top - 0.6), (lean(cap + 2) + 0.7, 0, cap + 2), r * 0.55, r * 0.42, 9)
    beam("wood-mast", (lean(cap) + 1.1, 0, cap - 0.4), (lean(truck) + 1.1, 0, truck), r * 0.34, r * 0.16, 7)
    S.turned([(0.2, truck), (0.2, truck + 0.12), (0, truck + 0.2)], "gold", 8, (lean(truck) + 1.1, 0))
    wide = 2.7 if u > -10 else 2.0
    S.prism("wood-yard", [(lean(top) - wide * 0.75, -wide), (lean(top) + wide * 0.55, -wide), (lean(top) + wide * 0.95, -wide * 0.5), (lean(top) + wide * 0.95, wide * 0.5), (lean(top) + wide * 0.55, wide), (lean(top) - wide * 0.75, wide)], top, top + 0.22, bottom=True)
    beam("wood-yard", (lean(cap) - 0.4, -1.3, cap - 0.1), (lean(cap) - 0.4, 1.3, cap - 0.1), 0.09)
    for k, (z, long) in enumerate(yards):
        x = lean(z) + (0.75, 1.15, 1.4, 1.5)[k]
        for s in (1, -1):
            beam("wood-yard", (x, 0, z), (x, s * long / 2, z), 0.3 - 0.06 * k, 0.12 - 0.02 * k, 7)
            beam("rope", (x, s * long / 2, z), (lean(z) + 0.4, 0, z + long * 0.22), 0.035, sides=3)
            foot = [(x - 0.12, s * long / 2 * t, z - 0.9 * math.sin(math.pi * min(1, (t % 0.34) / 0.34))) for t in np.linspace(0.04, 1, 13)]
            for a, b in zip(foot, foot[1:]):
                beam("rope", a, b, 0.022, sides=3)
        # Her sails, furled on top of the yards.
        if k < 3:
            roll = [(x - 0.1, long / 2 * 0.9 * t, z + 0.32 - 0.03 * k) for t in np.linspace(-1, 1, 15)]
            for j, (a, b) in enumerate(zip(roll, roll[1:])):
                fat = lambda t: 0.16 + 0.22 * (1 - abs(t[1]) / (long / 2)) * (1 - 0.2 * k)
                beam("paint", a, b, fat(a), fat(b), 7)
    # Shrouds, with their rope ladders.
    number = 9 if u > -10 else 6
    for s in (1, -1):
        feet = [(u - 0.6 - 0.95 * k, s * (half(np.clip(u - 0.6 - 0.95 * k, STERN, STEM), 6) + 0.75), 6.2) for k in range(number)]
        head = (lean(top) - 0.1, s * 0.35, top + 1.0)
        for p in feet:
            beam("rope", p, head, 0.045, 0.035, 3)
            beam("rope", (p[0], s * (abs(p[1]) - 0.7), 4.6), p, 0.05, sides=3)
        a, b = np.array(feet[0]), np.array(feet[-1])
        S.block("paint-black", b[0] - 0.4, a[1] - s * 0.95, a[0] + 0.4, a[1] + s * 0.12, 6.0, 6.2, bottom=True)
        for t in np.arange(0.05, 0.93, 0.045):
            beam("rope", a + (np.array(head) - a) * t, b + (np.array(head) - b) * t, 0.022, sides=3)
        up = (lean(cap) + 0.5, s * 0.15, cap - 0.2)
        edge = [(lean(top) + d, s * wide * 0.97, top + 0.2) for d in (0.9, 0.2, -0.5, -1.2)]
        for p in edge:
            beam("rope", p, up, 0.035, 0.025, 3)
        for t in np.arange(0.06, 0.92, 0.06):
            beam("rope", np.array(edge[0]) + (np.array(up) - edge[0]) * t, np.array(edge[-1]) + (np.array(up) - edge[-1]) * t, 0.02, sides=3)
        for d in (0, 1.1):  # Backstays.
            beam("rope", (u - 0.95 * number - 0.6 - d, s * (half(np.clip(u - 0.95 * number, STERN, STEM), 6) + 0.6), 6.2), (lean(cap if d else truck - 6) + 0.9, 0, cap if d else truck - 6), 0.03, sides=3)
# Bowsprit and jib boom, with the stays that run down to them.
sprit = lambda t: (24.5 + 34.5 * t, 0, 7.6 + 14.6 * t)
beam("wood-mast", sprit(0), sprit(0.56), 0.46, 0.34, 10)
beam("wood-yard", sprit(0.5), sprit(0.84), 0.22, 0.17, 7)
beam("wood-yard", sprit(0.8), sprit(1.08), 0.15, 0.08, 6)
for t, long in ((0.42, 19), (0.76, 13)):
    x, _, z = sprit(t)
    for s in (1, -1):
        beam("wood-yard", (x, 0, z - 0.5), (x, s * long / 2, z - 0.5), 0.2, 0.09, 6)
for a, b in ((sprit(0.36), (20.3, 0, 24.6)), (sprit(0.55), (20.6, 0, 40)), (sprit(0.83), (21, 0, 48)), (sprit(1.06), (21.1, 0, 54)), ((22.5, 0, 7.5), (-3.2, 0, 28)), ((20.2, 0, 24.5), (-3.2, 0, 45)), ((20.6, 0, 40.5), (-3.4, 0, 56)), ((-2.6, 0, 8), (-19, 0, 21.5)), ((-3.9, 0, 27), (-18.9, 0, 34)), ((-4, 0, 45), (-18.8, 0, 44)), (sprit(0.55), (33, 0, 3.4)), (sprit(0.36), (32, 0, 2.6))):
    beam("rope", a, b, 0.05, sides=3)
# Gaff, boom and the ensign.
beam("wood-yard", (-19.6, 0, 16.4), (-30.6, 0, 23.0), 0.17, 0.1, 6)
beam("wood-yard", (-19.6, 0, 10.6), (-36.0, 0, 12.0), 0.22, 0.14, 6)
beam("rope", (-30.6, 0, 23.0), (-19.4, 0, 33), 0.03, sides=3)
beam("rope", (-36, 0, 12), (-19.4, 0, 33), 0.03, sides=3)
flag = lambda x, z: (-31.0 - x, 0.35 * math.sin(x * 1.5), 21.8 - 0.35 * x - z)
for x in range(6):
    for z in range(3):
        near = x < 3 and z < 2
        f = [flag(x, z + 1), flag(x + 1, z + 1), flag(x + 1, z), flag(x, z)]
        S.quad("paint-blue" if near and (x, z) != (1, 0) else "paint", *f)
        S.quad("paint-blue" if near and (x, z) != (1, 0) else "paint", *f[::-1])
for p, q in (((0, 1.5), (6, 1.5)), ((3, 0), (3, 3)), ((0, 1), (3, 1)), ((1.5, 0), (1.5, 2))):
    n = 6
    line = [flag(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n + 1)]
    for a, b in zip(line, line[1:]):
        beam("paint-red", a, b, 0.16)
# Boats on the beams over the waist, and hammocks along the rails.
for v, long in ((-2.6, 9.6), (0, 10.4), (2.6, 9.0)):
    rings = []
    for t in np.linspace(-1, 1, 9):
        r = 1.05 * (1 - abs(t) ** 2.6) + 0.06
        rings.append([(2 + long / 2 * t, v + r * math.cos(a), 7.7 + 0.35 * t * t + 0.95 * -math.sin(a) * (0.4 + 0.6 * r)) for a in np.linspace(0, math.pi, 8)])
    for a, b in zip(rings, rings[1:]):
        for k in range(7):
            S.quad("wood-boat", a[k], a[k + 1], b[k + 1], b[k])
            S.quad("wood-boat", b[k], b[k + 1], a[k + 1], a[k])
for u in np.linspace(-4, 8.6, 6):
    beam("paint-ochre", (u, -half(u, 7) + 0.2, 6.6), (u, half(u, 7) - 0.2, 6.6), 0.16)
for u in np.arange(-18, 25, 1.0):
    if -6 < u < 10:
        continue
    for s in (1, -1):
        z = rail(u)
        beam("paint", (u, s * (half(u, z) - 0.15), z + 0.18), (u + 0.9, s * (half(u + 0.9, z) - 0.15), z + 0.18), 0.24, sides=6)
for u, v, a, b, z in ((-24.5, 0, 2.4, 2, 9.2), (-10.5, 0, 2.6, 2.2, 7.0), (15.2, 0, 2.6, 2.2, 7.3), (23, 0, 1.8, 1.6, 8.0)):
    S.block("paint-ochre", u - a / 2, v - b / 2, u + a / 2, v + b / 2, 6.6 if z < 9 else 8.3, z)
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
