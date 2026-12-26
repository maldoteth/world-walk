// Near walls are first drawn without any paint, only to say how far away they are.
//
// In a narrow street, dozens of walls stand behind the one that people see. Painting a brick wall is slow, and the graphics card used to
// paint all of them, one over the other. Now it knows which wall is in front before it paints anything, so it paints that one only.
import * as THREE from "three";

/** How near a group of buildings has to be, in scene units. Farther away, walls fill too little of the picture to be worth drawing twice. */
const NEAR = 60;

const plain = new THREE.ShaderMaterial({
  vertexShader: "void main() { gl_Position = projectionMatrix * (modelViewMatrix * vec4(position, 1.0)); }",
  fragmentShader: "void main() { gl_FragColor = vec4(1.0); }",
  side: THREE.DoubleSide, colorWrite: false,
  // A touch farther than the real wall, so the wall itself always passes.
  polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2,
});

export type Ahead = THREE.Mesh & { ahead?: THREE.Mesh };

/** Gives a group of buildings its unpainted twin. */
export function ahead(solid: Ahead) {
  const twin = new THREE.Mesh(solid.geometry, plain);
  twin.renderOrder = -5;
  twin.visible = false;
  solid.ahead = twin;
  solid.add(twin);
}

const eye = new THREE.Vector3(), box = new THREE.Box3();
/** Before each picture: which groups are near enough, and the nearest ones first. */
export function sortOut(solid: Ahead, camera: THREE.Camera) {
  const twin = solid.ahead!, g = solid.geometry;
  if (!g.boundingBox) g.computeBoundingBox();
  const far = box.copy(g.boundingBox!).applyMatrix4(solid.matrixWorld).distanceToPoint(eye.setFromMatrixPosition(camera.matrixWorld));
  twin.geometry = g;
  // Buildings that are still fading in must not hide what is behind them.
  twin.visible = far < NEAR && !(solid.material as THREE.Material).transparent;
  solid.renderOrder = 10 + Math.min(0.9, far / 10_000);
}
