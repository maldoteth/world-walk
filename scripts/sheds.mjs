// A tree over a garage or a shed gives it the height of a house in the laser scan. Nothing that small stands that tall by itself, so this brings it back down.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { chance } from "./colors.mjs";

const PLAIN = 3, HOUSE = 5, CELL = 60;

/** How far a corner is from an outline, and so whether two outlines touch. */
function apart(r, s) {
  let best = Infinity;
  for (const [a, b] of [[r, s], [s, r]]) for (let i = 0; i < a.length; i += 2) for (let k = 0, j = b.length - 2; k < b.length; j = k, k += 2) {
    const dx = b[k] - b[j], dy = b[k + 1] - b[j + 1], t = Math.max(0, Math.min(1, ((a[i] - b[j]) * dx + (a[i + 1] - b[j + 1]) * dy) / (dx * dx + dy * dy || 1)));
    best = Math.min(best, Math.hypot(a[i] - b[j] - dx * t, a[i + 1] - b[j + 1] - dy * t));
  }
  return best;
}
const size = (r) => { let s = 0; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) s += r[j] * r[i + 1] - r[i] * r[j + 1]; return Math.abs(s) / 8; };

/** The height a building of this many square meters gets at most when it stands alone, in meters. */
export const most = (area) => (area < 22 ? 3 : area < 36 ? 4.4 : area < 45 ? 5 : area < 60 ? 8.2 : Infinity);

/** Lowers small buildings that stand by themselves and are far too tall. Returns how many. */
export function sheds(folder) {
  const file = join(folder, "scene.json"), scene = JSON.parse(readFileSync(file, "utf8")), facts = JSON.parse(readFileSync(join(folder, "facts.json"), "utf8"));
  const known = new Set((JSON.parse(readFileSync(join(folder, "place.json"), "utf8")).landmarks ?? []).map((l) => l.id)), groups = new Map(), near = new Map();
  const cell = (x, y) => `${Math.floor(x / CELL)},${Math.floor(y / CELL)}`;
  const put = (own, ring) => {
    let w = Infinity, s = Infinity, e = -Infinity, n = -Infinity;
    for (let i = 0; i < ring.length; i += 2) { w = Math.min(w, ring[i]); e = Math.max(e, ring[i]); s = Math.min(s, ring[i + 1]); n = Math.max(n, ring[i + 1]); }
    const one = { own, ring, w, s, e, n };
    for (let x = Math.floor(w / CELL); x <= Math.floor(e / CELL); x++) for (let y = Math.floor(s / CELL); y <= Math.floor(n / CELL); y++) { const k = `${x},${y}`; if (!near.has(k)) near.set(k, []); near.get(k).push(one); }
    return one;
  };
  for (const p of scene.parts) {
    const one = put(p[8], p.slice(10));
    if (!groups.has(p[8])) groups.set(p[8], { list: [], area: 0, top: 0 });
    const g = groups.get(p[8]);
    g.list.push({ p, one });
    if (!p[1]) { g.area += size(one.ring); g.top = Math.max(g.top, p[0] / 2); }
  }
  for (const b of scene.buildings) put(b[0], b.slice(2));
  const gone = new Set();
  let count = 0;
  for (const [own, g] of groups) {
    // Up to a third taller than usual is left as it was measured.
    const top = most(g.area);
    if (g.top < top * 1.35 || g.list.some(({ p }) => facts[p[9]]?.name || known.has(p[9]) || p[9] && existsSync(join(folder, "buildings", `${p[9]}.json`)))) continue;
    const touches = g.list.some(({ one }) => {
      for (let x = Math.floor((one.w - 1) / CELL); x <= Math.floor((one.e + 1) / CELL); x++) for (let y = Math.floor((one.s - 1) / CELL); y <= Math.floor((one.n + 1) / CELL); y++)
        for (const o of near.get(`${x},${y}`) ?? []) if (o.own !== own && o.w < one.e + 1 && o.e > one.w - 1 && o.s < one.n + 1 && o.n > one.s - 1 && apart(o.ring, one.ring) < 1) return true;
      return false;
    });
    if (touches) continue;
    const low = top * (0.8 + 0.2 * chance(`${g.list[0].p[10]},${g.list[0].p[11]}`));
    for (const { p } of g.list) {
      // Chimneys go, and each roof keeps its kind with a gentler slope.
      if (p[1]) { gone.add(p); continue; }
      p[0] = Math.round(low * 20) / 10;
      p[3] = Math.round(Math.min(p[3], top > 5 ? 4.6 : 1.6) * 10) / 10;
      if (top < 5 && p[5] === HOUSE) p[5] = PLAIN;
    }
    count++;
  }
  if (count) { scene.parts = scene.parts.filter((p) => !gone.has(p)); writeFileSync(file, JSON.stringify(scene)); }
  return count;
}
