"""Rebuilds a town's roofs, heights, ground and trees from the laser scan, and its colors from the aerial photo.

    python3 town.py ../../places/gb/winchester hampshire
    python3 town.py ../../places/gb/brighton scan        (no open photo yet, so roofs get usual colors)
"""
import json, math, os, pickle, sys, time
from multiprocessing import Pool
import numpy as np
import shapely
import shapely.affinity
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import Polygon
import photos, steeples, survey
from roofs import FLAT, GABLE, HIP, SLOPE, Finder, cut, longest, rows_of

STEP = 16  # Meters between the ground's heights.
MOST = 42000  # Buildings in one town.
STACKS = 24000  # Chimneys in one town. A big town keeps those nearest its center, so it still opens within 10 MB.
G = {}


def outlines(scene):
    """Every building's whole outline by its map id, in meters."""
    own, seen, stay = {}, {}, []
    for id, _, *r in scene["buildings"]:
        own[id] = (Polygon(np.array(r, float).reshape(-1, 2) / 2), _)
    for p in scene["parts"]:
        seen.setdefault(p[9], []).append(p)
    for id, rows in seen.items():
        # Volunteers have already modeled some landmarks part by part, which says more than a scan from above can.
        if len(rows) > 9 and any(p[1] > 0 for p in rows):
            stay += rows
            continue
        whole = shapely.union_all([Polygon(np.array(p[10:], float).reshape(-1, 2) / 2).buffer(0.05) for p in rows]).buffer(-0.05)
        if whole.geom_type == "Polygon" and whole.area > 20:
            own[id] = (Polygon(whole.exterior).simplify(0.1), max(p[0] for p in rows))
        else:
            stay += rows
    return own, {"tints": {id: (rows[0][6], rows[0][7], rows[0][5]) for id, rows in seen.items()}, "stay": stay}


def settle(polys):
    """How far to move one group of touching outlines so they stand where the scan saw walls. Volunteers draw from slanted photos, so many are 1 to 3 m off."""
    half, scan = G["half"], G["scan"]
    whole = shapely.union_all([p if p.is_valid else p.buffer(0) for p in polys])
    x0, y0, x1, y1 = whole.bounds
    if max(abs(x0), abs(y0), abs(x1), abs(y1)) > half - 12:
        return 0.0, 0.0
    step = max(1.0, math.sqrt((x1 - x0) * (y1 - y0) / 6000))
    X, Y = np.meshgrid(np.arange(x0 - 3, x1 + 3, step), np.arange(y0 - 3, y1 + 3, step))
    X, Y = X.ravel(), Y.ravel()
    inner, outer = shapely.contains_xy(whole.buffer(-0.3), X, Y), shapely.contains_xy(whole.buffer(2.2).difference(whole.buffer(0.4)), X, Y)
    if inner.sum() < 8 or outer.sum() < 8:
        return 0.0, 0.0
    c0, r0 = int(x0 + half) - 10, int(half - y1) - 10
    c1, r1 = int(x1 + half) + 11, int(half - y0) + 11
    h = np.nan_to_num(scan["last"][r0:r1, c0:c1] - scan["ground"][r0:r1, c0:c1]).clip(0, 6)
    h[np.nan_to_num(scan["plants"][r0:r1, c0:c1]) > 1] = 1.5  # Trees say nothing either way.
    def score(dx, dy):
        at = lambda k: ndimage.map_coordinates(h, [half - Y[k] - dy - r0 - 0.5, X[k] + dx + half - c0 - 0.5], order=1, mode="nearest").mean()
        return at(inner) - at(outer) - 0.09 * math.hypot(dx, dy)
    best = max((score(dx, dy), dx, dy) for dx in range(-4, 5) for dy in range(-4, 5) if dx * dx + dy * dy <= 17)
    best = max([best] + [(score(best[1] + a, best[2] + b), best[1] + a, best[2] + b) for a in (-0.5, 0, 0.5) for b in (-0.5, 0, 0.5) if a or b])
    return (best[1], best[2]) if best[0] > score(0, 0) + 0.12 else (0.0, 0.0)


def groups(own):
    """Outlines that touch, together."""
    ids = list(own)
    tree = shapely.STRtree([own[i][0] for i in ids])
    a, b = tree.query([own[i][0].buffer(0.15) for i in ids], predicate="intersects")
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, label = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(ids),) * 2))
    out = {}
    for i, l in zip(ids, label):
        out.setdefault(l, []).append(i)
    return list(out.values())


