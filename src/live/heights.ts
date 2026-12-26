// The shape of the ground, from the open terrain tiles that cover the whole world.
import { METERS, xOf, yOf } from "./grid.ts";

const Z = 12, SIDE = 256;
const url = (x: number, y: number) => `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${Z}/${x}/${y}.png`;

async function read(x: number, y: number) {
  const r = await fetch(url(x, y));
  if (!r.ok) return null;
  // The colors are numbers here, so the browser must not adjust them.
  const picture = await createImageBitmap(await r.blob(), { colorSpaceConversion: "none", premultiplyAlpha: "none" });
  const page = new OffscreenCanvas(SIDE, SIDE).getContext("2d", { willReadFrequently: true })!;
  page.drawImage(picture, 0, 0);
  const { data } = page.getImageData(0, 0, SIDE, SIDE), up = new Float32Array(SIDE * SIDE);
  for (let i = 0; i < up.length; i++) up[i] = data[i * 4] * 256 + data[i * 4 + 1] + data[i * 4 + 2] / 256 - 32768;
  return up;
}

/** Heights in meters on a square grid around a spot, row by row from the northwest. */
export async function heightsFor([lat0, lon0]: [number, number], half: number, across: number, tries = 2): Promise<Float32Array> {
  const n = 2 ** Z, kx = METERS * Math.cos((lat0 * Math.PI) / 180), cell = (2 * half) / (across - 1);
  const px = Float64Array.from({ length: across }, (_, i) => xOf(lon0 + (i * cell - half) / kx, n) * SIDE - 0.5), py = Float64Array.from({ length: across }, (_, j) => yOf(lat0 - (j * cell - half) / METERS, n) * SIDE - 0.5);
  const tiles = new Map<string, Float32Array | null>(), x0 = Math.floor(px[0] / SIDE), x1 = Math.floor((px[across - 1] + 1) / SIDE), y0 = Math.floor(py[0] / SIDE), y1 = Math.floor((py[across - 1] + 1) / SIDE), jobs: Promise<void>[] = [];
  const get = async (x: number, y: number) => { for (let k = 0; ; k++) try { return await read(((x % n) + n) % n, y); } catch (e) { if (k >= tries) throw e; await new Promise((r) => setTimeout(r, 600 * (k + 1))); } };
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) jobs.push(get(x, y).then((t) => { tiles.set(`${x}/${y}`, t); }));
  await Promise.all(jobs);
  const at = (x: number, y: number) => tiles.get(`${Math.floor(x / SIDE)}/${Math.floor(y / SIDE)}`)?.[(y - Math.floor(y / SIDE) * SIDE) * SIDE + (x - Math.floor(x / SIDE) * SIDE)] ?? 0;
  const up = new Float32Array(across * across);
  for (let j = 0; j < across; j++) for (let i = 0; i < across; i++) {
    const x = Math.floor(px[i]), y = Math.floor(py[j]), u = px[i] - x, v = py[j] - y;
    up[j * across + i] = (at(x, y) * (1 - u) + at(x + 1, y) * u) * (1 - v) + (at(x, y + 1) * (1 - u) + at(x + 1, y + 1) * u) * v;
  }
  return up;
}
