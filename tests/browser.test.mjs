import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { emptied, exportsOf, needsNode } from "../scripts/browser.mjs";

test("every kind of export is found", () => {
  assert.deepEqual(exportsOf("export const A = 1;\nexport async function b() {}\nexport function c() {}\nconst d = 2, e = 3;\nexport { d, e as f };\nexport class G {}\nconst hidden = 1;"), ["A", "b", "c", "G", "d", "f"]);
});

test("a file that needs Node is swapped for an empty one with the same exports", async () => {
  const file = join(mkdtempSync(join(tmpdir(), "empty-")), "records.mjs");
  writeFileSync(file, "import { readdirSync } from \"node:fs\";\nexport const arcadesIn = () => readdirSync(\".\");\nexport const raisesRails = () => true;\nexport async function brandNew() {}\n");
  const swapped = await import(`data:text/javascript,${encodeURIComponent(emptied("records", file))}`);
  assert.deepEqual(swapped.arcadesIn([51, 0]), []);
  assert.equal(swapped.raisesRails([51, 0]), false);
  assert.equal(swapped.brandNew(), undefined);
});

test("only the files that need Node are swapped", () => {
  assert.equal(needsNode("./net.mjs"), "net");
  assert.equal(needsNode("./roads.mjs"), undefined);
});

test("a live map takes every tree for the usual one of its place", async () => {
  const file = join(mkdtempSync(join(tmpdir(), "empty-")), "plants.mjs");
  writeFileSync(file, "import { readdirSync } from \"node:fs\";\nexport const shapeFrom = (tags) => readdirSync(tags.species);\nexport function plantOf() {}\n");
  const swapped = await import(`data:text/javascript,${encodeURIComponent(emptied("plants", file))}`);
  assert.equal(swapped.shapeFrom({ species: "Quercus robur" }), 0);
});
