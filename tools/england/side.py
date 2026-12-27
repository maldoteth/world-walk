"""A wall that things are put on by how far along it they are, how far they stand out and how high: bands, cornices, wreaths, clocks and the brick rings over arches. `sides(S)` gives the class for one model."""
import math
import numpy as np


def sides(S):
    class Side:
        """A wall seen from outside, drawn by how far along it something is, how far out and how high."""
        def __init__(self, a, b):
            self.a, self.b, self.long = np.array(a, float), np.array(b, float), math.dist(a, b)
            self.d = (self.b - self.a) / self.long
            self.n = np.array([self.d[1], -self.d[0]])

        def __call__(self, x, out, z):
            return (*(self.a + self.d * x + self.n * out), z)

        def slab(self, kind, x0, x1, z0, z1, out, back=-0.02):
            S.prism(kind, [self(x0, back, 0)[:2], self(x1, back, 0)[:2], self(x1, out, 0)[:2], self(x0, out, 0)[:2]], z0, z1, bottom=True)

        def wedge(self, kind, ring, out, back=0.0):
            f, r = [self(x, out, z) for x, z in ring], [self(x, back, z) for x, z in ring]
            for i in range(1, len(f) - 1):
                S.tri(kind, f[0], f[i], f[i + 1])
            for i in range(len(f)):
                j = (i + 1) % len(f)
                S.quad(kind, f[i], r[i], r[j], f[j])

        def hood(self, kind, x, z, r0, r1, out, m=14):
            """A ring of brick over a round arch."""
            for k in range(m):
                p, q = (math.pi * (k + i) / m for i in (0, 1))
                at = lambda r, a: (x + r * math.cos(a), z + r * math.sin(a))
                self.wedge(kind, [at(r0, p), at(r1, p), at(r1, q), at(r0, q)], out)

        def disk(self, kind, x, z, r, out, inner=0.0, m=32):
            for k in range(m):
                p, q = (2 * math.pi * (k + i) / m for i in (0, 1))
                at = lambda r, a: self(x + r * math.cos(a), out, z + r * math.sin(a))
                S.quad(kind, at(r, p), at(r, q), at(inner, q), at(inner, p)) if inner else S.tri(kind, at(r, p), at(r, q), at(0, 0))

        def corbels(self, x0, x1, z, out=0.16, step=0.62):
            """The row of little arches under a cornice, as blocks with gaps between them."""
            n = max(1, round((x1 - x0) / step))
            for k in range(n + 1):
                x = x0 + (x1 - x0) * k / n
                self.slab("brick trim", x - 0.13, x + 0.13, z - 0.55, z, out)
            self.slab("brick trim", x0 - 0.13, x1 + 0.13, z, z + 0.2, out + 0.03)

        def cornice(self, z, out=0.3, ends=1):
            self.slab("brick trim", -0.12 * ends, self.long + 0.12 * ends, z - 0.35, z - 0.15, out * 0.5)
            self.slab("stone", -out * ends, self.long + out * ends, z - 0.15, z + 0.08, out)

    return Side