def unmapped(own):
    """Houses that the scan saw and nobody has mapped yet: spots well above the ground that are smooth, solid and not plants, squared off along their own walls."""
    from PIL import ImageDraw
    half, scan = G["half"], G["scan"]
    n = 2 * half
    h = np.nan_to_num(scan["last"] - scan["ground"])
    drawn = Image.new("L", (n, n))
    pen = ImageDraw.Draw(drawn)
    for p in own:
        pen.polygon([(x + half, half - y) for x, y in p.buffer(1.2).exterior.coords] if p.buffer(1.2).geom_type == "Polygon" else [(0, 0), (1, 0), (0, 1)], fill=1)
    # A roof is a plane, so its height bends little from cell to cell. A crown bends everywhere, and lets some light through to a lower echo.
    bend = ndimage.uniform_filter(np.abs(ndimage.laplace(np.nan_to_num(scan["last"]))).clip(0, 6), 3)
    through = ndimage.uniform_filter((np.nan_to_num(scan["first"] - scan["last"]) > 0.7).astype(np.float32), 3)
    up = (h > 2.1) & (h < 40) & (np.nan_to_num(scan["plants"]) < 1.2) & (np.asarray(drawn) == 0)
    solid = ndimage.binary_opening(up & (through < 0.45), np.ones((3, 3)))
    label, count = ndimage.label(solid)
    out = []
    for k, box in enumerate(ndimage.find_objects(label), 1):
        r, c = box
        m = np.pad(label[box] == k, 3)
        size = m.sum()
        if size < 24 or min(r.start, c.start) < 5 or max(r.stop, c.stop) > n - 5 or np.median(bend[box][label[box] == k]) > 2.6:
            continue
        rr, cc = np.nonzero(m)
        X, Y = cc + c.start - 3 + 0.5 - half, half - (rr + r.start - 3) - 0.5
        # The turn that makes its edges sharpest is the way its walls run.
        def tight(a):
            u, v = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)
            return np.ptp(np.quantile(u, (0.01, 0.99))) * np.ptp(np.quantile(v, (0.01, 0.99)))
        a = min(np.radians(np.arange(0, 90, 3)), key=tight)
        co, si = math.cos(a), math.sin(a)
        u, v = X * co + Y * si, Y * co - X * si
        U, V = np.meshgrid(np.arange(u.min() - 3, u.max() + 4), np.arange(v.min() - 3, v.max() + 4))
        gx, gy = U * co - V * si, U * si + V * co
        z = ndimage.map_coordinates(m.astype(np.float32), [half - gy - 0.5 - r.start + 3, gx + half - 0.5 - c.start + 3], order=1) > 0.5
        z = ndimage.binary_opening(ndimage.binary_closing(z, np.ones((3, 3))), np.ones((4, 4)))
        parts, many = ndimage.label(z)
        for q in range(1, many + 1):
            jj, ii = np.nonzero(parts == q)
            if len(jj) < 24:
                continue
            shape = shapely.union_all(shapely.box(U[0, ii] - 0.5, V[jj, 0] - 0.5, U[0, ii] + 0.5, V[jj, 0] + 0.5))
            if shape.geom_type != "Polygon":
                continue
            whole = shapely.box(*shape.bounds)
            shape = whole if shape.area > 0.86 * whole.area else Polygon(shape.exterior).simplify(0.05)
            if shape.area < 0.45 * whole.area and len(shape.exterior.coords) > 14:
                continue  # Ragged, so more likely a hedge or a pile than a house.
            ring = np.asarray(shape.exterior.coords)[:-1]
            out.append(Polygon(np.stack([ring[:, 0] * co - ring[:, 1] * si, ring[:, 0] * si + ring[:, 1] * co], 1)))
    return out


def moved(ids_polys):
    ids, polys = ids_polys
    dx, dy = settle(polys)
    return [(i, dx, dy) for i in ids]


def hills(ground, half):
    """The bare ground every few meters, as OpenCities stores it, and a reader for heights between them."""
    across = 2 * math.ceil(half / STEP) + 1
    at = np.linspace(-half, half, across)
    soft = ndimage.gaussian_filter(np.nan_to_num(ground, nan=float(np.nanmedian(ground))), STEP / 4)
    X, Y = np.meshgrid(at, at)
    z = ndimage.map_coordinates(soft, [(Y + half - 0.5).clip(0, 2 * half - 1), (X + half - 0.5).clip(0, 2 * half - 1)], order=1)
    low = round(float(z.min()), 1)
    dm = np.round((z - low) * 10).astype(int).ravel()
    return {"half": half, "across": across, "low": low, "steps": [int(dm[0]), *np.diff(dm).tolist()]}, dm.reshape(across, across) / 10


def under(up, half, x, y):
    """The drawn ground, on the same two triangles a cell that the viewer uses. Meters above the map's zero."""
    n = up.shape[0]
    cell = 2 * half / (n - 1)
    c, r = np.clip((x + half) / cell, 0, n - 1.001), np.clip((half - y) / cell, 0, n - 1.001)
    i, j = c.astype(int), r.astype(int)
    u, v = c - i, r - j
    a, b, d, e = up[j, i], up[j, i + 1], up[j + 1, i], up[j + 1, i + 1]
    return np.where(u + v <= 1, a + (b - a) * u + (d - a) * v, e + (d - e) * (1 - u) + (b - e) * (1 - v))


def axes(ring):
    """The directions along and across an outline, the way the viewer picks them."""
    d = np.roll(ring, -1, 0) - ring
    l = np.hypot(*d.T)
    a = d[np.argmax(l)] / l.max()
    c = np.array([-a[1], a[0]])
    return (c, a) if np.ptp(ring @ c) > np.ptp(ring @ a) else (a, c)


def height(row, x, y):
    """How high one roof is over some spots."""
    top, rise, kind, turn, ring, _ = row
    P, eaves = np.stack([x, y], 1), top - rise
    if kind == FLAT:
        return np.full(len(x), top)
    if kind == SLOPE:
        b = math.radians(turn)
        down = np.array([math.sin(b), math.cos(b)])
        t = ring @ down
        return eaves + rise * (t.max() - P @ down) / (np.ptp(t) or 1)
    a, c = axes(ring)
    if kind == GABLE and turn:
        a, c = c, a
    v, u = ring @ c, ring @ a
    H, L = np.ptp(v) / 2, np.ptp(u) / 2
    t = 1 - np.abs(P @ c - (v.min() + v.max()) / 2) / H
    if kind == HIP:
        R = L - H if L > H * 1.4 else 0
        t = np.minimum(t, (L - np.abs(P @ a - (u.min() + u.max()) / 2)) / (L - R))
    return eaves + rise * t.clip(0, 1)


