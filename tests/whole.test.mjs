import assert from "node:assert/strict";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { whole } from "../scripts/whole.mjs";

const town = (reach, buildings) => {
  const at = mkdtempSync(join(tmpdir(), "town-"));
  writeFileSync(join(at, "place.json"), JSON.stringify({ reach }));
  mkdirSync(join(at, "buildings"));
  for (const [id, by] of Object.entries(buildings)) writeFileSync(join(at, "buildings", `${id}.json`), JSON.stringify({ id, by }));
  return at;
};

test("a town that is smaller on OpenCities stays whole here, with what others added", () => {
  const theirs = town(2300, { w1: "somebody", w2: "maldoteth" }), mine = town(3000, {});
  assert.equal(whole(theirs, mine), true);
  assert.equal(JSON.parse(readFileSync(join(theirs, "place.json"), "utf8")).reach, 3000);
  assert.equal(existsSync(join(theirs, "buildings/w1.json")), true);
  assert.equal(existsSync(join(theirs, "buildings/w2.json")), false);
  assert.equal(existsSync(mine), false);
});

test("a town of the same size keeps their copy", () => {
  const theirs = town(3000, { w1: "somebody" }), mine = town(3000, {});
  assert.equal(whole(theirs, mine), false);
  assert.equal(existsSync(join(theirs, "buildings/w1.json")), true);
  assert.equal(existsSync(mine), true);
});
