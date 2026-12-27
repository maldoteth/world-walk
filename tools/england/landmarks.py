"""Puts a town's detailed landmarks back on its map, after town.py has rebuilt it.

    python3 landmarks.py winchester [winchester-cathedral ...]

Each model is a script of its own. Its shape goes on the map with OpenCities' own `landmark` command, and blocks of other buildings that stand inside it are taken out.
"""
import glob, json, math, os, subprocess, sys, tempfile
import numpy as np
import shapely
import shapely.affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
# Script: name, map id, spot, and the block it stands on: (west, south, east, north, turn) in meters from that spot, or a list of them, if parts of neighbors must go. Then any other map ids that it stands in for.
MODELS = {
    "farnborough": {
        "farnborough_abbey": ("Saint Michael's Abbey", "w512065892", (51.297152, -0.749545), (-23, -11, 17, 11, 5)),
    },
    "virginia-water": {
        "egham_founders": ("Royal Holloway, Founder's Building", "r3485140", (51.424786, -0.566705), (-79, -57, 79, 57, -46.6)),
        "virginia_water_sanatorium": ("Holloway Sanatorium", "r19739085", (51.404511, -0.560037), None),
    },
    "hythe": {
        # Hung from its middle. The station on the shore stays the map's own.
        "hythe_pier": ("Hythe Pier", "w44774086", (50.872771, -1.396252), (-276, -10, 314, 30, 47.66)),
    },
    "odiham": {
        "odiham_castle": ("Odiham Castle", "w236177284", (51.26127, -0.9615986), (-10, 7, 10, 28, 0)),
    },
    "pevensey": {
        # Hung from the low ground north of its walls. The boxes are the inner castle and the Roman wall to the north-east.
        "pevensey_castle": ("Pevensey Castle", "r67358", (50.820288, 0.3330), [(40, -174, 130, -80, 0), (124, -90, 139, -20, 0), (88, -14, 128, 6, -22)], "w1312320489,w1312320490,w1312320491,w1314440380,w1188274569,w1188274595"),
    },
    "emsworth": {
        "langstone_mill": ("Langstone Mill", "w92959603", (50.839526, -0.978783), (-13, -11, 10.2, 5, 15)),
    },
    "bodiam": {
        "bodiam_castle": ("Bodiam Castle", "r1246123", (51.0022635, 0.543544), (-28, -32, 28, 50, -2.8)),
    },
    "herstmonceux": {
        "herstmonceux_castle": ("Herstmonceux Castle", "r8236206", (50.869543, 0.338729), (-33, -76, 33, 50, -7)),
    },
    "lee-on-the-solent": {
        "lee_hovercraft": ("The Princess Anne hovercraft", "w305519835", (50.8080463, -1.2099397), (-29, -14, 29, 14, 306)),
    },
    "highclere": {
        "highclere_castle": ("Highclere Castle", "w111866467", (51.326613, -1.360657), (-21, -20, 27.5, 18, -2.5)),
    },
    "winchester": {
        "winchester_cathedral": ("Winchester Cathedral", "w41766672", (51.060710, -1.313134), None),
        "winchester_great_hall": ("The Great Hall", "w101101053", (51.062642, -1.319743), None),
        "winchester_college_chapel": ("Winchester College Chapel", "w1282015509", (51.057879, -1.313157), (-15.5, -9.5, 46, 5.5, -18.3)),
    },
    "romsey": {
        "romsey_abbey": ("Romsey Abbey", "w63585820", (50.989645, -1.501264), (-47, -22, 31, 23, 1.5)),
    },
    "southampton": {
        "southampton_civic_centre": ("Southampton Civic Centre", "r3369797", (50.908007, -1.406706), [(-73.5, -44, -44, 46, -1.25), (-46, -10.5, -31, 13, -1.25), (-39, -70, 69, 73, -1.25)]),
        "southampton_netley_abbey": ("Netley Abbey", "w26920905", (50.878942, -1.357394), (-46, -74, 31, 15, 9.3)),
        "southampton_bargate": ("The Bargate", "w27050359", (50.902700, -1.404151), (-9, -10, 13, 6, 0)),
    },
    "portsmouth": {
        "portsmouth_spinnaker": ("Spinnaker Tower", "r11106560", (50.795562, -1.108447), None),
        "portsmouth_victory": ("HMS Victory", "w32393527", (50.801719, -1.109529), None),
    },
    "lingfield": {
        "lingfield_temple": ("London England Temple", "w186367197", (51.162608, -0.052120), (-27, -14, 34, 18, 9)),
    },
    "milford-on-sea": {
        "milford_hurst_castle": ("Hurst Castle", "r3851561", (50.706369, -1.55299), (-118, -28, 238, 141, 0)),
        "milford_hurst_light": ("Hurst Point Lighthouse", "w128637893", (50.7079511, -1.5503313), (-18, -14, 4, 12, 0)),
    },
    "hamble-le-rice": {
        "hamble_netley_chapel": ("Netley Hospital Chapel", "w23490269", (50.866585, -1.341583), (-19, -22, 24, 11, 42.3)),
    },
    "woking": {
        "woking_mosque": ("Shah Jahan Mosque", "w311111824", (51.322651, -0.544516), None),
    },
    "brighton": {
        "brighton_pavilion": ("Royal Pavilion", "w338139685", (50.822309, -0.137550), None),
        "brighton_i360": ("Brighton i360", "r9045189", (50.821349, -0.150915), None),
        "brighton_palace_pier": ("Brighton Palace Pier", "w3451897", (50.816812, -0.136800), None),
    },
    "chichester": {
        "chichester_cathedral": ("Chichester Cathedral", "w59317197", (50.836258, -0.780701), (-63, -24, 64, 27, -5), "w93264040"),
        # Its own old block goes with the map id. The shops around it stay.
        "chichester_cross": ("Market Cross", "w107291749", (50.8365088, -0.7791761), None),
    },
    "eastbourne": {
        "eastbourne_pier": ("Eastbourne Pier", "w177172792", (50.765981, 0.295174), (-26, -59, 17, 113, 53.13)),
        "eastbourne_bandstand": ("Eastbourne Bandstand", "w530970540", (50.764422, 0.289561), (-33, -17, 33, 28, 54), "w1372819042"),
        "eastbourne_wish_tower": ("Wish Tower", "w822219096", (50.761156, 0.28624), None),
        # In the sea: hung from the map's water.
        "eastbourne_beachy_light": ("Beachy Head Lighthouse", "w1049367506", (50.733739, 0.241483), None),
    },
    "worthing": {
        "worthing_dome": ("Dome Cinema", "w92033493", (50.810223, -0.368179), (-7, -17.5, 10.4, 25.8, 8.2)),
        "worthing_pavilion": ("Pavilion Theatre", "w92033484", (50.809242, -0.369612), (-46.5, -33, 30, 23, 12)),
        "worthing_pier": ("Worthing Pier", "w92033496", (50.807957, -0.369259), (-13.5, -131, 35, 112, 12)),
    },
    "epsom": {
        "epsom_grandstands": ("Epsom Downs grandstands", "w24511058", (51.313327, -0.255616), (-22, -20, 126, 24, -4.3), "w26798510"),
        "epsom_clock_tower": ("Epsom Clock Tower", "w660789312", (51.333121, -0.268572), (-8.6, -3.2, 8.6, 3.2, 11.5)),
    },
    "hastings": {
        "hastings_net_huts": ("Net Huts", "w1335944122", (50.85600, 0.59415), [(-38, -9.5, -29, 11, 0), (-26, -8, -20, 10.5, 0), (-15.5, -3.5, -7, 13.5, 0), (16.5, -2.4, 25.5, 16, 0), (41, -3, 49.5, 8, 0), (-53, -6, -48, 5, 0), (-116.5, -11, -110.5, 5, 0), (-105, 0, -94, 6.5, 0)]),
        # It stands on a cliff, so everything that the scan took for a house or a tree on its walls goes.
        "hastings_castle": ("Hastings Castle", "w27102675", (50.85585, 0.58505), [(-72, -3, -30, 27, 0), (-50, 8, -18, 36, 0), (-24, 18, 26, 53, 0), (-20, -2, 52, 30, 0)]),
        "hastings_marine_court": ("Marine Court", "w183832482", (50.851063, 0.556879), (-60, -7.5, 62, 9, 3.54)),
        "hastings_pier": ("Hastings Pier", "w416518866", (50.852146, 0.572371), (-27, -148, 45, 116, 11)),
    },
    "havant": {
        "langstone_mill": ("Langstone Mill", "w92959603", (50.839526, -0.978783), (-13, -11, 10.2, 5, 15)),
    },
    "littlehampton": {
        "littlehampton_cafe": ("East Beach Café", "w558874942", (50.802625, -0.532913), (-22, -11, 22, 6, 0)),
    },
    "bexhill-on-sea": {
        "bexhill_pavilion": ("De La Warr Pavilion", "w247116304", (50.837750, 0.471700), (-67.5, -42, 50, -6.5, 0)),
    },
    "battle": {
        "battle_abbey": ("Battle Abbey", "w271728318", (50.915040, 0.485970), (-23, -8.5, 26.5, 7.5, 15)),
    },
    "arundel": {
        "arundel_castle": ("Arundel Castle", "r1118816", (50.856195, -0.553733), None),
        "arundel_cathedral": ("Arundel Cathedral", "w60361448", (50.855183, -0.558923), None),
    },
    "esher": {
        "esher_claremont": ("Claremont", "w48798170", (51.3577089, -0.3722958), None),
        "esher_wayneflete": ("Wayneflete Tower", "w1097922579", (51.373736, -0.376770), None),
    },
    "new-milton": {
        "new_milton_tower": ("New Milton Water Tower", "w567094737", (50.755769, -1.655025), (-9, -9, 9, 9, 0)),
    },
    "hailsham": {
        "hailsham_michelham": ("Michelham Priory", "w215389150", (50.8626, 0.2138), (-30, -31, 24, -11, 0)),
        "hailsham_gatehouse": ("Michelham Priory Gatehouse", "w215389747", (50.862929, 0.212818), (-5, 6.5, 5, 16, 55.7)),
    },
    "horley": {
        "horley_beehive": ("The Beehive, Gatwick", "w23687373", (51.144978, -0.163214), None),
    },
    "totton": {
        "totton_eling_mill": ("Eling Tide Mill", "w73305220", (50.910975, -1.482104), None),
    },
    "cobham": {
        "cobham_gothic_temple": ("Gothic Temple, Painshill", "w596181287", (51.328808, -0.42734), None),
        "cobham_gothic_tower": ("The Gothic Tower, Painshill", "w58431066", (51.326770, -0.444079), None),
        "cobham_bacchus": ("The Temple of Bacchus, Painshill", "w596181296", (51.327715, -0.438587), None),
        "cobham_turkish_tent": ("The Turkish Tent, Painshill", "w596181298", (51.328776, -0.435969), None),
        "cobham_semaphore": ("The Semaphore Tower, Chatley Heath", "w203032955", (51.315241, -0.438193), None),
        "cobham_mill": ("Cobham Mill", "w360875545", (51.327199, -0.406940), None),
    },
    "steyning": {
        "steyning_bramber": ("Bramber Castle", "w450672296", (50.883181, -0.315689), (-5.5, -2.2, 5.3, 2.2, -71.6)),
    },
    "polegate": {
        "polegate_windmill": ("Polegate Windmill", "w1415375054", (50.814595, 0.243633), None),
    },
    "heathfield": {
        "heathfield_gibraltar": ("The Gibraltar Tower", "w494013889", (50.970055, 0.260210), (-7.5, -7.5, 7.5, 7.5, 0)),
    },
    "midhurst": {
        "midhurst_cowdray": ("Cowdray Ruins", "r3081966", (50.98770, -0.73165), (-36, -50, 43, 29, 0), "w229871183,w229871185,w229871186,w229871187,w229871188,w229871193,r3081965,r3081967"),
    },
    "petworth": {
        "petworth_house": ("Petworth House", "w853698681", (50.98815, -0.6110), None),
    },
    "rye": {
        "rye_landgate": ("The Landgate", "w245628572", (50.952857, 0.735284), None),
        "rye_ypres": ("Ypres Tower", "w648448116", (50.949793, 0.735607), None),
    },
    "egham": {
        "egham_founders": ("Founder's Building", "r3485140", (51.424786, -0.566705), (-79, -57, 79, 57, -46.6)),
    },
    "shoreham-by-sea": {
        "lancing_chapel": ("Lancing College Chapel", "w168362405", (50.846672, -0.302229), (-48, -15, 21, 14, 2)),
    },
    "godalming": {
        "godalming_pepperpot": ("The Pepperpot", "w402531510", (51.185461, -0.615559), (-6.5, -4.3, 6.5, 4.3, 4)),
    },
    "lewes": {
        "lewes_castle": ("Lewes Castle", "w256167880", (50.872835, 0.007516), None),
        "lewes_barbican": ("Barbican Gate", "w256167879", (50.872849, 0.008319), (-5, -4, 9.6, 13.6, 0)),
    },
    "selsey": {
        "selsey_medmerry_mill": ("Medmerry Mill", "w151876092", (50.73457, -0.80534), None),
        "selsey_lifeboat": ("Selsey Lifeboat Station", "w632608663", (50.728357, -0.780117), None),
    },
    "peacehaven": {
        "saltdean_lido": ("Saltdean Lido", "w240665249", (50.8016, -0.0420), None),
    },
    "bishop-s-waltham": {
        "bishops_waltham_palace": ("Bishop's Waltham Palace", "w158030966", (50.9532, -1.2159), [(-4, -47, 10, -4, -14.5), (-4, -4, 74, 46, -14.5)]),
    },
    "aldershot": {
        "aldershot_garrison_church": ("Royal Garrison Church of All Saints", "w438217527", (51.25218, -0.7789), None),
    },
    "andover": {
        "andover_guildhall": ("The Guildhall", "w101482625", (51.207775, -1.47927), None),
    },
    "basingstoke": {
        "basingstoke_anvil": ("The Anvil", "w182543708", (51.2668, -1.08971), None),
    },
    "camberley": {
        "camberley_st_michael": ("St Michael's Church", "w241923636", (51.3368, -0.7596), None),
        "camberley_old_college": ("Old College, Sandhurst", "w130594434", (51.340318, -0.768657), None),
    },
    "farnham": {
        "farnham_castle": ("Farnham Castle", "w189966655", (51.218373, -0.802032), [(-31, 56, 22, 106, 24), (-26, 0, 19, 58, 24), (19, 10, 42, 44, 24)]),
        "farnham_waverley_house": ("Waverley Abbey House", "w152124645", (51.20255, -0.7585), None),
        "farnham_bourne_church": ("St Thomas on the Bourne", "w151777040", (51.202985, -0.791985), None),
    },
    "beaulieu": {
        "beaulieu_palace": ("Palace House", "w116514593", (50.820278, -1.451536), (-25, -39, 27, 24, 19)),
    },
    "hassocks": {
        "hassocks_jill": ("Jill Windmill", "w954232943", (50.905303, -0.147927), (-11, -11, 11, 11, 0)),
        "hassocks_jack": ("Jack Windmill", "w954232944", (50.90496, -0.14689), None),
    },
    "storrington": {
        "storrington_parham": ("Parham House", "w116570253", (50.917678, -0.493221), None),
    },
    "gosport": {
        "gosport_holy_trinity": ("Holy Trinity Church", "w251494849", (50.793085, -1.11998), None),
    },
    "bognor-regis": {
        "bognor_norfolk_hotel": ("Royal Norfolk Hotel", "w137197985", (50.78151, -0.68024), None),
    },
    "fareham": {
        "fareham_cams_hall": ("Cams Hall", "w486354191", (50.848119, -1.164177), (-31, -13, 31, 23, 7.6)),
    },
    "crawley": {
        "crawley_worth_church": ("St Nicholas' Church, Worth", "w123189746", (51.1103, -0.1415), None),
    },
    "horsham": {
        "horsham_st_mary": ("St Mary's Church", "w122748316", (51.05978, -0.33117), None),
    },
    "reigate": {
        "reigate_priory": ("Reigate Priory", "w49286547", (51.23543, -0.20625), None),
        "reigate_heath_mill": ("Reigate Heath Windmill", "w549992529", (51.236159, -0.233236), (-6, -6.5, 8, 7.5, 7.4)),
    },
    "east-molesey": {
        "east_molesey_hampton_court": ("Hampton Court Palace", "r21104", (51.4034, -0.33765), (-124, -63, 94, 63.5, -8.5), "w519425546,w519425547"),
    },
    "guildford": {
        "guildford_cathedral": ("Guildford Cathedral", "w25219142", (51.241086, -0.589952), (-64, -24, 57, 24, -2.85)),
        "guildford_castle": ("Guildford Castle", "w35954768", (51.2342729, -0.5724184), (-9, -8.5, 9, 8.5, 11)),
    },
}


