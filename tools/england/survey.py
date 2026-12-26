"""The Environment Agency's laser scan of England, as grids of one meter around a town's center.

The National LIDAR Programme flew all of England from 2016 on, and shares it under the Open Government Licence. Its bulk download has files of 5 km,
and its fair use policy asks automatic readers to stay under 10 requests a minute, so files are fetched one at a time with a pause.
"""
import http.client, io, json, logging, math, os, time, urllib.error, urllib.request, zipfile
import numpy as np
from convertbng.cutil import convert_to_osgb36

logging.getLogger("tifffile").setLevel(logging.CRITICAL)
CACHE = os.environ.get("SURVEY", "/tmp/lidar")
STORE = "https://environment.data.gov.uk/tiles/collections/survey"
METERS = 111320
# The first one that can be read wins. The composite is older scans pieced together, and stands in where a file is missing or has a hole.
KINDS = {
    "first": ["national_lidar_programme_first_return_dsm", "lidar_composite_first_return_dsm"],
    "last": ["national_lidar_programme_dsm", "lidar_composite_last_return_dsm"],
    "ground": ["national_lidar_programme_dtm", "lidar_composite_dtm"],
    "plants": ["national_lidar_programme_vom"],
}
SOURCE = {"name": "Environment Agency, National LIDAR Programme", "license": "OGL-UK-3.0", "url": "https://www.data.gov.uk/dataset/f0db0249-f17b-4036-9e65-309148c97ce4/national-lidar-programme", "used": "Heights of the ground, roofs, chimneys and trees. Contains public sector information licensed under the Open Government Licence v3.0"}
AGENT = {"User-Agent": "opencities-builder"}


def grid_of(lat, lon):
    e, n = convert_to_osgb36(np.atleast_1d(np.asarray(lon, float)), np.atleast_1d(np.asarray(lat, float)))
    return np.asarray(e), np.asarray(n)


def files_for(center, half):
    """What the store has for a square: {(product, tile): newest year}."""
    lat, lon = center
    dy, dx = half / METERS, half / (METERS * np.cos(np.radians(lat)))
    ring = [[lon - dx, lat - dy], [lon + dx, lat - dy], [lon + dx, lat + dy], [lon - dx, lat + dy], [lon - dx, lat - dy]]
    ask = urllib.request.Request(f"{STORE}/search", json.dumps({"type": "Polygon", "coordinates": [ring]}).encode(), {"Content-Type": "application/geo+json", **AGENT})
    found = {}
    for r in json.load(urllib.request.urlopen(ask, timeout=60))["results"]:
        k = (r["product"]["id"], r["tile"]["id"])
        if r["resolution"]["id"] == "1" and k[0] in sum(KINDS.values(), []):
            found[k] = max(found.get(k, ""), r["year"]["id"])
    return found


def fetch(product, year, tile):
    path = f"{CACHE}/{product}-{year}-{tile}.zip"
    if not os.path.exists(path):
        for _ in range(3):
            try:
                data = urllib.request.urlopen(urllib.request.Request(f"{STORE}/{product}/{year}/1/{tile}", headers=AGENT), timeout=500).read()
                open(path + ".part", "wb").write(data)
                os.rename(path + ".part", path)
                break
            except urllib.error.HTTPError as e:
                print("  ", product, tile, e.code, flush=True)
                if e.code == 404:
                    break
                time.sleep(40)
            except (http.client.HTTPException, OSError) as e:
                print("  ", product, tile, "was cut off", type(e).__name__, flush=True)
                time.sleep(30)
        time.sleep(7)
    return path if os.path.exists(path) else None


def read(path):
    """A file's heights with its west and north edge on the National Grid."""
    import tifffile
    z = zipfile.ZipFile(path)
    tif = next((n for n in z.namelist() if n.lower().endswith((".tif", ".tiff"))), None)
    if not tif:
        return None
    data = z.read(tif)
    # The store holds a few files that are nothing but zeros.
    if not data[:4].strip(b"\0"):
        print("  ", os.path.basename(path), "is blank", flush=True)
        return None
    with tifffile.TiffFile(io.BytesIO(data)) as t:
        page = t.pages[0]
        a, tie, step = page.asarray(), page.tags["ModelTiepointTag"].value, page.tags["ModelPixelScaleTag"].value
    a = a.astype(np.float32)
    a[(a < -100) | (a > 5000)] = np.nan
    return a, tie[3] - tie[0] * step[0], tie[4] + tie[1] * step[1], step[0]


