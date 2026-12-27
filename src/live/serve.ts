// Answers the engine's requests for a live square as if it were a folder on the site, and tells every city what lies around it.
import type { Region } from "opencities/engine";
import { cellAt, cellOf, holds, isLive, metersBetween, regionOf, regionsAround, touch } from "./grid.ts";
import { type Begin, mainStreet } from "./start.ts";
import { type Known, styleFor } from "./styles.ts";
import type { Named } from "./tiles.ts";
import { STYLES } from "opencities/engine";
import type { Asked, Painted } from "./satellite.ts";
import { sharing } from "./together.ts";
import type { Ask, Made } from "./worker.ts";

const TILES = "https://tiles.openfreemap.org/planet";
/** How many squares stay in memory. Someone turning around finds them ready. */
const KEEP = 14;

let known: Known[] = [], cities: Region[] = [], source: Promise<string> | null = null;
/** The newest map of the world has its date in its address. */
const newest = () => (source ??= fetch(TILES).then(async (r) => { if (!r.ok) throw new Error(`The world map answered ${r.status}.`); return (await r.json()).tiles[0] as string; }).catch((e) => { source = null; throw e; }));

type Job = { ask: Omit<Ask, "tiles" | "job">; done: (m: Made) => void; fail: (e: Error) => void };
const queue: Job[] = [], workers: { worker: Worker; busy: Job | null }[] = [];
let jobs = 0;
function next() {
  for (const w of workers) if (!w.busy && queue.length) {
    const job = (w.busy = queue.shift()!), end = (f: () => void) => { w.busy = null; f(); next(); };
    void newest().then((tiles) => {
      w.worker.onmessage = ({ data }: MessageEvent<Made>) => end(() => (data.error ? job.fail(new Error(data.error)) : job.done(data)));
      w.worker.onerror = (e) => { e.preventDefault(); w.worker.terminate(); w.worker = hire(); end(() => job.fail(new Error(e.message || "This part of the world could not be made."))); };
      w.worker.postMessage({ ...job.ask, tiles, job: ++jobs } satisfies Ask);
    }, (e) => end(() => job.fail(e)));
  }
}
const hire = () => new Worker(new URL("./worker.ts", import.meta.url), { type: "module" });

const ready = new Map<string, Promise<Made>>();
let eye: [number, number] | undefined;
/** Says where someone is about to stand, so a crowded city has all its houses there. A square that left some of them out is made again. */
export async function lookAt(at: [number, number]) {
  eye = at;
  const { id } = regionOf(cellAt(at)), { thinned } = (await ready.get(id)?.catch(() => null)) ?? {};
  if (thinned && metersBetween(thinned, at) > 500) { ready.delete(id); for (const k of painting.keys()) if (k.startsWith(`${id} `)) painting.delete(k); }
}
/** Makes a square once, and keeps it for a while. */
export function cell(id: string) {
  let made = ready.get(id);
  if (made) { ready.delete(id); ready.set(id, made); return made; }
  const at = cellOf(id)!, region = regionOf(at);
  made = new Promise<Made>((done, fail) => { queue.push({ ask: { region, style: styleFor(region.center, known), eye }, done, fail }); next(); });
  ready.set(id, made);
  made.catch(() => ready.delete(id));
  for (const old of ready.keys()) { if (ready.size <= KEEP) break; ready.delete(old); }
  return made;
}

const painting = new Map<string, { picture: Promise<Blob | null>; done: (b: Blob | null) => void }>();
let painter: Worker | null = null;
/** The ground of a square as the satellite saw it, or null where there is no picture. */
async function ground(id: string, size: number) {
  const key = `${id} ${size}`, old = painting.get(key);
  if (old) return old.picture;
  const { place, roads, blocks } = await cell(id);
  if (!painter) {
    painter = new Worker(new URL("./satellite.ts", import.meta.url), { type: "module" });
    painter.onmessage = ({ data }: MessageEvent<Painted>) => { painting.get(data.id)?.done(data.picture); if (!data.picture) painting.delete(data.id); };
  }
  let done!: (b: Blob | null) => void;
  const picture = new Promise<Blob | null>((ok) => { done = ok; });
  painting.set(key, { picture, done });
  for (const k of painting.keys()) { if (painting.size <= KEEP) break; painting.delete(k); }
  painter.postMessage({ id: key, center: place!.center as [number, number], half: (place!.photos as number[])[2], size, roads: roads!, blocks: blocks!, roofs: STYLES[place!.style as string].roofs } satisfies Asked);
  return picture;
}
/** One gray dot. The engine wants three photos, and here one covers everything. */
const DOT = Uint8Array.from(atob("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNoaGj4DwAFhAKAjM1mJgAAAABJRU5ErkJggg=="), (c) => c.charCodeAt(0));

