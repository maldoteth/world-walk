// A wall's number says how it looks. Ours has two that OpenCities doesn't: 5 for a house and 6 for a shop. There, 5 is a plain wall that glows after dark.
//   toTheirs(place)        before a town goes there: houses and shops get ordinary windows, their number 4
//   toOurs(place, before)  when it comes back in a build: the walls that were houses and shops in `before`, our own copy, are again
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const WINDOWS = 4, HOUSE = 5, SHOP = 6;
const read = (place) => JSON.parse(readFileSync(join(place, "scene.json"), "utf8")), write = (place, scene) => writeFileSync(join(place, "scene.json"), JSON.stringify(scene));
const ours = (p) => p[5] === HOUSE || p[5] === SHOP, spot = (p) => `${p[1]} ${p.slice(10)}`;

export function toTheirs(place) {
  const scene = read(place), walls = (scene.parts ?? []).filter(ours);
  for (const p of walls) p[5] = WINDOWS;
  if (walls.length) write(place, scene);
  return walls.length;
}

export function toOurs(place, before) {
  const scene = read(place), known = new Map((read(before).parts ?? []).filter(ours).map((p) => [spot(p), p[5]]));
  let back = 0;
  for (const p of scene.parts ?? []) if (p[5] === WINDOWS && known.has(spot(p))) { p[5] = known.get(spot(p)); back++; }
  if (back) write(place, scene);
  return back;
}
