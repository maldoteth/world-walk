"""Eastbourne Pier: the deck on its iron legs, the kiosks, the tea room, and the hall with its Camera Obscura dome.
Plan and heights are measured in the national laser scan. Colors and windows are typical.

u runs across the pier, v runs along it toward the town.
"""
import math, sys
import numpy as np
import shapely
from pier import Pier

SEA, TURN, DECK, SHORE = -1.6, 53.13, 8.0, 9.4
S = Pier(DECK, SEA)
COLORS = {"paint": "#f3f1ea", "paint-blue": "#4f86b4", "paint-green": "#4f86b4", "paint-red": "#b8352f", "metal-legs": "#4e5a60", "lead": "#aebcc4", "lead-dark": "#7f95a3", "wood-deck": "#a08c72", "glass": "#3c4c55", "lamp": "#ffe6b0", "gold": "#cfa23c"}
outline = [(-10.9, 104), (-13.8, 15.9), (-15, 15), (-15, 12.5), (-24.7, 4.6), (-25.8, -43.1), (-11.9, -58.3), (-2.2, -57.9), (12.6, -44.3), (14.5, 4), (6.9, 10.8), (7.2, 15.4), (4.8, 16.1), (8.3, 104), (5.1, 105.7), (5.9, 136.3), (16.2, 155.9), (16.6, 181.2), (8.7, 200.9), (8.6, 205), (-4, 205), (-3.7, 201.6), (-13.7, 181.6), (-14.3, 157.4), (-5.9, 136.2), (-6.4, 105.7)]

# The deck rises toward the town between the first kiosks.
whole = shapely.Polygon(outline).buffer(0)
for low, high, z in ((-90, 80, DECK), (104, 210, SHORE)):
    S.prism("wood-deck", list(whole.intersection(shapely.box(-40, low, 40, high)).exterior.coords)[:-1], z - 0.35, z, bottom=True)
for s in (1, -1):
    f = [(-11.7, 80, DECK), (7.2, 80, DECK), (8.3, 104, SHORE), (-10.9, 104, SHORE)]
    S.quad("wood-deck", *[(u, v, z - 0.35 * (s < 0)) for u, v, z in (f if s > 0 else f[::-1])])
for u0, u1 in ((-11.7, -10.9), (7.2, 8.3)):
    S.beam("paint-green", (u0, 80, DECK - 0.5), (u1, 104, SHORE - 0.5), 0.42)
S.edge(outline[1:13])
S.legs(outline, np.arange(-54, 200, 8.6))
S.lamps([(-11.8, 79), *outline[1:12], (4.8, 16.1), (7.2, 79)])
S.lamps([(5.1, 105.7), *outline[15:19], (8.6, 205)], deck=SHORE)
S.lamps([(-3.7, 201.6), *outline[22:25], (-6.4, 105.7)], deck=SHORE)
for u, v0, v1 in ((-3.5, 17, 34), (-3.5, 47, 54.5)):
    S.shelter(u, v0, v1, 2.5)

