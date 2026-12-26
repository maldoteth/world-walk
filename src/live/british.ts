// The open map knows where every house in Britain stands, but seldom its height, its roof or what it is made of. This gives each one what is usual where it stands:
// terraces under one long ridge, pairs with hipped roofs, wings, extensions and garages, shops in the middle of town, and trees in the gardens.
// Every street keeps its own style. None of it is recorded anywhere, so it is a likely guess, the same one every time.
import { ROADS } from "opencities/builder/roads.mjs";
import type { Element, Found } from "./tiles.ts";

export type P = [x: number, y: number];
type Row = [id: string | 0, height2: number, ...ring: number[]];
export type Part = (number | string)[];
export type Scene = { buildings: Row[]; parts: Part[]; roads: number[][]; gone?: number[]; green: number[][]; water: number[][] };
/** Roofs and walls as OpenCities numbers them, with 5 and 6 for our own houses and shops. */
const FLAT = 0, HIP = 1, GABLE = 3, SLOPE = 4, PLAIN = 3, BLOCK = 4, HOUSE = 5, SHOP = 6;
export const METERS = 111_320;

export const roll = (n: number, k: number) => { const s = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return s - Math.floor(s); };
export const pick = <T,>(list: readonly T[], r: number) => list[Math.min(list.length - 1, Math.floor(r * list.length))];
export const area = (r: P[]) => r.reduce((s, [x, y], i) => { const [a, b] = r[(i + 1) % r.length]; return s + x * b - a * y; }, 0) / 2;
export const middle = (r: P[]): P => { let x = 0, y = 0; for (const q of r) { x += q[0]; y += q[1]; } return [x / r.length, y / r.length]; };
export const flat = (r: P[]) => r.flatMap(([x, y]) => [Math.round(x * 10) / 10, Math.round(y * 10) / 10]);

const RED = ["#a1735c", "#936551", "#ab8068", "#8d6350", "#a5705a"], BUFF = ["#b9a17c", "#ab946f", "#c0ab88"], RENDER = ["#ebe5d6", "#e6ddc7", "#f0ede5", "#dfd9cc", "#e5d9c3"], FLINT = ["#a39c8f", "#978f83", "#aca596"];
const HONEY = ["#c9b48a", "#c2ac83", "#d0bd96"], GRIT = ["#a58f72", "#9b866b", "#ae9a7e"], GRANITE = ["#a7a29a", "#98948d", "#b3aca2"];
const CHURCH = ["#cfc3ac", "#c9c2b4", "#c4bba6", "#cbbfa4"];
const CLAY = ["#8f5c49", "#99654f", "#84574a", "#a06d56"], SLATE = ["#666a70", "#70737a", "#5e6268"], CONCRETE = ["#7d6a5c", "#86725f", "#716358"], LEVEL = ["#a8a49c", "#96938d", "#b7b3aa", "#8a8782"], BIG = ["#b8b0a0", "#a8745c", "#cdc6b6", "#a79f90"];

/** What old houses are built of here, and how many of them, from 0 to 1. */
function stoneOf([lat, lon]: P): [string[], number] {
  // Bath and the Cotswolds are honey-colored from end to end.
  if (Math.hypot(lat - 51.385, (lon + 2.36) * 0.62) < 0.05) return [HONEY, 0.86];
  if (lat > 51.62 && lat < 52.1 && lon > -2.2 && lon < -1.62) return [HONEY, 0.9];
  if (lat > 55) return [GRANITE, 0.5];
  if (lat > 53.2 && lon < -1.3) return [GRIT, 0.34];
  if (lat > 51.2 && lat < 52.15 && lon > -2.6 && lon < -1.4) return [HONEY, 0.25];
  if (lon < -3.4) return [GRANITE, 0.3];
  return lat < 51.6 || lon > 0 ? [FLINT, 0.16] : [RED, 0.2];
}

