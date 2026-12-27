"""Church towers and spires. The map draws a church as one outline, so its tower gets lost in the roofs. The laser scan has the shape and height of each one.

python3 steeples.py ../../places/gb/dorking            adds them to a town that is already built.
python3 steeples.py ../../places/gb/dorking --spires   only puts spires in place of thin poles, without the scan.
"""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon
import survey

LEAD, SHINGLE, STONE = "#83888c", "#6f665d", "#aaa08e"  # Usual colors, because no source has them church by church.
BRICK, SANDSTONE = "#9a5a45", "#b5a07e"  # src/house.ts knows these two, and gives such a wall church windows.
HOLY = {"church", "place_of_worship", "chapel", "cathedral", "temple", "mosque", "synagogue", "monastery", "abbey", "convent", "priory", "religious", "shrine", "crematorium"}
ring_of = lambda row: np.reshape(row[10:], (-1, 2)) / 2
# Towers that the map draws too narrow or leaves out, measured in the scan one by one: the middle in meters east and north of the town's center, the direction, half its width, and the heights of its walls, its parapet, the tip of its low roof and its corner pinnacles.
TOWERS = {
    "w297282956": dict(at=(161.0, -190.7), turn=-6, half=3.4, walls=18.1, parapet=19.1, tip=20.7, corners=20.8, cap="#8a5a48"),  # St Mary, Hailsham
}

# Spires that the survey left out as mistakes, or mistook for a flat top: as above, with the tip of the spire. Heights come from what the scan did keep, from the church's own records, or from open photos beside a wall of known height. `foot` is a wider lowest stage, `pins` the height of the small spires on its corners, and `nave` a pitched roof the map drew flat.
SPIRES = {
    "w825472926": dict(at=(-311.0, -309.5), half=3.9, walls=15, tip=35, cover=SHINGLE),  # All Hallows, Whitchurch
    "w574752038": dict(at=(52.0, -62.0), half=3.6, walls=12, tip=29, cover=SHINGLE),  # St Mary, Billingshurst
    "w305141239": dict(at=(-2477.5, 1064.0), half=3.3, walls=21.5, tip=41.5, cover=STONE),  # Holy Trinity, Hurstpierpoint
    "w122748316": dict(at=(-117.0, -361.7), half=4.3, walls=17, tip=44, cover=SHINGLE),  # St Mary, Horsham
    "w370731945": dict(at=(-114.5, 68.5), half=3.3, walls=22, tip=41, cover=STONE),  # Christ Church, Esher
    "w253017179": dict(at=(323.1, -41.6), half=3.9, walls=34, tip=53, cover="#a7a598", wall=BRICK, pins=5, foot=(4.7, 23)),  # St Saviour, Eastbourne
    "w360740826": dict(at=(2029.4, -929.6), half=3.4, walls=33, tip=55, cover="#b3a081", wall=SANDSTONE, pins=8, nave=(18.5, 8)),  # St John, Redhill
    "w61184262": dict(at=(-162.5, 348.1), half=2.6, walls=20, tip=37, cover="#b9a988", wall=SANDSTONE, pins=5),  # St Saviour, Guildford
    "w693107790": dict(at=(-372.5, -15.8), half=3.8, walls=25, tip=47, cover=STONE, pins=5),  # St Thomas, Winchester
    "w860374295": dict(at=(103.3, 246.2), half=3.4, walls=15, tip=38, cover=SHINGLE),  # St Peter and St Paul, Wadhurst
    "w92167523": dict(at=(-611.3, -117.5), half=3.0, walls=18, tip=33, cover=SHINGLE),  # Christ Church, Winchester
    "w98747702": dict(at=(-112.1, 153.1), half=4.0, walls=18, tip=32, cover=SHINGLE),  # St Dunstan, Mayfield
    "w99034881": dict(at=(-3063.4, 2971.1), half=3.9, walls=20, tip=38, cover=SHINGLE),  # St Denys, Rotherfield
    "w272910534": dict(at=(-64.3, -157.6), half=4.2, walls=15.8, tip=28.6, cover=SHINGLE),  # St Andrew, Alfriston
    "w93729160": dict(at=(-112.5, -123.9), half=3.5, walls=16, tip=29, cover=SHINGLE),  # Holy Trinity, Bosham
}
# Churches of red brick, as open photos show.
RED = {"w173944252", "w360737460", "w147537172", "w246638124"}  # Bagshot, Windlesham, Lightwater and Christ's Hospital
# A front with two equal towers of which the scan caught one: how far off the other stands, in meters.
TWINS = {"w246638124": (-8.6, 2.9)}  # The chapel of Christ's Hospital
# Churches that the map calls something else, because people live or work in them now.
FORMER = {"w693107790", "w93264030", "w882340501", "w882340502"}
# Thin turrets that really are thin: a cupola, a bell turret or a stair, not a spire.
THIN = {"w137526152", "w512065892", "w360731795", "w878737642", "w185770316", "w392131250", "w237304639"}
STONY = {"w204393292", "w236656141", "w149787178", "w881298084"}  # Spires of stone. The others are shingled, as most are here.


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


