// Country lanes. The map doesn't say which roads have a pavement beside them, and the engine lays one along every road.
// Here a road counts as a lane where hardly any building stands near it, and its width ends in .01 to tell the engine so. See `lane` in src/street.ts.

/** The side of a cell in half meters, and how many buildings in the nine cells around a road make it a street. */
const NEAR = 90, FEW = 10;

/** Cuts roads where the houses begin and end, and marks the parts outside. */
export function lanes(roads: number[][], blocks: number[][]): number[][] {
  const grid = new Map<string, number>(), key = (x: number, y: number) => `${Math.floor(x / NEAR)},${Math.floor(y / NEAR)}`;
  for (const b of blocks) {
    let x = 0, y = 0;
    for (let i = 0; i + 1 < b.length; i += 2) { x += b[i]; y += b[i + 1]; }
    const k = key((x * 2) / b.length, (y * 2) / b.length);
    grid.set(k, (grid.get(k) ?? 0) + 1);
  }
  const around = (x: number, y: number) => { let n = 0; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) n += grid.get(key(x + i * NEAR, y + j * NEAR)) ?? 0; return n; };
  const out: number[][] = [];
  for (const [w, ...l] of roads) {
    // Tracks, drives and car parks never have one, and big roads and squares keep theirs.
    if (w < 5) { out.push([w + 0.01, ...l]); continue; }
    if (w === 5 || w > 11 || l.length < 4) { out.push([w, ...l]); continue; }
    let part = l.slice(0, 2), was: boolean | null = null;
    for (let i = 0; i + 3 < l.length; i += 2) {
      const bare = around((l[i] + l[i + 2]) / 2, (l[i + 1] + l[i + 3]) / 2) < FEW;
      if (was !== null && bare !== was) { out.push([was ? w + 0.01 : w, ...part]); part = l.slice(i, i + 2); }
      part.push(l[i + 2], l[i + 3]);
      was = bare;
    }
    out.push([was ? w + 0.01 : w, ...part]);
  }
  return out;
}
