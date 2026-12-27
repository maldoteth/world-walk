import type * as THREE from "three";
import type { Ground } from "opencities/engine/hills.ts";

/** Facade number of a British house. OpenCities uses 0 to 6, and has room for one more. */
export const HOUSE = 7;
/** From this much floor, in square meters, and up to this height, a big building is a shed: a supermarket, a warehouse or a sports hall. */
const HALL = 2200, LOW = 11.5;
/** Added to the bay along a wall, to say what kind of wall it is. */
const GABLE = 1000, SHOP = 2000, BLANK = 3000, QUIET = 4000, OFFICE = 5000, SHED = 6000, PLAIN = 7000;
/** The same, where scripts/fronts.mjs found the street: the front under its eaves, a front with a pointed top, the back, and a side. */
const FRONT = 8000, PEAK = 9000, BACK = 10000, SIDE = 11000;
/** Added to those for walls that are covered: 1 with hanging tiles, 2 with an oak frame, 3 with painted boards. */
const FINISH = 4000;
/** Looks from here up say where the front is. See facing() in scripts/fronts.mjs. */
export const FACED = 64;
/** A number for each house in a row, so neighbors don't get the same windows and bricks. */
export const plotOf = (look: number) => (look >= FACED ? Math.floor(look / FACED) - 1 : 0);
/** Meters between windows. */
const BAY = 2.5;

type Spot = readonly [x: number, y: number, up: number];
type Put = (spot: Spot, normal: number[], along: number, up: number, color: number[]) => void;

/** The walls of one house. Each says how far it is from its own bit of pavement, so doors stand on the ground on a slope too. */
export function houseWalls(outline: THREE.Vector2[], upTo: (p: THREE.Vector2) => number, { eaves, base, foot, look, quiet, big, ground, about, paint, put }: { eaves: number; base: number; foot: number; look: number; quiet: boolean; big: boolean; ground: Ground; about: number[]; paint: number[]; put: Put }) {
  const floor = big ? Math.abs(outline.reduce((sum, a, i) => { const b = outline[(i + 1) % outline.length]; return sum + a.x * b.y - b.x * a.y; }, 0) / 2) : 0;
  const faced = look >= FACED, shop = faced ? look % 2 === 1 : look === 6, corner = faced && (look & 2) > 0, front = faced && (look & 4) > 0 ? outline[1].clone().sub(outline[0]).normalize() : null;
  outline.forEach((a, i) => {
    const b = outline[(i + 1) % outline.length], len = a.distanceTo(b);
    if (len < 0.01) return;
    const n = [(b.y - a.y) / len, 0, (b.x - a.x) / len], ha = upTo(a), hb = upTo(b);
    const g = ground((a.x + b.x) / 2, -(a.y + b.y) / 2) - foot;
    // A wall that ends under a roof's sloping side is pointed. One that is about level is a front or back like any other, up to its own top.
    const level = len > 7 && Math.abs(ha - hb) < 0.12 * len, top = level ? Math.max(eaves, Math.min(ha, hb)) : eaves, pointed = !level && Math.max(ha, hb) > eaves + 0.3;
    const kind: number = quiet ? QUIET : big ? (len < 1.7 ? PLAIN : floor > HALL && eaves - g < LOW ? SHED : OFFICE) : len < 1.7 || base ? BLANK : shop && len > 3 ? SHOP : pointed ? GABLE : 0;
    let from = kind + ((i * 40) % 800), to = from + Math.max(1, Math.round(len / BAY));
    if (faced && kind < BLANK) {
      // 1 along the front, -1 along the back.
      const same = front ? ((b.x - a.x) * front.x + (b.y - a.y) * front.y) / len : -1, street = front !== null && (same > 0.94 || (corner && same > -0.5));
      const own = Math.abs(Math.sin(a.x * 12.9898 + a.y * 78.233) * 43758.5453) % 1, bays = to - from;
      if (street && shop && len > 3) { from = SHOP + 40 * (1 + Math.floor(own * 18)); to = from + 2 * Math.max(1, Math.round(len / 5)); }
      else {
        // The front door is in the bay whose number divides by 40.
        from = (street ? (pointed ? PEAK : FRONT) : pointed ? GABLE : same < -0.5 ? BACK : SIDE) + (street ? FINISH * ((look >> 4) & 3) : 0) + 40 * (1 + Math.floor(own * 18)) + (street && same > 0.94 && (look & 8) > 0 ? -Math.floor(((own * 97) % 1) * bays) : 1);
        to = from + bays;
      }
    }
    about[3] = top - g;
    for (const [p, up, u] of [[a, base, from], [b, base, to], [b, hb, to], [a, base, from], [b, hb, to], [a, ha, from]] as const) put([p.x, p.y, up], n, u, Math.max(0.01, up - g + 10), paint);
  });
}

/** The middle of the name board over a shop window, where its sign belongs. Null for walls that aren't one of our houses. */
export const boardAt = (wall: object, ground: Ground, a: THREE.Vector2, b: THREE.Vector2) => (((wall as { look?: number }).look ?? 0) >= FACED ? ground((a.x + b.x) / 2, -(a.y + b.y) / 2) + 2.79 : null);

