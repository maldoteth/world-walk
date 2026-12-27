"""Hampton Court Palace. Its plan, every wing, roof and chimney come from the national laser scan.
Storeys, windows, turrets and dressings follow openly licensed photos on Wikimedia Commons and the national list of historic buildings.

u runs along the palace toward the east-south-east, v toward the north-north-east, both from a spot in the east range of Clock Court.
Heights are above the paving of Base Court. A walk leads through it: Great Gatehouse, Anne Boleyn's Gateway, Clock Court, Fountain Court, east front.
"""
import math, sys
import numpy as np
import shapely
from gothic import Stone
from homes import kit

S = Stone()
FOOT = -4.0
sash, casement, front, house, dormer, stack = kit(S, FOOT)
COLORS = {"brick": "#8a5845", "brick red": "#a3573c", "brick orange": "#a35c3f", "brick chimney": "#94503b", "ashlar": "#d6cab0", "stone": "#c9bda3", "lead": "#8d9296", "roof tile": "#7c4a39", "slate": "#6d7075",
          "paint": "#eceae2", "wood": "#5b4635", "glass": "#2a3036", "gold": "#c9a13c", "paint blue": "#2f5a86", "timber": "#4a3c30"}
AXIS, GATE = -13.6, 0.1  # The way through the east half, and the one through the two gatehouses.


def along(a, b):
    """A reader for spots on a wall from a to b: meters along it, height, and how far it stands out."""
    long = math.dist(a, b)
    d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
    n = (d[1], -d[0])
    return long, lambda s, z, out=0.0: (a[0] + d[0] * s + n[0] * out, a[1] + d[1] * s + n[1] * out, z)


def slab(kind, a, b, s0, s1, low, high, out):
    """A flat piece of stone on a wall."""
    _, at = along(a, b)
    S.prism(kind, [at(s0, 0, out)[:2], at(s1, 0, out)[:2], at(s1, 0, -0.05)[:2], at(s0, 0, -0.05)[:2]], low, high, bottom=low > 0.5)


def even(long, n, edge=0.0):
    return [edge + (long - 2 * edge) * (k + 0.5) / n for k in range(n)]


# ---- Wolsey's and Henry's brick courts


def light(at, sill, wide=1.35, tall=1.7, lights=2):
    """A Tudor window: stone uprights and a stone frame."""
    return dict(at=at, sill=sill, wide=wide, spring=tall, arch="flat", lights=lights, sash=1, stone="ashlar", bar=0.15, mended=True)


def tudor(a, b, high, n=None, rows=((1.1, 1.5), (4.7, 2.1)), kind="brick", skip=(), wide=1.35, notch=1.7, bands=(3.75, 7.7), extra=(), rise=1.35, pins=0, gap=None):
    """A brick wall with rows of windows, stone bands and battlements. `gap` is the open way through it: (middle, width, height, depth)."""
    long, at = along(a, b)
    n = n or max(1, round(long / 4.2))
    windows = [light(s, z, wide, t) for z, t in rows if z + t < high - 0.5 for k, s in enumerate(even(long, n)) if k not in skip and not (gap and abs(s - gap[0]) < gap[1] / 2 + wide and z < gap[2] + 1.5)]
    windows += list(extra)
    if gap:
        s, w, t, deep = gap
        windows.append(dict(at=s, sill=FOOT, wide=w, spring=t - w * 0.36 - FOOT, arch="low", stone="ashlar", through=deep))
    front(a, b, FOOT, high, windows, kind, edge="ashlar", rim=0.2, deep=0.32)
    for z in bands:
        if z < high - 0.8:
            cut = [0, long] if not gap or z > gap[2] + 0.4 else [0, gap[0] - gap[1] / 2 - 0.3, gap[0] + gap[1] / 2 + 0.3, long]
            for s0, s1 in zip(cut[::2], cut[1::2]):
                slab("ashlar", a, b, s0, s1, z, z + 0.16, 0.09)
    slab("ashlar", a, b, 0, long, high - 0.12, high + 0.06, 0.16)
    if rise:
        S.parapet(a, b, high, high + rise, 0.4, notch=notch, kind=kind)
    for k in range(pins):
        s = long * (k + 0.5) / pins
        S.pinnacle(*at(s, 0, 0.12)[:2], high - 1.6, high + rise + 1.5, 0.34)


def octagon(u, v, r, low, high, kind, cap=None, top=1.2, slits=()):
    """An eight-sided turret with battlements, or with a lead cap that swells like an onion."""
    ring = lambda k: [(u + k * math.cos(math.pi / 8 + math.pi * i / 4), v + k * math.sin(math.pi / 8 + math.pi * i / 4)) for i in range(8)]
    S.prism(kind, ring(r), low, high)
    for z in (3.75, 7.7, high - 1.5, high - 0.05):
        if z < high:
            S.prism("ashlar", ring(r + 0.1), z, z + 0.2, bottom=True)
    for z in slits:
        for i in (0, 2, 3, 4, 6):
            t = math.pi * i / 4
            c = (u + (r * 0.925) * math.cos(t), v + (r * 0.925) * math.sin(t))
            S.block("ashlar", c[0] - 0.24, c[1] - 0.24, c[0] + 0.24, c[1] + 0.24, z, z + 1.1, bottom=True)
            c = (u + (r * 0.95) * math.cos(t), v + (r * 0.95) * math.sin(t))
            S.block("glass", c[0] - 0.16, c[1] - 0.16, c[0] + 0.16, c[1] + 0.16, z + 0.12, z + 0.98)
    if cap:
        S.onion((u, v), r * 0.98, high, cap, "lead", 16)
        return
    p, q = ring(r + 0.02), ring(r - 0.34)
    for i in range(8):
        a, b, c, d = p[i], p[(i + 1) % 8], q[(i + 1) % 8], q[i]
        S.prism(kind, [a, b, c, d], high, high + top * 0.5)
        f = lambda x, y, k: (x[0] + (y[0] - x[0]) * k, x[1] + (y[1] - x[1]) * k)
        S.prism(kind, [f(a, b, 0.24), f(a, b, 0.76), f(d, c, 0.76), f(d, c, 0.24)], high + top * 0.5, high + top)
        S.prism("ashlar", [f(a, b, 0.2), f(a, b, 0.8), f(d, c, 0.8), f(d, c, 0.2)], high + top, high + top + 0.12, bottom=True)


def pitched(u0, v0, u1, v1, eaves, top, kind="roof tile", hip=(0, 0), way=None):
    """A roof over a rectangle, with its ridge along the longer side unless `way` says otherwise."""
    way = way or ("u" if u1 - u0 >= v1 - v0 else "v")
    if way == "u":
        S.ridge((u0, (v0 + v1) / 2), (u1, (v0 + v1) / 2), (v1 - v0) / 2, eaves, top, kind, rolls=0, hip=hip)
    else:
        S.ridge(((u0 + u1) / 2, v0), ((u0 + u1) / 2, v1), (u1 - u0) / 2, eaves, top, kind, rolls=0, hip=hip)


def gable(a, b, eaves, top, kind="brick"):
    long, at = along(a, b)
    S.tri(kind, at(0, eaves), at(long, eaves), at(long / 2, top))


