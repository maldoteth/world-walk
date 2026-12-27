// Keeps walking smooth on ordinary laptops and phones.
//
// A new kind of surface needs a small program made by the graphics card. Drawing it before that is done stops everything, for seconds on
// some computers. So things made of a new surface join the picture a moment later, once their program is ready.
import * as THREE from "three";
import { type Ahead, sortOut } from "./ahead.ts";
import { lookAround, muster, unseen } from "./behind.ts";
import { patchwork } from "./trees.ts";

type Part = THREE.Object3D & { material?: THREE.Material | THREE.Material[]; geometry?: THREE.BufferGeometry; isMesh?: true; isPoints?: true; isLine?: true; isSprite?: true; isInstancedMesh?: true; instanceColor?: unknown; isSkinnedMesh?: true };
/** Nobody waits longer than this for one, in milliseconds. */
const LONGEST = 12_000;
/** Slower than this, in milliseconds between pictures, and they are drawn a little coarser, down to this many dots for each point of the screen. */
const SLOW = 27, COARSEST = 0.7, SAMPLE = 45;
/** This quick for a while, and they turn finer again. A computer that then can't keep up isn't asked a third time. */
const QUICK = 18, CALM = 4, TRIES = 2;

let sharp = 1;
/** How many dots to draw for each point of the screen. */
export const ratioNow = () => Math.max(Math.min(COARSEST, devicePixelRatio), Math.min(devicePixelRatio, 2) * sharp);
const resizers = new WeakMap<THREE.WebGLRenderer, () => void>();
export const onSharper = (renderer: THREE.WebGLRenderer, resize: () => void) => { resizers.set(renderer, resize); };

/** What a program depends on: the surface, and what the shape brings along. */
const kindOf = (o: Part, m: THREE.Material) => `${m.uuid}${o.isInstancedMesh ? "i" : ""}${o.instanceColor ? "c" : ""}${o.isSkinnedMesh ? "s" : ""}${o.receiveShadow ? "r" : ""}${o.geometry ? Object.keys(o.geometry.attributes).length : ""}`;

/** Plain walls and roofs, for the seconds that a laptop needs to learn bricks, windows and shops. */
const plain = new WeakMap<THREE.Material, THREE.Material>();
/** Paint for walls that needs the same program whether they are fading in or standing there, and whether or not anybody recorded their color. */
export function oneWall(paint: THREE.ShaderMaterialParameters) {
  const make = (defines: object) => {
    const m = new THREE.ShaderMaterial({ ...paint, defines: { ...paint.defines, ...defines } });
    // Three writes "opaque" into the program of anything else that isn't see-through.
    if (!m.transparent) m.blending = THREE.NoBlending;
    Object.assign(m.defaultAttributeValues, { aPaint: [0, 0, 0, 0] });
    return m;
  }, m = make({}), simple = make({ LIGHT: 1 });
  plain.set(m, simple);
  m.addEventListener("dispose", () => simple.dispose());
  return m;
}

const standIns = new WeakMap<THREE.Object3D, THREE.Group>();
/** Every program also depends on how many lamps there are. One arrives with the person who walks, so until then a dark one stands in for it. */
export function sameLamps(scene: THREE.Scene) {
  const group = new THREE.Group();
  group.add(new THREE.HemisphereLight(0, 0, 0), new THREE.DirectionalLight(0, 0));
  standIns.set(scene, group);
  return scene.add(group);
}

