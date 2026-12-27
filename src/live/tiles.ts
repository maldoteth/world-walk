// Turns the free vector tiles of the whole world into the same kind of elements that OpenCities builds its cities from.
import { VectorTile, type VectorTileFeature } from "@mapbox/vector-tile";
import { PbfReader } from "pbf";
import { DETAIL, latOf, lonOf } from "./grid.ts";
import { join } from "./joins.ts";

const SIDE = 4096, WORLD = 2 ** DETAIL * SIDE;
type Point = [x: number, y: number];
export type LatLon = { lat: number; lon: number };
type Tags = Record<string, string>;
type Member = { type: "way"; role: "outer" | "inner"; geometry: LatLon[] };
export type Element = { type: "way" | "relation" | "node"; id: number; tags: Tags; geometry?: LatLon[]; nodes?: number[]; members?: Member[]; lat?: number; lon?: number };
export type Shop = { id: string; name: string; kind: string; at: [number, number] };
export type Named = { name: string; kind: string; at: [number, number] };
export type Found = { buildings: Element[]; parts: Element[]; ground: Element[]; shops: Shop[]; named: Named[]; sea: boolean; /** Outlines of the areas where people live, and of those with shops and offices. */ homes: LatLon[][]; shopping: LatLon[][] };
/** What `elementsOf` found, with the tiles next door that may know what a building on the edge is, and how to tell it once they are here. */
export type Read = Found & { beside: { x: number; y: number }[]; hear: (tiles: { x: number; y: number; data: ArrayBuffer }[]) => void };

const place = ([x, y]: Point): LatLon => ({ lat: latOf(y, WORLD), lon: lonOf(x, WORLD) });
/** One number for each spot on the grid all tiles share, so roads that meet there join up. */
const nodeOf = ([x, y]: Point) => x * WORLD + y, spotOf = (node: number): Point => [Math.floor(node / WORLD), node % WORLD];

const cross = (a: Point, b: Point, axis: 0 | 1, at: number): Point => { const t = (at - a[axis]) / (b[axis] - a[axis]), o = Math.round(a[1 - axis] + (b[1 - axis] - a[1 - axis]) * t); return axis ? [o, at] : [at, o]; };
/** The part of a ring inside a box. */
function clipRing(ring: Point[], [x0, y0, x1, y1]: number[]): Point[] {
  for (const [axis, at, sign] of [[0, x0, 1], [0, x1, -1], [1, y0, 1], [1, y1, -1]] as [0 | 1, number, number][]) {
    const out: Point[] = [], inside = (p: Point) => (p[axis] - at) * sign >= 0;
    ring.forEach((p, i) => {
      const before = ring[(i + ring.length - 1) % ring.length];
      if (inside(p) !== inside(before)) out.push(cross(before, p, axis, at));
      if (inside(p)) out.push(p);
    });
    ring = out;
    if (ring.length < 3) return [];
  }
  return ring;
}
/** The parts of a line inside a box. */
function clipLine(line: Point[], [x0, y0, x1, y1]: number[]): Point[][] {
  const out: Point[][] = [];
  let run: Point[] = [];
  const end = () => { if (run.length > 1) out.push(run); run = []; };
  for (let i = 0; i + 1 < line.length; i++) {
    let a = line[i], b = line[i + 1], gone = false, cut = false;
    for (const [axis, at, sign] of [[0, x0, 1], [0, x1, -1], [1, y0, 1], [1, y1, -1]] as [0 | 1, number, number][]) {
      const ina = (a[axis] - at) * sign >= 0, inb = (b[axis] - at) * sign >= 0;
      if (!ina && !inb) { gone = true; break; }
      if (!ina) { a = cross(a, b, axis, at); end(); } else if (!inb) { b = cross(a, b, axis, at); cut = true; }
    }
    if (gone) { end(); continue; }
    if (!run.length) run.push(a);
    if (a[0] !== b[0] || a[1] !== b[1]) run.push(b);
    if (cut) end();
  }
  end();
  return out;
}

