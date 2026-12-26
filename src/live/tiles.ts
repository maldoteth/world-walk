// Turns the free vector tiles of the whole world into the same kind of elements that OpenCities builds its cities from.
import { VectorTile, type VectorTileFeature } from "@mapbox/vector-tile";
import { PbfReader } from "pbf";
import { DETAIL, latOf, lonOf } from "./grid.ts";

const SIDE = 4096, WORLD = 2 ** DETAIL * SIDE;
type Point = [x: number, y: number];
export type LatLon = { lat: number; lon: number };
type Tags = Record<string, string>;
type Member = { type: "way"; role: "outer" | "inner"; geometry: LatLon[] };
export type Element = { type: "way" | "relation" | "node"; id: number; tags: Tags; geometry?: LatLon[]; nodes?: number[]; members?: Member[]; lat?: number; lon?: number };
export type Shop = { id: string; name: string; kind: string; at: [number, number] };
export type Named = { name: string; kind: string; at: [number, number] };
export type Found = { buildings: Element[]; parts: Element[]; ground: Element[]; shops: Shop[]; named: Named[]; sea: boolean; /** Outlines of the areas where people live, and of those with shops and offices. */ homes: LatLon[][]; shopping: LatLon[][] };

const place = ([x, y]: Point): LatLon => ({ lat: latOf(y, WORLD), lon: lonOf(x, WORLD) });
/** One number for each spot on the grid all tiles share, so roads that meet there join up. */
const nodeOf = ([x, y]: Point) => x * WORLD + y;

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
/** Gives a building the name and the kind of the sight inside it, so a cathedral has bare stone walls and not rows of windows. */
function name(buildings: Element[], spots: Sight[]) {
  const boxes = buildings.map((b) => { const g = b.geometry ?? b.members![0].geometry; return { b, g, w: Math.min(...g.map((q) => q.lon)), e: Math.max(...g.map((q) => q.lon)), s: Math.min(...g.map((q) => q.lat)), n: Math.max(...g.map((q) => q.lat)) }; });
  const inside = ({ lat, lon }: LatLon, g: LatLon[]) => { let is = false; for (let i = 0, j = g.length - 1; i < g.length; j = i++) { const a = g[i], c = g[j]; if (a.lat > lat !== c.lat > lat && lon < ((c.lon - a.lon) * (lat - a.lat)) / (c.lat - a.lat) + a.lon) is = !is; } return is; };
  for (const s of spots) for (const { b, g, w, e, s: south, n } of boxes) {
    if (s.lon < w || s.lon > e || s.lat < south || s.lat > n || !inside(s, g)) continue;
    b.tags.name ??= s.name;
    if (s.kind === "place_of_worship") b.tags.building = s.faith === "muslim" ? "mosque" : /hindu|buddhist|sikh|jain|taoist|shinto/.test(s.faith ?? "") ? "temple" : "church";
    if (s.kind === "castle") b.tags.historic = "castle";
  }
  // A cathedral is often drawn in several parts, and only one of them holds its name.
  const corners = new Set<string>(), key = (q: LatLon) => `${q.lat} ${q.lon}`;
  for (const { b, g } of boxes) if (b.tags.height && b.tags.building === "church") g.forEach((q) => corners.add(key(q)));
  for (let round = 0; corners.size && round < 6; round++) for (const { b, g } of boxes) if (b.tags.height && b.tags.building === "yes" && g.filter((q) => corners.has(key(q))).length > 1) { b.tags.building = "church"; g.forEach((q) => corners.add(key(q))); }
}

/** How many houses of the same height are read from a tile that is far away. */
const FAR = 3500;
/** Reads the tiles of one square of the world. `choose` picks the buildings to keep, before the slower work on each. `eye` is where someone is about to stand. */
export function elementsOf(tiles: { x: number; y: number; data: ArrayBuffer }[], choose = (all: Element[]) => all, eye?: [lat: number, lon: number]): Found {
  const found: Found = { buildings: [], parts: [], ground: [], shops: [], named: [], sea: false, homes: [], shopping: [] };
  /** Buildings on the edge of a tile are in both tiles, whole or in part. Each is kept once, and a whole one wins over its parts. */
  const houses = new Map<string, { ring: Point[]; element: Element }>(), cut: { ring: Point[]; element: Element }[] = [];
  /** Churches, castles and other sights, to tell the buildings they stand in what they are. */
  const spots: Sight[] = [];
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
      if (p.hide_3d) return;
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
      if (p.layer) tags.layer = String(p.layer);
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
      if (/^(place_of_worship|castle|town_hall|museum|college|attraction|monument)$/.test(String(p.class))) spots.push({ lat, lon, name, kind: String(p.class), faith: text(p.subclass) });
      if (/^(shop|cafe|restaurant|fast_food|bar|beer|bakery|grocery|clothing_store|alcohol_shop|ice_cream|pharmacy|bank|cinema|laundry|hairdresser|music|art_gallery|butcher|florist|furniture|books|library|post|lodging|theatre)$/.test(String(p.class))) found.shops.push({ id: `n${id || ++made}`, name, kind: String(p.subclass ?? p.class), at: [lat, lon] });
    });
    each("place", ({ properties: p }, points) => {
      const name = text(p["name:en"]) ?? text(p["name:latin"]) ?? text(p.name), [q] = points[0] ?? [];
      if (name && q && /^(city|town|village|suburb|hamlet|quarter|neighbourhood|island)$/.test(String(p.class))) { const { lat, lon } = place(q); found.named.push({ name, kind: String(p.class), at: [lat, lon] }); }
    });
  }
  const whole = [...houses.values()], near = whole.map(({ ring }) => [Math.min(...ring.map((q) => q[0])), Math.min(...ring.map((q) => q[1])), Math.max(...ring.map((q) => q[0])), Math.max(...ring.map((q) => q[1]))]);
  found.buildings = whole.map((h) => h.element);
  for (const { ring, element } of cut) {
    const x = ring.reduce((n, q) => n + q[0], 0) / ring.length, y = ring.reduce((n, q) => n + q[1], 0) / ring.length;
    if (!near.some(([a, b, c, d]) => x >= a && x <= c && y >= b && y <= d)) found.buildings.push(element);
  }
  found.buildings = choose(found.buildings);
  name(found.buildings, spots);
  return found;
}
