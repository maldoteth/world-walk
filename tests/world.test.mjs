import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { cellAt, centerOf, idOf, metersBetween, regionOf, regionsAround, touch } from "../src/live/grid.ts";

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
