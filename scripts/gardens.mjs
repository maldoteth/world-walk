// Puts the things in front of British houses that no map records: garden walls, hedges, fences, driveways and parked cars. They are typical, not real: which house has which is chance. Where the garden ends is real, because it follows from the street, the pavement and the front of the house. Whether it is a lawn or paved is real too, where the aerial photo shows it.
import { existsSync } from "node:fs";
import { join } from "node:path";
import sharp from "sharp";
import { chance } from "./colors.mjs";

/** The last two lie on the ground, from the front of the house to the street. */
export const WALL = 0, HEDGE = 1, TALL = 2, PICKET = 3, FENCE = 4, CAR = 5, LAWN = 6, PAVED = 7;
/** What a drive is made of: blocks, tarmac, gravel or slabs. */
const BLOCKS = 0, TARMAC = 1, GRAVEL = 2, SLABS = 3;
/** Everything here is in half meters, as on the map. The file counts eighths of a meter. */
const SCALE = 4, MARGIN = 0.6, MOST = 34;

/** What a road's width ends in says how the walk beside it is: none along a country road, or a narrow one of tarmac past front gardens. Others are paved up to the houses. src/street.ts reads the same. */
const LANE = 0.01, QUIET = 0.02;
/** How far the walk beside a road reaches, in half meters. */
const walk = (road) => { const w = Math.floor(road[0]), kind = Math.round((road[0] % 1) * 100) / 100; return kind === LANE ? 1 : kind === QUIET ? (w >= 9 ? 5.6 : 4.2) : w >= 9 ? 14 : 8; };

/** Decides that for every road, from how far back its houses stand, its shops, and whether anyone lives there at all. */
export function walks(roads, houses, shops, near, full) {
  const sides = new Map(roads.map((r) => [r, { back: [], shops: 0 }]));
  const closest = (x, y) => near(x, y).reduce((best, s) => { const d = s.away(x, y) - s.wide; return !best || d < best.d ? { d, s } : best; }, null);
  for (const h of houses) { const s = (h.low + h.high) / 2, at = closest(-h.n[1] * s + h.n[0] * h.face, h.n[0] * s + h.n[1] * h.face); if (at) sides.get(at.s.road).back.push(at.d); }
  for (const [x, y] of shops) { const at = closest(x, y); if (at) sides.get(at.s.road).shops++; }
  const out = [];
  for (const [road, { back, shops: sold }] of sides) {
    const w = Math.floor(road[0]);
    if (w < 6) continue;
    let long = 0, built = 0, seen = 0;
    for (let i = 1; i + 3 < road.length; i += 2) {
      const [a, b, c, d] = road.slice(i, i + 4), l = Math.hypot(c - a, d - b), [dx, dy] = [(c - a) / (l || 1), (d - b) / (l || 1)];
      for (let t = Math.min(l / 2, 20); t < l; t += 40) { seen++; if ([18, 32, 50, 70].some((o) => full(a + dx * t - dy * o, b + dy * t + dx * o) || full(a + dx * t + dy * o, b + dy * t - dx * o))) built++; }
      long += l;
    }
    if (built < seen * 0.12 && back.length < 3) { if (long > 60) out.push([road, LANE]); continue; }
    if (sold > 2 && sold > long / 110) continue;
    back.sort((p, q) => p - q);
    if (back.length > 2 && back[back.length >> 1] < 5.4) continue;
    out.push([road, QUIET]);
  }
  return out;
}

/** Reads a town's aerial photos. What it returns says how green a spot is, from 0 to 1, or nothing where there is no sharp photo. */
export async function lawns(folder, place) {
  const [near, mid] = place.photos ?? [], [lat, lon] = place.center, east = 222640 * Math.cos((lat * Math.PI) / 180), all = [];
  for (const [name, half, at] of [["near", near, place.photoSpots?.near], ["mid", mid, place.photoSpots?.mid]]) {
    const file = join(folder, `${name}.webp`);
    if (!half || !existsSync(file)) continue;
    const { data, info } = await sharp(file).removeAlpha().raw().toBuffer({ resolveWithObject: true });
    all.push({ data, size: info.width, half: half * 2, x: at ? (at[1] - lon) * east : 0, y: at ? (at[0] - lat) * 222640 : 0 });
  }
  return (x, y) => {
    for (const { data, size, half, x: x0, y: y0 } of all) {
      const i = Math.floor(((x - x0) / half + 1) * 0.5 * size), j = Math.floor((1 - (y - y0) / half) * 0.5 * size);
      if (i < 0 || j < 0 || i >= size || j >= size) continue;
      const k = (j * size + i) * 3, r = data[k], g = data[k + 1], b = data[k + 2];
      return Math.max(0, Math.min(1, (g / Math.max(r, b, 1) - 0.97) / 0.07));
    }
    return null;
  };
}