def plants(g):
    """The plant heights, with the files that the store lacks worked out from the other scans: trees let some of the light through and have rough tops, roofs do neither."""
    from scipy import ndimage
    p = g["plants"]
    p[p > 80] = np.nan
    # A few files hold trees of 40 m where the scan itself saw 7, so no tree is taller than what the scan saw.
    seen = g["first"] - g["ground"]
    np.copyto(p, np.maximum(seen, 0), where=np.nan_to_num(p - seen) > 2.5)
    if (gap := np.isnan(p)).mean() < 0.003:
        return
    first, ground = np.nan_to_num(g["first"]), np.nan_to_num(g["ground"])
    tall = first - ground
    through = ndimage.uniform_filter(np.nan_to_num(g["first"] - g["last"]).clip(0, 8), 5)
    rough = ndimage.uniform_filter(np.abs(first - ndimage.median_filter(first, 3)).clip(0, 3), 5)
    tree = (tall > 2) & (tall < 45) & ((through > 0.7) | (rough > 0.45)) & ~np.isnan(g["first"]) & ~np.isnan(g["ground"])
    p[gap] = np.where(ndimage.binary_opening(tree), tall, 0)[gap]


def grids(center, reach):
    """Every kind of height on one local grid: one meter a cell, rows from the north, in the map's own flat coordinates."""
    half = round(reach * 1.05)
    n, (lat0, lon0) = half * 2, center
    kept = f"{CACHE}/grid-{lat0}-{lon0}-{half}.npz"
    if os.path.exists(kept):
        g = dict(np.load(kept))
        plants(g)
        return half, g
    # The two grids differ by a slow curve, so a spot every 100 m and straight lines between are right to a few millimeters.
    knots = np.linspace(-half, half, int(2 * half / 100) + 2)
    x, y = np.meshgrid(knots, knots[::-1])
    e, nn = grid_of((lat0 + y / METERS).ravel(), (lon0 + x / (METERS * np.cos(np.radians(lat0)))).ravel())
    from scipy.interpolate import RegularGridInterpolator as Lines
    mid = (np.arange(n) + 0.5 - half).astype(np.float32)
    rows = lambda v: np.concatenate([Lines((-knots[::-1], knots), v.reshape(x.shape))(np.stack(np.meshgrid(mid[r : r + 1000], mid, indexing="ij"), -1).reshape(-1, 2)).reshape(-1, n).astype(np.float32) for r in range(0, n, 1000)])
    E, N = rows(e), rows(nn)
    found, out = files_for(center, half), {}
    for kind, products in KINDS.items():
        to, tiles = np.full((n, n), np.nan, np.float32), sorted({t for p, t in found if p in products})
        for tile in tiles:
            for p in products:
                if (p, tile) not in found or not (f := fetch(p, found[p, tile], tile)) or not (got := read(f)):
                    continue
                a, west, north, step = got
                i, j = ((E - west) / step).astype(np.int32), ((north - N) / step).astype(np.int32)
                own = (E >= west) & (N <= north) & (i < a.shape[1]) & (j < a.shape[0])
                ok = own & np.isnan(to)
                to[ok] = a[j[ok], i[ok]]
                # The end of Hurst Spit, with its castle, is missing from the new scan and there in the older ones.
                if np.isnan(to[own]).mean() < 0.02:
                    break
        out[kind] = to
        print(kind, f"{np.isnan(to).mean():.1%} empty", np.nanmin(to), np.nanmax(to), flush=True)
    np.savez(kept, **out)
    plants(out)
    return half, out


def middles(place):
    """The middles of the near, mid and far photos, in meters east and north of the town's own middle."""
    (lat, lon), at = place["center"], place.get("photoSpots", {})
    return [((at[n][1] - lon) * METERS * math.cos(math.radians(lat)), (at[n][0] - lat) * METERS) if n in at else (0.0, 0.0) for n in ("near", "mid", "far")]


def spots(place):
    """Puts the two sharper photos over the shops where people start, if those are far from the town's middle."""
    (lat, lon), widths, walk = place["center"], [round(place["reach"] * k) for k in (0.2, 0.46, 1.05)], place.get("walk")
    place.pop("photoSpots", None)
    if walk:
        across = METERS * math.cos(math.radians(lat))
        x, y = (walk["at"][1] - lon) * across, (walk["at"][0] - lat) * METERS
        for name, half in zip(("near", "mid"), widths):
            if math.hypot(x, y) > 0.4 * half:
                a, b = (max(half - widths[2], min(widths[2] - half, v)) for v in (x, y))
                place.setdefault("photoSpots", {})[name] = [round(lat + b / METERS, 6), round(lon + a / across, 6)]
    return middles(place)
