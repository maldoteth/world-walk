// What houses hide isn't drawn.
//
// Someone in a street sees the houses beside them and a bit of sky, but the graphics card used to draw every tree, hill and house of the
// town behind them too. So for each direction this knows how high the houses close by reach, and skips whatever is lower and farther away.
// It only counts walls that stand on the ground, up to where their roof begins, so it never hides anything that someone could see.
import * as THREE from "three";

/** How many directions there are around someone. */
export const WAYS = 1024;
const TURN = (2 * Math.PI) / WAYS;
/** How far away the walls are that count, in meters. Something at 50 meters can be hidden by walls within 35. */
const WITHIN = [14, 35, 80, 170], REACH = WITHIN[3];
/** How far someone may move before the walls are looked at again, in meters. */
export const STEP = 0.35;
/** The walls around are gathered again after this many meters. */
const STROLL = 20;

/** Walls as five numbers each: where they start, where they end, and how high they surely reach. */
type Walls = ArrayLike<number>;
type Group = THREE.Object3D & { geometry: THREE.BufferGeometry };

/** Remembers the walls of a shape, for `behind`. */
export function walled<T extends THREE.BufferGeometry>(shape: T, walls: number[]) { shape.userData.walls = new Float32Array(walls); return shape; }

const side = Array.from({ length: WAYS }, (_, i) => Math.sin((i + 0.5) * TURN)), ahead = Array.from({ length: WAYS }, (_, i) => Math.cos((i + 0.5) * TURN));
const none = -1e9;

/** How high the walls around one spot reach in every direction. */
export function skyline() {
  /** The slope up to the highest wall, for walls within each distance, and how far away that wall is. */
  const slope = WITHIN.map(() => new Float32Array(WAYS)), far = WITHIN.map(() => new Float32Array(WAYS));
  /** The same, but still true after a step to any side. */
  const sure = WITHIN.map(() => new Float32Array(WAYS).fill(none));
  return {
    look(x: number, y: number, z: number, walls: Walls) {
      for (const s of slope) s.fill(none);
      for (let i = 0; i < walls.length; i += 5) {
        const high = walls[i + 4] - y - STEP;
        if (high <= 0) continue;
        const ax = walls[i] - x, az = walls[i + 1] - z, bx = walls[i + 2] - x, bz = walls[i + 3] - z, ex = bx - ax, ez = bz - az, cross = ax * ez - az * ex;
        const from = Math.atan2(ax, az), turn = Math.atan2(bx * az - bz * ax, ax * bx + az * bz);
        const first = Math.ceil(Math.min(from, from + turn) / TURN - 0.5), last = Math.floor(Math.max(from, from + turn) / TURN - 0.5);
        for (let k = first; k <= last; k++) {
          const w = k & (WAYS - 1), t = cross / (side[w] * ez - ahead[w] * ex);
          // The camera looks right through a wall that touches it.
          if (!(t > 1) || t >= REACH) continue;
          const up = high / (t + STEP), n = t < WITHIN[0] ? 0 : t < WITHIN[1] ? 1 : t < WITHIN[2] ? 2 : 3;
          if (up > slope[n][w]) { slope[n][w] = up; far[n][w] = t; }
        }
      }
      for (let n = 0; n < WITHIN.length; n++) for (let w = 0; w < WAYS; w++) {
        if (n && slope[n - 1][w] > slope[n][w]) { slope[n][w] = slope[n - 1][w]; far[n][w] = far[n - 1][w]; }
      }
      for (let n = 0; n < WITHIN.length; n++) for (let w = 0; w < WAYS; w++) {
        let least = slope[n][w];
        // The end of a wall close by moves a lot with every step.
        if (least > none) for (let k = 1, m = Math.ceil(Math.asin(Math.min(1, STEP / far[n][w])) / TURN); k <= m; k++) least = Math.min(least, slope[n][(w + k) & (WAYS - 1)], slope[n][(w - k) & (WAYS - 1)]);
        sure[n][w] = least;
      }
    },
    /** Nothing is hidden until someone looks. */
    clear() { for (const s of sure) s.fill(none); },
    /** Whether walls hide a box from an eye at a spot close to where `look` was. */
    hides({ min, max }: THREE.Box3, x: number, y: number, z: number) {
      const away = Math.hypot(Math.max(min.x - x, 0, x - max.x), Math.max(min.z - z, 0, z - max.z)) - STEP;
      if (away < WITHIN[0]) return false;
      const n = away < WITHIN[1] ? 0 : away < WITHIN[2] ? 1 : away < REACH ? 2 : 3, up = Math.max(0, max.y - y + STEP) / away;
      const cx = (min.x + max.x) / 2 - x, cz = (min.z + max.z) / 2 - z;
      let low = 0, high = 0;
      for (let i = 0; i < 4; i++) {
        const px = (i & 1 ? max.x : min.x) - x, pz = (i & 2 ? max.z : min.z) - z, turn = Math.atan2(px * cz - pz * cx, px * cx + pz * cz);
        low = Math.min(low, turn); high = Math.max(high, turn);
      }
      const middle = Math.atan2(cx, cz), more = STEP / away;
      for (let k = Math.floor((middle + low - more) / TURN - 0.5), last = Math.ceil((middle + high + more) / TURN - 0.5); k <= last; k++) if (sure[n][k & (WAYS - 1)] < up) return false;
      return true;
    },
    /** The same for something as slim as a tree. */
    hidesTree(dx: number, dz: number, up: number, wide: number) {
      const away = Math.hypot(dx, dz) - wide - STEP;
      if (away < WITHIN[0]) return false;
      const n = away < WITHIN[1] ? 0 : away < WITHIN[2] ? 1 : away < REACH ? 2 : 3, need = Math.max(0, up + STEP) / away, middle = Math.atan2(dx, dz), more = (wide + STEP) / away;
      for (let k = Math.floor((middle - more) / TURN - 0.5), last = Math.ceil((middle + more) / TURN - 0.5); k <= last; k++) if (sure[n][k & (WAYS - 1)] < need) return false;
      return true;
    },
  };
}

