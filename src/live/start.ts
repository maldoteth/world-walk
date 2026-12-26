// Where to begin in a town someone searched for: in its busiest street, looking down it. The middle of a town on the map is often a car park or a back lane.

/** How far from the middle of a town its main street may be, in meters. */
const FAR = 650;
/** From the middle of a street to where people stand beside it, as the engine puts them there. */
const BESIDE = 1.6;

type Spot = [lat: number, lon: number];
export type Begin = { at: Spot; /** A compass direction in degrees. */ facing?: number };
/** Streets, buildings and trees are in half meters east and north of the center. */
export type Town = { center: Spot; roads: number[][]; blocks: number[][]; trees: Int16Array; shops: { at: Spot }[] };

export function mainStreet(middle: Spot, { center, roads, blocks, trees, shops }: Town): Begin | null {
  const wide = 111_320 * Math.cos((center[0] * Math.PI) / 180), flat = ([lat, lon]: Spot) => [(lon - center[1]) * wide, (lat - center[0]) * 111_320];
  const [mx, my] = flat(middle), near = (x: number, y: number, r: number) => Math.hypot(x - mx, y - my) < r;
  const open = shops.map((s) => flat(s.at)).filter(([x, y]) => near(x, y, FAR + 100));
  if (!open.length) return null;
  const count = (x: number, y: number, r: number) => { let n = 0; for (const [a, b] of open) if (Math.abs(a - x) < r && Math.hypot(a - x, b - y) < r) n++; return n; };

  const pieces: number[][] = [];
  /** Beside a crossing people could end up on the other street, looking the wrong way. */
  const crossing = ({ x, y, ux, uy }: { x: number; y: number; ux: number; uy: number }) => pieces.some(([ax, ay, vx, vy, long]) => {
    if (Math.abs(ux * vy - uy * vx) < 0.4) return false;
    const t = Math.max(0, Math.min(long, (x - ax) * vx + (y - ay) * vy));
    return Math.hypot(ax + vx * t - x, ay + vy * t - y) < 9;
  });

  // A spot every few meters along each street, the ones among the most shops first.
  const spots: { x: number; y: number; ux: number; uy: number; w: number; score: number }[] = [];
  for (const [width, ...l] of roads) {
    const w = Math.floor(width), foot = w === 5;
    if (w < 5) continue;
    for (let i = 0; i + 3 < l.length; i += 2) {
      const ax = l[i] / 2, ay = l[i + 1] / 2, dx = l[i + 2] / 2 - ax, dy = l[i + 3] / 2 - ay, long = Math.hypot(dx, dy), ux = dx / long, uy = dy / long;
      if (!long || !near(ax + dx / 2, ay + dy / 2, FAR + 10 + long / 2)) continue;
      pieces.push([ax, ay, ux, uy, long]);
      if (long < 4) continue;
      for (let t = 2; t < long; t += 8) {
        const x = ax + ux * t, y = ay + uy * t;
        if (!near(x, y, FAR)) continue;
        spots.push({ x, y, ux, uy, w, score: count(x, y, 70) + count(x, y, 28) * 1.5 + (foot ? 8 : 0) - Math.hypot(x - mx, y - my) / 60 });
      }
    }
  }
  spots.sort((a, b) => b.score - a.score);

  const walls = blocks.map((b) => { let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity; for (let i = 0; i < b.length; i += 2) { x0 = Math.min(x0, b[i] / 2); x1 = Math.max(x1, b[i] / 2); y0 = Math.min(y0, b[i + 1] / 2); y1 = Math.max(y1, b[i + 1] / 2); } return { b, x0, y0, x1, y1 }; }).filter((w) => near((w.x0 + w.x1) / 2, (w.y0 + w.y1) / 2, FAR + 250));
  /** How far someone can look before a wall, up to `most` meters. */
  const view = (x: number, y: number, dx: number, dy: number, most: number) => {
    const ex = x + dx * most, ey = y + dy * most;
    let far = most;
    for (const { b, x0, y0, x1, y1 } of walls) {
      if (x1 < Math.min(x, ex) || x0 > Math.max(x, ex) || y1 < Math.min(y, ey) || y0 > Math.max(y, ey)) continue;
      for (let i = 0, j = b.length - 2; i < b.length; j = i, i += 2) {
        const px = b[j] / 2 - x, py = b[j + 1] / 2 - y, qx = b[i] / 2 - b[j] / 2, qy = b[i + 1] / 2 - b[j + 1] / 2, k = dx * qy - dy * qx;
        if (Math.abs(k) < 1e-9) continue;
        const t = (px * qy - py * qx) / k, s = (px * dy - py * dx) / k;
        if (t >= 0 && t < far && s >= 0 && s <= 1) far = t;
      }
    }
    return far;
  };
  /** Room for a person and the camera behind them. */
  const cramped = (x: number, y: number) => [0, 1, 2, 3].some((k) => view(x, y, Math.cos((k * Math.PI) / 4), Math.sin((k * Math.PI) / 4), 2.4) < 2.4 || view(x, y, -Math.cos((k * Math.PI) / 4), -Math.sin((k * Math.PI) / 4), 2.4) < 2.4);
  const leaves: [number, number][] = [];
  for (let i = 0; i + 2 < trees.length; i += 3) if (trees[i + 2] > 40 && near(trees[i] / 2, trees[i + 1] / 2, FAR + 60)) leaves.push([trees[i] / 2, trees[i + 1] / 2]);

  let best: Begin | null = null, most = -Infinity;
  for (const s of spots.slice(0, 320)) {
    if (crossing(s)) continue;
    const off = s.w / 2 + BESIDE, x = s.x + s.uy * off, y = s.y - s.ux * off, tight = cramped(x, y) ? 9 : 0;
    for (const way of [1, -1]) {
      const dx = s.ux * way, dy = s.uy * way, far = view(x, y, dx, dy, 110), ahead = open.filter(([a, b]) => { const f = (a - x) * dx + (b - y) * dy; return f > 2 && f < Math.min(90, far + 12) && Math.abs((b - y) * dx - (a - x) * dy) < 18; }).length;
      // A street with houses on both sides, not the edge of a car park.
      let lined = 0;
      for (const on of [8, 22, 38, 56]) for (const side of [1, -1]) if (view(s.x + dx * on, s.y + dy * on, -dy * side, dx * side, 17) < 17) lined++;
      const hidden = leaves.filter(([a, b]) => Math.hypot(a - x - dx * 6, b - y - dy * 6) < 7).length;
      const score = Math.min(ahead, 25) + far / 8 + (s.w === 5 ? 5 : 0) + lined * 1.8 - hidden * 2 - tight - (view(x, y, -dx, -dy, 5) < 5 ? 8 : 0) - Math.hypot(s.x - mx, s.y - my) / 90;
      if (score > most) { most = score; best = { at: [center[0] + s.y / 111_320, center[1] + s.x / wide], facing: (Math.round((Math.atan2(dx, dy) * 180) / Math.PI) + 360) % 360 }; }
    }
  }
  return best;
}
