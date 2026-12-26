// A big outline is drawn as a modern block with wide windows and pale panels. That suits offices and flats with level roofs. But a long, slim building under pitched roofs is a terrace, a row of cottages or old barracks, however large the map draws it. These get brick or painted walls, sash windows and front doors instead.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { chance } from "./colors.mjs";

const BLOCK = 4, HOUSE = 5, SHOP = 6, BRICK = ["#a1735c", "#936551", "#ab8068", "#8d6350", "#ad8a74", "#97604e"], PALE = ["#ebe5d6", "#e6ddc7", "#f0ede5", "#dfd9cc", "#e5d9c3"];
/** Everything on the map is in half meters. A terrace is at most this wide on average, at least this large, and its walls reach at least two floors up. */
const WIDE = 26, LARGE = 180 * 4, EAVES = 9;
const size = (r) => { let s = 0; for (let i = 0; i < r.length; i++) { const a = r[i], b = r[(i + 1) % r.length]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };
const holds = (r, x, y) => { let inside = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < ((r[j][0] - r[i][0]) * (y - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) inside = !inside; return inside; };
const pairs = (p) => { const out = []; for (let i = 10; i < p.length; i += 2) out.push([p[i], p[i + 1]]); return out; };
/** A color without a hue of its own, which is what a block gets when nobody has mapped its walls. */
const gray = (c) => { const [r, g, b] = [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)); return Math.max(r, g, b) - Math.min(r, g, b) < 32; };

/** Turns these blocks into terraces. Returns how many. */
export function terraces(folder) {
  const read = (name) => JSON.parse(readFileSync(join(folder, name), "utf8")), file = join(folder, "scene.json"), scene = read("scene.json"), facts = read("facts.json"), place = read("place.json"), marks = new Set((place.landmarks ?? []).map((l) => l.id));
  const [lat, lon] = place.center, east = 222640 * Math.cos((lat * Math.PI) / 180), sold = (existsSync(join(folder, "street.json")) ? read("street.json").shops ?? [] : []).map((s) => [(s.at[1] - lon) * east, (s.at[0] - lat) * 222640]);
  const groups = new Map(), cell = (x, y) => `${Math.floor(x / 240)},${Math.floor(y / 240)}`, around = new Map();
  for (const p of scene.parts) {
    if (!groups.has(p[8])) groups.set(p[8], []);
    groups.get(p[8]).push(p);
    if (!p[1] && p[5] === HOUSE) { const k = cell(p[10], p[11]), n = around.get(k) ?? around.set(k, [0, 0]).get(k); n[0]++; if (PALE.includes(p[6])) n[1]++; }
  }
  let made = 0;
  for (const [group, list] of groups) {
    const walls = list.filter((p) => !p[1]), id = walls[0]?.[9], fact = facts[id];
    if (!walls.length || walls.some((p) => p[5] !== BLOCK) || marks.has(id) || fact?.name || fact?.use) continue;
    const rings = walls.map(pairs), areas = rings.map((r) => Math.abs(size(r))), area = areas.reduce((a, b) => a + b, 0);
    if (area < LARGE) continue;
    const share = (of) => walls.reduce((sum, p, i) => sum + of(p) * areas[i], 0) / area;
    if (share((p) => (p[2] ? 1 : 0)) < 0.6 || share((p) => p[0] - p[3]) < EAVES) continue;
    let edge = 0;
    rings.forEach((r, k) => r.forEach((a, i) => {
      const b = r[(i + 1) % r.length], long = Math.hypot(b[0] - a[0], b[1] - a[1]), out = Math.sign(size(r)) || 1;
      if (!long) return;
      const x = (a[0] + b[0]) / 2 + (((b[1] - a[1]) / long) * out) * 0.8, y = (a[1] + b[1]) / 2 + (((a[0] - b[0]) / long) * out) * 0.8;
      if (!rings.some((other, j) => j !== k && holds(other, x, y))) edge += long;
    }));
    if ((2 * area) / edge > WIDE) continue;
    const wall = walls[0][6], [all, pale] = around.get(cell(walls[0][10], walls[0][11])) ?? [0, 0], luck = chance(`${group}terrace`);
    const paint = wall?.length === 7 && gray(wall) && !PALE.includes(wall) ? (luck < (all ? pale / all : 0) ? PALE : BRICK)[Math.floor(chance(`terrace${group}`) * 5)] : wall;
    const look = sold.some(([x, y]) => rings.some((r) => holds(r, x, y))) ? SHOP : HOUSE;
    for (const p of walls) { p[5] = look; p[6] = paint; }
    made++;
  }
  if (made) writeFileSync(file, JSON.stringify(scene));
  return made;
}
