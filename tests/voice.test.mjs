import assert from "node:assert/strict";
import test from "node:test";
import { callable, HEAR, LINK, loud, MOST, UNLINK } from "../src/voice.ts";

test("a voice is full beside you and fades to nothing", () => {
  assert.equal(loud(0), 1);
  assert.equal(loud(4), 1);
  assert.equal(loud(HEAR), 0);
  assert.equal(loud(5000), 0);
  for (let m = 5; m < HEAR; m++) assert.ok(loud(m) < loud(m - 1));
});
test("lines open near, and stay until people are well apart", () => {
  const at = (far) => [{ id: "a", far }];
  assert.ok(LINK > HEAR);
  assert.deepEqual(callable(at(LINK - 1), new Set()), ["a"]);
  assert.deepEqual(callable(at(LINK + 1), new Set()), []);
  assert.deepEqual(callable(at(LINK + 1), new Set(["a"])), ["a"]);
  assert.deepEqual(callable(at(UNLINK + 1), new Set(["a"])), []);
});
test("in a crowd, the nearest are heard", () => {
  const crowd = Array.from({ length: 40 }, (_, i) => ({ id: `p${i}`, far: 40 - i }));
  const got = callable(crowd, new Set());
  assert.equal(got.length, MOST);
  assert.equal(got[0], "p39");
});
