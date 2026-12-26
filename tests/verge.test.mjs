import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { verge } from "../scripts/verge.mjs";

test("trees stand beside the road, never on it or in a house", () => {
  const folder = mkdtempSync(join(tmpdir(), "verge-"));
  // A road six meters wide along x, with a house close to its south side.
  writeFileSync(join(folder, "scene.json"), JSON.stringify({ roads: [[6, -200, 0, 200, 0]], parts: [[20, 0, 0, 0, 0, 5, "#fff", "#fff", 1, "w1", 90, -40, 130, -40, 130, -7, 90, -7]], buildings: [] }));
  writeFileSync(join(folder, "trees.bin"), Buffer.from(Int16Array.from([0, 2, 80, 50, 30, 90, 110, -3, 70]).buffer));
  assert.deepEqual(verge(folder), [1, 1]);
  const raw = readFileSync(join(folder, "trees.bin")), left = [...new Int16Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length))];
  assert.equal(left.length, 6);
  assert.ok(left[1] > 6 && left[1] < 10, `the first tree is at the edge, ${left[1] / 2} meters from the middle`);
  assert.deepEqual(left.slice(3), [50, 30, 90]);
});
