import assert from "node:assert/strict";
import { test } from "node:test";
import { DOTS, owners } from "../src/live/seam.ts";

test("a seam between two maps is found to the dot", () => {
  const cols = 203, rows = 117, spot = (i, j) => (i >= cols || j >= rows ? 9 : i < 41 ? 0 : j < 60 ? 1 : i < 150 ? 2 : 3), owner = owners(cols, spot);
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) assert.equal(owner(i, j), spot(i, j), `${i}, ${j}`);
});

test("it takes few looks", () => {
  let looks = 0;
  const owner = owners(664, (i) => { looks++; return i < 300 ? 0 : 1; });
  for (let j = 0; j < 418; j++) for (let i = 0; i < 664; i++) owner(i, j);
  assert.ok(looks < 664 * 418 / 5, `${looks}`);
});

test("three squares of the world side by side fit, at the equator and in England", () => {
  for (const lat of [0, 51]) { const side = (3 * 360 / 4096) * 2500 + 10; assert.ok(side * side * Math.cos(lat * Math.PI / 180) < DOTS); }
});
