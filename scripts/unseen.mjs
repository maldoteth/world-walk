// Houses that the laser scan never saw, because they were built since or stand under trees, only have an outline and a guessed height. This gives them the roof, the walls and the size that houses of their shape usually have here. A holiday park gets caravans, and a garage stays low.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { chance } from "./colors.mjs";

const BRICK = ["#a1735c", "#936551", "#ab8068", "#8d6350", "#ad8a74", "#b89b7c"], RENDER = ["#dfd9cc", "#e6ddc7", "#d9d3c6"], TILES = ["#5e6268", "#6d5a50", "#716358", "#8a5c49", "#66625f"];
const VANS = ["#e6e2d3", "#d9d8c5", "#c9d0bd", "#dfe4e0", "#d2c6ad", "#e9e6dc"], TOPS = ["#8d8f8c", "#7d7f80", "#716c66", "#979c93"];
const FLAT = 0, HIP = 1, GABLE = 3, HOUSE = 5, CELL = 90;
const pick = (list, r) => list[Math.min(list.length - 1, Math.floor(r * list.length))];

/** The smallest rectangle around an outline: its middle, the way its long side runs, and both sides. */
function around(r) {
  let best = null;
  for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) {
    const dx = r[i] - r[j], dy = r[i + 1] - r[j + 1], d = Math.hypot(dx, dy);
    if (d < 1) continue;
    const u = [dx / d, dy / d];
    let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
    for (let k = 0; k < r.length; k += 2) {
      const a = r[k] * u[0] + r[k + 1] * u[1], b = r[k + 1] * u[0] - r[k] * u[1];
      a0 = Math.min(a0, a); a1 = Math.max(a1, a); b0 = Math.min(b0, b); b1 = Math.max(b1, b);
    }
    const w = a1 - a0, h = b1 - b0, a = (a0 + a1) / 2, b = (b0 + b1) / 2;
    if (!best || w * h < best.long * best.short) best = { x: a * u[0] - b * u[1], y: a * u[1] + b * u[0], way: w >= h ? u : [-u[1], u[0]], long: Math.max(w, h), short: Math.min(w, h) };
  }
  return best;
}
const size = (r) => { let s = 0; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) s += r[j] * r[i + 1] - r[i] * r[j + 1]; return s / 2; };

