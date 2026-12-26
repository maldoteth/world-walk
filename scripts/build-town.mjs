// Builds the detailed map of one Hampshire, Surrey or Sussex town the OpenCities way, in our own places/ folder.
//   node scripts/build-town.mjs Winchester map.osm.pbf
// Needs OpenCities in .upstream, which "npm run cities" fetches.
import { execFileSync } from "node:child_process";
import { cpSync, existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = join(dirname(fileURLToPath(import.meta.url)), ".."), up = join(here, ".upstream"), json = (f) => JSON.parse(readFileSync(f, "utf8"));
const [name, extract] = process.argv.slice(2), town = json(join(here, "scripts/towns.json")).find((t) => t.name === name), plan = json(join(here, "scripts/plan.json"))[name];
if (!town || !plan || !extract) throw new Error("Name a town from scripts/plan.json and a map file: node scripts/build-town.mjs Winchester map.osm.pbf");

const id = `gb/${name.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`, own = join(here, "places", id), folder = join(up, "places", id);
// Work done by hand, such as landmarks and the opening view, is kept when a town is built again.
if (existsSync(own) && !existsSync(folder)) cpSync(own, folder, { recursive: true });
const run = (...args) => execFileSync("node", ["packages/opencities/bin/opencities.mjs", ...args], { cwd: up, stdio: "inherit" });
// A big town can share its name with a council, a port or a county, so ask until the answer is the town itself.
const { lookUp } = await import(join(up, "packages/opencities/src/builder/places.mjs"));
let ask = null;
const spelled = (s) => s.toLowerCase().replace(/[^a-z]+/g, " ");
for (const words of [plan.ask, `${name}, ${town.county}`, name, `${name}, England`, `City of ${name}`, `${name} City Centre`, `${name} city`].filter(Boolean)) {
  const hit = await lookUp(`${words}, United Kingdom`).catch((e) => ({ kind: e.message }));
  console.log(`"${words}": ${hit ? `${hit.kind}, ${hit.name}, ${hit.population ?? "no"} people, ${hit.osm}` : "nothing"}`);
  // An island isn't a town to the map, but people live on it all the same.
  if ((hit?.kind === "city" && hit.name.includes(name) && (hit.population || plan.small)) || (plan.small && hit && spelled(hit.name) === spelled(name))) { ask = `${words}, United Kingdom`; break; }
}
if (!ask) throw new Error(`${name} was not found as a town`);
// OpenCities takes towns of 5,000 people or more. We also map smaller ones here, and say so in the place itself.
const small = plan.small ? ["--approved", "World Walk's own list of small towns. OpenCities has not been asked yet"] : [];
run("new", ask, "--name", name, "--at", town.at.join(", "), "--reach", String(plan.reach), "--extract", resolve(extract), ...small);

const file = join(folder, "place.json"), place = json(file), facts = json(join(folder, "facts.json"));
if (!place.landmarks) {
  const plain = (s) => s.toLowerCase().replace(/[’']/g, "").replace(/\bst\.? /g, "st "), found = [], all = Object.entries(facts).filter(([, f]) => f.name);
  for (const wanted of plan.sights) {
    // The closest name wins, and one that is well known enough for Wikidata goes ahead of a shop of the same name.
    const [hit] = all.filter(([, f]) => plain(f.name).includes(plain(wanted))).sort(([, a], [, b]) => Boolean(b.wikidata) - Boolean(a.wikidata) || a.name.length - b.name.length);
    if (!hit) console.log(`! No "${wanted}" on the map`);
    else if (!found.some((l) => l.id === hit[0])) found.push({ id: hit[0], name: hit[1].name });
  }
  console.log(`Landmarks: ${found.map((l) => `${l.name} (${l.id})`).join(", ")}`);
  if (found.length < 5) console.log(`! ${found.length} of 5. Known buildings here: ${all.filter(([, f]) => f.wikidata).map(([k, f]) => `${f.name} (${k})`).join(", ")}`);
  place.landmarks = found.slice(0, 5);
}
place.maintainers = ["maldoteth"];
// Brick, stone and slate, as in London.
if (place.style === "city") place.style = "london";
writeFileSync(file, `${JSON.stringify(place, null, 2)}\n`);
run("languages", `places/${id}`);
cpSync(folder, own, { recursive: true });
console.log(`${id}: ${readdirSync(own).join(", ")}`);
try { run("check", `places/${id}`); } catch { console.log("! The check found something to fix"); }