const signed = (r: Point[]) => r.reduce((s, [x, y], i) => { const [a, b] = r[(i + 1) % r.length]; return s + x * b - a * y; }, 0) / 2;
/** Polygons as an outside and its holes. Outsides turn one way and holes the other. */
function polygons(rings: Point[][]): Point[][][] {
  const out: Point[][][] = [];
  let way = 0;
  for (const r of rings) {
    const a = signed(r);
    if (!a) continue;
    way ||= Math.sign(a);
    if (Math.sign(a) === way) out.push([r]); else out.at(-1)?.push(r);
  }
  return out;
}

const ROADS: Record<string, string> = { motorway: "motorway", trunk: "trunk", primary: "primary", secondary: "secondary", tertiary: "tertiary", minor: "residential", busway: "residential", service: "service" };
const GREEN: Record<string, Tags> = {
  wood: { natural: "wood" }, forest: { natural: "wood" },
  grass: { landuse: "grass" }, farmland: { landuse: "meadow" }, wetland: { landuse: "meadow" },
  cemetery: { landuse: "cemetery" }, pitch: { leisure: "pitch" }, golf: { leisure: "golf_course" },
};
const text = (v: unknown) => (typeof v === "string" && v ? v : undefined);

type Sight = LatLon & { name: string; kind: string; faith?: string };
const SIGHT = /^(place_of_worship|castle|town_hall|museum|college|attraction|monument)$/, HOLY = /^(church|mosque|temple)$/, STEP = 1.5 / 111_320;
/** Gives a building the name and the kind of the sight inside it, so a cathedral has bare stone walls and not rows of windows. `outlines` are the whole buildings that somebody drew in pieces. */
function name(buildings: Element[], spots: Sight[], outlines: Element[]) {
  const boxed = (b: Element) => { const g = b.geometry ?? b.members![0].geometry; return { b, g, w: Math.min(...g.map((q) => q.lon)), e: Math.max(...g.map((q) => q.lon)), s: Math.min(...g.map((q) => q.lat)), n: Math.max(...g.map((q) => q.lat)) }; };
  type Box = ReturnType<typeof boxed>;
  const boxes = buildings.map(boxed), narrow = Math.cos(((boxes[0]?.s ?? 0) * Math.PI) / 180);
  const inside = ({ lat, lon }: LatLon, { g, w, e, s, n }: Box) => { if (lon < w || lon > e || lat < s || lat > n) return false; let is = false; for (let i = 0, j = g.length - 1; i < g.length; j = i++) { const a = g[i], c = g[j]; if (a.lat > lat !== c.lat > lat && lon < ((c.lon - a.lon) * (lat - a.lat)) / (c.lat - a.lat) + a.lon) is = !is; } return is; };
  const tell = ({ tags }: Element, s: Sight) => {
    if (s.kind === "place_of_worship") { tags.amenity = s.kind; tags.building = s.faith === "muslim" ? "mosque" : /hindu|buddhist|sikh|jain|taoist|shinto/.test(s.faith ?? "") ? "temple" : "church"; }
    if (s.kind === "castle") tags.historic = "castle";
  };
  for (const s of spots) for (const box of boxes) if (inside(s, box)) { box.b.tags.name ??= s.name; tell(box.b, s); }

  // A cathedral is often drawn in pieces, and few of them hold its name. All of those inside its outline belong to it, unless it is the chapel of something larger.
  for (const whole of [...outlines.map(boxed), ...boxes.filter(({ b }) => HOLY.test(b.tags.building ?? ""))]) {
    const here = spots.filter((s) => inside(s, whole)), holy = here.find((s) => s.kind === "place_of_worship");
    if (!holy || here.some((s) => /^(castle|town_hall|college)$/.test(s.kind))) continue;
    for (const { b, w, e, s, n } of boxes) if (b.tags.building === "yes" && b.tags.height && inside({ lat: (s + n) / 2, lon: (w + e) / 2 }, whole)) tell(b, holy);
  }
  // So do pieces that share a wall with it, tall ones even when they lie a step apart on the map, and a slim tower beside it.
  const corners = new Map<string, string>(), tall = new Map<string, string>(), beside = new Map<string, string>(), key = (q: LatLon) => `${q.lat} ${q.lon}`, cell = (q: LatLon, i = 0, j = 0) => `${Math.round(q.lat / STEP) + i} ${Math.round((q.lon * narrow) / STEP) + j}`;
  const add = ({ b, g }: Box) => { const kind = b.tags.building!, high = Number(b.tags.height ?? 0); for (const q of g) { if (high) corners.set(key(q), kind); if (high >= 24) tall.set(cell(q), kind); beside.set(cell(q), kind); } };
  const close = (q: LatLon, cells: Map<string, string>) => { for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) { const kind = cells.get(cell(q, i, j)); if (kind) return kind; } return undefined; };
  for (const box of boxes) if (HOLY.test(box.b.tags.building ?? "")) add(box);
  let open = boxes.filter(({ b }) => b.tags.height && b.tags.building === "yes");
  for (let round = 0, more = beside.size > 0; more && round < 6; round++) {
    more = false;
    open = open.filter((box) => {
      const { b, g, w, e, s, n } = box, high = Number(b.tags.height), wide = Math.max(n - s, (e - w) * narrow) * 111_320, touch = (cells: Map<string, string>) => g.slice(1).flatMap((q) => close(q, cells) ?? []);
      const same = g.slice(1).flatMap((q) => corners.get(key(q)) ?? []), near = high >= 24 ? touch(tall) : [], kind = same.length > 1 ? same[0] : near.length > 1 ? near[0] : high >= 20 && high > wide * 2 && wide < 20 ? touch(beside)[0] : undefined;
      if (!kind) return true;
      Object.assign(b.tags, { building: kind, amenity: "place_of_worship" });
      add(box);
      more = true;
      return false;
    });
  }
}