/** Builds the houses that nobody measured. Returns how many houses, caravans and garages it shaped. */
export function unseen(folder) {
  const file = join(folder, "scene.json"), scene = JSON.parse(readFileSync(file, "utf8")), facts = JSON.parse(readFileSync(join(folder, "facts.json"), "utf8"));
  // Everything on the map is in half meters. An outline runs counterclockwise.
  const all = scene.buildings.map((b) => {
    let ring = b.slice(2), area = size(ring);
    if (area < 0) { const turned = []; for (let i = ring.length - 2; i >= 0; i -= 2) turned.push(ring[i], ring[i + 1]); ring = turned; area = -area; }
    return { b, ring, area: area / 4, box: around(ring) };
  }), near = new Map(), cell = (x, y) => `${Math.floor(x / CELL)},${Math.floor(y / CELL)}`;
  // Low homes that the scan did measure count as caravans too, where they stand among others of that shape.
  const rows = new Map();
  for (const p of scene.parts) { if (!rows.has(p[8])) rows.set(p[8], []); rows.get(p[8]).push(p); }
  const seen = [...rows.values()].filter((list) => list[0][5] === HOUSE && list.filter((p) => !p[1]).length === 1 && list.find((p) => !p[1])[0] < 9.4).map((list) => { const p = list.find((q) => !q[1]); return { p, list, box: around(p.slice(10)) }; });
  for (const o of [...all, ...seen]) if (o.box) { const k = cell(o.box.x, o.box.y); if (!near.has(k)) near.set(k, []); near.get(k).push(o); }
  const beside = (o, reach) => {
    const out = [], x = Math.floor(o.box.x / CELL), y = Math.floor(o.box.y / CELL);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const q of near.get(`${x + a},${y + b}`) ?? []) if (q !== o && Math.hypot(q.box.x - o.box.x, q.box.y - o.box.y) < reach) out.push(q);
    return out;
  };
  for (const o of [...all, ...seen]) o.slim = o.box && o.box.short > 5 && o.box.short < 9.6 && o.box.long > 13 && o.box.long < 30 && o.box.long > 2 * o.box.short;
  const kept = [], count = [0, 0, 0], stacks = new Set();
  for (const { p, list, box, slim } of seen) {
    if (!/caravan|mobile_home/.test(facts[p[9]]?.use ?? "") && !(slim && beside({ box }, 90).filter((q) => q.slim).length >= 9)) continue;
    const own = chance(`${p[10]},${p[11]}`);
    p[6] = pick(VANS, own); p[7] = pick(TOPS, chance(`${p[11]},${p[10]}`));
    for (const q of list) if (q !== p) stacks.add(q);
    count[1]++;
  }
  let group = scene.parts.reduce((m, p) => Math.max(m, p[8]), 0) + 1;
  for (const o of all) {
    const { b: [id, high], ring, area, box } = o, fact = facts[id];
    const use = fact?.use ?? "", van = /caravan|mobile_home/.test(use), home = /^(house|detached|semi|terrace|residential|bungalow|garage|shed|hut|cabin)/.test(use);
    // Shops, schools and flats keep the plain block with the height from the map.
    if (!box || area > 260 || high > 19 || (!van && !home && (use || fact?.name)) || area < box.long * box.short * 0.13) { kept.push(o.b); continue; }
    const own = chance(id), street = chance(`${cell(box.x * 0.7, box.y * 0.7)}`), neighbors = beside(o, 90), slim = neighbors.filter((q) => q.slim).length;
    const add = (kind, top, rise, turn, wall, roof) => scene.parts.push([top, 0, kind, rise, turn, HOUSE, wall, roof, group++, id, ...ring]);
    if (van || slim >= 8 && (o.slim || (area < 95 && box.short < 14.5 && box.long > 15))) {
      add(GABLE, 6 + Math.round(own * 6) / 10, 1.2, 0, pick(VANS, own), pick(TOPS, chance(`${id}top`)));
      count[1]++;
    } else if (area < 30 || /^(garage|shed|hut)/.test(use) || (area < 40 && box.long < 1.25 * box.short)) {
      const pitched = box.short > 5 && own < 0.5;
      add(pitched ? GABLE : FLAT, pitched ? 7.4 : 5, pitched ? 2.8 : 0, 0, pick(BRICK, street), pick(TILES, pitched ? street : own));
      count[2]++;
    } else {
      // In a terrace or a pair, the ridge runs from house to house, whichever way each of them is deeper.
      const row = neighbors.some((q) => { const x = q.box.x - o.box.x, y = q.box.y - o.box.y, a = Math.abs(x * box.way[0] + y * box.way[1]), c = Math.abs(y * box.way[0] - x * box.way[1]); return a < 0.35 * box.long && c > 0.7 * box.short && c < 1.3 * box.short; });
      const span = row ? box.long : box.short, rise = Math.round(Math.min(7.2, span * 0.4) * 10) / 10, hip = !row && own < 0.28;
      add(hip ? HIP : GABLE, Math.round((10.2 + rise + own * 0.4) * 10) / 10, rise, row ? 1 : 0, (row ? street : (street * 2 + own) % 1) < 0.16 ? pick(RENDER, own) : pick(BRICK, (street + (row ? 0 : own * 0.35)) % 1), pick(TILES, street));
      count[0]++;
    }
  }
  if (count.some(Boolean)) writeFileSync(file, JSON.stringify({ ...scene, buildings: kept, parts: scene.parts.filter((p) => !stacks.has(p)) }));
  return count;
}
