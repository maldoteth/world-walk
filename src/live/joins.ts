// The map of the whole world is kept on a grid of half a meter. There a small bridge often ends a hand's breadth past the street it leads to, without touching it.
// Read as it stands, the bridge would pass over that street, and lift both ends of it five meters into the air. So the street gets a corner right where the bridge ends.
type Way = { tags: Record<string, string>; geometry?: { lat: number; lon: number }[]; nodes?: number[] };

/** How far a bridge may end from a street that it leads to, in steps of the grid. */
const NEAR = 3, CELL = 256;

/** Joins bridges to the streets at their ends. `at` turns the number of a corner into its place on the grid. */
export function join(ways: Way[], at: (node: number) => [x: number, y: number]) {
  const ends = new Map<string, { node: number; x: number; y: number; spot: { lat: number; lon: number }; of: Way }[]>(), keyOf = (x: number, y: number) => `${Math.floor(x / CELL)} ${Math.floor(y / CELL)}`;
  for (const w of ways) if (w.tags.bridge && w.tags.highway && w.nodes && w.geometry) for (const i of [0, w.nodes.length - 1]) {
    const [x, y] = at(w.nodes[i]), key = keyOf(x, y), list = ends.get(key), end = { node: w.nodes[i], x, y, spot: w.geometry[i], of: w };
    if (list) list.push(end); else ends.set(key, [end]);
  }
  if (!ends.size) return;
  for (const w of ways) {
    if (w.tags.bridge || w.tags.tunnel || !w.tags.highway || !w.nodes || !w.geometry) continue;
    const { nodes, geometry } = w, has = new Set(nodes);
    for (let i = 0; i + 1 < nodes.length; i++) {
      const [ax, ay] = at(nodes[i]), [bx, by] = at(nodes[i + 1]), dx = bx - ax, dy = by - ay, long = dx * dx + dy * dy;
      if (!long) continue;
      const found: { t: number; node: number; spot: { lat: number; lon: number } }[] = [];
      for (let p = Math.floor((Math.min(ax, bx) - NEAR) / CELL); p <= Math.floor((Math.max(ax, bx) + NEAR) / CELL); p++) for (let q = Math.floor((Math.min(ay, by) - NEAR) / CELL); q <= Math.floor((Math.max(ay, by) + NEAR) / CELL); q++) for (const e of ends.get(`${p} ${q}`) ?? []) {
        if (has.has(e.node)) continue;
        const t = ((e.x - ax) * dx + (e.y - ay) * dy) / long;
        // Already joined at a corner of this stretch.
        if (t <= 0 || t >= 1 || Math.hypot(ax + dx * t - e.x, ay + dy * t - e.y) > NEAR || e.of.nodes!.includes(nodes[i]) || e.of.nodes!.includes(nodes[i + 1])) continue;
        has.add(e.node); found.push({ t, node: e.node, spot: e.spot });
      }
      if (!found.length) continue;
      found.sort((a, b) => a.t - b.t);
      nodes.splice(i + 1, 0, ...found.map((f) => f.node)); geometry.splice(i + 1, 0, ...found.map((f) => f.spot));
      i += found.length;
    }
  }
}
