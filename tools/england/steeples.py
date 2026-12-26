"""Church towers and spires. The map draws a church as one outline, so its tower gets lost in the roofs. The laser scan has the shape and height of each one.

python3 steeples.py ../../places/gb/dorking   adds them to a town that is already built.
"""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon
import survey

LEAD, SHINGLE, STONE = "#83888c", "#6f665d", "#aaa08e"  # Usual colors, because no source has them church by church.
HOLY = {"church", "place_of_worship", "chapel", "cathedral", "temple", "mosque", "synagogue", "monastery", "abbey", "convent", "priory", "religious", "shrine", "crematorium"}
ring_of = lambda row: np.reshape(row[10:], (-1, 2)) / 2
# Towers that the map draws too narrow or leaves out, measured in the scan one by one: the middle in meters east and north of the town's center, the direction, half its width, and the heights of its walls, its parapet, the tip of its low roof and its corner pinnacles.
TOWERS = {
    "w297282956": dict(at=(161.0, -190.7), turn=-6, half=3.4, walls=18.1, parapet=19.1, tip=20.7, corners=20.8, cap="#8a5a48"),  # St Mary, Hailsham
}


def turned(ring):
    """The directions of a church's longest wall."""
    d = np.roll(ring, -1, 0) - ring
    l = np.hypot(*d.T)
    a = d[np.argmax(l)] / l.max()
    return a, np.array([-a[1], a[0]])


def fit(X, Y, h, low, top, spot, a, c):
    """The square tower, with or without a spire, that comes closest to the scan: middle, half its width, where its walls end, its tip, and half the width of a turret in place of a spire."""
    seen = np.maximum(h, low)
    best = (1e9,)
    for dx in np.arange(-1.5, 1.6, 0.5):
        for dy in np.arange(-1.5, 1.6, 0.5):
            x, y = X - spot[0] - dx, Y - spot[1] - dy
            u, v = np.abs(x * a[0] + y * a[1]), np.abs(x * c[0] + y * c[1])
            far = np.maximum(u, v)
            for r in np.arange(1, 5.1, 0.5):
                near = (far < r + 2.5)
                # The scan blurs an edge over about a meter.
                on, t = ((r + 0.5 - far[near])).clip(0, 1), (1 - far[near] / r).clip(0, 1)
                s, n = seen[near], near.sum()
                # What stands around the tower counts too, or a nave would pass for a wide one.
                rest = seen.sum() - s.sum() - low * (len(seen) - n)
                for walls in np.linspace(low + 0.15 * (top - low), top, 12):
                    for tip in ((walls,) if walls == top else (top, top + 1.5)):
                        off = np.abs(low + (walls + (tip - walls) * t - low) * on - s).sum() + rest
                        if off < best[0]:
                            best = (off, spot[0] + dx, spot[1] + dy, r, walls, tip, 0)
                    for thin in np.arange(1, r - 0.9, 0.5) if top - walls > 3 else ():
                        off = np.abs(low + (walls + (top - walls) * (thin + 0.5 - far[near]).clip(0, 1) - low) * on - s).sum() + rest
                        if off < best[0]:
                            best = (off, spot[0] + dx, spot[1] + dy, r, walls, top, thin)
    return best