RUINS = {"east_molesey_hampton_court", "guildford_castle", "epsom_clock_tower", "reigate_heath_mill", "fareham_cams_hall", "hastings_castle", "hastings_net_huts", "farnborough_abbey", "odiham_castle", "pevensey_castle", "herstmonceux_castle", "lee_hovercraft", "highclere_castle", "bodiam_castle", "milford_hurst_castle", "milford_hurst_light", "hamble_netley_chapel", "beaulieu_palace", "farnham_castle", "hassocks_jill", "southampton_netley_abbey", "bishops_waltham_palace", "midhurst_cowdray", "steyning_bramber", "heathfield_gibraltar"}

# Other buildings stand inside the outline of these, and a click on one must open its own page.
HOLLOW = {"hastings_net_huts"}

# People can walk in between the pillars of these.
OPEN = {"chichester_cross", "godalming_pepperpot"}

# The way through a gate: its width and height, where it starts and ends in the model's own meters, about 1 m outside the walls, and how far the model turns.
GATES = {
    "southampton_bargate": [(3.3, 4.2, (1.9, -10.6), (1.9, 7.4), 0)],
    "rye_landgate": [(3.1, 4.0, (0, -3.9), (0, 3.4), 26)],
    "lewes_barbican": [(3.4, 5.0, (0, -4.6), (0, 4.4), 0), (3.6, 5.0, (0, 10.4), (0, 14.0), 0)],
    "east_molesey_hampton_court": [(3.6, 4.2, (-96.6, 0.1), (-80.4, 0.1), -8.5), (3.1, 4.0, (-36.2, 0.1), (-23.0, 0.1), -8.5), (2.9, 4.0, (-4.3, -13.6), (15.1, -13.6), -8.5), (2.1, 2.9, (27.0, -13.6), (36.4, -13.6), -8.5), (2.1, 2.9, (68.2, -13.6), (95.4, -13.6), -8.5)],
    "hailsham_gatehouse": [(3.5, 3.6, (-0.1, -3.8), (-0.1, 7.3), 55.7)],
}