def box(u0, v0, u1, v1, high, kind="brick", sides="senw", roof="lead", **k):
    """A plain wing with battlements: `sides` names the ones that can be seen."""
    c = {"s": ((u0, v0), (u1, v0)), "e": ((u1, v0), (u1, v1)), "n": ((u1, v1), (u0, v1)), "w": ((u0, v1), (u0, v0))}
    for s in sides:
        tudor(*c[s], high, kind=kind, **k)
    S.quad(roof, (u0, v0, high - 0.1), (u1, v0, high - 0.1), (u1, v1, high - 0.1), (u0, v1, high - 0.1))


def oriel(a, b, s, low, high, wide, out):
    """The stone bay window over a gate, with the royal arms carved under it."""
    long, at = along(a, b)
    p = [at(s - wide / 2, 0)[:2], at(s - wide / 2 + out * 0.6, 0, out)[:2], at(s + wide / 2 - out * 0.6, 0, out)[:2], at(s + wide / 2, 0)[:2]]
    foot = [at(s - wide / 4, 0)[:2], at(s - wide / 4, 0, 0.1)[:2], at(s + wide / 4, 0, 0.1)[:2], at(s + wide / 4, 0)[:2]]
    for i in range(3):
        S.quad("ashlar", (*foot[i], low - 0.9), (*foot[i + 1], low - 0.9), (*p[i + 1], low), (*p[i], low))
        w = math.dist(p[i], p[i + 1])
        S.wall(p[i], p[i + 1], low, high, [dict(at=w / 2, sill=low + 2.1, wide=w - 0.3, spring=high - low - 2.9, arch="flat", lights=4 if i == 1 else 1, transoms=(0.5,), bar=0.12, deep=0.2)], kind="ashlar", deep=0.2)
        slab("ashlar", p[i], p[i + 1], 0, w, low, low + 0.2, 0.1)
        slab("ashlar", p[i], p[i + 1], 0, w, low + 1.7, low + 1.9, 0.1)
        slab("ashlar", p[i], p[i + 1], 0, w, high - 0.2, high, 0.12)
    slab("stone", p[1], p[2], 0.25, math.dist(p[1], p[2]) - 0.25, low + 0.35, low + 1.55, 0.09)
    S.prism("ashlar", p, high - 0.02, high + 0.1)


# Base Court: two storeys all round.
for a, b, k in (
    ((-92.4, 35.1), (-92.4, 10.75), dict(n=6, pins=6)),  # West front, north of the gate
    ((-92.4, -10.5), (-92.4, -25.5), dict(n=4, pins=4)),
    ((-82.4, 10.75), (-82.4, 25.1), dict(n=3)),
    ((-82.4, -25.5), (-82.4, -10.5), dict(n=3)),
    ((-82.4, 25.1), (-36.7, 25.1), dict(n=11)),
    ((-34.9, -25.5), (-82.4, -25.5), dict(n=11)),
    ((-36.7, 35.1), (-94.2, 35.1), dict(n=14)),
    ((-94.2, 35.1), (-94.2, 25.1), dict(n=2)),
    ((-96, -34.5), (-31.7, -34.5), dict(n=15)),
):
    tudor(a, b, 8.6, **k)
pitched(-91.9, 10, -82.9, 30, 8.4, 10.8)
pitched(-91.9, -30, -82.9, -10, 8.4, 10.7)
pitched(-94, 25.6, -36.7, 34.6, 8.4, 10.9)
pitched(-95.8, -34, -30, -26, 8.4, 11.1)

# The Great Gatehouse, outside and in.
WEST, EAST = -93.6, -82.2
for a, b in (((WEST, 10.4), (WEST, -10.2)), ((EAST, -10.2), (EAST, 10.4))):
    long, at = along(a, b)
    m = long / 2
    inner = a[0] > -90
    rows = [light(m + s * 5.1, z, 1.35, 1.6) for s in (-1, 1) for z in (1.3, 4.9, 8.6)]
    windows = [*rows, dict(at=m, sill=FOOT, wide=3.8, spring=3.4 - FOOT, arch="low", stone="ashlar", through=(EAST - WEST) / 2 + 0.01)]
    front(a, b, FOOT, 12.2, windows, "brick orange", edge="ashlar", rim=0.24, deep=0.35)
    for z in (3.75, 7.7):
        for s0, s1 in ((2.4, m - 2.5), (m + 2.5, long - 2.4)):
            slab("ashlar", a, b, s0, s1, z, z + 0.2, 0.1)
    slab("ashlar", a, b, 0, long, 12.05, 12.3, 0.16)
    for s0, s1 in ((2, m - 3.0), (m + 3.0, long - 2)):
        S.parapet(at(s0, 0)[:2], at(s1, 0)[:2], 12.3, 13.5, 0.4, notch=1.25, kind="brick orange")
    # The middle rises higher, between two slim turrets with stone caps.
    S.prism("brick orange", [at(m - 2.4, 0, 0.35)[:2], at(m + 2.4, 0, 0.35)[:2], at(m + 2.4, 0, -1)[:2], at(m - 2.4, 0, -1)[:2]], 5.5, 13.9, bottom=True)
    S.prism("ashlar", [at(m - 2.5, 0, 0.45)[:2], at(m + 2.5, 0, 0.45)[:2], at(m + 2.5, 0, -1)[:2], at(m - 2.5, 0, -1)[:2]], 13.9, 14.1, bottom=True)
    S.parapet(at(m - 2.3, 0, 0.35)[:2], at(m + 2.3, 0, 0.35)[:2], 14.1, 15.3, 0.3, pierced=True)
    for s in (m - 0.0, m - 1.9, m + 1.9):
        S.pinnacle(*at(s, 0, 0.25)[:2], 14.1, 17.3, 0.3)
    for s in (m - 3.05, m + 3.05):
        octagon(*at(s, 0, 0.1)[:2], 0.75, FOOT, 16.0, "brick orange", cap=1.8)
    oriel(at(0, 0, 0.35)[:2], at(long, 0, 0.35)[:2], m, 5.9, 13.2, 3.5, 0.75)
    for s in (0.9, long - 0.9):
        octagon(*at(s, 0, 0.5 if not inner else 0.3)[:2], 1.85, FOOT, 15.6 if not inner else 14.2, "brick orange", slits=(4.9, 8.7, 12.0) if inner else (12.0,))
    if not inner:
        # Emperors in round stone frames.
        for s in (0.9, long - 0.9):
            ring = lambda r, out: [at(s + r * math.cos(t), 6.3 + r * math.sin(t), out) for t in np.linspace(0, 2 * math.pi, 13)]
            for r0, r1, o0, o1, kind in ((0.0, 0.4, 2.3, 2.26, "roof tile"), (0.4, 0.45, 2.26, 2.4, "ashlar"), (0.45, 0.68, 2.4, 2.4, "ashlar"), (0.68, 0.72, 2.4, 2.1, "ashlar")):
                p, q = ring(r0, o0), ring(r1, o1)
                for i in range(12):
                    S.quad(kind, p[i], q[i], q[i + 1], p[i + 1])
S.quad("lead", (WEST, -10, 12), (EAST, -10, 12), (EAST, 10, 12), (WEST, 10, 12))
S.quad("ashlar", (WEST, GATE - 1.9, 4.77), (WEST, GATE + 1.9, 4.77), (EAST, GATE + 1.9, 4.77), (EAST, GATE - 1.9, 4.77))