/** Shared by walls and roofs. */
export const houseTools = /* glsl */ `
  // Both are short on purpose. The card writes them out dozens of times, and a laptop needs seconds to make the whole program.
  float grain(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    vec4 h = fract(sin(dot(i, vec2(12.9898, 78.233)) + vec4(652.5387, 665.5285, 730.7717, 743.7615)) * 43758.5453); vec2 m = mix(h.xz, h.yw, f.x); return mix(m.x, m.y, f.y); }
  // 1 between two edges, with an edge as wide as a pixel.
  float gate(float x, float a, float b, float w) { return clamp(min(x - a, b - x) / w + 0.5, 0.0, 1.0); }

  // A room behind the glass, found by following the eye into it: a shop with shelves, one with clothes, or a cafe. Nobody recorded what is inside, so it is only what such a shop usually looks like.
  vec3 shopInside(vec3 from, vec3 ray, float tone, float one, float fine, bool door) {
    float deep = 3.2 + 2.6 * hash(vec3(one, tone, 3.0)), wide = 2.42;
    vec3 far = vec3((ray.x > 0.0 ? wide - from.x : -wide - from.x) / (ray.x > 0.0 ? max(ray.x, 0.001) : min(ray.x, -0.001)), (ray.y > 0.0 ? 2.95 - from.y : 0.05 - from.y) / (ray.y > 0.0 ? max(ray.y, 0.001) : min(ray.y, -0.001)), deep / max(ray.z, 0.001));
    float t = min(far.x, min(far.y, far.z));
    vec3 at = from + ray * t, wall = tone < 0.34 ? vec3(0.62, 0.58, 0.52) : tone < 0.67 ? vec3(0.68, 0.67, 0.65) : vec3(0.46, 0.33, 0.24), c;
    bool cafe = tone >= 0.67, clothes = tone >= 0.34 && !cafe;
    if (t == far.y) {
      vec2 tile = at.xz / vec2(1.6, 1.3);
      // Panels of light in the ceiling, and a floor that shines a little beneath them.
      float panel = smoothstep(0.30, 0.24, abs(fract(tile.x) - 0.5)) * smoothstep(0.22, 0.16, abs(fract(tile.y) - 0.5));
      c = ray.y > 0.0 ? mix(vec3(0.66, 0.65, 0.62), vec3(1.25, 1.18, 1.02), panel) : (cafe ? vec3(0.34, 0.23, 0.15) : vec3(0.42, 0.40, 0.37)) * (0.9 + 0.35 * panel);
    } else {
      float x = t == far.z ? at.x : at.z + 7.0, row = floor(at.y / 0.42), high = fract(at.y / 0.42);
      c = wall;
      if (at.y < 2.1 && (!cafe || t == far.z)) {
        float step_ = clothes ? 0.09 : 0.16, k = floor(x / step_ + 0.37 * row), a = hash(vec3(k, row, one)), b = hash(vec3(k, row, one + 5.0));
        vec3 thing = mix(vec3(0.20 + 0.6 * a, 0.22 + 0.45 * b, 0.24 + 0.4 * fract(a * 7.3)), vec3(0.52, 0.47, 0.40), 0.35);
        if (clothes) { row = floor(at.y / 1.02); high = fract(at.y / 1.02); a = hash(vec3(k, row, one)); thing = mix(vec3(0.16, 0.17, 0.21), vec3(0.72, 0.66, 0.60), a) * mix(vec3(1.0), vec3(1.0, 0.72, 0.66), step(0.8, fract(a * 13.0))); }
        float tall = clothes ? 0.55 + 0.25 * a : 0.45 + 0.4 * a, there = step(high, tall) * step(0.06, high) * step(0.10, hash(vec3(k, row, one + 9.0)));
        c = mix(wall * 0.72, mix(thing, vec3(0.44, 0.40, 0.35), 1.0 - fine), there);
        if (high < 0.06) c = vec3(0.78, 0.74, 0.68);
      }
    }
    // Lamps are near the ceiling, so it gets darker toward the back.
    c *= (0.86 - 0.075 * at.z) * (0.72 + 0.16 * at.y);
    if (cafe) {
      // Lamps that hang over the tables.
      vec3 hang = from + ray * (1.7 / max(ray.z, 0.001));
      vec2 q = vec2((fract(hang.x / 1.2) - 0.5) * 1.2, hang.y - 2.05);
      if (abs(hang.x) < wide && t * ray.z > 1.7) { c = mix(c, vec3(1.35, 1.02, 0.62), smoothstep(0.13, 0.09, length(q * vec2(1.0, 1.5)))); c = mix(c, vec3(0.08), step(abs(q.x), 0.012) * step(0.05, q.y)); c += vec3(0.30, 0.19, 0.08) * exp(-3.5 * length(q)); }
    }
    // What stands in the window: boxes and signs, dressed figures, or tables with chairs.
    vec3 show = from + ray * (0.55 / max(ray.z, 0.001));
    if (!door && abs(show.x) < wide && t * ray.z > 0.55) {
      float apart = cafe ? 1.6 : clothes ? 0.95 : 0.62, k = floor(show.x / apart), x = (fract(show.x / apart) - 0.5) * apart, a = hash(vec3(k, one, 31.0)), b = hash(vec3(k, one, 37.0));
      vec3 tint = mix(vec3(0.16 + 0.7 * a, 0.18 + 0.5 * b, 0.22 + 0.45 * fract(a * 9.1)), vec3(0.55, 0.50, 0.44), 0.25);
      float stands = 0.0;
      if (clothes) {
        // Head, shoulders, waist and legs.
        float y = show.y - 0.62, body = y < 0.72 ? 0.10 + 0.03 * smoothstep(0.0, 0.7, y) : y < 0.95 ? 0.13 : y < 1.22 ? 0.13 + 0.07 * smoothstep(0.95, 1.2, y) : 0.05;
        stands = a > 0.25 ? max(step(abs(x), body) * step(0.0, y) * step(y, 1.30), step(length(vec2(x, y - 1.42) * vec2(1.2, 1.0)), 0.11)) : 0.0;
        tint = y > 1.27 ? vec3(0.74, 0.70, 0.66) : y < 0.72 ? tint * 0.4 : tint;
      } else if (cafe) {
        stands = max(step(abs(x), 0.36) * step(abs(show.y - 0.76), 0.02), max(step(abs(x), 0.025) * step(show.y, 0.75), step(abs(abs(x) - 0.55), 0.17) * step(abs(show.y - 0.47), 0.02) + step(abs(abs(x) - 0.71), 0.02) * step(show.y, 0.92)));
        tint = vec3(0.20, 0.14, 0.10);
      } else stands = a > 0.3 ? step(abs(x), 0.12 + 0.14 * b) * step(show.y, 0.72 + 0.62 * b) : 0.0;
      c = mix(c, tint * (0.62 + 0.25 * show.y), stands * fine);
      if (!cafe && show.y < 0.62) c = vec3(0.60, 0.56, 0.50) * 0.8;
    }
    return c;
  }
`;

