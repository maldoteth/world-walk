// Some towns are smaller maps on OpenCities, because a page there also draws the towns beside it. Here they stay whole.
import { cpSync, existsSync, readdirSync, readFileSync, renameSync, rmSync } from "node:fs";
import { join } from "node:path";

const json = (file) => JSON.parse(readFileSync(file, "utf8"));

/** Puts our own map in the place of a smaller one, and keeps the buildings and businesses that other people added there. True when it did. */
export function whole(theirs, mine) {
  if (json(join(mine, "place.json")).reach <= json(join(theirs, "place.json")).reach) return false;
  for (const kind of ["buildings", "businesses"]) {
    const from = join(theirs, kind);
    if (existsSync(from)) for (const f of readdirSync(from)) if (json(join(from, f)).by !== "maldoteth") cpSync(join(from, f), join(mine, kind, f));
  }
  rmSync(theirs, { recursive: true });
  renameSync(mine, theirs);
  return true;
}
