// Outlines on the ground, in the half meters that OpenCities counts in, and what can be asked about them.

export type P = [x: number, y: number];
type Row = [id: string | 0, height2: number, ...ring: number[]];
export type Part = (number | string)[];
export type Scene = { buildings: Row[]; parts: Part[]; roads: number[][]; gone?: number[]; green: number[][]; water: number[][] };

export const METERS = 111_320;

export const roll = (n: number, k: number) => { const s = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return s - Math.floor(s); };
export const pick = <T,>(list: readonly T[], r: number) => list[Math.min(list.length - 1, Math.floor(r * list.length))];
export const area = (r: P[]) => r.reduce((s, [x, y], i) => { const [a, b] = r[(i + 1) % r.length]; return s + x * b - a * y; }, 0) / 2;
export const middle = (r: P[]): P => { let x = 0, y = 0; for (const q of r) { x += q[0]; y += q[1]; } return [x / r.length, y / r.length]; };
export const flat = (r: P[]) => r.flatMap(([x, y]) => [Math.round(x * 10) / 10, Math.round(y * 10) / 10]);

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
  private size: number;
  constructor(size: number) { this.size = size; }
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

/** Meters as the half meters that OpenCities counts in. */
export const half = (v: number) => Math.round(v * 20) / 10;