/** Which way the longest wall runs, and how far the outline reaches along and across it. */
export function frame(ring: P[]) {
  let long = 0, ax = 1, ay = 0;
  ring.forEach(([x, y], i) => { const [a, b] = ring[(i + 1) % ring.length], l = Math.hypot(a - x, b - y); if (l > long) { long = l; ax = (a - x) / l; ay = (b - y) / l; } });
  let l0 = Infinity, l1 = -Infinity, w0 = Infinity, w1 = -Infinity;
  for (const [x, y] of ring) { const l = x * ax + y * ay, w = y * ax - x * ay; l0 = Math.min(l0, l); l1 = Math.max(l1, l); w0 = Math.min(w0, w); w1 = Math.max(w1, w); }
  return { ax, ay, l0, l1, w0, w1, long: l1 - l0, wide: w1 - w0, at: (l: number, w: number): P => [l * ax - w * ay, l * ay + w * ax] };
}
export const fill = (ring: P[]) => { const f = frame(ring); return Math.abs(area(ring)) / (f.long * f.wide || 1); };

/** The part of an outline on one side of a line. */
function side(ring: P[], [x, y]: P, nx: number, ny: number) {
  const out: P[] = [], far = (q: P) => (q[0] - x) * nx + (q[1] - y) * ny;
  ring.forEach((q, i) => {
    const before = ring[(i + ring.length - 1) % ring.length], a = far(before), b = far(q);
    if (a * b < 0) { const t = a / (a - b); out.push([before[0] + (q[0] - before[0]) * t, before[1] + (q[1] - before[1]) * t]); }
    if (b >= 0) out.push(q);
  });
  return out.filter((q, i) => { const n = out[(i + 1) % out.length]; return Math.hypot(q[0] - n[0], q[1] - n[1]) > 0.2; });
}
/** Splits an L, a T or a house with an extension into its wings, each close to a rectangle. */
export function wings(ring: P[], depth = 0): P[][] {
  const whole = Math.abs(area(ring)), full = fill(ring);
  if (full > 0.87 || depth > 2 || ring.length < 5 || whole < 80) return [ring];
  const f = frame(ring), way = Math.sign(area(ring));
  let best: P[][] | null = null, most = full * whole + whole * 0.05;
  ring.forEach((q, i) => {
    const a = ring[(i + ring.length - 1) % ring.length], b = ring[(i + 1) % ring.length];
    // Only at a corner that points inward.
    if (((q[0] - a[0]) * (b[1] - q[1]) - (q[1] - a[1]) * (b[0] - q[0])) * way >= 0) return;
    for (const [nx, ny] of [[f.ax, f.ay], [-f.ay, f.ax]]) {
      const one = side(ring, q, nx, ny), two = side(ring, q, -nx, -ny);
      if (one.length < 3 || two.length < 3) continue;
      const [m, n] = [Math.abs(area(one)), Math.abs(area(two))];
      if (Math.min(m, n) < whole * 0.05 || Math.abs(m + n - whole) > whole * 0.02) continue;
      const score = m * fill(one) + n * fill(two);
      if (score > most) [most, best] = [score, [one, two]];
    }
  });
  return best ? (best as P[][]).flatMap((r) => wings(r, depth + 1)) : [ring];
}

/** Spots by the square of ground they are in. */
export class Grid<T> {
  private cells = new Map<number, T[]>();
  constructor(private size: number) {}
  private key(x: number, y: number) { return Math.floor(x / this.size) * 100_003 + Math.floor(y / this.size); }
  add(x: number, y: number, v: T) { const k = this.key(x, y), l = this.cells.get(k); if (l) l.push(v); else this.cells.set(k, [v]); }
  near(x: number, y: number) { const out: T[] = []; for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) out.push(...(this.cells.get(this.key(x + i * this.size, y + j * this.size)) ?? [])); return out; }
}

