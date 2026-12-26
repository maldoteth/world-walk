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
  for (const b of BOUGHS) add(out, ball(b[3] > 0.2 ? 1 : 0, b, 1.06), 1);
  add(out, new THREE.CylinderGeometry(0.014, 0.028, 0.45, 4, 1, true).translate(0, 0.22, 0), 0);
  return finish(out);
}

/** From across town, where a tree is a few dots wide. */
function plain() {
  const out = start();
  add(out, new THREE.IcosahedronGeometry(1, 0).scale(0.35, 0.38, 0.35).translate(0, 0.61, 0), 1);
  add(out, new THREE.CylinderGeometry(0.014, 0.028, 0.45, 3, 1, true).translate(0, 0.22, 0), 0);
  return finish(out);
}

/** Broad trees: close, near and far. */
export const broadTrees = () => [leafy(), middling(), plain()];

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
