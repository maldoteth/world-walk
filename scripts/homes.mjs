// Leaves out the names and addresses of private homes, which volunteers put on OpenStreetMap. The houses stay on the map.
// A home keeps its name when it is on the national heritage list or is a landmark. Shops, pubs and other places people visit keep everything.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const HOMES = new Set(["house", "detached", "semidetached_house", "terrace", "bungalow", "farm", "cabin", "home", "static_caravan", "houseboat"]);
// Without a name, these are somebody's home too, and so is a building that nobody described.
const FLATS = new Set([undefined, "apartments", "residential", "yes"]);
// One building on each line, as OpenCities writes them.
const lines = (all) => `{\n${Object.entries(all).map(([id, v]) => `${JSON.stringify(id)}:${JSON.stringify(v)}`).join(",\n")}\n}`;

export function homes(folder) {
  const at = (name) => join(folder, name), read = (name) => (existsSync(at(name)) ? JSON.parse(readFileSync(at(name), "utf8")) : {});
  const facts = read("facts.json"), about = read("about.json"), place = read("place.json");
  const named = facts, said = about.buildings ?? {}, known = new Set((place.landmarks ?? []).flatMap((l) => [l.id, ...(l.also ?? [])]));
  const visited = (id) => known.has(id) || named[id]?.website || said[id]?.website || said[id]?.hours;
  let names = 0, addresses = 0;
  for (const [id, fact] of Object.entries(named)) {
    if (!fact.name || !HOMES.has(fact.use) || visited(id) || fact.wikidata || said[id]?.record) continue;
    delete fact.name; names++;
    if (Object.keys(fact).every((k) => k === "use")) delete named[id];
  }
  for (const [id, more] of Object.entries(said)) {
    const { name, use } = named[id] ?? {};
    if (!more.address || visited(id) || !(HOMES.has(use) || (!name && FLATS.has(use)))) continue;
    delete more.address; addresses++;
    if (!Object.keys(more).length) delete said[id];
  }
  if (names) writeFileSync(at("facts.json"), `${lines(named)}\n`);
  if (addresses) {
    const { buildings, ...head } = about;
    writeFileSync(at("about.json"), `${JSON.stringify(head).slice(0, -1)},\n"buildings":${lines(buildings)}}\n`);
  }
  return { names, addresses };
}
