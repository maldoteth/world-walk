import * as THREE from "three";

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

/** A limb from one spot to another, thinner toward its end. */
const limb = (a: THREE.Vector3, b: THREE.Vector3, r0: number, r1: number, sides: number) => {
  const d = b.clone().sub(a), g = new THREE.CylinderGeometry(r1, r0, d.length(), sides, 1, true).translate(0, d.length() / 2, 0);
  return g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())).translate(a.x, a.y, a.z);
};

const ball = (detail: number, [x, y, z, r]: readonly [number, number, number, number], size: number) => new THREE.IcosahedronGeometry(1, detail).scale(r * size, r * size * 0.92, r * size).translate(x, y, z);

/** A tree to stand under: a trunk that forks, and boughs made of sprays of leaves around a dark middle. */
function leafy() {
  const out = start(), v = THREE.Vector3, fork = new v(0.008, 0.3, -0.005), up = new v(0, 1, 0);
  add(out, limb(new v(0, -0.02, 0), fork, 0.03, 0.019, 8), 0);
  for (const b of BOUGHS) add(out, limb(fork, new v(b[0] * 0.85, b[1] - 0.02, b[2] * 0.85), 0.013, 0.004, 5), 0);
  for (const b of BOUGHS) add(out, ball(0, b, 0.66), 1);
  let k = 0;
  for (const [x, y, z, r] of BOUGHS) {
    const many = Math.round(26 * (r / 0.19) ** 2);
    for (let i = 0; i < many; i++, k++) {
      // Spread evenly over the bough, each spray leaning its own way.
      const h = 1 - (2 * (i + 0.5)) / many, a = i * 2.39996 + x * 9, s = Math.sqrt(1 - h * h), n = new v(s * Math.cos(a), h, s * Math.sin(a));
      const at = new v(x, y, z).addScaledVector(new v(n.x, n.y * 0.92, n.z), r * (0.8 + 0.24 * roll(k, 1)));
      const face = n.clone().add(new v(roll(k, 2) - 0.5, roll(k, 3) - 0.35, roll(k, 4) - 0.5).multiplyScalar(1.1)).normalize();
      const side = new v().crossVectors(Math.abs(face.y) > 0.95 ? new v(1, 0, 0) : up, face).normalize(), top = new v().crossVectors(face, side), turn = roll(k, 5) * 6.283;
      const c = side.clone().multiplyScalar(Math.cos(turn)).addScaledVector(top, Math.sin(turn)), d = top.clone().multiplyScalar(Math.cos(turn)).addScaledVector(side, -Math.sin(turn)), size = 0.062 + 0.03 * roll(k, 6), m = outward(at.x, at.y, at.z, n);
      for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) {
        out.position.push(at.x + (c.x * p + d.x * q) * size, at.y + (c.y * p + d.y * q) * size, at.z + (c.z * p + d.z * q) * size);
        out.normal.push(m.x, m.y, m.z);
        out.leaf.push(1);
        out.card.push((p + 1) / 2, (q + 1) / 2, 1);
      }
    }
  }
  return finish(out);
}

/** From the next street: the same boughs, as plain lumps. */
function middling() {
  const out = start();
  for (const b of BOUGHS) add(out, ball(0, b, 1.08), 1);
  add(out, new THREE.CylinderGeometry(0.014, 0.028, 0.45, 4, 1, true).translate(0, 0.22, 0), 0);
  return finish(out);
}

/** From a few streets away, and from across town, where a tree is a few dots wide. The corners that belong to these say so, because close trees take their place. */
function plain(crown: THREE.BufferGeometry) {
  const out = start();
  add(out, crown.scale(0.35, 0.38, 0.35).translate(0, 0.61, 0), 1);
  add(out, new THREE.CylinderGeometry(0.014, 0.028, 0.45, 3, 1, true).translate(0, 0.22, 0), 0);
  out.card = out.card.map((_, i) => (i % 3 === 2 ? -1 : 0));
  return finish(out);
}

/** From across town: a flat round crown. It lies level, which is the shape of its shadow, and `treeFacing` turns it to the camera. */
function dot() {
  const g = plain(new THREE.CircleGeometry(1, 6).rotateX(-Math.PI / 2).toNonIndexed()), corner = [0, 1, 2, 3, 4, 5].map((i) => (i * Math.PI) / 3);
  // Four triangles are enough for six corners.
  const crown = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]].flat(), trunk = 18, out = start(), { position, normal, aLeaf, aCard } = g.attributes;
  for (const k of crown) {
    const x = Math.cos(corner[k]), y = Math.sin(corner[k]);
    out.position.push(0.37 * x, 0.61, 0.37 * y);
    out.normal.push(0, 1, 0);
    out.leaf.push(1);
    out.card.push(x, y, -2);
  }
  for (let i = trunk; i < position.count; i++) {
    out.position.push(position.getX(i), position.getY(i), position.getZ(i));
    out.normal.push(normal.getX(i), normal.getY(i), normal.getZ(i));
    out.leaf.push(aLeaf.getX(i));
    out.card.push(aCard.getX(i), aCard.getY(i), aCard.getZ(i));
  }
  g.dispose();
  return finish(out);
}

