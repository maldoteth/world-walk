"""Puts a town's detailed landmarks back on its map, after town.py has rebuilt it.

    python3 landmarks.py winchester [winchester-cathedral ...]

Each model is a script of its own. Its shape goes on the map with OpenCities' own `landmark` command, and blocks of other buildings that stand inside it are taken out.
"""
import json, math, os, subprocess, sys, tempfile
import numpy as np
import shapely
import shapely.affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
# Script: name, map id, spot, and the block it stands on: (west, south, east, north, turn) in meters from that spot, if parts of neighbors must go.
MODELS = {
    "winchester": {
        "winchester_cathedral": ("Winchester Cathedral", "w41766672", (51.060710, -1.313134), None),
        "winchester_great_hall": ("The Great Hall", "w101101053", (51.062642, -1.319743), None),
        "winchester_college_chapel": ("Winchester College Chapel", "w1282015509", (51.057879, -1.313157), (-15.5, -9.5, 46, 5.5, -18.3)),
    },
    "guildford": {
        "guildford_cathedral": ("Guildford Cathedral", "w25219142", (51.241086, -0.589952), (-64, -24, 57, 24, -2.85)),
    },
}


def clear(folder, spot, block, own):
    """Takes out parts of other buildings that stand on the model's own ground."""
    place, scene = json.load(open(f"{folder}/place.json")), json.load(open(f"{folder}/scene.json"))
    lat, lon = place["center"]
    x, y = (spot[1] - lon) * 111320 * math.cos(math.radians(lat)), (spot[0] - lat) * 111320
    w, s, e, n, turn = block
    area = shapely.affinity.translate(shapely.affinity.rotate(shapely.box(w, s, e, n), turn, origin=(0, 0)), x, y)
    stays = lambda ring: (p := shapely.Polygon(np.array(ring, float).reshape(-1, 2) / 2).buffer(0)).intersection(area).area < 0.6 * p.area
    before = len(scene["parts"]) + len(scene["buildings"])
    scene["parts"] = [p for p in scene["parts"] if p[9] == own or stays(p[10:])]
    scene["buildings"] = [b for b in scene["buildings"] if b[0] == own or stays(b[2:])]
    json.dump(scene, open(f"{folder}/scene.json", "w"), separators=(",", ":"), ensure_ascii=False)
    print("  took out", before - len(scene["parts"]) - len(scene["buildings"]), "blocks inside it")


if __name__ == "__main__":
    town, only = sys.argv[1], sys.argv[2:]
    folder = f"{ROOT}/places/gb/{town}"
    for script, (name, id, spot, block) in MODELS[town].items():
        if only and script not in only:
            continue
        with tempfile.TemporaryDirectory() as scratch:
            subprocess.run([sys.executable, f"{HERE}/{script}.py", f"{scratch}/model.glb"], check=True)
            subprocess.run(["node", "packages/opencities/bin/opencities.mjs", "landmark", folder, f"{scratch}/model.glb", "--building", id, "--name", name, "--by", "maldoteth",
                            "--source", f"https://github.com/maldoteth/world-walk/blob/main/tools/england/{script}.py", "--license", "MIT", f"--at={spot[0]},{spot[1]}"], cwd=f"{ROOT}/.upstream", check=True)
        if block:
            clear(folder, spot, block, id)