# Walls that the map has no color for, where a listing or an openly licensed photo shows it. A second value is how the wall looks: 3 is plain, 5 is a house.
# Things the scan caught that don't stand there: the seats put up for a parade in front of Sandhurst's Old College.
TEMPORARY = [(51.33996, -0.76738), (51.33948, -0.76833)]
KNOWN = {
    "w550484759": ("#96503c", 5),  # The school behind Reigate Priory, red brick with white windows
    "r3926183": ("#96503c", 4),  # Royal Hospital Haslar, red brick
    "r16431": ("#b3aa98", 3),  # Southsea Castle, gray stone
    # Well-known buildings, in what the national list says they are built of.
    "w224754523": ("#cdbd9d", 5),  # Southover Grange, Caen stone
    "w372602350": ("#96503c", 5),  # Reigate Town Hall, red brick
    "w27364549": ("#d6d2c8", 3),  # Chichester Festival Theatre, concrete
    "w109194181": ("#ddd5c3", 3),  # The Novium, pale cast stone
    "w50245215": ("#c2a673", 5),  # Prince Consort's Library, yellow brick
    "w438215980": ("#96503c", 3),  # Cathedral of St Michael and St George, Aldershot, red brick
    "w439368658": ("#96503c", 5),  # Aldershot Observatory, red brick
    "w130594987": ("#96503c", 5),  # New College, Sandhurst, red brick
    "w183435349": ("#b89f78", 5),  # Staff College, Camberley, stock brick
    "w539694224": ("#e6dcc4", 5),  # Willis Museum, stucco
    "w177719091": ("#96503c", 5),  # Andover Museum, red brick
    "w23265515": ("#ded3bb", 5),  # Nonsuch Mansion, Roman cement
    "w1316624269": ("#e8e0cd", 5),  # Rookesbury Hall, stucco
    "w371610245": ("#bfa67f", 5),  # Greathed Manor, sandstone
    "w26157829": ("#8c6a4c", 5),  # Albury Park, ironstone and brick
    "r21170095": ("#96503c", 5),  # Buxted Park, red brick
    "w160713305": ("#96503c", 5),  # Brooklands Clubhouse, red brick
    "w454917987": ("#c9b283", 5),  # Laverstoke House, yellow brick
    "w426649228": ("#ddd8ca", 5),  # Botley Market Hall, Portland stone
    "w564008164": ("#c2a673", 5),  # The Grosvenor, yellow brick
    "r13003490": ("#ded3bb", 5),  # Newlands Manor, Roman cement
    "w992690291": ("#ebe5d6", 5),  # Foxlease, stucco
    "r18002247": ("#96503c", 5),  # Great Fosters, red brick
    "w157490472": ("#d9ceb4", 5),  # Botleys Mansion, pale stone
    "w110571049": ("#96503c", 5),  # Bramshill House, red brick
    "w265223530": ("#96503c", 3),  # Sandham Memorial Chapel, red brick
    "w223732638": ("#96503c", 5),  # Aldermaston Manor, red brick
    "w244317183": ("#96503c", 5),  # Lamb House, red brick
    "w154800252": ("#96503c", 5),  # South Stoneham House, red brick
    "w461920053": ("#f0eeea", 4),  # The Homewood, white concrete
    "w57899078": ("#c9b690", 5),  # Saint Hill Manor, sandstone
    "w415107570": ("#96503c", 5),  # The King's House, red brick
    "w371694305": ("#96503c", 5),  # College of St Barnabas, red brick
    "w884339175": ("#ebe5d6", 5),  # Tichborne House, stucco
    "w589072922": ("#96503c", 3),  # Wellington College Chapel, red brick
    "w925945419": ("#a0654c", 3),  # Warblington Castle, a brick turret
    "w293116440": ("#96503c", 5),  # Jane Austen's House, red brick
    "w516260080": ("#f0ede5", 6),  # The Black Rabbit, white
    "w1022565144": ("#e6dcc4", 5),  # Fort Belvedere, cream render
    # Churches, in the color of their walls on open photos.
    **{id: (wall, 3) for id, wall in {
        "w149998242": "#9a5645",  # Christ Church, Woking
        "w184276946": "#9c5038",  # St Mary of Bethany, Woking
        "w226114012": "#a99c84",  # St Lawrence, Chobham
        "w312436875": "#9a6450",  # St Mark's
        "w24017962": "#8d6c55",  # St Clement's
        "w24510899": "#8f8a80",  # St Martin of Tours, Epsom
        "w28016754": "#b5714f",  # All Saints, West Ewell
        "w469650093": "#8b8880",  # St Mary's
        "w772165088": "#a5694d",  # St Barnabas
        "w878908124": "#8f867a",  # St Mary the Virgin
    }.items()},
    **dict.fromkeys(["w83151742", "w1335944133", "w1335944134", "w83151702", "w1427113168", *(f"w{n}" for n in range(1333442127, 1333442168))], ("#303235", 3)),  # The tarred sheds and fish stalls on the Stade in Hastings
    "w187271820": ("#2f3237", 3),  # Hastings Contemporary, black glazed tiles
    "w83151764": ("#a08e6c", 3),  # The Fishermen's Museum, once their church: sandstone rubble
    "w183832478": ("#f0ede5", 4),  # Royal Victoria Hotel, white stucco
    "r1612834": ("#b3a184",),  # Sackville College, sandstone
    "w122223511": ("#a5987a",),  # Beside Parham House, sandstone
    "w122223510": ("#a5987a",),  # Beside Parham House, sandstone
    "w926576585": ("#a5987a",),  # Beside Parham House, sandstone
    "w130594434": ("#e9e3d2",),  # Old College, Sandhurst: painted stucco
    "w375731974": ("#b3a284", 5),  # The abbot's house of Battle Abbey, sandstone
    "w853698680": ("#b3a184",),  # The older wing beside Petworth House, sandstone
    "w104164561": ("#b3a184",),  # Its stables
    "w244319005": ("#e5d9c3", 5),  # The Mermaid Inn, Rye: plaster between timbers
    "r3369797": ("#e4dfd0", 5),  # Southampton Civic Centre: Portland stone, with its clock tower
    "r12888151": ("#e9e5da", 5),  # Marsh Court, Stockbridge: Lutyens built it of white chalk
    # Christ's Hospital, the school south-west of Horsham, is all of one red brick: halls with tall windows around the quadrangle, and house blocks with sashes along the avenue.
    **{id: ("#9a5a45", 3) for id in ("w323451437", "w323451438", "w323758812", "w323898080", "w522577672")},
    **{id: ("#a2583f", 5) for id in ("w323451439", "w323487402", "w323502732", "w323502734", "w323513038", "w323513039", "w323513040", "w323519527", "r4510975", "r4510976", "r4510977", "r4510978", "r4510979", "r4510980", "r4510981", "r4510982", "r4510983", "r7389274")},
    "w1206863912": ("#ab9a7c", 3),  # The last tower of the abbey's guest house
    "w152124626": ("#a88d63", 5),  # The coach house of Waverley Abbey House, yellow-brown brick
    "w527073234": ("#a5644a", 5),  # Farnham Pottery, red brick
    "w151777040": ("#a89263", 3),  # St Thomas on the Bourne, Bargate stone
}