/** The shapes from OpenCities' tree-shapes.mjs that are broad: the usual one, round, spreading, oval and red. */
export const broad = (shape: number) => shape === 0 || shape === 1 || shape === 6 || shape === 7 || shape === 10;

/** Broad trees for the whole map, 800 meters of it at a time. */
export const farTrees = () => [plain(new THREE.IcosahedronGeometry(1, 0)), dot()];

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

/** Up to this many trees in view get leaves, and boughs. On a phone, and in a headset, which draws everything twice, a third of that. */
const LEAFY = 240, BOUGHS_MOST = 1200;
/** How far leaves and boughs may reach, in meters. Where trees are dense, they reach less far. */
const NEAR = [150, 120, 95, 75, 58, 45, 34], MID = [900, 700, 540, 420, 330, 260, 200, 150];
export type Wood = { middle: THREE.Vector3; /** Where each tree stands, how tall it is and its own number. */ spots: Float32Array; /** The ground under it. */ under: Float32Array };

/** The trees around the eye, each with as much detail as anyone can see from there. Only these cost much to draw, so a forest is as light as a street. */
export function grove(scene: THREE.Scene, material: THREE.Material, around: { value: THREE.Vector4 }, few: boolean) {
  const woods = new Set<Wood>(), most = [LEAFY, BOUGHS_MOST].map((n) => (few ? Math.round(n / 3) : n));
  const sets = [leafy(), middling()].map((shape, i) => {
    const g = new THREE.InstancedBufferGeometry(), [tree, feet] = [4, 3].map((size) => new THREE.InstancedBufferAttribute(new Float32Array(most[i] * size), size).setUsage(THREE.DynamicDrawUsage));
    for (const [name, values] of Object.entries(shape.attributes)) g.setAttribute(name, values);
    g.setAttribute("aTree", tree).setAttribute("aGround", feet);
    g.instanceCount = 0;
    const mesh = new THREE.Mesh(g, material);
    mesh.renderOrder = 11;
    // It is always around the eye.
    mesh.frustumCulled = false;
    mesh.visible = false;
    scene.add(mesh);
    return { g, mesh, tree, feet };
  });
  const last = new THREE.Vector3(Infinity, 0, 0), looked = new THREE.Vector2();
  let changed = true, found = new Float32Array(4096);
  return {
    add(w: Wood) { woods.add(w); changed = true; return w; },
    remove(w: Wood) { woods.delete(w); changed = true; },
    follow(eye: THREE.Vector3, target: THREE.Vector3) {
      let ex = target.x - eye.x, ez = target.z - eye.z;
      const level = Math.hypot(ex, ez);
      // Looking straight down, every side is in view.
      if (level < 0.35 * Math.abs(target.y - eye.y) || level < 0.01) ex = ez = 0; else { ex /= level; ez /= level; }
      if (!changed && eye.distanceTo(last) < 4 && Math.hypot(ex - looked.x, ez - looked.y) < 0.07) return;
      changed = false;
      last.copy(eye);
      looked.set(ex, ez);
      const reach = MID[0], all: { spots: Float32Array; under: Float32Array; i: number }[] = [];
      let n = 0;
      const nears = NEAR.map(() => 0), mids = MID.map(() => 0);
      for (const w of woods) {
        // Half of a square's diagonal, and a bit.
        if (Math.hypot(w.middle.x - eye.x, w.middle.z - eye.z) > reach + 580) continue;
        for (let i = 0; i < w.spots.length / 4; i++) {
          const x = w.spots[i * 4] - eye.x, z = w.spots[i * 4 + 1] - eye.z, flat = Math.hypot(x, z);
          if (flat > reach) continue;
          // What stands well outside the view costs nothing.
          if ((ex || ez) && flat > 30 && x * ex + z * ez < flat * 0.4) continue;
          const away = Math.hypot(flat, w.under[i * 3] - eye.y);
          for (let k = 0; k < NEAR.length && away < NEAR[k]; k++) nears[k]++;
          for (let k = 0; k < MID.length && away < MID[k]; k++) mids[k]++;
          if (away >= reach) continue;
          if (found.length < n + 1) { const more = new Float32Array(found.length * 2); more.set(found); found = more; }
          found[n] = away;
          all[n++] = { spots: w.spots, under: w.under, i };
        }
      }
      const fits = (counts: number[], reaches: number[], limit: number) => { const k = counts.findIndex((c) => c <= limit); return k < 0 ? 0 : reaches[k]; };
      const near = fits(nears, NEAR, most[0]), far = Math.max(near, fits(mids, MID, most[1]));
      const put = [0, 0];
      for (let k = 0; k < n; k++) {
        const away = found[k];
        if (away >= far) continue;
        const s = away < near ? 0 : 1, { tree, feet } = sets[s], at = put[s];
        if (at >= most[s]) continue;
        put[s]++;
        const { spots, under, i } = all[k];
        for (let j = 0; j < 4; j++) tree.array[at * 4 + j] = spots[i * 4 + j];
        for (let j = 0; j < 3; j++) feet.array[at * 3 + j] = under[i * 3 + j];
      }
      sets.forEach(({ g, mesh, tree, feet }, s) => {
        g.instanceCount = put[s];
        mesh.visible = put[s] > 0;
        for (const a of [tree, feet]) { a.clearUpdateRanges(); a.addUpdateRange(0, put[s] * a.itemSize); a.needsUpdate = true; }
      });
      around.value.set(eye.x, eye.y, eye.z, far);
    },
    dispose() { for (const { g, mesh } of sets) { scene.remove(mesh); g.dispose(); } },
  };
}

