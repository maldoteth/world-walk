import assert from "node:assert/strict";
import test from "node:test";
import { hitOf, near, said, together } from "../src/shops.ts";

const at = [51.236, -0.573];
const rows = [{ name: "Superdrug", kind: "cosmetics", spots: [[51.3, -0.57], [51.2369, -0.573]] }, { name: "The Kings Head", kind: "pub", spots: [[51.2361, -0.573]] }, { name: "Empty", kind: "yes", spots: [] }];

test("the nearest shop comes first, at its nearest branch", () => {
  const list = near(rows, at);
  assert.deepEqual(list.map((s) => s.name), ["The Kings Head", "Superdrug"]);
  assert.deepEqual(list[1].at, [51.2369, -0.573]);
  assert.deepEqual(hitOf(list[1]), { name: "Superdrug", where: "Cosmetics, 100 m away", at: [51.2369, -0.573] });
});

test("kinds read the way people say them", () => {
  assert.equal(said("fast_food"), "fast food");
  assert.equal(said("doityourself"), "DIY store");
  assert.equal(said("yes"), "shop");
});

test("a town with the typed name stays above the shops named after it", () => {
  const woking = { name: "Woking", where: "Surrey", at: [51.319, -0.559], town: true }, tandoori = { name: "Woking Tandoori", where: "Restaurant, 200 m away", at: [51.237, -0.573] }, far = { name: "Woking Park", where: "Surrey", at: [51.31, -0.55] };
  assert.deepEqual(together("woking", [far, woking], { hits: [tandoori], sure: true }).map((h) => h.name), ["Woking", "Woking Tandoori", "Woking Park"]);
  // A guess at a typing mistake only shows when nothing else fits.
  assert.deepEqual(together("wokign", [far], { hits: [tandoori], sure: false }), [far]);
  assert.deepEqual(together("wokign", [], { hits: [tandoori], sure: false }), [tandoori]);
  // The same shop from both searches shows once.
  assert.equal(together("woking tandoori", [{ ...tandoori, where: "Guildford" }], { hits: [tandoori], sure: true }).length, 1);
});

test("a kind of shop comes before the towns that share its name", () => {
  const corner = { name: "Corner Cafe", where: "Cafe, 90 m away", at: [51.237, -0.573] }, town = { name: "Cafe", where: "Far away", at: [9.1, -75.2], town: true };
  assert.deepEqual(together("cafe", [town], { hits: [corner], sure: true, kind: true }).map((h) => h.name), ["Corner Cafe", "Cafe"]);
});
