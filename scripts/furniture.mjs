// Reads what stands in the streets of our English towns from OpenStreetMap: post boxes, phone boxes, bus stops, zebra crossings and so on. The "Read street furniture" action runs it, and scripts/gardens.mjs puts the result in the streets.
import { createReadStream, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";

/** What to look for on the map, and what to call it. The first one that fits counts. */
const KINDS = {
  post: { amenity: ["post_box"] },
  phone: { amenity: ["telephone"], "disused:amenity": ["telephone"], booth: ["K6", "K2"] },
  shelter: { amenity: ["shelter"] },
  bus: { highway: ["bus_stop"] },
  zebra: { highway: ["crossing"] },
  lights: { highway: ["traffic_signals"] },
  bench: { amenity: ["bench"] },
  bin: { amenity: ["waste_basket"] },
  bikes: { amenity: ["bicycle_parking"] },
  bollard: { barrier: ["bollard"] },
  flag: { man_made: ["flagpole"] },
  cabinet: { man_made: ["street_cabinet"] },
  signpost: { information: ["guidepost"] },
  memorial: { historic: ["memorial", "wayside_cross", "monument"] },
};

/** What a mapped spot is, and a number that says a little more: a bus stop with a shelter, a crossing with lights, or the way a bench faces. Null when we don't draw it. */
export function furnitureOf(t) {
  const kind = Object.keys(KINDS).find((k) => Object.entries(KINDS[k]).some(([key, values]) => values.includes(t[key])));
  if (!kind) return null;
  if (kind === "phone") return /red|k[1-8]\b/i.test(`${t.colour} ${t.booth} ${t["telephone_kiosk"]} ${t.model}`) || t.disused || t.historic || !t.booth ? [kind] : null;
  if (kind === "shelter") return t.shelter_type === "public_transport" ? [kind] : null;
  if (kind === "bus") return t.shelter === "yes" ? [kind, 1] : [kind];
  if (kind === "zebra") {
    if (t.crossing === "traffic_signals" || t["crossing:signals"] === "yes") return [kind, 1];
    // Many crossings here are only a lowered curb, and people tag those as uncontrolled.
    return t.crossing_ref === "zebra" || t.crossing === "zebra" || t.crossing === "marked" || /zebra/.test(t["crossing:markings"] ?? "") ? [kind] : null;
  }
  if (kind === "bench") { const way = Number(t.direction); return t.direction !== undefined && Number.isFinite(way) ? [kind, ((Math.round(way) % 360) + 360) % 360] : [kind]; }
  if (kind === "bikes") return !t.bicycle_parking || t.bicycle_parking === "stands" ? [kind] : null;
  if (kind === "memorial") return t.historic === "wayside_cross" || t.memorial === "war_memorial" || t.memorial === "cross" || /war memorial/i.test(t.name ?? "") ? [kind] : null;
  return [kind];
}

async function main([what]) {
  if (what === "filter") { const keys = {}; for (const rule of Object.values(KINDS)) for (const [key, values] of Object.entries(rule)) (keys[key] ??= []).push(...values); console.log(Object.entries(keys).map(([key, values]) => `${["amenity", "historic"].includes(key) ? "nw" : "n"}/${key}=${values.join(",")}`).join(" ")); return; }
  const root = join(dirname(fileURLToPath(import.meta.url)), ".."), towns = readdirSync(join(root, "places/gb")).filter((t) => existsSync(join(root, "places/gb", t, "place.json"))).map((id) => {
    const { center, reach } = JSON.parse(readFileSync(join(root, "places/gb", id, "place.json"), "utf8"));
    return { id, center, high: (reach + 60) / 111_320, wide: (reach + 60) / 111_320 / Math.cos((center[0] * Math.PI) / 180), found: {} };
  });
  // Towns that are only planned have theirs read too, so it is there when they are.
  for (const { name, at } of JSON.parse(readFileSync(join(root, "scripts/towns.json"), "utf8"))) { const id = name.toLowerCase().replace(/[^a-z]+/g, "-"); if (!towns.some((t) => t.id === id)) towns.push({ id, center: at, high: 3560 / 111_320, wide: 3560 / 111_320 / Math.cos((at[0] * Math.PI) / 180), found: {} }); }
  for await (const line of createInterface({ input: createReadStream(what) })) {
    if (!line.trim()) continue;
    const { geometry, properties } = JSON.parse(line), is = furnitureOf(properties);
    if (!is) continue;
    // A shelter or a memorial can be drawn as an outline.
    const ring = geometry.type === "Point" ? [geometry.coordinates] : geometry.coordinates.flat(geometry.type === "MultiPolygon" ? 2 : geometry.type === "Polygon" ? 1 : 0).slice(1), lon = ring.reduce((sum, p) => sum + p[0], 0) / ring.length, lat = ring.reduce((sum, p) => sum + p[1], 0) / ring.length, [kind, more] = is, item = [Math.round(lat * 1e6) / 1e6, Math.round(lon * 1e6) / 1e6, ...(more === undefined ? [] : [more])];
    for (const t of towns) if (Math.abs(lat - t.center[0]) < t.high && Math.abs(lon - t.center[1]) < t.wide) (t.found[kind] ??= []).push(item);
  }
  mkdirSync(join(root, "furniture/gb"), { recursive: true });
  for (const { id, found } of towns) { writeFileSync(join(root, "furniture/gb", `${id}.json`), `{\n${Object.keys(KINDS).filter((k) => found[k]).map((k) => `"${k}": ${JSON.stringify(found[k])}`).join(",\n")}\n}\n`); console.log(id, Object.entries(found).map(([k, l]) => `${k} ${l.length}`).join(", ")); }
}
if (process.argv[1] === fileURLToPath(import.meta.url)) await main(process.argv.slice(2));