/** One spray of leaves, drawn once: how light each leaf is, and where there is none. */
export function leafSpray() {
  const size = 256, canvas = document.createElement("canvas"), c = canvas.getContext("2d")!;
  canvas.width = canvas.height = size;
  c.clearRect(0, 0, size, size);
  for (let i = 0; i < 150; i++) {
    const a = roll(i, 11) * 6.283, far = Math.sqrt(roll(i, 12)) * size * 0.41, long = 13 + 9 * roll(i, 13), light = Math.round(95 + 145 * (i / 150) * (0.6 + 0.4 * roll(i, 14)));
    c.save();
    c.translate(size / 2 + Math.cos(a) * far, size / 2 + Math.sin(a) * far);
    c.rotate(a + (roll(i, 15) - 0.5) * 2.2);
    c.fillStyle = `rgb(${light},${light},${light})`;
    c.beginPath();
    c.moveTo(-long, 0);
    c.quadraticCurveTo(0, -long * 0.62, long, 0);
    c.quadraticCurveTo(0, long * 0.62, -long, 0);
    c.fill();
    c.strokeStyle = `rgba(30,30,30,.35)`;
    c.beginPath(); c.moveTo(-long, 0); c.lineTo(long, 0); c.stroke();
    c.restore();
  }
  const t = new THREE.CanvasTexture(canvas);
  t.anisotropy = 4;
  return t;
}

/** The flat crowns across town face the camera, and are lit as if they were round. */
export const treeFacing = /* glsl */ `
    if (aCard.z < -1.5) {
      vec3 right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), above = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]), toward = vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]);
      vec2 out2 = aCard.xy * (aTree.z - 100.0 * shapeOf()) * uGrown * (0.85 + 0.4 * fract(aTree.w * 17.3)) * vec2(0.37, 0.385);
      vPos = stand(vec3(0.0, 0.61, 0.0), turn) + right * out2.x + above * out2.y;
      vNormal2 = right * aCard.x + above * aCard.y + toward * 0.75;
    }
`;

/** The plain trees of the whole map step aside for the ones around the eye. */
export const treeAside = /* glsl */ `
    if (aCard.z < -0.5 && distance(vec3(aTree.x, aGround.x, aTree.y), uAround.xyz) < uAround.w) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
`;

/** Leaf by leaf close up, and greens that differ from tree to tree. */
export const treeLeaves = /* glsl */ `
    bool spray = vCard.z > 0.5;
    vec4 leaf = vec4(0.62);
    if (spray) {
      leaf = texture2D(uLeaves, vCard.xy);
      // Small copies of a cutout fade away, so far ones keep more of it.
      if (leaf.a < mix(0.45, 0.16, smoothstep(25.0, 160.0, vDist))) discard;
    }
`;
export const treeGreen = /* glsl */ `
    float sort = fract(vSeed * 7.31), tone = fract(vSeed * 3.77);
    vec3 green = sort < 0.40 ? mix(vec3(0.27, 0.34, 0.16), vec3(0.35, 0.42, 0.19), tone) : sort < 0.72 ? mix(vec3(0.30, 0.36, 0.17), vec3(0.38, 0.43, 0.22), tone) : sort < 0.975 ? mix(vec3(0.23, 0.30, 0.17), vec3(0.32, 0.38, 0.24), tone) : mix(vec3(0.27, 0.19, 0.17), vec3(0.34, 0.29, 0.17), tone);
    if (spray) green *= 0.62 + 0.75 * leaf.r;
`;