# Six little roofs over two rows of kiosks, and a round kiosk where the pier narrows.
for u0, u1 in ((-12.6, -6), (2.2, 8.8)):
    for v0, v1, z in ((79.5, 88, 8.0), (88, 96.5, 8.5), (96.5, 105, 9.0)):
        S.room([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z - 0.6, z + 3.2, bays=2.1)
        S.cone("lead-dark", [(u0 - 0.4, v0), (u1 + 0.4, v0), (u1 + 0.4, v1), (u0 - 0.4, v1)], z + 3.2, ((u0 + u1) / 2, (v0 + v1) / 2, z + 5.6))
        S.cupola(((u0 + u1) / 2, (v0 + v1) / 2), 0.5, z + 5.1, 1.9, "paint")
ring = lambda at, r, n=8, stretch=1.0: [(at[0] + r * math.cos(2 * math.pi * (k + 0.5) / n), at[1] + stretch * r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
for at, r, z, eaves, top in (((-1.5, 108.5), 4.2, SHORE, 11.9, 13.0), ((-3.5, 40.5), 6.3, DECK, 10.5, 11.6)):
    S.room(ring(at, r), z, eaves, bays=2.0)
    S.cone("lead-dark", ring(at, r + 0.5), eaves, (*at, top))
    S.cupola(at, 0.8, top - 0.4, 1.9, "paint")
# The tea room.
room = [(-6, 55), (0.5, 55), (4, 60), (4, 73), (0.5, 78), (-6, 78), (-9.5, 73), (-9.5, 60)]
S.room(room, DECK, 10.6, bays=2.2)
S.hip("lead-dark", room, 10.65, (-2.7, 61), (-2.7, 72), 11.7)
for v in (61, 72):
    S.cupola((-2.7, v), 0.7, 11.3, 1.7, "paint")

# The hall at the end: a tall ground floor behind a round foyer, and a curved upper floor under a long roof.
foyer = [(-12, 5), (4, 5), (4, 9), (1, 12.5), (-9, 12.5), (-12, 9)]
S.room(foyer, DECK, 11.0, bays=2.0)
S.hip("lead-dark", foyer, 11.05, (-7.5, 5), (-0.5, 5), 13.4)
S.hall(-19, -27, 8, 5, 14.0, bays=3.4)
S.edge([(-19.2, 5.2), (8.2, 5.2)], kind="paint-blue")
for a, b in (((-19.3, 5.3), (8.3, 5.3)), ((8.3, 5.3), (8.3, -27)), ((-19.3, -27), (-19.3, 5.3))):
    S.beam("paint-blue", (*a, 14.1), (*b, 14.1), 0.22)
front = [(-6 + 11 * math.cos(a), -15 + 11 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
upper = front + [(-17, -27), (5, -27)]
S.room(upper, 14.0, 17.5, bays=2.6)
S.hip("lead", upper, 17.6, (-6, -13), (-6, -27), 20.2)
back = [(-20, -43), (-9.5, -43), (-9.5, -45.5), (-3, -45.5), (-3, -43), (7, -43), (7, -27), (-20, -27)]
S.room(back, DECK, 12.7, bays=3.0)
S.room(back, 12.7, 17.2, bays=3.0, trim="paint-blue")
S.ridge((-6, -27), (-6, -45.4), 5, 17.4, 20.1)
S.tri("paint", (-11, -45.4, 17.4), (-1, -45.4, 17.4), (-6, -45.4, 20.1))
for at in ((-14, -33.5), (2, -34)):
    S.turned([(2.7, 17.2), (2.7, 19.0), (3.0, 19.1), (2.6, 20.0), (1.6, 20.9), (0.4, 21.4)], "lead-dark", 16, at)
    S.cupola(at, 0.4, 21.2, 1.6, "paint")
for at in ((-19, 5), (8, 5), (-20, -43), (7, -43)):
    S.cupola(at, 0.9, 14 if at[1] > 0 else 17.2, 3.4, "lead-dark")
# The Camera Obscura.
top = (-6.3, -17.5)
S.room(ring(top, 5, 16), 18.4, 21.7, bays=1.6, sill=0.9, head=0.4)
S.turned([(5.3, 21.6), (5.3, 21.9), (4.8, 23.1), (3.7, 24.8), (2.2, 26.1), (1.2, 26.6)], "lead-dark", 24, top)
S.turned([(1.2, 26.5), (1.2, 27.3), (1.4, 27.35), (0.7, 27.9), (0.05, 28.2), (0, 29.6)], "gold", 12, top)
for v in (-50, 3):
    for u in (-22, 11):
        S.flag(u, v if v > 0 or abs(u) < 12 else v + 6, DECK, DECK + 8.5, "paint-blue")
print(S.write(sys.argv[1], TURN, COLORS), "triangles")
