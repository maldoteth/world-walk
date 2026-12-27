// Buildings whose architects' rights may still run go to OpenCities as a few plain blocks, at the heights measured in the laser scan.
// The UK's exception for buildings (section 62 of the Copyright, Designs and Patents Act 1988) names drawings, photos and film, but not 3D models.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url)), SCAN = "https://www.data.gov.uk/dataset/f0db0249-f17b-4036-9e65-309148c97ce4/national-lidar-programme", CHECKED = "2026-12-27";
/** A box from its west, south, east and north side, in meters along the building, with its top. */
const box = (u0, v0, u1, v1, top, more = {}) => ({ ring: [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], top, ...more });
const both = (u0, v0, u1, v1, top, more) => [box(u0, v0, u1, v1, top, more), box(u0, -v1, u1, -v0, top, more)];
const round = (u, v, r, top, more = {}, n = 16) => ({ ring: Array.from({ length: n }, (_, k) => [u + r * Math.cos((2 * Math.PI * k) / n), v + r * Math.sin((2 * Math.PI * k) / n)]), top, ...more });
const gable = (roofHeight, ridge) => ({ roof: "gable", roofHeight, ...(ridge && { ridge }) }), glass = { windows: "glass", wall: "#4a6470" };

/** The two legs of the Spinnaker Tower lean together until they are one shaft. */
function spinnaker() {
  const parts = [], lean = Math.atan2(-3.3, 11.2);
  for (let k = 0; k < 7; k++) {
    const t = (k + 0.5) / 7, off = 6.4 * (1 - t ** 1.5) + 1.3 * t;
    for (const s of [1, -1]) parts.push(round(Math.cos(lean) * s * off, Math.sin(lean) * s * off, 2.9 - 0.6 * t, 10 * (k + 1), k ? { base: 10 * k } : {}, 10));
  }
  for (const [base, top, r] of [[70, 95, 3.1], [95, 118, 2.6], [118, 140, 1.9], [140, 156, 1.2], [156, 170, 0.6]]) parts.push(round(0, 0, r, top, { base }, 10));
  for (const [base, top, r] of [[98, 104, 15.5], [104, 109, 12], [109, 114, 8.5]]) parts.push({ ring: [[0, 0], [-0.785 * r, -0.62 * r], [-0.32 * r, -0.92 * r], [0.21 * r, -0.978 * r]], base, top, ...glass });
  return parts;
}

