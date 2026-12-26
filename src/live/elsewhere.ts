// Outside Britain the open map also seldom says how high a house is or what is on top of it. This gives each one the roof that is usual where it stands:
// low clay tiles around the Mediterranean, steep gables toward the street in Germany and Flanders, slate in northern France, timber houses in the north.
// None of it is recorded anywhere, so it is a likely guess, the same one every time.
import { STYLES } from "opencities/engine";
import { missing, terraces, Used, type Plots } from "./british.ts";
import { churches, worship } from "./sacred.ts";
import { area, areas, fill, flat, frame, Grid, half, METERS, middle, pairs, pick, roll, wings, type P, type Part, type Scene } from "./shapes.ts";
import type { Element, Found } from "./tiles.ts";

/** Roofs and walls as OpenCities numbers them. 4 is an ordinary wall with separate windows. */
const FLAT = 0, HIP = 1, GABLE = 3, PLAIN = 3, WINDOWS = 4, SACRED = 7;

type Roofs = {
  /** How far a roof rises for each meter from the wall to the ridge. */
  pitch: number;
  /** How many houses have a roof that slopes on every side, and how many turn their gable to the street, from 0 to 1. */
  hip: number; gable: number;
  /** Floors of a house in the middle of an old town. Left out where the middle of a town is modern. */
  old?: [least: number, most: number];
  /** Meters of roof on a church tower. */
  spire: number;
  /** How many houses have a flat roof, from 0 to 1. */
  flat?: number;
  tiles?: string[]; stone?: string[];
};
const SLATES = ["#565c64", "#626870", "#4e545c", "#6b6f74", "#7d5a48", "#5a6068"], SHINGLES = STYLES.newengland.tiles, PALE = ["#cfc3ac", "#d6cab2", "#c4b89f", "#cdbfa2"], WHITE = ["#ece6d8", "#e6dcc6", "#efe9dc", "#e3d3ae"];
const ROOFS: Record<string, Roofs> = {
  rome: { pitch: 0.36, hip: 0.4, gable: 0.06, old: [3, 4], spire: 2.5, stone: PALE },
  portugal: { pitch: 0.42, hip: 0.55, gable: 0.05, old: [2, 4], spire: 3, stone: WHITE },
  paris: { pitch: 0.86, hip: 0.35, gable: 0.05, old: [3, 4], spire: 16, tiles: SLATES, stone: PALE },
  lowlands: { pitch: 1.15, hip: 0.12, gable: 0.62, old: [2, 3], spire: 17, tiles: ["#8f5240", "#9a5b46", "#7e4a3b", "#a0634c", "#5d6167"], stone: ["#a98a68", "#b39a78", "#a07a5e"] },
  hallertau: { pitch: 0.98, hip: 0.12, gable: 0.5, old: [2, 3], spire: 14, stone: WHITE },
  prague: { pitch: 0.82, hip: 0.32, gable: 0.24, old: [2, 4], spire: 8, stone: WHITE },
  warsaw: { pitch: 0.7, hip: 0.3, gable: 0.15, old: [2, 4], spire: 8, stone: WHITE },
  nordic: { pitch: 0.74, hip: 0.16, gable: 0.25, old: [2, 3], spire: 13, stone: WHITE },
  rio: { pitch: 0.42, hip: 0.4, gable: 0.1, old: [1, 2], spire: 4, stone: WHITE },
  tokyo: { pitch: 0.48, hip: 0.5, gable: 0.4, spire: 5 },
  sydney: { pitch: 0.46, hip: 0.7, gable: 0.3, spire: 8 },
  astana: { pitch: 0.6, hip: 0.3, gable: 0.4, spire: 6 },
  singapore: { pitch: 0.55, hip: 0.5, gable: 0.4, spire: 5 },
  honolulu: { pitch: 0.4, hip: 0.6, gable: 0.4, spire: 5 },
  dallas: { pitch: 0.55, hip: 0.55, gable: 0.4, spire: 8 },
  newengland: { pitch: 0.76, hip: 0.12, gable: 0.5, spire: 13, stone: WHITE },
  boston: { pitch: 0.7, hip: 0.2, gable: 0.4, spire: 12, tiles: SHINGLES },
  chicago: { pitch: 0.7, hip: 0.25, gable: 0.6, spire: 12, tiles: SHINGLES },
  vancouver: { pitch: 0.55, hip: 0.3, gable: 0.5, spire: 10 },
  mumbai: { pitch: 0.36, hip: 0.5, gable: 0.4, spire: 6, flat: 0.45, stone: WHITE },
  country: { pitch: 0.6, hip: 0.35, gable: 0.4, spire: 8 },
};
/** Flat-roofed places where few houses have more than six floors. */
const LOW = new Set(["maghreb", "baghdad", "karbala", "desert", "punjab", "islands", "himalaya"]);
/** Meters from the middle of a town that is still its old part. */
const OLD: Record<string, number> = { city: 1300, town: 650, village: 300, suburb: 160 };
const LEVEL = ["#a8a49c", "#96938d", "#b7b3aa", "#8a8782"];

