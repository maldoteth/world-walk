// Draws what stands in front of the houses around a walker: low walls, hedges, fences and parked cars, and the post boxes, bus stops and crossings of its streets. scripts/gardens.mjs and scripts/furnish.mjs work out where they go.
import * as THREE from "three";
import { flock } from "./behind.ts";
import type { CityView } from "opencities/engine";
import { carFragment, carVertex, streetFragment, streetVertex } from "opencities/engine/shaders.ts";
import { PROPS, propFragment, propVertex } from "./props.ts";
import { farCar, nearCar, PAINTS, sizeOf } from "./cars.ts";
import { BASE, type Stage, stageOf } from "./stage.ts";

/** Meters: how far they are drawn, how far someone walks before that is done again, how long one straight piece is, and from where cars are simpler. */
const REACH = 170, AGAIN = 28, STEP = 3, CELL = 64, CLOSE = 70;
/** Six numbers for each thing: its kind, both ends in eighths of a meter, and a number from 0 to 999 for its color. A car has a compass direction instead of a second end. For grass and paving, the ends are at the house, and the last number holds how far they reach to the street at both, in steps of 0.3 m, and what it is made of. */
const SIZE = 6, CAR = 5, LAWN = 6, PAVED = 7, ZEBRA = 8, STUDS = 9;
/** Height and half the thickness of each kind: wall, hedge, tall hedge, pickets, boards. */
const HIGH = [0.72, 1.15, 1.75, 0.95, 1.8], HALF = [0.11, 0.34, 0.45, 0.012, 0.02];