# Anne Boleyn's Gateway, with the great clock toward Clock Court and the bells above.
W2, E2 = -34.2, -24.9
for a, b, clock in (((W2, 5.0), (W2, -4.6), False), ((E2, -4.6), (E2, 5.0), True)):
    long, at = along(a, b)
    m = GATE - a[1] if clock else a[1] - GATE
    windows = [dict(at=m, sill=FOOT, wide=3.3, spring=3.3 - FOOT, arch="low", stone="ashlar", through=(E2 - W2) / 2 + 0.01), light(m, 9.3 if clock else 12.4, 1.9, 1.2, 3)]
    front(a, b, FOOT, 16.2, windows, "brick orange", edge="ashlar", rim=0.24, deep=0.35)
    for s in (0.35, long - 0.35):
        octagon(*at(s, 0, 0.2)[:2], 1.65, FOOT, 17.0, "brick orange", slits=(4.9, 8.7, 12.4))
    slab("ashlar", a, b, 1.5, long - 1.5, 7.7, 7.9, 0.1)
    slab("ashlar", a, b, 1.5, long - 1.5, 16.1, 16.4, 0.2)
    if clock:
        slab("ashlar", a, b, m - 2.25, m + 2.25, 11.2, 15.7, 0.12)
        slab("stone", a, b, m - 1.3, m + 1.3, 5.3, 7.2, 0.12)
        disc = lambda r, out: [at(m + r * math.cos(t), 13.45 + r * math.sin(t), out) for t in np.linspace(0, 2 * math.pi, 33)]
        for r0, r1, o, kind in ((1.62, 1.95, 0.17, "timber"), (1.1, 1.62, 0.16, "gold"), (0.62, 1.1, 0.18, "paint blue"), (0.0, 0.62, 0.2, "ashlar")):
            p, q = disc(r0, o), disc(r1, o)
            for i in range(32):
                S.quad(kind, p[i], q[i], q[i + 1], p[i + 1])
        for i in range(24):
            t = 2 * math.pi * i / 24
            c = [at(m + r * math.cos(t + e), 13.45 + r * math.sin(t + e), 0.19) for r, e in ((1.68, -0.05), (1.9, -0.045), (1.9, 0.045), (1.68, 0.05))]
            S.quad("gold", *c)
        # The hand, with a sun on it.
        c = [at(m + r * math.cos(1.0 + e), 13.45 + r * math.sin(1.0 + e), 0.24) for r, e in ((0.1, -0.8), (1.75, -0.03), (1.75, 0.03), (0.1, 0.8))]
        S.quad("gold", *c)
    else:
        oriel(a, b, m, 6.0, 12.0, 3.0, 0.6)
for a, b in (((W2, -4.6), (E2, -4.6)), ((E2, 5.0), (W2, 5.0))):
    S.wall(a, b, 9, 16.2, kind="brick orange")
S.quad("lead", (W2, -4.6, 16.2), (E2, -4.6, 16.2), (E2, 5, 16.2), (W2, 5, 16.2))
S.quad("ashlar", (W2, GATE - 1.65, 4.49), (W2, GATE + 1.65, 4.49), (E2, GATE + 1.65, 4.49), (E2, GATE - 1.65, 4.49))
C = (-28.6, 0.3)
S.turned([(3.3, 16.2), (2.6, 17.2), (2.0, 17.7), (0, 17.7)], "lead", 8, C)
S.turned([(1.75, 17.7), (1.75, 18.4), (1.6, 18.5), (0, 18.5)], "paint", 8, C)
for i in range(8):
    t = math.pi * (i + 0.5) / 4
    c = (C[0] + 1.35 * math.cos(t), C[1] + 1.35 * math.sin(t))
    S.turned([(0.17, 18.5), (0.15, 20.9)], "paint", 6, c)
S.turned([(0.45, 19.2), (0.42, 19.7), (0.2, 20.1), (0, 20.2)], "timber", 10, C)
S.turned([(1.55, 20.9), (1.7, 21.15), (1.6, 21.25), (0, 21.25)], "paint", 16, C)
S.turned([(1.5, 21.25), (1.42, 21.8), (1.15, 22.4), (0.7, 22.85), (0.18, 23.1), (0.1, 23.5), (0, 23.5)], "lead", 16, C)
S.turned([(0.0, 23.4), (0.22, 23.55), (0.26, 23.75), (0.1, 24.0), (0, 24.3)], "gold", 8, C)

# The ranges on both sides of it.
tudor((-34.9, 15), (-34.9, 5.75), 10.6, n=2, rows=((1.1, 1.5), (4.7, 2.0), (8.1, 1.3)))
tudor((-34.9, -4.6), (-34.9, -25.5), 10.6, n=5, rows=((1.1, 1.5), (4.7, 2.0), (8.1, 1.3)))
tudor((-25.7, 5.0), (-25.7, 15), 10.6, n=2, rows=((1.1, 1.5), (4.7, 2.0), (8.1, 1.3)))
tudor((-25.7, -25.5), (-25.7, -4.6), 10.6, n=5, rows=((1.1, 1.5), (4.7, 2.0), (8.1, 1.3)))
pitched(-34.5, 4, -26.1, 15.5, 10.5, 13.1)
pitched(-34.5, -33, -26.1, -4, 10.5, 12.4)
box(-36.7, 15, -30.5, 35.1, 9.9, sides="wns", n=4)

# The Great Hall: tall windows over the cellars, buttresses, and a roof that bends halfway up.
H0, H1, V0, V1 = -30.5, 4.2, 14.8, 30.0
hall = lambda at, wide=3.2, lights=4, sill=8.6, tall=4.6: dict(at=at, sill=sill, wide=wide, spring=tall, arch="low", lights=lights, transoms=(0.5,), bar=0.17, mended=True)
for a, b, bay in (((H0, V0), (H1, V0), 5), ((H1, V1), (H0, V1), None)):
    long, at = along(a, b)
    spots = even(long, 7, 0.8)
    windows = [hall(s) for k, s in enumerate(spots) if k != bay]
    windows += [light(s, 1.6, 1.3, 1.5) for k, s in enumerate(spots) if k != bay]
    if bay:
        # The bay window beside the King's table, from the floor of the hall to its roof.
        s = spots[bay]
        p = [at(s - 2.1, 0)[:2], at(s - 1.7, 0, 1.7)[:2], at(s + 1.7, 0, 1.7)[:2], at(s + 2.1, 0)[:2]]
        for i in range(3):
            w = math.dist(p[i], p[i + 1])
            S.wall(p[i], p[i + 1], FOOT, 15.6, [dict(at=w / 2, sill=5.2, wide=w - 0.5, spring=8.2, arch="low", lights=4 if i == 1 else 2, transoms=(0.25, 0.5, 0.75), bar=0.14, deep=0.25)], kind="ashlar" if i == 1 else "brick", deep=0.25)
            S.parapet(p[i], p[i + 1], 15.6, 16.7, 0.3, notch=1.1, kind="ashlar")
        S.prism("lead", p, 15.4, 15.62)
    front(a, b, FOOT, 15.6, windows, "brick", edge="ashlar", rim=0.22, deep=0.6)
    for z in (4.1, 7.8, 15.5):
        slab("ashlar", a, b, 0, long, z, z + 0.2, 0.12)
    S.parapet(a, b, 15.7, 17.3, 0.45, notch=1.7, kind="brick")
    for k in range(8):
        s = 0.8 + (long - 1.6) * k / 7
        if bay is None or k not in (bay, bay + 1):
            S.buttress(at(s, 0)[:2], (at(s, 0, 1)[0] - at(s, 0)[0], at(s, 0, 1)[1] - at(s, 0)[1]), [(1.25, 5.5), (0.95, 10.5), (0.6, 14.6)], 0.9, "brick")
            S.pinnacle(*at(s, 0, 0.25)[:2], 14.4, 19.0, 0.42)
