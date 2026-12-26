// Writes SOURCES.md for a town that goes to OpenCities: what its heights, photos and landmarks come from, and on what terms.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const OGL = "[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)";
/** What to say about the photos, by the start of their name in place.json. */
const PHOTOS = [
  ["Hampshire County Council", `**Aerial photos and roof colors:** the aerial photography of 2013 by Hampshire County Council, 25 cm a pixel, from the [Hampshire Data Portal](http://hampshire.geodata.soton.ac.uk/), which shares it under the Open Government Licence. The council says the same of [the data it publishes](https://www.hants.gov.uk/aboutthecouncil/informationandstats/opendata/reuseofinformation), and OpenStreetMap's British mailing list [noted this set and its license in May 2014](https://lists.openstreetmap.org/pipermail/talk-gb/2014-May/016023.html). It was read from the copy at openstreetmap.org.uk (\`gb_hampshire_aerial_rgb\`). Contains Hampshire County Council information licensed under the ${OGL}. Cropped, joined and recolored.`],
  ["Surrey County Council", "**Aerial photos and roof colors:** the [Surrey Air Survey](https://wiki.openstreetmap.org/wiki/Surrey_Air_Survey), flown around 2007 and 2008 for Surrey County Council, under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/), as that page says. It was read from the copy at openstreetmap.org.uk (`gb_surrey_aerial`). Cropped, joined and recolored."],
  ["Copernicus Sentinel-2", "**Colors of the ground, WHERE:** contains modified Copernicus Sentinel data 2022 and 2023, under the [Copernicus Sentinel data terms](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice). Cropped, joined and recolored."],
];

export function sources(folder) {
  const place = JSON.parse(readFileSync(join(folder, "place.json"), "utf8")), has = (name) => place.sources.some((s) => s.name.startsWith(name));
  const models = place.sources.filter((s) => s.name === "maldoteth"), lines = [];
  lines.push(`**Heights:** the ground, roofs, chimneys and trees are measured from the [National LIDAR Programme](https://www.data.gov.uk/dataset/f0db0249-f17b-4036-9e65-309148c97ce4/national-lidar-programme). Where it has a hole, the older LIDAR Composite from the same [survey store](https://environment.data.gov.uk/survey) fills it. © Environment Agency copyright and/or database right. All rights reserved. Contains public sector information licensed under the ${OGL}.`);
  const flown = has("Hampshire") || has("Surrey");
  for (const [name, says] of PHOTOS) if (has(name)) lines.push(says.replace(", WHERE", flown ? " beyond those photos" : ""));
  const unknown = place.sources.filter((s) => s.name !== "maldoteth" && !/^(OpenStreetMap|Environment Agency)/.test(s.name) && !PHOTOS.some(([name]) => s.name.startsWith(name)));
  if (unknown.length) throw new Error(`${place.name} has a source that scripts/sources.mjs doesn't know: ${unknown.map((s) => s.name).join(", ")}`);
  if (models.length) lines.push(`**3D models:** ${models.map((s) => `[${s.used.replace(/^Shape of (The |the )?/, "")}](${s.url})`).join(", ")}. Made by [maldoteth](https://github.com/maldoteth) for [World Walk](https://github.com/maldoteth/world-walk), measured from the same laser scan, under the MIT License below.`);
  const text = `# Sources for ${place.name}\n\nThese parts of the map are under other terms than the rest of the city data. See [DATA-LICENSE.md](../../../DATA-LICENSE.md).\n\n${lines.map((l) => `- ${l}\n`).join("")}`;
  const notice = readFileSync(new URL("../LICENSE", import.meta.url), "utf8").trim();
  writeFileSync(join(folder, "SOURCES.md"), models.length ? `${text}\n## World Walk (github.com/maldoteth/world-walk)\n\n${notice}\n` : text);
}