def twinned(parts):
    """The second tower of every church in TWINS, unless it is there."""
    out = list(parts)
    for row in parts:
        if row[9] in TWINS and row[5] == 3 and Polygon(ring_of(row)).area < 30:
            new = [*row[:10], *(round(v + 2 * TWINS[row[9]][i % 2], 1) for i, v in enumerate(row[10:]))]
            spot = Polygon(ring_of(new)).centroid
            if not any(q[9] == row[9] and q[:2] == row[:2] and Polygon(ring_of(q)).centroid.distance(spot) < 1.5 for q in out) and not any(q[9] == row[9] and q[:2] == row[:2] and q is not row and Polygon(ring_of(q)).area < 30 for q in parts):
                out.append(new)
    return out


def once(parts, uses):
    """A church that the map draws twice, once as a church and once as an unnamed block around it, becomes one church."""
    holy = [(row, Polygon(ring_of(row)).buffer(0)) for row in parts if row[9] and uses.get(row[9], {}).get("use") in HOLY]
    if not holy:
        return parts
    tree, group = shapely.STRtree([p for _, p in holy]), {}
    for row in parts:
        if not row[9] and row[8]:
            group.setdefault(row[8], []).append(row)
    own = {}
    for key, rows in group.items():
        shape = shapely.union_all([Polygon(ring_of(r)).buffer(0) for r in rows if not r[1]])
        over = [holy[i] for i in tree.query(shape)] if shape.area > 30 else []
        ids = {row[9] for row, p in over if shape.intersection(p).area > max(20, 0.1 * shape.area)}
        if len(ids) == 1:
            id = ids.pop()
            walls = [row[6] for row, _ in holy if row[9] == id and row[6]]
            own[key] = id, max(set(walls), key=walls.count) if walls else "#cfc3ac"
    return [[*row[:5], 3, own[row[8]][1], *row[7:9], own[row[8]][0], *row[10:]] if not row[9] and row[8] in own else row for row in parts]