def color(whole):
    """The usual color of a roof in the photo, without its shadows."""
    for img, half, middle in G["photos"]:
        poly = shapely.affinity.translate(whole, -middle[0], -middle[1])
        x0, y0, x1, y1 = poly.bounds
        if max(abs(x0), abs(x1), abs(y0), abs(y1)) > half:
            continue
        k = img.shape[0] / (2 * half)
        c0, c1, r0, r1 = int((x0 + half) * k), int((x1 + half) * k) + 1, int((half - y1) * k), int((half - y0) * k) + 1
        X, Y = np.meshgrid((np.arange(c0, c1) + 0.5) / k - half, half - (np.arange(r0, r1) + 0.5) / k)
        inner = poly.buffer(-0.6)
        use = shapely.contains_xy(inner if inner.area > 6 else poly, X, Y)
        px = img[r0:r1, c0:c1][use[: img.shape[0] - r0, : img.shape[1] - c0]]
        if len(px) < 6:
            return None
        light = px.astype(float).sum(1)
        mid = px[(light > np.quantile(light, 0.4)) & (light < np.quantile(light, 0.9))]
        r, g, b = (float(v) for v in np.median(mid if len(mid) else px, 0))
        # A slight green or yellow is moss, haze or the camera. Real copper is much greener than it is red, and tiles are much redder than they are green.
        if g > r * 0.9 and g - r < 18:
            r, b = max(r, g * 1.03), max(b, r * 0.82)
        return np.array([r, g, b])
    return None


def wings(poly):
    """A building around a courtyard, as separate wings. One roof can't go around a hole."""
    holes = [Polygon(r) for r in poly.interiors if Polygon(r).area > 12]
    if not holes:
        return [poly]
    angle = longest(np.asarray(poly.exterior.coords)[:-1])
    yard = max(holes, key=lambda p: p.area)
    flat = shapely.affinity.rotate(yard, -angle, origin=(0, 0), use_radians=True)
    x0, y0, x1, y1 = flat.bounds
    out = [poly]
    # The cuts run along the courtyard's long sides, past its bays and porches.
    lines = np.arange(x0 + 0.1, x1, 0.2)
    deep = np.array([flat.intersection(shapely.LineString([(u, y0 - 1), (u, y1 + 1)])).length for u in lines])
    wide = lines[deep > 0.6 * deep.max()]
    for at in (wide[0] - 0.1, wide[-1] + 0.1):
        out = [q for p in out for side in cut(p, angle, at, True) for q in side]
    # A cut that just misses a wall leaves a strip as thin as paper.
    thick = [p.buffer(-0.35, join_style=2).buffer(0.35, join_style=2) for p in out]
    out = [q for p in thick for q in getattr(p, "geoms", [p]) if q.area > 1.5]
    return [q for p in out for q in ([p] if len(p.interiors) == len(poly.interiors) else wings(p))] or [poly]


def one(job):
    """All sections of one building, with heights above the sea."""
    id, poly, guess = job
    f, half = G["finder"], G["half"]
    if not poly.is_valid:
        poly = poly.buffer(0)
        if poly.geom_type != "Polygon":
            return id, None
    got = f.points(poly)
    if got is None:
        return id, None
    x, y, z = got
    c, r = (x + half).astype(int), (half - y).astype(int)
    g, plants = f.scan["ground"][r, c], f.scan["plants"][r, c]
    base = float(np.median(g))
    # Leaves over a roof are left out where enough of the roof is clear.
    clear = ~(np.nan_to_num(plants) > 1.5) & (z - g > 1.2)
    if clear.sum() < max(5, 0.25 * len(z)):
        return id, None
    pieces = []
    area = poly.area
    for wing in wings(poly):
        depth = 1 if wing.area < 45 else 2 if wing.area < 120 else 4 if wing.area < 500 else 6
        inside = shapely.contains_xy(wing, x[clear], y[clear])
        if inside.sum() >= 5:
            f.split(wing, x[clear][inside], y[clear][inside], z[clear][inside], depth, pieces, wing.area)
        else:
            pieces.append((wing, None))
    good = [p for p in pieces if p[1]]
    if not good:
        return id, None
    rows, model = [], []
    for piece, fit in pieces:
        if fit is None:
            # Too small to measure, so it takes the lowest eaves around it.
            low = min(q[1][0][3] if q[1][0][1] in (GABLE, HIP, FLAT) else float(q[1][0][5].min()) for q in good)
            ring = np.asarray(shapely.geometry.polygon.orient(piece).exterior.coords)[:-1]
            rows.append([low, 0.0, FLAT, 0, ring, piece])
            continue
        ring, kind, eaves, rise, turn = rows_of(piece, fit)
        if kind == SLOPE:
            b = math.radians(turn)
            down = ring @ np.array([math.sin(b), math.cos(b)])
            inner = np.stack([x, y], 1)[shapely.contains_xy(piece, x, y)] @ np.array([math.sin(b), math.cos(b)])
            tilt = fit[0][4]
            m = fit[0][5]
            # The plane's height where it was measured, carried out to the walls.
            pts = np.stack([x[clear], y[clear]], 1)[shapely.contains_xy(piece, x[clear], y[clear])] @ np.array([math.sin(b), math.cos(b)])
            mid_z, mid_d = float(np.mean(m)), float(pts.mean()) if len(pts) else float(down.mean())
            high, low = mid_z + (mid_d - down.min()) * tilt, mid_z - (down.max() - mid_d) * tilt
            rise = min(high - low, 12)
            rows.append([low + rise, rise, SLOPE, turn, ring, piece])
        elif kind == GABLE:
            d = longest(np.asarray(piece.exterior.coords)[:-1])
            u = np.array([math.cos(d), math.sin(d)])
            w = np.array([-u[1], u[0]])
            along = u if (np.ptp(ring @ u) >= np.ptp(ring @ w)) != bool(turn) else w
            rows.append([eaves + rise, rise, GABLE, 0 if abs(axes(ring)[0] @ along) > 0.707 else 1, ring, piece])
        else:
            rows.append([eaves + rise, rise, kind, 0, ring, piece])
    # Chimneys: spots on the first echo that stand clear of the roof that was just found.
    x0, y0, x1, y1 = poly.bounds
    c0, c1, r0, r1 = max(0, int(x0 + half) - 1), int(x1 + half) + 2, max(0, int(half - y1) - 1), int(half - y0) + 2
    F, P = np.nan_to_num(f.scan["first"][r0:r1, c0:c1]), np.nan_to_num(f.scan["plants"][r0:r1, c0:c1])
    chimneys = []
    if min(F.shape) > 3 and area > 28:
        rr, cc = np.nonzero((F == ndimage.maximum_filter(F, 3)) & (P < 1))
        X, Y = cc + c0 + 0.5 - half, half - rr - r0 - 0.5
        up = np.full(len(X), np.nan)
        for row in rows:
            on = shapely.contains_xy(row[5].buffer(0.2), X, Y)
            up[on] = np.fmax(up[on], height(row, X[on], Y[on]))
        over = F[rr, cc] - up
        for k in np.argsort(-np.nan_to_num(over)):
            if not 0.6 < over[k] < 4 or len(chimneys) >= max(1, area / 40):
                break
            if F[rr[k], cc[k]] - base > 4 and all(math.hypot(X[k] - q[0], Y[k] - q[1]) > 2.6 for q in chimneys):
                chimneys.append((float(X[k]), float(Y[k]), float(F[rr[k], cc[k]]), float(up[k])))
    err = float(np.mean([p[1][0][0] for p in good]))
    return id, (rows, chimneys, base, err)


