import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { BEACON, BENCH, BUS, furnish, LIGHTS, litOf, PHONE, SHELTER, STUDS, ZEBRA } from "../scripts/furnish.mjs";
import { furnitureOf } from "../scripts/furniture.mjs";
import { postboxes } from "../scripts/postboxes.mjs";

/** One street from west to east, 6 meters across. Its width in meters is half of that in half meters. */
const road = { road: [6], wide: 6, dir: [1, 0], away: (x, y) => Math.abs(y), nearest: (x) => [x, 0] };
const run = (list, full = () => false) => {
  const file = join(mkdtempSync(join(tmpdir(), "furniture-")), "town.json");
  writeFileSync(file, JSON.stringify(list));
  const out = furnish(file, (y, x) => [x, y], (x, y) => (Math.abs(y) < 50 ? [road] : []), full);
  return Array.from({ length: out.length / 6 }, (_, i) => { const [kind, x, y, turn, more] = out.slice(i * 6, i * 6 + 6); return { kind, x: x / 4, y: y / 4, turn: turn / 4, more }; });
};

test("a bus stop in the road moves to the pavement and faces the street", () => {
  const [a, b] = run({ bus: [[3, 0], [-2, 40]] });
  assert.equal(a.kind, BUS);
  assert.ok(a.y > 6.9 && a.turn === 180);
  assert.ok(b.y < -6.9 && b.turn === 0);
});

test("nothing stands in a house, and a phone box comes out of its wall", () => {
  assert.equal(run({ phone: [[14, 0]] }, () => true).length, 0);
  const [box] = run({ phone: [[14, 0]] }, (x, y) => y > 12);
  assert.ok(box.kind === PHONE && box.y <= 12);
});

test("a zebra crossing has a beacon for the drivers on each side, on their left", () => {
  const all = run({ zebra: [[0.4, 100]] }), beacons = all.filter((t) => t.kind === BEACON);
  assert.equal(all.filter((t) => t.kind === ZEBRA).length, 1);
  assert.deepEqual(beacons.map((t) => [Math.sign(t.x - 100), Math.sign(t.y), t.turn]), [[-1, 1, 270], [1, -1, 90]]);
  assert.deepEqual(run({ zebra: [[0, 0, 1]] }).map((t) => t.kind), [STUDS, LIGHTS, LIGHTS]);
});

test("benches keep the way they face on the map, and bus stops get their shelter once", () => {
  assert.equal(run({ bench: [[20, 0, 45]] }).find((t) => t.kind === BENCH).turn, 45);
  assert.deepEqual(run({ bus: [[9, 0, 1]] }).map((t) => t.kind).sort(), [BUS, SHELTER]);
  assert.equal(run({ bus: [[9, 0, 1]], shelter: [[10, 6]] }).filter((t) => t.kind === SHELTER).length, 1);
});

test("the map's words become things we can draw", () => {
  assert.deepEqual(furnitureOf({ highway: "crossing", crossing: "traffic_signals" }), ["zebra", 1]);
  assert.equal(furnitureOf({ highway: "crossing", crossing: "uncontrolled" }), null);
  assert.deepEqual(furnitureOf({ booth: "K6", amenity: "public_bookcase" }), ["phone"]);
  assert.equal(furnitureOf({ amenity: "shelter", shelter_type: "picnic_shelter" }), null);
  assert.deepEqual(furnitureOf({ historic: "memorial", memorial: "war_memorial" }), ["memorial"]);
  assert.equal(furnitureOf({ historic: "memorial", memorial: "plaque" }), null);
  assert.equal(litOf("/nowhere.json", (a, o) => [a, o]), undefined);
});

test("post boxes go into the file that OpenCities draws them from, and theirs stays as it is", () => {
  const folder = mkdtempSync(join(tmpdir(), "town-")), list = join(folder, "list.json"), file = join(folder, "postboxes.json");
  writeFileSync(list, JSON.stringify({ post: [[51.1, -0.7], [51.2, -0.6]] }));
  postboxes(folder, list);
  assert.deepEqual(JSON.parse(readFileSync(file, "utf8")).boxes, [["p0", 51.1, -0.7], ["p1", 51.2, -0.6]]);
  writeFileSync(file, "theirs");
  postboxes(folder, list);
  assert.equal(readFileSync(file, "utf8"), "theirs");
});