mid = (V0 + V1) / 2
for a, b in (((H0, V1), (H0, V0)), ((H1, V0), (H1, V1))):
    long, at = along(a, b)
    crown = [(long, 17.2), (long - 4.3, 22.6), (long / 2 + 0.6, 23.4), (long / 2 - 0.6, 23.4), (4.3, 22.6), (0, 17.2)]
    S.wall(a, b, 8, 17.2, [dict(at=long / 2, sill=10.4, wide=7.0, spring=5.2, arch="low", lights=7, transoms=(0.5,), bar=0.17)], kind="brick", deep=0.5, gable=crown)
    S.wall(at(long, 0, -0.5)[:2], at(0, 0, -0.5)[:2], 15, 17.2, kind="brick", gable=[(long - p, z) for p, z in crown[::-1]])
    for (s0, z0), (s1, z1) in zip(crown[:-1], crown[1:]):
        S.quad("ashlar", at(s0, z0 + 0.12, 0.12), at(s0, z0 + 0.12, -0.6), at(s1, z1 + 0.12, -0.6), at(s1, z1 + 0.12, 0.12))
        S.quad("ashlar", at(s0, z0 - 0.2, 0.12), at(s0, z0 + 0.12, 0.12), at(s1, z1 + 0.12, 0.12), at(s1, z1 - 0.2, 0.12))
    for s in (0.2, long - 0.2):
        octagon(*at(s, 0, -0.1)[:2], 1.05, 8, 19.0, "brick", cap=2.1)
    for s, z in ((4.3, 22.7), (long - 4.3, 22.7), (long / 2, 23.4)):
        S.pinnacle(*at(s, 0, -0.25)[:2], z, z + 2.3, 0.36)
for s in (-1, 1):
    v = V0 if s < 0 else V1
    p = [(H0 + 0.4, v, 16.0), (H1 - 0.4, v, 16.0), (H1 - 0.4, v - s * 4.1, 21.7), (H0 + 0.4, v - s * 4.1, 21.7)]
    S.quad("slate", *(p if s < 0 else p[::-1]))
    p = [(H0 + 0.4, v - s * 4.1, 21.7), (H1 - 0.4, v - s * 4.1, 21.7), (H1 - 0.4, mid, 22.7), (H0 + 0.4, mid, 22.7)]
    S.quad("lead", *(p if s < 0 else p[::-1]))

# The Great Watching Chamber, and what lies between it, the chapel and the kitchens.
box(4.2, 9.5, 14.5, 39.5, 12.7, sides="en", n=6, rows=((1.1, 1.5), (4.6, 1.8), (8.3, 2.9)))
box(14.5, 30, 24.5, 43.5, 6.2, sides="sen", n=2, rows=((1.1, 1.5), (3.8, 1.3)), rise=0.6)
box(28.2, 9.5, 35, 38, 8.3, sides="we", n=6, rise=0.8)
box(4, 39.5, 14.5, 51, 9.4, sides="en", n=2, rise=0.7)


# ---- The kitchens on the north side: long tiled roofs and rows of gables.


def barn(u0, v0, u1, v1, eaves, top, way=None, sides="senw", n=None, kind="brick"):
    way = way or ("u" if u1 - u0 >= v1 - v0 else "v")
    c = {"s": ((u0, v0), (u1, v0)), "e": ((u1, v0), (u1, v1)), "n": ((u1, v1), (u0, v1)), "w": ((u0, v1), (u0, v0))}
    for s in sides:
        a, b = c[s]
        long = math.dist(a, b)
        k = n or max(1, round(long / 4.6))
        front(a, b, FOOT, eaves, [light(x, z, 1.2, 1.4) for x in even(long, k) for z in (1.2, 4.6) if z + 1.9 < eaves], kind, edge="ashlar", rim=0.18, deep=0.28)
        if s in ("ew" if way == "u" else "sn"):
            gable(a, b, eaves, top, kind)
    pitched(u0 - 0.2 * (way == "v"), v0 - 0.2 * (way == "u"), u1 + 0.2 * (way == "v"), v1 + 0.2 * (way == "u"), eaves - 0.1, top, way=way)


for k in range(7):
    u = -99 + 8.55 * k
    barn(u, 50.8, u + 8.5, 61.4, 6.2, 9.4, way="v", sides="sn", n=2)
barn(-39, 51, -10, 60.2, 8.2, 12.5)
barn(-10, 39, -4, 60.6, 7, 11, way="v")
barn(-3.6, 39, 3, 60.6, 7, 11, way="v", sides="sen")
barn(3, 51, 26, 60, 7.2, 10.6)
barn(-68.6, 40, -58, 49.5, 6.6, 9.5)
barn(-58, 42.6, -40.5, 50, 6.6, 9.4)
barn(-31.7, 30, -24, 51, 7.2, 10.5, way="v", sides="ew")
S.block("lead", -36.8, 35.1, -31.7, 51, FOOT, 5.4)

# Henry's two wings beside the west front.
for box4, hi, top, side in (((-122.4, 34, -112.5, 62.5), 10.2, 12.4, "wsen"), ((-113, 35, -90, 43.4), 8.6, 11, "sn"), ((-95.6, 43, -85.6, 62), 7.8, 10, "wen"), ((-113, 52.8, -95.6, 62.2), 9.4, 12.6, "sn"),
                            ((-124, -53, -116, -32.2), 9.6, 11.6, "wsen"), ((-116, -42.6, -95.6, -33.4), 8.6, 10.8, "sn"), ((-103.5, -62, -90.5, -42), 7.6, 10.4, "wsen")):
    u0, v0, u1, v1 = box4
    c = {"s": ((u0, v0), (u1, v0)), "e": ((u1, v0), (u1, v1)), "n": ((u1, v1), (u0, v1)), "w": ((u0, v1), (u0, v0))}
    for s in side:
        tudor(*c[s], hi)
    pitched(u0 + 0.4, v0 + 0.4, u1 - 0.4, v1 - 0.4, hi - 0.1, top)
for u, v in ((-122, 61.6), (-121.6, 34.4), (-123.6, -32.8), (-123.4, -52.6)):
    octagon(u, v, 1.35, FOOT, 12.6, "brick", slits=(8.4,))
# The long low building south of Base Court.
box(-88, -46.3, -32, -38.5, 6.4, sides="sewn", n=14, rows=((1.0, 2.6),), rise=0.5, bands=(5.2,))
for u0, u1 in ((-74, -45),):
    S.block("brick", u0, -38.6, u1, -34.4, FOOT, 7.3)

