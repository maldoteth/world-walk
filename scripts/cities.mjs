// Fetches the newest OpenCities, adds the places in our own places/ folder that it doesn't have yet, and prepares every map.
// So each build has every city anyone added to OpenCities, without anything to merge by hand.
import { execFileSync } from "node:child_process";
import { once } from "node:events";
import { existsSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { availableParallelism } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { Worker } from "node:worker_threads";
import { HOOKS, hook } from "./hooks.mjs";

const here = join(dirname(fileURLToPath(import.meta.url)), ".."), up = join(here, ".upstream"), FROM = "https://github.com/william-wei-zhu/opencities.git";
const run = (cwd, name, ...args) => execFileSync(name, args, { cwd, stdio: "inherit" }), json = (f) => JSON.parse(readFileSync(f, "utf8"));
if (!existsSync(join(up, ".git"))) { rmSync(up, { recursive: true, force: true }); run(here, "git", "clone", "--depth", "1", FROM, ".upstream"); }
// OPENCITIES picks one version of it, for when the newest one doesn't fit yet.
run(up, "git", "fetch", "--depth", "1", "origin", process.env.OPENCITIES || "main");
run(up, "git", "reset", "--hard", "FETCH_HEAD");
run(up, "git", "clean", "-fdq", "places");
// The "Build towns" action only makes maps, so it sets MAPS and goes on when a hook doesn't fit.
if (!process.env.MAPS) for (const file of Object.keys(HOOKS)) hook(file, readFileSync(join(up, "packages/opencities/src", file), "utf8"));

const own = join(here, "places"), dirs = (p) => (existsSync(p) ? readdirSync(p, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name) : []);
const all = dirs(own).flatMap((country) => dirs(join(own, country)).map((name) => `${country}/${name}`)), added = all.filter((id) => !existsSync(join(up, "places", id)));
// Our towns take minutes to get ready, and the host stops a build after 20. So every core does some of them, the next one as soon as it is free.
const waiting = [...all];
await Promise.all(Array.from({ length: Math.min(availableParallelism(), all.length) }, async () => {
  const hand = new Worker(new URL("./town.mjs", import.meta.url));
  try {
    for (let id = waiting.shift(); id; id = waiting.shift()) {
      hand.postMessage({ from: join(own, id), to: join(up, "places", id), aside: join(up, ".before", id.replace("/", "-")) });
      await once(hand, "message");
    }
  } finally { await hand.terminate(); }
}));
run(up, "npm", "ci", "--no-audit", "--no-fund", "--loglevel=error");
run(up, process.execPath, "site/scripts/prepare.mjs");
const places = join(up, "site/public/places");
writeFileSync(join(places, "looks.json"), JSON.stringify(json(join(places, "index.json")).map(({ id }) => { const { name, center, reach, style, kind } = json(join(places, id, "place.json")); return { id, name, center, reach, style, kind }; })));
console.log(`OpenCities at ${execFileSync("git", ["rev-parse", "--short", "HEAD"], { cwd: up, encoding: "utf8" }).trim()}${added.length ? `, with our own ${added.join(", ")}` : ""}`);
