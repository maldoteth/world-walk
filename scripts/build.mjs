// Builds the site with the newest OpenCities. If something new there doesn't fit yet, it builds with the last version that did, so our own towns still go live.
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";

const { commit } = JSON.parse(readFileSync(new URL("./known.json", import.meta.url), "utf8"));
const step = (env, name, ...args) => spawnSync(name, args, { stdio: "inherit", env: { ...process.env, ...env } }).status === 0;
const build = (env) => step(env, process.execPath, "scripts/cities.mjs") && step(env, "npx", "vite", "build") && step(env, process.execPath, "scripts/pages.mjs");

if (!build({})) {
  console.log(`\nThe newest OpenCities doesn't fit yet. Building with ${commit.slice(0, 7)}, the last one that did.\n`);
  if (!build({ OPENCITIES: commit })) process.exit(1);
}
