import assert from "node:assert/strict";
import { test } from "node:test";
import { faded } from "../scripts/greens.mjs";

const photo = (...colors) => Uint8Array.from(colors.flat());

test("a fresh photo is left alone", () => assert.equal(faded(photo([90, 130, 70], [100, 140, 80])), 0));
test("a photo without any green gets all of it back", () => assert.equal(faded(photo([150, 140, 120], [120, 120, 118])), 1));
test("one in between gets some", () => assert.equal(faded(photo([120, 128, 100])), 0.5));
