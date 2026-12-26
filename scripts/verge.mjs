// The laser scan sees the middle of a tree's crown, not its trunk. Where a crown hangs over a street the trunk would stand on the road, so it moves to the edge.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const CELL = 32;

/** Moves the trees that stand on a road in this place to its edge, and leaves out the ones that would end up in a house. Returns how many it moved and left out. */
export function verge(folder) {
  if (!existsSync(join(folder, "trees.bin"))) return [0, 0];
  const scene = JSON.parse(readFileSync(join(folder, "scene.json"), "utf8")), raw = readFileSync(join(folder, "trees.bin"));
  const trees = new Int16Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length)), roads = new Map(), houses = new Map();
  const put = (map, x0, y0, x1, y1, item) => { for (let a = Math.floor(x0 / CELL); a <= Math.floor(x1 / CELL); a++) for (let b = Math.floor(y0 / CELL); b <= Math.floor(y1 / CELL); b++) { const k = `${a},${b}`; if (!map.has(k)) map.set(k, []); map.get(k).push(item); } };
  // Everything on the map is in half meters, and a road starts with its width in meters.
  for (const [width, ...p] of scene.roads) for (let i = 0; i + 3 < p.length; i += 2) {
    const [ax, ay, bx, by] = p.slice(i, i + 4), far = width + 3;
    put(roads, Math.min(ax, bx) - far, Math.min(ay, by) - far, Math.max(ax, bx) + far, Math.max(ay, by) + far, [ax, ay, bx, by, width]);
  }
  for (const ring of [...scene.parts.map((p) => p.slice(10)), ...scene.buildings.map((b) => b.slice(2))]) {
    const x = ring.filter((_, i) => i % 2 === 0), y = ring.filter((_, i) => i % 2);
    if (x.length > 2) put(houses, Math.min(...x), Math.min(...y), Math.max(...x), Math.max(...y), ring);
  }
  const at = (map, x, y) => map.get(`${Math.floor(x / CELL)},${Math.floor(y / CELL)}`) ?? [];
  // The road that this spot is deepest inside: how far it has to move, and which way.
  const on = (x, y) => {
    let worst = null;
    for (const [ax, ay, bx, by, width] of at(roads, x, y)) {
      const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1))), ox = x - ax - dx * t, oy = y - ay - dy * t, d = Math.hypot(ox, oy), deep = width + 0.6 - d;
      if (deep > 0 && (!worst || deep > worst.deep)) { const long = Math.hypot(dx, dy) || 1; worst = { deep, x: d > 0.1 ? ox / d : -dy / long, y: d > 0.1 ? oy / d : dx / long }; }
    }
    return worst;
  };
  const inside = (x, y) => at(houses, x, y).some((r) => { let odd = false; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if (r[i + 1] > y !== r[j + 1] > y && x < ((r[j] - r[i]) * (y - r[i + 1])) / (r[j + 1] - r[i + 1]) + r[i]) odd = !odd; return odd; });
  const kept = [];
  let moved = 0, gone = 0;
  for (let i = 0; i < trees.length; i += 3) {
    let x = trees[i], y = trees[i + 1], w = on(x, y);
    if (w) {
      x += w.x * (w.deep + 1); y += w.y * (w.deep + 1);
      // At a junction the edge of one road can lie on another.
      if (on(x, y) || inside(x, y)) { gone++; continue; }
      moved++;
    }
    kept.push(Math.round(x), Math.round(y), trees[i + 2]);
  }
  if (moved || gone) writeFileSync(join(folder, "trees.bin"), Buffer.from(Int16Array.from(kept).buffer));
  return [moved, gone];
}
