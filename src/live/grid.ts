// The whole world as squares of the standard web map grid. Each one opens as a place of its own, the same way a hand-made city does.
import type { Region } from "opencities/engine";

/** The size of a square: 1/4096 of the way around the world, about 6 km across in England. Its map comes in pieces two zooms closer. */
export const ZOOM = 12, DETAIL = 14;
export const N = 2 ** ZOOM, METERS = 111_320;
/** How far a square reaches past its own edge, so two next to each other share a strip to cross in. */
const OVER = 30;

export const lonOf = (x: number, n = N) => (x / n) * 360 - 180;
export const latOf = (y: number, n = N) => (Math.atan(Math.sinh(Math.PI * (1 - (2 * y) / n))) * 180) / Math.PI;
export const xOf = (lon: number, n = N) => ((lon + 180) / 360) * n;
export const yOf = (lat: number, n = N) => ((1 - Math.asinh(Math.tan((lat * Math.PI) / 180)) / Math.PI) / 2) * n;
/** The web map grid ends near the poles. */
export const FARTHEST = 84;

/** Countries that drive on the left, as rough boxes: south, west, north, east. Good enough to pick a side of the road. */
const LEFT: [code: string, ...box: [number, number, number, number]][] = [
  ["gb", 49.8, -8.7, 61, 1.9], ["ie", 51.3, -10.7, 55.45, -5.9], ["jp", 24, 123, 45.7, 146], ["au", -44, 112.5, -10, 154], ["nz", -48, 166, -34, 179.9], ["in", 6.5, 68, 27, 89], ["in", 27, 68, 35.5, 88.2], ["bd", 20.5, 88, 26.7, 92.7], ["pk", 23.6, 61, 37, 75.4], ["lk", 5.8, 79.5, 9.9, 82],
  ["th", 5.6, 97.3, 20.5, 102.2], ["my", 0.8, 99.6, 7.4, 104.6], ["id", -11, 95, 5.6, 141], ["my", 0.8, 109.5, 7.4, 119.3], ["pg", -11.7, 141, -1, 156], ["hk", 22.13, 113.82, 22.56, 114.45], ["za", -35, 16.4, -22, 33], ["na", -29, 11.7, -17, 25], ["bw", -27, 20, -17.8, 29.4], ["zw", -22.5, 25.2, -15.6, 33.1], ["mz", -26.9, 30.2, -10.4, 41],
  ["zm", -18.1, 22, -8.2, 33.7], ["mw", -17.2, 32.7, -9.3, 36], ["tz", -11.8, 29.3, -1, 40.5], ["ke", -4.8, 33.9, 5, 41.9], ["ug", -1.5, 29.6, 4.2, 35], ["jm", 17.6, -78.5, 18.6, -76.1], ["bb", 13, -59.7, 13.4, -59.4], ["tt", 10, -62, 11.4, -60.5], ["cy", 34.5, 32.2, 35.75, 34.7], ["mt", 35.75, 14.1, 36.1, 14.6], ["fj", -19.3, 176.8, -16, 180], ["mu", -20.6, 57.2, -19.9, 57.9], ["bs", 20.9, -79.3, 27.3, -72.7], ["gy", 1.2, -61.4, 8.6, -56.5],
];
/** Pieces of the boxes above that belong to a neighbor who drives on the right. */
const RIGHT: [number, number, number, number][] = [[49.8, 1.35, 50.95, 1.9], [41.5, 130, 45.7, 135], [34.3, 123, 45.7, 129], [21, 119, 24.5, 123]];
const within = ([lat, lon]: [number, number], [s, w, n, e]: [number, number, number, number]) => lat >= s && lat <= n && lon >= w && lon <= e;
const codeAt = (at: [number, number]) => (RIGHT.some((b) => within(at, b)) ? "xx" : LEFT.find(([, ...b]) => within(at, b))?.[0] ?? "xx");

export type Cell = { x: number; y: number };
export const cellAt = ([lat, lon]: [number, number]): Cell => ({ x: Math.min(N - 1, Math.max(0, Math.floor(xOf(lon)))), y: Math.min(N - 1, Math.max(0, Math.floor(yOf(lat)))) });
export const centerOf = ({ x, y }: Cell): [number, number] => [(latOf(y) + latOf(y + 1)) / 2, lonOf(x + 0.5)];
export const idOf = (cell: Cell) => `live/${codeAt(centerOf(cell))}/${cell.x}_${cell.y}`;
export const cellOf = (id: string): Cell | null => { const m = /^live\/\w+\/(\d+)_(\d+)$/.exec(id); return m && { x: Number(m[1]), y: Number(m[2]) }; };
export const isLive = (id: string) => id.startsWith("live/");

export function regionOf(cell: Cell): Region {
  const center = centerOf(cell), tall = ((latOf(cell.y) - latOf(cell.y + 1)) / 2) * METERS;
  // A square of the grid is a little wider at the end nearest the equator.
  const wide = (180 / N) * METERS * Math.cos((center[0] * Math.PI) / 180);
  return { id: idOf(cell), name: "", center, reach: Math.ceil(Math.max(tall, wide) + OVER) };
}
/** Every square within so many steps of a spot. */
export function regionsAround(at: [number, number], steps: number): Region[] {
  const { x, y } = cellAt(at), out: Region[] = [];
  for (let j = -steps; j <= steps; j++) for (let i = -steps; i <= steps; i++) {
    const cell = { x: (x + i + N) % N, y: y + j };
    if (cell.y >= 0 && cell.y < N && Math.abs(latOf(cell.y)) < FARTHEST) out.push(regionOf(cell));
  }
  return out;
}

type Area = { center: [number, number]; reach: number };
const gap = (a: Area, b: Area) => {
  const turn = ((((a.center[1] - b.center[1] + 180) % 360) + 360) % 360) - 180;
  return [Math.abs(a.center[0] - b.center[0]) * METERS, Math.abs(turn) * METERS * Math.cos((a.center[0] * Math.PI) / 180)];
};
export const touch = (a: Area, b: Area) => Math.max(...gap(a, b)) < a.reach + b.reach;
/** Whether a map holds all of another one. */
export const holds = (a: Area, b: Area) => Math.max(...gap(a, b)) + b.reach < a.reach - 60;
export const metersBetween = (a: [number, number], b: [number, number]) => Math.hypot((a[0] - b[0]) * METERS, (a[1] - b[1]) * METERS * Math.cos((((a[0] + b[0]) / 2) * Math.PI) / 180));
