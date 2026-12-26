// Finds the side of every house that faces its street, so front doors and shop windows are there and not at the back. The map often draws a whole old street as one outline, so this also cuts it into the separate houses that stand there: each has its own color, windows and door, and a shop only where the map has one.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { chance } from "./colors.mjs";
import { furnish, litOf } from "./furnish.mjs";
import { gardens, walks } from "./gardens.mjs";

const FLAT = 0, GABLE = 3, SLOPE = 4, HOUSE = 5, SHOP = 6;
/** Everything on the map is in half meters. A street is looked for this far in front of a wall. */
const REACH = 44, CELL = 40;
/** This far from the middle of a town, in half meters, its streets are old and every house is different. */
const OLD = 1300;
const BRICK = ["#a1735c", "#936551", "#ab8068", "#8d6350", "#ad8a74", "#97604e"], PALE = ["#ebe5d6", "#e6ddc7", "#f0ede5", "#dfd9cc", "#e5d9c3"], BUFF = ["#b9a17c", "#c0ab88"];
/** What old fronts are covered with here and there: tiles that hang on the upper floors in the Weald, oak frames, and painted boards toward Kent. Flint walls stand on the chalk and along the coast. */
const PLAIN = 0, HUNG = 1, OAK = 2, BOARDS = 3, FLINT = ["#a39c8f", "#978f83", "#aca596"];
const CHALK = new Set(["alton", "arundel", "basingstoke", "bishop-s-waltham", "bognor-regis", "brighton", "chichester", "eastbourne", "havant", "lewes", "newhaven", "peacehaven", "petersfield", "romsey", "rye", "seaford", "selsey", "shoreham-by-sea", "steyning", "winchester", "worthing", "new-alresford", "stockbridge", "whitchurch", "overton", "storrington", "hassocks"]);
const WHOLE = /church|chapel|worship|cathedral|school|college|university|hospital|hotel|hall|museum|theatre|cinema|station|library|court|castle|government|civic|public|industrial|warehouse|apartments|dormitory|garage|parking|sport|barn|office/;
const SOLD = 1, CORNER = 2, FRONT = 4, DOOR = 8, FINISH = 16, FACED = 64;
const pick = (list, r) => list[Math.min(list.length - 1, Math.floor(r * list.length))], tenth = (v) => Math.round(v * 10) / 10;
const pairs = (p) => { const out = []; for (let i = 10; i < p.length; i += 2) out.push([p[i], p[i + 1]]); return out; };
const size = (r) => { let s = 0; for (let i = 0; i < r.length; i++) { const a = r[i], b = r[(i + 1) % r.length]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };
const holds = (r, x, y) => { let inside = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < ((r[j][0] - r[i][0]) * (y - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) inside = !inside; return inside; };
const span = (r, [x, y]) => { let low = Infinity, high = -Infinity; for (const p of r) { const at = p[0] * x + p[1] * y; low = Math.min(low, at); high = Math.max(high, at); } return [low, high]; };
/** The spot on a line that is nearest to a point. */
const nearest = (ax, ay, bx, by, x, y) => { const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1))); return [ax + dx * t, ay + dy * t]; };

const unit = (x, y) => { const l = Math.hypot(x, y) || 1; return [x / l, y / l]; };

/** The way across a gable roof, from one eaves to the other, as OpenCities works it out. */
function acrossOf(ring, turn) {
  let along = [1, 0], longest = 0;
  ring.forEach((a, i) => { const b = ring[(i + 1) % ring.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l > longest) [longest, along] = [l, [(b[0] - a[0]) / l, (b[1] - a[1]) / l]]; });
  const other = [-along[1], along[0]], wide = (w) => { const [low, high] = span(ring, w); return high - low; };
  return (wide(other) > wide(along)) !== (turn === 1) ? along : other;
}

