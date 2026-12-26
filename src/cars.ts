import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

/** How large cars are drawn from the air. OpenCities' own are twice as long as real ones, and look like buses beside a house. */
export const FROM_ABOVE = 0.56;

/** A car seen from far away: a body, and a cabin with sloping windows. It faces +Z, and is as large as OpenCities' own. */
export function farCar() {
  const body = new THREE.BoxGeometry(3.6, 1.4, 8.6).translate(0, 1, 0), cabin = new THREE.BoxGeometry(3.3, 1.3, 5).translate(0, 2.35, -0.5);
  const at = cabin.getAttribute("position");
  for (let i = 0; i < at.count; i++) if (at.getY(i) > 2.4) at.setXYZ(i, at.getX(i) * 0.8, at.getY(i), (at.getZ(i) + 0.5) * 0.68 - 0.6);
  cabin.computeVertexNormals();
  return mergeGeometries([body, cabin]);
}
