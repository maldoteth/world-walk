// Puts one of our towns into a copy of OpenCities, ready for its own pull request there.
//   node scripts/send.mjs gb/winchester ../opencities
// It gets the same fixes as in our own build, but not what only our app can draw: front doors, gardens and greener photos.
// Buildings that may still be under copyright go there as plain blocks: see simple.mjs.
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

const here = join(dirname(fileURLToPath(import.meta.url)), ".."), [id, copy] = process.argv.slice(2), to = join(resolve(copy), "places", id);
rmSync(to, { recursive: true, force: true });
cpSync(join(here, "places", id), to, { recursive: true });
for (const fix of [verge, colors, sheds, terraces, unseen, homes, toTheirs]) fix(to);
simple(to, id);
sources(to);
console.log(`${id} is in ${to}`);