/** The squares around a map that show something it doesn't. */
export function around(area: Region) {
  const steps = Math.ceil(area.reach / regionOf(cellAt(area.center)).reach / 2) + 1;
  return regionsAround(area.center, steps).filter((r) => r.id !== area.id && touch(area, r) && !cities.some((c) => holds(c, r)));
}
const small = ({ id, name, center, reach, border, link, preferred }: Region) => ({ id, name, center, reach, border, link, preferred });
const json = (body: string) => new Response(body, { headers: { "content-type": "application/json" } });

async function live(id: string, file: string) {
  if (file === "edits-light.json" || file === "edits.json") return json('{"buildings":{},"businesses":[]}');
  if (file === "facts.json") return json("{}");
  const photo = /^(near|mid|far)(-small)?\.webp$/.exec(file);
  if (photo) {
    if (photo[1] !== "far") return new Response(DOT, { headers: { "content-type": "image/png" } });
    const picture = await ground(id, photo[2] ? 1024 : 2048);
    return picture ? new Response(picture) : new Response(null, { status: 404 });
  }
  const made = await cell(id);
  if (file === "place.json") {
    const own = regionOf(cellOf(id)!);
    return json(JSON.stringify({ ...made.place, beside: [...cities.filter((c) => touch(own, c)).map(small), ...around(own).map(small)] }));
  }
  if (file === "trees.bin") return new Response(made.trees!.slice(0));
  const text = made.files![file];
  return text === undefined ? new Response(null, { status: 404 }) : json(text);
}

/** Starts answering. `base` is where the hand-made cities are. */
export function serve(base: string, all: Region[], looks: Known[]) {
  cities = all; known = looks;
  while (workers.length < Math.min(2, Math.max(1, (navigator.hardwareConcurrency ?? 2) - 1))) workers.push({ worker: hire(), busy: null });
  const real = window.fetch.bind(window), start = `${base}/`;
  const shared = sharing(async (path) => { const r = await real(start + path); if (!r.ok) throw new Error(`${path} answered ${r.status}.`); return r.text(); });
  window.fetch = async (input, init) => {
    const url = typeof input === "string" ? input : input instanceof URL ? input.pathname : input.url;
    if (!url.startsWith(start)) return real(input, init);
    const [country, name, city, ...rest] = url.slice(start.length).split("/"), id = `${country}/${name}`;
    if (isLive(id)) return live(`${id}/${city}`, rest.join("/")).then((r) => { init?.signal?.throwIfAborted(); return r; });
    if (city === "squares" && rest[1]?.endsWith(".json")) {
      const text = await shared.square(id, `squares/${rest[0]}`, rest[1].slice(0, -5));
      init?.signal?.throwIfAborted();
      if (text !== null) return json(text);
    }
    if (city !== "place.json") return real(input, init);
    const r = await real(input, init);
    if (!r.ok) return r;
    const place = await r.json(), mine = cities.find((c) => c.id === id);
    shared.learn(id, place.together);
    // A hand-made city goes on into the world around it.
    return json(JSON.stringify({ ...place, together: undefined, ...(mine && { beside: [...(place.beside ?? []), ...around(mine).map(small)] }) }));
  };
}

/** Where to begin in a town: at the spot picked for it by hand, or else in its busiest street. `own` says it is the spot its map starts at by itself. */
export async function beginIn(town: [number, number], area: Region, base: string): Promise<Begin & { own?: boolean }> {
  try {
    await lookAt(town);
    if (!isLive(area.id)) {
      const { walk } = (await fetch(`${base}/${area.id}/place.json`).then((r) => r.json())) as { walk?: Begin };
      // A large map holds more than one town.
      return walk && metersBetween(walk.at, town) < 3000 ? { ...walk, own: true } : { at: town };
    }
    const { roads, blocks, trees, files } = await cell(area.id);
    return mainStreet(town, { center: area.center, roads: roads!, blocks: blocks!, trees: new Int16Array(trees!), shops: JSON.parse(files!["street.json"]).shops }) ?? { at: town };
  } catch { return { at: town }; }
}

/** The town or village someone is in or near. */
export async function nameAt(at: [number, number], id: string): Promise<string | null> {
  const made = await ready.get(id)?.catch(() => null), rank: Record<string, number> = { city: 5000, town: 2600, suburb: 1500, quarter: 900, village: 1100, neighbourhood: 700, hamlet: 600, island: 3000 };
  let best: Named | null = null, score = Infinity;
  for (const n of made?.named ?? []) { const d = Math.hypot((n.at[0] - at[0]) * 111320, (n.at[1] - at[1]) * 111320 * Math.cos((at[0] * Math.PI) / 180)) / (rank[n.kind] ?? 500); if (d < score) [best, score] = [n, d]; }
  return best?.name ?? null;
}
