import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fronts } from "../scripts/fronts.mjs";

/** A small town with a street along y = 0. Everything on the map is in half meters. */
function town(parts, extra = {}) {
  const folder = mkdtempSync(join(tmpdir(), "fronts-"));
  writeFileSync(join(folder, "scene.json"), JSON.stringify({ roads: [[6, -300, 0, 700, 0]], buildings: [], parts }));
  writeFileSync(join(folder, "facts.json"), JSON.stringify(extra.facts ?? {}));
  writeFileSync(join(folder, "place.json"), JSON.stringify({ center: [51, -0.5], landmarks: [] }));
  if (extra.shops) writeFileSync(join(folder, "street.json"), JSON.stringify({ shops: extra.shops }));
  const count = fronts(folder);
  return { count, parts: JSON.parse(readFileSync(join(folder, "scene.json"), "utf8")).parts };
}
const box = (x0, y0, x1, y1) => [x0, y0, x1, y0, x1, y1, x0, y1];
const area = (p) => { let s = 0; for (let i = 10; i < p.length; i += 2) { const j = i + 2 < p.length ? i + 2 : 10; s += p[i] * p[j + 1] - p[j] * p[i + 1]; } return s / 2; };

test("a long row becomes separate houses, each with one front door on the street", () => {
  // 60 m long and 8 m deep, with its ridge along the street, on the north side of it.
  const { count, parts } = town([[20, 0, 3, 6, 0, 5, "#a1735c", "#8a5c49", 1, 0, ...box(-60, 12, 60, 28)]]);
  assert.equal(count[0], 1);
  assert.ok(parts.length >= 8 && parts.length <= 12, `${parts.length} houses`);
  assert.ok(Math.abs(parts.reduce((s, p) => s + area(p), 0) - 120 * 16) < 2, "nothing is lost");
  for (const p of parts) {
    assert.deepEqual([p[0], p[1], p[2], p[3], p[8]], [20, 0, 3, 6, 1], "the roof stays as high, and the ground is shared");
    assert.ok(p[5] >= 64 && (p[5] & 4) && (p[5] & 8), "a front with a door");
    assert.deepEqual([p[11], p[13]], [12, 12], "the outline starts along the street");
  }
  assert.equal(new Set(parts.map((p) => p[5] >> 6)).size, parts.length, "every house has a number of its own");
  assert.ok(new Set(parts.map((p) => p[6])).size > 2, "and its own color");
});

test("a sloping roof keeps its slope when it is cut", () => {
  // The low side is along the street.
  const { parts } = town([[20, 0, 4, 8, 180, 5, "#a1735c", "#8a5c49", 1, 0, ...box(-40, 12, 40, 28)]]);
  assert.ok(parts.length > 4);
  for (const p of parts) assert.deepEqual([p[0], p[3], p[4]], [20, 8, 180]);
});

test("a house alone faces its street, and a church stays as it is", () => {
  const church = [40, 0, 3, 10, 0, 3, "#cdc6b6", "#777777", 2, 0, ...box(60, 14, 90, 60)];
  const { count, parts } = town([[14, 0, 3, 5, 0, 5, "#a1735c", "#8a5c49", 1, 0, ...box(-10, 20, 8, 36)], church]);
  assert.deepEqual(count.slice(0, 2), [1, 0]);
  assert.equal(parts[0][5], 64 + 4 + 8);
  assert.deepEqual(parts[0].slice(10, 14), [-10, 20, 8, 20]);
  assert.deepEqual(parts[1], church);
});

test("only the houses with a shop on the map get a shop window outside the very center", () => {
  const row = [18, 0, 3, 6, 0, 6, "#a1735c", "#8a5c49", 1, 0, ...box(500, 12, 620, 28)];
  const east = 111320 * Math.cos((51 * Math.PI) / 180), { parts } = town([row], { shops: [{ at: [51 + 6 / 111320, -0.5 + 255 / east] }] });
  const sold = parts.filter((p) => p[5] & 1);
  assert.ok(sold.length >= 1 && sold.length <= 2, `${sold.length} shops`);
  assert.ok(sold.every((p) => Math.abs((p[10] + p[12]) / 2 - 510) < 20));
});
