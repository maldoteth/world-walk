import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { homes } from "../scripts/homes.mjs";

test("private homes lose their names and addresses, and places to visit keep them", () => {
  const folder = mkdtempSync(join(tmpdir(), "homes-")), read = (name) => JSON.parse(readFileSync(join(folder, name), "utf8"));
  writeFileSync(join(folder, "place.json"), JSON.stringify({ landmarks: [{ id: "w5", name: "Old House" }] }));
  writeFileSync(join(folder, "facts.json"), JSON.stringify({ w1: { name: "Rose Cottage", use: "house" }, w2: { name: "The Swan", use: "pub" }, w3: { name: "Listed House", use: "house" }, w4: { name: "Mill House", use: "house", height: 9 }, w5: { name: "Old House", use: "house" } }));
  writeFileSync(join(folder, "about.json"), JSON.stringify({ source: "OpenStreetMap", buildings: { w1: { address: "1 High Street" }, w2: { address: "2 High Street" }, w3: { address: "3 High Street", record: "https://example.org" }, w5: { address: "5 High Street" }, w6: { address: "6 High Street" }, w7: { address: "7 High Street", hours: "Mo-Fr" } } }));
  assert.deepEqual(homes(folder), { names: 2, addresses: 3 });
  assert.deepEqual(Object.keys(read("facts.json")), ["w2", "w3", "w4", "w5"]);
  assert.deepEqual(read("facts.json").w4, { use: "house", height: 9 });
  assert.deepEqual(read("about.json").buildings, { w2: { address: "2 High Street" }, w3: { record: "https://example.org" }, w5: { address: "5 High Street" }, w7: { address: "7 High Street", hours: "Mo-Fr" } });
  assert.equal(read("about.json").source, "OpenStreetMap");
  assert.deepEqual(homes(folder), { names: 0, addresses: 0 });
});