# Chapel Royal and the court behind it.
box(35, 11, 48, 29.4, 12.2, sides="wne", n=4, rows=((1.1, 1.5), (4.6, 1.8), (8.3, 2.4)), rise=1.0)
long, at = along((48, 16), (67.5, 16))
for a, b in (((48, 16), (67.5, 16)), ((67.5, 27.4), (48, 27.4))):
    long, at = along(a, b)
    front(a, b, FOOT, 12.8, [hall(s, 2.9, 4, 6.4, 3.8) for s in even(long, 4)], "brick", edge="ashlar", rim=0.2, deep=0.5)
    S.parapet(a, b, 12.8, 14.0, 0.4, notch=1.7, kind="brick")
    for k in range(5):
        s = long * k / 4
        S.buttress(at(s, 0)[:2], (at(s, 0, 1)[0] - at(s, 0)[0], at(s, 0, 1)[1] - at(s, 0)[1]), [(1.0, 6), (0.7, 11.8)], 0.8, "brick")
        S.pinnacle(*at(s, 0, 0.2)[:2], 11.8, 15.8, 0.36)
S.wall((67.5, 16), (67.5, 27.4), FOOT, 12.8, kind="brick", gable=16.3)
S.wall((48, 27.4), (48, 16), 10, 12.8, kind="brick", gable=16.3)
pitched(48.2, 16.3, 67.3, 27.1, 12.7, 16.2, "lead")
three = ((1.0, 2.0), (5.0, 2.5), (9.0, 1.9))
for q, hi, top, side, n in (((25, 38, 40, 60), 14.6, None, "wsen", 4), ((37, 53.5, 89.8, 63), 13.6, 15.8, "sn", 14), ((86, 54, 89.8, 63), 13.6, None, "se", 2), ((67, 24.5, 77, 54.5), 13.4, 15.4, "we", 8), ((35, 28, 41, 38), 12.4, None, "we", 3)):
    u0, v0, u1, v1 = q
    c = {"s": ((u0, v0), (u1, v0)), "e": ((u1, v0), (u1, v1)), "n": ((u1, v1), (u0, v1)), "w": ((u0, v1), (u0, v0))}
    for s in side:
        tudor(*c[s], hi, n=None if math.dist(*c[s]) < 12 else n, rows=three, rise=1.1, bands=(4.1, 8.1))
    if top:
        pitched(u0 + 0.4, v0 + 0.4, u1 - 0.4, v1 - 0.4, hi - 0.1, top)
    else:
        S.quad("lead", (u0, v0, hi), (u1, v0, hi), (u1, v1, hi), (u0, v1, hi))


# ---- Wren's palace for William and Mary: red brick and pale stone, four storeys

TOP = 16.6


def round_window(a, b, s, z, r=0.62, wreath=False):
    """A round window in a round stone frame."""
    _, at = along(a, b)
    ring = lambda k, out: [at(s + k * math.cos(t), z + k * math.sin(t), out) for t in np.linspace(0, 2 * math.pi, 21)]
    outer = r + 0.3
    for r0, r1, o0, o1, kind in ((0.0, r, 0.03, 0.03, "glass"), (r, r + 0.08, 0.04, 0.12, "ashlar"), (r + 0.08, outer, 0.12, 0.12, "ashlar"), (outer, outer + 0.02, 0.12, 0.0, "ashlar")):
        p, q = ring(r0, o0), ring(r1, o1)
        for i in range(20):
            S.quad(kind, p[i], q[i], q[i + 1], p[i + 1])
    for k in (0, 1):
        c = [at(s + x, z + y, 0.05) for x, y in (((-r, -0.035), (r, -0.035), (r, 0.035), (-r, 0.035)) if k else ((-0.035, -r), (0.035, -r), (0.035, r), (-0.035, r)))]
        S.quad("paint", *c)
    if wreath:
        # In Fountain Court each one sits on a square stone panel, cut like a lion's skin.
        slab("ashlar", a, b, s - outer - 0.12, s + outer + 0.12, z - outer - 0.12, z + outer + 0.12, 0.025)


def pediment(a, b, s, z, wide, tall, kind="ashlar", out=0.3):
    _, at = along(a, b)
    h = wide / 2
    slab(kind, a, b, s - h, s + h, z, z + 0.2, out)
    face = [(s - h, z + 0.2), (s + h, z + 0.2), (s, z + 0.2 + tall)]
    S.tri(kind, *[at(x, y, out * 0.6) for x, y in face])
    for (x0, y0), (x1, y1) in ((face[2], face[0]), (face[1], face[2])):
        S.quad(kind, at(x0, y0, out), at(x1, y1, out), at(x1, y1 + 0.18, out), at(x0, y0 + 0.18, out))
        S.quad(kind, at(x0, y0 + 0.18, out), at(x1, y1 + 0.18, out), at(x1, y1 + 0.18, 0), at(x0, y0 + 0.18, 0))


def wren(a, b, n, stone=(), special=(), quoins=(False, False), rows="gpra", arcade=False, out=0.0, gap=None, kind="brick red", low=FOOT, pediments=False, high=TOP):
    """One of Wren's fronts with n windows: ground floor, tall windows, round windows and an attic, between stone bands. `stone` numbers the bays that are all stone."""
    long, at = along(a, b)
    spots = even(long, n, 0.35 if any(quoins) else 0.0)
    step = long / n
    windows = []
    for k, s in enumerate(spots):
        open = gap is not None and k == gap
        if "g" in rows and not open:
            if arcade:
                windows.append(dict(at=s, sill=FOOT, wide=step * 0.62, spring=2.35 - FOOT, arch="round", stone="ashlar", lights=1, hood=True))
            else:
                windows.append(dict(at=s, sill=0.1 if k in special else 0.75, wide=1.35, spring=2.6 if k in special else 1.75, arch="flat" if k in special else "low", lights=3, sash=4, stone="paint", bar=0.07))
        if open:
            windows.append(dict(at=s, sill=FOOT, wide=2.2, spring=3.0 - FOOT, arch="flat", stone="ashlar", through=0.5))
        if "p" in rows:
            windows.append(dict(at=s, sill=4.45, wide=1.45, spring=4.25, arch="flat", lights=3, sash=6, stone="paint", bar=0.07))
        if "a" in rows:
            windows.append(dict(at=s, sill=13.35, wide=1.35, spring=1.75, arch="flat", lights=3, sash=3, stone="paint", bar=0.07))
    lowest = "ashlar" if arcade else kind
    if arcade:
        S.wall(a, b, low, 3.7, [w for w in windows if w["sill"] < 3], kind="ashlar", deep=0.7)
        front(a, b, 3.7, high, [w for w in windows if w["sill"] >= 3], kind, edge="ashlar", rim=0.3, deep=0.22)
    else:
        front(a, b, low, high, windows, kind, edge="ashlar", rim=0.3, deep=0.22)
    # The bays of pale stone, laid over the brick between the windows.
    if stone:
        s0, s1 = spots[stone[0]] - step / 2, spots[stone[-1]] + step / 2
        holes = shapely.union_all([shapely.box(w["at"] - w["wide"] / 2 - 0.02, w["sill"] - 0.02, w["at"] + w["wide"] / 2 + 0.02, w["sill"] + w["spring"] + (0.5 if w["arch"] == "low" else 0.02)) for w in windows])
        from gothic import polygons, triangles
        for part in polygons(shapely.box(s0, low, s1, high).difference(holes)):
            for t in triangles(part):
                t = t if shapely.LinearRing(t).is_ccw else t[::-1]
                S.tri("ashlar", *[at(x, z, 0.06) for x, z in t])
    cuts = [(0, long)]
    if gap is not None:
        cuts = [(0, spots[gap] - 1.3), (spots[gap] + 1.3, long)]
    for z, t, o, whole in ((-0.2, 0.75, 0.12, False), (3.55, 0.3, 0.16, True), (4.0, 0.14, 0.1, True), (12.55, 0.4, 0.28, True), (high - 0.3, 0.4, 0.45, True)):
        if z < high and (z > 0 or not arcade):
            for s0, s1 in ([(0, long)] if whole else cuts):
                slab("ashlar", a, b, s0, s1, z, z + t, o)
    if "r" in rows:
        for k, s in enumerate(spots):
            if k in stone or k in special:
                continue
            round_window(a, b, s, 10.85, wreath=arcade)
            if pediments:
                pediment(a, b, s, 9.0, 2.1, 0.55)
    for k in special:
        if k not in stone:
            pediment(a, b, spots[k], 9.05, 2.5, 1.0)
            slab("ashlar", a, b, spots[k] - 0.55, spots[k] + 0.55, 10.5, 11.8, 0.14)
            for d in (-1.45, 1.45):
                slab("ashlar", a, b, spots[k] + d - 0.28, spots[k] + d + 0.28, 0, 3.5, 0.16)
    # Corners of long and short stones.
    for end, there in zip((0, long), quoins):
        if there:
            for i in range(23):
                w = 0.85 if i % 2 else 0.5
                slab("ashlar", a, b, *((0, w) if end == 0 else (long - w, long)), 0.55 + i * 0.7, 0.55 + i * 0.7 + 0.5, 0.05)
    S.parapet(a, b, high + 0.1, high + 1.45, 0.4, pierced=True)
    return spots, at


