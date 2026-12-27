import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { colors } from "../scripts/colors.mjs";

const rgb = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const town = (name, parts, sources) => {
  const folder = join(mkdtempSync(join(tmpdir(), "colors-")), name);
  mkdirSync(folder);
  writeFileSync(join(folder, "scene.json"), JSON.stringify({ parts }));
  writeFileSync(join(folder, "place.json"), JSON.stringify({ center: [50.7955, -1.1045], sources, landmarks: [{ id: "w1" }] }));
  return { folder, after: () => JSON.parse(readFileSync(join(folder, "scene.json"), "utf8")).parts };
};
const house = (i, wall, roof) => [20, 0, 4, 6, 0, 5, wall, roof, i, `w${i}`, i % 40, 0, 10, 0, 10, 10];

test("slates in a sandy photo turn gray, and clay tiles stay red", () => {
  const parts = Array.from({ length: 400 }, (_, i) => house(i + 1, "#a1735c", i % 4 ? "#b4a593" : "#c08a68"));
  const { folder, after } = town("fleet", parts, [{ name: "Hampshire County Council, aerial photography 2013" }]);
  assert.deepEqual(colors(folder), [400, 0]);
  const clay = rgb(after()[0][7]), slate = rgb(after()[1][7]);
  assert.ok(Math.max(...slate) - Math.min(...slate) < 12, `slate is ${slate}`);
  assert.ok(clay[0] > clay[2] * 1.5, `clay is ${clay}`);
});

test("only harbors get brick in place of white terraces", () => {
  const parts = () => Array.from({ length: 60 }, (_, i) => { const p = house(i + 1, "#ebe5d6", ""); p[10] = i * 9; return p; });
  const harbor = town("gosport", parts(), []), resort = town("worthing", parts(), []);
  assert.deepEqual(colors(resort.folder), [0, 0]);
  assert.ok(colors(harbor.folder)[1] > 10);
  assert.equal(harbor.after()[0][6], "#ebe5d6", "a landmark keeps its own color");
});

test("Southsea keeps its white terraces while Old Portsmouth gets brick", () => {
  // Corners are in half meters from the center: the first group stands in Old Portsmouth, the second on Southsea's seafront.
  const parts = Array.from({ length: 120 }, (_, i) => { const p = house(i + 2, "#ebe5d6", ""); p[10] = (i < 60 ? 0 : 2800) + (i % 60) * 9; p[11] = i < 60 ? -1000 : -2200; return p; });
  const { folder, after } = town("portsmouth", parts, []);
  colors(folder);
  const white = (from) => after().slice(from, from + 60).filter((p) => p[6] === "#ebe5d6").length;
  assert.ok(white(0) < 40);
  assert.equal(white(60), 60);
});