export function smooth(renderer: THREE.WebGLRenderer) {
  const ready = new Set<string>(), learning = new Set<string>(), waiting = new Map<string, number>(), held = new Map<Part, { mask: number; kinds: string[]; simple?: THREE.Material; simpleKind?: string }>(), fine = new WeakMap<Part, THREE.Material | THREE.Material[]>(), draw = renderer.render.bind(renderer);
  let last = 0, gaps: number[] = [], calm = 0, tries = 0;
  // Three throws a program away once nothing uses it, and makes it again for the next street that arrives. Each is kept instead.
  const kept = new WeakSet<object>(), keep = () => { for (const p of (renderer.info.programs ?? []) as unknown as { usedTimes: number }[]) if (!kept.has(p)) { kept.add(p); p.usedTimes++; } };
  const release = () => { for (const [o, { mask, kinds }] of held) if (!kinds.some((k) => waiting.has(k))) { o.layers.mask = mask; held.delete(o); } };
  const pace = () => {
    const now = performance.now(), gap = now - last;
    last = now;
    // A map that is still arriving says nothing about the computer.
    if (waiting.size || gap > 300) { gaps = []; return; }
    if (gap < 4) return;
    gaps.push(gap);
    if (gaps.length < SAMPLE) return;
    const middle = gaps.sort((a, b) => a - b)[SAMPLE >> 1];
    gaps = [];
    const before = ratioNow();
    if (middle > SLOW && before > COARSEST) { sharp *= middle > SLOW * 1.7 ? 0.7 : 0.85; if (ratioNow() !== before) resizers.get(renderer)?.(); }
    calm = middle < QUICK && sharp < 1 && tries < TRIES ? calm + 1 : 0;
    if (calm === CALM) { calm = 0; tries++; sharp = Math.min(1, sharp / 0.85); resizers.get(renderer)?.(); }
  };
  renderer.render = (scene, camera) => {
    // Shadows and the painted ground are drawn once and kept, so nothing may be missing from them.
    if (renderer.getRenderTarget()) { draw(scene, camera); return keep(); }
    const houses: Ahead[] = [], veiled: Ahead[] = [], fresh: Part[] = [], first: Part[] = [], now = performance.now(), standIn = standIns.get(scene);
    let lamps = 0;
    if (standIn) standIn.visible = false;
    scene.traverseVisible((o: Part) => {
      if ((o as { isHemisphereLight?: true }).isHemisphereLight) lamps++;
      if ((o as Ahead).ahead) { sortOut(o as Ahead, camera); houses.push(o as Ahead); }
      else if (o.userData.veiled) veiled.push(o as Ahead);
      else if (o.userData.flock) muster(o as THREE.InstancedMesh, camera);
      // Nearly everything was looked at before.
      if (!o.material || fine.get(o) === o.material || held.has(o) || !(o.isMesh || o.isPoints || o.isLine || o.isSprite)) return;
      const kinds = (Array.isArray(o.material) ? o.material : [o.material]).map((m) => kindOf(o, m));
      if (kinds.every((k) => ready.has(k))) { fine.set(o, o.material); return; }
      if (kinds.some((k) => !ready.has(k) && !waiting.has(k))) fresh.push(o);
      const simple = Array.isArray(o.material) ? undefined : plain.get(o.material), simpleKind = simple && kindOf(o, simple);
      held.set(o, { mask: o.layers.mask, kinds, simple, simpleKind });
      for (const k of kinds) if (!ready.has(k) && !waiting.has(k)) waiting.set(k, now);
      if (simple && !ready.has(simpleKind!) && !learning.has(simpleKind!)) { learning.add(simpleKind!); first.push(o); }
    });
    if (standIn) standIn.visible = !lamps;
    for (const o of fresh) {
      const kinds = held.get(o)!.kinds, done = () => { for (const k of kinds) { waiting.delete(k); ready.add(k); } release(); };
      setTimeout(done, LONGEST);
      renderer.compileAsync(o, camera, scene as THREE.Scene).then(done, done);
    }
    // Until bricks and windows are ready, walls stand there in their plain color. That takes a moment too, and nothing hides what is behind them before.
    for (const o of first) {
      const { simple, simpleKind } = held.get(o)!, twin = new THREE.Mesh(o.geometry, simple);
      twin.receiveShadow = o.receiveShadow;
      const done = () => { ready.add(simpleKind!); };
      renderer.compileAsync(twin, camera, scene as THREE.Scene).then(done, done);
    }
    const swapped: [Part, THREE.Material][] = [];
    for (const [o, { mask, simple, simpleKind }] of held) {
      const stands = simple && ready.has(simpleKind!);
      o.layers.mask = stands ? mask : 0;
      if (stands) { swapped.push([o, o.material as THREE.Material]); o.material = simple; }
      else if ((o as Ahead).ahead) (o as Ahead).ahead!.visible = false;
    }
    // What stands behind houses is left out of this picture. A house that isn't drawn itself, or is only fading in, hides nothing.
    if (!scene.userData.beside) lookAround(camera, houses.filter((o) => o.layers.mask && !(o.material as THREE.Material).transparent));
    const gone = unseen(camera), out: [THREE.Object3D, number][] = [], spare = { left: 6000 };
    const leave = (o: THREE.Object3D, mask = 0) => { out.push([o, o.layers.mask]); o.layers.mask = mask; };
    for (const o of houses) if (o.layers.mask && gone(o.geometry.boundingBox!)) { leave(o); o.ahead!.visible = false; }
    for (const o of veiled) {
      if (!o.layers.mask) continue;
      const patches = o.userData.patches ? patchwork(o, gone, spare) : null, { mask } = o.layers;
      if (patches || (!o.userData.patches && gone(o.geometry.boundingBox!))) leave(o);
      for (const p of patches ?? []) leave(p, mask);
    }
    draw(scene, camera);
    for (const [o, mask] of out) o.layers.mask = mask;
    for (const [o, material] of swapped) o.material = material;
    keep();
    pace();
  };
}