/** Rows of houses that share their walls, right at the pavement. */
const ROWS: Plots = (k) => [1, 6.4 + 3 * k, 0, 10 + 2 * k, 0.4, 1];
/** Narrow, deep houses, wall to wall, with more of them behind. */
const CLOSE: Plots = (k) => [1, 6 + 3 * k, 0, 11 + 2 * k, 0.3, 2];
const VILLAS: Plots = (k) => (k < 0.6 ? [1, 10.5, 4.5, 9.5, 3, 0] : [1, 9, 3.5, 11, 2.4, 0]);
/** Houses with a lawn in front. */
const LAWNS: Plots = (k) => (k < 0.6 ? [1, 14, 4, 9.5, 7, 0] : [1, 12, 3.5, 11, 6, 0]);
const PLOTS: Record<string, Plots> = {
  ...Object.fromEntries(["rome", "portugal", "rio", "maghreb", "islands", "karbala", "baghdad", "paris", "lowlands"].map((k) => [k, ROWS])),
  ...Object.fromEntries(["tokyo", "singapore", "mumbai", "punjab", "hong-kong", "tel-aviv", "himalaya"].map((k) => [k, CLOSE])),
  ...Object.fromEntries(["newengland", "sydney", "dallas", "vancouver", "honolulu", "chicago", "boston", "san-francisco"].map((k) => [k, LAWNS])),
};
/** Meters around the middle of a town where every street has houses. */
const LIVED: Record<string, number> = { city: 3500, town: 1300, suburb: 900, village: 350 };

/** Meters around someone in which the rows are laid out closely, and the most houses made up for a square. */
const CLOSELY = 700, MOST = 20_000;

/** Houses for streets where nobody has mapped any. Many towns in Asia, Africa and Latin America have their streets on the open map and few houses. */
function fillIn(scene: Scene, found: Found, to: (q: [number, number]) => P, style: string, eye: P, whole: boolean) {
  const mapped = scene.buildings.map((b) => { const ring = pairs(b.slice(2) as number[]); return { ring, size: Math.abs(area(ring)) / 4, mid: middle(ring) }; });
  const wet = areas(scene.water.map(pairs)), park = areas(scene.green.map(pairs)), houses = new Map<string, number>(), streets = new Map<string, number>(), cell = (v: number) => Math.floor(v / 300), off = ([x, y]: P) => Math.max(Math.abs(x - eye[0]), Math.abs(y - eye[1]));
  // How many houses and how many meters of street there are around each spot, in a square of 450 meters. A block of flats counts for several houses.
  const count = (into: Map<string, number>, [x, y]: P, n: number) => { for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) { const k = `${cell(x) + i},${cell(y) + j}`; into.set(k, (into.get(k) ?? 0) + n); } };
  for (const { mid, size } of mapped) count(houses, mid, Math.min(2.5, Math.max(0.3, size / 150)));
  for (const [w, ...l] of scene.roads) if (w >= 4 && w <= 11) for (let i = 0; i + 3 < l.length; i += 2) count(streets, [l[i], l[i + 1]], Math.hypot(l[i + 2] - l[i], l[i + 3] - l[i + 1]) / 2);
  const line = (r: { lat: number; lon: number }[]) => r.map((q) => to([q.lat, q.lon])), homes = areas(found.homes.map(line)), shops = areas(found.shopping.map(line));
  const towns = found.named.filter((n) => LIVED[n.kind]).map((n) => { const [x, y] = to(n.at); return { x, y, far: LIVED[n.kind] * 2 }; });
  /** With a house for every 50 meters of street an area is mapped, or for every 25 where houses stand wall to wall, and an empty spot is a square or a yard. With a kilometer of street it is a town. */
  const living = (x: number, y: number) => {
    const k = `${cell(x)},${cell(y)}`, long = streets.get(k) ?? 0;
    return (houses.get(k) ?? 0) * (PLOTS[style] === CLOSE ? 25 : 50) < long && (long > 1000 || homes(x, y) || shops(x, y) || towns.some((t) => Math.hypot(t.x - x, t.y - y) < t.far));
  };
  const flats = style === "mumbai" || style === "punjab" || style === "hong-kong" || style === "tel-aviv" ? 2.6 : 1.4, parts = scene.parts.map((p) => pairs(p.slice(10) as number[]));
  // First the streets around someone, wall to wall and with houses behind, and then the fronts of the rest of the town. The nearest streets come first, in case there are too many.
  const away = (e: Element) => (e.geometry ?? []).reduce((least, q) => Math.min(least, Math.hypot(...to([q.lat, q.lon]).map((v, i) => v - eye[i]))), Infinity);
  const ground = found.ground.filter((e) => e.tags.highway).map((e) => [away(e), e] as const).sort((a, b) => a[0] - b[0]).map(([, e]) => e), plots = PLOTS[style] ?? VILLAS, packed = plots === ROWS || plots === CLOSE;
  let left = MOST;
  // Where a crowded city has only its largest houses left, farther out, a gap says nothing.
  for (const close of whole ? [true, false] : [true]) {
    const edge = CLOSELY * 2, mine = (q: P) => (close ? off(q) < edge : off(q) > edge - 30), used = new Used(close ? 4 : 8);
    used.streets(close ? scene.roads.filter((r) => { const l = pairs(r.slice(1)); return [0, 1].every((i) => Math.min(...l.map((q) => q[i])) < eye[i] + edge && Math.max(...l.map((q) => q[i])) > eye[i] - edge); }) : scene.roads);
    for (const { ring, mid } of mapped) if (mine(mid)) used.over(ring, 2, (x, y) => used.add(x, y));
    for (const ring of parts) if (mine(ring[0])) used.over(ring, 2, (x, y) => used.add(x, y));
    const made = missing({ ...found, ground }, to, mapped, used, (x, y) => !mine([x, y]) || wet(x, y) || park(x, y), living, { plots: close ? plots : (k) => [...plots(k).slice(0, 5), 0] as unknown as ReturnType<Plots>, streets: /^(residential|living_street|pedestrian|tertiary|secondary|service)$/, most: left, packed });
    left -= made.length;
    made.forEach((ring, n) => scene.buildings.push([0, half(3.4 + 3 * Math.floor(roll(n, 50) * flats)), ...flat(ring)]));
    if (left < 500) return;
  }
}

