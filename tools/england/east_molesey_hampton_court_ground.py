"""The dry moat in front of Hampton Court Palace, 3.5 m deep. The map has a height every 16 m, which made one soft dip of the moat, the bridge and the court beside it."""
import json, math, sys
import numpy as np

folder = sys.argv[1]
SPOT, TURN = (51.4034, -0.33765), -8.5
place, scene = json.load(open(f"{folder}/place.json")), json.load(open(f"{folder}/scene.json"))
lat, lon = place["center"]
c, s = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
WIDE = 111320 * math.cos(math.radians(lat))
hills = scene["hills"]
n, half = hills["across"], hills["half"]
up = np.cumsum(hills["steps"]).reshape(n, n)
line = np.linspace(-half, half, n)
X, Y = np.meshgrid(line, -line)
X, Y = X - (SPOT[1] - lon) * WIDE, Y - (SPOT[0] - lat) * 111320
U, V = X * c + Y * s, Y * c - X * s
# Level ground, as measured: 9.3 m above the sea on the bridge and in the courts, 9.0 where the wings end.
near = (U > -128) & (U < -72) & (V > -48) & (V < 50)
level = round((9.25 - hills["low"]) * 10)
print("  raised", int((near & (up < level)).sum()), "spots of ground beside the moat")
up[near] = np.maximum(up[near], level)
hills["steps"] = np.diff(up.ravel(), prepend=0).astype(int).tolist()
at = lambda u, v: [round(SPOT[0] + (u * s + v * c) / 111320, 7), round(SPOT[1] + (u * c - v * s) / (111320 * math.cos(math.radians(SPOT[0]))), 7)]
place["pits"] = []
for name, v0, v1 in (("Moat, north", 4.45, 34.6), ("Moat, south", -32.0, -4.25)):
    ring = [(-109.3, v0), (-92.6, v0), (-92.6, v1), (-109.3, v1)]
    place["pits"].append({"name": name, "edge": [at(*p) for p in ring], "floor": [[[*at(*p), 5.8] for p in ring]]})
json.dump(scene, open(f"{folder}/scene.json", "w"), separators=(",", ":"), ensure_ascii=False)
json.dump(place, open(f"{folder}/place.json", "w"), indent=2, ensure_ascii=False)
