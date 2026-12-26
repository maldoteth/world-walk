import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { cellAt, centerOf, idOf, metersBetween, regionOf, regionsAround, touch } from "../src/live/grid.ts";
import { mainStreet } from "../src/live/start.ts";
import { thin } from "../src/live/thin.ts";

test("every spot is inside its own square, and next to its neighbors", () => {
  for (const at of [[51.06, -1.31], [-33.86, 151.2], [40.76, -73.98], [0.01, -0.01], [64.1, -21.9], [-16.8, 179.99]]) {
    const region = regionOf(cellAt(at));
    assert.ok(metersBetween(region.center, at) < region.reach * 1.5);
    const around = regionsAround(at, 1);
    assert.equal(around.length, 9);
    for (const near of around) assert.ok(near.id === region.id || touch(region, near), `${region.id} meets ${near.id}`);
  }
});
test("people keep to the side of the road each country drives on", () => {
  const side = (at) => idOf(cellAt(at)).split("/")[1];
  assert.equal(side([50.82, -0.14]), "gb");
  assert.equal(side([35.68, 139.76]), "jp");
  for (const right of [[50.95, 1.85], [48.85, 2.35], [40.7, -74], [37.56, 126.97]]) assert.equal(side(right), "xx");
});
test("Hampshire, Surrey and Sussex towns are where they should be", () => {
  const box = { Hampshire: [50.7, 51.39, -1.96, -0.73], Surrey: [51.07, 51.48, -0.86, 0.06], Sussex: [50.72, 51.17, -0.96, 0.87] }, seen = new Set();
  for (const { name, county, at: [lat, lon] } of JSON.parse(readFileSync(new URL("../scripts/towns.json", import.meta.url), "utf8"))) {
    const [s, n, w, e] = box[county];
    assert.ok(lat > s && lat < n && lon > w && lon < e, name);
    assert.ok(!seen.has(name), name); seen.add(name);
  }
  assert.ok(centerOf(cellAt([51, -1]))[0]);
});
test("a town begins in its shopping street, looking along it", () => {
  // Two streets from west to east, in half meters: one with nothing on it, and one with shops 200 m further north.
  const center = [51, -1], up = (m) => 51 + m / 111_320, right = (m) => -1 + m / (111_320 * Math.cos((51 * Math.PI) / 180)), house = (x, y) => [x - 12, y - 12, x + 12, y - 12, x + 12, y + 12, x - 12, y + 12];
  const roads = [[7, -300, 0, 300, 0], [7, -300, 400, 300, 400]], blocks = [], shops = [];
  for (let x = -280; x <= 280; x += 26) { blocks.push(house(x, 432), house(x, 368)); shops.push({ at: [up(211), right(x / 2)] }); }
  const { at, facing } = mainStreet(center, { center, roads, blocks, trees: new Int16Array(0), shops });
  assert.ok(Math.abs(at[0] - up(200)) < 1e-5, String(at));
  assert.ok(facing === 90 || facing === 270, String(facing));
  assert.equal(mainStreet(center, { center, roads, blocks, trees: new Int16Array(0), shops: [] }), null);
});

test("a crowded city keeps every house around the visitor, and some in every other district", () => {
  // 200 by 200 houses, 25 meters apart, with the visitor near one corner.
  const all = Array.from({ length: 40_000 }, (_, i) => { const lat = (i % 200) * 0.000225, lon = Math.floor(i / 200) * 0.000225, a = 0.00005; return { type: "way", id: i, tags: { building: "yes" }, geometry: [[lat, lon], [lat, lon + a], [lat + a, lon + a], [lat + a, lon], [lat, lon]].map(([lat, lon]) => ({ lat, lon })) }; });
  const eye = [0.005, 0.005], { kept, thinned } = thin(all, eye), ids = new Set(kept.map((e) => e.id)), at = (e) => [e.geometry[0].lat, e.geometry[0].lon];
  assert.ok(thinned && kept.length < 31_000);
  assert.ok(all.every((e) => metersBetween(at(e), eye) > 850 || ids.has(e.id)));
  const corner = kept.filter((e) => metersBetween(at(e), [0.045, 0.045]) < 500);
  assert.ok(corner.length > 50);
});
