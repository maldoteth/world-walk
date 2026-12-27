// Puts one of our towns into a copy of OpenCities, ready for its own pull request there.
//   node scripts/send.mjs gb/winchester ../opencities
// It gets the same fixes as in our own build, but not what only our app can draw: front doors, gardens and greener photos.
// Buildings that may still be under copyright go there as plain blocks: see simple.mjs.
import { execFileSync } from "node:child_process";
import { cpSync, rmSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { colors } from "./colors.mjs";
import { homes } from "./homes.mjs";
import { toTheirs } from "./looks.mjs";
import { sheds } from "./sheds.mjs";
import { simple } from "./simple.mjs";
import { sources } from "./sources.mjs";
import { terraces } from "./terraces.mjs";
import { unseen } from "./unseen.mjs";
import { verge } from "./verge.mjs";

/** Towns that are smaller there, because the page of a neighbor draws them too: the middle, and how far they reach from it. */
const SMALLER = { "gb/gosport": ["50.80148,-1.13103", "2800"], "gb/farnham": ["51.20857,-0.78844", "2300"], "gb/fareham": ["50.84548,-1.18473", "2650"] };

const here = join(dirname(fileURLToPath(import.meta.url)), ".."), [id, copy] = process.argv.slice(2), to = join(resolve(copy), "places", id);
rmSync(to, { recursive: true, force: true });
cpSync(join(here, "places", id), to, { recursive: true });
for (const fix of [verge, colors, sheds, terraces, unseen, homes, toTheirs]) fix(to);
simple(to, id);
sources(to);
if (SMALLER[id]) console.log(execFileSync("python3", [join(here, "tools/england/smaller.py"), to, ...SMALLER[id]], { encoding: "utf8" }).trim());
console.log(`${id} is in ${to}`);
