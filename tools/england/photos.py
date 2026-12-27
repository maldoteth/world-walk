"""The open aerial photos of Hampshire and Surrey, laid under a town as OpenCities' near, mid and far photos.

    python3 photos.py ../../places/gb/farnham surrey+hampshire

OpenStreetMap UK serves both sets. They are read once, a few at a time, and kept. A second set fills in where the first one ends, and beyond both the satellite does.
"""
import io, math, os, time, urllib.request, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from survey import AGENT, CACHE, METERS, spots

SETS = {
    "hampshire": {
        "url": "https://a.hampshire.aerial.openstreetmap.org.uk/layer/gb_hampshire_aerial_rgb/{z}/{x}/{y}.png",
        "source": {"name": "Hampshire County Council, aerial photography 2013", "license": "OGL-UK-3.0", "url": "http://hampshire.geodata.soton.ac.uk/", "used": "Photos of the ground and roof colors"},
    },
    "surrey": {
        "url": "https://a.surrey.aerial.openstreetmap.org.uk/layer/gb_surrey_aerial/{z}/{x}/{y}.png",
        "source": {"name": "Surrey County Council, Surrey Air Survey", "license": "ODbL-1.0", "url": "https://wiki.openstreetmap.org/wiki/Surrey_Air_Survey", "used": "Photos of the ground and roof colors"},
    },
}


# For fields and woods beyond the county, where no set reaches. `write` says when it was needed.
BEYOND = {"name": "Copernicus Sentinel-2", "license": "Copernicus Sentinel data terms", "url": "https://dataspace.copernicus.eu", "used": "Colors of the ground beyond the aerial photos. Contains modified Copernicus Sentinel data 2022 and 2023"}
filled = []


def tile(name, z, x, y):
    path = f"{CACHE}/aerial/{name}/{z}/{x}/{y}.png"
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        for k in range(4):
            try:
                data = urllib.request.urlopen(urllib.request.Request(SETS[name]["url"].format(z=z, x=x, y=y), headers=AGENT), timeout=40).read()
                open(path, "wb").write(data)
                break
            except Exception as e:
                time.sleep(2 + 4 * k)
        else:
            return None
    try:
        return np.asarray(Image.open(path).convert("RGB"))
    except Exception:
        return None


