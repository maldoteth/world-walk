import assert from "node:assert/strict";
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { together } from "../scripts/together.mjs";
import { sharing } from "../src/live/together.ts";

test("squares that share a file come back one by one", async () => {
  const folder = join(mkdtempSync(join(tmpdir(), "together-")), "gb/town"), dir = join(folder, "squares/abc");
  mkdirSync(dir, { recursive: true });
  const all = { "base-packed": "{\"b\":1}", "16_3_3": "{\"n\":\"old\"}", "16_3_3-packed": "{\"n\":1}", "16_4_3": "{\"n\":2}", "16_9_9": "{\"n\":3}", "16_5_5": JSON.stringify({ n: "x".repeat(130e3) }), w12: "{\"n\":5}", w13: "{\"n\":6}" };
  for (const [name, text] of Object.entries(all)) writeFileSync(join(dir, `${name}.json`), text);
  writeFileSync(join(folder, "place.json"), JSON.stringify({ name: "Town", squares: { made: "abc" } }));
  together(folder);
  assert.deepEqual(readdirSync(dir).sort(), ["16_5_5.json", "16_9_9.json", "base-packed.json", "together-0.txt", "together-1.txt"]);
  let loads = 0;
  const shared = sharing(async (path) => { loads++; return readFileSync(join(folder, "../..", path), "utf8"); });
  shared.learn("gb/town", JSON.parse(readFileSync(join(folder, "place.json"), "utf8")).together);
  const ask = (name) => shared.square("gb/town", "squares/abc", name);
  assert.equal(await ask("16_3_3-packed"), all["16_3_3-packed"]);
  assert.equal(await ask("16_4_3"), all["16_4_3"]);
  assert.equal(await ask("w13"), all.w13);
  assert.equal(loads, 2);
  assert.equal(await ask("16_5_5"), null);
  assert.equal(await ask("16_9_9"), null);
  assert.ok(existsSync(join(dir, "16_5_5.json")));
});
test("a shared file that didn't arrive is asked for again", async () => {
  let loads = 0;
  const shared = sharing(async () => { if (!loads++) throw new Error("lost"); return "1\n2"; });
  shared.learn("gb/town", [["a", "b"]]);
  await assert.rejects(shared.square("gb/town", "squares/abc", "b"));
  assert.equal(await shared.square("gb/town", "squares/abc", "b"), "2");
});
