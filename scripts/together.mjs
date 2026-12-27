// A city comes in many small squares, and a web host has a limit on how many files a site may have. This puts neighbors in one file, a line each. src/live/together.ts takes them apart again.
import { existsSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";

/** Squares of up to this many bytes share a file, and a file grows to this many bytes. Larger squares stay alone, so nobody waits for more than they need. */
const SMALL = 120e3, FULL = 400e3;

/** Puts the squares of the place in this folder together, and says in its place.json which ones share a file. Returns how many files are left. */
export function together(folder) {
  const file = join(folder, "place.json"), place = JSON.parse(readFileSync(file, "utf8")), { squares } = place, dir = squares && join(folder, "squares", squares.made);
  // Streamed places check each square against a number of its own.
  if (!dir || squares.stream || !existsSync(dir)) return 0;
  const names = new Set(readdirSync(dir).filter((f) => f.endsWith(".json")).map((f) => f.slice(0, -5)));
  // The full copy of a square is only for viewers from before there was a packed one.
  for (const n of names) if (names.has(`${n}-packed`)) { rmSync(join(dir, `${n}.json`)); names.delete(n); }
  names.delete("base-packed"); names.delete("base");
  // Blocks of three by three squares.
  const block = (n) => { const [, x, y] = /^\d+_(\d+)_(\d+)/.exec(n) ?? []; return x ? `${Math.floor(x / 3)} ${Math.floor(y / 3)}` : ""; };
  const files = [], open = new Map();
  for (const n of [...names].sort()) {
    const size = statSync(join(dir, `${n}.json`)).size, b = block(n);
    if (size > SMALL) continue;
    let own = open.get(b);
    if (!own || own.size + size > FULL) { own = { size: 0, names: [] }; open.set(b, own); files.push(own); }
    own.size += size; own.names.push(n);
  }
  const shared = files.filter((f) => f.names.length > 1);
  shared.forEach(({ names }, i) => {
    const lines = names.map((n) => readFileSync(join(dir, `${n}.json`), "utf8").trim());
    if (lines.some((l) => l.includes("\n"))) throw new Error(`${folder} has a square of more than one line.`);
    writeFileSync(join(dir, `together-${i}.txt`), lines.join("\n"));
    for (const n of names) rmSync(join(dir, `${n}.json`));
  });
  writeFileSync(file, JSON.stringify({ ...place, together: shared.map((f) => f.names) }));
  return readdirSync(dir).length;
}
