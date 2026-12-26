"""The East Beach Café in Littlehampton, of 2007: a long low shell of rusted steel ribbons on the beach, open toward the sea.
Its outline, crest and edges are measured every few meters in the national laser scan. How far each ribbon stands out follows a pattern of its own.

u runs east along the beach, v runs north, both from the middle of the café. Heights are above the terrace in front.
"""
import math, sys
import numpy as np
from shapely import LinearRing, Polygon
from gothic import triangles
from pier import Pier

S = Pier(-3, 0)
COLORS = {"metal": "#80492f", "metal-dark": "#6a3b28", "glass": "#46555c", "paint": "#d6d0c4", "stone": "#a89f8e", "wood": "#8a6f52"}
# Along the beach: crest, back edge (north), its height, front edge (south) and its height, all from the scan.
AT = [-20.3, -18, -15, -10, -7, -4, 0, 3, 6, 8, 10, 13, 15, 17, 18.6, 20.4]
CREST = [2.7, 3.0, 3.2, 3.7, 3.7, 3.5, 3.8, 4.4, 4.8, 4.5, 4.3, 4.3, 3.9, 3.8, 3.0, 1.2]
BACK = [2.6, 3.5, 4.3, 4.7, 4.6, 4.5, 4.3, 4.4, 4.7, 4.7, 4.6, 3.6, 3.4, 3.0, 2.2, 1.2]
LOW = [1.9, 2.3, 2.5, 2.6, 2.7, 2.5, 2.1, 2.5, 3.0, 2.9, 2.8, 2.5, 2.3, 2.1, 1.6, 0.6]
SOUTH = [-2.3, -3.4, -3.5, -3.5, -3.6, -3.7, -3.6, -3.5, -3.7, -3.6, -3.6, -3.7, -3.4, -3.0, -2.2, -0.8]
EDGE = [2.6, 2.9, 3.0, 3.0, 3.0, 3.0, 3.0, 3.1, 3.1, 3.2, 3.3, 3.6, 3.4, 3.0, 2.2, 0.8]
rough = np.random.default_rng(7)
edges = np.arange(-20.3, 20.5, 0.6)
for k, (a, b) in enumerate(zip(edges, edges[1:])):
    m = (a + b) / 2
    top, back, low, south, edge = (float(np.interp(m, AT, x)) for x in (CREST, BACK, LOW, SOUTH, EDGE))
    # Neighboring ribbons slide past each other, which gives the shell its layers.
    out, up = 0.22 * math.sin(k * 1.9) + rough.uniform(-0.16, 0.16), 0.13 * math.sin(k * 2.3 + 1) + rough.uniform(-0.09, 0.09)
    back, low, top, south, edge = back + out, low + up, top + up, south - 0.5 * out, edge + up
    under = min(2.5, edge - 0.35)
    open_ = -18.5 < m < 16.5
    shape = [(back - 0.15, -2.2), (back, low * 0.45), (back - 0.12, low), (back * 0.62, low + (top - low) * 0.72), (0.2, top), (south * 0.55, top - (top - edge) * 0.45), (south, edge)]
    shape += [(south, under), (-2.4, under), (-2.4, -2.2)] if open_ else [(south, -2.2)]
    kind = "metal" if k % 3 else "metal-dark"
    p = Polygon(shape)
    for t in triangles(p):
        t = t if LinearRing(t).is_ccw else t[::-1]
        S.tri(kind, *[(b, *q) for q in t])
        S.tri(kind, *[(a, *q) for q in t[::-1]])
    ring = shape if LinearRing(shape).is_ccw else shape[::-1]
    for q, r in zip(ring, ring[1:] + ring[:1]):
        S.quad(kind, (a, *q), (a, *r), (b, *r), (b, *q))
# Glass doors all along the front, and light behind them after dark.
S.quad("glass", (-18.8, -2.44, 0), (16.8, -2.44, 0), (16.8, -2.44, 2.5), (-18.8, -2.44, 2.5))
for k in range(28):
    u = -18.8 + 35.6 * k / 27
    S.beam("paint", (u, -2.5, 0), (u, -2.5, 2.5), 0.05)
for z in (0.05, 2.05, 2.45):
    S.beam("paint", (-18.8, -2.5, z), (16.8, -2.5, z), 0.05)
# The terrace, with tables and benches.
S.block("stone", -22, -11, 21, 2, -1.2, 0.04)
for k in range(9):
    u, v = -17 + k * 3.9, -6.2 - (k % 2) * 1.9
    S.block("wood", u - 0.9, v - 0.38, u + 0.9, v + 0.38, 0.70, 0.76, bottom=True)
    for s in (-1, 1):
        S.block("wood", u - 0.9, v + s * 0.72 - 0.14, u + 0.9, v + s * 0.72 + 0.14, 0.42, 0.47, bottom=True)
        S.beam("wood", (u + s * 0.6, v - 0.7, 0.04), (u + s * 0.6, v + 0.2, 0.7), 0.04)
        S.beam("wood", (u + s * 0.6, v + 0.7, 0.04), (u + s * 0.6, v - 0.2, 0.7), 0.04)
print(S.write(sys.argv[1], 0, COLORS), "triangles")
