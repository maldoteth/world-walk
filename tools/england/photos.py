"""The open aerial photos of Hampshire and Surrey, laid under a town as OpenCities' near, mid and far photos.

OpenStreetMap UK serves both sets. They are read once, two at a time, and kept.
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


def write(folder, name, center, reach):
    widths = [round(reach * k) for k in (0.2, 0.46, 1.05)]
    for label, half in zip(("near", "mid", "far"), widths):
        rgb, z, count = photo(name, center, half, 3584)
        im = Image.fromarray(lit(rgb))
        im.save(f"{folder}/{label}.webp", quality=72, method=5)
        im.resize((1536, 1536), Image.Resampling.LANCZOS).save(f"{folder}/{label}-small.webp", quality=66, method=5)
        print(label, f"{2 * half / 3584:.2f} m a pixel, {count} tiles at {z},", os.path.getsize(f"{folder}/{label}.webp") // 1024, "KB", flush=True)
    return widths