def photo(name, center, half, size, middle=(0, 0)):
    """One square photo, `half` meters from its middle to its edges, in the map's own flat coordinates."""
    lat0, lon0 = center
    kx = METERS * math.cos(math.radians(lat0))
    z = min(19, max(12, math.ceil(math.log2(40075016.686 * math.cos(math.radians(lat0)) / 256 / (2 * half / size)) - 0.15)))
    n = 2**z * 256
    at = (np.arange(size) + 0.5) / size * 2 - 1
    lon, lat = lon0 + (at * half + middle[0]) / kx, lat0 + (-at * half + middle[1]) / METERS
    px = (lon + 180) / 360 * n - 0.5
    py = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n - 0.5
    x0, x1, y0, y1 = (int(v // 256) for v in (px[0], px[-1] + 1, py[0], py[-1] + 1))
    big, spots = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256, 3), np.uint8), [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    with ThreadPoolExecutor(3) as crew:
        for (x, y), t in zip(spots, crew.map(lambda s: tile(name, z, *s), spots)):
            if t is not None:
                big[(y - y0) * 256 : (y - y0 + 1) * 256, (x - x0) * 256 : (x - x0 + 1) * 256] = t
    # Shrinks first when the tiles are sharper than the photo, so nothing shimmers.
    out = Image.fromarray(big).transform((size, size), Image.Transform.EXTENT, (px[0] - x0 * 256 + 0.5, py[0] - y0 * 256 + 0.5, px[-1] - x0 * 256 + 0.5, py[-1] - y0 * 256 + 0.5), Image.Resampling.BICUBIC)
    return np.asarray(out), z, len(spots)


def even(rgb, half, roads, middle=(0, 0)):
    """Evens out sheets that were scanned differently, such as the blue-green ones in the east of Surrey.

    Tarmac is gray and deep shade is nearly so, everywhere. So each area's roads and darkest spots say how far its colors are off.
    """
    c, size = rgb.astype(np.float32), rgb.shape[0]
    step = 2 * half / size
    side = max(8, round(36 / step))
    n = size // side
    blocks = lambda a: a[: n * side, : n * side].reshape(n, side, n, side, -1).swapaxes(1, 2).reshape(n, n, side * side, -1)
    smooth = lambda a: ndimage.gaussian_filter(a, 1.1, mode="nearest")
    spread = lambda v, w: np.stack([smooth(v[..., k] * w) / smooth(w) for k in range(3)], -1)
    # A shadow under a tree is a little green.
    low = np.percentile(blocks(c)[:, :, ::3], 6, axis=2)
    dark = np.array([-5, 0, -7]) - (low - low[..., 1:2])
    sure = np.clip((80 - low.mean(-1)) / 25, 0, 1) + 1e-4
    dark = spread(dark, sure)
    drawn = Image.new("L", (size, size))
    pen = ImageDraw.Draw(drawn)
    for r in roads:
        q = np.asarray(r[1:], float).reshape(-1, 2) / 2 - middle
        if r[0] > 4:
            pen.line([((x + half) / step, (half - y) / step) for x, y in q], fill=1, width=max(1, round(3 / step)))
    # Cars, lines and trees over the road are left out by taking the middle value.
    on = blocks(np.asarray(drawn)[..., None])[..., 0] > 0
    here = np.where(on[..., None], blocks(c), np.nan)
    many = on.sum(-1) * step * step
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        middle = np.nan_to_num(np.nanmedian(here, 2))
    light = middle.mean(-1)
    tar = np.array([3, 0, -4]) - (middle - middle[..., 1:2])
    known = np.clip(many / 120, 0, 1) * (light > 45) + 1e-4
    tar = spread(tar, known)
    trust = np.clip(smooth(known) * 3, 0, 1)[..., None]
    fix = np.stack([dark, 0.3 * dark * (1 - trust) + tar * trust]).clip(-45, 45)
    print("  uneven by", np.abs(fix).mean((1, 2)).round(1).tolist(), flush=True)
    at = np.meshgrid(*[(np.arange(size) + 0.5) / side - 0.5] * 2, indexing="ij")
    l = c.mean(-1)
    up, fade = np.clip((l - 45) / 65, 0, 1), np.clip((225 - l) / 100, 0, 1)
    for k in (0, 2):
        a, b = (ndimage.map_coordinates(f[..., k].astype(np.float32), at, order=1, mode="nearest") for f in fix)
        c[..., k] += fade * (a * (1 - up) + b * up)
    return np.clip(c, 0, 255).astype(np.uint8)


def balanced(rgb):
    """Every survey has its own tint, so gray surfaces such as roads and flat roofs are brought to the same warm gray."""
    c = rgb[::4, ::4].reshape(-1, 3).astype(np.float32)
    l = c.mean(1)
    gray = c[(l > 90) & (l < 200) & (np.ptp(c, axis=1) < l * 0.16)]
    if len(gray) < 2000:
        return rgb
    gain = np.array([1.045, 1, 0.87]) / np.median(gray / gray[:, 1:2], 0)
    gain = np.clip(gain / gain.mean(), 0.9, 1.1)
    print("  tint", gain.round(3), flush=True)
    return np.clip(rgb * gain.astype(np.float32), 0, 255).astype(np.uint8)


def lit(rgb):
    """Lifts the deep shade under trees and beside walls, and holds back white roofs, as OpenCities does for its other aerial photos."""
    c = rgb.astype(np.float32)
    # Sunlight can't reach a shadow, so the blue sky colors it. The map draws shadows of its own, so these are lit up again as far as they can be.
    l = c.mean(-1)
    shade = np.clip((105 - l) / 45, 0, 1) * np.clip((c[..., 2] - c[..., 0] + 6) / 22, 0, 1)
    shade = ndimage.gaussian_filter(shade, 1.2)[..., None]
    c *= 1 + shade * np.array([1.3, 0.74, 0.34], np.float32)
    l = c.mean(-1, keepdims=True)
    to = np.interp(l, [0, 30, 90, 170, 255], [30, 58, 116, 194, 236])
    own = np.clip((l - 12) / 50, 0.35, 1)
    warm = np.array([1.05, 1.0, 0.92], np.float32)
    return np.clip(to * (own * c / np.maximum(l, 1) + 1 - own) * warm, 0, 255).astype(np.uint8)


def clear(rgb):
    """Takes the haze off sheets from a misty morning, where even the darkest trees are pale."""
    low, high = (np.percentile(rgb[::5, ::5].reshape(-1, 3), q, axis=0) for q in (2, 97))
    if low.mean() < 82:
        return rgb
    gain = min(1.4, 150 / (high.mean() - low.mean()))
    print("  hazy, darkest at", low.round().tolist(), "so contrast grows by", round(gain, 2), flush=True)
    return np.clip((rgb.astype(np.float32) - low) * gain + np.array([70, 71, 50]), 0, 255).astype(np.uint8)


def blank(rgb):
    """Where a photo has nothing: large areas of pure black or white, out at sea or beyond the county."""
    none = (rgb.max(-1) < 14) | (rgb.min(-1) > 249)
    return ndimage.binary_dilation(ndimage.binary_opening(none, iterations=6), iterations=9)


def joined(names, center, half, size, wide=0, middle=(0, 0)):
    """A photo from the first set, with gaps filled from the next ones and then from the closest color, such as the sea's."""
    rgb, z, count = photo(names[0], center, half, size, middle)
    gap = blank(rgb)
    for name in names[1:]:
        if gap.mean() < 0.002:
            break
        more, _, n = photo(name, center, half, size, middle)
        have, count = ~blank(more), count + n
        both = have & ~gap
        if both.mean() > 0.02:
            a, b = rgb[both].astype(np.float32), more[both].astype(np.float32)
            more = np.clip((more - b.mean(0)) * (a.std(0) / b.std(0)) + a.mean(0), 0, 255)
        soft = ndimage.gaussian_filter((gap & have).astype(np.float32), 4)[..., None]
        soft[gap & have] = 1
        soft[~have] = 0
        rgb = (rgb * (1 - soft) + more * soft).astype(np.uint8)
        gap &= ~have
    if gap.mean() > 0.01:
        # The satellite sees 10 meters at a time, which is enough for fields and woods beyond the county.
        from paint import satellite
        filled.append(center)
        few = size // 8
        at = ((np.arange(few) + 0.5) / few * 2 - 1) * half
        sky = satellite(center, wide or half)(*np.meshgrid(at + middle[0], -at + middle[1]))[0] * 255
        seen, own = ~gap[::8, ::8][:few, :few], rgb[::8, ::8][:few, :few].astype(np.float32)
        if seen.mean() > 0.02:
            sky = (sky - sky[seen].mean(0)) * (own[seen].std(0) / sky[seen].std(0)) * 0.8 + own[seen].mean(0)
        sky = np.asarray(Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).resize((size, size), Image.Resampling.BICUBIC))
        soft = np.maximum(ndimage.gaussian_filter(gap.astype(np.float32), 6), gap)[..., None]
        rgb, gap = (rgb * (1 - soft) + sky * soft).astype(np.uint8), np.zeros_like(gap)
    if gap.any():
        small = 8
        g = gap[::small, ::small]
        near = ndimage.distance_transform_edt(ndimage.binary_dilation(g, iterations=2), return_distances=False, return_indices=True)
        fill = np.stack([ndimage.gaussian_filter(rgb[::small, ::small, k].astype(np.float32)[tuple(near)], 12) for k in range(3)], -1)
        fill = np.asarray(Image.fromarray(fill.astype(np.uint8)).resize((size, size), Image.Resampling.BILINEAR))
        rgb = np.where(gap[..., None], fill, rgb).astype(np.uint8)
    return rgb, z, count


