"""What the white seaside buildings of the 1930s have in common: round corners, long glass fronts with slim bars, and the rails of a ship's deck."""
import math
from pier import Pier


def arc(at, r, a, b, n):
    """Points along a circle around a spot, from a to b degrees."""
    return [(at[0] + r * math.cos(math.radians(a + (b - a) * k / n)), at[1] + r * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]


class Deco(Pier):
    def panes(self, a, b, low, high, bays, bars=1, out=0.05):
        """A glass front from a to b with slim upright bars, and level ones between them."""
        long = math.dist(a, b)
        d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long)
        o = (d[1] * out, -d[0] * out)
        at = lambda s, z, k=1: (a[0] + d[0] * s + o[0] * k, a[1] + d[1] * s + o[1] * k, z)
        self.quad("glass", at(0, low), at(long, low), at(long, high), at(0, high))
        n = max(1, round(long / bays))
        for k in range(n + 1):
            self.beam("metal", at(long * k / n, low, 2), at(long * k / n, high, 2), 0.05)
        for k in range(bars + 1):
            z = low + (high - low) * (k + 1) / (bars + 1)
            self.beam("metal", at(0, z, 2), at(long, z, 2), 0.045)

    def rail(self, line, z, posts=2.0, kind="metal"):
        """The thin steel rails of a ship's deck."""
        for a, b in zip(line, line[1:]):
            n = max(1, round(math.dist(a, b) / posts))
            for h in (0.35, 0.65, 1.0):
                self.beam(kind, (*a, z + h), (*b, z + h), 0.03 if h < 1 else 0.045)
            for k in range(n):
                p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                self.beam(kind, (*p, z), (*p, z + 1.0), 0.03)