/** How many houses of the same height are read from a tile that is far away. */
const FAR = 3500;
/** Reads the tiles of one square of the world. `choose` picks the buildings to keep, before the slower work on each. `eye` is where someone is about to stand. */
export function elementsOf(tiles: { x: number; y: number; data: ArrayBuffer }[], choose = (all: Element[]) => all, eye?: [lat: number, lon: number]): Read {
  const found: Found = { buildings: [], parts: [], ground: [], shops: [], named: [], sea: false, homes: [], shopping: [] };
  /** Buildings on the edge of a tile are in both tiles, whole or in part. Each is kept once, and a whole one wins over its parts. */
  const houses = new Map<string, { ring: Point[]; element: Element }>(), cut: { ring: Point[]; element: Element }[] = [];
  /** Churches, castles and other sights, to tell the buildings they stand in what they are. */
  const spots: Sight[] = [], outlines: Element[] = [], here = new Set(tiles.map((t) => `${t.x} ${t.y}`)), beside = new Map<string, { x: number; y: number }>();
  let made = 0;
  const areaOf = (outer: Point[], holes: Point[][], tags: Tags, id: number): Element => {
    const ring = (r: Point[]) => [...r, r[0]].map(place);
    return holes.length ? { type: "relation", id, tags, members: [{ type: "way", role: "outer", geometry: ring(outer) }, ...holes.map((h): Member => ({ type: "way", role: "inner", geometry: ring(h) }))] } : { type: "way", id, tags, geometry: ring(outer) };
  };
  for (const { x, y, data } of tiles) {
    const { layers } = new VectorTile(new PbfReader(new Uint8Array(data))), left = x * SIDE, top = y * SIDE, own = [left, top, left + SIDE, top + SIDE];
    // One tile can hold 20,000 houses, and few of those far away stay in the end. So of a far tile this looks at some, and at everything tall.
    const north = place([left, top]), south = place([left + SIDE, top + SIDE]), off = (v: number, a: number, b: number) => Math.max(0, Math.min(a, b) - v, v - Math.max(a, b)) * 111_320;
    const far = eye && Math.hypot(off(eye[0], north.lat, south.lat), off(eye[1], north.lon, south.lon) * Math.cos((eye[0] * Math.PI) / 180)) > 900;
    const each = (name: string, f: (feature: VectorTileFeature, points: Point[][]) => void) => {
      const layer = layers[name];
      for (let i = 0; layer && i < layer.length; i++) {
        const feature = layer.feature(i), k = SIDE / feature.extent;
        f(feature, feature.loadGeometry().map((part) => part.map((q): Point => [left + Math.round(q.x * k), top + Math.round(q.y * k)])));
      }
    };
    /** Green areas and water, cut at the edge of the tile with a sliver over, so no seam shows. */
    const areas = (points: Point[][], tags: Tags) => {
      const box = [own[0] - 3, own[1] - 3, own[2] + 3, own[3] + 3];
      for (const [outer, ...holes] of polygons(points.map((r) => r.slice(0, -1)))) {
        const o = clipRing(outer, box);
        if (o.length > 2) found.ground.push(areaOf(o, holes.map((h) => clipRing(h, box)).filter((h) => h.length > 2), tags, ++made));
      }
    };

    each("building", ({ properties: p, extent }, points) => {
      // Its detailed parts are there instead.
      if (p.hide_3d) return void polygons(points.map((r) => r.slice(0, -1))).forEach(([outer]) => {
        outlines.push(areaOf(outer, [], {}, ++made));
        for (const [a, b] of outer) { const x = Math.floor(a / SIDE), y = Math.floor(b / SIDE), k = `${x} ${y}`; if (!here.has(k)) beside.set(k, { x, y }); }
      });
      const tags: Tags = { building: "yes" }, high = Number(p.render_height), low = Number(p.render_min_height), edge = (4 / 256) * extent - 1;
      // 5 stands for "nobody wrote it down".
      if (high > 0 && high !== 5) tags.height = String(high);
      if (low > 0) tags.min_height = String(low);
      const paint = text(p.colour);
      if (paint) tags["building:colour"] = paint;
      // One feature can hold every building of the same height in the tile.
      const all = polygons(points.map((r) => r.slice(0, -1))), share = far && !(high > 12) ? FAR / all.length : 1;
      for (const [i, [outer, ...holes]] of all.entries()) {
        if (share < 1 && (i * 0.618034) % 1 > share) continue;
        const whole = outer.every(([a, b]) => a > own[0] - edge && a < own[2] + edge && b > own[1] - edge && b < own[3] + edge);
        if (whole) { const key = `${outer.length} ${Math.min(...outer.map((q) => q[0]))} ${Math.min(...outer.map((q) => q[1]))} ${high} ${low}`; if (!houses.has(key)) houses.set(key, { ring: outer, element: areaOf(outer, holes, { ...tags }, 9e14 + ++made) }); continue; }
        const o = clipRing(outer, own);
        if (o.length > 2) cut.push({ ring: o, element: areaOf(o, holes.map((r) => clipRing(r, own)).filter((r) => r.length > 2), { ...tags }, 9e14 + ++made) });
      }
    });
    each("transportation", ({ type, properties: p }, points) => {
      if (type !== 2) return;
      const kind = String(p.class), foot = kind === "path" && p.subclass === "pedestrian";
      let highway = foot ? "pedestrian" : ROADS[kind];
      if (!highway || (kind === "service" && p.service)) return;
      if (p.ramp && kind !== "minor" && kind !== "service") highway += "_link";
      const tags: Tags = { highway };
      if (p.brunnel === "bridge") tags.bridge = "yes";
      if (p.brunnel === "tunnel") tags.tunnel = "yes";
      // Many streets through old centers say -1 without being a tunnel. Every street across them would rise into a bridge.
      if (p.layer && p.brunnel) tags.layer = String(p.layer);
      for (const line of points) for (const l of clipLine(line, own)) found.ground.push({ type: "way", id: ++made, tags, geometry: l.map(place), nodes: l.map(nodeOf) });
    });
    each("water", ({ properties: p }, points) => {
      if (p.brunnel === "tunnel" || p.intermittent) return;
      if (p.class === "ocean") found.sea = true;
      areas(points, { natural: "water", ...(p.class === "ocean" && { sea: "yes" }) });
    });
    each("waterway", ({ type, properties: p }, points) => {
      if (type !== 2 || p.brunnel === "tunnel" || p.intermittent || (p.class !== "river" && p.class !== "canal")) return;
      for (const line of points) for (const l of clipLine(line, own)) found.ground.push({ type: "way", id: ++made, tags: { waterway: "river", width: p.class === "river" ? "10" : "8" }, geometry: l.map(place) });
    });
    each("landcover", ({ properties: p }, points) => { const tags = p.subclass === "golf_course" ? GREEN.golf : GREEN[String(p.class)]; if (tags) areas(points, tags); });
    each("landuse", ({ properties: p }, points) => {
      const tags = GREEN[String(p.class)];
      if (tags) areas(points, tags);
      const lived = p.class === "residential" ? found.homes : p.class === "retail" || p.class === "commercial" ? found.shopping : null;
      if (lived) for (const [outer] of polygons(points.map((r) => r.slice(0, -1)))) { const o = clipRing(outer, own); if (o.length > 2) lived.push(o.map(place)); }
    });
    each("poi", ({ id, properties: p }, points) => {
      const name = text(p["name:latin"]) ?? text(p.name), [q] = points[0] ?? [];
      if (!name || !q || q[0] < own[0] || q[0] >= own[2] || q[1] < own[1] || q[1] >= own[3]) return;
      const { lat, lon } = place(q);
      if (SIGHT.test(String(p.class))) spots.push({ lat, lon, name, kind: String(p.class), faith: text(p.subclass) });
      if (/^(shop|cafe|restaurant|fast_food|bar|beer|bakery|grocery|clothing_store|alcohol_shop|ice_cream|pharmacy|bank|cinema|laundry|hairdresser|music|art_gallery|butcher|florist|furniture|books|library|post|lodging|theatre)$/.test(String(p.class))) found.shops.push({ id: `n${id || ++made}`, name, kind: String(p.subclass ?? p.class), at: [lat, lon] });
    });
    each("place", ({ properties: p }, points) => {
      const name = text(p["name:en"]) ?? text(p["name:latin"]) ?? text(p.name), [q] = points[0] ?? [];
      if (name && q && /^(city|town|village|suburb|hamlet|quarter|neighbourhood|island)$/.test(String(p.class))) { const { lat, lon } = place(q); found.named.push({ name, kind: String(p.class), at: [lat, lon] }); }
    });
  }
  join(found.ground, spotOf);
  const whole = [...houses.values()], near = whole.map(({ ring }) => [Math.min(...ring.map((q) => q[0])), Math.min(...ring.map((q) => q[1])), Math.max(...ring.map((q) => q[0])), Math.max(...ring.map((q) => q[1]))]);
  found.buildings = whole.map((h) => h.element);
  for (const { ring, element } of cut) {
    const x = ring.reduce((n, q) => n + q[0], 0) / ring.length, y = ring.reduce((n, q) => n + q[1], 0) / ring.length;
    if (!near.some(([a, b, c, d]) => x >= a && x <= c && y >= b && y <= d)) found.buildings.push(element);
  }
  found.buildings = choose(found.buildings);
  name(found.buildings, spots, outlines);
  /** A cathedral on the edge can have its name in the square next door. */
  const hear: Read["hear"] = (next) => {
    const more: Sight[] = [];
    for (const { x, y, data } of next) {
      const layer = new VectorTile(new PbfReader(new Uint8Array(data))).layers.poi;
      for (let i = 0; layer && i < layer.length; i++) {
        const feature = layer.feature(i), { properties: p } = feature, called = text(p["name:latin"]) ?? text(p.name), q = feature.loadGeometry()[0]?.[0], k = SIDE / feature.extent;
        if (called && q && SIGHT.test(String(p.class))) more.push({ ...place([x * SIDE + q.x * k, y * SIDE + q.y * k]), name: called, kind: String(p.class), faith: text(p.subclass) });
      }
    }
    if (more.some((s) => s.kind === "place_of_worship")) name(found.buildings, [...spots, ...more], outlines);
  };
  return Object.assign(found, { beside: [...beside.values()], hear });
}