/** Trees for each house, and more along the lanes where they are 2 or more. */
const LEAFY: Record<string, number> = { newengland: 3.4, vancouver: 3, boston: 2, chicago: 2.2, honolulu: 2, nordic: 2, sydney: 1.6, country: 1.5, astana: 1.4, dallas: 1.3, hallertau: 1.1, warsaw: 1.1, england: 1, prague: 0.9, singapore: 0.8, lowlands: 0.7, paris: 0.7, mumbai: 0.5, rio: 0.5, portugal: 0.4, rome: 0.35, "tel-aviv": 0.4, tokyo: 0.2, punjab: 0.2 };
/** The most trees added to a square. */
const TREES = 22_000;
/** The trees of a square, with those in gardens and beside lanes added. The open map has only a few of them. */
function planted(scene: Scene, trees: Int16Array, style: string, to: P): Int16Array {
  const each = LEAFY[style] ?? 0, houses = [...scene.buildings.map((b) => pairs(b.slice(2) as number[])), ...scene.parts.filter((p) => !p[1]).map((p) => pairs(p.slice(10) as number[]))].map((ring) => ({ ring, mid: middle(ring) }));
  if (!each) return trees;
  const used = new Used(), wet = areas(scene.water.map(pairs)), more: number[] = [];
  used.streets(scene.roads);
  for (const { ring } of houses) used.over(ring, 3, (x, y) => used.add(x, y));
  const plant = (x: number, y: number, tall: number) => { if (used.has(x, y) || wet(x, y)) return; used.add(x, y); more.push(Math.round(x), Math.round(y), Math.round(tall * 10)); };
  const near = houses.map((h) => [Math.hypot(h.mid[0] - to[0], h.mid[1] - to[1]), h] as const).sort((a, b) => a[0] - b[0]);
  for (const [, { ring, mid }] of near) {
    if (more.length > TREES * 2) break;
    const n = Math.round(mid[0] * 7 + mid[1] * 13), f = frame(ring), tries = Math.floor(each + roll(n, 60));
    for (let k = 0; k < tries; k++) {
      const turn = roll(n, 61 + k) * 2 * Math.PI, out = Math.max(f.long, f.wide) / 2 + 7 + 22 * roll(n, 71 + k);
      plant(mid[0] + Math.cos(turn) * out, mid[1] + Math.sin(turn) * out, 4 + 8 * roll(n, 81 + k) ** 1.4);
    }
  }
  let n = 0;
  if (each >= 2) for (const [w, ...l] of scene.roads) for (let i = 0; w <= 9 && i + 3 < l.length; i += 2) {
    const [x, y, a, b] = l.slice(i, i + 4), d = Math.hypot(a - x, b - y) || 1, dx = (a - x) / d, dy = (b - y) / d;
    for (let s = 14 * roll(++n, 90); s < d && more.length < TREES * 3; s += 26) for (const o of [1, -1]) if (roll(++n, 91) < 0.5) { const q = o * (w + 8 + 9 * roll(n, 92)); plant(x + dx * s - dy * q, y + dy * s + dx * q, 6 + 8 * roll(n, 93)); }
  }
  const list = new Int16Array(trees.length + more.length);
  list.set(more);
  list.set(trees, more.length);
  return list;
}

