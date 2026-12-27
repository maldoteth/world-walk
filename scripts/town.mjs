// Puts one of our towns into OpenCities and gets it ready. scripts/cities.mjs runs a few of these side by side.
import { cpSync, existsSync, readFileSync, rmSync } from "node:fs";
import { basename, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parentPort } from "node:worker_threads";
import { colors } from "./colors.mjs";
import { fronts } from "./fronts.mjs";
import { lawns } from "./gardens.mjs";
import { greens } from "./greens.mjs";
import { homes } from "./homes.mjs";
import { toOurs } from "./looks.mjs";
import { postboxes } from "./postboxes.mjs";
import { sheds } from "./sheds.mjs";
import { terraces } from "./terraces.mjs";
import { unseen } from "./unseen.mjs";
import { verge } from "./verge.mjs";
import { whole } from "./whole.mjs";

parentPort.on("message", async ({ from, to, aside }) => {
  // Once a place is part of OpenCities, their copy is the one people improve. It came with these fixes, so it only gets back its houses and shops, and what our own streets add.
  const theirs = existsSync(to), mine = theirs ? aside : to;
  cpSync(from, mine, { recursive: true });
  for (const fix of [verge, colors, homes, sheds, terraces, unseen]) fix(mine);
  if (theirs && !whole(to, mine)) { toOurs(to, mine); rmSync(mine, { recursive: true, force: true }); }
  fronts(to, await lawns(to, JSON.parse(readFileSync(join(to, "place.json"), "utf8"))));
  await greens(to);
  postboxes(to, fileURLToPath(new URL(`../furniture/gb/${basename(to)}.json`, import.meta.url)));
  parentPort.postMessage(null);
});