def column(at, s, low, high, r=0.42, out=0.45):
    c = at(s, 0, out)[:2]
    S.turned([(r * 1.35, low), (r * 1.35, low + 0.25), (r * 1.1, low + 0.45), (r, low + 0.6), (r * 0.86, high - 0.95), (r * 1.0, high - 0.8), (r * 1.45, high - 0.12), (r * 1.45, high)], "ashlar", 14, c)


# South front, over the Privy Garden.
wren((-4.9, -59.3), (14.5, -59.3), 4, quoins=(True, True))
wren((14.5, -59.3), (14.5, -56.4), 1, rows="")
spots, at = wren((14.5, -56.4), (73.9, -56.4), 17, stone=(7, 8, 9), special=(3, 7, 8, 9, 13))
for k in (6.5, 7.5, 8.5, 9.5):
    s = (spots[int(k)] + spots[int(k) + 1]) / 2
    slab("ashlar", (14.5, -56.4), (73.9, -56.4), s - 0.62, s + 0.62, 0, 4.0, 0.95)
    column(at, s, 4.0, 12.4)
slab("ashlar", (14.5, -56.4), (73.9, -56.4), spots[7] - 2.4, spots[9] + 2.4, 12.3, 13.0, 1.0)
for k in (7, 9):
    pediment((14.5, -56.4), (73.9, -56.4), spots[k], 9.0, 2.3, 0.6)
slab("stone", (14.5, -56.4), (73.9, -56.4), spots[8] - 1.1, spots[8] + 1.1, 9.4, 11.8, 0.25)
wren((73.9, -56.4), (73.9, -59.3), 1, rows="")
wren((73.9, -59.3), (93.5, -59.3), 4, quoins=(True, True))
# West end of the King's side, over the old rooms.
wren((-4.9, -50.5), (-4.9, -59.3), 2, quoins=(False, True))
wren((0, -50.5), (-4.9, -50.5), 1, rows="pra")
wren((0, -37.4), (0, -50.5), 3, rows="a")
# East front, over the great avenues, with its pediment on four columns.
spots, at = wren((93.5, -59.3), (93.5, 32), 23, stone=(8, 9, 10, 11, 12, 13, 14), special=(3, 10, 12, 19), quoins=(True, True), gap=11)
EASTERN = ((93.5, -59.3), (93.5, 32))
for k in (9.5, 10.5, 11.5, 12.5):
    s = (spots[int(k)] + spots[int(k) + 1]) / 2
    slab("ashlar", *EASTERN, s - 0.62, s + 0.62, 0, 4.0, 0.95)
    column(at, s, 4.0, 12.4)
for k in (7.5, 8.5, 13.5, 14.5):
    s = (spots[int(k)] + spots[int(k) + 1]) / 2
    slab("ashlar", *EASTERN, s - 0.4, s + 0.4, 4.0, 12.4, 0.2)
slab("ashlar", *EASTERN, spots[10] - 2.6, spots[12] + 2.6, 12.3, 13.1, 1.0)
pediment(*EASTERN, spots[11], 13.0, spots[12] - spots[10] + 5.6, 2.1, out=1.05)
slab("stone", *EASTERN, spots[11] - 1.6, spots[11] + 1.6, 13.4, 14.5, 0.75)
wren((93.5, 32), (77, 32), 4, quoins=(True, False))
wren((77, 32), (77, 24), 2, rows="pra")
# The north side, over the roofs of the chapel.
wren((69.5, 9.5), (12, 9.5), 15, rows="a")
# Fountain Court.
F = (35.1, -35.5, 69.5, -3.3)
row = dict(arcade=True, pediments=True, kind="brick red")
wren((F[0], F[3]), (F[2], F[3]), 11, **row)
wren((F[2], F[3]), (F[2], F[1]), 11, gap=3, **row)
wren((F[2], F[1]), (F[0], F[1]), 11, **row)
wren((F[0], F[1]), (F[0], F[3]), 11, rows="gp", high=9.4, arcade=True, gap=7)
wren((28.2, F[3]), (28.2, F[1]), 11, rows="gp", high=9.4, gap=3)
S.quad("lead", (28.2, F[1], 9.3), (F[0], F[1], 9.3), (F[0], F[3], 9.3), (28.2, F[3], 9.3))
# Roofs: lead flats behind the balustrades and low slopes of slate.
for u0, v0, u1, v1 in ((-4.9, -59.3, 14.5, -37.4), (14.5, -56.4, 73.9, -35.5), (69.5, -59.3, 93.5, 24), (77, 24, 93.5, 32), (12, -3.3, 69.5, 9.5)):
    S.quad("lead", (u0, v0, TOP), (u1, v0, TOP), (u1, v1, TOP), (u0, v1, TOP))
for q, way, hip in (((-3, -58, 13, -38), "v", (6, 0)), ((13, -55, 75, -44.5), "u", (0, 0)), ((22, -43.5, 70, -36.5), "u", (3, 0)), ((82, -58, 92.5, 23), "v", (5, 5)), ((70.5, -36, 80, 8), "v", (0, 0)), ((78, 24.5, 92.5, 31), "u", (4, 4)), ((13, -2.2, 72, 8.4), "u", (3, 0))):
    pitched(*q, TOP, 18.7, "slate", hip, way)
S.quad("ashlar", (69, AXIS - 1.4, 3.0), (69, AXIS + 1.4, 3.0), (93.6, AXIS + 1.4, 3.0), (93.6, AXIS - 1.4, 3.0))
for v0, v1 in ((AXIS - 1.4, AXIS - 1.45), (AXIS + 1.45, AXIS + 1.4)):
    S.block("ashlar", 69.6, min(v0, v1), 93.3, max(v0, v1), FOOT, 3.0)

