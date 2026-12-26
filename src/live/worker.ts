// Makes one square of the world, away from the page so nothing on it stops while this works.
import type { Region } from "opencities/engine";
import { ROADS } from "opencities/builder/roads.mjs";
import { buildScene, halfOf } from "opencities/builder/scene.mjs";
import { boxOf, insideOf, project } from "opencities/builder/geo.mjs";
import { cut } from "opencities/engine/squares.ts";
import { STYLES } from "opencities/engine/styles.ts";
import { british } from "./british.ts";
import { cellOf, DETAIL, ZOOM } from "./grid.ts";
import { heightsFor } from "./heights.ts";
import { elementsOf, type Element, type Named } from "./tiles.ts";
import { lanes } from "./lanes.ts";
import { elsewhere } from "./elsewhere.ts";
import { thin } from "./thin.ts";
import "./styles.ts";

// Drives and car park lanes. OpenCities leaves them out, and five meters would make them streets for people on foot, with stone slabs.
(ROADS as Record<string, number>).service ??= 4;

export type Ask = { job: number; region: Region; style: string; tiles: string; /** Where someone is about to stand, in or near this square. */ eye?: [number, number] };
export type Made = { job: number; error?: string; place?: Record<string, unknown>; files?: Record<string, string>; /** The streets, to draw over the ground's own colors. */ roads?: number[][]; blocks?: number[][]; trees?: ArrayBuffer; named?: Named[]; /** Where every house was kept, if there were too many for all of the square. */ thinned?: [number, number]; took?: Record<string, number> };

// The builder hands trees over as a Node buffer.
(globalThis as unknown as { Buffer: unknown }).Buffer = { from: (b: ArrayBuffer) => b };
/** Heights as whole decimeters above `low`, each written as the change from the one before it. */
function stepsOf(up: Float32Array, low: number) { let before = 0; return Array.from(up, (v) => { const d = Math.round((v - low) * 10), s = d - before; before = d; return s; }); }
const SOURCES = [
  { name: "OpenStreetMap contributors", license: "ODbL-1.0", url: "https://www.openstreetmap.org/copyright", used: "Buildings, streets, water and parks" },
  { name: "OpenMapTiles", license: "CC-BY 4.0", url: "https://openmaptiles.org/", used: "How the tiles are laid out" },
  { name: "ESA WorldCover", license: "CC-BY 4.0", url: "https://esa-worldcover.org", used: "Colors of the ground. Contains modified Copernicus Sentinel data 2021, processed by the ESA WorldCover consortium" },
  { name: "Mapzen, USGS and others", license: "Open data", url: "https://github.com/tilezen/joerd/blob/master/docs/attribution.md", used: "Ground heights" },
];

async function tile(url: string, tries = 3): Promise<ArrayBuffer | null> {
  for (let k = 0; ; k++) try {
    const r = await fetch(url);
    // Open sea and empty land have no tile.
    if (r.status === 404 || r.status === 204) return null;
    if (!r.ok) throw new Error(`The map answered ${r.status}.`);
    return await r.arrayBuffer();
  } catch (e) { if (k >= tries) throw e; await new Promise((r) => setTimeout(r, 500 * 2 ** k)); }
}