/** `houses` are fronts from scripts/fronts.mjs: the way they face, both ends along the street, and how far out the front is. `near` tells the streets around a spot, `full` whether a house stands there, and `green` whether something grows there. */
export function gardens(houses, near, full, green = () => null) {
  const out = [], floors = [[], []];
  /** A piece of ground along the front of a house, and how far it reaches toward the street at both ends. */
  const lay = (kind, a, b, da, db, made) => { const v = [...a, ...b].map((q) => Math.round(q * SCALE)), far = (d) => Math.max(1, Math.min(63, Math.ceil(d / 0.6))); if (v.every((q) => Math.abs(q) < 32700)) floors[kind - LAWN].push([kind, ...v, far(da) + 64 * far(db) + 4096 * made]); };
  const add = (kind, a, b, seed) => { const v = [...a, ...b].map((q) => Math.round(q * SCALE)); if (v.every((q) => Math.abs(q) < 32700)) out.push([kind, ...v, Math.floor(seed * 1000)]); };
  /** The nearest street, as how far its edge of the pavement is. Negative on the street itself. */
  const street = (x, y) => { let best = null; for (const s of near(x, y)) { const d = s.away(x, y), edge = s.wide + walk(s.road) + MARGIN; if (!best || d - edge < best.left) best = { left: d - edge, d, s }; } return best; };
  for (const h of houses) {
    const { n, face, low, high, row, old, key } = h, way = [-n[1], n[0]], spot = (s, t) => [way[0] * s + n[0] * t, way[1] * s + n[1] * t], luck = (word) => chance(`${key}${word}`);
    // Half of the gap to the neighbor belongs to this house.
    const gap = (from, step) => { for (let g = 1.5; g <= 22; g += 1.5) if (full(...spot(from + step * g, face - 3)) || full(...spot(from + step * g, face - 9))) return g / 2; return 5; };
    const left = h.left ? gap(low, -1) : 0, right = h.right ? gap(high, 1) : 0;
    let a = low - left, b = high + right;
    const depth = (s) => { let t = face; for (let i = 0; i < 4; i++) { const r = street(...spot(s, t)); if (!r || t - face > MOST) return null; t += r.left; } return t - face; };
    let da = depth(a + 1), db = depth(b - 1);
    // At a corner the garden ends sooner.
    for (let i = 0; i < 4 && b - a > 8 && (da === null || da < 2); i++) { a += 3; da = depth(a + 1); }
    for (let i = 0; i < 4 && b - a > 8 && (db === null || db < 2); i++) { b -= 3; db = depth(b - 1); }
    const middle = depth((a + b) / 2);
    // Tall boards close the gap between two houses, a little behind their fronts.
    if (!row && !old) for (const [from, to, on] of [[low, low - left, left], [high, high + right, right]]) if (on > 1.4 && on < 10.5 && !full(...spot((from + to) / 2, face - 2.4))) add(FENCE, spot(from, face - 2.4), spot(to, face - 2.4), luck("boards"));
    if (da === null || db === null || middle === null || Math.min(da, db, middle) < 2.6 || Math.max(da, db) > MOST || Math.abs(da - db) > 12) { curb(h, middle ?? 0); continue; }
    // Neighbors often built the same, so a street has a favorite.
    const [cx, cy] = spot((a + b) / 2, face), area = `${Math.round(cx / 130)},${Math.round(cy / 130)}`, pick = luck("kind") < 0.55 ? chance(`${area}kind`) : luck("own");
    const kind = row ? (pick < 0.68 ? WALL : pick < 0.86 ? HEDGE : pick < 0.94 ? PICKET : -1) : pick < 0.32 ? WALL : pick < 0.60 ? HEDGE : pick < 0.72 ? TALL : pick < 0.78 ? PICKET : -1;
    const at = (s) => spot(s, face + reach(s));
    const reach = (s) => { const t = (s - a) / (b - a); return t < 0.5 ? da + (middle - da) * t * 2 : middle + (db - middle) * (t - 0.5) * 2; };
    /** How much of the garden between two ends is green. */
    const grown = (from, to, other) => { let sum = 0, n = 0; for (let s = from + 0.8; s < to; s += 2) for (let t = 0.8; t < reach(s); t += 2) { const g = green(...spot(s, face + t)); if (g === null) return other; sum += g; n++; } return n ? sum / n : other; };
    // The way in: wide enough for a car beside a house, or just for people. The photo often shows which side it is on.
    const half = [grown(a, (a + b) / 2, 0.5), grown((a + b) / 2, b, 0.5)], room = !row && Math.min(da, db) > 9.5;
    const drive = room && Math.min(...half) < 0.8 && luck("drive") < 0.86, side = Math.abs(half[0] - half[1]) > 0.12 ? (half[0] < half[1] ? -1 : 1) : right > left ? 1 : -1, wide = drive ? 6.2 : 2.2, mid = drive ? (side > 0 ? b - 0.8 - wide / 2 : a + 0.8 + wide / 2) : a + (b - a) * (0.25 + 0.5 * luck("gate"));
    // What lies on the ground: grass where the photo is green, and a drive or a path to the door.
    const r = luck("made"), made = row ? (r < 0.6 ? SLABS : r < 0.85 ? BLOCKS : GRAVEL) : r < 0.42 ? BLOCKS : r < 0.62 ? TARMAC : r < 0.88 ? GRAVEL : SLABS, floor = (kind, from, to) => { const c = (from + to) / 2; if (to - from > 6) { lay(kind, spot(from, face), spot(c, face), reach(from), reach(c), made); lay(kind, spot(c, face), spot(to, face), reach(c), reach(to), made); } else if (to - from > 0.6) lay(kind, spot(from, face), spot(to, face), reach(from), reach(to), made); };
    if (!old || grown(a, b, 0) > 0.4) {
      const [from, to] = drive ? (side > 0 ? [a, mid - wide / 2] : [mid + wide / 2, b]) : [a, b];
      if (to - from > 2 && grown(from, to, luck("grass")) > 0.34) floor(LAWN, from, to); else floor(PAVED, from, to);
      if (drive) floor(PAVED, mid - wide / 2 - 0.8, mid + wide / 2 + 0.8); else floor(PAVED, mid - 1.1, mid + 1.1);
    }
    if (kind >= 0) for (const [p, q] of [[a, mid - wide / 2], [mid + wide / 2, b]]) if (q - p > 1.2) {
      const c = (p + q) / 2;
      if (q - p > 9) { add(kind, at(p), at(c), luck("tone")); add(kind, at(c), at(q), luck("tone")); } else add(kind, at(p), at(q), luck("tone"));
    }
    // Along one side of the garden, up to the house.
    if ((h.right || row) && db < 26 && !full(...spot(b, face + 1.5)) && luck("beside") < 0.72) add(kind < 0 ? (luck("low") < 0.5 ? HEDGE : WALL) : kind === PICKET ? WALL : kind, spot(b, face + (row ? 0 : -1)), at(b), luck("tone"));
    if (drive && luck("car") < 0.5) { const deep = side > 0 ? db : da, t = face + Math.min(deep - 5.2, Math.max(4.8, deep / 2)); if (deep > 10 && !full(...spot(mid, t))) park(spot(mid, t), Math.atan2(n[0], n[1]) + (luck("nose") < 0.6 ? Math.PI : 0), luck("paint")); }
    else curb(h, middle);
  }
  /** `turn` is a compass direction, in radians. */
  function park([x, y], turn, paint) { add(CAR, [x, y], [((((turn * 180) / Math.PI) % 360) + 360) % 360, 0], paint); }
  /** Cars along the curb, two wheels on the pavement, outside houses that have nowhere else to put one. */
  function curb({ n, face, low, high, row, old, key }, depth) {
    if (chance(`${key}curb`) > (old ? 0.16 : row ? 0.62 : 0.2)) return;
    const way = [-n[1], n[0]], s = (low + high) / 2, x = way[0] * s + n[0] * face, y = way[1] * s + n[1] * face, all = near(x, y);
    let best = null;
    for (const r of all) { const d = r.away(x, y); if (!best || d < best.d) best = { d, r }; }
    if (!best || best.r.wide < 5.5 || best.r.wide > 9.5 || best.d > MOST + 14) return;
    const [qx, qy] = best.r.nearest(x, y), out = [(x - qx) / (best.d || 1), (y - qy) / (best.d || 1)], off = best.r.wide - 0.9, px = qx + out[0] * off, py = qy + out[1] * off;
    // Never near a junction, and never in front of a drive on the same spot.
    if (Math.abs(out[0] * best.r.dir[0] + out[1] * best.r.dir[1]) > 0.1 || near(px, py).some((r) => r !== best.r && r.away(px, py) < r.wide + 14 && Math.abs(r.dir[0] * best.r.dir[0] + r.dir[1] * best.r.dir[1]) < 0.94) || full(px, py)) return;
    // Britain drives on the left, so that is the way most of them point.
    const onLeft = best.r.dir[0] * out[1] - best.r.dir[1] * out[0] > 0 ? 1 : -1, forward = chance(`${key}way`) < 0.78 ? 1 : -1, d = [best.r.dir[0] * onLeft * forward, best.r.dir[1] * onLeft * forward];
    park([px, py], Math.atan2(d[0], d[1]), chance(`${key}paint`));
  }
  // Two cars never stand in each other.
  const cars = new Set(), kept = out.filter(([kind, x, y]) => { if (kind !== CAR) return true; const cx = Math.round(x / 40), cy = Math.round(y / 40); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (cars.has(`${cx + i},${cy + j}`)) return false; cars.add(`${cx},${cy}`); return true; });
  return Int16Array.from([...kept, ...floors[0], ...floors[1]].flat());
}
