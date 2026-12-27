import assert from "node:assert/strict";
import { test } from "node:test";
import { join } from "../src/live/joins.ts";

const W = 2 ** 26, node = ([x, y]) => x * W + y, at = (n) => [Math.floor(n / W), n % W];
const way = (tags, ...points) => ({ tags, nodes: points.map(node), geometry: points.map(([lon, lat]) => ({ lat, lon })) });

test("a street gets a corner where a bridge ends just past it", () => {
  const street = way({ highway: "residential" }, [1000, 1000], [2000, 1000], [3000, 1000]), bridge = way({ highway: "residential", bridge: "yes" }, [2500, 1002], [2500, 700]);
  join([street, bridge], at);
  assert.deepEqual(street.nodes, [[1000, 1000], [2000, 1000], [2500, 1002], [3000, 1000]].map(node));
  assert.equal(street.geometry.length, 4);
});

test("a street that a bridge passes over stays as it is", () => {
  const street = way({ highway: "residential" }, [1000, 1000], [3000, 1000]), bridge = way({ highway: "primary", bridge: "yes" }, [2500, 1020], [2500, 700]);
  join([street, bridge], at);
  assert.equal(street.nodes.length, 2);
});

test("a bridge that already meets the street changes nothing", () => {
  const street = way({ highway: "residential" }, [1000, 1000], [2500, 1000], [3000, 1000]), bridge = way({ highway: "residential", bridge: "yes" }, [2500, 1000], [2500, 700]);
  join([street, bridge], at);
  assert.equal(street.nodes.length, 3);
});