/** Tiles in courses, over the colors that the photo has there. */
export const houseRoof = /* glsl */ `
  if (house) {
    float lean = sqrt(max(0.0, 1.0 - n.y * n.y)), px = length(fwidth(vPos));
    #ifdef PHOTO
    // Photos lean, so only their light and dark is taken, and never a tree or a street beside the roof.
    vec3 shot = fromAbove(vPos.xz);
    paint *= mix(vec3(1.0), clamp(shot / max(paint, vec3(0.05)), vec3(0.84), vec3(1.16)), uPhoto * (0.35 + 0.4 * smoothstep(0.08, 0.4, px)));
    #endif
    paint *= 0.92 + 0.16 * grain(vPos.xz * 0.9 + seed);
    if (lean > 0.2) {
      float up = vPos.y / lean / 0.17, along = (vPos.x * -n.z + vPos.z * n.x) / lean / 0.2, row = floor(up), fade = 1.0 - smoothstep(0.03, 0.12, px);
      float one = hash(vec3(floor(along + 0.5 * mod(row, 2.0)), row, seed));
      paint *= 1.0 + fade * ((one - 0.5) * 0.26 - 0.30 * (1.0 - smoothstep(0.0, 0.22, fract(up))) - 0.14 * (1.0 - smoothstep(0.0, 0.10, fract(along + 0.5 * mod(row, 2.0)))));
    }
  }
`;