# The east range of Clock Court, half Tudor and half Kent's, with George II's gateway.
kent = ((1.1, 1.6), (4.9, 2.6), (9.6, 2.2))
tudor((0.75, 9.5), (0.75, -8.3), 13.4, n=4, rows=kent, bands=(4.0, 8.6))
tudor((0.75, -18.9), (0.75, -37.4), 13.4, n=5, rows=kent, bands=(4.0, 8.6))
tudor((0.75, -8.3), (-3, -8.3), 13.4, n=1, rows=kent[1:], bands=(4.0, 8.6))
tudor((-3, -8.3), (-3, -18.9), 13.4, n=1, rows=(), bands=(4.0, 8.6), gap=(-8.3 - AXIS, 3.0, 4.3, 3.76), extra=(light(-8.3 - AXIS, 5.6, 2.6, 2.4, 3), light(-8.3 - AXIS, 9.6, 2.6, 2.2, 3), light(1.6, 5.6, 1.2, 2.2), light(1.6, 9.6, 1.2, 2.0)))
tudor((-3, -18.9), (0.75, -18.9), 13.4, n=1, rows=kent[1:], bands=(4.0, 8.6))
for v in (-8.3, -18.9):
    octagon(-3, v, 0.9, FOOT, 15.2, "brick")
S.quad("lead", (-3, -18.9, 13.4), (0.8, -18.9, 13.4), (0.8, -8.3, 13.4), (-3, -8.3, 13.4))
S.quad("lead", (0.75, -37.4, 13.4), (13.9, -37.4, 13.4), (13.9, 14.5, 13.4), (0.75, 14.5, 13.4))
pitched(1.5, -37, 13.2, 14, 13.4, 15.8, "slate")
tudor((13.9, -33), (13.9, -3.6), 13.4, n=6, rows=kent, bands=(4.0, 8.6), gap=(AXIS + 33, 3.0, 4.3, 0.5))
for q, hi in (((13.9, -11.9, 24, -3.3), 15.4), ((13.9, -33, 24, -17.5), 13.6)):
    box(*q, hi, sides="sen", rows=kent, n=2, bands=(4.0, 8.6), rise=0.9)
S.block("brick", 14.5, -44, 28, -33, FOOT, 16.4)
for z0, u0, u1 in ((4.28, -3, 14),):
    S.quad("ashlar", (u0, AXIS - 1.5, z0), (u0, AXIS + 1.5, z0), (u1, AXIS + 1.5, z0), (u1, AXIS - 1.5, z0))
for v in (AXIS - 1.55, AXIS + 1.5):
    S.block("brick", 0.8, v, 13.6, v + 0.05, FOOT, 4.3)
    S.block("ashlar", 28.7, v + (0.35 if v < AXIS else -0.35), 34.4, v + (0.4 if v < AXIS else -0.3), FOOT, 3.4)
S.quad("ashlar", (28.2, AXIS - 1.2, 3.0), (28.2, AXIS + 1.2, 3.0), (35.1, AXIS + 1.2, 3.0), (35.1, AXIS - 1.2, 3.0))

# Wren's colonnade on the south side of Clock Court, in front of Wolsey's rooms.
a, b = (0.75, -25.7), (-25.7, -25.7)
long, at = along(a, b)
S.wall((0.75, -29.6), (-25.7, -29.6), FOOT, 6.2, [dict(at=s, sill=0.8, wide=1.5, spring=2.9, arch="flat", lights=3, sash=4, stone="paint", bar=0.08) for s in even(long, 7)], kind="brick", deep=0.3)
for k in range(8):
    for d in (-0.42, 0.42):
        c = at(0.8 + (long - 1.6) * k / 7 + d, 0, -0.5)[:2]
        S.turned([(0.4, FOOT), (0.4, 0.2), (0.32, 0.35), (0.27, 4.3), (0.42, 4.5), (0.42, 4.7)], "ashlar", 12, c)
S.block("ashlar", -25.7, -33, 0.75, -25.7, 4.7, 5.7, bottom=True)
S.parapet(a, b, 5.7, 6.9, 0.35, pierced=True)
for k in range(8):
    S.turned([(0.3, 6.9), (0.18, 7.1), (0.42, 7.5), (0.3, 7.8), (0.05, 8.0), (0, 8.0)], "ashlar", 10, at(0.8 + (long - 1.6) * k / 7, 0, -0.1)[:2])
box(-29, -42.4, 0.75, -33, 8.0, sides="snw", n=7)
pitched(-28.6, -42, 0.7, -33.4, 7.9, 9.9)
box(-15.5, -50.5, 0, -42, 13.4, sides="swe", n=4, rows=((1.1, 1.6), (4.9, 2.2), (9.4, 1.9)))
pitched(-15, -50, 0, -42.5, 13.3, 14.6)

