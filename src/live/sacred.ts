// Churches, mosques and temples. The open map knows where they stand and seldom more, so each gets the shape that is usual in its part of the world.
// Where somebody recorded the height or modeled one piece by piece, that is what people see.
import { area, areas, fill, flat, frame, Grid, half, middle, pairs, pick, roll, wings, type P, type Part, type Scene } from "./shapes.ts";
import type { Element } from "./tiles.ts";

const FLAT = 0, HIP = 1, DOME = 2, GABLE = 3, SLOPE = 4, PLAIN = 3;
const ringOf = (p: Part) => pairs(p.slice(10) as number[]);
/** Meters across a circle of the same size. */
const across = (ring: P[]) => 2 * Math.sqrt(Math.abs(area(ring)) / 4 / Math.PI);
/** How round an outline is: 1 for a circle, 0.95 for eight equal sides, 0.79 for a square. */
export const round = (ring: P[]) => (4 * Math.PI * Math.abs(area(ring))) / ring.reduce((s, [x, y], i) => { const [a, b] = ring[(i + 1) % ring.length]; return s + Math.hypot(a - x, b - y); }, 0) ** 2;
/** Corners around a middle, `far` half meters out, in the same order as `like`. */
const circle = ([x, y]: P, far: number, many: number, like: P[], turn = 0) => { const s = Math.sign(area(like)) || 1; return Array.from({ length: many }, (_, i): P => { const a = turn + (s * i * 2 * Math.PI) / many; return [x + Math.cos(a) * far, y + Math.sin(a) * far]; }); };
/** An outline moved outward, for roofs that reach past the walls. */
const wider = (ring: P[], by: number) => { const m = middle(ring); return ring.map(([x, y]): P => { const d = Math.hypot(x - m[0], y - m[1]) || 1; return [x + ((x - m[0]) / d) * by, y + ((y - m[1]) / d) * by]; }); };

