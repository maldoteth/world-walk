import * as THREE from "three";
import { around as seen } from "./behind.ts";

/** The same number from 0 to 1 every time. */
const roll = (i: number, salt: number) => { const x = Math.sin(i * 12.9898 + salt * 78.233) * 43758.5453; return x - Math.floor(x); };
/** Where the leaves of a broad tree one meter tall sit: middle and size of each bough. */
const BOUGHS = [[0, 0.74, 0, 0.23], [0.17, 0.6, 0.07, 0.19], [-0.15, 0.62, 0.11, 0.19], [0.03, 0.58, -0.18, 0.18], [-0.1, 0.46, -0.06, 0.18], [0.1, 0.46, 0.15, 0.16]] as const;

type Out = { position: number[]; normal: number[]; leaf: number[]; card: number[] };
const start = (): Out => ({ position: [], normal: [], leaf: [], card: [] });
const finish = ({ position, normal, leaf, card }: Out) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(position, 3));
  g.setAttribute("normal", new THREE.Float32BufferAttribute(normal, 3));
  g.setAttribute("aLeaf", new THREE.Float32BufferAttribute(leaf, 1));
  g.setAttribute("aCard", new THREE.Float32BufferAttribute(card, 3));
  return g;
};

/** Leaves are lit as one round crown, with a little of each bough's own shape. */
function outward(x: number, y: number, z: number, own: THREE.Vector3) {
  return new THREE.Vector3(x, (y - 0.52) * 1.1, z).normalize().multiplyScalar(0.6).addScaledVector(own, 0.4).normalize();
}

function add(out: Out, g: THREE.BufferGeometry, leaf: number) {
  const flat = g.index ? g.toNonIndexed() : g, p = flat.attributes.position, own = flat.attributes.normal, n = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    out.position.push(p.getX(i), p.getY(i), p.getZ(i));
    n.fromBufferAttribute(own, i);
    if (leaf) n.copy(outward(p.getX(i), p.getY(i), p.getZ(i), n));
    out.normal.push(n.x, n.y, n.z);
    out.leaf.push(leaf);
    out.card.push(0, 0, 0);
  }
}

const ball = (detail: number, [x, y, z, r]: readonly [number, number, number, number], size: number) => new THREE.IcosahedronGeometry(1, detail).scale(r * size, r * size * 0.92, r * size).translate(x, y, z);

/** From the next street: a tree as a few lumps. Closer than that, OpenCities draws every leaf. */
function middling() {
  const out = start();
  for (const b of BOUGHS) add(out, ball(0, b, 1.08), 1);
  add(out, new THREE.CylinderGeometry(0.014, 0.028, 0.45, 4, 1, true).translate(0, 0.22, 0), 0);
  return finish(out);
}

/** From a few streets away: a crown of twenty sides. Its corners say with a card below zero that close trees take their place. */
function plain() {
  const ball = new THREE.IcosahedronGeometry(1, 0), at = ball.attributes.position, corners: number[][] = [], order: number[] = [], n = new THREE.Vector3();
  // Sides share their corners, because a town has a hundred thousand of these and every corner costs.
  for (let i = 0; i < at.count; i++) {
    const p = [at.getX(i), at.getY(i), at.getZ(i)], known = corners.findIndex((c) => Math.hypot(c[0] - p[0], c[1] - p[1], c[2] - p[2]) < 0.01);
    order.push(known < 0 ? corners.push(p) - 1 : known);
  }
  const out = start();
  for (const [x, y, z] of corners) {
    const spot = [x * 0.35, y * 0.38 + 0.61, z * 0.35];
    out.position.push(...spot);
    n.set(x, y, z);
    out.normal.push(...outward(spot[0], spot[1], spot[2], n).toArray());
    out.leaf.push(1);
    out.card.push(0, 0, -1);
  }
  ball.dispose();
  return withTrunk(out, order, -1);
}
/** Both far shapes end with a plain trunk, which only a headset draws. */
function withTrunk(out: Out, order: number[], card: number) {
  const leaves = order.length, before = out.leaf.length, trunk = new THREE.CylinderGeometry(0.014, 0.028, 0.45, 3, 1, true).translate(0, 0.22, 0);
  add(out, trunk, 0);
  for (let i = before; i < out.leaf.length; i++) { order.push(i); out.card[i * 3 + 2] = card; }
  trunk.dispose();
  const g = finish(out).setIndex(order);
  g.userData.crown = leaves;
  return g;
}