def drain(scan, half, land):
    """Lowers the sea floor, and with it the decks of piers, which the scan took for ground. `land` is the coastline on the map, in half meters."""
    g = scan["ground"]
    low = np.nan_to_num(g[::10, ::10], nan=-9) < 0.6
    sea, n = ndimage.label(low)
    sizes = np.bincount(sea.ravel())
    sizes[0] = 0
    wet = (sizes > 10000)[sea]
    if not wet.any():
        return
    pen = Image.new("L", (low.shape[1], low.shape[0]))
    from PIL import ImageDraw
    for ring in land:
        ring = ring if isinstance(ring[0], (int, float)) else ring[0]
        ImageDraw.Draw(pen).polygon([((x / 2 + half) / 10, (half - y / 2) / 10) for x, y in zip(ring[::2], ring[1::2])], fill=1)
    dry, n = ndimage.label(~wet)
    sizes = np.bincount(dry.ravel())
    ashore = np.bincount(dry.ravel(), np.asarray(pen).ravel()) / np.maximum(sizes, 1)
    wet |= ((sizes < 3000) & (ashore < 0.5) & (np.arange(n + 1) > 0))[dry]
    if len(land):
        wet |= ndimage.binary_dilation(wet, iterations=60) & (np.asarray(pen) == 0)
    for r in range(wet.shape[0]):
        row = np.repeat(wet[r], 10)[: g.shape[1]]
        part = slice(r * 10, r * 10 + 10)
        for k in ("ground", "first", "last"):
            scan[k][part][:, row] = -2
        scan["plants"][part][:, row] = 0


def setup(center, reach, land):
    half, scan = survey.grids(center, reach)
    drain(scan, half, land)
    G.update(half=half, scan=scan, finder=Finder(scan, half))


# Typical walls of southern English towns: how common each is, with its shades. Nobody recorded these house by house.
WALLS = [
    (0.50, ["#a1735c", "#936551", "#ab8068", "#8d6350", "#ad8a74"]),  # Red brick
    (0.14, ["#b9a17c", "#ab946f", "#c0ab88"]),  # Buff and yellow brick
    (0.22, ["#ebe5d6", "#e6ddc7", "#f0ede5", "#dfd9cc", "#e5d9c3"]),  # Render and lime wash
    (0.14, ["#a39c8f", "#978f83", "#aca596"]),  # Flint and stone
]


# Typical roofs where there is no photo: clay tiles, slates and brown concrete tiles, and felt, gravel or metal on flat ones.
TILES = [(0.40, ["#8f5c49", "#99654f", "#84574a", "#a06d56"]), (0.36, ["#666a70", "#70737a", "#5e6268"]), (0.24, ["#7d6a5c", "#86725f", "#716358"])]
# Old towns of the Weald, where clay tiles were made nearby and most roofs still have them.
CLAY = {"rye", "midhurst", "petworth", "battle", "pulborough", "forest-row", "wadhurst", "mayfield", "robertsbridge"}
CLAYS = [(0.80, TILES[0][1]), (0.10, TILES[1][1]), (0.10, TILES[2][1])]
LEVEL = ["#a8a49c", "#96938d", "#b7b3aa", "#8a8782"]


def shallow(rise, ring):
    """Whether a large roof is too flat for tiles or slates, like those of shopping centers and sheds."""
    box = shapely.Polygon(ring).minimum_rotated_rectangle
    c = np.asarray(box.exterior.coords)
    return box.area > 350 and rise < 0.18 * np.hypot(*(c[1:3] - c[:2]).T).min()


def cover_of(rand, level, front, clay=False):
    """A usual roof color for a whole terrace. Near the sea, most of the old streets have slates."""
    if level:
        return LEVEL[int(rand[3] * 4)]
    r = rand[3] * 0.8 + 0.2 if front and not clay else rand[3]
    for share, shades in CLAYS if clay else TILES:
        if r < share:
            return shades[int(rand[2] * len(shades))]
        r -= share
    return TILES[1][1][0]


