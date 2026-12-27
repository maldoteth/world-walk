"""Cuts a finished town to a smaller square, for a map that a neighbor already draws a part of.

    python3 smaller.py ../../../opencities/places/gb/gosport 50.7961,-1.1339 2600

The new square must lie inside the old one. Nothing is built again: buildings, trees and photos stay as they are, and what lies outside is left out.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image
from shapely.geometry import LineString, Polygon, box

METERS = 111320
folder, at, reach = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], int(sys.argv[3])
path = lambda name: os.path.join(folder, name)
read = lambda name: json.load(open(path(name), encoding="utf-8"))
place, scene = read("place.json"), read("scene.json")
assert not os.path.exists(path("road-facts.json")), "What the map says about streets goes by their number, and that isn't handled here."
(lat, lon), old = place["center"], scene["hills"]["half"]
half = round(reach * 1.05)
wide, was = math.cos(math.radians(at[0])) * METERS, math.cos(math.radians(lat)) * METERS
# Every spot is in half meters from the middle, and a meter east is a little more of a degree further north.
DX, DY, K = (at[1] - lon) * wide * 2, (at[0] - lat) * METERS * 2, wide / was
assert abs(DX / 2) + half <= old + 1 and abs(DY / 2) + half <= old + 1, "The new square reaches past the old one."
move = lambda x, y: (x * K - DX, y - DY)
R, H = reach * 2, half * 2
frame = box(-H, -H, H, H)


def flat(points, keep=False):
    """Back to one list, with whole numbers unless there were fractions."""
    return [(round(v, 1) if keep else round(v)) for p in points for v in p]


def pairs(row):
    return [move(row[i], row[i + 1]) for i in range(0, len(row) - 1, 2)]


inside = lambda x, y, r=R: abs(x) < r and abs(y) < r
fraction = lambda row: any(isinstance(v, float) and v != round(v) for v in row)

# Buildings go or stay as a whole, by the middle of all their sections.
spots = {}
for r in scene["parts"]:
    spots.setdefault(r[8], []).extend(pairs(r[10:]))
stay = {}
for group, points in spots.items():
    p = np.array(points)
    stay[group] = inside(*((p.min(0) + p.max(0)) / 2))
ids = {r[9] for r in scene["parts"] if r[9]} | {r[0] for r in scene["buildings"]}
scene["parts"] = [[*r[:10], *flat(pairs(r[10:]), fraction(r[10:]))] for r in scene["parts"] if stay[r[8]]]
blocks = []
for r in scene["buildings"]:
    p = np.array(pairs(r[2:]))
    if inside(*((p.min(0) + p.max(0)) / 2)):
        blocks.append([r[0], r[1], *flat(p)])
scene["buildings"] = blocks
gone = ids - {r[9] for r in scene["parts"]} - {r[0] for r in blocks}


def lines(row, step, start):
    """The pieces of a road that lie on the new map. A raised road has a height at each corner."""
    pts = [(*move(row[i], row[i + 1]), *row[i + 2:i + step]) for i in range(start, len(row) - step + 1, step)]
    out, now = [], []
    for a, b in zip(pts, pts[1:]):
        cut = LineString([a[:2], b[:2]]).intersection(frame)
        if cut.is_empty or cut.geom_type != "LineString":
            if len(now) > 1:
                out.append(now)
            now = []
            continue
        long = math.dist(a[:2], b[:2])
        ends = [(*q, *(round(u + (v - u) * math.dist(a[:2], q) / long, 1) for u, v in zip(a[2:], b[2:]))) for q in cut.coords]
        if math.dist(ends[0][:2], a[:2]) > math.dist(ends[-1][:2], a[:2]):
            ends.reverse()
        if not now or math.dist(now[-1][:2], ends[0][:2]) > 0.01:
            if len(now) > 1:
                out.append(now)
            now = [ends[0]]
        now.append(ends[-1])
        if math.dist(ends[-1][:2], b[:2]) > 0.01:
            out.append(now)
            now = []
    if len(now) > 1:
        out.append(now)
    return out


def tidy(points):
    """Corners in whole half meters, without two in the same spot."""
    out = []
    for p in points:
        q = (round(p[0]), round(p[1]), *p[2:])
        if not out or out[-1][:2] != q[:2]:
            out.append(q)
    return out


def cut(rows, step, start=1):
    """Which old road each new piece comes from, and the piece."""
    for i, r in enumerate(rows):
        for piece in lines(r, step, start):
            piece = tidy(piece)
            if len(piece) > 1:
                yield i, [*r[:start], *(v for p in piece for v in p)]


one = scene.get("oneWay") or {}
roads = list(cut(scene["roads"], 2))
scene["roads"] = [r for _, r in roads]
decks = list(cut(scene.get("decks", []), 3))
if scene.get("decks"):
    scene["decks"] = [r for _, r in decks]
    scene["deckColors"] = [scene["deckColors"][i] for i, _ in decks]
    banks = set(scene.get("banks", []))
    scene["banks"] = [n for n, (i, _) in enumerate(decks) if i in banks]
if one:
    ways = {k: set(v) for k, v in one.items()}
    scene["oneWay"] = {k: [n for n, (i, _) in enumerate(roads if k == "roads" else decks) if i in v] for k, v in ways.items()}
for name in ("posts",):
    if scene.get(name):
        scene[name] = [[round(x), round(y), *r[2:]] for r in scene[name] for x, y in [move(r[0], r[1])] if inside(x, y, H)]
if scene.get("peaks"):
    scene["peaks"] = [[r[0], round(x), round(y), *r[3:]] for r in scene["peaks"] for x, y in [move(r[1], r[2])] if inside(x, y, H)]
for name in ("green", "water", "islands", "land", "piers", "sand"):
    rows = []
    for r in scene.get(name, []):
        shape = Polygon(pairs(r))
        shape = (shape if shape.is_valid else shape.buffer(0)).intersection(frame)
        for s in getattr(shape, "geoms", [shape]):
            if s.geom_type == "Polygon" and s.area > 4:
                rows.append(flat(s.exterior.coords[:-1]))
    if name in scene:
        scene[name] = rows

# The ground, read again at the corners of a grid as fine as before.
hills = scene["hills"]
n, low = hills["across"], hills["low"]
up = np.cumsum(hills["steps"]).reshape(n, n).astype(float)
across = round((n - 1) * half / old) + 1
line = np.linspace(-half, half, across)
i = ((line + DX / 2) / K + old) / (2 * old) * (n - 1)
j = (old - (-line + DY / 2)) / (2 * old) * (n - 1)
i, j = np.clip(i, 0, n - 1.001), np.clip(j, 0, n - 1.001)
a, b = i.astype(int), j.astype(int)
u, v = (i - a)[None, :], (j - b)[:, None]
got = (up[np.ix_(b, a)] * (1 - u) + up[np.ix_(b, a + 1)] * u) * (1 - v) + (up[np.ix_(b + 1, a)] * (1 - u) + up[np.ix_(b + 1, a + 1)] * u) * v
got = got.round().astype(int)
scene["hills"] = {**hills, "half": half, "across": across, "steps": np.diff(got.ravel(), prepend=0).tolist()}

# Detailed landmarks hang from their own spot, in tenths of a meter.
models = []
for m in scene.get("models", []):
    x, y = move(m["near"][0] / 5, m["near"][1] / 5)
    assert inside(x, y), f"{m['name']} is outside the new map."
    dx, dy = round(x * 5) - m["near"][0], round(y * 5) - m["near"][1]
    m["corners"][0] += dx
    m["corners"][2] += dy
    m["near"] = [m["near"][0] + dx, m["near"][1] + dy]
    models.append(m)
if "models" in scene:
    scene["models"] = models
scene["reach"] = reach

trees = np.fromfile(path("trees.bin"), "<i2").reshape(-1, 3).astype(float)
trees[:, 0], trees[:, 1] = trees[:, 0] * K - DX, trees[:, 1] - DY
trees = trees[np.abs(trees[:, :2]).max(1) < R]
trees.round().astype("<i2").tofile(path("trees.bin"))

# The two sharp photos stay where they are. The wide one is cut to the new square.
photos = place["photos"]
place["photoSpots"] = {"near": place["center"], "mid": place["center"], **place.get("photoSpots", {})}
for name in ("far.webp", "far-small.webp"):
    img = Image.open(path(name)).convert("RGB")
    side = img.width
    dot = lambda m: (m + old) / (2 * old) * side
    x, y = DX / 2 / K, DY / 2
    area = (dot(x - half / K), dot(-y - half), dot(x + half / K), dot(-y + half))
    size = min(side, round((area[2] - area[0]) / 64) * 64)
    img.resize((size, size), Image.LANCZOS, box=[min(max(v, 0), side) for v in area]).save(path(name), quality=82, method=6)
place["photos"] = [*photos[:2], half]
place["center"], place["reach"] = at, reach

# Lists that go by building, and shops by where they are.
if gone:
    facts = read("facts.json")
    text = lambda all_: "{\n" + ",\n".join(f"{json.dumps(k)}:{json.dumps(v, ensure_ascii=False, separators=(',', ':'))}" for k, v in all_.items()) + "\n}"
    open(path("facts.json"), "w", encoding="utf-8").write(text({k: v for k, v in facts.items() if k not in gone}) + "\n")
    about = read("about.json")
    there = {k: v for k, v in about.pop("buildings", {}).items() if k not in gone}
    head = json.dumps(about, ensure_ascii=False, separators=(",", ":"))[:-1]
    open(path("about.json"), "w", encoding="utf-8").write(f'{head},\n"buildings":{text(there)}}}\n')
street = read("street.json")
street["shops"] = [s for s in street["shops"] if inside((s["at"][1] - at[1]) * wide * 2, (s["at"][0] - at[0]) * METERS * 2)]
street["raised"] = {k: v for k, v in street["raised"].items() if k not in gone}
street["buried"] = [k for k in street["buried"] if k not in gone]
json.dump(street, open(path("street.json"), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)

groups = {r[8] for r in scene["parts"]}
found = {r[8] for r in scene["parts"] if not r[9]}
c, drawn = place["counts"], len(groups) + len(blocks)
share = drawn / c["drawn"]
c.update(drawn=drawn, sections=len(scene["parts"]), bridges=len(scene.get("decks", [])), trees=len(trees), scanned=len(found), mapped=drawn - len(found))
for k in ("notMeasured", "guessed", "chimneys", "mappedTrees"):
    if k in c:
        c[k] = round(c[k] * share)
c["measured"] = drawn - c["notMeasured"]
place["relief"] = round((got.max() - got.min()) / 10) if "relief" in place else None
if place["relief"] is None:
    place.pop("relief")
json.dump(scene, open(path("scene.json"), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
json.dump(place, open(path("place.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(place["name"], reach, "m,", c, f"{share:.0%} of the buildings")
