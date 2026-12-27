import assert from "node:assert/strict";
import test from "node:test";
import * as THREE from "three";
import { skyline, STEP } from "../src/behind.ts";

const box = (x, z, high, half = 5) => new THREE.Box3(new THREE.Vector3(x - half, 0, z - half), new THREE.Vector3(x + half, high, z + half));
/** A terrace of ten houses, 10 meters away and 8 meters high, seen from eye height. */
const terrace = Array.from({ length: 10 }, (_, i) => [i * 8 - 40, 10, i * 8 - 32, 10, 8]).flat();

test("houses hide what is lower and farther away", () => {
  const s = skyline();
  s.look(0, 1.7, 0, terrace);
  assert.equal(s.hides(box(0, 60, 10), 0, 1.7, 0), true);
  // A tower behind them shows, and so does everything in front, beside them and on the other side of the street.
  assert.equal(s.hides(box(0, 60, 60), 0, 1.7, 0), false);
  assert.equal(s.hides(box(0, 12, 3, 1), 0, 1.7, 0), false);
  assert.equal(s.hides(box(200, 60, 10), 0, 1.7, 0), false);
  assert.equal(s.hides(box(0, -60, 10), 0, 1.7, 0), false);
  assert.equal(s.hidesTree(3, 60, 8, 3), true);
  assert.equal(s.hidesTree(3, 60, 40, 3), false);
});

test("a gap between two houses is open", () => {
  const s = skyline(), gap = terrace.slice(0, 20).concat(terrace.slice(25));
  s.look(-4, 1.7, 0, gap);
  assert.equal(s.hides(box(-4, 60, 6), -4, 1.7, 0), false);
  assert.equal(s.hides(box(50, 60, 6), -4, 1.7, 0), true);
});

test("a step to any side shows nothing that was left out", () => {
  const s = skyline(), wall = [-3, 6, 3, 6, 9];
  s.look(0, 1.7, 0, wall);
  // Whatever counts as hidden stays hidden for an eye that has moved on by one step.
  for (let x = -60; x <= 60; x += 2) for (let z = 20; z <= 160; z += 10) for (const up of [2, 8, 20]) {
    if (!s.hides(box(x, z, up, 1), 0, 1.7, 0)) continue;
    for (const [ex, ez] of [[STEP, 0], [-STEP, 0], [0, STEP], [0, -STEP]]) for (const px of [x - 1, x + 1]) for (const pz of [z - 1, z + 1]) {
      const t = (6 - ez) / (pz - ez), at = ex + (px - ex) * t, high = 1.7 + (up - 1.7) * t;
      assert.ok(at >= -3 && at <= 3 && high <= 9, `${x}, ${z} and ${up} m high shows from ${ex}, ${ez}`);
    }
  }
});

test("someone above the roofs sees everything", () => {
  const s = skyline();
  s.look(0, 30, 0, terrace);
  assert.equal(s.hides(box(0, 60, 3), 0, 30, 0), false);
});
