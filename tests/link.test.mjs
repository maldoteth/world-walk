import assert from "node:assert/strict";
import test from "node:test";
import { readSpot, spotLink } from "../src/link.ts";

test("a link brings a friend to the same spot, looking the same way", () => {
  assert.equal(spotLink([51.403571, -0.339473], (-98 * Math.PI) / 180), "/@51.40357,-0.33947,98");
  assert.equal(spotLink([51.5, -0.12], Math.PI / 2), "/@51.50000,-0.12000,270");
  assert.equal(spotLink([51.5, -0.12], -4 * Math.PI), "/@51.50000,-0.12000,0");
  assert.deepEqual(readSpot("/@51.40357,-0.33947,98"), { at: [51.40357, -0.33947], facing: 98 });
});

test("older links without a direction still open", () => {
  assert.equal(spotLink([51.5, -0.12]), "/@51.50000,-0.12000");
  assert.deepEqual(readSpot("/@51.5,-0.12"), { at: [51.5, -0.12] });
  assert.equal(readSpot("/gb/london"), null);
  assert.equal(readSpot("/@99,10"), null);
});
