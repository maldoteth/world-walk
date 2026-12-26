// The middle of a large city can have 200,000 houses in one square, far more than a laptop can draw.
import type { Element, LatLon } from "./tiles.ts";

/** The most buildings of a square, and how many of those are kept for the streets around someone. */
const MOST = 28_000, NEAR = 15_000;
/** Meters around someone in which every house stays, and the side of the blocks that the rest is counted in. */
const REACH = 900, BLOCK = 160;

/** Keeps every house around `eye`, and of each block farther away its largest ones, so no district is left empty. Says whether it left any out. */
export function thin(buildings: Element[], eye: [lat: number, lon: number]): { kept: Element[]; thinned: boolean } {
  if (buildings.length <= MOST) return { kept: buildings, thinned: false };
  const m = 111_320, kx = m * Math.cos((eye[0] * Math.PI) / 180);
  const all = buildings.map((e) => {
    const line: LatLon[] = e.geometry ?? e.members?.find((q) => q.role === "outer")?.geometry ?? [], [o] = line;
    let twice = 0;
    for (let i = 1; i + 1 < line.length; i++) twice += (line[i].lon - o.lon) * (line[i + 1].lat - o.lat) - (line[i + 1].lon - o.lon) * (line[i].lat - o.lat);
    const x = o ? (o.lon - eye[1]) * kx : 1e9, y = o ? (o.lat - eye[0]) * m : 1e9;
    return { e, x, y, away: Math.hypot(x, y), worth: Math.abs(twice / 2) * kx * m * Math.max(1, Number(e.tags.height ?? 8) / 8) * (e.tags.building === "yes" ? 1 : 20) };
  }).sort((a, b) => a.away - b.away);
  let near = 0;
  while (near < NEAR && all[near].away < REACH) near++;
  const rest = all.slice(near), share = (MOST - near) / rest.length, blocks = new Map<string, typeof rest>();
  for (const b of rest) { const k = `${Math.floor(b.x / BLOCK)},${Math.floor(b.y / BLOCK)}`, l = blocks.get(k); if (l) l.push(b); else blocks.set(k, [b]); }
  const kept = all.slice(0, near).map((b) => b.e);
  for (const l of blocks.values()) for (const b of l.sort((p, q) => q.worth - p.worth).slice(0, Math.ceil(l.length * share))) kept.push(b.e);
  return { kept, thinned: true };
}
