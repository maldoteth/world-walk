// Work in small bites. A laptop needs a fifth of a second to shape a few hundred houses, which stops someone who is walking. So they are shaped
// a few at a time, with the picture drawn in between, and joined at the end, because one big shape is quicker to draw than many small ones.
import * as THREE from "three";

/** How many sections of houses are shaped at once. */
export const BITE = 90;

const joined = (lists: ArrayLike<number>[]) => { const all = new Float32Array(lists.reduce((n, l) => n + l.length, 0)); let at = 0; for (const l of lists) { all.set(l, at); at += l.length; } return all; };
/** One shape out of several with the same kinds of numbers. */
export function oneShape(shapes: THREE.BufferGeometry[]) {
  if (shapes.length === 1) return shapes[0];
  const out = new THREE.BufferGeometry(), count = (g: THREE.BufferGeometry) => g.attributes.position.count;
  for (const name of Object.keys(shapes[0].attributes)) {
    const lists = shapes.map((g) => g.attributes[name] as THREE.BufferAttribute), all = new Float32Array(lists.reduce((n, a) => n + a.array.length, 0));
    let at = 0;
    for (const { array } of lists) { all.set(array, at); at += array.length; }
    out.setAttribute(name, new THREE.BufferAttribute(all, lists[0].itemSize));
  }
  const order = new Uint32Array(shapes.reduce((n, g) => n + g.index!.count, 0));
  let at = 0, before = 0;
  for (const g of shapes) {
    const own = g.index!.array;
    for (let i = 0; i < own.length; i++) order[at + i] = own[i] + before;
    at += own.length;
    before += count(g);
  }
  out.userData.walls = joined(shapes.map((g) => g.userData.walls ?? []));
  return out.setIndex(new THREE.BufferAttribute(order, 1));
}
