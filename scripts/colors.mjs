// Corrects two colors that a town's own data can't know. An aerial photo has a tint, so every gray slate roof in it looks sandy, and sunlight makes roofs paler than they are. And only seaside resorts have long white terraces along the water: a harbor or an estuary has brick.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

// How many of the white walls by the water are brick in these places. Villages with bungalows along a beach have more white ones than a harbor.
const HARBORS = Object.fromEntries([...["beaulieu", "bosham", "emsworth", "fareham", "gosport", "hamble-le-rice", "havant", "hythe", "newhaven", "portsmouth", "shoreham-by-sea", "southampton", "totton"].map((n) => [n, 0.74]), ...["east-wittering", "hayling-island", "lee-on-the-solent", "lymington", "milford-on-sea", "pevensey", "selsey"].map((n) => [n, 0.55])]);
// The seafronts in them that do have long white terraces, as [south, west, north, east]: Southsea.
const TERRACES = { portsmouth: [50.77, -1.0985, 50.7895, -1.068] };
const WHITE = new Set(["#ebe5d6", "#e6ddc7", "#f0ede5", "#dfd9cc", "#e5d9c3"]), BRICK = ["#a1735c", "#936551", "#ab8068", "#8d6350", "#ad8a74"];
const rgb = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)), light = ([r, g, b]) => 0.299 * r + 0.587 * g + 0.114 * b;
const hex = (c) => `#${c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0")).join("")}`;
const middle = (list) => list.sort((a, b) => a - b)[list.length >> 1];
/** A number from 0 to 1 that is always the same for the same words. */
export const chance = (text) => { let h = 2166136261; for (const c of text) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822507); return ((h ^ (h >>> 13)) >>> 0) / 2 ** 32; };

/** Gives most of the white walls by a harbor the color of brick. Returns how many. */
export function harbor(scene, place, name) {
  if (!HARBORS[name]) return 0;
  const known = new Set((place.landmarks ?? []).map((l) => l.id));
  let walls = 0;
  const share = HARBORS[name], [lat, lon] = place.center, box = TERRACES[name];
  // Corners are in half meters from the center.
  const terrace = (p) => { if (!box) return false; const a = lat + p[11] / 222640, b = lon + p[10] / (222640 * Math.cos((lat * Math.PI) / 180)); return a > box[0] && b > box[1] && a < box[2] && b < box[3]; };
  const cell = (p, size) => `${Math.floor(p[10] / size)},${Math.floor(p[11] / size)}`, near = new Map();
  for (const p of scene.parts) if (!p[1]) { const k = cell(p, 400), n = near.get(k) ?? near.set(k, [0, 0]).get(k); n[0]++; if (WHITE.has(p[6])) n[1]++; }
  for (const p of scene.parts) {
    const [all, white] = near.get(cell(p, 400)) ?? [0, 0];
    if (!WHITE.has(p[6]) || white < all * 0.45 || known.has(p[9]) || terrace(p)) continue;
    const luck = chance(`${p[6]}${cell(p, 120)}`);
    if (luck < share) { p[6] = BRICK[Math.floor((luck / share) * BRICK.length)]; walls++; }
  }
  return walls;
}

/** Corrects the colors of this place's houses. Returns how many roofs and walls it changed. */
export function colors(folder) {
  const file = join(folder, "scene.json"), scene = JSON.parse(readFileSync(file, "utf8")), place = JSON.parse(readFileSync(join(folder, "place.json"), "utf8")), name = folder.split(/[\\/]/).filter(Boolean).pop();
  let roofs = 0, walls = 0;
  if ((place.sources ?? []).some((s) => /aerial photography|Air Survey/.test(s.name))) {
    // A part is [top, base, roof, rise, turn, look, wall, roof color, group, id, ...corners]. Walls and chimneys that stand on something have no photo of their own.
    const seen = scene.parts.filter((p) => !p[1] && p[7]?.length === 7).map((p) => ({ p, c: rgb(p[7]) }));
    // Slates and concrete are gray, so whatever color they share in the photo is its tint.
    const gray = seen.filter(({ c }) => c[1] > c[0] * 0.9 && c[2] > c[0] * 0.8);
    if (gray.length > 200) {
      const tint = [0, 1, 2].map((i) => middle(gray.map(({ c }) => c[i] / light(c)))), usual = [true, false].map((flat) => middle(seen.filter(({ p }) => !p[2] === flat).map(({ c }) => light(c))));
      // How red a roof is. Haze pales a photo, so the reddest roofs of a town are brought to the red of real clay tiles, and the others with them.
      const red = ({ c }) => { const plain = c.map((v, i) => v / tint[i]), own = light(plain); return (plain[0] - plain[2]) / own / 2; };
      const reddest = seen.filter(({ p }) => p[2]).map(red).sort((a, b) => a - b), more = Math.max(1.2, Math.min(3, 0.31 / Math.max(0.05, reddest[Math.floor(reddest.length * 0.88)] ?? 0.3)));
      for (const q of seen) {
        const { p, c } = q, flat = !p[2], w = red(q), to = Math.max(58, Math.min(205, (flat ? 150 : 108) + (light(c) - usual[flat ? 0 : 1]) * 0.7));
        const own = c.map((v, i) => v / tint[i]), l = light(own), hue = w > 0 ? Math.min(0.42, w * (flat ? 1 : more)) : Math.max(-0.05, w * 0.5);
        const cool = hue < 0.05 ? [0.985, 1, 1.035] : [1, 1, 1], tone = [1, 0, -1];
        p[7] = hex([1.15, -0.17, -0.85].map((v, i) => to * cool[i] * (1 + hue * v + Math.max(-0.05, Math.min(0.05, (own[i] / l - 1 - w * tone[i]) * 0.3)))));
        roofs++;
      }
    }
  }
  walls = harbor(scene, place, name);
  if (roofs || walls) writeFileSync(file, JSON.stringify(scene));
  return [roofs, walls];
}