/** The one around whoever is walking here. `turn` counts up with every new look. */
export const around = { ...skyline(), turn: 0, /** Which spots this map draws itself. The rest is up to the map next to it. */ owns: null as ((x: number, z: number) => boolean) | null };

const at = new THREE.Vector3(Infinity, 0, 0), middle = new THREE.Vector3(Infinity, 0, 0), eye = new THREE.Vector3();
let walls: number[] = [], groups = "", owner: unknown;

/** Before each picture of the map that someone is on: looks at the walls around them again, if they moved. */
export function lookAround(camera: THREE.Camera, standing: Group[]) {
  eye.setFromMatrixPosition(camera.matrixWorld);
  const near = standing.filter((g) => { const b = g.geometry.boundingBox; return b && g.geometry.userData.walls && Math.hypot(Math.max(b.min.x - eye.x, 0, eye.x - b.max.x), Math.max(b.min.z - eye.z, 0, eye.z - b.max.z)) < REACH + STROLL && b.max.y > eye.y; });
  const now = near.map((g) => g.id).join();
  const fresh = now !== groups || around.owns !== owner || Math.hypot(eye.x - middle.x, eye.z - middle.z) > STROLL;
  if (fresh) {
    groups = now; owner = around.owns;
    middle.copy(eye);
    walls = [];
    for (const g of near) {
      const all: Float32Array = g.geometry.userData.walls;
      for (let i = 0; i < all.length; i += 5) {
        const x = (all[i] + all[i + 2]) / 2, z = (all[i + 1] + all[i + 3]) / 2;
        if (Math.hypot(x - eye.x, z - eye.z) - Math.hypot(all[i] - x, all[i + 1] - z) < REACH + STROLL && (!around.owns || around.owns(x, z))) walls.push(all[i], all[i + 1], all[i + 2], all[i + 3], all[i + 4]);
      }
    }
  }
  if (!fresh && Math.hypot(eye.x - at.x, eye.z - at.z) < STEP * 0.7 && Math.abs(eye.y - at.y) < STEP * 0.7) return;
  at.copy(eye);
  around.look(eye.x, eye.y, eye.z, walls);
  around.turn++;
}

/** Whether houses hide a box from the camera. */
export function unseen(camera: THREE.Camera) {
  const { x, y, z } = new THREE.Vector3().setFromMatrixPosition(camera.matrixWorld);
  return (box: THREE.Box3) => around.hides(box, x, y, z);
}

/** Many of the same thing, such as parked cars. */
type Flock = THREE.InstancedMesh & { userData: { flock?: { matrix: Float32Array; color: Float32Array; all: number; high: number; wide: number; last: string } } };
/** After all of them are in place: notes where they stand, so that `muster` can leave out the ones that nobody sees. */
export function flock(mesh: THREE.InstancedMesh, high: number, wide: number) {
  (mesh as Flock).userData.flock = { matrix: mesh.instanceMatrix.array.slice(0, mesh.count * 16) as Float32Array, color: (mesh.instanceColor?.array.slice(0, mesh.count * 3) ?? new Float32Array()) as Float32Array, all: mesh.count, high, wide, last: "" };
}
const frustum = new THREE.Frustum(), view = new THREE.Matrix4(), ball = new THREE.Sphere();
/** Keeps those that are in view and not behind houses. */
export function muster(mesh: THREE.InstancedMesh, camera: THREE.Camera) {
  const f = (mesh as Flock).userData.flock!, { x, y, z } = eye.setFromMatrixPosition(camera.matrixWorld), seen: number[] = [];
  frustum.setFromProjectionMatrix(view.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  for (let i = 0; i < f.all; i++) {
    const [px, py, pz] = [f.matrix[i * 16 + 12], f.matrix[i * 16 + 13], f.matrix[i * 16 + 14]];
    ball.center.set(px, py + f.high / 2, pz); ball.radius = Math.max(f.high, f.wide);
    if (frustum.intersectsSphere(ball) && !around.hidesTree(px - x, pz - z, py + f.high - y, f.wide)) seen.push(i);
  }
  const now = seen.join();
  if (now === f.last) return;
  f.last = now;
  seen.forEach((i, k) => { for (let j = 0; j < 16; j++) mesh.instanceMatrix.array[k * 16 + j] = f.matrix[i * 16 + j]; if (mesh.instanceColor) for (let j = 0; j < 3; j++) mesh.instanceColor.array[k * 3 + j] = f.color[i * 3 + j]; });
  mesh.count = seen.length;
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
}
