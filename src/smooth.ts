// Keeps walking smooth on ordinary laptops and phones.
//
// A new kind of surface needs a small program made by the graphics card. Drawing it before that is done stops everything, for seconds on
// some computers. So things made of a new surface join the picture a moment later, once their program is ready.
import type * as THREE from "three";
import { type Ahead, sortOut } from "./ahead.ts";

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

export function smooth(renderer: THREE.WebGLRenderer) {
  const ready = new Set<string>(), waiting = new Map<string, number>(), held = new Map<Part, { mask: number; kinds: string[] }>(), fine = new WeakMap<Part, THREE.Material | THREE.Material[]>(), draw = renderer.render.bind(renderer);
  let last = 0, gaps: number[] = [], calm = 0, tries = 0;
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
    if (renderer.getRenderTarget()) return draw(scene, camera);
    const fresh: Part[] = [], now = performance.now();
    scene.traverseVisible((o: Part) => {
      if ((o as Ahead).ahead) sortOut(o as Ahead, camera);
      // Nearly everything was looked at before.
      if (!o.material || fine.get(o) === o.material || held.has(o) || !(o.isMesh || o.isPoints || o.isLine || o.isSprite)) return;
      const kinds = (Array.isArray(o.material) ? o.material : [o.material]).map((m) => kindOf(o, m));
      if (kinds.every((k) => ready.has(k))) { fine.set(o, o.material); return; }
      if (kinds.some((k) => !ready.has(k) && !waiting.has(k))) fresh.push(o);
      held.set(o, { mask: o.layers.mask, kinds });
      for (const k of kinds) if (!ready.has(k) && !waiting.has(k)) waiting.set(k, now);
    });
    for (const o of fresh) {
      const kinds = held.get(o)!.kinds, done = () => { for (const k of kinds) { waiting.delete(k); ready.add(k); } release(); };
      setTimeout(done, LONGEST);
      renderer.compileAsync(o, camera, scene as THREE.Scene).then(done, done);
    }
    for (const o of held.keys()) o.layers.mask = 0;
    draw(scene, camera);
    pace();
  };
}
