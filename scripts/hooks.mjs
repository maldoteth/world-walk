// The few lines of OpenCities that this app needs to be different. Everything else in it is used exactly as it comes.
// Each one looks for a line in their code. If they change that line, the build stops and says which one, instead of shipping something half working.

const RANK = `
/** Hand-made cities always win over the parts of the world that are made on the spot. Among those, the one someone is deepest in wins. */
export const rankOf = (id: string, deep: number, now = false) => (deep < 0 ? deep : id.startsWith("live/") ? 1 + deep * 12.5 : deep > (now ? 15 : 45) ? 1e6 + deep : deep / 1000);
`;

export const HOOKS = {
  // Other people are drawn into the same scene, so the app needs to reach it.
  "engine/view.ts": [["place, facts, edits, sights: parkSights,", "place, facts, edits, sights: parkSights,\n    stage: { scene: city.scene, camera, renderer, light: city.light, low: zeroOf(data.hills, place), ground: groundAt },"],
    // Shaders are made in the background, and slower computers draw fewer dots.
    ['import type { SmallMap } from "./explore/map.ts";', 'import type { SmallMap } from "./explore/map.ts";\nimport { onSharper, ratioNow, smooth } from "world-walk/smooth.ts";'],
    ["  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;", "  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;\n  smooth(renderer);"],
    ["const ratio = Math.min(devicePixelRatio, 2);", "const ratio = ratioNow();"],
    ["  /** The ground's height around a spot, averaged", "  onSharper(renderer, () => resize());\n  /** The ground's height around a spot, averaged"],
    // Everyone who arrives at the same spot would stand inside each other, so each lands a step or two away from it.
    ["start = at ?? own?.at,", "start = [at ?? own?.at].map((s) => { if (!s) return s; const a = Math.random() * 2 * Math.PI, m = (1.2 + Math.random() * 1.8) / 111320; return [s[0] + Math.sin(a) * m, s[1] + (Math.cos(a) * m) / Math.cos((s[0] * Math.PI) / 180)] as [number, number]; })[0],"]],
  // Hair is cut out of flat pieces, which needs the see-through parts of its picture.
  "engine/explore/avatar.ts": [["new THREE.MeshLambertMaterial({ map: old.map })", "new THREE.MeshLambertMaterial({ map: old.map, alphaTest: old.alphaTest, side: old.side })"]],
  "engine/area-window.ts": [
    ["/** Distance from the nearest edge, negative outside the square. */", `${RANK}\n/** Distance from the nearest edge, negative outside the square. */`],
    ["const here = inside(area, point);", "const here = rankOf(area.id, inside(area, point), area.id === active?.id);"],
    ["const incumbent = inside(byId.get(active.id)!, point);", "const incumbent = rankOf(active.id, inside(byId.get(active.id)!, point), true);"],
  ],
  "engine/beside.ts": [
    ['import { type Area, inside, within } from "./area-window.ts";', 'import { type Area, inside, rankOf, within } from "./area-window.ts";'],
    ["const deep = inside(a, at);", "const deep = rankOf(a.id, inside(a, at), true);"],
  ],
  // British houses: brick, render and flint, sash windows, doors, shopfronts and tiled roofs. See src/house.ts.
  "engine/parts.ts": [
    ['import { FACADE } from "./shaders.ts";', 'import { FACADE } from "./shaders.ts";\nimport { HOUSE, houseWalls } from "world-walk/house.ts";'],
    ["const LOOKS = [null, FACADE.glass, FACADE.ribbon, FACADE.plain, FACADE.punched];", "const LOOKS = [null, FACADE.glass, FACADE.ribbon, FACADE.plain, FACADE.punched, HOUSE, HOUSE];"],
    ["    let bays = single ?", "    if (facade === HOUSE) { houseWalls(outline, upTo, { eaves, base, foot, shop: look === 6, ground, about, paint: wallPaint, put }); continue; }\n    let bays = single ?"],
  ],
  "engine/shaders.ts": [
    ["/** Late afternoon light, shared by every city. */", 'import { houseRoof, houseTools, houseWall } from "world-walk/house.ts";\n\n/** Late afternoon light, shared by every city. */'],
    ["  // How much of a pixel this wide falls between a and b in each repeat.", "  ${houseTools}\n  // How much of a pixel this wide falls between a and b in each repeat."],
    ["    bool roof = vWall.y < 0.0;\n    // The back of a parapet", "    bool roof = vWall.y < 0.0, house = facade > 6.5;\n    // The back of a parapet"],
    ["      // Weathering, which fades before it could shimmer.", "      ${houseRoof}\n      // Weathering, which fades before it could shimmer."],
    ["    } else if (inner) paint *= 0.9;\n", "    } else if (inner) paint *= 0.9;\n    ${houseWall}\n"],
    ["    if (facade > 5.5) lit = mix(", "    if (facade > 5.5 && !house) lit = mix("],
  ],
  // Which side people drive on, for places that aren't in a country's folder.
  "engine/traffic.ts": [["export const drivesLeft = (id: string) => LEFT.has(id.split(\"/\")[0]);", "export const drivesLeft = (id: string) => LEFT.has(id.startsWith(\"live/\") ? id.split(\"/\")[1] : id.split(\"/\")[0]);"]],
};

/** Applies them to one file. `file` is its path in the OpenCities package, such as engine/view.ts. */
export function hook(file, code) {
  for (const [from, to] of HOOKS[file] ?? []) {
    const at = code.indexOf(from);
    if (at < 0) throw new Error(`OpenCities changed ${file}. This line is gone, so scripts/hooks.mjs needs a look:\n${from}`);
    if (code.indexOf(from, at + 1) >= 0) throw new Error(`${file} now has this line twice, so scripts/hooks.mjs needs a look:\n${from}`);
    code = code.slice(0, at) + to + code.slice(at + from.length);
  }
  return code;
}
