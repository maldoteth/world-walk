import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { terraces } from "../scripts/terraces.mjs";

// Heights and outlines are in half meters: a block `long` by `short` meters with its corner at x, y.
const block = (group, id, roof, x, y, long, short, high = 24) => [high, 0, roof, roof ? 6 : 0, 0, 4, "#a79f90", "#6d5a50", group, id, x, y, x + long * 2, y, x + long * 2, y + short * 2, x, y + short * 2];

test("a long, slim block under a pitched roof becomes a terrace", () => {
  const folder = mkdtempSync(join(tmpdir(), "terraces-"));
  try {
    const parts = [
      block(1, "w1", 3, 0, 0, 60, 9), // a terrace
      block(2, "w2", 0, 0, 200, 60, 9), // flats with a level roof
      block(3, "w3", 3, 0, 400, 60, 40), // a hall
      block(4, "w4", 3, 0, 600, 60, 9), // a school with a name
      block(5, "w5", 3, 0, 800, 60, 9, 12), // a long low shed
      block(6, "w6", 3, 0, 1000, 60, 9), // a terrace with a shop
    ];
    writeFileSync(join(folder, "scene.json"), JSON.stringify({ parts }));
    writeFileSync(join(folder, "facts.json"), JSON.stringify({ w4: { name: "Old School" } }));
    writeFileSync(join(folder, "place.json"), JSON.stringify({ center: [51, -1] }));
    writeFileSync(join(folder, "street.json"), JSON.stringify({ shops: [{ at: [51 + 1010 / 222640, -1 + 10 / 222640 / Math.cos((51 * Math.PI) / 180)] }] }));
    assert.equal(terraces(folder), 2);
    const now = JSON.parse(readFileSync(join(folder, "scene.json"), "utf8")).parts;
    assert.deepEqual(now.map((p) => p[5]), [5, 4, 4, 4, 4, 6]);
    assert.notEqual(now[0][6], "#a79f90");
    assert.deepEqual(now[0].slice(10), parts[0].slice(10));
  } finally { rmSync(folder, { recursive: true }); }
});