/** The part of an outline on one side of a line across `way`. */
function side(ring, way, at, up) {
  const off = (p) => (p[0] * way[0] + p[1] * way[1] - at) * up, out = [];
  ring.forEach((a, i) => {
    const b = ring[(i + 1) % ring.length], p = off(a), q = off(b);
    if (p >= 0) out.push(a);
    if (p * q < 0) { const t = p / (p - q); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
  });
  return out.filter((p, i) => { const q = out[(i + 1) % out.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 0.08; });
}

/** Cuts one piece of a roof along a line, and keeps its slope. Null when its roof can't be cut there. */
function cut(p, way, at) {
  const ring = pairs(p), [top, , kind, rise, turn] = p, out = [];
  if (kind !== FLAT && kind !== GABLE && kind !== SLOPE) return null;
  for (const up of [-1, 1]) {
    const half = side(ring, way, at, up);
    if (half.length < 3 || Math.abs(size(half)) < 1.5) continue;
    let head = p.slice(0, 10);
    if (kind === SLOPE) {
      const down = [Math.sin((turn * Math.PI) / 180), Math.cos((turn * Math.PI) / 180)], [low, high] = span(ring, down), [l, h] = span(half, down), height = (v) => top - rise + (rise * (high - v)) / (high - low || 1);
      head[0] = tenth(height(l)); head[3] = tenth(height(l) - height(h));
    } else if (kind === GABLE) {
      const across = acrossOf(ring, turn), [low, high] = span(ring, across), [l, h] = span(half, across);
      if (Math.abs(low - l) > 0.6 || Math.abs(high - h) > 0.6) return null;
      const same = [0, 1].find((t) => { const a = acrossOf(half, t); return Math.abs(a[0] * across[0] + a[1] * across[1]) > 0.995; });
      if (same === undefined) return null;
      head[4] = same;
    }
    out.push([...head, ...half.flatMap(([x, y]) => [tenth(x), tenth(y)])]);
  }
  return out;
}

/** Works on one town. `green` tells where its photos show lawns, see scripts/gardens.mjs. Returns how many houses it found the front of, and how many it cut out of longer rows. */
export function fronts(folder, green) {
  const read = (name) => JSON.parse(readFileSync(join(folder, name), "utf8")), scene = read("scene.json"), facts = read("facts.json"), place = read("place.json");
  const shops = existsSync(join(folder, "street.json")) ? read("street.json").shops ?? [] : [], [lat, lon] = place.center, east = 111320 * Math.cos((lat * Math.PI) / 180);
  // Tile-hanging is a habit of the Weald, between the North Downs and the South Downs, and white boards of its eastern end.
  const weald = lat > 50.9 && lat < 51.24 && lon > -0.86, eastern = lon > 0.02, chalk = CHALK.has(folder.split(/[\\/]/).filter(Boolean).pop());
  const marks = new Set((place.landmarks ?? []).map((l) => l.id));
  const cells = (size) => { const map = new Map(); return { add: (x0, y0, x1, y1, v) => { for (let x = Math.floor(x0 / size); x <= Math.floor(x1 / size); x++) for (let y = Math.floor(y0 / size); y <= Math.floor(y1 / size); y++) { const k = x * 65536 + y, list = map.get(k); if (list) list.push(v); else map.set(k, [v]); } }, at: (x, y) => map.get(Math.floor(x / size) * 65536 + Math.floor(y / size)) ?? [] }; };
  // Streets, and the houses that could stand in between.
  const roads = cells(CELL), solid = cells(CELL);
  for (const r of scene.roads) for (let i = 1; i + 3 < r.length; i += 2) { const [a, b, c, d] = r.slice(i, i + 4); roads.add(Math.min(a, c) - REACH, Math.min(b, d) - REACH, Math.max(a, c) + REACH, Math.max(b, d) + REACH, { a, b, c, d, road: r, wide: Math.floor(r[0]), dir: unit(c - a, d - b), away: (x, y) => { const q = nearest(a, b, c, d, x, y); return Math.hypot(q[0] - x, q[1] - y); }, nearest: (x, y) => nearest(a, b, c, d, x, y) }); }
  const groups = new Map(), rings = new Map();
  for (const p of scene.parts) {
    if (!groups.has(p[8])) groups.set(p[8], []);
    groups.get(p[8]).push(p);
    if (p[1]) continue;
    const ring = pairs(p), xs = ring.map((q) => q[0]), ys = ring.map((q) => q[1]);
    rings.set(p, ring);
    solid.add(Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), ring);
  }
  const full = (x, y) => solid.at(x, y).some((r) => holds(r, x, y));
  /** How far the street is from a wall that faces it, or nothing. */
  const street = (x, y, nx, ny) => {
    let best = REACH;
    for (const { a, b, c, d } of roads.at(x, y)) {
      const q = nearest(a, b, c, d, x, y), dx = q[0] - x, dy = q[1] - y, far = Math.hypot(dx, dy);
      if (far >= best || dx * nx + dy * ny < far * 0.62) continue;
      let clear = true;
      for (let t = 2.5; t < far - 1 && clear; t += 4) clear = !full(x + (dx / far) * t, y + (dy / far) * t);
      if (clear) best = far;
    }
    return best < REACH ? best : null;
  };
  const sold = shops.map((s) => [(s.at[1] - lon) * east * 2, (s.at[0] - lat) * 111320 * 2]), near = cells(CELL);
  for (const s of sold) near.add(s[0] - 24, s[1] - 24, s[0] + 24, s[1] + 24, s);

  const parts = [], yards = [];
  let faced = 0, homes = 0;
  for (const [group, list] of groups) {
    const walls = list.filter((p) => !p[1] && (p[5] === HOUSE || p[5] === SHOP));
    if (!walls.length || list.some((p) => !p[1] && p[5] !== HOUSE && p[5] !== SHOP)) { parts.push(...list); continue; }
    // The outer walls that see a street.
    const fronts = [];
    for (const p of walls) {
      const ring = rings.get(p);
      ring.forEach((a, i) => {
        const b = ring[(i + 1) % ring.length], long = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (long < 3.4) return;
        const n = [(b[1] - a[1]) / long, (a[0] - b[0]) / long], x = (a[0] + b[0]) / 2, y = (a[1] + b[1]) / 2;
        if (full(x + n[0] * 0.8, y + n[1] * 0.8)) return;
        const far = street(x, y, n[0], n[1]);
        if (far !== null) fronts.push({ p, a, b, n, long, far, score: far - Math.min(long, 24) * 0.5 });
      });
    }
    if (!fronts.length) { parts.push(...list); continue; }
    fronts.sort((a, b) => a.score - b.score);
    const first = fronts[0], faces = fronts.filter((f) => f.n[0] * first.n[0] + f.n[1] * first.n[1] > 0.94 && f.far < first.far + 12 || f.far < 15);
    faced++;

    // One outline can hold a whole street of houses.
    const id = walls[0][9], fact = facts[id], area = walls.reduce((sum, p) => sum + Math.abs(size(rings.get(p))), 0) / 4, pitched = walls.reduce((sum, p) => sum + (p[2] ? Math.abs(size(rings.get(p))) : 0), 0) / 4;
    const top = Math.max(...walls.map((p) => p[0])), c = walls[0], old = Math.hypot(c[10], c[11]) < OLD, wide = old ? 12.6 : 10.2;
    const bands = [];
    for (const f of faces) {
      const own = bands.find((b) => b.n[0] * f.n[0] + b.n[1] * f.n[1] > 0.975);
      if (own) own.all.push(f); else bands.push({ n: f.n, all: [f] });
    }
    for (const b of bands) {
      const sum = b.all.reduce(([x, y], f) => [x + f.n[0] * f.long, y + f.n[1] * f.long], [0, 0]), l = Math.hypot(...sum);
      b.n = [sum[0] / l, sum[1] / l]; b.way = [-b.n[1], b.n[0]]; b.long = b.all.reduce((s, f) => s + f.long, 0);
      b.runs = b.all.map((f) => span([f.a, f.b], b.way)).sort((p, q) => p[0] - q[0]).reduce((out, r) => { const last = out.at(-1); if (last && r[0] < last[1] + 5) last[1] = Math.max(last[1], r[1]); else out.push([...r]); return out; }, []);
    }
    const row = !marks.has(id) && !(fact?.name && c[5] !== SHOP) && !WHOLE.test(fact?.use ?? "") && area > 95 && top < (old ? 37 : 21) && (old || pitched > area * 0.6) && bands.some((b) => b.runs.some(([a, z]) => z - a > (old ? 22 : 38)));
    if (!row) {
      const n = first.n, way = [-n[1], n[0]], all = walls.map((p) => span(rings.get(p), way));
      if (area > 34 && area < 420) yards.push({ n, face: Math.max(...faces.filter((f) => f.n[0] * n[0] + f.n[1] * n[1] > 0.94).map((f) => f.a[0] * n[0] + f.a[1] * n[1])), low: Math.min(...all.map((s) => s[0])), high: Math.max(...all.map((s) => s[1])), left: true, right: true, row: false, old, key: `${group}` });
      for (const p of list) parts.push(p[1] || (p[5] !== HOUSE && p[5] !== SHOP) ? p : facing(p, rings.get(p), faces, 0, p[5] === SHOP));
      continue;
    }
    const stacks = list.filter((p) => p[1] > 1 && p[0] - p[1] > 2).map((p) => { const r = pairs(p); return [r.reduce((s, q) => s + q[0], 0) / r.length, r.reduce((s, q) => s + q[1], 0) / r.length]; });
    let next = 1;
    for (const b of bands) {
      b.lines = [];
      for (const [from, to] of b.runs) {
        const count = Math.max(1, Math.round((to - from) / wide)), step = (to - from) / count;
        // The roof itself often shows where one house ends, and chimneys stand between two of them.
        const ends = b.all.flatMap((f) => span([f.a, f.b], b.way)), smoke = stacks.map((s) => s[0] * b.way[0] + s[1] * b.way[1]);
        let last = from;
        for (let i = 1; i < count; i++) {
          let at = from + step * (i + (old ? (chance(`${group}:${i}:${Math.round(from)}`) - 0.5) * 0.44 : 0));
          const close = (all, reach) => all.reduce((best, v) => (Math.abs(v - at) < Math.abs((best ?? 1e9) - at) && Math.abs(v - at) < reach ? v : best), null);
          at = close(ends, 3) ?? close(smoke, 2.4) ?? at;
          if (at - last > step * 0.55 && to - at > step * 0.45) b.lines.push(last = at);
        }
      }
      b.first = next; next += b.lines.length + 1;
      for (const [from, to] of b.runs) {
        const ends = [from, ...b.lines.filter((l) => l > from && l < to).sort((p, q) => p - q), to];
        for (let i = 0; i + 1 < ends.length; i++) {
          const on = b.all.filter((f) => { const [l, h] = span([f.a, f.b], b.way); return h > ends[i] + 1 && l < ends[i + 1] - 1; });
          if (on.length) yards.push({ n: b.n, face: Math.max(...on.map((f) => f.a[0] * b.n[0] + f.a[1] * b.n[1])), low: ends[i], high: ends[i + 1], left: i === 0, right: i + 2 === ends.length, row: true, old, key: `${group}:${b.first}:${Math.round(ends[i])}` });
        }
      }
    }
    homes += next - 1;
    // Houses that share one long, level roofline were built together, and still look alike.
    const mean = walls.reduce((sum, p) => sum + p[0] * Math.abs(size(rings.get(p))), 0) / area / 4, uneven = Math.sqrt(walls.reduce((sum, p) => sum + (p[0] - mean) ** 2 * Math.abs(size(rings.get(p))), 0) / area / 4), alike = area > 600 && mean > 17 && uneven < 4;
    const looks = new Map(), base = c[6], town = chance(`${group}look`);
    const own = (number, b, x, y) => {
      if (looks.has(number)) return looks.get(number);
      const r = chance(`${group}/${number}`), q = chance(`${number}/${group}`), pale = PALE.includes(base);
      let wall = !base || alike ? base : old ? (r < (pale ? 0.5 : 0.3) ? base : r < 0.62 ? pick(BRICK, q) : r < 0.92 ? pick(PALE, q) : pick(BUFF, q)) : r < 0.84 ? base : pick(pale ? BRICK : PALE, q);
      const own = chance(`${number}:${group}`), oak = weald ? 0.10 : 0.06, hung = oak + (weald ? 0.24 : 0), boards = hung + (eastern ? 0.16 : 0), finish = !old || !base || alike ? PLAIN : own < oak ? OAK : own < hung ? HUNG : own < boards ? BOARDS : PLAIN;
      if (finish === OAK || finish === BOARDS) wall = pick(PALE, q);
      else if (finish === HUNG && !PALE.includes(wall)) wall = pick(BRICK, q);
      else if (old && chalk && base && !alike && own > 0.86) wall = pick(FLINT, q);
      const shop = c[5] === SHOP && (near.at(x, y).some((s) => Math.abs((s[0] - x) * b.way[0] + (s[1] - y) * b.way[1]) < wide * 0.55 && Math.hypot(s[0] - x, s[1] - y) < 24) || (old && Math.hypot(x, y) < 460 && town < 0.8 && q < 0.45));
      const look = { wall, shop, finish, door: null, shade: 1 + (chance(`${number}roof${group}`) - 0.5) * (old ? 0.24 : 0.08) };
      looks.set(number, look);
      return look;
    };
    const put = (p) => {
      const ring = pairs(p), x = ring.reduce((s, q) => s + q[0], 0) / ring.length, y = ring.reduce((s, q) => s + q[1], 0) / ring.length;
      // The street that this piece belongs to is the one its nearest front looks at.
      let band = bands[0], best = Infinity;
      for (const b of bands) for (const f of b.all) { const q = nearest(...f.a, ...f.b, x, y), far = Math.hypot(q[0] - x, q[1] - y); if (far < best) [best, band] = [far, b]; }
      const [low, high] = span(ring, band.way);
      if (!p[1]) for (const at of band.lines) if (at > low + 1.6 && at < high - 1.6) {
        const halves = cut(p, band.way, at);
        if (halves?.length === 2) { halves.forEach(put); return; }
      }
      const middle = (low + high) / 2, number = band.first + band.lines.filter((l) => l < middle).length;
      const front = band.all.reduce((near2, f) => { const q = nearest(...f.a, ...f.b, x, y), far = Math.hypot(q[0] - x, q[1] - y); return far < near2.far ? { far, q } : near2; }, { far: Infinity, q: [x, y] }).q;
      if (p[1]) { parts.push(p); return; }
      const like = own(number, band, front[0], front[1]), copy = [...p];
      copy[6] = like.wall;
      if (copy[7]?.length === 7) copy[7] = `#${[1, 3, 5].map((i) => Math.min(255, Math.round(parseInt(copy[7].slice(i, i + 2), 16) * like.shade)).toString(16).padStart(2, "0")).join("")}`;
      const done = facing(copy, ring, faces, old ? number : 0, like.shop, like.finish);
      parts.push(done);
      // Only the widest piece of a front has the door.
      if (done[5] & DOOR) { const long = Math.hypot(done[12] - done[10], done[13] - done[11]); if (!like.door) like.door = { done, long }; else if (long > like.door.long) { like.door.done[5] -= DOOR; like.door = { done, long }; } else done[5] -= DOOR; }
    };
    list.forEach(put);
  }
  const spot = (a, o) => [(o - lon) * east * 2, (a - lat) * 222640], spots = shops.filter((s) => s.at).map((s) => spot(...s.at));
  for (const [road, kind] of walks(scene.roads, yards, spots, roads.at, full)) road[0] = Math.floor(road[0]) + kind;
  writeFileSync(join(folder, "scene.json"), JSON.stringify({ ...scene, parts }));
  const file = join(dirname(fileURLToPath(import.meta.url)), "../furniture/gb", `${folder.split(/[\\/]/).filter(Boolean).pop()}.json`);
  const things = Int16Array.from([...gardens(yards, roads.at, full, green), ...furnish(file, spot, roads.at, full)]);
  if (existsSync(file)) writeFileSync(join(folder, "place.json"), JSON.stringify({ ...place, lit: litOf(file, spot) }, null, 2));
  writeFileSync(join(folder, "gardens.bin"), Buffer.from(things.buffer));
  return [faced, homes, things.length / 6];
}

/** Starts the outline at the wall that faces the street. The look then says so, in bits: a shop, a corner with two fronts, that the first wall is a front, its door, two for what covers it, and from 64 up a number for each house in a row. */
function facing(p, ring, faces, number, shop, finish = PLAIN) {
  const wall = (i) => { const a = ring[i], b = ring[(i + 1) % ring.length], long = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return { long, n: [(b[1] - a[1]) / long, (a[0] - b[0]) / long], x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; };
  const away = (f, w) => { const q = nearest(...f.a, ...f.b, w.x, w.y); return Math.hypot(q[0] - w.x, q[1] - w.y); };
  let first = -1, best = 1.5, corner = 0;
  for (let i = 0; i < ring.length; i++) { const w = wall(i); if (w.long > best && faces.some((f) => f.n[0] * w.n[0] + f.n[1] * w.n[1] > 0.94 && away(f, w) < 1.2)) [first, best] = [i, w.long]; }
  if (first >= 0) { const w = wall(first); if (faces.some((f) => Math.abs(f.n[0] * w.n[0] + f.n[1] * w.n[1]) < 0.35 && away(f, w) < 14)) corner = CORNER; }
  const at = Math.max(0, first), look = FACED * (1 + number) + (shop ? SOLD : 0) + corner + (first >= 0 ? FRONT + DOOR : 0) + FINISH * finish;
  return [...p.slice(0, 5), look, ...p.slice(6, 10), ...ring.slice(at).flat(), ...ring.slice(0, at).flat()];
}
