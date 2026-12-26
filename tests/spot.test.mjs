import assert from "node:assert/strict";
import test from "node:test";
import { beside, dry } from "../src/spot.ts";

const square = (x, y, r) => [x - r, y - r, x + r, y - r, x + r, y + r, x - r, y + r];
const sheet = { land: [square(0, 0, 2000)], water: [square(400, 400, 100)], islands: [square(400, 400, 20)] };

test("land, a lake, its island and the sea", () => {
  assert.equal(dry(sheet, 0, 0), true);
  assert.equal(dry(sheet, 180, -200), false);
  assert.equal(dry(sheet, 200, -200), true);
  assert.equal(dry(sheet, 1500, 0), false);
  assert.equal(dry({ inland: true, land: [], water: [] }, 1500, 0), true);
});

test("people stand beside a street that is near, and out in the open when none is", () => {
  const near = { far: 20 }, far = { far: 900 };
  assert.equal(beside(near, 0, 0, sheet), near);
  assert.equal(beside(far, 0, 0, sheet), null);
  // Nobody is put in the sea or in a lake.
  assert.equal(beside(far, 180, -200, sheet), far);
  assert.equal(beside(null, 0, 0, sheet), null);
});
