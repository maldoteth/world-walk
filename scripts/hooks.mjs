// The few lines of OpenCities that this app needs to be different. Everything else in it is used exactly as it comes.
// Each one looks for a line in their code. If they change that line, the build stops and says which one, instead of shipping something half working.

const RANK = `
/** Hand-made cities always win over the parts of the world that are made on the spot. Among those, the one someone is deepest in wins. */
export const rankOf = (id: string, deep: number, now = false) => (deep < 0 ? deep : id.startsWith("live/") ? 1 + deep * 12.5 : deep > (now ? 15 : 45) ? 1e6 + deep : deep / 1000);
`;

export const HOOKS = {
  // Other people are drawn into the same scene, so the app needs to reach it.
  "engine/view.ts": [["photos: place.photos, spots: taken,", "photos: place.photos, spots: taken, ...{ fresh: (place as { fresh?: number }).fresh },"],
    ["await explorer({ tunnels: data.hills?.tunnels,", "await explorer({ sheet: data, tunnels: data.hills?.tunnels,"],
    // Traffic lights only where the map has them, see scripts/furnish.mjs.
    ["const [{ explorer }] = await Promise.all(", "Object.assign(city, { lit: (place as { lit?: number[] }).lit });\n        const [{ explorer }] = await Promise.all("],
    ["place, facts, edits, sights: parkSights,", "place, facts, edits, sights: parkSights,\n    stage: { scene: city.scene, camera, renderer, light: city.light, low: zeroOf(data.hills, place), ground: groundAt, skin: city.skin },"],
    // Shaders are made in the background, and slower computers draw fewer dots.
    ['import type { SmallMap } from "./explore/map.ts";', 'import type { SmallMap } from "./explore/map.ts";\nimport { onSharper, ratioNow, smooth } from "world-walk/smooth.ts";'],
    ["  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;", "  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;\n  smooth(renderer);"],
    ["const ratio = Math.min(devicePixelRatio, 2);", "const ratio = ratioNow();"],
    ["  /** The ground's height around a spot, averaged", "  onSharper(renderer, () => resize());\n  /** The ground's height around a spot, averaged"],
    // Everyone who arrives at the same spot would stand inside each other, so each lands a step or two away from it.
    ["start = at ?? own?.at,", "start = [at ?? own?.at].map((s) => { if (!s) return s; const a = Math.random() * 2 * Math.PI, m = (1.2 + Math.random() * 1.8) / 111320; return [s[0] + Math.sin(a) * m, s[1] + (Math.cos(a) * m) / Math.cos((s[0] * Math.PI) / 180)] as [number, number]; })[0],"],
    // The walls of a whole city are measured a few at a time before someone steps in, instead of all in one go.
    ["(every ??= here.flatMap((rows) => solidIn(rows, true)));", "(every ??= here.flatMap(walled));\n  const measured = new WeakMap<Rows, Solid[]>(), walled = (rows: Rows) => { let w = measured.get(rows); if (!w) measured.set(rows, (w = solidIn(rows, true))); return w; };\n  const measure = async () => { let since = performance.now(); for (const rows of here) { walled(rows); if (performance.now() - since > 12) { await breath(); since = performance.now(); } } };"],
    ["streaming ? undefined : complete()]);\n        if (cancelled()) return null;", "streaming ? undefined : complete().then(measure)]);\n        if (cancelled()) return null;"]],
  // A shop's name goes on the board over its window, instead of across the windows of the floor above. See boardAt() in src/house.ts.
  "engine/pick.ts": [["add(p[9], ring, foot + (p[1] ? p[1] / 2 + rise : 0), foot + rise + p[0] / 2); }", "const n = out.length; add(p[9], ring, foot + (p[1] ? p[1] / 2 + rise : 0), foot + rise + p[0] / 2); if (out.length > n) Object.assign(out[n], { look: p[5] }); }"]],
  "engine/explore/shops.ts": [
    ['import type { Solid } from "../pick.ts";', 'import type { Solid } from "../pick.ts";\nimport { boardAt } from "world-walk/house.ts";'],
    ["y: Math.min(world.ground(x + nx, z + nz) + 4.08, solid.high - 0.5)", "y: Math.min(boardAt(solid, world.ground, a, b) ?? world.ground(x + nx, z + nz) + 4.08, solid.high - 0.5)"],
  ],
  "engine/explore/posts.ts": [
    ["stand: (list: Post[]) => void, country = false) {", "stand: (list: Post[]) => void, country = false, lit?: number[]) {"],
    ["signalsNear(roads, x, z, REACH, left)) if (", "signalsNear(roads, x, z, REACH, left)) if (litAt(lit, s.x, s.z) && "],
    ['import type { Post } from "./things.ts";', 'import type { Post } from "./things.ts";\nimport { litAt } from "world-walk/props.ts";'],
  ],
  "engine/explore/index.ts": [
    // A castle on a beach or the top of a hill is far from every road. People land right there.
    ['import { streetNear } from "./street-near.ts";', 'import { streetNear } from "./street-near.ts";\nimport { beside } from "world-walk/spot.ts";'],
    ["type Setting = { tunnels?: Tunnel[];", "type Setting = { sheet?: Parameters<typeof beside>[3]; tunnels?: Tunnel[];"],
    ["export async function explorer({ tunnels = [],", "export async function explorer({ sheet, tunnels = [],"],
    ["const side = exact ? null : streetNear(roads, driving ? motorDecks : decks, px, pz, driving ? { left, facing: yaw } : undefined, walk);", "const found = exact ? null : streetNear(roads, driving ? motorDecks : decks, px, pz, driving ? { left, facing: yaw } : undefined, walk), side = driving ? found : beside(found, px, pz, sheet);"],
    ["things.stand, city.country)", "things.stand, city.country, (city as { lit?: number[] }).lit)"],
    // The same for everything else that is made when someone steps in: one piece in each picture.
    ["roofsNear(street ? [] : city.pieces()), tunnels, pits, deckPaths), streetsNow = city.streets(), net = roadsOf(streetsNow), things = thingsOf(ground, net);", "roofsNear(street ? [] : city.pieces()), tunnels, pits, deckPaths), rest = () => new Promise<void>((r) => setTimeout(r, 0));\n  await rest();\n  const streetsNow = city.streets(), net = roadsOf(streetsNow), things = thingsOf(ground, net);\n  await rest();"],
    ["  pitch = start.rise ?? pitch;", "  await rest();\n  if (closed()) { avatar.dispose(); return null; }\n  let steps = 0;\n  pitch = start.rise ?? pitch;"],
    ["      posts.follow(at.x, at.z, dt);\n", "      if (++steps > 1) posts.follow(at.x, at.z, dt);\n"],
    ["      plates?.follow(", "      if (steps > 3) plates?.follow("],
    ["      shops?.follow(", "      if (steps > 2) shops?.follow("],
  ],
  // Hair is cut out of flat pieces, which needs the see-through parts of its picture.
  "engine/explore/avatar.ts": [["new THREE.MeshLambertMaterial({ map: old.map })", "new THREE.MeshLambertMaterial({ map: old.map, alphaTest: old.alphaTest, side: old.side })"]],
  "engine/area-window.ts": [
    ["/** Distance from the nearest edge, negative outside the square. */", `${RANK}\n/** Distance from the nearest edge, negative outside the square. */`],
    ["const here = inside(area, point);", "const here = rankOf(area.id, inside(area, point), area === now);"],
    ["const incumbent = inside(now, point);", "const incumbent = rankOf(now.id, inside(now, point), true);"],
  ],
  "engine/beside.ts": [
    ["photos: theirPlace.photos,", "photos: theirPlace.photos, ...{ fresh: (theirPlace as { fresh?: number }).fresh },"],
    ['import { type Area, inside, mapFor, within } from "./area-window.ts";', 'import { type Area, inside, mapFor, rankOf, within } from "./area-window.ts";'],
    ["const deep = inside(a, at);", "const deep = rankOf(a.id, inside(a, at), true);"],
    // Finer seams between maps, see src/live/seam.ts.
    ['import * as THREE from "three";\n', 'import * as THREE from "three";\nimport { DOTS, owners } from "world-walk/live/seam.ts";\nimport { around as seen } from "world-walk/behind.ts";\n'],
    ["if (cols * rows <= 512 * 512 &&", "if (cols * rows <= DOTS &&"],
    ["    let since = performance.now();\n    for (let j = 0; j < rows; j++) {", "    let since = performance.now();\n    const owner = owners(cols, (i, j) => drawerOf(areas, latLon(x0 + (i + 0.5) * dx, z0 + (j + 0.5) * dz)));\n    for (let j = 0; j < rows; j++) {"],
    ["who = drawerOf(areas, latLon(x, z));\n        if (who) {", "who = owner(i, j);\n        if (who) {"],
    // Someone near the end of a map also sees the streets on the next one up close, not only its photo.
    ["y: number; stop: () => void };", "y: number; stop: () => void; lay?: (streets: typeof import(\"./explore/streets.ts\").streetsOf) => { follow(x: number, z: number, solids: never[]): void }; laid?: { follow(x: number, z: number, solids: never[]): void } };"],
    // Behind the houses of this map, the next one isn't drawn either. Each map only counts the houses that it draws itself. See src/behind.ts.
    ["      teach(scene, mine);\n      if (!ready", "      teach(scene, mine);\n      seen.owns = ready ? mineAt : null;\n      if (!ready"],
    ["  const over = () => closed || gone();", "  const mineAt = (x: number, z: number) => { const i = Math.floor((x - x0) / dx), j = Math.floor((z - z0) / dz); return i < 0 || j < 0 || i >= cols || j >= rows || !whose[j * cols + i]; };\n  const over = () => closed || gone();"],
    ["        teach(o.city.scene, o.own);\n        o.city.far", "        teach(o.city.scene, o.own);\n        o.city.scene.userData.beside = true;\n        o.city.far"],
    ["- low, stop: coming.stop };", "- low, stop: coming.stop, lay: (streets) => streets(city.scene, data.roads, data.green, city.ground, city.skin, city.country, data.hills?.pits ?? []) };"],
    ["  const over = () => closed || gone();", "  let streetsOf: typeof import(\"./explore/streets.ts\").streetsOf | null | undefined;\n  /** Puddles on the next map mirror only the sky. */\n  const none: never[] = [];\n  const over = () => closed || gone();"],
    ["        if (!o) return;\n        teach(o.city.scene, o.own);", "        if (!o) return;\n        if (street && owned[i].distanceToPoint(new THREE.Vector3(look.x, 0, look.z)) < 280) {\n          if (streetsOf === undefined) { streetsOf = null; import(\"./explore/streets.ts\").then((m) => { streetsOf = m.streetsOf; wake(); }, () => { streetsOf = undefined; }); }\n          if (streetsOf) (o.laid ??= o.lay!(streetsOf)).follow(neighborX(look.x, o.x, place.center[0], near[i].center[0]), look.z - o.z, none);\n        }\n        teach(o.city.scene, o.own);"],
  ],
  "engine/facades.ts": [["export const BAY = [3.4, 1.9, 4.2, 2.8, 3, 3];", 'import { SACRED } from "world-walk/fronts.ts";\nexport const BAY: number[] = Object.assign([3.4, 1.9, 4.2, 2.8, 3, 3], { [SACRED]: 3 });']],
  // Their number 5 is a wall that glows after dark. Ours was a house already, so theirs becomes 10 here.
  "engine/data.ts": [["separate: 4, lit: 5 };", "separate: 4, lit: 10 };"]],
  // British houses: brick, render and flint, sash windows, doors, shopfronts and tiled roofs. See src/house.ts.
  "engine/parts.ts": [
    ['import { FACADE } from "./shaders.ts";', 'import { FACADE } from "./shaders.ts";\nimport { walled } from "world-walk/behind.ts";\nimport { SACRED } from "world-walk/fronts.ts";\nimport { FACED, HOUSE, houseWalls, plotOf } from "world-walk/house.ts";'],
    ["const LOOKS = [null, FACADE.glass, FACADE.ribbon, FACADE.plain, FACADE.punched, FACADE.lit];", "const LOOKS = [null, FACADE.glass, FACADE.ribbon, FACADE.plain, FACADE.punched, HOUSE, HOUSE, SACRED, null, null, FACADE.lit];"],
    // Churches, barns and garages have no rows of house windows, but the same bricks and flints. Offices, schools and sheds have their own.
    ["  const tops = new Map<number, number>();", "  const ours = parts.some((p) => p[5] === 5 || p[5] === 6 || p[5] >= FACED), walls: number[] = [], tops = new Map<number, number>();"],
    ["  return all.done();\n", "  return walled(all.done(), walls);\n"],
    ["const facade = LOOKS[look] ?? likely;", "const quiet = ours && look === 3, big = ours && look === 4, facade = quiet || big || look >= FACED ? HOUSE : LOOKS[look] ?? likely;"],
    // A tall spire is a roof, not a wall with windows.
    ["&& facade !== FACADE.plain;\n      const side", "&& facade !== FACADE.plain && !quiet;\n      const side"],
    ["const about = [(group * 7.31) % 97,", "const about = [((group + plotOf(look) * 0.618) * 7.31) % 97,"],
    ["    let bays = single ?", "    // Every wall that stands on the ground hides what is behind it.\n    if (!base) outline.forEach((a, i) => { const b = outline[(i + 1) % outline.length]; walls.push(a.x, -a.y, b.x, -b.y, Math.min(upTo(a), upTo(b)) + foot); });\n    if (facade === HOUSE) { houseWalls(outline, upTo, { eaves, base, foot, look, quiet, big, ground, about, paint: wallPaint, put }); continue; }\n    let bays = single ?"],
  ],
  // A warmer sun and cooler shade in the afternoon, when everyone arrives.
  "engine/light.ts": [["beam: [1.0, 0.91, 0.76], shade: [1, 1, 1], ground: [1, 1, 1]", "beam: [1.22, 0.99, 0.68], shade: [0.95, 1.0, 1.10], ground: [1.12, 1.045, 0.93]"]],
  "engine/shaders.ts": [
    // Air that softens the far end of a street. See src/air.ts.
    ["vec3 haze(vec3 c, float d) { return mix(c, uHorizon, smoothstep(uFar * 0.32, uFar * 1.25, d)); }", "${air}"],
    ["haze(lit, vDist) + lamps", "haze(lit, vDist, vPos) + lamps"],
    ["    #ifdef EDGE\n    c = mix(c, uHorizon, smoothstep(EDGE * 0.68, EDGE * 0.98, max(abs(vPos.x), abs(vPos.z))));\n    #endif\n    gl_FragColor = vec4(haze(c, vDist), 1.0);", "    #ifdef EDGE\n    c = mix(c, uHorizon, smoothstep(EDGE * 0.68, EDGE * 0.98, max(abs(vPos.x), abs(vPos.z))));\n    #endif\n    gl_FragColor = vec4(haze(c, vDist, vPos), 1.0);"],
    ["    c += street * uNight * vec3(0.30, 0.17, 0.07);\n    #endif\n    gl_FragColor = vec4(haze(c, vDist), 1.0);", "    c += street * uNight * vec3(0.30, 0.17, 0.07);\n    #endif\n    gl_FragColor = vec4(haze(c, vDist, vPos), 1.0);"],
    ["    return haze(c, vDist);", "    return haze(c, vDist, vPos);"],
    ["vec4(haze(c, vDist), 1.0 - smoothstep(210.0, 270.0, vDist))", "vec4(haze(c, vDist, vPos), 1.0 - smoothstep(210.0, 270.0, vDist))"],
    // Water with waves that mirror the sky, in place of pale ovals. See src/water.ts.
    ["  vec3 mirrored(vec3 c, vec3 at, float far) {\n    float low = 1.0 - clamp(normalize(cameraPosition - at).y, 0.0, 1.0);\n    return mix(c, uHorizon, smoothstep(150.0, 2200.0, far) * 0.55 * low * low * low * low);\n  }\n", "  ${seaTools}\n"],
    ["      float w = sin(vPos.x * 0.055 + uTime * 0.5) * sin(vPos.z * 0.11 - uTime * 0.7) + 0.6 * sin(vPos.x * 0.021 - vPos.z * 0.05 + uTime * 0.35);\n      float fade = 1.0 - smoothstep(300.0, 1400.0, vDist);\n      c += vec3(0.32, 0.33, 0.32) * smoothstep(0.75, 1.5, w) * 0.4 * fade;\n", ""],
    ["/** Late afternoon light, shared by every city. */", 'import { air } from "world-walk/air.ts";\nimport { CAR } from "world-walk/cars.ts";\nimport { seaTools } from "world-walk/water.ts";\nimport { houseRoof, houseTools, houseWall } from "world-walk/house.ts";\nimport { treeAside, treeFacing, treeGreen } from "world-walk/trees.ts";\nimport { bare, fronts } from "world-walk/fronts.ts";\nimport { groundNear, groundTools } from "world-walk/ground.ts";\nimport { curb, paint, paving, streetTools, tarmac } from "world-walk/street.ts";\n\n/** Late afternoon light, shared by every city. */'],
    ["  // How much of a pixel this wide falls between a and b in each repeat.", "  ${houseTools}\n  // How much of a pixel this wide falls between a and b in each repeat."],
    ["    bool roof = vWall.y < 0.0;\n    // The back of a parapet", "    bool roof = vWall.y < 0.0, house = facade > 6.5;\n    // The back of a parapet"],
    ["      // Weathering, which fades before it could shimmer.", "      #ifndef LIGHT\n      ${houseRoof}\n      #endif\n      // Weathering, which fades before it could shimmer."],
    ["    } else if (inner) paint *= 0.9;\n", "    } else if (inner) paint *= 0.9;\n    #ifndef LIGHT\n    ${houseWall}\n    #endif\n"],
    ["  #ifdef MODEL\n  #define ROOF 0.25\n  #else\n  #define ROOF 0.9\n  #endif\n", "  uniform float uModel;\n  #define ROOF (0.9 - 0.65 * uModel)\n"],
    // The rest of the world up close: window frames, shutters, doors and shopfronts. See src/fronts.ts.
    ["      // A cap along the top, with its shadow just below.\n", "      #ifndef LIGHT\n      ${fronts}\n      #endif\n      // A cap along the top, with its shadow just below.\n"],
    ["      if (facade < 4.5) paint *= 1.0 - 0.3 * band(vWall.y / 0.6, 0.0, 0.45, w);\n", "      if (facade < 4.5) paint *= 1.0 - 0.3 * band(vWall.y / 0.6, 0.0, 0.45, w);\n      #ifndef LIGHT\n      ${bare}\n      #endif\n"],
    ["    if (facade > 5.5) lit = mix(", "    if (facade > 5.5 && !house) lit = mix("],
    ["      c = vec3(0.245, 0.250, 0.262) * (1.0 + 0.22 * grain);\n", "      ${tarmac}\n"],
    ["      // Dashes between lanes, which stop before a crossing.\n", "      ${paint}\n      // Dashes between lanes, which stop before a crossing.\n"],
    ["      vec2 slab = vec2(off - half_, along) / 1.8;\n", "      vec2 slab = vec2(off - half_, along) / 1.8;\n      ${paving}\n"],
    ["within(off - half_, 0.0, 0.32));\n    } else {", "within(off - half_, 0.0, ${curb}));\n    } else {"],
    ["  // 1 between a and b, with edges one pixel soft.\n", "  ${streetTools}\n  // 1 between a and b, with edges one pixel soft.\n"],
    ["  attribute vec4 aRoad; attribute vec3 aLie;", "  attribute vec4 aRoad; attribute float aGive; varying float vGive; attribute vec3 aLie;"],
    ["    vRoad = aRoad; vLie = aLie;", "    vRoad = aRoad; vGive = aGive; vLie = aLie;"],
    ["  uniform float uWalk; uniform float uStorm;\n  varying vec4 vRoad;", "  uniform float uWalk; uniform float uStorm; varying float vGive;\n  varying vec4 vRoad;"],
    // Cars from close by. See src/cars.ts.
    ["varying float vDist; varying vec3 vAt;\n  void main() {\n    vColor = instanceColor; vAt = position;", "varying float vDist; varying vec3 vAt; varying vec3 vFrom;\n  void main() {\n    vColor = instanceColor; vAt = position; vFrom = (modelMatrix * instanceMatrix * vec4(position, 1.0)).xyz - cameraPosition;"],
    ["varying float vDist; varying vec3 vAt;\n  void main() {\n    // Dark glass", "varying float vDist; varying vec3 vAt; varying vec3 vFrom; uniform vec3 uSky, uMid;\n  void main() {\n    #ifdef CLOSE\n    {\n    ${CAR}\n    }\n    #endif\n    // Dark glass"],
    // Zebra stripes at every corner are not a thing in Britain.
    ["      if (half_ >= 3.0) {\n        line = max(line, within(free, 1.0, 4.0)", "      #ifndef BRITISH\n      if (half_ >= 3.0) {\n        line = max(line, within(free, 1.0, 4.0)"],
    ["        line = max(line, within(free, 5.2, 5.6) * step(off, half_ - 0.4));\n      }\n", "        line = max(line, within(free, 5.2, 5.6) * step(off, half_ - 0.4));\n      }\n      #endif\n"],
    ["  #ifdef ROCK\n  uniform vec3 uRock;\n  #endif\n", "  #ifdef ROCK\n  uniform vec3 uRock;\n  #endif\n  #ifndef CLIFFS\n  ${groundTools}\n  #endif\n"],
    ["    real *= 1.0 + 0.07 * grain * (1.0 - smoothstep(150.0, 420.0, vDist));\n    #else\n    float wild = 1.0;", "    real *= 1.0 + 0.07 * grain * (1.0 - smoothstep(150.0, 420.0, vDist));\n    ${groundNear}\n    #else\n    float wild = 1.0;"],
    ["  uniform float uSimple;\n  varying float vSpray;\n", "  uniform float uSimple; uniform vec4 uAround; attribute vec3 aCard;\n  varying float vSpray;\n"],
    ["    plant(p, vec3(0.0), normal, aLeaf);\n", "    plant(p, vec3(0.0), normal, aLeaf);\n    ${treeFacing}\n    ${treeAside}\n"],
    ["    vec3 green = mix(vec3(0.22, 0.28, 0.15), vec3(0.34, 0.37, 0.21), vSeed);", "    ${treeGreen}"],
  ],
  // Far simpler trees across town, because our towns have every real tree. The leaves up close are the way OpenCities draws them. See src/trees.ts.
  "engine/detail.ts": [
    ['import { aside } from "./aside.ts";', 'import { aside } from "./aside.ts";\nimport { boughs, broad, farTrees, mixed, patched, thin, type Wood } from "world-walk/trees.ts";'],
    // Britain's roads are gray, and its aerial photos show them the color of sand.
    ["uPhoto: ready, uTown:", "uPhoto: ready, uGray: { value: base.includes(\"/gb/\") ? 1 : 0 }, uFresh: { value: fresh }, uTown:"],
    // How much green the photo has lost. See scripts/greens.mjs.
    ["first, scenery, town = 1", "first, scenery, fresh = 0, town = 1"],
    ["}: Extras & { town?: number", "}: Extras & { fresh?: number; town?: number"],
    ["const cells = new Set<Cell>();", "const cells = new Set<Cell>(), around = { value: new THREE.Vector4() };\n  let wood: ReturnType<typeof boughs> | undefined;"],
    // Broad trees are ours. Palms, conifers and the other shapes that OpenCities knows are drawn its way, by the same material.
    ["const g = treeGeometry(fine, shape);", "const mine = !conifers && broad(shape), g = mine ? (ours ??= farTrees())[fine ? 0 : 1] : treeGeometry(fine, Math.abs(shape));\n    g.userData.mine = mine;"],
    ["const made = new Map<string, THREE.BufferGeometry>(), usual", "let ours: THREE.BufferGeometry[] | undefined;\n  const made = new Map<string, THREE.BufferGeometry>(), usual"],
    ["const key = `${fine},${shape}`,", "const key = `${fine},${!conifers && broad(shape) ? USUAL : shape}`,"],
    ["put(far, model(false, shape ? ROUND : usual), i);", "put(far, model(false, !conifers && !broad(shape) ? -ROUND : shape ? ROUND : usual), i);"],
    ["materials: [0, 1].map((simple) =>", "materials: [0, 1, 0].map((simple, i) =>"],
    ["uWalker: grove.uWalker, uSimple: { value: simple } } })) };", "uWalker: grove.uWalker, uSimple: { value: simple }, uAround: around }, side: i === 2 ? THREE.DoubleSide : THREE.FrontSide })) };\n      if (!conifers) wood = boughs(scene, brush.materials[2], around, small);\n      if (wood) owned.push(wood);"],
    ['for (const name of ["position", "normal", "aLeaf"]) g.setAttribute(', 'for (const name of ["position", "normal", "aLeaf", "aCard"]) if (model.attributes[name]) g.setAttribute('],
    // Sides share their corners, and each square knows how high its trees reach. See src/trees.ts and src/behind.ts.
    ["        g.setAttribute(\"aTree\", spots);\n", "        if (model.index) g.setIndex(model.index);\n        g.setAttribute(\"aTree\", spots);\n"],
    ["g.userData.leaves = leavesOf(g);", "g.userData.leaves = g.userData.crown ?? leavesOf(g);"],
    ["        m.userData.crown = model.userData.leaves;\n", "        m.userData.crown = model.userData.leaves;\n        m.userData.veiled = true;\n        patched(m, CELL);\n"],
    ["const m = new THREE.Mesh(g, materials[simple]);", "const m = new THREE.Mesh(g, materials[model.userData.mine ? 2 : simple]);\n        if (model.userData.mine && !simple) wooded = wood?.add({ middle: new THREE.Vector3(cx, middle, cz), spots: spots.array as Float32Array, under: feet.array as Float32Array });"],
    ["      const [near, far] = shapes.sort(spots, under)", "      let wooded: Wood | undefined;\n      const [near, far] = shapes.sort(spots, under)"],
    ["near, far, shadow };", "near, far, shadow, wood: wooded };"],
    ["shadow: THREE.Mesh[] };", "shadow: THREE.Mesh[]; wood?: Wood };"],
    ["yield grow(key, numbers);", "{ mixed(numbers); yield grow(key, numbers); }"],
    ["for (const m of c.near) m.visible = close;\n", "for (const m of c.near) m.visible = close;\n        for (const m of c.far) thin(m.geometry, away);\n"],
    ["cells.delete(c);", "cells.delete(c);\n        if (c.wood) wood?.remove(c.wood);"],
    ["streaming?.follow(eye, target, distance);", "streaming?.follow(eye, target, distance);\n      wood?.follow(eye, target);"],
    // Someone standing in the street sees less far between the houses than someone in the air.
    [": small ? [700, 3000, 1500] : [1300, 5200, 3000];", ": small ? [700, 3000, 1500] : eye.y - ground(eye.x, eye.z) < 60 ? [600, 5200, 1000] : [900, 5200, 3000];"],
  ],
  // No pavement beside country lanes. See src/street.ts.
  "engine/explore/streets.ts": [
    ['import * as THREE from "three";\n', 'import * as THREE from "three";\nimport { beside, lane } from "world-walk/street.ts";\n'],
    ["if (layer === 1 && !country && !inPark(", "if (layer === 1 && !country && !lane(w) && !inPark("],
    ["fill.road.push(x, 0, 0, y);", "fill.road.push(x, 0, 0, y); fill.give.push(0);"],
    ["w / 2 + (w >= 9 ? 7 : 4)", "w / 2 + beside(w)"],
    // Lines stop at every junction of real streets, also where all of them are narrow, and only the street that ends there gives way.
    ["{ n: number; half: number }>()", "{ n: number; half: number; through?: boolean }>()"],
    ["    a.n += i === 0 || i === l.length - 2 ? 1 : 2; a.half", "    const ends = i === 0 || i === l.length - 2;\n    if (w > 3.9) { a.n += ends ? 1 : 2; if (!ends) a.through = true; }\n    a.half"],
    ["const meets: [number, number][] = [], points", "const meets: [number, number, number][] = [], points"],
    ["if (a && a.n > 2 && a.half >= 3 && !country) meets.push([s, a.half]);", "if (a && a.n > 2 && a.half >= 2 && !country) meets.push([s, a.half, w > 3.9 && (w / 2 < a.half - 0.4 || (a.through && (i === 0 || i === line.length - 1))) ? 1 : 0]);"],
    ["road: [] as number[], lie", "road: [] as number[], give: [] as number[], lie"],
    ["const free = meets.reduce((m, [j, h]) => Math.min(m, Math.abs(at - j) - h), 99), start", "const near = meets.reduce((m, q) => (Math.abs(at - q[0]) - q[1] < Math.abs(at - m[0]) - m[1] ? q : m), [at + 99, 0, 0] as [number, number, number]), free = Math.abs(at - near[0]) - near[1], start"],
    ["into.road.push(u * half, free, w / 2, at);", "into.road.push(u * half, free, w / 2, at); into.give.push(near[2]);"],
    ['.setAttribute("aRoad", new THREE.Float32BufferAttribute(sets[i].road, 4))', '.setAttribute("aRoad", new THREE.Float32BufferAttribute(sets[i].road, 4)).setAttribute("aGive", new THREE.Float32BufferAttribute(sets[i].give, 1))'],
  ],
  // Someone in the street sees the cars around them, not the hundreds behind the houses.
  "engine/build.ts": [
    ["  const sun = { ...light.uniforms, uFar,", "  const sun = { ...light.uniforms, uWaves: { value: waves() }, uClock: time, uCloudy: storm, uFar,"],
    ["uWater: { value: water }, uTime: time }", "uWater: { value: water }, uTime: time, uWaves: { value: waves() }, uClock: time, uCloudy: storm }"],
    // Tarmac, paving and road paint as they are in Britain. See src/street.ts.
    // Cars are drawn after the street, or the shadow under them hides the tarmac.
    ["close(on: boolean) { real = on;", "close(on: boolean) { real = on; traffic.renderOrder = on ? 6 : 0;"],
    ["streets: () => [...streets, ...data.roads.filter((r) => !busy(r))]", "streets: () => data.roads"],
    ["skin: { defines: extra.defines, uniforms: { uTime: time, ...extra.uniforms, ...sun } },", "skin: localSkin({ defines: extra.defines, uniforms: { uTime: time, ...extra.uniforms, ...sun } }, extras.base),"],
    ['import { type Car', 'import { ahead } from "world-walk/ahead.ts";\nimport { around, walled } from "world-walk/behind.ts";\nimport { BITE, oneShape } from "world-walk/bites.ts";\nimport { FROM_ABOVE, farCar, nearCar, PAINTS, sizeOf } from "world-walk/cars.ts";\nimport { oneWall, sameLamps } from "world-walk/smooth.ts";\nimport { waves } from "world-walk/water.ts";\nimport { localSkin } from "world-walk/street.ts";\nimport { type Car'],
    // Cars that look like cars from the air too. See src/cars.ts.
    ["const body: THREE.BufferGeometry = new THREE.BoxGeometry(3.8, 3, 9).translate(0, 1.6, 0);", "const body: THREE.BufferGeometry = farCar();"],
    ["const near = { body: carGeometry(), paint: new THREE.ShaderMaterial({ defines: { CLOSE: 1 },", "const near = { body: nearCar(), paint: new THREE.ShaderMaterial({ transparent: true, defines: { CLOSE: 1 },"],
    ["seat.scale.setScalar(real ? 0.5 : 1);", "if (real) seat.scale.set(...sizeOf(i)); else seat.scale.setScalar(FROM_ABOVE);"],
    ['const paints = ["#f1f1ef", "#34363c", "#b8bcc3", "#8f2f28", "#3a557f"]', "const paints = PAINTS"],
    // Where the walls stand, so that nothing behind them has to be drawn. See src/behind.ts.
    ["  let foot = 0;\n", "  let foot = 0;\n  const walls: number[] = [];\n"],
    ["      wall(a.x, -a.y, b.x, -b.y, 0, h,", "      walls.push(a.x, -a.y, b.x, -b.y, h + foot);\n      wall(a.x, -a.y, b.x, -b.y, 0, h,"],
    ["  return all.done();\n}\n\nexport function flatGeometry(", "  return walled(all.done(), walls);\n}\n\nexport function flatGeometry("],
    // Only the wall in front is painted. See src/ahead.ts.
    ["      solid.renderOrder = 10;\n", "      ahead(solid);\n"],
    // One program for every wall, because a laptop needs seconds to make each. What stood apart is now a number, and a wall that fades in uses the same one.
    ["new THREE.ShaderMaterial({ defines: { ...defines, ...extra.defines }, vertexShader: buildingVertex", "oneWall({ defines: { PAINT: 1, ...extra.defines }, vertexShader: buildingVertex"],
    ["uniforms: { ...lit, ...extra.uniforms, uShow: show }, side: THREE.DoubleSide, transparent: show.value < 1 });", "uniforms: { ...lit, ...extra.uniforms, uShow: show, uModel: { value: defines.MODEL ?? 0 } }, side: THREE.DoubleSide, transparent: show.value < 1 });"],
    ["  const scene = new THREE.Scene();\n", "  const scene = sameLamps(new THREE.Scene());\n"],
    // Smaller bites, so a town that arrives while someone walks doesn't stop them.
    ["  const inTurn = (parts: Part[]) => {\n", "  const inTurn = (parts: Part[], most = 600) => {\n"],
    ["      to = Math.min(from + 1500, parts.length);\n", "      to = Math.min(from + most, parts.length);\n"],
    // Shaped a few houses at a time, then joined. See src/bites.ts.
    ["    for (const some of inTurn(sections)) step(() => partGeometry(some, known, ground, look.glass), { PAINT: 1 });\n", "    for (const some of inTurn(sections)) {\n      const done: THREE.BufferGeometry[] = [];\n      for (const few of inTurn(some, BITE)) steps.push(() => done.push(partGeometry(few, known, ground, look.glass)));\n      step(() => (done.length ? oneShape(done.splice(0)) : partGeometry(some, known, ground, look.glass)), { PAINT: 1 });\n    }\n"],
    ["    moveCars(cars, dt, rules, lanes, gates);\n    cars.forEach((c, i) => {\n", "    moveCars(cars, dt, rules, lanes, gates);\n    let seen = 0;\n    turn++;\n    cars.forEach((c, i) => {\n      // Out of sight, so now and then is often enough.\n      if (real && apart[i] > 700 && (turn + i) % 16) return;\n"],
    ["  const drive = (dt: number) => {\n", "  const apart = new Float32Array(cars.length);\n  let turn = 0;\n  const drive = (dt: number) => {\n"],
    ["      traffic.setMatrixAt(i, seat.matrix);\n", "      apart[i] = Math.hypot(x - sky.position.x, z - sky.position.z);\n      if (!real || (apart[i] < 600 && !around.hidesTree(x - sky.position.x, z - sky.position.z, seat.position.y + 2.5 - sky.position.y, 4))) { traffic.setMatrixAt(seen, seat.matrix); traffic.setColorAt(seen++, paints[i % paints.length]); }\n"],
    ["    traffic.instanceMatrix.needsUpdate = true;\n  };", "    traffic.count = seen;\n    traffic.instanceMatrix.needsUpdate = true;\n    if (traffic.instanceColor) traffic.instanceColor.needsUpdate = true;\n  };"],
  ],
  // The ground is drawn in pieces, so the ones behind the person cost nothing.
  "engine/hills.ts": [
    ["const mesh = patches?.mesh ?? new THREE.Mesh(grid.exact({ x0: 0, z0: 0, x1: across - 1, z1: across - 1 }), material);", "const mesh = patches?.mesh ?? inPieces(across - 1, (bounds) => new THREE.Mesh(grid.exact(bounds, true), material));"],
    ["    mesh.renderOrder = 5;\n    mesh.frustumCulled = false;\n", "    for (const piece of mesh.children) piece.renderOrder = 5;\n"],
    // The country around the map too.
    ["    mesh,\n    load(url: string", "    mesh: inSquares(mesh),\n    load(url: string"],
    ['import { PATCH_CELLS, terrainGrid, terrainPatches } from "./terrain.ts";', 'import { PATCH_CELLS, terrainGrid, terrainPatches } from "./terrain.ts";\nimport { inPieces, inSquares } from "world-walk/ground.ts";'],
  ],
  // Which side people drive on, for places that aren't in a country's folder.
  // A main road is one road for its traffic, also where the walk beside it changes.
  "engine/traffic.ts": [["roads[i][0] !== width", "Math.floor(roads[i][0]) !== Math.floor(width)"], ["export const drivesLeft = (id: string) => LEFT.has(id.split(\"/\")[0]);", "export const drivesLeft = (id: string) => LEFT.has(id.startsWith(\"live/\") ? id.split(\"/\")[1] : id.split(\"/\")[0]);"]],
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