async function make({ region, style, tiles, eye }: Ask): Promise<Omit<Made, "job">> {
  const cell = cellOf(region.id)!, k = 2 ** (DETAIL - ZOOM), { center, reach } = region, half = halfOf(reach), across = Math.round((2 * half) / 32) + 1;
  const spots = Array.from({ length: k * k }, (_, i) => ({ x: cell.x * k + (i % k), y: cell.y * k + Math.floor(i / k) }));
  const read = async (s: { x: number; y: number }) => ({ ...s, data: await tile(tiles.replace("{z}", String(DETAIL)).replace("{x}", String(s.x)).replace("{y}", String(s.y))) });
  const has = (t: Awaited<ReturnType<typeof read>>): t is typeof t & { data: ArrayBuffer } => Boolean(t.data);
  const t0 = performance.now();
  const [got, up] = await Promise.all([
    Promise.all(spots.map(read)),
    heightsFor(center, half, across),
  ]);
  let thinned = false;
  const t1 = performance.now(), found = elementsOf(got.filter(has), (all) => { const some = thin(all, eye ?? region.center); ({ thinned } = some); return some.kept; }, eye ?? region.center), t2 = performance.now();
  // The neighbors are usually on their way already, for their own squares. Without them the building only stays plain.
  if (found.beside.length) {
    const next: Awaited<ReturnType<typeof read>>[] = await Promise.all(found.beside.slice(0, 6).map(read)).catch(() => []);
    found.hear(next.filter(has));
  }
  // The sea is flat, and the terrain tiles hold its bed.
  if (found.sea) {
    const p = project(center), line = (e: Element) => (e.geometry ?? e.members!.find((m) => m.role === "outer")!.geometry).map(p.to), isles = (e: Element) => (e.members ?? []).filter((m) => m.role === "inner").map((m) => insideOf(m.geometry.map(p.to)));
    const seas = found.ground.filter((e) => e.tags.sea).map((e) => { const r = line(e); return { box: boxOf(r), on: insideOf(r), isles: isles(e) }; }), step = (2 * half) / (across - 1);
    for (let j = 0; j < across; j++) for (let i = 0; i < across; i++) {
      const q: [number, number] = [(i * step - half) * 2, (half - j * step) * 2], n = j * across + i;
      if (seas.some(({ box, on, isles }) => q[0] >= box[0] && q[0] <= box[2] && q[1] >= box[1] && q[1] <= box[3] && on(q) && !isles.some((o) => o(q)))) up[n] = 0;
      // The shore itself never dips under the water beside it.
      else if (up[n] < 0.5 && up[n] > -30) up[n] = 0.5;
    }
  }
  const low = Math.floor(up.reduce((a, b) => Math.min(a, b), Infinity)), hills = { half, across, low, steps: stepsOf(up, low) };
  const { scene, trees: planted, counts } = buildScene({ center, reach, kind: "city", map: { buildings: found.buildings, parts: found.parts, ground: found.ground, beyond: false }, hills: hills as never, home: undefined, most: Infinity });
  // Houses, shops and gardens as they usually are in Britain and Ireland, and as they usually are elsewhere. See british.ts and elsewhere.ts.
  // Places of worship have bare walls in OpenCities. Elsewhere they get arched windows. See src/fronts.ts.
  const isles = /^live\/(gb|ie)\//.test(region.id), wild = new Int16Array(planted as unknown as ArrayBuffer);
  if (!isles) for (const p of scene.parts as (number | string)[][]) if (p[5] === 3) p[5] = 7;
  const trees = (isles ? british(scene as never, wild, found, center) : elsewhere(scene as never, wild, found, center, style, eye, thinned)).buffer as ArrayBuffer;
  const blocks = [...(scene.buildings as number[][]).map((r) => r.slice(2)), ...(scene.parts as number[][]).map((r) => r.slice(10))];
  scene.roads = lanes(scene.roads as number[][], blocks) as never;
  const edge = half * 2;
  // All of it is land, with the sea painted on top.
  Object.assign(scene, { land: [[-edge, -edge, edge, -edge, edge, edge, -edge, edge]], inland: !found.sea });
  const t3 = performance.now(), { base, spots: list, rows, details } = cut(scene, center, STYLES[style]?.tiles);
  const made = `v${region.id.split("/")[2]}`, files: Record<string, string> = { [`squares/${made}/base.json`]: JSON.stringify(base) };
  for (const s of list) files[`squares/${made}/${s.key}.json`] = JSON.stringify(rows.get(s.key));
  for (const [id, parts] of details) files[`squares/${made}/${id}.json`] = JSON.stringify(parts);
  files["street.json"] = JSON.stringify({ timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone, shops: found.shops });
  const place = { id: region.id, name: region.name, region: null, country: "", kind: "city", center, reach, style, maintainers: [], photos: [0.01, 0.02, half], sources: SOURCES, counts, squares: { made, spots: list } };
  return { place, files, roads: scene.roads as number[][], blocks, trees, named: found.named, thinned: thinned ? eye ?? region.center : undefined, took: { fetch: t1 - t0, read: t2 - t1, build: t3 - t2, cut: performance.now() - t3 } };
}

self.onmessage = async ({ data }: MessageEvent<Ask>) => {
  try {
    const made = await make(data);
    (self as unknown as Worker).postMessage({ job: data.job, ...made } satisfies Made, made.trees ? [made.trees] : []);
  } catch (e) { (self as unknown as Worker).postMessage({ job: data.job, error: e instanceof Error ? e.message : String(e) } satisfies Made); }
};