const vertex = /* glsl */ `
  attribute vec4 aAt; varying vec4 vAt; varying vec3 vN; varying vec3 vPos; varying float vDist; varying float vHigh; attribute float aHigh;
  void main() { vAt = aAt; vN = normal; vPos = position; vHigh = aHigh; vec4 mv = modelViewMatrix * vec4(position, 1.0); vDist = -mv.z; gl_Position = projectionMatrix * mv; }
`;
const fragment = /* glsl */ `
  uniform vec3 uSun, uBeam, uShade, uHorizon; uniform float uReach;
  varying vec4 vAt; varying vec3 vN; varying vec3 vPos; varying float vDist; varying float vHigh;
  float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  float grain(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + 1.0), f.x), f.y); }
  float line(float x, float half_, float w) { return 1.0 - smoothstep(half_ - w * 0.5, half_ + w * 0.5, abs(x)); }
  void main() {
    float along = vAt.x, up = vAt.y, kind = vAt.z, tone = vAt.w, px = max(max(length(vec2(dFdx(along), dFdy(along))), length(vec2(dFdx(up), dFdy(up)))), 0.0015), top = step(0.5, vN.y);
    // Things appear in small dots at the edge, so nothing pops up.
    if (smoothstep(uReach, uReach * 0.82, vDist) < hash(floor(gl_FragCoord.xy) + 0.5)) discard;
    vec3 n = normalize(vN), c;
    float wear = grain(vec2(along, up) * 1.3 + tone * 40.0), close = 1.0 - smoothstep(0.012, 0.05, px), foot = 0.62 + 0.38 * smoothstep(0.0, 0.35, up);
    if (kind < 0.5) {
      vec2 at = top > 0.5 ? vPos.xz : vec2(along, up);
      bool pale = tone > 0.86;
      c = tone < 0.42 ? vec3(0.56, 0.34, 0.26) : tone < 0.7 ? vec3(0.50, 0.33, 0.27) : pale ? vec3(0.86, 0.84, 0.79) : vec3(0.62, 0.53, 0.41);
      if (!pale) {
        float row = floor(up / 0.075), x = along / 0.225 + 0.5 * mod(row, 2.0);
        float joint = 1.0 - smoothstep(0.004, 0.012 + px, min(min(fract(x), 1.0 - fract(x)) * 0.225, min(fract(up / 0.075), 1.0 - fract(up / 0.075)) * 0.075));
        c *= 1.0 + close * (hash(vec2(floor(x), row)) - 0.5) * 0.3;
        c = mix(c, vec3(0.70, 0.66, 0.60), joint * close * 0.42);
      }
      // Coping stones, a little wider and paler than the wall.
      float cap = max(top, smoothstep(vHigh - 0.075 - px * 0.5, vHigh - 0.075 + px * 0.5, up));
      c = mix(c, vec3(0.64, 0.61, 0.56) * (1.0 - 0.25 * close * line(fract(along / 0.6) * 0.6 - 0.3, 0.006, px)), cap);
      c *= 0.86 + 0.24 * wear;
      c *= 1.0 - 0.35 * line(up - vHigh + 0.10, 0.02, px) * (1.0 - top);
    } else if (kind < 2.5) {
      // Leaves in clumps. The top and the ends are uneven, and the inside is dark.
      vec2 q = top > 0.5 ? vPos.xz : vec2(along, up * 1.15);
      float clump = grain(q * 2.6 + tone * 30.0), small = grain(q * 9.0), leaf = 0.45 * grain(q * 31.0) + 0.55 * mix(0.5, grain(q.yx * 62.0 + 3.0), 1.0 - smoothstep(0.008, 0.03, px));
      if (top < 0.5 && up > vHigh - 0.10 * clump - 0.05 * leaf) discard;
      vec3 deep = tone < 0.45 ? vec3(0.115, 0.165, 0.075) : tone < 0.72 ? vec3(0.14, 0.20, 0.085) : tone < 0.9 ? vec3(0.175, 0.205, 0.095) : vec3(0.20, 0.135, 0.10), light = deep * 2.0 + vec3(0.035, 0.04, 0.012);
      c = mix(deep * 0.75, light, clamp(0.26 * clump + 0.30 * small + 0.95 * (mix(0.5, leaf, close) - 0.22), 0.0, 1.0));
      n = normalize(n + 0.75 * (vec3(clump, small, leaf) - 0.5));
      foot = 0.45 + 0.55 * smoothstep(0.0, 0.5, up);
    } else if (kind < 3.5) {
      float pale = abs(fract(along / 0.115) - 0.5) * 0.115, tip = vHigh - pale * 1.6, post = abs(fract(along / 1.8 + 0.5) - 0.5) * 1.8;
      float there = max(max(line(pale, 0.036, px) * step(up, tip), step(post, 0.045)), max(line(up - vHigh * 0.30, 0.035, px), line(up - vHigh * 0.74, 0.035, px)));
      if (mix(there, 0.75, smoothstep(0.03, 0.08, px)) < 0.5) discard;
      c = (tone < 0.8 ? vec3(0.88, 0.88, 0.85) : vec3(0.36, 0.27, 0.19)) * (0.88 + 0.16 * wear);
    } else {
      // Overlapping boards between posts, gray from the rain.
      float board = fract(along / 0.13), post = abs(fract(along / 1.83 + 0.5) - 0.5) * 1.83;
      c = mix(vec3(0.47, 0.35, 0.24), vec3(0.45, 0.42, 0.37), 0.25 + 0.65 * tone) * (0.80 + 0.3 * wear) * (1.0 + 0.22 * close * (hash(vec2(floor(along / 0.13), tone)) - 0.5));
      c *= 1.0 - 0.45 * (1.0 - smoothstep(0.03, 0.10, px)) * (1.0 - smoothstep(0.0, 0.16, board));
      if (up < 0.16 || post < 0.05) c = mix(c, vec3(0.58, 0.56, 0.52), tone > 0.5 ? 0.85 : 0.2);
      c *= 1.0 - 0.25 * line(up - vHigh + 0.04, 0.012, px);
    }
    if (!gl_FrontFacing && kind > 2.5) n = -n;
    c *= foot * (0.60 * uShade + 0.52 * uBeam * max(dot(n, uSun), 0.0));
    gl_FragColor = vec4(c, 1.0);
  }
`;

