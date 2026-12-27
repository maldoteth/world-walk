"""Paints the ground of a town that has no open aerial photo, from what is known about every spot, as OpenCities' near, mid and far photos.

    python3 paint.py ../../places/gb/brighton

- The laser scan says where walls, hedges, trees, parked cars, groynes and boats are, one meter at a time.
- The Sentinel-2 satellite says how green each 10 meters is, and the real color of fields, beaches and the sea floor.
- The open map says where the streets and buildings are.

What lies between, such as where exactly a lawn ends and a patio starts, is a likely guess.
"""
import json, math, os, sys
import numpy as np
import shapely
from PIL import Image, ImageDraw
from scipy import ndimage
import survey
from photos import save

# Clear summer days, by satellite square.
STORE = "/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs"
SCENES = {"north": "30/U/XC/2023/5/S2B_30UXC_20230526_0_L2A", "far west": "30/U/WB/2023/5/S2B_30UWB_20230526_0_L2A", "west": "30/U/XB/2023/5/S2B_30UXB_20230526_0_L2A", "middle": "30/U/YB/2022/6/S2A_30UYB_20220622_0_L2A", "east": "31/U/CS/2022/6/S2A_31UCS_20220622_0_L2A"}
SOURCE = {"name": "Copernicus Sentinel-2", "license": "Copernicus Sentinel data terms", "url": "https://dataspace.copernicus.eu", "used": "Colors of the ground. Contains modified Copernicus Sentinel data 2022 and 2023"}
SIZE = 3584


def satellite(center, half):
    """Color (0 to 1) and greenness (NDVI) around a town, and a reader for them at any spot in meters."""
    lat, lon = center
    path = f"{survey.CACHE}/sentinel-{lat}-{lon}.npz"
    if not os.path.exists(path):
        import rasterio
        from rasterio.warp import transform
        from rasterio.windows import Window
        n = int(half / 10) + 12
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
            out = {}
            for band in ("TCI", "B04", "B08"):
                with rasterio.open(f"{STORE}/{SCENES['north' if lat > 51.395 else 'far west' if lon < -1.52 else 'west' if lon < -0.08 else 'middle' if lon < 0.23 else 'east']}/{band}.tif") as f:
                    x, y = transform("EPSG:4326", f.crs, [lon, lon, lon + 0.01], [lat, lat + 0.01, lat])
                    r, c = f.index(x[0], y[0])
                    out[band] = f.read(window=Window(c - n, r - n, 2 * n, 2 * n), boundless=True)
                    west, north = f.transform * (c - n, r - n)
            if (out["TCI"].max(0) == 0).mean() > 0.01:
                sys.exit("The satellite square doesn't cover this town. Add another one to SCENES.")
        # Satellite squares are turned a little against true north.
        k = 0.01 * survey.METERS
        kx = k * math.cos(math.radians(lat))
        turn = np.array([[(x[2] - x[0]) / kx, (x[1] - x[0]) / k], [(y[2] - y[0]) / kx, (y[1] - y[0]) / k]])
        np.savez(path, **out, west=west, north=north, x=x[0], y=y[0], turn=turn)
    d = np.load(path)
    red, near = d["B04"][0].astype(np.float32), d["B08"][0].astype(np.float32)
    green = (near - red) / (near + red + 1)
    color = np.moveaxis(d["TCI"], 0, -1).astype(np.float32) / 255
    turn = d["turn"]

    def read(X, Y):
        e, n = d["x"] + turn[0, 0] * X + turn[0, 1] * Y, d["y"] + turn[1, 0] * X + turn[1, 1] * Y
        at = [(float(d["north"]) - n) / 10 - 0.5, (e - float(d["west"])) / 10 - 0.5]
        get = lambda a: ndimage.map_coordinates(a, at, order=1, mode="nearest", output=np.float32)
        return np.stack([get(color[..., k]) for k in range(3)], -1), get(green)
    return read


