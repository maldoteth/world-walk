"""Brighton i360: a steel tube 162 meters tall and 3.9 meters wide, with a round glass pod of 18 meters that rides up it. The pod is drawn part of the way up.

Heights are above the beach deck.
"""
import math, sys
from gothic import Stone

S = Stone()
# The tower: 17 steel cans, with a joint between each and the next.
S.turned([(1.95, 0), (1.95, 161), (1.7, 161.6), (0, 162)], "metal", 28)
for k in range(1, 17):
    S.turned([(1.95, 9.5 * k - 0.12), (2.03, 9.5 * k - 0.08), (2.03, 9.5 * k + 0.08), (1.95, 9.5 * k + 0.12)], "metal", 28)
# The pod, a flattened ball of curved glass between a silver base and top.
low = 42.0
S.turned([(2.2, low), (4.4, low + 0.35), (6.7, low + 1.3)], "metal")
S.turned([(6.7, low + 1.3), (8.1, low + 2.5), (8.9, low + 4.0), (9.0, low + 5.0), (8.6, low + 6.3), (7.4, low + 7.6)], "glass")
S.turned([(7.4, low + 7.6), (5.4, low + 8.7), (2.9, low + 9.4), (2.2, low + 9.9)], "metal")
for k in range(24):
    a = 2 * math.pi * k / 24
    c, s = math.cos(a), math.sin(a)
    path = [(6.72, 1.3), (8.13, 2.5), (8.94, 4.0), (9.04, 5.0), (8.64, 6.3), (7.43, 7.6)]
    for (r0, z0), (r1, z1) in zip(path, path[1:]):
        f = [(r0 * c + s * 0.06, r0 * s - c * 0.06, low + z0), (r0 * c - s * 0.06, r0 * s + c * 0.06, low + z0), (r1 * c - s * 0.06, r1 * s + c * 0.06, low + z1), (r1 * c + s * 0.06, r1 * s - c * 0.06, low + z1)]
        S.quad("metal", *f)
# The round deck at its foot.
S.turned([(10.2, 0), (10.2, 0.5), (0, 0.5)], "concrete")
print(S.write(sys.argv[1], 0, {"metal": "#c3c9cc", "glass": "#4a6470", "concrete": "#b9b4a8"}), "triangles")