/** From across town, where a tree is a few dots wide: a flat round crown. It lies level, which is the shape of its shadow, and `treeFacing` turns it to the camera. */
function dot() {
  const out = start();
  for (let i = 0; i < 6; i++) {
    const x = Math.cos((i * Math.PI) / 3), y = Math.sin((i * Math.PI) / 3);
    out.position.push(0.37 * x, 0.61, 0.37 * y);
    out.normal.push(0, 1, 0);
    out.leaf.push(1);
    out.card.push(x, y, -2);
  }
  // Four triangles are enough for six corners.
  return withTrunk(out, [0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5], -1);
}

/** The shapes from OpenCities' tree-shapes.mjs that are broad: the usual one, round, spreading, oval and red. */
export const broad = (shape: number) => shape === 0 || shape === 1 || shape === 6 || shape === 7 || shape === 10;

/** Broad trees for the whole map, 800 meters of it at a time. */
export const farTrees = () => [plain(), dot()];

/** How tall a tree is, in meters. Its shape is written in the hundreds. */
const heightOf = (z: number) => z % 100;
/** How many smaller squares a square of trees has along each side. Houses usually hide some of them and not others. */
const SPLIT = 6;
type Forest = THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial> & { userData: { patches?: Patch[] } };
type Patch = { box: THREE.Box3; which: number[]; mesh?: THREE.Mesh<THREE.InstancedBufferGeometry> };

/** Notes which trees of a square stand in which smaller square. */
export function patched(mesh: THREE.Mesh, size: number) {
  const { aTree, aGround } = mesh.geometry.attributes, patches = new Map<number, Patch>(), corner = new THREE.Vector3();
  for (let i = 0; i < aTree.count; i++) {
    const x = aTree.getX(i), z = aTree.getY(i), tall = heightOf(aTree.getZ(i)) * 1.3, wide = tall * 0.45, foot = aGround.getX(i), key = Math.floor((x / size) * SPLIT) * 100_000 + Math.floor((z / size) * SPLIT);
    let p = patches.get(key);
    if (!p) patches.set(key, (p = { box: new THREE.Box3(), which: [] }));
    p.which.push(i);
    p.box.expandByPoint(corner.set(x - wide, foot - 1, z - wide)).expandByPoint(corner.set(x + wide, foot + tall, z + wide));
  }
  mesh.userData.patches = [...patches.values()];
}
/** One smaller square of trees by itself. It is made when houses first hide its neighbors. */
function alone(whole: Forest, p: Patch) {
  const from = whole.geometry, g = new THREE.InstancedBufferGeometry();
  for (const [name, values] of Object.entries(from.attributes)) {
    if (!(values as THREE.InstancedBufferAttribute).isInstancedBufferAttribute) { g.setAttribute(name, values); continue; }
    const { itemSize, array } = values as THREE.InstancedBufferAttribute, own = new Float32Array(p.which.length * itemSize);
    p.which.forEach((i, k) => { for (let j = 0; j < itemSize; j++) own[k * itemSize + j] = array[i * itemSize + j]; });
    g.setAttribute(name, new THREE.InstancedBufferAttribute(own, itemSize));
  }
  g.setIndex(from.index);
  g.boundingBox = p.box;
  g.boundingSphere = p.box.getBoundingSphere(new THREE.Sphere());
  const mesh = new THREE.Mesh(g, whole.material);
  mesh.renderOrder = whole.renderOrder;
  mesh.layers.mask = 0;
  // Its square may be let go of, and takes its patches along.
  from.addEventListener("dispose", () => g.dispose());
  whole.add(mesh);
  return mesh;
}
/** Shows only the patches of a square of trees that can be seen, and says whether they stand in for it now. */
export function patchwork(whole: THREE.Object3D, unseen: (box: THREE.Box3) => boolean, spare: { left: number }) {
  const forest = whole as Forest, patches = forest.userData.patches!, { x, y, z, w } = (forest.geometry.attributes.aCard ? forest.material.uniforms.uAround.value : { x: 0, y: 0, z: 0, w: 0 }) as THREE.Vector4;
  // The plain trees around the eye step aside for the ones with boughs, so a patch of them would be drawn for nothing.
  const aside = ({ min, max }: THREE.Box3) => w > 0 && Math.hypot(Math.max(x - min.x, max.x - x), Math.max(y - min.y, max.y - y), Math.max(z - min.z, max.z - z)) < w;
  const seen = patches.filter(({ box }) => !unseen(box) && !aside(box));
  if (seen.length === patches.length) return null;
  for (const p of seen) if (!p.mesh) { if (spare.left <= 0) return null; spare.left -= p.which.length; p.mesh = alone(forest, p); }
  const share = forest.geometry.instanceCount / forest.geometry.attributes.aTree.count, { start, count } = forest.geometry.drawRange;
  return seen.map((p) => { const g = p.mesh!.geometry; g.instanceCount = Math.ceil(p.which.length * share); g.setDrawRange(start, count); return p.mesh!; });
}

