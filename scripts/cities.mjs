// Fetches the newest OpenCities, adds the places in our own places/ folder that it doesn't have yet, and prepares every map.
// So each build has every city anyone added to OpenCities, without anything to merge by hand.
import { execFileSync } from "node:child_process";
import { cpSync, existsSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { HOOKS, hook } from "./hooks.mjs";
import { colors } from "./colors.mjs";
import { fronts } from "./fronts.mjs";
import { lawns } from "./gardens.mjs";
import { greens } from "./greens.mjs";
import { homes } from "./homes.mjs";
import { toOurs } from "./looks.mjs";
import { sheds } from "./sheds.mjs";
import { terraces } from "./terraces.mjs";
import { unseen } from "./unseen.mjs";
import { verge } from "./verge.mjs";

const here = join(dirname(fileURLToPath(import.meta.url)), ".."), up = join(here, ".upstream"), FROM = "https://github.com/william-wei-zhu/opencities.git";
const run = (cwd, name, ...args) => execFileSync(name, args, { cwd, stdio: "inherit" }), json = (f) => JSON.parse(readFileSync(f, "utf8"));
if (!existsSync(join(up, ".git"))) { rmSync(up, { recursive: true, force: true }); run(here, "git", "clone", "--depth", "1", FROM, ".upstream"); }
// OPENCITIES picks one version of it, for when the newest one doesn't fit yet.
run(up, "git", "fetch", "--depth", "1", "origin", process.env.OPENCITIES || "main");
run(up, "git", "reset", "--hard", "FETCH_HEAD");
run(up, "git", "clean", "-fdq", "places");
// The "Build towns" action only makes maps, so it sets MAPS and goes on when a hook doesn't fit.
if (!process.env.MAPS) for (const file of Object.keys(HOOKS)) hook(file, readFileSync(join(up, "packages/opencities/src", file), "utf8"));

const own = join(here, "places"), dirs = (p) => (existsSync(p) ? readdirSync(p, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name) : []), added = [];
for (const country of dirs(own)) for (const name of dirs(join(own, country))) {
  const to = join(up, "places", country, name), theirs = existsSync(to);
  // Once a place is part of OpenCities, their copy is the one people improve. It came with these fixes, so it only gets back its houses and shops, and what our own streets add.
  const mine = theirs ? join(up, ".before", name) : to;
  cpSync(join(own, country, name), mine, { recursive: true });
  for (const fix of [verge, colors, homes, sheds, terraces, unseen]) fix(mine);
  if (theirs) { toOurs(to, mine); rmSync(mine, { recursive: true, force: true }); }
  fronts(to, await lawns(to, JSON.parse(readFileSync(join(to, "place.json"), "utf8"))));
  await greens(to);
  if (!theirs) added.push(`${country}/${name}`);
}
run(up, "npm", "ci", "--no-audit", "--no-fund", "--loglevel=error");
run(up, process.execPath, "site/scripts/prepare.mjs");
const places = join(up, "site/public/places");
writeFileSync(join(places, "looks.json"), JSON.stringify(json(join(places, "index.json")).map(({ id }) => { const { name, center, reach, style, kind } = json(join(places, id, "place.json")); return { id, name, center, reach, style, kind }; })));
console.log(`OpenCities at ${execFileSync("git", ["rev-parse", "--short", "HEAD"], { cwd: up, encoding: "utf8" }).trim()}${added.length ? `, with our own ${added.join(", ")}` : ""}`);