/** Grass and paving are lit like the street, so this is its shader with another color. Along, away from the house, what it is made of (0 for grass), and a number for its shade. */
const START = "    vec3 c;\n", END = "    c = mix(c, vec3(0.90, 0.92, 0.95)";
const floorFragment = streetFragment.includes(START) && streetFragment.includes(END) ? `${streetFragment.slice(0, streetFragment.indexOf(START) + START.length)}
    vec2 at = vRoad.xy, w = vPos.xz; float px = max(length(fwidth(w)), 0.001), fine = 1.0 - smoothstep(0.02, 0.08, px), tone = vRoad.w, stain = soft(w * 0.8) * 0.6 + soft(w * 2.7) * 0.4 - 0.5;
    if (half_ < 0.5) {
      // Mown grass: patches, tufts, then blades that lean different ways, and a bed of earth and plants under the windows.
      float lean = soft(w * 0.9) * 3.0, tufts = soft(w * 5.0) * 0.6 + soft(w * 11.0) * 0.4 - 0.5, blades = soft(vec2(w.x * cos(lean) - w.y * sin(lean), (w.x * sin(lean) + w.y * cos(lean)) * 0.28) * 46.0) - 0.5;
      c = mix(vec3(0.215, 0.285, 0.105), vec3(0.275, 0.325, 0.135), tone) * (1.0 + 0.45 * stain + close * 0.40 * tufts + fine * 0.75 * blades);
      float bed = (1.0 - smoothstep(0.50, 0.62, at.y + 0.22 * soft(w * 2.2))) * step(0.35, tone);
      vec3 plants = mix(vec3(0.20, 0.145, 0.10), mix(vec3(0.15, 0.24, 0.10), vec3(0.30, 0.37, 0.18), soft(w * 21.0)), smoothstep(0.38, 0.52, soft(w * 3.7 + tone * 9.0)));
      vec3 bloom = tone < 0.55 ? vec3(0.78, 0.74, 0.70) : tone < 0.75 ? vec3(0.62, 0.22, 0.30) : vec3(0.50, 0.36, 0.60);
      plants = mix(plants, bloom, fine * step(0.80, soft(w * 27.0)) * step(0.5, soft(w * 3.7 + tone * 9.0)));
      c = mix(c, plants, bed);
    } else if (half_ < 1.5) {
      // Concrete blocks, laid like bricks.
      vec2 q = at / vec2(0.21, 0.105); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 e = min(fract(q), 1.0 - fract(q)) * vec2(0.21, 0.105);
      c = (tone < 0.55 ? vec3(0.47, 0.345, 0.29) : tone < 0.8 ? vec3(0.47, 0.45, 0.43) : vec3(0.52, 0.46, 0.36)) * (1.0 + 0.26 * stain + 0.26 * close * (hash(floor(q) + 3.0) - 0.5));
      c *= 1.0 - 0.34 * fine * (1.0 - smoothstep(0.003, 0.007 + px, min(e.x, e.y)));
    } else if (half_ < 2.5) c = vec3(0.355, 0.352, 0.350) * (0.92 + 0.2 * tone) * (1.0 + 0.30 * stain + 0.22 * fine * (hash(floor(w * 70.0)) - 0.5));
    else if (half_ < 3.5) c = mix(vec3(0.60, 0.53, 0.42), vec3(0.56, 0.55, 0.52), step(0.6, tone)) * (1.0 + 0.24 * stain + fine * (0.42 * (hash(floor(w * 55.0)) - 0.5) + 0.25 * (soft(w * 24.0) - 0.5)));
    else if (half_ > 4.5) {
      // Painted on the road. Here the first number is across it, the second along it, and the last is half its width.
      float across_ = at.x, along_ = abs(at.y), side = tone * 8.0 - abs(across_), paint = 0.0; bool zebra = half_ < 5.5;
      if (zebra) {
        bool white = fract((across_ + tone * 8.0) / 1.2) > 0.5;
        if (along_ < 1.6 && side > 0.05) paint = 1.0;
        else if (along_ > 1.95 && along_ < 2.15 && fract(across_ / 0.9) < 0.6 && side > 0.2) { paint = 1.0; white = true; }
        // Zigzags along the curbs and the middle: nobody may stop or overtake there.
        else if (along_ > 2.9) { float bend = 0.17 * (abs(fract(along_ / 4.0) - 0.5) * 4.0 - 1.0); paint = max(within(side - 0.42 - bend, -0.05, 0.05), within(across_ - bend, -0.05, 0.05)); white = true; }
        c = white ? vec3(0.80, 0.80, 0.77) : vec3(0.15, 0.152, 0.158);
      } else {
        float stud = step(fract(across_ / 0.5), 0.24) * step(0.2, side);
        paint = max(stud * within(along_, 1.5, 1.62), max(within(along_, 3.1, 3.4) * step(0.15, side), 0.0));
        if (along_ > 3.6) { float bend = 0.17 * (abs(fract(along_ / 4.0) - 0.5) * 4.0 - 1.0); paint = max(within(side - 0.42 - bend, -0.05, 0.05), within(across_ - bend, -0.05, 0.05)); }
        c = vec3(0.80, 0.80, 0.77);
      }
      if (paint * (0.62 + 0.5 * soft(w * 3.0)) < 0.42) discard;
      c *= 0.84 + 0.2 * soft(w * 3.0) + 0.1 * grain;
    } else {
      vec2 q = at / 0.6; q.y += 0.5 * mod(floor(q.x), 2.0) * step(0.5, tone); vec2 e = min(fract(q), 1.0 - fract(q)) * 0.6;
      c = mix(vec3(0.58, 0.55, 0.50), vec3(0.52, 0.52, 0.50), tone) * (1.0 + 0.24 * stain + 0.14 * close * (hash(floor(q) + 5.0) - 0.5));
      c *= 1.0 - 0.30 * close * (1.0 - smoothstep(0.004, 0.011 + px, min(e.x, e.y)));
    }
${streetFragment.slice(streetFragment.indexOf(END))}` : null;