def away(spot, at, turn):
    """The place on Earth of a point in a model."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [round(spot[0] + (at[0] * s + at[1] * c) / 111320, 7), round(spot[1] + (at[0] * c - at[1] * s) / (111320 * math.cos(math.radians(spot[0]))), 7)]


def ways(script, spot):
    """The ways through a gate, as the landmark command takes them."""
    return [", ".join(map(str, [w, h, *away(spot, a, turn), *away(spot, b, turn)])) for w, h, a, b, turn in GATES.get(script, [])]


def clear(folder, spot, block, own, ruin=False):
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
    # Broken walls look like trees in the scan, and so does a tower among trees.
    trees = np.fromfile(f"{folder}/trees.bin", "<i2").reshape(-1, 3)
    inside = shapely.contains_xy(area, trees[:, 0] / 2, trees[:, 1] / 2)
    if ruin:
        trees[~inside].tofile(f"{folder}/trees.bin")
    print("  took out", before - len(scene["parts"]) - len(scene["buildings"]), "blocks", f"and {inside.sum()} trees" if ruin else "", "inside it")


if __name__ == "__main__":
    town, only = sys.argv[1], sys.argv[2:]
    # FOLDER is a copy that goes to OpenCities, see scripts/simple.mjs.
    folder = os.environ.get("FOLDER") or f"{ROOT}/places/gb/{town}"
    for script, (name, id, spot, block, *others) in MODELS[town].items():
        if only and script not in only:
            continue
        # Our own first shape made of blocks would hide the model.
        shape = f"{folder}/buildings/{id}.json"
        if os.path.exists(shape) and "sections" in (old := json.load(open(shape))) and old["by"] == "maldoteth":
            for k in ("sections", "shapeSources", "notes"):
                old.pop(k, None)
            json.dump(old, open(shape, "w"), indent=2, ensure_ascii=False)
        with tempfile.TemporaryDirectory() as scratch:
            subprocess.run([sys.executable, f"{HERE}/{script}.py", f"{scratch}/model.glb"], check=True)
            subprocess.run(["node", "packages/opencities/bin/opencities.mjs", "landmark", folder, f"{scratch}/model.glb", "--building", id, "--name", name, "--by", "maldoteth",
                            "--source", f"https://github.com/maldoteth/world-walk/blob/main/tools/england/{script}.py", "--license", "MIT", f"--at={spot[0]},{spot[1]}",
                            *(["--replaces", others[0]] if others else []), *(["--hollow"] if script in HOLLOW else []), *(g for gate in ways(script, spot) for g in ("--gate", gate))], cwd=f"{ROOT}/.upstream", check=True)
        if script in OPEN:
            shape = next(f for f in glob.glob(f"{folder}/models/*.json") if json.load(open(f)).get("building") == id)
            text, scene = open(shape).read(), json.load(open(f"{folder}/scene.json"))
            open(shape, "w").write(text.replace('\n  "notes":', '\n  "open": true,\n  "notes":', 1))
            next(m for m in scene["models"] if m.get("id") == id)["open"] = True
            json.dump(scene, open(f"{folder}/scene.json", "w"), separators=(",", ":"), ensure_ascii=False)
        if os.path.exists(ground := f"{HERE}/{script}_ground.py"):
            subprocess.run([sys.executable, ground, folder], check=True)
        for one in block if isinstance(block, list) else [block] if block else []:
            clear(folder, spot, one, id, script in RUINS)