/** Puts the trees of one square in an even mix, four numbers for each, so any first part of them is spread over all of it. */
export function mixed(numbers: number[]) {
  for (let i = numbers.length / 4 - 1; i > 0; i--) {
    const j = Math.floor(roll(i, 21) * (i + 1));
    for (let k = 0; k < 4; k++) [numbers[i * 4 + k], numbers[j * 4 + k]] = [numbers[j * 4 + k], numbers[i * 4 + k]];
  }
}
/** Kilometers away, trees are smaller than a dot of the screen and the photo shows them too, so only some of them are drawn. */
export function thin(g: THREE.BufferGeometry, away: number) {
  const i = g as THREE.InstancedBufferGeometry, all: number = (i.userData.all ??= i.instanceCount);
  i.instanceCount = Math.ceil(all * (away < 2600 ? 1 : 0.6));
}

/** Up to this many trees in view get boughs. On a phone, and in a headset, which draws everything twice, a third of that. */
const MOST = 1200;
/** How far boughs may reach, in meters. Where trees are dense, they reach less far. */
const MID = [900, 700, 540, 420, 330, 260, 200, 150];
export type Wood = { middle: THREE.Vector3; /** Where each tree stands, how tall it is and its own number. */ spots: Float32Array; /** The ground under it. */ under: Float32Array };