export function yards() {
  let stage: Stage | null = null, data: Int16Array | null = null, cells = new Map<string, number[]>(), center: readonly [number, number] = [0, 0], cx = Infinity, cz = Infinity, asked = 0;
  type Drawn = THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>;
  let mesh: Drawn | null = null, floor: Drawn | null = null, marks: Drawn | null = null, props = new Map<number, THREE.InstancedMesh<THREE.BufferGeometry, THREE.ShaderMaterial>>(), cars: THREE.InstancedMesh<THREE.BufferGeometry, THREE.ShaderMaterial>[] = [];
  const clear = () => {
    for (const m of [mesh, floor, marks, ...cars, ...props.values()]) if (m) { m.removeFromParent(); m.geometry.dispose(); m.material.dispose(); }
    for (const c of [...cars, ...props.values()]) c.dispose();
    mesh = floor = marks = null; cars = []; props = new Map(); stage = null; data = null; cells = new Map(); cx = cz = Infinity;
  };

  const build = (at: Stage, all: Int16Array) => {
    const position: number[] = [], normal: number[] = [], where: number[] = [], high: number[] = [], index: number[] = [], parked: { x: number; z: number; turn: number; tone: number; far: number }[] = [];
    const lie = { position: [] as number[], road: [] as number[], index: [] as number[] }, flats: number[] = [], painted: number[] = [], standing: { x: number; z: number; turn: number; kind: number; far: number }[] = [];
    const quad = (a: number[], b: number[], c: number[], d: number[], n: number[], u0: number, u1: number, v: [number, number, number, number], kind: number, tone: number, h: number) => {
      const k = position.length / 3;
      position.push(...a, ...b, ...c, ...d);
      for (let i = 0; i < 4; i++) { normal.push(...n); high.push(h); }
      where.push(u0, v[0], kind, tone, u1, v[1], kind, tone, u1, v[2], kind, tone, u0, v[3], kind, tone);
      index.push(k, k + 1, k + 2, k, k + 2, k + 3);
    };
    const reach = Math.ceil(REACH / CELL), mx = Math.floor(cx / CELL), mz = Math.floor(cz / CELL);
    for (let i = -reach; i <= reach; i++) for (let j = -reach; j <= reach; j++) for (const k of cells.get(`${mx + i},${mz + j}`) ?? []) {
      const kind = all[k], x = all[k + 1] / 8, z = -all[k + 2] / 8, tone = all[k + 5] / 1000, far = Math.hypot(x - cx, z - cz);
      if (far > REACH) continue;
      if (kind === CAR) { parked.push({ x, z, turn: ((all[k + 3] / 4) * Math.PI) / 180, tone, far }); continue; }
      if (kind === ZEBRA || kind === STUDS) { painted.push(k); continue; }
      if (kind > STUDS) { standing.push({ x, z, turn: ((all[k + 3] / 4) * Math.PI) / 180, kind, far }); continue; }
      if (kind === LAWN || kind === PAVED) { flats.push(k); continue; }
      const dx = all[k + 3] / 8 - x, dz = -all[k + 4] / 8 - z, long = Math.hypot(dx, dz);
      if (long < 0.2) continue;
      const ux = dx / long, uz = dz / long, nx = -uz, nz = ux, h = HIGH[kind] * (kind === 1 || kind === 2 ? 0.85 + 0.35 * tone : kind === 0 ? 0.75 + 0.6 * ((tone * 7) % 1) : 1), half = HALF[kind], steps = Math.max(1, Math.ceil(long / STEP)), thin = kind > 2;
      let low0 = at.ground(x, z);
      for (let s = 0; s < steps; s++) {
        const a = (s / steps) * long, b = ((s + 1) / steps) * long, ax = x + ux * a, az = z + uz * a, bx = x + ux * b, bz = z + uz * b, low1 = at.ground(bx, bz), sunk = 0.12;
        const side = (e: number) => { const o = half * e; return [[ax + nx * o, low0 - sunk, az + nz * o], [bx + nx * o, low1 - sunk, bz + nz * o], [bx + nx * o, low1 + h, bz + nz * o], [ax + nx * o, low0 + h, az + nz * o]]; };
        const [p, q, r, t] = side(1), [p2, q2, r2, t2] = side(-1);
        quad(p, q, r, t, [nx, 0, nz], a, b, [-sunk, -sunk, h, h], kind, tone, h);
        if (!thin) {
          quad(q2, p2, t2, r2, [-nx, 0, -nz], b, a, [-sunk, -sunk, h, h], kind, tone, h);
          quad(t, r, r2, t2, [0, 1, 0], a, b, [h, h, h, h], kind, tone, h);
          if (s === 0) quad(p2, p, t, t2, [-ux, 0, -uz], a, a + half * 2, [-sunk, -sunk, h, h], kind, tone, h);
          if (s === steps - 1) quad(q, q2, r2, r, [ux, 0, uz], b, b + half * 2, [-sunk, -sunk, h, h], kind, tone, h);
        }
        low0 = low1;
      }
    }
    // Paths and drives lie on the grass, so they come after it.
    if (floor) for (const k of flats.sort((a, b) => all[a] - all[b])) {
      const x = all[k + 1] / 8, z = -all[k + 2] / 8, dx = all[k + 3] / 8 - x, dz = -all[k + 4] / 8 - z, long = Math.hypot(dx, dz), v = all[k + 5], one = (v & 63) * 0.3, two = ((v >> 6) & 63) * 0.3, made = all[k] === LAWN ? 0 : 1 + (v >> 12), shade = Math.abs(Math.sin(all[k + 1] * 12.9 + all[k + 2] * 78.2) * 43758.5) % 1;
      if (long < 0.2) continue;
      const nx = -dz / long, nz = dx / long, across = Math.max(1, Math.ceil(long / STEP)), deep = Math.max(1, Math.ceil(Math.max(one, two) / STEP)), first = lie.position.length / 3;
      for (let i = 0; i <= across; i++) for (let j = 0; j <= deep; j++) {
        const s = i / across, t = (j / deep) * (one + (two - one) * s), px = x + dx * s + nx * t, pz = z + dz * s + nz * t;
        lie.position.push(px, at.ground(px, pz) + 0.03, pz); lie.road.push(s * long, t, made, shade);
        if (i < across && j < deep) { const q = first + i * (deep + 1) + j; lie.index.push(q, q + 1, q + deep + 2, q, q + deep + 2, q + deep + 1); }
      }
    }
    if (floor) { floor.geometry.dispose(); floor.geometry = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(lie.position, 3)).setAttribute("aRoad", new THREE.Float32BufferAttribute(lie.road, 4)).setIndex(lie.index); }
    if (marks) {
      const on = { position: [] as number[], road: [] as number[], index: [] as number[] };
      for (const k of painted) {
        const x = all[k + 1] / 8, z = -all[k + 2] / 8, turn = ((all[k + 3] / 4) * Math.PI) / 180, half = (all[k + 4] & 255) / 8, long = all[k + 4] > 255 ? 8 : 3.5, sin = Math.sin(turn), cos = -Math.cos(turn), first = on.position.length / 3, wide = Math.max(4, Math.ceil(half * 1.4)), rows = Math.ceil(long * 2);
        for (let i = 0; i <= wide; i++) for (let j = 0; j <= rows; j++) {
          const u = (i / wide) * 2 * half - half, v = (j / rows) * 2 * long - long, px = x + sin * v - cos * u, pz = z + cos * v + sin * u;
          on.position.push(px, at.ground(px, pz) + 0.035, pz); on.road.push(u, v, all[k] === ZEBRA ? 5 : 6, half / 8);
          if (i < wide && j < rows) { const q = first + i * (rows + 1) + j; on.index.push(q, q + 1, q + rows + 2, q, q + rows + 2, q + rows + 1); }
        }
      }
      marks.geometry.dispose(); marks.geometry = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(on.position, 3)).setAttribute("aRoad", new THREE.Float32BufferAttribute(on.road, 4)).setIndex(on.index);
    }
    mesh!.geometry.dispose();
    mesh!.geometry = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(position, 3)).setAttribute("normal", new THREE.Float32BufferAttribute(normal, 3)).setAttribute("aAt", new THREE.Float32BufferAttribute(where, 4)).setAttribute("aHigh", new THREE.Float32BufferAttribute(high, 1)).setIndex(index);
    parked.sort((a, b) => a.far - b.far);
    const post = new THREE.Object3D();
    for (const m of props.values()) m.count = 0;
    for (const { x, z, turn, kind } of standing.sort((a, b) => a.far - b.far)) {
      const m = props.get(kind);
      if (!m || m.count >= m.instanceMatrix.count) continue;
      post.position.set(x, at.ground(x, z), z); post.rotation.y = Math.PI - turn; post.updateMatrix();
      m.setMatrixAt(m.count++, post.matrix);
    }
    for (const m of props.values()) { m.visible = m.count > 0; m.instanceMatrix.needsUpdate = true; }
    const seat = new THREE.Object3D(), ahead = new THREE.Vector3(), count = [0, 0];
    seat.rotation.order = "YXZ";
    for (const c of parked) {
      const which = c.far < CLOSE && count[0] < 40 ? 0 : 1, m = cars[which], i = count[which];
      if (i >= m.instanceMatrix.count) continue;
      ahead.set(Math.sin(c.turn), 0, -Math.cos(c.turn));
      const nose = at.ground(c.x + ahead.x * 1.3, c.z + ahead.z * 1.3), tail = at.ground(c.x - ahead.x * 1.3, c.z - ahead.z * 1.3), number = Math.floor(c.tone * 997);
      seat.position.set(c.x, (nose + tail) / 2 + 0.02, c.z);
      seat.rotation.set(-Math.atan2(nose - tail, 2.6), Math.atan2(ahead.x, ahead.z), 0);
      if (which) seat.scale.setScalar(0.5); else seat.scale.set(...sizeOf(number));
      seat.updateMatrix();
      m.setMatrixAt(i, seat.matrix);
      m.setColorAt(i, new THREE.Color(PAINTS[number % PAINTS.length]));
      count[which]++;
    }
    cars.forEach((m, i) => { m.count = count[i]; m.visible = count[i] > 0; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; flock(m, 1.8, 2.6); });
  };

  return {
    /** Starts over in this city. Places without gardens of their own stay as they are. */
    async show(view: CityView, id: string) {
      clear();
      const at = stageOf(view), turn = ++asked;
      if (!/^gb\//.test(id)) return;
      const file = await fetch(`${BASE}/${id}/gardens.bin`).then((r) => (r.ok && !/html/.test(r.headers.get("content-type") ?? "") ? r.arrayBuffer() : null)).catch(() => null);
      if (!file || turn !== asked) return;
      const all = new Int16Array(file.slice(0, file.byteLength - (file.byteLength % (SIZE * 2))));
      for (let k = 0; k < all.length; k += SIZE) { const key = `${Math.floor(all[k + 1] / 8 / CELL)},${Math.floor(-all[k + 2] / 8 / CELL)}`, list = cells.get(key); if (list) list.push(k); else cells.set(key, [k]); }
      const light = at.light, uFar = { value: 6000 };
      mesh = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.ShaderMaterial({ vertexShader: vertex, fragmentShader: fragment, side: THREE.DoubleSide, uniforms: { uSun: light.uSun, uBeam: light.uBeam, uShade: light.uShade, uHorizon: light.uHorizon, uReach: { value: REACH } } }));
      if (floorFragment) {
        floor = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.ShaderMaterial({ defines: at.skin.defines, vertexShader: streetVertex, fragmentShader: floorFragment, uniforms: { ...at.skin.uniforms, uWalk: { value: 0 } }, side: THREE.DoubleSide, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8 }));
        marks = new THREE.Mesh(new THREE.BufferGeometry(), floor.material.clone());
        marks.material.uniforms = floor.material.uniforms;
        // Over the photo of the ground and under the street, and paint over it.
        floor.renderOrder = 5.05; marks.renderOrder = 5.3;
      }
      const car = (geometry: THREE.BufferGeometry, defines: Record<string, number>, most: number) => { const m = new THREE.InstancedMesh(geometry, new THREE.ShaderMaterial({ transparent: true, defines, vertexShader: carVertex, fragmentShader: carFragment, uniforms: { ...light, uFar } }), most); m.count = 0; m.setColorAt(0, new THREE.Color("#fff"));
        // After the street, because the shadow under a car hides what comes later.
        m.renderOrder = 6;
        return m;
      };
      cars = [car(nearCar(), { CLOSE: 1 }, 40), car(farCar(), {}, 160)];
      const have = new Set<number>(), paint = new THREE.ShaderMaterial({ transparent: true, vertexShader: propVertex, fragmentShader: propFragment, uniforms: { uSun: light.uSun, uBeam: light.uBeam, uShade: light.uShade, uSky: light.uSky, uReach: { value: REACH } } });
      for (let k = 0; k < all.length; k += SIZE) if (all[k] > STUDS) have.add(all[k]);
      for (const kind of have) { const p = PROPS[kind]; if (!p) continue; const m = new THREE.InstancedMesh(p[0](), paint, p[1]); m.count = 0; m.renderOrder = 6; props.set(kind, m); }
      for (const m of [mesh, floor, marks, ...cars, ...props.values()]) if (m) { m.frustumCulled = false; at.scene.add(m); }
      center = view.place.center; stage = at; data = all;
    },
    /** Keeps what is drawn around this spot. */
    follow(lat: number, lon: number) {
      if (!stage || !data) return;
      const x = (lon - center[1]) * 111_320 * Math.cos((center[0] * Math.PI) / 180), z = (center[0] - lat) * 111_320;
      if (Math.hypot(x - cx, z - cz) < AGAIN) return;
      cx = x; cz = z;
      build(stage, data);
    },
  };
}
