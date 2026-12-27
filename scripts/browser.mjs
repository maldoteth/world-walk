// The city builder reads downloads, pictures and folders with Node. In the browser it only shapes a map from what the page already has, so those files are swapped for empty ones.
// Their list of exports is read from the newest OpenCities each time, so a new function there never stops a build.
import { readFileSync } from "node:fs";

/** What an empty file answers: `no` for work that needs Node, and `none` for a city's own entry, which a live map never has. */
const ANSWERS = { extract: "no", net: "no", ground: "no", records: "none", plants: "no" };
/** The few that the map does ask for, with a real answer. */
const REAL = { sinkSea: "(beyond) => beyond", arcadesIn: "() => []", raisesRails: "() => false", shapeFrom: "() => 0" };

/** The name of a builder file that needs Node, or undefined. */
export const needsNode = (id) => Object.keys(ANSWERS).find((name) => id === `./${name}.mjs`);

/** Every name a file exports. */
export function exportsOf(code) {
  const names = [...code.matchAll(/^export\s+(?:async\s+)?(?:function\*?|const|let|class)\s+([\w$]+)/gm)].map((m) => m[1]);
  for (const [, list] of code.matchAll(/^export\s*\{([^}]*)\}/gm)) for (const one of list.split(",")) if (one.trim()) names.push(one.trim().split(/\s+as\s+/).at(-1));
  return [...new Set(names)];
}

/** The empty file that stands in for one of them. */
export function emptied(name, file) {
  const names = exportsOf(readFileSync(file, "utf8"));
  return [
    `const no = () => { throw new Error("This part of the builder only runs in Node."); }, none = () => undefined;`,
    ...names.map((n) => `export const ${n} = ${REAL[n] ?? ANSWERS[name]};`),
  ].join("\n");
}