/** Changes the plain blocks of a square into houses with the roofs that are usual there. Tall and modern buildings stay as OpenCities draws them. `thinned` says that some of its houses were left out. Returns its trees with those of the gardens added. */
export function elsewhere(scene: Scene, trees: Int16Array, found: Found, center: P, style: string, eye: P = center, thinned = false): Int16Array {
  const [lat0, lon0] = center, kx = METERS * Math.cos((lat0 * Math.PI) / 180) * 2, to = ([lat, lon]: [number, number]): P => [(lon - lon0) * kx, (lat - lat0) * METERS * 2];
  fillIn(scene, found, to, style, to(eye), !thinned);
  const usual = ROOFS[style], tiles = usual?.tiles ?? STYLES[style]?.tiles;
  const told = new Map<string, Element>(found.buildings.map((e) => [`${e.type[0]}${e.id}`, e])), last = () => scene.parts.reduce((n, p) => Math.max(n, Number(p[8])), 0);
  scene.parts = worship(scene, told, last(), center);
  // Where nobody wrote down a height, OpenCities guesses ten floors or more for a large building. That is right beside other towers, and wrong in the middle of old Cairo or Bangkok.
  const known = (b: Scene["buildings"][number]) => Boolean(told.get(String(b[0]))?.tags.height), towers = new Grid<true>(600), most = LOW.has(style) ? 28 : 40;
  for (const b of scene.buildings) if (b[1] > 56 && known(b)) towers.add(b[2], b[3], true);
  for (const b of scene.buildings) if (b[1] > most && !known(b) && towers.near(b[2], b[3]).length < 4) b[1] = most - 14 + 2 * Math.floor(8 * roll(Math.round(b[2] + b[3]), 1));
  if (!usual || !tiles) {
    // Flat roofs. Low houses have windows in a wall, never the glass fronts of offices.
    let own = last();
    const low = scene.buildings.filter((b) => b[1] <= 28 && Math.abs(area(pairs(b.slice(2) as number[]))) < 6000), kept = new Set(low);
    scene.buildings = scene.buildings.filter((b) => !kept.has(b));
    scene.parts.push(...low.map(([id, high, ...ring]): Part => [high, 0, FLAT, 0, 0, WINDOWS, "", "", ++own, id, ...ring]));
    return planted(scene, trees, style, to(eye));
  }
  const { pitch, hip, gable, old, spire, flat: level = 0 } = usual;
  const towns = found.named.filter((n) => OLD[n.kind]).map((n) => { const [x, y] = to(n.at); return { x, y, far: OLD[n.kind] * 2, city: n.kind === "city" || n.kind === "town" }; });
  const all = scene.buildings.map((b, n) => { const ring = pairs(b.slice(2) as number[]); return { id: b[0], high: b[1] / 2, known: Boolean(told.get(String(b[0]))?.tags.height), ring, n, size: Math.abs(area(ring)) / 4, mid: middle(ring), whole: b }; });
  const { root, members, shares } = terraces(all, 900), rarely = Math.min(1, 5000 / Math.max(1, all.length));
  const inside = ([x, y]: P) => (old ? towns.find((t) => Math.hypot(t.x - x, t.y - y) < t.far) : undefined);
  let group = last();
  // Someone modeled these section by section, but seldom says what the walls are. In an old town they aren't glass.
  for (const p of scene.parts) {
    if (p[5] || !inside([Number(p[10]), Number(p[11])])) continue;
    p[5] = Number(p[0]) / 2 > Math.sqrt(Math.abs(area(pairs(p.slice(10) as number[]))) / 4) * 2 ? SACRED : WINDOWS;
    p[6] ||= pick(usual.stone ?? PALE, roll(Number(p[8]), 1));
    p[7] ||= pick(tiles, roll(Number(p[8]), 2));
  }
  const added: Part[] = [], rest: typeof scene.buildings = [];

  all.forEach((b, i) => {
    const { ring, size, mid, n } = b, mine = root(i), together = members.get(mine)!, town = inside(mid);
    // Halls and offices.
    if (!town && ((b.known && b.high > 14) || size > 420)) return void rest.push(b.whole);
    const own = ++group, cover = pick(tiles, roll(town ? mine : n, 7) * 0.5 + roll(n, 8) * 0.5);
    const put = (top: number, base: number, roof: number, rise: number, turn: number, look: number, paint: string, r: P[], wall = "") => added.push([half(top), base ? half(base) : 0, roof, half(rise), turn, look, wall, paint, own, b.id, ...flat(r)]);
    // A belfry or a gate tower, and then palaces and warehouses.
    if (town && b.known && b.high > 24 && b.high > Math.sqrt(size) * 2.2) {
      const cap = Math.min(spire, Math.sqrt(size) * 1.1), stone = pick(usual.stone ?? PALE, roll(n, 9));
      put(b.high - cap, 0, FLAT, 0, 0, SACRED, cover, ring, stone);
      return put(b.high, b.high - cap, HIP, cap, 0, PLAIN, cover, ring, stone);
    }
    if (town && ((b.known && b.high > 34) || size > 9000)) return put(b.high, 0, FLAT, 0, 0, WINDOWS, cover, ring);
    // Garages and sheds.
    if (size < 30 && together < 3 && !(b.known && b.high > 4.5)) return put(2.6, 0, FLAT, 0, 0, PLAIN, pick(LEVEL, roll(n, 10)), ring);

    if (roll(n, 15) < level) return put(b.known ? b.high : 3.4 + (size > 50 && roll(n, 16) < 0.6 ? 3 : 0), 0, FLAT, 0, 0, WINDOWS, pick(LEVEL, roll(n, 10)), ring);
    const floors = town && old ? old[0] + Math.floor(roll(n, 11) * (old[1] - old[0] + (town.city ? 1 : 0))) : size > 70 && roll(Math.round(mid[0] / 260) * 7919 + Math.round(mid[1] / 260) * 104_729, 1) < 0.6 ? 2 : 1;
    let eaves = floors * 3 + 0.2 + 0.7 * roll(n, 12);
    const parts = wings(ring).sort((p, q) => Math.abs(area(q)) - Math.abs(area(p))), shared = together > 1 ? shares(ring) : null, facing = roll(n, 13) < gable;
    parts.forEach((r, k) => {
      const f = frame(r), full = fill(r), across = shared !== null && Math.abs(shared[0] * f.ax + shared[1] * f.ay) > 0.7;
      // The ridge follows the street, so it runs across the walls between neighbors, unless the house turns its gable to the street.
      const turned = shared !== null && f.long < f.wide * 2.6 && across !== facing, span = (turned ? f.long : f.wide) / 4, rise = Math.min(9, Math.max(0.8, span * pitch));
      if (b.known && !k) eaves = Math.max(2.5, b.high - rise * 0.6);
      // Too odd a shape to have one roof that fits.
      if (full < 0.52 || span > 17) return put(eaves + 0.4, 0, FLAT, 0, 0, WINDOWS, cover, r);
      const low = k ? 0.4 : 0, ridged = full > 0.76 && (shared !== null || roll(n, 14) > hip);
      put(eaves + rise - low, 0, ridged ? GABLE : HIP, rise, ridged && turned ? 1 : 0, WINDOWS, cover, r);
      if (k || roll(n, 17) > 0.62 * rarely || f.long < 10) return;
      // A chimney beside the ridge.
      const [cl, cw] = [(f.l0 + f.l1) / 2, (f.w0 + f.w1) / 2], out = ((ridged ? 0.6 : 0.2) * (turned ? f.wide : f.long)) / 2, s = roll(n, 18) < 0.5 ? 1 : -1, at = turned ? f.at(cl + 1.4, cw + out * s) : f.at(cl + out * s, cw + 1.4);
      const box = [[-0.8, -0.8], [0.8, -0.8], [0.8, 0.8], [-0.8, 0.8]].map(([p, q]): P => [at[0] + p * f.ax - q * f.ay, at[1] + p * f.ay + q * f.ax]);
      put(eaves + rise + 0.8, eaves + rise * 0.5, FLAT, 0, 0, PLAIN, "#8a7a6c", area(box) * area(ring) < 0 ? box.reverse() : box);
    });
  });
  scene.parts = [...churches(scene, told, group, SACRED, usual.stone ?? PALE, () => tiles, spire), ...added];
  scene.buildings = rest;
  return planted(scene, trees, style, to(eye));
}