/** `models` are the files to leave out. `notes` say what is estimated. Every `spot` and `turn` is the same as in tools/england/landmarks.py. */
const PLAIN = {
  "gb/brighton": [{ id: "r9045189", name: "Brighton i360", model: "brighton-i360", spot: [50.821349, -0.150915], turn: 0, wall: "#c3c9cc", height: [162, "https://en.wikipedia.org/wiki/Brighton_i360"],
    parts: [round(0, 0, 1.95, 162), round(0, 0, 9, 50, { base: 43, ...glass }, 20)], notes: "A plain tube and a plain round pod, drawn part of the way up. The width of both comes from the same page as the height." }],
  "gb/portsmouth": [{ id: "r11106560", name: "Spinnaker Tower", model: "spinnaker-tower", spot: [50.795562, -1.108447], turn: 0, wall: "#efede6", height: [170, "https://hgp-architects.co.uk/projects/spinnaker-tower/"],
    parts: spinnaker(), notes: "Only the two legs, the shaft and a plain block for the viewing decks. The steel bows are left out. Where the legs stand follows OpenStreetMap, and the widths are estimated." }],
  "gb/guildford": [{ id: "w25219142", name: "Guildford Cathedral", model: "guildford-cathedral", spot: [51.241086, -0.589952], turn: -2.85, wall: "#9f6852", roofColor: "#8fa79c", height: [49, "https://en.wikipedia.org/wiki/Guildford_Cathedral"],
    parts: [box(-60.5, -7.5, -6.5, 7.5, 23.6, gable(2.2)), ...both(-45, 7.5, -5, 13, 16.5), box(-55, -23, -47, 23, 5.5), box(-5.5, -14, 7.5, 14, 23.2, gable(1.8)), box(-6.3, -6.5, 6.5, 6.5, 48.5), box(6.5, -7.5, 35, 7.5, 23.6, gable(2.2)), ...both(6.5, 7.5, 35, 14, 6.5), box(35, -5, 55, 5.5, 13.5), ...both(35, 5.5, 48, 13, 7)] }],
  "gb/worthing": [{ id: "w92033484", name: "Pavilion Theatre", model: "pavilion-theatre", spot: [50.809242, -0.369612], turn: 12, wall: "#efe6d4", roofColor: "#8d9190",
    parts: [box(-12.5, -8.8, 12.5, 8.8, 13, gable(4)), box(-16.5, -7, -12.5, 6.5, 10), box(12.5, -7, 16.5, 6.5, 10), box(-4.2, 8.8, 4.2, 20, 8.5), box(-8.5, 8.8, -4.2, 17, 5.8), box(4.2, 8.8, 8.5, 17, 5.8), box(-10.8, -18.8, 10.8, -8.8, 11, gable(5.6)), box(-7.5, -26.5, 7.5, -18.8, 4.6), box(-23, -7, -16.5, 6.5, 5.4), box(16.5, -7, 20, 9, 5.6), box(-40, -6.2, -23, 5, 5.8), box(-42.5, 5, -35.5, 18, 4.8), box(-35.5, 5, -14, 13, 3.2)] }],
  "gb/southampton": [{ id: "r3369797", name: "Southampton Civic Centre", model: "southampton-civic-centre", spot: [50.908007, -1.406706], turn: -1.25, wall: "#dcd6c6", roofColor: "#969a97",
    parts: [box(-58, -26, -46, 27, 9.9), box(-70, -27, -58, 35, 6.5), box(-61, 27, -46, 44, 6.5), box(-61, -44, -46, -26, 6.5), box(-55, -4, -44.6, 6, 16.9), box(-54.2, -3.2, -45.4, 5.2, 54, { roof: "pointed", roofHeight: 2.2 }), box(-46, -7, -34, 14, 9),
      box(-14.5, -11, 43, 13, 24, gable(3)), box(-23, -11, -14.5, 13, 13.1), box(43, -11, 51, 13, 15.6), box(-16.5, 13, -11, 21, 12.5), box(41, 13, 45, 21, 12.5), box(-16.5, -18, -11, -11, 12.5), box(41, -18, 45, -11, 12.5), box(3, 13, 25, 19, 10.4), box(3, -17, 25, -11, 10.4),
      box(7.5, 19, 22.5, 63, 17, gable(2)), box(7.5, -62, 22.5, -17, 17, gable(2)), box(-40, 28, 7.5, 63, 10), box(22.5, 28, 68, 63, 10), box(-40, 63, -10, 70, 10), box(38, 63, 68, 70, 10), box(-40, -62, 7.5, -28, 10), box(22.5, -62, 68, -28, 10), box(-40, -68, -10, -62, 10), box(38, -68, 68, -62, 10)] }],
  "gb/farnham": [{ id: "w151777040", name: "St Thomas on the Bourne", model: "st-thomas-on-the-bourne", wall: "#a5916a", roofColor: "#7f5240", spot: [51.202985, -0.791985], turn: 24,
    parts: [box(-10.5, -5.4, 19.5, 3.8, 14.4, gable(6.6)), box(-10.5, 3.8, 19.5, 8, 8.6, { roof: "slope", roofHeight: 2.9, slopeToward: 336 }), box(-10.5, -9, 0, -5.4, 7.6, { roof: "slope", roofHeight: 2, slopeToward: 156 }), box(0, -11, 15, -5.4, 11), box(8, -14.5, 19.5, -11, 3.6), box(8.5, -21.8, 19.8, -14.5, 9.9, gable(3)), box(-23.5, -21.6, -10.5, 7.5, 4)] }],
  "gb/basingstoke": [{ id: "w182543708", name: "The Anvil", model: "the-anvil", spot: [51.2668, -1.08971], turn: 0, wall: "#c9bd9f", roofColor: "#a3a9ac",
    parts: [box(-8, 2, 22, 31, 21, { roof: "slope", roofHeight: 5, slopeToward: 90 }), box(-21, 1.5, -8, 22, 25), box(-35, 3, -21, 10.5, 25, { base: 12 }), box(-36, 14, -21, 34, 11.2), box(-21, 22, -8, 34, 11.2), box(22, 3, 51, 34, 11.2), box(22, 34, 36, 38.5, 9.1)] }],
  "gb/hastings": [{ id: "w183832482", name: "Marine Court", model: "marine-court", spot: [50.851063, 0.556879], turn: 3.54, wall: "#e8e5db", roofColor: "#a09d96",
    parts: [box(-58, -6, -23, 9.5, 33), box(-23, -6, -13, 9.5, 36), box(-13, -6, 27, 9.5, 42), box(27, -6, 32, 9.5, 40), box(32, -6, 37, 9.5, 35.5), box(37, -6, 42, 9.5, 33), box(42, -6, 47.5, 9.5, 30), box(47.5, -6, 61, 9.5, 16), box(-58, -9, 61, -6, 4.1)] }],
  "gb/eastbourne": [{ id: "w530970540", name: "Eastbourne Bandstand", model: "eastbourne-bandstand", spot: [50.764422, 0.289561], turn: 54, wall: "#b39a86", roofColor: "#7fa3a3",
    parts: [round(0, -1.5, 6, 8.9, { roof: "dome", roofHeight: 3 }), box(-26, 21, 26, 27, 7.2), box(-30, 13, 29, 21, 3.7), box(-30, -5, -23, 13, 3.3), box(22.5, -5, 29, 13, 3.3), { ring: [[-30, -5], [-20, -10.5], [-10, -13.5], [0, -14.2], [10, -13.5], [20, -10.5], [29, -5], [20, -4.5], [6, -7.2], [-6, -7.2], [-20, -4.5]], top: 3.3 }] }],
  "gb/epsom": [{ id: "w24511058", name: "Epsom Downs Racecourse", model: "epsom-downs-grandstands", spot: [51.313327, -0.255616], turn: -4.3, wall: "#e2e2de", roofColor: "#a9adb0",
    parts: [box(-20, -18, 28, 16, 23), box(-14, -13, 25, 11, 26.3, { base: 23 }), box(40, -18, 130, 16, 21.2), box(70, -23.5, 100, -18, 21.8), box(-20, -23.5, 28, -18, 2.6), box(40, -23.5, 70, -18, 3.5), box(100, -23.5, 124, -18, 3.5)] }],
};
/** Old structures with a few newer parts: their models are made again with those parts plain. */
const AGAIN = { "gb/brighton": ["brighton_palace_pier"], "gb/hastings": ["hastings_pier"], "gb/horsham": ["horsham_st_mary"] };