def shore(ground, half):
    """How far every spot, 10 meters apart, is from the open sea."""
    low = np.nan_to_num(ground[::10, ::10], nan=-9) < 0.6
    parts, n = ndimage.label(low)
    size = ndimage.sum(low, parts, range(1, n + 1)) if n else []
    sea = np.isin(parts, [k + 1 for k, v in enumerate(size) if v > 10000])
    away = ndimage.distance_transform_edt(~sea) * 10 if sea.any() else np.full(low.shape, 1e9)
    return lambda x, y: away[int(np.clip((half - y) / 10, 0, len(away) - 1)), int(np.clip((x + half) / 10, 0, len(away) - 1))]


def wall(rand, area, tall, old, front=False):
    if front and rand[0] < 0.72:
        return WALLS[2][1][int(rand[1] * len(WALLS[2][1]))]  # White and cream terraces along the front.
    if area > 900:
        return ["#b8b0a0", "#a8745c", "#cdc6b6", "#a79f90"][int(rand[0] * 4)]
    r = rand[0] - (0.12 if old else 0)
    for share, shades in WALLS:
        if r < share:
            return shades[int(rand[1] * len(shades))]
        r -= share
    return WALLS[3 if old else 0][1][0]


def stout(ring):
    """How many times longer than wide an outline is."""
    a, c = axes(ring)
    long, wide = sorted((np.ptp(ring @ a), np.ptp(ring @ c)), reverse=True)
    return long / max(wide, 0.1)


def shops(folder, place):
    """Where the open map has a shop on the street, in meters."""
    try:
        file = json.load(open(f"{folder}/street.json"))
    except FileNotFoundError:
        return []
    lat, lon = place["center"]
    return [shapely.Point((s["at"][1] - lon) * survey.METERS * math.cos(math.radians(lat)), (s["at"][0] - lat) * survey.METERS) for s in file["shops"]]


def crowns(parts, spots, named=(), known=()):
    """The scan sometimes takes a dense tree for a small tall house, or measures the tree that leans over a shed. Nothing that stands alone is that thin, so the first are left out and the second become sheds."""
    own = {}
    for row in parts:
        own.setdefault(row[8], []).append(row)
    outline = {k: shapely.union_all([Polygon(np.reshape(r[10:], (-1, 2)) / 2).buffer(0.05) for r in rows]) for k, rows in own.items()}
    keys, high = list(own), {k: max(r[0] for r in rows) / 2 for k, rows in own.items()}
    thin = [k for k in keys if high[k] > 6.8 and outline[k].area < 80 and high[k] > 1.15 * math.sqrt(outline[k].area) and own[k][0][9] not in named]
    tree, wood = shapely.STRtree([outline[k] for k in keys]), cKDTree(spots[:, :2])
    gone, low = set(), set()
    for k in thin:
        near = [keys[i] for i in tree.query(outline[k].buffer(0.7), predicate="intersects") if keys[i] != k]
        # The tree over a shed is gone from the list of trees by now, because it stood on the roof. With no name, no neighbor of its height and walls that thin, it is a shed.
        if own[k][0][9] and own[k][0][9] not in known and outline[k].area < 45 and 1.7 * math.sqrt(outline[k].area) < high[k] < 20 and all(high[q] < 0.6 * high[k] for q in near) and all(r[5] != 3 for r in own[k]):
            low.add(k)
        if near:
            continue
        c = outline[k].centroid
        beside = [i for i in wood.query_ball_point((c.x, c.y), 9) if spots[i, 2] > 0.5 * high[k]]
        if not own[k][0][9]:
            gone.add(k)
        elif beside and high[k] > 1.4 * math.sqrt(outline[k].area):
            low.add(k)
    out = []
    for row in parts:
        if row[8] in gone or (row[8] in low and row[1]):
            continue
        out.append([5.2, 0, 0, 0, 0, *row[5:]] if row[8] in low else row)
    return out, len(gone), len(low)