/** Whether someone already modeled one piece by piece: it carries several pieces higher up, or is only the steps around one. Then it stays as they made it. */
function modeled(ring: P[], high: number, upper: P[]) {
  if (high < 4) return true;
  const xs = ring.map((q) => q[0]), ys = ring.map((q) => q[1]), [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  return upper.filter(([x, y]) => x >= x0 && x <= x1 && y >= y0 && y <= y1).length > 3;
}
const middles = (scene: Scene) => scene.parts.filter((p) => p[1]).map((p) => middle(ringOf(p)));

type Put = (top: number, roof: number, rise: number, ring: P[], base?: number) => unknown;
/** A drum with a dome of a recorded height, and a lantern on the largest. */
function domed(high: number, ring: P[], lit: boolean, put: Put) {
  const d = across(ring), lantern = lit ? high * 0.18 : 0, top = high - lantern, rise = Math.min(top * 0.45, d * (lit ? 0.58 : 0.46));
  put(top - rise, FLAT, 0, ring);
  put(top, DOME, rise, ring, top - rise);
  if (lantern) put(high, HIP, lantern * 0.4, circle(middle(ring), d * 0.16, 8, ring), top - 1);
}

/** The sections of a square, with each church as a nave with a steep roof, lower wings, and a tower at the west end. A cathedral drawn in a few tall pieces keeps their heights, and gets the roofs and domes they lack. */
export function churches(scene: Scene, told: Map<string, Element>, group: number, look: number, walls: string[], covers: (r: number) => string[], spire = 0): Part[] {
  const added: Part[] = [], upper = middles(scene), steep = spire ? 0.5 + spire / 24 : 1.1;
  const tags = (p: Part) => told.get(String(p[9]))?.tags, holy = (p: Part) => /^(church|chapel|cathedral)$/.test(tags(p)?.building ?? ""), highOf = (p: Part) => Number(tags(p)?.height ?? 0);
  // Tall pieces that touch belong to one building.
  const tall = scene.parts.filter((p) => !p[1] && p[2] === FLAT && holy(p) && highOf(p) >= 20).map((p) => ({ id: p[9], high: highOf(p), ring: ringOf(p) })), corners = new Grid<{ id: string | number; high: number; at: P }>(8);
  for (const { id, high, ring } of tall) for (const at of ring) corners.add(at[0], at[1], { id, high, at });
  const beside = ([x, y]: P, id: string | number) => corners.near(x, y).filter((o) => o.id !== id && Math.hypot(o.at[0] - x, o.at[1] - y) < 5);

  const kept = scene.parts.filter((p) => {
    if (p[2] !== FLAT || !holy(p)) return true;
    const ring = ringOf(p), high = highOf(p), d = across(ring);
    if (p[1]) {
      // The highest piece, when it is round. In Britain, where towers have no roof to see, it stays flat.
      if (!spire || d < 5 || round(ring) < 0.88 || scene.parts.some((o) => o !== p && Number(o[1]) >= Number(p[0]) - 2 && Math.hypot(Number(o[10]) - ring[0][0], Number(o[11]) - ring[0][1]) < d * 2.4)) return true;
      p[2] = d < 9 ? HIP : DOME;
      p[3] = Math.min(Number(p[0]) - Number(p[1]), half(d / 2));
      p[7] ||= pick(covers(roll(1, 2)), roll(1, 3));
      return true;
    }
    const own = ++group, n = own;
    if (modeled(ring, high || Infinity, upper)) {
      p[5] = Number(p[0]) > 12 ? look : PLAIN;
      p[6] ||= pick(walls, roll(1, 1));
      p[7] ||= pick(covers(roll(1, 2)), roll(1, 3));
      return true;
    }
    const near = high >= 20 ? ring.map((q) => beside(q, p[9])) : [], joined = near.some((l) => l.length), m = joined ? 1 : n;
    const wall = pick(walls, roll(m, 1)), cover = pick(covers(roll(m, 2)), roll(m, 3)), size = Math.abs(area(ring)) / 4;
    const put = (top: number, roof: number, rise: number, r: P[], base = 0, turn = 0) => added.push([half(top), base ? half(base) : 0, roof, half(rise), turn, base ? PLAIN : look, wall, cover, own, p[9], ...flat(r)]);
    if (high >= 12 && d >= 9 && round(ring) > 0.88) {
      // A low round church has a pointed roof. A high one is a drum with a dome, and the largest have a lantern on top.
      if (!spire || high < d * 1.1) return void put(high, HIP, Math.min(high * 0.4, d * 0.24), ring);
      domed(high, ring, d > 25, put);
      return false;
    }
    if (joined) {
      if (high > Math.sqrt(size) * 2.2) { const cap = Math.min(spire, Math.sqrt(size) * 1.1); if (!cap) return void put(high, FLAT, 0, ring); put(high - cap, FLAT, 0, ring); return void put(high, HIP, cap, ring, high - cap); }
      const f = frame(ring), rise = Math.min(9, high * 0.3, (f.wide / 4) * steep);
      // One half of a nave leans on the other half.
      const lean = f.long > f.wide * 2 ? [f.w0, f.w1].findIndex((w) => [f.l0, f.l1].every((l) => { const [x, y] = f.at(l, w); return corners.near(x, y).some((o) => o.id !== p[9] && Math.abs(o.high - high) < 2 && Math.hypot(o.at[0] - x, o.at[1] - y) < 5); })) : -1;
      if (lean >= 0) { const s = lean ? 1 : -1, down = (Math.atan2(f.ay * s, -f.ax * s) * 180) / Math.PI; return void put(high, SLOPE, Math.min(9, (f.wide / 2) * steep), ring, 0, Math.round((down + 360) % 360)); }
      return void put(high, fill(ring) > 0.85 ? GABLE : HIP, rise, ring);
    }
    // A cathedral is higher than a parish church, and those of other countries have a roof on their tower.
    const parts = wings(ring).sort((a, b) => Math.abs(area(b)) - Math.abs(area(a))), eaves = size < 160 ? 3.6 : (size > 2200 ? 14 : 5.5) + 2.5 * roll(n, 4) + (spire ? 2 : 0);
    parts.forEach((r, k) => { const f = frame(r), rise = Math.min(size > 2200 ? 9 : 7, (f.wide / 4) * steep), low = k ? eaves * 0.72 : eaves; if (fill(r) > 0.72) put(low + rise, GABLE, rise, r); else put(low + 1, FLAT, 0, r); });
    if (size > 160) {
      const f = frame(parts[0]), wide = Math.min(size > 2200 ? 20 : 11, f.wide * (spire ? 0.5 : 0.62)), west = f.ax > 0 ? 1 : -1, l = west > 0 ? f.l0 : f.l1, w = (f.w0 + f.w1) / 2, box: P[] = [f.at(l, w - wide / 2), f.at(l + west * wide, w - wide / 2), f.at(l + west * wide, w + wide / 2), f.at(l, w + wide / 2)], up = eaves + (size > 2200 ? 18 : 9) + 5 * roll(n, 5), cap = spire * (wide / 11);
      if (area(box) * area(ring) < 0) box.reverse();
      put(up, FLAT, 0, box);
      if (cap) put(up + cap, HIP, cap, box, up);
    }
    return false;
  });
  return [...kept, ...added];
}

const LIME = ["#ece6d8", "#e6dcc6", "#dccfb4", "#d6c5a4"], CLAY = ["#d3b594", "#ceab88", "#d9bf9f"], BRICK = ["#a8674e", "#b0705a", "#9c6048"], LEAD = ["#8d959a", "#7f888e", "#99a09f"], CREAM = ["#e9e4d8", "#dfd8c8", "#cfc8b8"], GREEN = ["#4f7d6a", "#5b8a76", "#46705f"];
const TIMBER = ["#7a5a44", "#86654c", "#6e503d"], ASH = ["#4c5157", "#565b61", "#43484e"], GOLD = ["#b4572f", "#a84d2a", "#bb6a35"], CARVED = ["#d8c3a0", "#cfae8a", "#e0d2b8"];

/** Mosques with a dome and minarets, and temples with the roofs of their part of the world. `center` is the middle of the square. */
export function worship(scene: Scene, told: Map<string, Element>, group: number, [lat, lon]: P): Part[] {
  const added: Part[] = [], upper = middles(scene);
  const maghreb = lat < 37.5 && lat > 20 && lon < 11.5 && lon > -18, turkish = lat > 36 && lat < 47 && lon > 16 && lon < 45, indian = lat < 36 && lat > 5 && lon > 60 && lon < 92.5, east = lon > 97 && lat > 18.5, south = lon > 92 && lat <= 21;
  const ours = (p: Part) => /^(mosque|temple)$/.test(told.get(String(p[9]))?.tags.building ?? ""), highOf = (p: Part) => Number(told.get(String(p[9]))?.tags.height ?? 0), slim = (p: Part, ring: P[]) => highOf(p) >= 20 && highOf(p) > across(ring) * 2;
  // One mosque can be drawn in many pieces. Only the largest of them carries the dome, and nobody adds minarets to one that has its own.
  const corners = new Grid<{ p: Part; size: number; tower: boolean; dome: boolean; at: P }>(60);
  for (const p of scene.parts) if (ours(p)) { const ring = ringOf(p), size = Math.abs(area(ring)), tower = slim(p, ring), dome = highOf(p) >= 8 && !tower && round(ring) > 0.88; for (const at of ring) corners.add(at[0], at[1], { p, size, tower, dome, at }); }
  const kept = scene.parts.filter((p) => {
    const tags = told.get(String(p[9]))?.tags, kind = tags?.building;
    if (p[2] !== FLAT || p[1] || !ours(p)) return true;
    const ring = ringOf(p), own = ++group, size = Math.abs(area(ring)) / 4, known = Number(tags?.height ?? 0);
    // Whole courtyards and precincts stay low.
    if (modeled(ring, known || Infinity, upper) || size < 40) return true;
    if (known >= 8 && round(ring) > 0.88 && !slim(p, ring)) {
      const wall = pick(maghreb ? CLAY : LIME, roll(1, 1)), cover = pick(turkish ? LEAD : maghreb ? GREEN : CREAM, roll(1, 2));
      domed(known, ring, false, (top, roof, rise, r, base = 0) => added.push([half(top), half(base), roof, half(rise), 0, base ? PLAIN : 7, wall, cover, own, p[9], ...flat(r)]));
      return false;
    }
    if (slim(p, ring)) {
      // A minaret somebody measured, or the tower of a temple.
      const wall = pick(maghreb ? CLAY : LIME, roll(1, 1)), m = middle(ring), far = across(ring);
      const put = (top: number, base: number, roof: number, rise: number, r: P[], look = PLAIN) => added.push([half(top), base ? half(base) : 0, roof, half(rise), 0, look, wall, wall, own, p[9], ...flat(r)]);
      put(known * 0.83, 0, FLAT, 0, ring, 7);
      put(known * 0.95, known * 0.83 - 0.6, FLAT, 0, ring.map(([x, y]): P => [m[0] + (x - m[0]) * 0.56, m[1] + (y - m[1]) * 0.56]));
      put(known, known * 0.95, DOME, known * 0.05, circle(m, far * 0.5, 10, ring));
      return false;
    }
    const near = ring.flatMap(([x, y]) => corners.near(x, y).filter((o) => o.p !== p && Math.hypot(o.at[0] - x, o.at[1] - y) < 50)), annex = near.some((o) => !o.tower && (o.size > size * 4 || (o.size === size * 4 && Number(o.p[8]) < Number(p[8])))), towered = near.some((o) => o.tower), crowned = near.some((o) => !o.tower && o.dome);
    const inside = areas([ring]), body = wings(ring).sort((a, b) => Math.abs(area(b)) - Math.abs(area(a)))[0], f = frame(body), mid = f.at((f.l0 + f.l1) / 2, (f.w0 + f.w1) / 2), wide = f.wide / 2;
    const put = (top: number, base: number, roof: number, rise: number, look: number, wall: string, cover: string, r: P[]) => added.push([half(top), base ? half(base) : 0, roof, half(rise), 0, look, wall, cover, own, p[9], ...flat(r)]);

    if (kind === "temple" && !indian) {
      // Timber halls under a wide tiled roof, and farther south steep ones in two tiers.
      const wall = pick(east ? TIMBER : LIME, roll(own, 1)), cover = pick(east ? ASH : GOLD, roll(own, 2));
      for (const r of wings(ring)) {
        const g = frame(r), eaves = Math.min(known || Infinity, 3.4 + Math.min(4, g.wide / 14)), rise = Math.min(11, (g.wide / 4) * (east ? 0.85 : 1.35));
        put(eaves, 0, FLAT, 0, 4, wall, cover, r);
        if (fill(r) > 0.7) put(eaves + rise, eaves - 0.3, south ? GABLE : HIP, rise, PLAIN, cover, cover, wider(r, east ? 3.4 : 1.6));
      }
      return false;
    }
    if (kind === "temple") {
      // A tower that narrows toward the top, over the shrine.
      const wall = pick(CARVED, roll(own, 1)), low = size > 2500 ? 1.2 : Math.min(known || Infinity, size < 150 ? 4 : 6), foot = Math.min(wide * 0.62, 11);
      put(low, 0, FLAT, 0, 7, wall, wall, ring);
      if (!inside(...mid)) return false;
      for (let k = 0, up = low - 0.5; k < 4; k++) { const step = foot * (0.52 - k * 0.07); put(up + step, up, k < 3 ? FLAT : DOME, k < 3 ? 0 : step, PLAIN, wall, wall, circle(mid, foot * (1.3 - k * 0.27), k < 3 ? 4 : 10, ring, Math.atan2(f.ay, f.ax) + Math.PI / 4)); up += step; }
      return false;
    }
    const wall = pick(maghreb ? CLAY : indian && roll(own, 3) < 0.35 ? BRICK : LIME, roll(annex || towered ? 1 : own, 1)), cover = pick(turkish ? LEAD : maghreb ? GREEN : roll(own, 4) < 0.25 ? GREEN : CREAM, roll(own, 2));
    const high = known >= 5 && known < 26 ? known : size < 150 ? 4.6 : size < 700 ? 7 : 10.5, r = Math.min(wide * (indian ? 0.3 : 0.34), turkish ? 14 : 10);
    put(high, 0, FLAT, 0, 7, wall, pick(CREAM, roll(own, 5)), ring);
    if (annex) return false;
    const dome = (at: P, far: number) => { if (!inside(...at)) return; put(high + far * 0.45, high - 0.5, FLAT, 0, PLAIN, wall, cover, circle(at, far * 2, 12, ring)); put(high + far * 1.45, high + far * 0.45, DOME, far, PLAIN, cover, cover, circle(at, far * 2.06, 14, ring)); };
    if (r > 1.6 && !(maghreb && size > 900)) {
      if (!crowned) dome(mid, r);
      // Three in a row over a wide hall, the middle one the largest.
      if (indian && f.long > f.wide * 1.25) for (const s of [1, -1]) dome(f.at((f.l0 + f.l1) / 2 + s * f.long * 0.3, (f.w0 + f.w1) / 2), r * 0.74);
      if (turkish && size > 900) for (const [i, j] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) dome(f.at((f.l0 + f.l1) / 2 + i * f.long * 0.33, (f.w0 + f.w1) / 2 + j * f.wide * 0.33), r * 0.36);
    }
    if (towered) return false;
    // Minarets stand at the corners: square in the west of North Africa, and slim and round elsewhere.
    const thick = maghreb ? (size > 900 ? 6 : 3.4) : size > 900 ? 3 : 2, up = Math.min(maghreb ? 38 : 52, high * (turkish ? 2.9 : 2.3) + 5 + (size > 2000 ? 8 : 0)), many = maghreb || size < 900 ? 1 : size < 3500 ? 2 : 4, first = Math.floor(roll(own, 6) * 4);
    const spots = [[0, 0], [0, 1], [1, 1], [1, 0]].map(([i, j]): P => f.at(i ? f.l1 - thick : f.l0 + thick, j ? f.w1 - thick : f.w0 + thick)), turn = Math.atan2(f.ay, f.ax) + Math.PI / 4;
    for (let k = 0; k < many; k++) {
      const at = spots[(first + k) % 4];
      if (maghreb) {
        put(up * 0.82, 0, FLAT, 0, PLAIN, wall, cover, circle(at, thick * 1.41, 4, ring, turn));
        put(up, up * 0.82 - 0.2, HIP, thick * 0.4, PLAIN, wall, cover, circle(at, thick * 0.75, 4, ring, turn));
        continue;
      }
      const cap = turkish ? up * 0.2 : up * 0.09, neck = up - cap;
      put(neck, 0, FLAT, 0, PLAIN, wall, cover, circle(at, thick, 8, ring));
      put(neck * 0.78 + 0.9, neck * 0.78, FLAT, 0, PLAIN, wall, wall, circle(at, thick * 1.5, 8, ring));
      put(up, neck, turkish ? HIP : DOME, cap, PLAIN, cover, cover, circle(at, thick * 1.1, 8, ring));
    }
    return false;
  });
  return [...kept, ...added];
}