const slug = (name) => name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^the-/, "");

export function simple(folder, id) {
  const read = (name) => JSON.parse(readFileSync(join(folder, name), "utf8")), write = (name, all, ...more) => writeFileSync(join(folder, name), `${JSON.stringify(all, ...more)}\n`);
  for (const one of PLAIN[id] ?? []) {
    const place = read("place.json"), scene = read("scene.json"), [lat, lon] = one.spot, c = Math.cos((one.turn * Math.PI) / 180), s = Math.sin((one.turn * Math.PI) / 180), kx = 111320 * Math.cos((lat * Math.PI) / 180);
    const at = ([u, v]) => [+(lat + (u * s + v * c) / 111320).toFixed(6), +(lon + (u * c - v * s) / kx).toFixed(6)];
    for (const name of [`models/${one.model}.json`, `near/${one.model}.bin`, `near/${one.model}-small.bin`]) rmSync(join(folder, name), { force: true });
    place.sources = place.sources.filter((x) => !(x.name === "maldoteth" && slug(x.used.replace(/^Shape of /i, "")) === slug(one.model)));
    write("place.json", place, null, 2);
    // The map keeps a plain block for it, and the sections below are drawn in its place.
    const half = ([a, o]) => [Math.round((o - place.center[1]) * 111320 * Math.cos((place.center[0] * Math.PI) / 180) * 2), Math.round((a - place.center[0]) * 111320 * 2)];
    scene.models = scene.models.filter((m) => m.name !== one.model);
    for (const p of one.parts) scene.parts.push([Math.round(p.top * 2), Math.round((p.base ?? 0) * 2), 0, 0, 0, 3, one.wall, one.roofColor ?? one.wall, 700, one.id, ...p.ring.flatMap((q) => half(at(q)))]);
    writeFileSync(join(folder, "scene.json"), JSON.stringify(scene));
    const file = `buildings/${one.id}.json`, old = existsSync(join(folder, file)) ? read(file) : {};
    mkdirSync(join(folder, "buildings"), { recursive: true });
    write(file, {
      id: one.id, name: one.name, by: "maldoteth", facts: { ...old.facts, ...(one.height && { height: { value: one.height[0], source: one.height[1], checked: CHECKED } }) }, shapeSources: [SCAN],
      notes: one.notes ?? "Plain blocks at the heights measured in the national laser scan, without windows or decoration. The colors are estimated from openly licensed photos.",
      sections: one.parts.map(({ ring, ...p }) => ({ outline: ring.map(at), ...p, wall: p.wall ?? one.wall, roofColor: p.roofColor ?? one.roofColor ?? p.wall ?? one.wall, windows: p.windows ?? "none" })),
    }, null, 2);
  }
  for (const script of AGAIN[id] ?? []) {
    const done = spawnSync("python3", [join(here, "../tools/england/landmarks.py"), id.slice(3), script], { env: { ...process.env, SIMPLE: "1", FOLDER: folder }, encoding: "utf8" });
    if (done.status) throw new Error(done.stderr);
  }
}