/** Areas, to ask whether a spot is in one of them. */
export function areas(rings: P[][]) {
  // Each square of 200 meters knows which areas reach into it.
  const wide = 400, cells = new Map<number, P[][]>(), key = (i: number, j: number) => i * 100_003 + j, at = (v: number) => Math.floor(v / wide);
  for (const r of rings) {
    if (r.length < 3) continue;
    let [x0, y0, x1, y1] = [Infinity, Infinity, -Infinity, -Infinity];
    for (const [x, y] of r) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    for (let i = at(x0); i <= at(x1); i++) for (let j = at(y0); j <= at(y1); j++) { const k = key(i, j), l = cells.get(k); if (l) l.push(r); else cells.set(k, [r]); }
  }
  return (x: number, y: number) => {
    for (const r of cells.get(key(at(x), at(y))) ?? []) {
      let is = false;
      for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < ((r[j][0] - r[i][0]) * (y - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) is = !is;
      if (is) return true;
    }
    return false;
  };
}
export const pairs = (l: number[]) => { const out: P[] = []; for (let i = 0; i + 1 < l.length; i += 2) out.push([l[i], l[i + 1]]); return out; };

/** Ground that is in use, in squares of four meters. */
const SIDE = 8;
export class Used {
  private wide: number;
  private cells: Uint8Array;
  /** `half` is how far a square can reach from its middle. */
  constructor(private side = SIDE, private half = 11_000) { this.wide = Math.ceil((half * 2) / side) + 2; this.cells = new Uint8Array(this.wide * this.wide); }
  private key(x: number, y: number) { return x > -this.half && x < this.half && y > -this.half && y < this.half ? Math.round((x + this.half) / this.side) * this.wide + Math.round((y + this.half) / this.side) : -1; }
  has(x: number, y: number) { return this.cells[this.key(x, y)] === 1; }
  add(x: number, y: number) { const k = this.key(x, y); if (k >= 0) this.cells[k] = 1; }
  /** Every street, with its pavements. */
  streets(roads: number[][]) {
    for (const [w, ...l] of roads) for (let i = 0; i + 3 < l.length; i += 2) {
      const [x, y, a, b] = l.slice(i, i + 4), d = Math.hypot(a - x, b - y) || 1, dx = (a - x) / d, dy = (b - y) / d;
      for (let s = 0; s <= d; s += this.side * 0.7) for (let o = -w - 4; o <= w + 4; o += this.side * 0.8) this.add(x + dx * s - dy * o, y + dy * s + dx * o);
    }
  }
  /** Every spot of a box that is turned like an outline, with a margin. */
  over(ring: P[], more: number, f: (x: number, y: number) => void) { const b = frame(ring); for (let l = b.l0 - more; l <= b.l1 + more; l += this.side * 0.7) for (let w = b.w0 - more; w <= b.w1 + more; w += this.side * 0.7) f(...b.at(l, w)); }
}

/** Houses in a row, meters each, meters between rows, how deep they are, how far they stand from the pavement, and how many more rows stand behind them. */
export type Plots = (kind: number) => [many: number, wide: number, gap: number, deep: number, front: number, behind: number];
const WIDE = ROADS as Record<string, number>;
const BRITISH: Plots = (kind) => (kind < 0.5 ? [2, 6.6, 5, 8.4, 3.5, 0] : kind < 0.78 ? [1, 9.6, 4.6, 8.6, 3.5, 0] : [4, 5.4, 4, 8.8, 3.5, 0]);
/** Streets where people live and nobody has mapped a house yet. Each gets the houses that such a street usually has. */
export function missing(found: Found, to: (q: [number, number]) => P, mapped: { ring: P[]; size: number; mid: P }[], used: Used, never: (x: number, y: number) => boolean, living: (x: number, y: number) => boolean, { plots = BRITISH, streets = /^residential$/, most = Infinity, packed = false } = {}) {
  // Meters that must be free around new houses, and that they keep free. Houses that share a wall only mind their own middle.
  const [clear, keep] = packed ? [-3.5, -1] : [1, 2];
  const known = new Grid<P>(90), out: P[][] = [];
  for (const { size, mid } of mapped) if (size > 34) known.add(...mid, mid);
  for (const e of found.ground) {
    if (!streets.test(e.tags.highway ?? "") || e.tags.bridge || e.tags.tunnel || !e.geometry) continue;
    const line = e.geometry.map((q) => to([q.lat, q.lon])), street = Math.round(line[0][0] / 200) * 7919 + Math.round(line[0][1] / 200) * 104_729, [many, wide, gap, deep, front, behind] = plots(roll(street, 40)), all = many * wide * 2, step = all + gap * 2;
    for (const s of [1, -1]) for (let row = 0; row <= behind && out.length < most; row++) {
      const back = 2 * (Math.max(3, (WIDE[e.tags.highway!] ?? 6) / 2) + 2 + front * (1 + 0.86 * roll(street, 41)) + row * (deep + 2.5));
      let next = step * 0.7, walked = 0;
      line.slice(1).forEach((b, i) => {
        const a = line[i], long = Math.hypot(b[0] - a[0], b[1] - a[1]);
        for (; long && next < walked + long; next += step) {
          const t = next - walked, dx = (b[0] - a[0]) / long, dy = (b[1] - a[1]) / long, at = (l: number, w: number): P => [a[0] + dx * (t + l) - dy * s * w, a[1] + dy * (t + l) + dx * s * w], mid = at(0, back + deep), n = Math.round(mid[0]) * 31 + Math.round(mid[1]);
          if (!living(...mid) || never(...mid) || known.near(...mid).some((q) => Math.hypot(q[0] - mid[0], q[1] - mid[1]) < 90)) continue;
          const jog = 2 * (roll(n, 42) - 0.5), box = (l0: number, l1: number, w0: number, w1: number): P[] => { const r = [at(l0, w0), at(l1, w0), at(l1, w1), at(l0, w1)]; return area(r) < 0 ? r.reverse() : r; };
          const whole = box(-all / 2, all / 2, back + jog, back + jog + deep * 2);
          let free = true;
          used.over(whole, clear, (x, y) => { free &&= !used.has(x, y); });
          if (!free) continue;
          used.over(whole, keep, (x, y) => used.add(x, y));
          for (let k = 0; k < many; k++) out.push(box(-all / 2 + k * wide * 2, -all / 2 + (k + 1) * wide * 2, back + jog, back + jog + deep * 2));
          if (many < 3 && !packed && roll(n, 43) < 0.4) out.push(box(all / 2 + 1.4, all / 2 + 7.4, back + jog + 6, back + jog + 17));
        }
        walked += long;
      });
    }
  }
  return out;
}

/** Meters as the half meters that OpenCities counts in. */
export const half = (v: number) => Math.round(v * 20) / 10;

/** The sections of a square, with each church as a nave with a steep roof, lower wings, and a tower at the west end. */
export function churches(scene: Scene, told: Map<string, Element>, group: number, look: number, walls: string[], covers: (r: number) => string[], spire = 0): Part[] {
  const added: Part[] = [];
  const kept = scene.parts.filter((p) => {
    if (p[2] !== FLAT || p[1] || !/^(church|chapel|cathedral)$/.test(told.get(String(p[9]))?.tags.building ?? "")) return true;
    const ring: P[] = [], own = ++group, n = own;
    for (let i = 10; i + 1 < p.length; i += 2) ring.push([Number(p[i]), Number(p[i + 1])]);
    const wall = pick(walls, roll(n, 1)), cover = pick(covers(roll(n, 2)), roll(n, 3)), size = Math.abs(area(ring)) / 4;
    const put = (top: number, roof: number, rise: number, r: P[], base = 0) => added.push([half(top), base ? half(base) : 0, roof, half(rise), 0, base ? PLAIN : look, wall, cover, own, p[9], ...flat(r)]);
    // A cathedral is higher than a parish church, and those of other countries have a roof on their tower.
    const parts = wings(ring).sort((a, b) => Math.abs(area(b)) - Math.abs(area(a))), high = size < 160 ? 3.6 : (size > 2200 ? 14 : 5.5) + 2.5 * roll(n, 4) + (spire ? 2 : 0);
    parts.forEach((r, k) => { const f = frame(r), rise = Math.min(size > 2200 ? 9 : 7, (f.wide / 4) * (spire ? 0.5 + spire / 24 : 1.1)), low = k ? high * 0.72 : high; if (fill(r) > 0.72) put(low + rise, GABLE, rise, r); else put(low + 1, FLAT, 0, r); });
    if (size > 160) {
      const f = frame(parts[0]), wide = Math.min(size > 2200 ? 20 : 11, f.wide * (spire ? 0.5 : 0.62)), west = f.ax > 0 ? 1 : -1, l = west > 0 ? f.l0 : f.l1, w = (f.w0 + f.w1) / 2, box: P[] = [f.at(l, w - wide / 2), f.at(l + west * wide, w - wide / 2), f.at(l + west * wide, w + wide / 2), f.at(l, w + wide / 2)], up = high + (size > 2200 ? 18 : 9) + 5 * roll(n, 5), cap = spire * (wide / 11);
      if (area(box) * area(ring) < 0) box.reverse();
      put(up, FLAT, 0, box);
      if (cap) put(up + cap, HIP, cap, box, up);
    }
    return false;
  });
  return [...kept, ...added];
}

/** Which houses touch, so they are one terrace. `shares` is the way the longest wall between two of them runs. */
export function terraces(all: { ring: P[]; size: number }[], most = 420) {
  const row = all.map((_, i) => i), root = (i: number): number => (row[i] === i ? i : (row[i] = root(row[i])));
  const corners = new Map<string, number[]>(), key = ([x, y]: P) => `${Math.round(x)},${Math.round(y)}`;
  all.forEach((b, i) => { if (b.size < most) for (const q of b.ring) { const k = key(q), l = corners.get(k); if (l) l.push(i); else corners.set(k, [i]); } });
  for (const l of corners.values()) for (const i of l) row[root(i)] = root(l[0]);
  const members = new Map<number, number>();
  all.forEach((_, i) => members.set(root(i), (members.get(root(i)) ?? 0) + 1));
  const shares = (ring: P[]): P | null => {
    let way: P | null = null, longest = 0;
    ring.forEach((q, k) => { const r = ring[(k + 1) % ring.length], l = Math.hypot(r[0] - q[0], r[1] - q[1]); if (l > longest && l > 6 && (corners.get(key(q))?.length ?? 0) > 1 && (corners.get(key(r))?.length ?? 0) > 1) { longest = l; way = [(r[0] - q[0]) / l, (r[1] - q[1]) / l]; } });
    return way;
  };
  return { root, members, shares };
}

/** Changes the plain blocks of a British square into houses, and returns its trees with those of the gardens and lanes added. */
export function british(scene: Scene, trees: Int16Array, found: Found, center: P): Int16Array {
  const [lat0, lon0] = center, kx = METERS * Math.cos((lat0 * Math.PI) / 180) * 2, to = ([lat, lon]: [number, number]): P => [(lon - lon0) * kx, (lat - lat0) * METERS * 2];
  const [stone, common] = stoneOf(center), told = new Map<string, Element>(found.buildings.map((e) => [`${e.type[0]}${e.id}`, e]));
  const towns = found.named.filter((n) => /^(city|town|village|suburb)$/.test(n.kind)).map((n) => ({ at: to(n.at), city: n.kind === "city", old: n.kind === "city" ? 1300 : n.kind === "town" ? 640 : n.kind === "suburb" ? 200 : 260 }));
  const shops = new Grid<P>(60);
  for (const s of found.shops) { const q = to(s.at); shops.add(...q, q); }

  // Never in a house, on a road, in water or in the park.
  const used = new Used(), wet = areas(scene.water.map(pairs)), park = areas(scene.green.map(pairs));
  used.streets(scene.roads);
  const block = (id: string | 0, high: number, ring: P[], n: number) => ({ id, high, known: Boolean(told.get(String(id))?.tags.height), ring, n, size: Math.abs(area(ring)) / 4, mid: middle(ring) });
  const all = scene.buildings.map(([id, height2, ...list], n) => block(id, height2 / 2, pairs(list), n));
  for (const { ring } of all) used.over(ring, 4, (x, y) => used.add(x, y));
  for (const ring of missing(found, to, all, used, (x, y) => wet(x, y) || park(x, y), areas(found.homes.map((r) => r.map((q) => to([q.lat, q.lon])))))) all.push(block(0, 7, ring, all.length));
  const { root, members, shares } = terraces(all);

  // Houses in a terrace are as high as the ones in it that the map knows.
  const highs = new Map<number, number[]>();
  all.forEach((b, i) => { const r = root(i); if (b.known && b.size > 34 && members.get(r)! > 2) highs.set(r, [...(highs.get(r) ?? []), b.high]); });
  all.forEach((b, i) => {
    const r = root(i), l = highs.get(r);
    if (b.known || !l || b.size < 45 || b.size > 450 || l.length < members.get(r)! * 0.03) return;
    [b.high, b.known] = [l.sort((p, q) => p - q)[l.length >> 1], true];
  });

  let group = scene.parts.reduce((n, p) => Math.max(n, Number(p[8])), 0);
  const rarely = Math.min(1, 9000 / Math.max(1, all.length)), added: Part[] = [], garden: { at: P; out: P; reach: number; n: number }[] = [];
  all.forEach((b, i) => {
    const { ring, size, mid, n } = b, mine = root(i), together = members.get(mine)!, lead = all[mine], own = ++group;
    // A street, and the time it was built.
    const street = Math.round(lead.mid[0] / 260) * 7919 + Math.round(lead.mid[1] / 260) * 104_729, era = roll(street, 1), old = towns.some((t) => Math.hypot(t.at[0] - mid[0], t.at[1] - mid[1]) < t.old);
    const victorian = old || (together > 3 && era < 0.72), modern = !victorian && era > 0.6, one = roll(mine, 2);
    const put = (top: number, base: number, roof: number, rise: number, turn: number, look: number, wall: string, cover: string, r: P[]) => added.push([half(top), base ? half(base) : 0, roof, half(rise), turn, look, wall, cover, own, b.id, ...flat(r)]);

    const walls = roll(mine, 19) < (modern ? common * common : common) ? stone : victorian ? (one < 0.62 ? RED : one < 0.74 ? BUFF : RENDER) : modern ? (one < 0.55 ? RED : one < 0.8 ? BUFF : RENDER) : one < 0.62 ? RED : RENDER;
    // Someone in a terrace always paints their own front.
    const wall = together > 2 && roll(n, 3) < 0.14 * (1 - common) ? pick(RENDER, roll(n, 4)) : pick(walls, together > 1 ? roll(mine, 5) : roll(n, 5)), cover = pick(victorian ? (roll(mine, 6) < 0.62 ? SLATE : CLAY) : modern ? (roll(mine, 6) < 0.7 ? CONCRETE : SLATE) : CLAY, roll(mine, 7));

    // Long and narrow in an old town: a whole terrace, crescent or row that the map has as one building.
    const around = ring.reduce((t, q, k) => { const r = ring[(k + 1) % ring.length]; return t + Math.hypot(r[0] - q[0], r[1] - q[1]) / 2; }, 0), deep = (size * 2) / around;
    // Market towns are lower than cities, and their long buildings have pitched roofs over each wing.
    const tall = common > 0.5 || towns.some((t) => t.city && Math.hypot(t.at[0] - mid[0], t.at[1] - mid[1]) < t.old * 2), high = tall ? 9.6 + 2.4 * roll(n, 8) : 6.2 + (roll(n, 8) < 0.3 ? 2.9 : 0.3);
    if (size > 260 && size < 5000 && old && !tall && !b.known) {
      const all = wings(ring), wide = all.map((r) => frame(r).wide / 2);
      if (all.length < 9 && all.every((r, k) => fill(r) > 0.8 && wide[k] < 16)) {
        const own = pick(roll(n, 24) < common ? stone : roll(n, 24) < 0.6 ? RED : roll(n, 24) < 0.8 ? BUFF : RENDER, roll(n, 9));
        all.forEach((r, k) => put(high + Math.min(4.6, wide[k] * 0.34), 0, GABLE, Math.min(4.6, wide[k] * 0.34), 0, HOUSE, own, cover, r));
        return;
      }
    }
    if (size > 700 && size < 9000 && deep < 17 && around > deep * 7 && (old || common > 0.5) && !(b.known && b.high > 17)) {
      put(b.known ? b.high : high, 0, FLAT, 0, 0, HOUSE, pick(roll(n, 24) < common ? stone : victorian ? BUFF : RENDER, roll(n, 9)), pick(SLATE, roll(n, 10)), ring);
      return;
    }
    // Offices, schools, flats and sheds.
    if (size > 700 || (b.known && b.high > (together > 2 && size < 450 && (old || common > 0.5) ? 24 : 17))) {
      const top = b.known ? b.high : size > 2200 ? 7 + 2.5 * roll(n, 8) : old ? (tall ? 9.6 + 3.3 * Math.floor(roll(n, 8) * 2) : high) : 7 + 3.2 * Math.floor(roll(n, 8) * 1.6);
      const own = roll(n, 24) < common * common * 1.2;
      put(top, 0, FLAT, 0, 0, own && old && top < 15 ? HOUSE : BLOCK, pick(own ? stone : BIG, roll(n, 9)), pick(LEVEL, roll(n, 10)), ring);
      return;
    }
    // Garages and garden sheds.
    if (size < 34 && together < 3 && !(b.known && b.high > 4.5)) {
      const f = frame(ring), even = roll(n, 8) < 0.45 || fill(ring) < 0.8;
      put(even ? 2.5 : 2.3 + f.wide * 0.18, 0, even ? FLAT : GABLE, even ? 0 : f.wide * 0.18, 0, PLAIN, pick(roll(n, 9) < 0.7 ? RED : FLINT, roll(n, 9)), even ? pick(LEVEL, roll(n, 10)) : cover, ring);
      return;
    }

    const parts = wings(ring).sort((p, q) => Math.abs(area(q)) - Math.abs(area(p))), main = Math.abs(area(parts[0]));
    const sells = size < 700 && shops.near(...mid).some((q) => { const f = frame(ring), l = q[0] * f.ax + q[1] * f.ay, w = q[1] * f.ax - q[0] * f.ay; return l > f.l0 - 5 && l < f.l1 + 5 && w > f.w0 - 5 && w < f.w1 + 5; });
    const storeys = sells || (old && one < 0.35) ? 3 : 2, low = !old && together < 2 && size > 75 && roll(street, 9) < 0.16 && roll(n, 11) < 0.8;
    let eaves = low ? 2.6 : storeys === 3 ? 7.4 + roll(mine, 12) : victorian ? 5.6 + 0.5 * roll(mine, 12) : 4.9 + 0.4 * roll(mine, 12);
    // Walls shared with the neighbors run across the ridge.
    const shared = together > 1 ? shares(ring) : null;

    parts.forEach((r, k) => {
      const f = frame(r), big = Math.abs(area(r)), square = fill(r) > 0.72;
      // The ridge follows the long side, unless the neighbors' walls say otherwise.
      const turned = k === 0 && shared !== null && Math.abs(shared[0] * f.ax + shared[1] * f.ay) > 0.7 && f.long < f.wide * 3.2, span = (turned ? f.long : f.wide) / 2;
      if (k > 0 && big < 100 && big < main * 0.6) {
        // An extension or a porch at the back.
        const lean = roll(n, 13 + k) < 0.6;
        put(lean ? 3.5 : 2.8, 0, lean && square ? HIP : FLAT, lean && square ? 1 : 0, 0, PLAIN, wall, lean && square ? cover : pick(LEVEL, roll(n, 14)), r);
        return;
      }
      if (!square || span > 15) { put(b.known && k === 0 ? b.high : eaves + 0.6, 0, FLAT, 0, 0, k ? HOUSE : sells ? SHOP : HOUSE, wall, pick(LEVEL, roll(n, 15)), r); return; }
      const rise = Math.min(4.6, (span / 2) * (modern ? 0.7 : 0.84)), hip = !turned && together < 3 && !modern && roll(mine, 16) < (victorian ? 0.2 : 0.68);
      if (b.known && k === 0) eaves = Math.max(2.4, b.high - rise);
      const down = k ? 0.35 : 0;
      put(eaves + rise - down, 0, hip ? HIP : GABLE, rise - (k ? 0.2 : 0), turned ? 1 : 0, sells ? SHOP : HOUSE, wall, cover, r);

      if (k || low || roll(n, 17) > (victorian ? 0.92 : modern ? 0.15 : 0.7) * rarely) return;
      // A chimney at one end of the ridge.
      const [cl, cw] = [(f.l0 + f.l1) / 2, (f.w0 + f.w1) / 2], end = (turned ? f.wide : f.long) / 2 - (hip ? span + 0.4 : 1.1);
      if (end < 0) return;
      const at = turned ? f.at(cl, cw + end) : f.at(cl + end, cw), [lx, ly] = turned ? [-f.ay, f.ax] : [f.ax, f.ay], box: P[] = [[-0.6, -1.1], [0.6, -1.1], [0.6, 1.1], [-0.6, 1.1]].map(([p, q]): P => [at[0] + p * lx - q * ly, at[1] + p * ly + q * lx]);
      put(eaves + rise + 1, eaves + rise * 0.55, FLAT, 0, 0, PLAIN, pick(RED, roll(mine, 18)), "#8a7a6c", area(box) * area(ring) < 0 ? box.reverse() : box);
    });
    if (size < 260 && roll(n, 20) < (old ? 0.12 : 0.62)) { const f = frame(parts[0]), s = roll(n, 21) < 0.5 ? 1 : -1; garden.push({ at: mid, out: [-f.ay * s, f.ax * s], reach: f.wide / 2 + 9 + 26 * roll(n, 22), n }); }
  });
  scene.parts = [...churches(scene, told, group, PLAIN, CHURCH, (r) => (r < 0.6 ? CLAY : SLATE)), ...added];
  scene.buildings = [];
  delete scene.gone;

  // Trees in the gardens, and along lanes between the fields.
  const built = new Grid<1>(160), lanes: { at: P; side: P; w: number; n: number }[] = [];
  for (const { mid } of all) built.add(...mid, 1);
  let count = 0;
  for (const [w, ...l] of scene.roads) for (let i = 0; w <= 9 && i + 3 < l.length; i += 2) {
    const [x, y, a, b] = l.slice(i, i + 4), d = Math.hypot(a - x, b - y) || 1, dx = (a - x) / d, dy = (b - y) / d;
    for (let s = 12 * roll(++count, 30); s < d; s += 24) lanes.push({ at: [x + dx * s, y + dy * s], side: [-dy, dx], w, n: ++count });
  }
  const more: number[] = [], plant = (x: number, y: number, tall: number) => { if (used.has(x, y) || wet(x, y)) return; used.add(x, y); more.push(Math.round(x), Math.round(y), Math.round(tall * 10)); };
  for (const { at, out, reach, n } of garden) plant(at[0] + out[0] * reach, at[1] + out[1] * reach, 4 + 6 * roll(n, 23) ** 1.5);
  for (const { at, side: s, w, n } of lanes) if (!built.near(...at).length) for (const o of [1, -1]) if (roll(n, 31 + o) < 0.55) plant(at[0] + s[0] * o * (w + 7 + 3 * roll(n, 34)), at[1] + s[1] * o * (w + 7 + 3 * roll(n, 34)), 5 + 8 * roll(n, 36 + o));
  const list = new Int16Array(trees.length + more.length);
  list.set(more);
  list.set(trees, more.length);
  return list;
}
