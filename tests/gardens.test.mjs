import assert from "node:assert/strict";
import { test } from "node:test";
import { CAR, FENCE, gardens, LAWN, PAVED, walks } from "../scripts/gardens.mjs";

/** One straight street from west to east, `wide` meters across, and houses on its north side whose fronts stand `back` half meters from its middle. */
const street = (wide, back, count = 12) => {
  const road = [wide, -400, 0, 400, 0], away = (x, y) => Math.hypot(Math.max(0, Math.abs(x) - 400), y), one = { a: -400, b: 0, c: 400, d: 0, road, wide, dir: [1, 0], away, nearest: (x) => [Math.max(-400, Math.min(400, x)), 0] };
  const houses = Array.from({ length: count }, (_, i) => ({ n: [0, -1], face: -back, low: i * 30 - 180, high: i * 30 - 162, left: true, right: true, row: false, old: false, key: `h${i}` }));
  // Facing south, the way along the street runs east, so both ends are where they are on the map.
  const full = (x, y) => y >= back && y <= back + 18 && houses.some((h) => x >= h.low && x <= h.high);
  return { road, houses, near: (x, y) => (away(x, y) < 44 ? [one] : []), full };
};
const rows = (list) => Array.from({ length: list.length / 6 }, (_, i) => [...list.slice(i * 6, i * 6 + 6)]);

test("the walk beside a road follows from its houses", () => {
  const kind = (s, shops = []) => walks([s.road], s.houses, shops, s.near, s.full).map(([, k]) => k)[0];
  assert.equal(kind(street(6, 24)), 0.02);
  assert.equal(kind(street(6, 9)), undefined, "houses on the pavement keep a wide one");
  assert.equal(kind(street(6, 24), Array.from({ length: 12 }, (_, i) => [i * 30 - 170, 24])), undefined, "so does a street of shops");
  assert.equal(kind(street(6, 24, 0)), 0.01, "a road without houses has none");
});

test("gardens stay between the pavement and the houses", () => {
  const s = street(6, 28);
  s.road[0] = 6.02;
  const all = rows(gardens(s.houses, s.near, s.full, () => 1));
  assert.ok(all.length > 30);
  for (const [kind, x1, y1, x2, y2] of all) {
    if (kind === CAR) { assert.ok(y1 / 4 > 4); continue; }
    if (kind === FENCE) continue;
    for (const y of [y1, y2]) assert.ok(y / 4 >= 10 && y / 4 <= 29, `${kind} at ${y / 4}`);
    assert.ok(Math.abs(x1 / 4) < 200 && Math.abs(x2 / 4) < 200);
  }
});

test("a garden is a lawn only where the photo is green", () => {
  const s = street(6, 28), lawnsOf = (green) => rows(gardens(s.houses, s.near, s.full, () => green)).filter(([k]) => k === LAWN).length;
  assert.ok(lawnsOf(1) >= s.houses.length);
  assert.equal(lawnsOf(0), 0);
  assert.ok(rows(gardens(s.houses, s.near, s.full, () => 0)).some(([k]) => k === PAVED));
});