def spired(parts):
    """The spires in SPIRES, and one in place of every tall pole on a tower. A laser pulse seldom hits a slim spire, so the scan shows its middle and leaves out its sides."""
    level = lambda v: round(float(v) * 2, 1)
    byid = {}
    # A chimney stands on something, and a church has none.
    parts = [[*row[:5], 3, "#cfc3ac", *row[7:]] if row[9] in FORMER else row for row in parts if row[9] not in FORMER or not row[1] or row[5] == 3 and row[6] == "#cfc3ac"]
    parts = [[*row[:6], BRICK, *row[7:]] if row[9] in RED and row[5] == 3 else row for row in parts]
    parts = twinned(parts)
    for row in parts:
        if row[9] and row[5] == 3:
            byid.setdefault(row[9], []).append(row)
    todo = {}
    for key, rows in byid.items():
        a, c = turned(ring_of(max(rows, key=lambda q: Polygon(ring_of(q)).area)))
        if key in SPIRES:
            todo[key] = dict(SPIRES[key], a=a, c=c)
            continue
        for pole in rows:
            under = [q for q in rows if q[0] == pole[1] and not q[1]]
            over = [q for q in rows if q[1] == pole[0]]
            if key in THIN or pole[2] or len(pole) != 26 or not under or not over:
                continue
            tip, high = over[0][0] / 2, (over[0][0] - pole[1]) / 2
            if high < 5.35:
                continue
            m, r = Polygon(ring_of(under[0])).centroid, math.sqrt(Polygon(ring_of(under[0])).area) / 2
            # The box that fits a spire best is narrower than the tower under it.
            half = max(r, min(0.11 * tip, r + 0.8))
            todo[key] = dict(at=(m.x, m.y), half=half, walls=max(tip - 1.6 * high, 0.38 * tip), tip=tip, cover=STONE if key in STONY else SHINGLE, a=a, c=c)
    out, at_once = [], {}
    for key, t in todo.items():
        a, c, h, m = t["a"], t["c"], t["half"], np.array(t["at"])
        corner = math.tan(math.pi / 8)
        square = lambda s, o=m: np.array([o + a * p * s + c * q * s for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        eight = lambda s, o=m: np.array([o + a * p * s + c * q * s for p, q in ((-1, -corner), (-corner, -1), (corner, -1), (1, -corner), (1, corner), (corner, 1), (-corner, 1), (-1, corner))])
        base = byid[key][0]
        wall = t.get("wall", base[6])
        new = at_once[key] = []
        part = lambda top, low, kind, rise, ring, cover=t["cover"]: new.append([level(top), level(low), kind, level(rise), 0, 3, wall, cover, base[8], key, *(level(v) for v in ring.ravel())])
        part(t["walls"], 0, 0, 0, square(h))
        part(t["tip"], t["walls"], 1, t["tip"] - t["walls"], eight(h * 1.03))
        # The corners of the tower, where eight sides become four.
        part(t["walls"] + 1.3 * h, t["walls"], 1, 1.3 * h, square(h * 1.03))
        if "foot" in t:
            wide, top = t["foot"]
            part(top + wide * 1.3, 0, 1, wide * 1.3, square(wide), base[7])
        for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if "pins" in t else ():
            spot = m + (a * p + c * q) * (h - 0.35)
            part(t["walls"] + t["pins"] * 0.35, t["walls"] - 1, 0, 0, eight(0.55, spot))
            part(t["walls"] + t["pins"], t["walls"] + t["pins"] * 0.35, 1, t["pins"] * 0.65, eight(0.6, spot))
        t["under"] = Polygon(square(h + 0.5))
    for row in parts:
        t = todo.get(row[9]) if row[5] == 3 else None
        if t:
            out.extend(at_once.pop(row[9], ()))
            old = Polygon(ring_of(row)).buffer(0)
            if old.intersection(t["under"]).area > 0.5 * old.area:
                continue
            if "wall" in t:
                row = [*row[:6], t["wall"], *row[7:]]
            if "nave" in t and not row[2] and old.area > 200:
                row = [level(t["nave"][0]), 0, 3, level(t["nave"][1]), 0, *row[5:]]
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
    parts = once(parts, uses)
    group = {}
    for row in parts:
        if row[5] == 3 and row[9] and not row[1]:
            group.setdefault(row[8], []).append(row)
    keys = list(group)
    done = {row[8] for row in parts if row[5] == 3 and row[1] and row[2] in (1, 2)}  # Those that have one already.
    if not keys:
        return spired(named(parts)), []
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
    return spired(named(out + more)), found


if __name__ == "__main__":
    folder = sys.argv[1]
    scene, place = json.load(open(f"{folder}/scene.json")), json.load(open(f"{folder}/place.json"))
    names = json.load(open(f"{folder}/facts.json"))
    if "--spires" in sys.argv:
        scene["parts"], found = spired(scene["parts"]), []
    else:
        half, scan = survey.grids(place["center"], place["reach"])
        scene["parts"], found = add(scene["parts"], scan, half, names)
    for f in found:
        print(names.get(f[0], {}).get("name", ""), *f)
    if "--look" not in sys.argv:
        place["counts"]["sections"] = len(scene["parts"])
        json.dump(scene, open(f"{folder}/scene.json", "w"), separators=(",", ":"), ensure_ascii=False)
        json.dump(place, open(f"{folder}/place.json", "w"), indent=2, ensure_ascii=False)
