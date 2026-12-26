"""The open aerial photos of Hampshire and Surrey, laid under a town as OpenCities' near, mid and far photos.

    python3 photos.py ../../places/gb/farnham surrey+hampshire

OpenStreetMap UK serves both sets. They are read once, a few at a time, and kept. A second set fills in where the first one ends.
"""
import io, math, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage
from survey import AGENT, CACHE, METERS

SETS = {
    "hampshire": {
        "url": "https://a.hampshire.aerial.openstreetmap.org.uk/layer/gb_hampshire_aerial_rgb/{z}/{x}/{y}.png",
        "source": {"name": "Hampshire County Council, aerial photography 2013", "license": "OGL-UK-3.0", "url": "https://wiki.openstreetmap.org/wiki/Hampshire", "used": "Photos of the ground and roof colors"},
    },
    "surrey": {
        "url": "https://a.surrey.aerial.openstreetmap.org.uk/layer/gb_surrey_aerial/{z}/{x}/{y}.png",
        "source": {"name": "Surrey County Council, Surrey Air Survey", "license": "ODbL-1.0", "url": "https://wiki.openstreetmap.org/wiki/Surrey_Air_Survey", "used": "Photos of the ground and roof colors"},
    },
}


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


def blank(rgb):
    """Where a photo has nothing: large areas of pure black or white, out at sea or beyond the county."""
    none = (rgb.max(-1) < 4) | (rgb.min(-1) > 249)
    return ndimage.binary_dilation(ndimage.binary_opening(none, iterations=6), iterations=9)


def joined(names, center, half, size):
    """A photo from the first set, with gaps filled from the next ones and then from the closest color, such as the sea's."""
    rgb, z, count = photo(names[0], center, half, size)
    gap = blank(rgb)
    for name in names[1:]:
        if gap.mean() < 0.002:
            break
        more, _, n = photo(name, center, half, size)
        have, count = ~blank(more), count + n
        both = have & ~gap
        if both.sum() > 5000:
            a, b = rgb[both].astype(np.float32), more[both].astype(np.float32)
            more = np.clip((more - b.mean(0)) * (a.std(0) / b.std(0)) + a.mean(0), 0, 255)
        soft = ndimage.gaussian_filter((gap & have).astype(np.float32), 4)[..., None]
        soft[gap & have] = 1
        soft[~have] = 0
        rgb = (rgb * (1 - soft) + more * soft).astype(np.uint8)
        gap &= ~have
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


def write(folder, names, center, reach):
    widths = [round(reach * k) for k in (0.2, 0.46, 1.05)]
    for label, half in zip(("near", "mid", "far"), widths):
        rgb, z, count = joined(names.split("+"), center, half, 3584)
        im = Image.fromarray(balanced(lit(rgb)))
        quality = save(im, f"{folder}/{label}.webp", {"near": 2.25e6, "mid": 2.4e6, "far": 1.95e6}[label])
        im.resize((1536, 1536), Image.Resampling.LANCZOS).save(f"{folder}/{label}-small.webp", quality=66, method=5)
        print(label, f"{2 * half / 3584:.2f} m a pixel, {count} tiles at {z},", os.path.getsize(f"{folder}/{label}.webp") // 1024, f"KB at quality {quality}", flush=True)
    return widths


if __name__ == "__main__":
    import json, sys
    file = f"{sys.argv[1]}/place.json"
    place = json.load(open(file))
    place["photos"] = write(sys.argv[1], sys.argv[2], place["center"], place["reach"])
    json.dump(place, open(file, "w"), indent=2, ensure_ascii=False)