/** Brick, render or flint, sash windows with white frames, front doors, gutters and shopfronts. */
export const houseWall = /* glsl */ `
  else if (house) {
    float sort = floor(vWall.x / 1000.0), u = vWall.x - sort * 1000.0, y = vWall.y - 10.0, run = vPos.x * -n.z + vPos.z * n.x, faces = 0.0, cover = 0.0;
    // 1 and 2 are fronts, the second with a pointed top. 3 is a back and 4 a side.
    if (sort > 7.5) { cover = floor((sort - 8.0) / 4.0); faces = sort - 7.0 - 4.0 * cover; sort = 0.0; }
    bool gable = sort > 0.5 && sort < 1.5, shop = sort > 1.5 && sort < 2.5, blank = sort > 2.5, big = sort > 4.5, shed = sort > 5.5 && sort < 6.5;
    float px = max(length(vec2(dFdx(run), dFdy(run))), length(vec2(dFdx(y), dFdy(y))));
    float lengthwise = dFdx(u) * dFdx(run) + dFdy(u) * dFdy(run) < 0.0 ? -1.0 : 1.0;
    float close = 1.0 - smoothstep(0.02, 0.07, px), near = 1.0 - smoothstep(0.2, 0.65, px);
    float red = paint.r - paint.b, bright = dot(paint, vec3(0.3, 0.59, 0.11));
    bool brick = red > 0.14 && bright < 0.74, smoothWall = !brick && bright > 0.74;
    // The map gives churches a pale stone. Here they are flint and rubble, with pointed windows.
    // Two wall colors stand for churches known to be brick or sandstone: see SPIRES in tools/england/steeples.py.
    bool holy = sort > 3.5 && sort < 4.5 && min(distance(vPaint, vec3(0.604, 0.353, 0.271)), distance(vPaint, vec3(0.710, 0.627, 0.494))) < 0.015;
    bool church = holy || sort > 3.5 && sort < 4.5 && !brick && bright > 0.70 && bright < 0.82;
    if (holy) smoothWall = false;
    else if (church) { smoothWall = false; paint = mix(paint, vec3(0.62, 0.59, 0.53), 0.75); }
    // Golden stone, for the few old houses that are known to have it.
    bool cut = !brick && !smoothWall && red > 0.10 && sort < 2.5;
    // Flint is for cottages. Taller gray houses are rendered.
    if (!brick && !smoothWall && !cut && sort < 3.5 && (tall > 6.6 || hash(vec3(seed, 1.9, 4.0)) > 0.6)) { smoothWall = true; paint = mix(paint, vec3(0.83, 0.82, 0.78), 0.8); }
    vec3 own = paint;
    float wear = grain(vec2(run, y) * 0.55 + seed) * 0.6 + grain(vec2(run, y) * 2.1 + seed) * 0.4;
    if (brick) {
      float row = floor(y / 0.075), at = run / 0.225 + 0.5 * mod(row, 2.0), one = hash(vec3(floor(at), row, seed));
      float joint = 1.0 - smoothstep(0.004, 0.012 + px, min(min(fract(at), 1.0 - fract(at)) * 0.225, min(fract(y / 0.075), 1.0 - fract(y / 0.075)) * 0.075));
      // Pale mortar takes some of the red away up close, so the bricks themselves are a little redder.
      paint *= (0.90 + 0.2 * wear) * mix(vec3(1.0), vec3(1.06, 0.95, 0.89), close);
      paint *= 1.0 + close * (one - 0.5) * 0.26;
      paint = mix(paint, vec3(0.70, 0.66, 0.60), joint * close * 0.42);
    } else if (shed) {
      // Ribbed metal sheets.
      float rib = fract(run / 0.30);
      paint = mix(paint, vec3(bright), 0.3) * (0.93 + 0.1 * wear);
      paint *= 1.0 + (1.0 - smoothstep(0.05, 0.16, px)) * (0.20 * smoothstep(0.0, 0.14, rib) * (1.0 - smoothstep(0.44, 0.60, rib)) - 0.10);
    } else if (big) {
      // Nobody records which gray a block has. Concrete, render and pale stone are all warmer than the plain gray of the map.
      float mix2 = hash(vec3(seed, 3.7, 9.0));
      if (red < 0.05) paint = mix(paint, mix2 < 0.4 ? vec3(0.74, 0.71, 0.65) : mix2 < 0.7 ? vec3(0.84, 0.82, 0.77) : mix2 < 0.85 ? vec3(0.66, 0.65, 0.62) : vec3(0.71, 0.62, 0.52), 0.8);
      // Panels with a joint around each, a little different from one another.
      vec2 sheet = vec2(u * 2.0, y / 1.65), rim = min(fract(sheet), 1.0 - fract(sheet)) * vec2(1.25, 1.65);
      paint *= (0.93 + 0.1 * wear) * (1.0 + 0.05 * near * (hash(vec3(floor(sheet), seed)) - 0.5) + 0.05 * close * (grain(vec2(run, y) * 26.0) - 0.5));
      paint *= 1.0 - 0.26 * near * (1.0 - smoothstep(0.03, 0.10, px)) * (1.0 - smoothstep(0.008, 0.014 + px, min(rim.x, rim.y)));
      paint *= 1.0 - 0.12 * smoothstep(0.55, 0.95, grain(vec2(run * 1.9, y * 0.16) + seed)) * smoothstep(0.4, 0.8, grain(vec2(run * 0.17, y * 0.1 + seed))) * near;
    } else if (smoothWall) {
      // Render, in the soft colors that people paint it. It is never quite even, and rain leaves streaks.
      float shade2 = hash(vec3(seed, 5.5, 2.0));
      paint *= shade2 < 0.46 ? vec3(1.0) : shade2 < 0.64 ? vec3(1.0, 0.955, 0.87) : shade2 < 0.73 ? vec3(0.98, 0.90, 0.87) : shade2 < 0.82 ? vec3(0.86, 0.93, 0.98) : shade2 < 0.92 ? vec3(0.99, 0.94, 0.78) : vec3(0.87, 0.94, 0.87);
      paint *= 0.90 + 0.12 * wear;
      paint *= 1.0 + close * (0.09 * (grain(vec2(run, y) * 8.0 + seed) - 0.5) + 0.07 * (grain(vec2(run, y) * 34.0) - 0.5));
      // The streaks keep to a few damp patches. All over a wall, they look like ribbed concrete.
      paint *= 1.0 - 0.13 * smoothstep(0.55, 0.95, grain(vec2(run * 2.3, y * 0.2) + seed)) * smoothstep(0.55, 0.85, grain(vec2(run * 0.21, y * 0.12 + seed))) * near * smoothstep(0.0, 1.5, y);
      // Grooves like blocks of stone on some ground floors.
      if (!blank && y < 2.9 && tall > 7.0 && hash(vec3(seed, 6.6, 3.0)) > 0.55) { float py = fwidth(y); paint *= 1.0 - 0.16 * near * (1.0 - smoothstep(0.05, 0.14, py)) * (1.0 - smoothstep(0.008, 0.016 + py, min(fract(y / 0.41), 1.0 - fract(y / 0.41)) * 0.41)); }
      if (y < 0.42) paint *= hash(vec3(seed, 4.4, 1.0)) > 0.5 ? 0.45 : 0.86;
    } else if (cut) {
      float row = floor(y / 0.31), at = run / 0.62 + 0.5 * mod(row, 2.0) + 0.2 * hash(vec3(row, seed, 2.0)), one = hash(vec3(floor(at), row, seed));
      float joint = 1.0 - smoothstep(0.006, 0.016 + px, min(min(fract(at), 1.0 - fract(at)) * 0.62, min(fract(y / 0.31), 1.0 - fract(y / 0.31)) * 0.31));
      paint *= 0.92 + 0.16 * wear;
      paint *= 1.0 + near * (one - 0.5) * 0.24 + close * 0.12 * (grain(vec2(run, y) * 14.0 + seed) - 0.5);
      paint = mix(paint, paint * 0.62, joint * close * 0.7);
    } else {
      // Knapped flints in pale mortar, with a course of brick here and there.
      vec2 q = vec2(run, y) / 0.10;
      float first = 9.0, second = 9.0, one = 0.5;
      if (close > 0.0) for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) {
        vec2 cell = floor(q) + vec2(i, j);
        float away = length((cell + 0.15 + 0.7 * vec2(hash(vec3(cell, 1.0)), hash(vec3(cell, 2.0))) - q) * vec2(0.85, 1.0));
        if (away < first) { second = first; first = away; one = hash(vec3(cell, seed)); } else second = min(second, away);
      }
      float stone = smoothstep(0.04, 0.22 + px * 3.0, second - first);
      paint = mix(paint * (0.94 + 0.12 * wear), mix(vec3(0.72, 0.69, 0.62), mix(vec3(0.26, 0.27, 0.30), vec3(0.60, 0.58, 0.54), one * one), stone), close * 0.85);
      if (!church && hash(vec3(seed, 6.1, 2.0)) > 0.4) { float course = gate(fract(y / 1.35) * 1.35, 0.0, 0.225, px); paint = mix(paint, vec3(0.58, 0.36, 0.28) * (0.9 + 0.25 * hash(vec3(floor(run / 0.225), floor(y / 0.075), 3.0)) * close), course * 0.9 * near); }
    }
    if (cover > 0.5) {
      float up = tall / max(1.0, floor((tall - 0.2) / 2.75 + 0.4));
      if (cover < 1.5) {
        // Clay tiles that hang on the upper floors, each row with a shadow under it.
        if (y > up) {
          float row = floor(y / 0.105), at = run / 0.165 + 0.5 * mod(row, 2.0), one = hash(vec3(floor(at), row, seed));
          paint = mix(vec3(0.60, 0.33, 0.24), vec3(0.50, 0.31, 0.25), hash(vec3(seed, 9.1, 2.0))) * (0.9 + 0.2 * wear) * (1.0 + close * (one - 0.5) * 0.36);
          paint *= 1.0 - 0.36 * (1.0 - smoothstep(0.03, 0.10, px)) * (1.0 - smoothstep(0.0, 0.22, fract(y / 0.105))) - 0.16 * close * (1.0 - smoothstep(0.0, 0.10, fract(at)));
        } else paint *= 1.0 - 0.35 * near * smoothstep(up - 0.28, up, y);
        smoothWall = smoothWall && y < up;
      } else if (cover < 2.5) {
        // An oak frame with plaster between: posts, a rail on every floor and a slanted brace at the ends.
        float post = abs(fract(u * 4.0 + 0.5) - 0.5) * 0.62, rail = min(abs(fract(y / up + 0.5) - 0.5) * up, abs(fract(y / up) - 0.5) * up + 0.03), brace = abs(fract((u * 2.5 + (mod(floor(y / up), 2.0) - 0.5) * 1.5 * y) / 5.0) - 0.5) * 4.0;
        float beam = max(gate(post, -1.0, 0.075, px), max(gate(rail, -1.0, 0.09, px), gate(brace, -1.0, 0.08, px)));
        paint = mix(paint, vec3(0.20, 0.15, 0.115) * (0.8 + 0.5 * grain(vec2(run * 6.0, y * 6.0))), beam * near);
        paint = mix(paint, paint * 0.78, 0.8 * (1.0 - near));
        smoothWall = false;
      } else {
        // Painted boards, each over the one below.
        float board = fract(y / 0.15);
        paint = mix(paint, vec3(0.90, 0.89, 0.85), 0.6) * (1.0 - 0.34 * (1.0 - smoothstep(0.02, 0.08, px)) * (1.0 - smoothstep(0.0, 0.16, board)) + 0.05 * close * board);
        smoothWall = false;
      }
    }
    if (!blank && y < tall) {
      float first = shop ? 3.25 : tall / max(1.0, floor((tall - 0.2) / 2.75 + 0.4)), floors = shop ? max(0.0, floor((tall - first) / 2.7 + 0.45)) : floor(tall / first + 0.5) - 1.0;
      float storey = floors > 0.0 ? (tall - first) / floors : 1.0, level = y < first ? 0.0 : 1.0 + floor((y - first) / storey), high = y < first ? y : mod(y - first, storey), room = y < first ? first : storey;
      float col = floor(u), wx = (fract(u) - 0.5) * 2.5, style = hash(vec3(seed, 4.0, 4.0)), one = hash(vec3(col, level, seed));
      bool present = level <= floors && one > (gable ? 0.70 : faces > 3.5 ? 0.55 : faces > 2.5 ? 0.12 : faces > 0.5 ? -1.0 : 0.07);
      bool door = !gable && !shop && level < 0.5 && (faces > 0.5 ? faces < 2.5 && mod(col, 40.0) < 0.5 : mod(col, 2.0) == floor(style * 7.0) - 2.0 * floor(style * 3.5) && hash(vec3(floor(col * 0.5), seed, 9.0)) > 0.3);
      vec3 trim = hash(vec3(seed, 7.7, 1.0)) > 0.16 ? vec3(0.90, 0.89, 0.86) : vec3(0.26, 0.29, 0.30);
      float busy = hash(vec3(col, level + 3.0, seed));
      glass = mix(vec3(0.13, 0.16, 0.19), mix(uHorizon, uMid, 0.6), 0.16 + 0.55 * pow(1.0 - max(dot(n, eye), 0.0), 3.0));
      glass += uGlare * vec3(1.0, 0.965, 0.933) * pow(max(dot(reflect(-eye, n), normalize(uDisc * vec3(1.0, 0.8333, 1.0))), 0.0), 12.0) * 0.3 * (1.0 - uStorm);
      if (shop && level < 0.5) {
        // A shopfront: painted frame, name board, low panel and a recessed door.
        float unit = floor(u * 0.5), sx = (fract(u * 0.5) - 0.5) * 5.0, tone = hash(vec3(unit, seed, 12.0));
        vec3 coat = tone < 0.18 ? vec3(0.12, 0.17, 0.24) : tone < 0.34 ? vec3(0.13, 0.24, 0.19) : tone < 0.5 ? vec3(0.16, 0.16, 0.17) : tone < 0.62 ? vec3(0.42, 0.13, 0.14) : tone < 0.76 ? vec3(0.86, 0.84, 0.78) : tone < 0.88 ? vec3(0.46, 0.55, 0.53) : vec3(0.34, 0.24, 0.17);
        paint = mix(paint, coat, near);
        bool way = abs(sx - 0.9) < 0.55;
        float hole = gate(y, way ? 0.05 : 0.55, 2.35, px) * gate(abs(sx), -1.0, 2.2, px) * (1.0 - gate(abs(abs(sx - 0.9) - 0.62), -1.0, 0.05, px)) * (1.0 - gate(abs(sx + 0.75), -1.0, 0.03, px) * close);
        pane = mix(0.42, hole, near);
        // The room behind the glass, with the street mirrored over it.
        if (near > 0.0 && hole > 0.0 && y < 2.4) {
          vec3 inside = shopInside(vec3(sx, y, 0.0), vec3(dot(-eye, vec3(-n.z, 0.0, n.x)) * lengthwise, -eye.y, max(dot(eye, n), 0.02)), fract(tone * 7.7 + 0.31 * seed), unit + 17.0 * seed, 1.0 - smoothstep(0.02, 0.09, px), way);
          float mirror = 0.10 + 0.62 * pow(1.0 - max(dot(n, eye), 0.0), 3.0);
          glass = mix(glass, mix(inside, glass, mirror), near);
        }
        paint *= 1.0 + 0.10 * gate(y, 2.98, 3.12, px) - 0.35 * gate(y, 2.35, 2.44, px) * near - 0.25 * gate(y, 3.12, 3.25, px);
        lamp = 0.75;
      } else if (door && present) {
        float tone = hash(vec3(floor(col * 0.5), seed, 13.0));
        vec3 coat = tone < 0.2 ? vec3(0.10, 0.11, 0.12) : tone < 0.36 ? vec3(0.13, 0.20, 0.33) : tone < 0.5 ? vec3(0.12, 0.27, 0.20) : tone < 0.64 ? vec3(0.48, 0.12, 0.12) : tone < 0.8 ? vec3(0.87, 0.86, 0.83) : tone < 0.9 ? vec3(0.48, 0.56, 0.50) : vec3(0.42, 0.27, 0.17);
        float leaf = gate(abs(wx), -1.0, 0.44, px) * gate(high, 0.10, 2.06, px), all = gate(abs(wx), -1.0, 0.56, px) * gate(high, 0.0, 2.52, px), fan = gate(abs(wx), -1.0, 0.42, px) * gate(high, 2.14, 2.42, px);
        vec2 board = abs(vec2(abs(wx) - 0.21, abs(high - 1.12) - 0.44)) - vec2(0.13, 0.33);
        coat *= 1.0 - 0.35 * close * (1.0 - smoothstep(0.012, 0.03, abs(max(board.x, board.y))));
        paint = mix(paint, trim, all * near);
        paint = mix(paint, coat, leaf * near);
        if (high < 0.10) paint = mix(paint, vec3(0.60, 0.58, 0.54), all);
        if (length(vec2(wx - 0.34, high - 1.05)) < 0.035) paint = mix(paint, vec3(0.80, 0.64, 0.32), close);
        pane = fan * near; lamp = 0.5;
      } else {
        float half2 = style < 0.65 ? 0.47 : 0.72, sill = level < 0.5 ? min(0.85, first * 0.32) : 0.62, head = min(sill + (style < 0.65 ? 1.55 : 1.2), room - 0.38);
        if (gable) half2 = 0.42;
        float all = mix(half2 * 2.0 / 2.5 * (head - sill) / room, gate(abs(wx), -1.0, half2, px) * gate(high, sill, head, px), 1.0 - smoothstep(0.7, 1.8, px));
        all *= mix(gable ? 0.3 : 0.9, present ? 1.0 : 0.0, near) * step(level, floors);
        float inset = min(half2 - abs(wx), min(high - sill, head - high)), mid = (sill + head) * 0.5, bars = gate(abs(high - mid), -1.0, 0.028, px);
        if (style < 0.36) bars = max(bars, gate(abs(wx), -1.0, 0.014, px));
        else if (style < 0.65) bars = max(bars, max(gate(abs(abs(wx) - half2 / 3.0), -1.0, 0.012, px), gate(abs(abs(high - mid) - (head - sill) * 0.25), -1.0, 0.012, px)));
        else bars = max(gate(abs(wx), -1.0, 0.045, px), gate(abs(high - head + 0.38), -1.0, 0.03, px) * step(0.0, wx));
        float frame = mix(0.32, max(1.0 - smoothstep(0.075 - px * 0.5, 0.075 + px * 0.5, inset), bars * (1.0 - smoothstep(0.03, 0.09, px))), near);
        // Lintels, sills and the shadow under them.
        float over = gate(abs(wx), -1.0, half2 + 0.11, px) * gate(high, head, head + 0.21, px) * near * (present ? 1.0 : 0.0), under = gate(abs(wx), -1.0, half2 + 0.07, px) * gate(high, sill - 0.09, sill, px) * near * (present ? 1.0 : 0.0), shade = gate(abs(wx), -1.0, half2 + 0.07, px) * gate(high, sill - 0.17, sill - 0.09, px) * near * (present ? 1.0 : 0.0);
        // A raised band around windows in render, and its shadow.
        if (smoothWall && present) { float band = gate(abs(wx), -1.0, half2 + 0.12, px) * gate(high, sill - 0.05, head + 0.12, px), drop = gate(abs(wx - 0.03), -1.0, half2 + 0.14, px) * gate(high, sill - 0.09, head + 0.10, px); paint *= 1.0 - 0.20 * drop * (1.0 - band) * near; paint = mix(paint, min(paint * 1.10 + 0.02, vec3(0.97)), band * near); }
        if (!smoothWall && cover < 0.5) paint = mix(paint, hash(vec3(seed, 3.1, 8.0)) > 0.55 ? vec3(0.82, 0.79, 0.72) : own * (0.78 + 0.25 * close * step(0.14, fract(run / 0.075))), over);
        paint = mix(paint, smoothWall ? paint * 1.05 : vec3(0.80, 0.77, 0.70), under);
        paint *= 1.0 - 0.28 * shade;
        paint = mix(paint, trim, all * frame);
        pane = all * (1.0 - frame);
        // Curtains, blinds and the edge that shades the top of the glass.
        vec3 cloth = busy < 0.33 ? vec3(0.78, 0.74, 0.66) : busy < 0.6 ? vec3(0.62, 0.60, 0.60) : vec3(0.55, 0.42, 0.36);
        if (busy < 0.62) glass = mix(glass, cloth, 0.62 * near * smoothstep(0.52, 0.60, abs(wx) / half2));
        else if (busy < 0.8) glass = mix(glass, vec3(0.80, 0.78, 0.73), 0.66 * near * step(mix(sill, head, 0.55), high));
        glass *= 1.0 - 0.5 * near * smoothstep(head - 0.28, head - 0.06, high);
        lamp = busy > 0.45 ? 0.75 : 0.03;
      }
      if (!gable && abs(faces - 2.0) > 0.5) {
        // The gutter with its board, the shadow below, and a pipe down between two houses.
        paint *= 1.0 - 0.30 * smoothstep(tall - 0.75, tall - 0.2, y) * near;
        paint = mix(paint, trim * 0.95, gate(y, tall - 0.20, tall, px) * near);
        paint = mix(paint, vec3(0.13, 0.13, 0.14), max(gate(y, tall - 0.10, tall + 1.0, px), gate(abs(u - 2.0 * floor(u * 0.5 + 0.5)) * 2.5, -1.0, 0.045, px) * step(0.5, u) * (shop && level < 0.5 ? 0.0 : 1.0)) * near);
      }
    }
    if (church && tall > 3.0 && y < tall) {
      float wx = (fract(u) - 0.5) * 2.5, h = clamp(tall * 0.07, 0.24, 0.58), sill = tall * 0.30, spring = tall * 0.64, bay = floor(u);
      // How far a spot is outside the opening: two arcs above the spring line, and straight sides below.
      float away = max(y < spring ? abs(wx) - h : length(vec2(abs(wx) + h, y - spring)) - 2.0 * h, sill - y), there = step(0.12, hash(vec3(bay, seed, 21.0))) * near;
      float hole = (1.0 - smoothstep(-px * 0.5, px * 0.5, away)) * there, stone = (1.0 - smoothstep(0.17 - px * 0.5, 0.17 + px * 0.5, away)) * there;
      float bars = max(h > 0.4 ? gate(abs(wx), -1.0, 0.05, px) : 0.0, 1.0 - smoothstep(0.03, 0.06 + px, -away));
      paint = mix(paint, vec3(0.78, 0.73, 0.63) * (0.94 + 0.12 * wear), stone);
      pane = hole * (1.0 - bars * close);
      // Small leaded panes, a few of them colored.
      vec2 lead = vec2(run + y, run - y) / 0.17;
      float tone = hash(vec3(floor(lead), seed));
      glass = mix(vec3(0.10, 0.12, 0.14), mix(uHorizon, uMid, 0.6), 0.12 + 0.3 * pow(1.0 - max(dot(n, eye), 0.0), 3.0)) * (0.8 + 0.4 * tone);
      if (tone > 0.86) glass = mix(glass, tone > 0.95 ? vec3(0.45, 0.10, 0.09) : tone > 0.91 ? vec3(0.11, 0.17, 0.42) : vec3(0.46, 0.36, 0.10), 0.5 * close);
      glass *= 1.0 - 0.45 * close * (1.0 - smoothstep(0.05, 0.12, min(min(fract(lead.x), 1.0 - fract(lead.x)), min(fract(lead.y), 1.0 - fract(lead.y)))));
      lamp = 0.4;
    }
    if (big && sort < 6.5 && y < tall) {
      float floors = max(1.0, floor((tall - 0.5) / 3.3 + 0.5)), storey = (tall - 0.5) / floors, up = max(y, 0.0), level = floor(up / storey), high = up - level * storey, col = floor(u), wx = (fract(u) - 0.5) * 2.5;
      float style = hash(vec3(seed, 8.1, 2.0)), busy = hash(vec3(col, level + 5.0, seed)), far = smoothstep(0.7, 1.8, px);
      vec3 trim = hash(vec3(seed, 7.1, 1.0)) > 0.45 ? vec3(0.20, 0.22, 0.24) : vec3(0.84, 0.85, 0.85);
      float graze = pow(1.0 - max(dot(n, eye), 0.0), 3.0);
      glass = mix(vec3(0.09, 0.12, 0.145), mix(uHorizon, uMid, 0.65), 0.15 + 0.42 * graze + 0.08 * (busy - 0.5) * near);
      glass += uGlare * vec3(1.0, 0.965, 0.933) * pow(max(dot(reflect(-eye, n), normalize(uDisc * vec3(1.0, 0.8333, 1.0))), 0.0), 12.0) * 0.3 * (1.0 - uStorm);
      if (shed) {
        // A foot of concrete blocks, a colored band at the top, glazed entrances and loading doors.
        float front = mod(col + floor(seed * 3.0), 16.0), gone = mod(u + floor(seed * 5.0), 13.0) - 7.0, tone = hash(vec3(seed, 2.2, 6.0));
        vec2 block = vec2(run / 0.44 + 0.5 * mod(floor(y / 0.215), 2.0), y / 0.215), rim = min(fract(block), 1.0 - fract(block)) * vec2(0.44, 0.215);
        vec3 stone = vec3(0.56, 0.54, 0.51) * (0.9 + 0.2 * wear) * (1.0 - 0.25 * close * (1.0 - smoothstep(0.004, 0.010 + px, min(rim.x, rim.y))));
        if (!brick) paint = mix(paint, stone, 1.0 - smoothstep(1.1 - px * 0.5, 1.1 + px * 0.5, y));
        vec3 band2 = tone < 0.25 ? vec3(0.16, 0.24, 0.36) : tone < 0.45 ? vec3(0.15, 0.27, 0.21) : tone < 0.75 ? vec3(0.28, 0.30, 0.32) : vec3(0.74, 0.74, 0.72);
        paint = mix(paint, band2, gate(y, tall - 0.8, tall + 1.0, px));
        if (front < 3.0 && y < 3.6) {
          float bars = max(gate(abs(abs(wx) - 0.62), -1.0, 0.03, px), max(gate(abs(wx), 1.21, 2.0, px), gate(abs(y - 2.3), -1.0, 0.04, px))), hole = gate(y, 0.08, 3.1, px);
          paint = mix(paint, trim, gate(y, 0.0, 3.1, px)); paint = mix(paint, band2 * 0.8, gate(y, 3.1, 3.45, px));
          pane = mix(0.55, hole * (1.0 - bars), near); lamp = 0.8;
        } else if (gone > 0.0 && gone < 2.0 && tall > 4.6) {
          float x = abs(gone - 1.0) * 2.5, inside = gate(x, -1.0, 2.0, px) * gate(y, -1.0, 3.8, px), all = gate(x, -1.0, 2.14, px) * gate(y, -1.0, 3.94, px);
          paint = mix(paint, vec3(0.30, 0.31, 0.32), all);
          paint = mix(paint, vec3(0.70, 0.71, 0.70) * (1.0 - 0.16 * close * step(0.72, fract(y / 0.11))), inside);
        }
      } else {
        // Three kinds of windows: single ones, long rows, and tall ones with a panel between floors.
        bool rows = style > 0.4 && style < 0.72, long2 = style >= 0.72, door = level < 0.5 && mod(col + floor(seed), 9.0) < 1.0;
        float half2 = door ? 1.1 : rows ? 1.3 : long2 ? 1.0 : 0.76, sill = door ? 0.06 : long2 ? 0.24 : 0.92, head = min(storey - 0.5, door ? 2.7 : long2 ? 2.85 : 2.5);
        float hole = gate(abs(wx), -1.0, half2, px) * gate(high, sill, head, px) * step(level, floors - 0.5), some = min(1.0, half2 * 0.8) * max(head - sill, 0.0) / storey;
        float inset = min(rows && !door ? 9.0 : half2 - abs(wx), min(high - sill, head - high));
        float bars = rows && !door ? max(gate(abs(wx), 1.22, 2.0, px), gate(abs(wx), -1.0, 0.03, px)) : long2 && !door ? max(gate(abs(abs(wx) - 0.33), -1.0, 0.025, px), gate(abs(high - sill - 0.85), -1.0, 0.03, px)) : gate(abs(wx), -1.0, 0.03, px);
        if (door) bars = max(bars, gate(abs(high - 2.15), -1.0, 0.04, px));
        float frame = mix(0.12, max(1.0 - smoothstep(0.06 - px * 0.5, 0.06 + px * 0.5, inset), bars * (1.0 - smoothstep(0.03, 0.10, px))), near), all = mix(hole, some, far);
        if (long2) paint = mix(paint, paint * 0.66, gate(abs(wx), -1.0, half2, px) * near * step(0.25, y) * step(y, tall - 0.6));
        // A sill that catches the light, and the shadow under it.
        paint *= 1.0 + near * gate(abs(wx), -1.0, half2 + 0.06, px) * (0.16 * gate(high, sill - 0.08, sill, px) - 0.20 * gate(high, sill - 0.17, sill - 0.08, px)) * (door ? 0.0 : 1.0);
        paint = mix(paint, trim, hole * frame * (1.0 - far));
        pane = all * (1.0 - frame);
        // Blinds, half drawn or closed, desks and ceilings behind the glass.
        float drawn = busy < 0.22 ? 0.95 : busy < 0.45 ? 0.45 : busy < 0.55 ? 0.2 : 0.0;
        if (!door) glass = mix(glass, vec3(0.58, 0.57, 0.54) * (1.0 - 0.10 * close * step(0.7, fract(high / 0.06))), 0.62 * near * step(0.01, drawn) * step(head - drawn * (head - sill), high));
        glass *= 1.0 - 0.45 * near * smoothstep(head - 0.24, head - 0.05, high);
        if (!rows) glass *= 1.0 - 0.3 * near * (1.0 - smoothstep(0.0, 0.16, half2 + wx));
        lamp = busy > 0.4 ? 0.8 : 0.05;
      }
      // Metal along the top edge, and its shadow.
      paint = mix(paint, vec3(0.62, 0.63, 0.63), gate(y, tall - 0.16, tall + 1.0, px) * near * (1.0 - pane));
      paint *= 1.0 - 0.18 * gate(y, tall - 0.34, tall - 0.16, px) * near;
    }
    // Rain splashes the foot of a wall.
    paint *= 1.0 - 0.18 * (1.0 - smoothstep(0.0, 0.5, y)) * near;
  }
`;