def save(im, path, most):
    """Saves a photo at the best quality that keeps its file under `most` bytes. A town has 10 MB to open with, and its map needs about 3 of them."""
    for quality in (72, 64, 56, 48, 40):
        im.save(path, quality=quality, method=5)
        if os.path.getsize(path) <= most:
            break
    return quality


def write(folder, names, center, reach, roads, middles):
    widths = [round(reach * k) for k in (0.2, 0.46, 1.05)]
    for label, half, middle in zip(("near", "mid", "far"), widths, middles):
        rgb, z, count = joined(names.split("+"), center, half, 3584, widths[2], middle)
        im = Image.fromarray(clear(balanced(lit(even(rgb, half, roads, middle)))))
        quality = save(im, f"{folder}/{label}.webp", {"near": 2.25e6, "mid": 2.4e6, "far": 1.95e6}[label])
        im.resize((1536, 1536), Image.Resampling.LANCZOS).save(f"{folder}/{label}-small.webp", quality=66, method=5)
        print(label, f"{2 * half / 3584:.2f} m a pixel, {count} tiles at {z},", os.path.getsize(f"{folder}/{label}.webp") // 1024, f"KB at quality {quality}", flush=True)
    return widths


if __name__ == "__main__":
    import json, sys
    file = f"{sys.argv[1]}/place.json"
    place = json.load(open(file))
    place["photos"] = write(sys.argv[1], sys.argv[2], place["center"], place["reach"], json.load(open(f"{sys.argv[1]}/scene.json"))["roads"], spots(place))
    if filled and not any(s["name"] == BEYOND["name"] for s in place["sources"]):
        last = max((k for k, s in enumerate(place["sources"]) if s["used"].startswith("Photos of the ground")), default=len(place["sources"]) - 1)
        place["sources"].insert(last + 1, BEYOND)
    json.dump(place, open(file, "w"), indent=2, ensure_ascii=False)
