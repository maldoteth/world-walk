import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { unseen } from "../scripts/unseen.mjs";

// Outlines are in half meters: a block of `long` by `short` meters with its corner at x, y.
const block = (id, high, x, y, long, short) => [id, high, x, y, x + long * 2, y, x + long * 2, y + short * 2, x, y + short * 2];
const built = (buildings, facts = {}, parts = []) => {
  const folder = mkdtempSync(join(tmpdir(), "unseen-"));
  try {
    writeFileSync(join(folder, "scene.json"), JSON.stringify({ buildings, parts, roads: [] }));
    writeFileSync(join(folder, "facts.json"), JSON.stringify(facts));
    const count = unseen(folder);
    return { count, ...JSON.parse(readFileSync(join(folder, "scene.json"), "utf8")) };
  } finally { rmSync(folder, { recursive: true }); }
};

test("a house that nobody measured gets a pitched roof, and a garage stays low", () => {
  const { count, parts, buildings } = built([block("w1", 14, 0, 0, 10, 7), block("w2", 14, 400, 0, 6, 3)]);
  assert.deepEqual(count, [1, 0, 1]);
  assert.equal(buildings.length, 0);
  const [house, garage] = ["w1", "w2"].map((id) => parts.find((p) => p[9] === id));
  assert.ok(house[2] && house[3] > 3 && house[0] - house[3] > 9 && house[0] < 20);
  assert.ok(garage[0] < 8);
});

test("rows of slim homes are caravans, and lose the chimneys the scan gave them", () => {
  const vans = Array.from({ length: 14 }, (_, k) => block(`w${k}`, 14, (k % 7) * 16, Math.floor(k / 7) * 34, 3.5, 11)), ring = [20, 68, 27, 68, 27, 90, 20, 90];
  const { count, parts } = built(vans, {}, [[6.4, 0, 3, 1, 0, 5, "#a1735c", "#8a5c49", 1, "w90", ...ring], [9, 5, 0, 0, 0, 5, "#9a6450", "#6d5a50", 1, "w90", 21, 70, 22, 70, 22, 72, 21, 72]]);
  assert.deepEqual(count, [0, 15, 0]);
  assert.equal(parts.length, 15);
  assert.ok(parts.every((p) => p[0] < 7 && !p[1]));
});

test("a shop or a large block keeps the height from the map", () => {
  const { count, buildings } = built([block("w1", 14, 0, 0, 10, 7), block("w2", 14, 400, 0, 40, 20)], { w1: { name: "Corner Shop", use: "retail" } });
  assert.deepEqual(count, [0, 0, 0]);
  assert.equal(buildings.length, 2);
});