def noise(half, cell, seed):
    """Soft random patches, the same in every photo of the town."""
    n = int(2 * half / cell) + 4
    a = np.random.default_rng(seed).random((n, n), np.float32)
    return lambda X, Y: ndimage.map_coordinates(a, [(half - Y) / cell + 1, (X + half) / cell + 1], order=1, mode="nearest", output=np.float32)


def picture(scene, scan, half, read, patches, wide, middle=(0, 0)):
    """One square photo, `wide` meters from its middle to its edges."""
    step = 2 * wide / SIZE
    at = (np.arange(SIZE, dtype=np.float32) + 0.5) * step - wide
    (mx, my), (X, Y) = middle, np.meshgrid(at + np.float32(middle[0]), -at + np.float32(middle[1]))
    pick = lambda a: a[(half - Y).astype(int).clip(0, 2 * half - 1), (X + half).astype(int).clip(0, 2 * half - 1)]
    ground = pick(scan["ground"])
    sea = ~np.isfinite(ground) | (ground < 0.4)
    up = np.nan_to_num(pick(scan["first"]) - ground).clip(0, 30).astype(np.float32)
    plants = np.nan_to_num(pick(scan["plants"])).astype(np.float32)
    spot = lambda ring: [((x / 2 - mx + wide) / step, (wide + my - y / 2) / step) for x, y in zip(ring[::2], ring[1::2])]
    near = lambda ring: min(abs(x - 2 * mx) for x in ring[::2]) < 2 * wide and min(abs(y - 2 * my) for y in ring[1::2]) < 2 * wide
    built, roofs = Image.new("L", (SIZE, SIZE)), Image.new("RGB", (SIZE, SIZE))
    ink, tint = ImageDraw.Draw(built), ImageDraw.Draw(roofs)
    for p in scene["parts"]:
        if near(p[10:]):
            ink.polygon(spot(p[10:]), fill=1)
            tint.polygon(spot(p[10:]), fill=p[7] or "#8a8278")
    for b in scene["buildings"]:
        if near(b[2:]):
            ink.polygon(spot(b[2:]), fill=1)
            tint.polygon(spot(b[2:]), fill="#8a8278")
    # Detailed models aren't among the map's blocks, but the scan saw them.
    solid = np.asarray(Image.fromarray(((up > 3) & (plants < 1)).astype(np.uint8)))
    solid = ndimage.binary_opening(solid, iterations=max(1, round(1.5 / step)))
    built = np.asarray(built) > 0
    other = solid & ~built
    built |= other
    street, walk, lawn = (Image.new("L", (SIZE, SIZE)) for _ in range(3))
    for r in scene["roads"]:
        if near(r[1:]):
            line = spot(r[1:])
            wide_road = r[0] / 2
            for to, more in ((walk, 3.4), (street, 0)):
                w = max(1, round((wide_road + more) / step))
                d = ImageDraw.Draw(to)
                d.line(line, fill=1, width=w, joint="curve")
                if w > 3:
                    for x, y in (line[0], line[-1]):
                        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=1)
    for g in scene["green"]:
        g = g if isinstance(g[0], (int, float)) else g[0]
        if near(g):
            ImageDraw.Draw(lawn).polygon(spot(g), fill=1)
    street, walk, lawn = (np.asarray(a) > 0 for a in (street, walk, lawn))

    c = lambda *v: np.array(v, np.float32)
    sky, ndvi = read(X, Y)
    big, mid, small = (p(X, Y) for p in patches)
    fine = np.random.default_rng(5).random((SIZE, SIZE), np.float32) - 0.5
    fine = ndimage.gaussian_filter(fine, 0.7) * 2
    # The satellite sees roofs and gardens together, so the roofs' share is taken out.
    quarter = lambda a, m: np.asarray(Image.fromarray(ndimage.gaussian_filter(a[::4, ::4].astype(np.float32), m / step / 4)).resize((SIZE, SIZE), Image.Resampling.BILINEAR))
    share = quarter(built, 8)
    leafy = np.clip((ndvi - 0.14) / 0.5, 0, 1)
    leafy = np.clip(leafy / np.maximum(1 - share * 0.65, 0.4), 0, 1)
    away = np.minimum(ndimage.distance_transform_edt(~walk[::2, ::2]) * step * 2, 24).astype(np.float32)
    away = np.asarray(Image.fromarray(away).resize((SIZE, SIZE), Image.Resampling.BILINEAR))
    likely = 0.42 * mid + 0.28 * small + 0.30 * away / 14
    grass = (likely > 0.86 - 0.72 * leafy) | (leafy > 0.93)
    grass |= lawn & (leafy > 0.25)
    grass &= ~walk

    # The satellite's own colors, as bright as a photo on the ground. They lead in the open, where 10 meters is fine enough.
    light = sky.mean(-1, keepdims=True)
    real = 255 * np.clip(sky, 0.01, 1) ** 0.62
    # Its greens are bluer than grass looks from close by, and its bare earth is redder.
    real *= 1 + np.clip(ndvi, 0, 0.8)[..., None] * c(0.14, -0.02, -0.26)
    gray = real.mean(-1, keepdims=True)
    real = gray + (real - gray) * np.clip(34 / np.maximum(np.ptp(real, axis=-1, keepdims=True), 1), 0.45, 1)
    open_land = np.clip(1 - quarter(built | walk, 22) * 4.5, 0, 1)[..., None]
    # Grass and shingle are rough. Paving and tarmac are nearly even.
    rough = np.where(grass, 1, np.where(walk, 0.3, 0.35 + 0.55 * open_land[..., 0]))
    texture = 1 + 0.14 * (big - 0.5) + rough * (0.16 * (small - 0.5) + 0.34 * fine)
    turf = c(118, 131, 76) * (0.86 + 0.3 * big[..., None]) + c(16, 6, -8) * (mid[..., None] - 0.5) * 2
    turf = turf * 0.62 + np.clip(real, 60, 190) * 0.38
    paved = c(143, 138, 130) + c(16, 12, 7) * (mid[..., None] - 0.5) * 2
    paved = paved * np.clip(0.75 + 0.5 * light / max(0.05, float(np.median(light))), 0.8, 1.16)
    out = np.where(grass[..., None], turf, paved)
    out = out * (1 - open_land) + real * open_land
    out[walk] = c(150, 147, 141)
    out[street] = c(116, 114, 112)
    out *= texture[..., None]
    # Joints and patches where the roads were dug up.
    out[street] *= (1 + 0.10 * (mid[street] > 0.72) - 0.08 * (small[street] < 0.2))[:, None]

    low = ~ndimage.binary_dilation(built, iterations=max(1, round(1.2 / step))) & (up > 0.25) & (up < 3)
    hedge = (plants > 0.4) & ~built
    out[hedge] = (c(92, 108, 58) * (0.8 + 0.45 * small[hedge] + 0.3 * fine[hedge])[:, None])
    wood = quarter(plants > 3, 2.5)[..., None]
    out = out * (1 - 0.28 * wood) + c(84, 98, 54) * 0.28 * wood
    # Cars and vans stand 1.2 to 2.4 meters tall on hard ground. Fences and garden walls are thinner.
    if step < 1.6:
        thing = low & ~hedge & (up > 1.0) & (up < 2.6)
        label, n = ndimage.label(thing)
        paint = np.array([[226, 226, 224], [58, 60, 64], [150, 153, 156], [186, 188, 190], [38, 48, 76], [122, 34, 32], [90, 92, 96], [236, 236, 234]], np.float32)
        rng, cars = np.random.default_rng(3), Image.new("P", (SIZE, SIZE))
        draw = ImageDraw.Draw(cars)
        sizes = np.bincount(label.ravel())
        for k, box in enumerate(ndimage.find_objects(label), 1):
            if not 4.5 < sizes[k] * step * step < 17:
                continue
            r, q = np.nonzero(label[box] == k)
            m = np.array([q.mean(), r.mean()])
            spread, way = np.linalg.eigh(np.cov(np.stack([q, r]) - m[:, None]) + np.eye(2) * 1e-3)
            long, thin = 3.46 * math.sqrt(spread[1]) * step, 3.46 * math.sqrt(spread[0]) * step
            m += (box[1].start, box[0].start)
            if not (3.0 < long < 6.6 and 1.3 < thin < 2.9) or grass[int(m[1]), int(m[0])] and rng.random() < 0.96:
                continue
            a, b = way[:, 1] * 2.15 / step, way[:, 0] * 0.88 / step
            color = 1 + int(rng.integers(0, len(paint)))
            draw.polygon([tuple(m + a * i + b * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=color)
            for t0, t1 in ((0.3, 0.52), (-0.72, -0.56)):
                draw.polygon([tuple(m + a * i + b * j * 0.82) for i, j in ((t0, -1), (t1, -1), (t1, 1), (t0, 1))], fill=len(paint) + 1)
        cars = np.asarray(cars)
        wall = thing & (cars == 0)
        out[wall] = out[wall] * 0.5 + c(134, 120, 104) * 0.5
        out[cars > 0] = np.concatenate([paint, [[48, 54, 60]]])[cars[cars > 0] - 1]
    # The sun from the south-east picks out every step, bank and wall.
    soft = np.where(built, 0, up.clip(0, 2.4)) + np.nan_to_num(ndimage.gaussian_filter(np.nan_to_num(ground, nan=0), 0.8 / step), nan=0)
    dy, dx = np.gradient(ndimage.gaussian_filter(soft.astype(np.float32), 0.5 / step), step)
    out *= np.clip(1 + 0.22 * (-dx * 0.7 + dy * 0.7), 0.72, 1.2)[..., None]
    out *= (1 - 0.10 * np.clip(quarter(built, 1.6) * 1.6, 0, 1) * ~built)[..., None]
    # Under the sea, and roofs, which take their light and dark from here.
    out[sea] = (np.clip(real, 0, 255) * c(1, 1, 1))[sea]
    roofs = np.array(roofs)
    roofs[other] = (150, 145, 136)
    out[built] = roofs[built] * (1 + 0.22 * (small[built] - 0.5) + 0.16 * fine[built])[:, None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    folder = sys.argv[1]
    place, scene = json.load(open(f"{folder}/place.json")), json.load(open(f"{folder}/scene.json"))
    half, scan = survey.grids(place["center"], place["reach"])
    read = satellite(place["center"], half * 1.02)
    patches = [noise(half * 1.05, cell, k) for k, cell in enumerate((38, 9, 2.6))]
    widths = [round(place["reach"] * k) for k in (0.2, 0.46, 1.05)]
    for label, wide, middle in zip(("near", "mid", "far"), widths, survey.spots(place)):
        if len(sys.argv) > 2 and label not in sys.argv[2:]:
            continue
        im = picture(scene, scan, half, read, patches, min(wide, half), middle)
        quality = save(im, f"{folder}/{label}.webp", {"near": 2.25e6, "mid": 2.2e6, "far": 1.8e6}[label])
        im.resize((1536, 1536), Image.Resampling.LANCZOS).save(f"{folder}/{label}-small.webp", quality=66, method=5)
        print(label, f"{2 * wide / SIZE:.2f} m a pixel,", os.path.getsize(f"{folder}/{label}.webp") // 1024, f"KB at quality {quality}", flush=True)
    place["photos"] = widths
    if SOURCE["name"] not in [s["name"] for s in place["sources"]]:
        place["sources"].append(SOURCE)
    json.dump(place, open(f"{folder}/place.json", "w"), indent=2, ensure_ascii=False)
