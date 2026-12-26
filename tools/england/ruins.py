"""Broken walls and turrets of a ruin, with the heights that a laser scan gives them."""
import math
import numpy as np
from gothic import opening


class Ruins:
    def __init__(self, stone, seed, ground, foot):
        """`stone` collects the shapes, `seed` keeps the breaks the same each time, `ground` is taken off every height, and walls start at `foot`."""
        self.S, self.rough, self.ground, self.foot = stone, np.random.default_rng(seed), ground, foot

    def wall(self, a, b, tops, thick=1.1, windows=(), kind="stone", worn=0.5, step=0.9):
        """A broken wall from a to b, with see-through windows. `tops` are the heights read from the scan along it, evenly spaced.

        A window is (meters along to its middle, sill, width, height, lights, rows, shape). `step` is how long the pieces are that the top breaks off in: small for a gable."""
        a, b = np.array(a, float), np.array(b, float)
        long = float(np.hypot(*(b - a)))
        d = (b - a) / long
        n = np.array([d[1], -d[0]]) * thick / 2
        count = max(2, int(long / step))
        at = np.linspace(0, long, count + 1)
        high = np.interp(at, np.linspace(0, long, len(tops)), np.array(tops, float) - self.ground)
        high = np.maximum(high + (self.rough.random(count + 1) - 0.65) * worn * 2, 0.4)
        # The stones break off in steps.
        crown = []
        for i in range(count):
            z = (high[i] + high[i + 1]) / 2
            crown += [(at[i], z), (at[i + 1], z)]
        fits = lambda x, sill, wide, tall: np.interp([x - wide / 2, x, x + wide / 2], at, high).min() > sill + tall + 0.7 and x - wide / 2 > 0.4 and x + wide / 2 < long - 0.4
        holes = [dict(at=x, sill=sill, wide=wide, spring=tall * (0.99 if shape == "flat" else 0.72), arch=shape, stone=kind, hood=shape != "flat", lights=lights, rows=rows) for x, sill, wide, tall, lights, rows, shape in windows if fits(x, sill, wide, tall)]
        self.S.wall(a + n, b + n, self.foot, 0, [{**w, "through": thick} for w in holes], kind=kind, gable=[(x, z) for x, z in crown[::-1]])
        self.S.wall(b - n, a - n, self.foot, 0, [{**w, "at": long - w["at"], "through": 0.02, "hood": False} for w in holes], kind=kind, gable=[(long - x, z) for x, z in crown])
        for (x0, z0), (x1, z1) in zip(crown, crown[1:]):
            p, q = a + d * x0, a + d * x1
            if x1 - x0 > 0.01:
                self.S.quad(kind, (*(p + n), z0), (*(q + n), z1), (*(q - n), z1), (*(p - n), z0))
            elif z0 > z1:
                self.S.quad(kind, (*(p + n), z1), (*(p - n), z1), (*(p - n), z0), (*(p + n), z0))
            else:
                self.S.quad(kind, (*(p - n), z0), (*(p + n), z0), (*(p + n), z1), (*(p - n), z1))
        for p, z, s in ((a, crown[0][1], 1), (b, crown[-1][1], -1)):
            self.S.quad(kind, (*(p - n * s), self.foot), (*(p + n * s), self.foot), (*(p + n * s), z), (*(p - n * s), z))
        # Stone uprights and crossbars, with nothing behind them.
        for w in holes:
            x0, x1, z0, z1 = w["at"] - w["wide"] / 2, w["at"] + w["wide"] / 2, w["sill"], opening(w).bounds[3]
            t = n / thick * 0.26
            bar = lambda u0, u1, v0, v1: self.S.prism("ashlar", [tuple(a + d * u0 + t), tuple(a + d * u1 + t), tuple(a + d * u1 - t), tuple(a + d * u0 - t)], v0, v1, bottom=True)
            for k in range(1, w["lights"]):
                x = x0 + (x1 - x0) * k / w["lights"]
                top = z1 if w["arch"] == "flat" else z0 + w["spring"] + (z1 - z0 - w["spring"]) * (1 - abs(2 * k / w["lights"] - 1)) * 0.92
                bar(x - 0.09, x + 0.09, z0, top)
            for k in range(1, w["rows"]):
                z = z0 + (z1 - z0) * k / w["rows"]
                if w["arch"] == "flat" or z < z0 + w["spring"]:
                    bar(x0, x1, z - 0.09, z + 0.09)

    def tower(self, x, y, r, top, slits=(), crown=0.0, m=8, spin=0.0):
        """An eight-sided turret with a broken top."""
        ring = [(x + r * math.cos(2 * math.pi * k / m + spin), y + r * math.sin(2 * math.pi * k / m + spin)) for k in range(m)]
        for k in range(m):
            a, b = ring[k], ring[(k + 1) % m]
            z = top - self.ground - (0 if crown else self.rough.random() * 0.9)
            self.S.wall(a, b, self.foot, z, [dict(at=math.dist(a, b) / 2, sill=s, wide=0.32, spring=1.0, arch="flat", hood=False) for s in slits] if k % 2 == 0 else [], kind="stone", strings=[(s, 0.24, 0.16) for s in (4.8, 9.4) if s < z - 1], deep=0.5)
            c = (x, y)
            self.S.tri("stone", (*a, z), (*b, z), (*c, z - 0.5))
            self.S.quad("stone", (*b, z - 1.4), (*a, z - 1.4), (*a, z), (*b, z))
            if crown and k % 2:
                self.S.parapet(a, b, z - 0.1, z + crown, 0.35, kind="stone")