# ---- Chimneys, each where the scan has it: middle, size along u and v, top.
WREN = [(69.8, 25.5, 1.5, 1, 19.7), (90, 22.8, 3, 1.5, 21.2), (69, 15.8, 3, 2.5, 21), (89, 15.2, 3, 2.5, 21), (71.8, 12, 1.5, 2, 21), (39.5, 10, 3, 2, 21.1), (48, 10, 4, 2, 21), (66.5, 9.2, 2, 2.5, 21), (64.2, 9.5, 2.5, 1, 21), (43.5, 9, 5, 1, 21), (60.2, 9, 2.5, 1, 21.1), (57.5, 8.5, 2, 1, 20.9), (71, 8, 1, 2, 21), (18.5, 7.8, 1, 1.5, 19.6), (34.5, 5.8, 2, 1.5, 21), (78, 4.8, 2, 2.5, 21.1), (53.2, 4.5, 1.5, 2, 21), (83.5, 4.5, 3, 2, 21.1), (91, 4.2, 2, 2.5, 21.1), (87, 4.2, 4, 1.5, 21.2), (12, 3, 4, 3, 21.2), (70.5, 0.8, 2, 2.5, 21.1), (17, -2, 3, 2, 21.2), (24.5, -2, 2, 2, 21.2), (21, -2, 3, 1, 20.3), (28.5, -2.5, 2, 2, 20.9), (79.5, -8.8, 2, 3.5, 21.1), (87.5, -8, 4, 2, 21), (90.5, -8.5, 2, 1, 21.1), (86.5, -19.5, 3, 2, 21.1), (90, -20, 2, 2, 21), (86.5, -28.5, 3, 2, 21), (84.2, -33, 1.5, 2, 21.1), (84.2, -38, 2.5, 4, 21.2), (9, -38.8, 2, 1.5, 21.2), (76, -39, 1, 2, 19.5), (70.2, -41, 1.5, 3, 21.2), (37, -44.8, 4, 1.5, 21), (65.5, -45.2, 3, 2.5, 21), (62.5, -45.2, 3, 1.5, 21), (27.5, -47, 1, 2, 21), (38, -47.8, 2, 2.5, 21), (61, -48, 1, 2, 21), (69.2, -50, 1.5, 2, 21.2), (72, -51.5, 4, 2, 21.1), (88.5, -54.8, 4, 2.5, 21.1), (2.8, -38, 2.5, 2, 21.3), (0.5, -47.5, 1, 2, 21.3), (1, -55, 2, 1, 21), (5, -17, 2, 1, 20.5)]
TUDOR = [(-27.2, 60.5, 3.5, 1, 14), (-47, 58.5, 1, 2, 11.4), (49, 58, 2, 3, 17.9), (61, 58, 2, 2, 18.3), (-41, 57.2, 1, 2.5, 12.5), (13.5, 57, 1, 2, 12.5), (-73, 56.2, 1, 2.5, 11.4), (-87.8, 55, 1.5, 3, 10.3), (33.8, 55.5, 1.5, 2, 18.4), (-37, 54.5, 2, 2, 12.2), (22.2, 54.8, 3.5, 1.5, 11.6), (-11.8, 54, 2.5, 2, 12.4), (44.8, 53.5, 2.5, 3, 18.4), (67.5, 52.8, 1, 2.5, 17.1), (-64.5, 52.5, 1, 2, 9.4), (70, 52.5, 2, 1, 18.8), (-118.8, 52, 1.5, 1, 14.7), (-117, 51.5, 2, 2, 15.7), (3, 51.5, 1, 2, 13.2), (-66.8, 51, 2.5, 2, 12.8), (-0.5, 50.5, 2, 3, 11.9), (28, 50, 2, 2, 18.1), (35, 49, 2, 2, 18.6), (-66, 47.5, 3, 1, 10.8), (-42.2, 46.5, 2.5, 3, 12.2), (-4, 45.2, 1, 1.5, 13.1), (-117.2, 44.5, 2.5, 2, 14.8), (-90, 44.5, 2, 1, 12.3), (72, 41.8, 2, 1.5, 18.9), (-113.5, 38.5, 2, 3, 14.1), (-1, 39.2, 2, 1.5, 12.6), (30.8, 39, 1.5, 2, 18.3), (71, 36.5, 2, 1, 18.2), (-90.5, 34.8, 3, 2.5, 14.3), (-37, 31, 2, 3, 15.6), (-73.2, 31, 2.5, 2, 15.7), (-50.5, 30.8, 3, 2.5, 15.4), (36.5, 29.8, 2, 2.5, 15.4), (69, 24.2, 1, 1.5, 18.2), (-88.5, 20, 3, 2, 15.7), (9, 15.5, 2, 1, 18.6), (35.5, 12.5, 2, 2, 16.9), (43, 11, 2, 1, 16.1), (7.8, 10.5, 2.5, 1, 18.6), (13, 8.2, 2, 2.5, 18.3), (-87.5, 4, 3, 2, 17.2), (-87.5, -4, 3, 2, 17.3), (10.5, -2.8, 2, 2.5, 18.7), (17.2, -6.8, 1.5, 2.5, 18.4), (12, -10, 3, 2, 18.8), (11.8, -17, 1.5, 2, 16.9), (-88.5, -19.2, 3, 2.5, 16), (17.8, -25, 3.5, 2, 19.2), (-27, -28, 1, 2, 13), (16, -29.5, 2, 4, 19.2), (-74, -30.8, 3, 2.5, 15.9), (-51.5, -31.2, 2, 3.5, 16), (-34.2, -31, 2.5, 3, 15.7), (28.2, -33, 2.5, 2, 18.4), (-65.5, -34.5, 1, 2, 12.1), (-94, -34.8, 2, 1.5, 10.4), (-101.8, -38.5, 2.5, 2, 14.6), (-115.2, -43, 2.5, 2, 13.7), (-8, -47, 2, 3, 18.5), (-101, -52.8, 2, 1.5, 10.7), (-93, -59.8, 2, 1.5, 12.1)]
for u, v, a, b, top in WREN:
    low = 9 if u < 14 else 15
    S.block("brick red", u - a / 2, v - b / 2, u + a / 2, v + b / 2, low, top - 0.45)
    S.block("ashlar", u - a / 2 - 0.12, v - b / 2 - 0.12, u + a / 2 + 0.12, v + b / 2 + 0.12, top - 0.45, top - 0.15, bottom=True)
    S.block("brick red", u - a / 2 + 0.1, v - b / 2 + 0.1, u + a / 2 - 0.1, v + b / 2 - 0.1, top - 0.15, top)
for u, v, a, b, top in TUDOR:
    # A square brick foot, and twisted shafts with wide star-shaped heads.
    tall = min(4.2, max(1.8, top - 9.5))
    S.block("brick", u - a / 2, v - b / 2, u + a / 2, v + b / 2, 5, top - tall)
    m, n = max(1, round(a / 1.05)), max(1, round(b / 1.05))
    for i in range(m):
        for j in range(n):
            c = (u + (i - (m - 1) / 2) * a / m, v + (j - (n - 1) / 2) * b / n)
            r = min(0.46, 0.44 * min(a / m, b / n))
            ring = lambda k, turn: [(c[0] + r * k * math.cos(turn + math.pi * q / 3), c[1] + r * k * math.sin(turn + math.pi * q / 3)) for q in range(6)]
            z0, z1 = top - tall, top - 0.75
            steps = 4
            for q in range(steps):
                p0, p1 = ring(0.86, q * 0.45), ring(0.86, (q + 1) * 0.45)
                h0, h1 = z0 + (z1 - z0) * q / steps, z0 + (z1 - z0) * (q + 1) / steps
                for e in range(6):
                    f = (e + 1) % 6
                    S.quad("brick chimney", (*p0[e], h0), (*p0[f], h0), (*p1[f], h1), (*p1[e], h1))
            S.prism("brick chimney", ring(1.05, 0), top - 0.75, top - 0.5, bottom=True)
            S.prism("brick chimney", ring(1.25, 0.5), top - 0.5, top - 0.2, bottom=True)
            S.prism("brick chimney", ring(1.05, 0), top - 0.2, top)

# The wall along the moat, and the bridge with the King's beasts.
for v0, v1 in ((33.5, 5.4), (-5.2, -31)):
    S.block("brick", -109.8, v0, -109.4, v1, FOOT, 0.72)
    S.block("ashlar", -109.88, v0, -109.32, v1, 0.72, 0.86, bottom=True)
for v in (4.0, -3.8):
    out = 1 if v > 0 else -1
    S.block("stone", -110, v - 0.22, WEST - 1, v + 0.22, FOOT, 0.75)
    for k in range(5):
        u = -109.2 + k * 3.4
        S.block("stone", u - 0.36, v - 0.36, u + 0.36, v + 0.36, FOOT, 1.55)
        S.block("ashlar", u - 0.45, v - 0.45, u + 0.45, v + 0.45, 1.55, 1.7, bottom=True)
        # A beast that sits upright and holds a shield.
        S.turned([(0.34, 1.7), (0.36, 2.0), (0.25, 2.5), (0.2, 2.85), (0.0, 2.95)], "ashlar", 9, (u, v))
        S.turned([(0.0, 2.8), (0.17, 2.92), (0.19, 3.1), (0.1, 3.3), (0, 3.34)], "ashlar", 8, (u, v + out * 0.05))
        S.block("ashlar", u - 0.3, v - out * 0.34 - 0.05, u + 0.3, v - out * 0.34 + 0.05, 1.75, 2.6)
print(S.write(sys.argv[1], -8.5, COLORS), "triangles")
