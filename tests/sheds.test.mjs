import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { sheds } from "../scripts/sheds.mjs";

// Heights and outlines are in half meters: a part `long` by `short` meters with its corner at x, y.
const part = (group, id, high, x, y, long, short, base = 0) => [high, base, base ? 0 : 3, base ? 0 : 6, 0, 5, "#a1735c", "#6d5a50", group, id, x, y, x + long * 2, y, x + long * 2, y + short * 2, x, y + short * 2];

test("only a small building that stands alone comes down, with its chimney", () => {
  const folder = mkdtempSync(join(tmpdir(), "sheds-"));
  try {
    const parts = [
      part(1, "w1", 18, 0, 0, 6, 5), part(1, "w1", 21, 2, 2, 1, 1, 14), // a garage under a tree
      part(2, "w2", 18, 100, 0, 6, 5), part(3, "w3", 18, 112, 0, 10, 8), // the end of a terrace
      part(4, "w4", 18, 200, 0, 6, 5), // a clock tower with a name
      part(5, "w5", 18, 300, 0, 10, 8), // a house
      part(6, "w6", 7, 400, 0, 5, 4), // a garage as measured
    ];
    writeFileSync(join(folder, "scene.json"), JSON.stringify({ buildings: [], parts, roads: [] }));
    writeFileSync(join(folder, "facts.json"), JSON.stringify({ w4: { name: "Clock Tower" } }));
    writeFileSync(join(folder, "place.json"), "{}");
    assert.equal(sheds(folder), 1);
    const now = JSON.parse(readFileSync(join(folder, "scene.json"), "utf8")).parts;
    assert.equal(now.length, parts.length - 1);
    assert.ok(now[0][0] <= 8.8 && now[0][3] < 2);
    assert.deepEqual(now.slice(1), parts.slice(2));
  } finally { rmSync(folder, { recursive: true }); }
});