def leaning(parts, blocked, named=()):
    """A tree that leans over one end of a house looks like a tower there. Unlike a tower, it is as tall just outside the walls, so that end gets the height of the rest of the house."""
    half, size = G["half"], blocked.shape[0]
    rise = np.nan_to_num(G["scan"]["first"]) - np.nan_to_num(G["scan"]["ground"])
    own = {}
    for row in parts:
        own.setdefault(row[8], []).append(row)
    lower = {}
    for k, rows in own.items():
        walls = [row for row in rows if not row[1]]
        for row in walls:
            top, low = row[0], sorted(q[0] for q in walls if q[0] < 0.65 * row[0])
            if top < 16 or not low or row[9] in named:
                continue
            piece = Polygon(np.reshape(row[10:], (-1, 2)) / 2)
            if not 9 < piece.area < 90:
                continue
            around = np.concatenate([[e.interpolate(d).coords[0] for d in np.arange(0, e.length, 1)] for e in (piece.buffer(1.6).exterior, piece.buffer(2.6).exterior)])
            c, r = (around[:, 0] + half).astype(int).clip(0, size - 1), (half - around[:, 1]).astype(int).clip(0, size - 1)
            out = ~blocked[r, c]
            if out.sum() > 8 and (rise[r, c][out] > 0.3 * top).mean() > 0.5 and out.mean() > 0.4:
                lower.setdefault(k, []).append((piece.buffer(2), 0.65 * top, max(5.2, low[len(low) // 2])))
    done = []
    for row in parts:
        spot = lower.get(row[8]) and Polygon(np.reshape(row[10:], (-1, 2)) / 2).centroid
        to = [t for near, most, t in lower.get(row[8], ()) if row[0] > most and near.contains(spot)]
        if not to:
            done.append(row)
        elif not row[1]:
            done.append([min(to), 0, 0, 0, 0, *row[5:]])
    return done, len(lower)


def trees(blocked):
    """The top of every tree the scan saw, with its real height. A crown is about a third as wide as the tree is tall, so lower bumps on it aren't trees of their own."""
    half, h = G["half"], np.nan_to_num(G["scan"]["plants"]).astype(np.float32)
    h[blocked] = 0
    soft = ndimage.gaussian_filter(h, 0.8)
    out, taken = [], np.zeros(h.shape, bool)
    for low, high, size in ((14, 45, 9), (8, 14, 6), (4.5, 8, 4), (2.6, 4.5, 3)):
        r, c = np.nonzero((soft == ndimage.maximum_filter(soft, size)) & (h >= low) & (h < high) & ~taken)
        out.append(np.stack([c + 0.5 - half, half - r - 0.5, h[r, c]], 1))
        d = int(size * 0.4)
        for a in range(-d, d + 1):
            for b in range(-d, d + 1):
                if a * a + b * b <= d * d:
                    taken[(r + a).clip(0, h.shape[0] - 1), (c + b).clip(0, h.shape[1] - 1)] = True
    return np.concatenate(out)


def main():
    folder, area = sys.argv[1], sys.argv[2]
    place, scene = json.load(open(f"{folder}/place.json")), json.load(open(f"{folder}/scene.json"))
    t = time.time()
    setup(place["center"], place["reach"], scene.get("land", []))
    half = G["half"]
    scene["hills"], up = {**scene.get("hills", {}), **(got := hills(G["scan"]["ground"], half))[0]}, got[1]
    zero = scene["hills"]["low"]
    G["photos"] = [(np.asarray(Image.open(f"{folder}/{n}.webp").convert("RGB")), w, m) for n, w, m in zip(("near", "mid", "far"), place["photos"], survey.middles(place))] if area != "scan" else []
    own, kept = outlines(scene)
    # `--again` keeps the roofs from last time, to try other colors or rules quickly.
    memory = f"{survey.CACHE}/roofs-{place['id'].replace('/', '-')}.pkl"
    if "--again" in sys.argv and os.path.exists(memory):
        jobs, block, found, roof = pickle.load(open(memory, "rb"))
    else:
        with Pool(4) as crew:
            blocks = groups(own)
            move = {i: (dx, dy) for got in crew.imap_unordered(moved, [(g, [own[i][0] for i in g]) for g in blocks], chunksize=16) for i, dx, dy in got}
            far = np.hypot(*np.array(list(move.values())).T)
            print("moved", (far > 0).mean().round(2), "of the outlines, usually", np.median(far[far > 0]), "m,", round(time.time() - t), "s", flush=True)
            jobs = {id: (shapely.affinity.translate(p, *move[id]), h) for id, (p, h) in own.items()}
            block = {i: k for k, g in enumerate(blocks) for i in g}
            extra = [p for p in unmapped([p for p, _ in jobs.values()]) if shapely.box(-place["reach"], -place["reach"], place["reach"], place["reach"]).contains(p)]
            stood = [((lon - place["center"][1]) * 111320 * math.cos(math.radians(place["center"][0])), (lat - place["center"][0]) * 111320) for lat, lon in TEMPORARY]
            extra = [p for p in extra if not any(math.dist(p.centroid.coords[0], q) < 25 for q in stood)]
            # The nearest ones first, so that a big town stays within what OpenCities draws.
            extra = sorted(extra, key=lambda p: math.hypot(p.centroid.x, p.centroid.y))[: max(0, MOST - len(jobs))]
            for k, p in enumerate(extra):
                jobs[-1 - k], block[-1 - k] = (p, 12), len(blocks) + k
            print(len(extra), "houses that nobody has mapped yet,", round(time.time() - t), "s", flush=True)
            found = dict(crew.imap_unordered(one, [(id, p, h) for id, (p, h) in jobs.items()], chunksize=24))
            roof = dict(zip(jobs, crew.map(color, [p for p, _ in jobs.values()], chunksize=200)))
        print("roofs", round(time.time() - t), "s", sum(v is None for v in found.values()), "left as they were", flush=True)
        pickle.dump((jobs, block, found, roof), open(memory, "wb"))
    parts, plain, stacks, errors = list(kept["stay"]), [], 0, []
    number = {old: k + 1 for k, old in enumerate(dict.fromkeys(p[8] for p in parts))}
    for p in parts:
        p[8] = number[p[8]]
    group = len(number) + 1
    sold = shapely.STRtree(shops(folder, place) or [shapely.Point(1e9, 1e9)])
    sea = shore(G["scan"]["ground"], half)
    holy = [id for id in jobs if kept["tints"].get(id, ("", "", 0))[2] == 3]
    chapels = shapely.STRtree([jobs[id][0] for id in holy])
    flat = lambda ring: [round(float(v) * 2, 1) for v in np.asarray(ring).ravel()]
    far = sorted((math.hypot(*jobs[id][0].centroid.coords[0]), len(got[1])) for id, got in found.items() if got and got[1])
    count = np.cumsum([n for _, n in far]) if far else np.zeros(1)
    smoke = far[int(np.searchsorted(count, STACKS))][0] if count[-1] > STACKS else 1e9
    for id, (poly, guess) in jobs.items():
        got, center = found[id], poly.centroid
        rand = np.random.default_rng(block[id] + 11).random(4)
        ring = np.asarray(shapely.geometry.polygon.orient(poly).exterior.coords)[:-1]
        if got is None:
            if not isinstance(id, int):
                plain.append([id, guess, *[round(v) for v in flat(ring)]])
            continue
        rows, chimneys, base, err = got
        if isinstance(id, int) and rows and max(r[0] for r in rows) - base < 2:
            continue
        errors.append(err)
        old = math.hypot(center.x, center.y) < 500
        tint = kept["tints"].get(id, ("", "", 0))
        # A slim square tower that the map draws apart from its church is part of it.
        tall = max(r[0] for r in rows) - base
        if tint[2] != 3 and tall > max(12, 2 * math.sqrt(poly.area)) and stout(ring) < 1.4:
            for k in chapels.query(poly.buffer(0.6), predicate="intersects"):
                if found[holy[k]] and tall > 1.3 * (max(r[0] for r in found[holy[k]][0]) - found[holy[k]][2]):
                    tint = kept["tints"][holy[k]]
        known = KNOWN.get(id, ())
        tint = (known[0] if known else tint[0], *tint[1:])
        front = sea(center.x, center.y) < (450 if poly.area < 900 else 250)
        paint = tint[0] or wall(rand, poly.area, max(r[0] for r in rows) - base, old, front)
        cover = "#%02x%02x%02x" % tuple(min(255, max(0, int(v))) for v in roof[id]) if roof[id] is not None else cover_of(rand, sum(r[5].area for r in rows if r[2] == FLAT) > poly.area * 0.6, front, os.path.basename(os.path.normpath(folder)) in CLAY) if area == "scan" else ""
        everything = [r[4] for r in rows]
        boxes = []
        # OpenCities' own windows suit big blocks. Houses get brick, sashes and front doors, and shopfronts where the map has a shop.
        broad = max(w.area for w in wings(poly if poly.is_valid else poly.buffer(0)))
        level_roof = sum(r[5].area for r in rows if r[2] == FLAT) > poly.area * 0.6
        # In an old town center, a wide outline under pitched roofs is a row of houses that the map draws as one.
        row = old and not level_roof and broad < 2600 and tall < (18 if math.hypot(center.x, center.y) < 300 else 14)
        wide = broad > 900 and not row or tall > 19
        look = 4 if wide else 6 if len(sold.query(poly.buffer(2), predicate="intersects")) else 5
        look = known[1] if len(known) > 1 else 3 if tint[2] == 3 else look  # Churches and the like have no rows of house windows.
        if wide or level_roof or math.hypot(center.x, center.y) > smoke:
            chimneys = []
        a, c = axes(ring)
        for x, y, top, foot in chimneys:
            w, d = (0.55, 0.32)
            boxes.append((np.array([[x, y] + a * p * d + c * q * w for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), top + 0.25, foot - 0.8))
        for b in boxes:
            if shapely.geometry.polygon.LinearRing(b[0]).is_ccw is False:
                b[0][:] = b[0][::-1]
        corners = np.concatenate(everything + [b[0] for b in boxes])
        level = float(under(up, half, corners[:, 0], corners[:, 1]).mean()) + zero
        for top, rise, kind, turn, r, piece in rows:
            own_color = cover
            if area == "scan" and (kind == FLAT and len(rows) > 1 or shallow(rise, r)):
                own_color = LEVEL[int(rand[3] * 4)]
            if len(rows) > 1 and piece.area > 30 and (q := color(piece)) is not None:
                own_color = "#%02x%02x%02x" % tuple(min(255, max(0, int(v))) for v in q)
            parts.append([max(3, round((top - level) * 2, 1)), 0, kind, round(rise * 2, 1), turn, look, paint, own_color, group, 0 if isinstance(id, int) else id, *flat(r)])
        for b, top, foot in boxes:
            parts.append([round((top - level) * 2, 1), max(1, round((foot - level) * 2, 1)), 0, 0, 0, 5, "#9a6450" if rand[2] < 0.8 else "#b3a184", "#6d5a50", group, 0 if isinstance(id, int) else id, *flat(b)])
            # Two clay pots on each stack, where people walk.
            if math.hypot(center.x, center.y) < 800:
                m, l = b.mean(0), c * 0.27
                for side in (-1, 1):
                    pot = np.array([m + l * side + a * p * 0.11 + c * q * 0.11 for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    pot = pot if shapely.geometry.polygon.LinearRing(pot).is_ccw else pot[::-1]
                    parts.append([round((top - level) * 2 + 0.9, 1), round((top - level) * 2, 1), 0, 0, 0, 3, "#b4704f", "#3b2f2a", group, 0 if isinstance(id, int) else id, *flat(pot)])
        stacks += len(boxes)
        group += 1
    scene["buildings"], scene["parts"] = plain, parts
    pen = Image.new("L", (2 * half, 2 * half))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(pen)
    for poly, _ in jobs.values():
        draw.polygon([(x + half, half - y) for x, y in poly.exterior.coords], fill=1)
    blocked = np.asarray(pen) > 0
    scene["parts"], ends = leaning(parts, blocked, {q["id"] for q in place["landmarks"]})
    parts, towers = steeples.add(scene["parts"], G["scan"], half, json.load(open(f"{folder}/facts.json")))
    print(ends, "houses with a tree over one end,", len(towers), "church towers and spires", flush=True)
    spots = trees(blocked)
    spots = spots[np.abs(spots[:, :2]).max(1) < place["reach"]]
    if len(spots) > 90000:
        spots = spots[np.argsort(np.hypot(spots[:, 0], spots[:, 1]) - spots[:, 2] * 60)[:90000]]
    scene["parts"], fewer, lower = crowns(parts, spots, {q["id"] for q in place["landmarks"]}, {k for k, f in json.load(open(f"{folder}/facts.json")).items() if f.get("name")})
    print(fewer, "trees that looked like houses left out,", lower, "sheds under trees", flush=True)
    np.stack([spots[:, 0] * 2, spots[:, 1] * 2, spots[:, 2] * 10], 1).round().astype("<i2").tofile(f"{folder}/trees.bin")
    c = place["counts"]
    for k in ("floors", "guessed", "recorded"):
        c.pop(k, None)
    c.update(drawn=group - 1 + len(plain), measured=len(errors), notMeasured=len(plain), scanned=sum(1 for i in found if isinstance(i, int) and found[i]), sections=len(parts), chimneys=stacks, trees=len(spots), guessed=len(plain))
    names = {q["name"] for q in place["sources"]}
    for q in (survey.SOURCE, *(photos.SETS[n]["source"] for n in area.split("+") if n != "scan")):
        if q["name"] not in names:
            place["sources"].append(q)
    place["sources"] = [q for q in place["sources"] if not q["name"].startswith("Terrain Tiles")]
    place.pop("elevation", None)  # The ground now says how high it is by itself.
    json.dump(scene, open(f"{folder}/scene.json", "w"), separators=(",", ":"), ensure_ascii=False)
    json.dump(place, open(f"{folder}/place.json", "w"), indent=2, ensure_ascii=False)
    print(c, "usually off by", round(float(np.median(errors)), 2), "m", round(time.time() - t), "s")


if __name__ == "__main__":
    main()