/** The trees around the eye have boughs, and the plain ones of the whole map step aside for them. Only these cost much to draw, so a forest is as light as a street. */
export function boughs(scene: THREE.Scene, material: THREE.Material, around: { value: THREE.Vector4 }, few: boolean) {
  const woods = new Set<Wood>(), most = few ? Math.round(MOST / 3) : MOST, shape = middling();
  const g = new THREE.InstancedBufferGeometry(), [tree, feet] = [4, 3].map((size) => new THREE.InstancedBufferAttribute(new Float32Array(most * size), size).setUsage(THREE.DynamicDrawUsage));
  for (const [name, values] of Object.entries(shape.attributes)) g.setAttribute(name, values);
  g.setAttribute("aTree", tree).setAttribute("aGround", feet);
  g.instanceCount = 0;
  const mesh = new THREE.Mesh(g, material);
  mesh.renderOrder = 11;
  // It is always around the eye.
  mesh.frustumCulled = false;
  mesh.visible = false;
  scene.add(mesh);
  const last = new THREE.Vector3(Infinity, 0, 0), looked = new THREE.Vector2();
  /** The trees near enough and in view, whether or not houses hide them: how far each is, and where it is written. */
  let close: { spots: Float32Array; under: Float32Array; i: number; away: number }[] = [], changed = true, turn = -1;
  return {
    add(w: Wood) { woods.add(w); changed = true; return w; },
    remove(w: Wood) { woods.delete(w); changed = true; },
    follow(eye: THREE.Vector3, target: THREE.Vector3) {
      let ex = target.x - eye.x, ez = target.z - eye.z;
      const level = Math.hypot(ex, ez), reach = MID[0];
      // Looking straight down, every side is in view.
      if (level < 0.35 * Math.abs(target.y - eye.y) || level < 0.01) ex = ez = 0; else { ex /= level; ez /= level; }
      const moved = changed || eye.distanceTo(last) >= 4 || Math.hypot(ex - looked.x, ez - looked.y) >= 0.07;
      if (!moved && turn === seen.turn) return;
      turn = seen.turn;
      if (moved) {
        changed = false;
        last.copy(eye);
        looked.set(ex, ez);
        close = [];
        for (const w of woods) {
          // Half of a square's diagonal, and a bit.
          if (Math.hypot(w.middle.x - eye.x, w.middle.z - eye.z) > reach + 580) continue;
          for (let i = 0; i < w.spots.length / 4; i++) {
            const x = w.spots[i * 4] - eye.x, z = w.spots[i * 4 + 1] - eye.z, flat = Math.hypot(x, z);
            if (flat > reach) continue;
            // What stands well outside the view costs nothing.
            if ((ex || ez) && flat > 30 && x * ex + z * ez < flat * 0.4) continue;
            const away = Math.hypot(flat, w.under[i * 3] - eye.y);
            if (away < reach) close.push({ spots: w.spots, under: w.under, i, away });
          }
        }
      }
      const inView = close.filter(({ spots, under, i }) => { const tall = heightOf(spots[i * 4 + 2]) * 1.3; return !seen.hidesTree(spots[i * 4] - eye.x, spots[i * 4 + 1] - eye.z, under[i * 3] + tall - eye.y, tall * 0.4); });
      const counts = MID.map(() => 0);
      for (const { away } of inView) for (let k = 0; k < MID.length && away < MID[k]; k++) counts[k]++;
      const k = counts.findIndex((c) => c <= most), far = k < 0 ? 0 : MID[k];
      let put = 0;
      for (const { spots, under, i, away } of inView) {
        if (away >= far || put === most) continue;
        for (let j = 0; j < 4; j++) tree.array[put * 4 + j] = spots[i * 4 + j];
        for (let j = 0; j < 3; j++) feet.array[put * 3 + j] = under[i * 3 + j];
        put++;
      }
      g.instanceCount = put;
      mesh.visible = put > 0;
      for (const a of [tree, feet]) { a.clearUpdateRanges(); a.addUpdateRange(0, put * a.itemSize); a.needsUpdate = true; }
      around.value.set(eye.x, eye.y, eye.z, far);
    },
    dispose() { scene.remove(mesh); g.dispose(); },
  };
}

/** The flat crowns across town face the camera, and are lit as if they were round. */
export const treeFacing = /* glsl */ `
    if (aCard.z < -1.5) {
      vec3 right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), above = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]), toward = vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]);
      vec2 out2 = aCard.xy * (aTree.z - 100.0 * shapeOf()) * uGrown * (0.85 + 0.4 * fract(aTree.w * 17.3)) * vec2(0.37, 0.385);
      mat2 turn;
      vPos = stand(vec3(0.0, 0.61, 0.0), turn) + right * out2.x + above * out2.y;
      vNormal2 = right * aCard.x + above * aCard.y + toward * 0.75;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(vPos, 1.0);
    }
`;

/** The plain trees of the whole map step aside for the ones around the eye. */
export const treeAside = /* glsl */ `
    if (aCard.z < -0.5 && distance(vec3(aTree.x, aGround.x, aTree.y), uAround.xyz) < uAround.w) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
`;

/** Greens that differ from tree to tree. */
export const treeGreen = /* glsl */ `
    float sort = fract(vSeed * 7.31), tone = fract(vSeed * 3.77);
    vec3 green = sort < 0.40 ? mix(vec3(0.27, 0.34, 0.16), vec3(0.35, 0.42, 0.19), tone) : sort < 0.72 ? mix(vec3(0.30, 0.36, 0.17), vec3(0.38, 0.43, 0.22), tone) : sort < 0.975 ? mix(vec3(0.23, 0.30, 0.17), vec3(0.32, 0.38, 0.24), tone) : mix(vec3(0.27, 0.19, 0.17), vec3(0.34, 0.29, 0.17), tone);
`;