def named(parts):
    """The towers in TOWERS in place of what the map drew there."""
    out, done = [], []
    for row in parts:
        t = TOWERS.get(row[9])
        if not t:
            out.append(row)
            continue
        a, h = math.radians(t["turn"]), t["half"]
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        box = lambda x0, y0, x1, y1: np.array([np.array(t["at"]) + u * x + v * y for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        if row[9] not in done:
            done.append(row[9])
            part = lambda top, base, ring, roof=0, rise=0, cover=LEAD: out.append([round(top * 2, 1), round(base * 2, 1), roof, round(rise * 2, 1), 0, 3, row[6], cover, row[8], row[9], *(round(float(c) * 2, 1) for c in ring.ravel())])
            part(t["walls"], 0, box(-h, -h, h, h))
            part(t["tip"], t["walls"], box(0.75 - h, 0.75 - h, h - 0.75, h - 0.75), 1, t["tip"] - t["walls"] - 0.1, t["cap"])
            for x0, y0, x1, y1 in ((-h, -h, h, 0.4 - h), (-h, h - 0.4, h, h), (-h, 0.4 - h, 0.4 - h, h - 0.4), (h - 0.4, 0.4 - h, h, h - 0.4)):
                part(t["parapet"], t["walls"], box(x0, y0, x1, y1))
            for x, y in ((-h, -h), (h, -h), (h, h), (-h, h)):
                part(t["corners"], t["parapet"] - 0.6, box(x - 0.35, y - 0.35, x + 0.35, y + 0.35), 1, 1.0)
        # What the map drew stays, unless most of it is under the tower.
        old, new = Polygon(ring_of(row)), Polygon(box(-h, -h, h, h))
        if old.intersection(new).area < 0.5 * old.area:
            out.append(row)
    return out


def capped(parts, uses):
    """Church towers that the roofs already show, with a low roof that slopes to all sides. One long slope is right for a house, but never for a tower."""
    out, n = [], 0
    for row in parts:
        if row[5] == 3 and row[2] in (3, 4) and not row[1] and row[0] > 28 and uses.get(row[9], {}).get("use") in HOLY:
            box = np.array(Polygon(ring_of(row)).minimum_rotated_rectangle.exterior.coords)
            short, long = sorted(np.hypot(*(box[i + 1] - box[i])) for i in (0, 1))
            if long < 10.5 and long < 1.5 * short and row[0] / 2 > 2.1 * long:
                # The top of the slope stood over one wall. The other walls end lower.
                low = min(row[3] / 2, short * 0.3)
                row = [round(row[0] - (row[3] - 2 * low) * 0.3, 1), 0, 1, round(low * 2, 1), 0, *row[5:]]
                n += 1
        out.append(row)
    return out, n


def add(parts, scan, half, uses, skip=()):
    """The parts of a town with a tower or spire on every church that has one in the scan. What a building is used for comes from facts.json."""
    group = {}
    for row in parts:
        if row[5] == 3 and row[9] and not row[1]:
            group.setdefault(row[8], []).append(row)
    keys = list(group)
    done = {row[8] for row in parts if row[5] == 3 and row[1] and row[2] in (1, 2)}  # Those that have one already.
    if not keys:
        return named(parts), []
    shape = [shapely.union_all([Polygon(ring_of(r)).buffer(0.05) for r in group[k]]) for k in keys]
    walls_up = [row for row in parts if not row[1]]
    every = [Polygon(ring_of(row)) for row in walls_up]
    tree = shapely.STRtree(every)
    first, ground, plants = (np.nan_to_num(scan[k]) for k in ("first", "ground", "plants"))
    found, lower, more = [], {}, []
    for k, area in zip(keys, shape):
        use = uses.get(group[k][0][9], {}).get("use")
        if k in done:
            continue
        if group[k][0][9] in skip or area.area < 60 or use not in HOLY and (use or group[k][0][6] != "#cfc3ac"):
            continue
        x0, y0, x1, y1 = area.buffer(7).bounds
        c0, c1, r0, r1 = int(x0 + half), int(x1 + half) + 1, int(half - y1), int(half - y0) + 1
        if min(c0, r0) < 0 or max(c1, r1) > 2 * half:
            continue
        X, Y = np.meshgrid(np.arange(c0, c1) + 0.5 - half, half - np.arange(r0, r1) - 0.5)
        cut = np.s_[r0:r1, c0:c1]
        h = np.where((first[cut] == 0) | (plants[cut] > 1.5), 0, first[cut] - np.median(ground[cut][ground[cut] != 0]) if (ground[cut] != 0).any() else 0)
        inside = shapely.contains_xy(area.buffer(1), X, Y)
        real = inside & (h > 2)
        if real.sum() < 30:
            continue
        i = np.unravel_index(np.where(inside, h, 0).argmax(), h.shape)
        spot, top = (X[i], Y[i]), h[i]
        away = np.hypot(X - spot[0], Y - spot[1])
        roof = float(np.percentile(h[real & (away > 5)], 92)) if (real & (away > 5)).sum() > 20 else 0
        drawn = max((walls_up[j][0] / 2 for j in tree.query(shapely.Point(spot).buffer(1.5), predicate="intersects")), default=0)
        # A tree beside the church is as tall outside its walls.
        close = (away < 6) & (first[cut] - ground[cut] > roof + 1.5)
        if (close & ~shapely.contains_xy(area.buffer(1.2), X, Y)).sum() > 0.35 * close.sum():
            continue
        # Two or three high spots are a flag, a weathervane or a bird.
        if roof < 3 or top < roof + 2.5 or (inside & (h > roof + 1)).sum() < 5:
            continue
        a, c = turned(ring_of(max(group[k], key=lambda q: Polygon(ring_of(q)).area)))
        around = (away < 9) & (h > 0)
        off, x, y, r, walls, tip, thin = fit(X[around], Y[around], h[around], roof, top, spot, a, c)
        if off / around.sum() > 0.3 + 0.12 * (top - roof):  # A tree or a crane, or a shape of its own.
            continue
        if drawn > roof + 2 and drawn > 0.8 * tip:  # It is there already.
            continue
        square = lambda s: np.array([[x, y] + a * p * s + c * q * s for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        steep = tip - walls > 2.4 * r
        corner = math.tan(math.pi / 8)
        eight = lambda s: np.array([[x, y] + a * p * s + c * q * s for p, q in ((-1, -corner), (-corner, -1), (corner, -1), (1, -corner), (1, corner), (corner, 1), (-corner, 1), (-1, corner))])
        base = group[k][0]
        tail = lambda paint, cover, s: [3, paint, cover, base[8], base[9], *(round(float(v) * 2, 1) for v in s.ravel())]
        level = lambda v: round(float(v) * 2, 1)
        more.append([level(walls), 0, 0, 0, 0, *tail(base[6], LEAD, square(r))])
        if thin:
            more.append([level(tip - thin), level(walls), 0, 0, 0, *tail(base[6], LEAD, eight(thin))])
            more.append([level(tip), level(tip - thin), 2, level(thin), 0, *tail(base[6], LEAD, eight(thin * 1.1))])
        elif tip - walls > 1:
            more.append([level(tip), level(walls), 1, level(tip - walls), 0, *tail(base[6], (STONE if tip > 38 else SHINGLE) if steep else LEAD, eight(r) if steep else square(r))])
        # A roof that was measured across the tower is really as high as the others.
        lower[k] = (shapely.Point(x, y).buffer(r + 4), roof)
        found.append((base[9], round(float(roof), 1), round(drawn, 1), round(2 * r, 1), round(float(walls), 1), round(float(tip), 1), round(off / around.sum(), 1), 2 * thin))
    out = []
    for row in capped(parts, uses)[0]:
        near, roof = lower.get(row[8], (None, 0))
        if near is not None and row[0] / 2 > roof + 1.5 and near.contains(Polygon(ring_of(row)).centroid):
            if row[1]:
                continue
            rise = min(row[3], roof * 0.9)
            row = [level(roof), 0, *(row[2:5] if rise else (0, 0, 0)), *row[5:]]
            row[3] = rise
        out.append(row)
    return named(out + more), found


if __name__ == "__main__":
    folder = sys.argv[1]
    scene, place = json.load(open(f"{folder}/scene.json")), json.load(open(f"{folder}/place.json"))
    half, scan = survey.grids(place["center"], place["reach"])
    names = json.load(open(f"{folder}/facts.json"))
    scene["parts"], found = add(scene["parts"], scan, half, names)
    for f in found:
        print(names.get(f[0], {}).get("name", ""), *f)
    if "--look" not in sys.argv:
        place["counts"]["sections"] = len(scene["parts"])
        json.dump(scene, open(f"{folder}/scene.json", "w"), separators=(",", ":"), ensure_ascii=False)
        json.dump(place, open(f"{folder}/place.json", "w"), indent=2, ensure_ascii=False)
