// What stands in British streets, at its real size in meters: post boxes, phone boxes, bus stops, benches and so on. Where they stand comes from the map, see scripts/furniture.mjs. Everything faces +Z.
import * as THREE from "three";

type Piece = [shape: THREE.BufferGeometry, color: string, clear?: number];
const RED = "#b01119", BLACK = "#17181a", IRON = "#2b2e31", STEEL = "#8d9398", WHITE = "#e9e9e5", WOOD = "#7b5a3a", STONE = "#b3a994", GLASS = "#9fb4b8";
const box = (w: number, h: number, d: number, x: number, y: number, z: number, turn = 0) => new THREE.BoxGeometry(w, h, d).rotateX(turn).translate(x, y, z);
const pole = (r: number, h: number, x = 0, y = 0, z = 0, top = r, sides = 12) => new THREE.CylinderGeometry(top, r, h, sides).translate(x, y + h / 2, z);
const ball = (r: number, x: number, y: number, z: number, flat = 1) => new THREE.SphereGeometry(r, 14, 9).scale(1, flat, 1).translate(x, y, z);

/** Whether a crossing really has traffic lights. `lit` holds where they are, east and south in meters, and is missing where nobody looked. */
export const litAt = (lit: number[] | undefined, x: number, z: number) => { if (!lit) return true; for (let i = 0; i < lit.length; i += 2) if (Math.hypot(lit[i] - x, lit[i + 1] - z) < 26) return true; return false; };

/** Joins pieces into one shape. See-through ones come last, so what is behind them is there already. */
function join(list: Piece[]) {
  const position: number[] = [], normal: number[] = [], color: number[] = [];
  for (const [g, c, clear = 1] of [...list].sort((a, b) => (b[2] ?? 1) - (a[2] ?? 1))) {
    const f = g.toNonIndexed(), rgb = new THREE.Color().setStyle(c, THREE.LinearSRGBColorSpace).toArray();
    position.push(...f.attributes.position.array); normal.push(...f.attributes.normal.array);
    for (let i = 0; i < f.attributes.position.count; i++) color.push(...rgb, clear);
    g.dispose(); f.dispose();
  }
  return new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(position, 3)).setAttribute("normal", new THREE.Float32BufferAttribute(normal, 3)).setAttribute("aColor", new THREE.Float32BufferAttribute(color, 4));
}

const postBox = () => join([[pole(0.235, 0.13), BLACK], [pole(0.205, 1.22, 0, 0.13, 0, 0.205, 20), RED], [pole(0.245, 0.07, 0, 1.35, 0, 0.255, 20), RED], [ball(0.245, 0, 1.42, 0, 0.42), RED], [box(0.2, 0.035, 0.03, 0, 1.2, 0.195), "#0b0b0c"], [box(0.15, 0.19, 0.02, 0, 1.0, 0.2), WHITE], [box(0.02, 0.62, 0.02, -0.14, 0.74, 0.15), "#7d0c12"], [box(0.02, 0.62, 0.02, 0.14, 0.74, 0.15), "#7d0c12"]]);

const phoneBox = () => {
  const all: Piece[] = [[box(0.9, 0.1, 0.9, 0, 0.05, 0), "#8b8880"], [box(0.88, 0.34, 0.88, 0, 0.27, 0), RED], [box(0.9, 0.3, 0.9, 0, 2.19, 0), RED], [box(0.98, 0.05, 0.98, 0, 2.36, 0), RED], [new THREE.CylinderGeometry(0.33, 0.62, 0.13, 4).rotateY(Math.PI / 4).translate(0, 2.44, 0), RED], [ball(0.4, 0, 2.47, 0, 0.32), RED], [box(0.78, 1.7, 0.03, 0, 1.29, -0.42), RED], [box(0.24, 0.42, 0.1, 0, 1.35, -0.34), "#22252a"]];
  for (const x of [-0.41, 0.41]) for (const z of [-0.41, 0.41]) all.push([box(0.08, 1.72, 0.08, x, 1.27, z), RED]);
  for (let side = 0; side < 4; side++) {
    const put = (g: THREE.BufferGeometry, c: string, clear?: number) => all.push([g.rotateY((side * Math.PI) / 2), c, clear]);
    put(box(0.66, 0.12, 0.02, 0, 2.2, 0.455), "#e8e4d6"); put(box(0.52, 0.05, 0.005, 0, 2.2, 0.467), "#26262a");
    if (side === 2) continue;
    for (let i = 0; i <= 8; i++) put(box(0.76, 0.028, 0.03, 0, 0.46 + i * 0.2, 0.42), RED);
    for (const x of [-0.27, 0.27]) put(box(0.028, 1.62, 0.03, x, 1.27, 0.42), RED);
    put(box(0.74, 1.6, 0.008, 0, 1.26, 0.415), GLASS, 0.32);
  }
  return join(all);
};

const busStop = () => join([[pole(0.045, 2.95), STEEL], [box(0.5, 0.42, 0.035, 0.29, 2.62, 0), "#f0f0ec"], [box(0.5, 0.13, 0.04, 0.29, 2.89, 0), "#1f3f77"], [box(0.26, 0.15, 0.042, 0.29, 2.66, 0), "#1f3f77"], [box(0.05, 0.05, 0.043, 0.22, 2.58, 0), "#1f3f77"], [box(0.05, 0.05, 0.043, 0.36, 2.58, 0), "#1f3f77"], [box(0.34, 0.5, 0.05, 0, 1.45, 0.05), IRON], [box(0.29, 0.44, 0.052, 0, 1.45, 0.053), "#efeee8"]]);

const shelter = () => {
  const all: Piece[] = [[box(3.1, 0.1, 1.5, 0, 2.35, 0), "#3b4045"], [box(3.14, 0.05, 1.54, 0, 2.42, 0), "#565c61"], [box(2.3, 0.05, 0.3, 0, 0.52, -0.42), "#9b2a26"]];
  for (const x of [-1.45, 0, 1.45]) all.push([box(0.07, 2.32, 0.07, x, 1.16, -0.66), "#3b4045"]);
  for (const x of [-1.45, 1.45]) all.push([box(0.07, 2.32, 0.07, x, 1.16, 0.3), "#3b4045"], [box(0.03, 1.75, 0.86, x, 1.3, -0.18), GLASS, 0.3]);
  for (const x of [-0.9, 0.9]) all.push([box(0.05, 0.5, 0.05, x, 0.26, -0.42), IRON]);
  for (const y of [0.4, 2.2]) all.push([box(2.9, 0.05, 0.04, 0, y, -0.66), "#3b4045"]);
  all.push([box(2.84, 1.76, 0.015, 0, 1.3, -0.66), GLASS, 0.3], [box(0.5, 0.72, 0.03, 0.75, 1.5, -0.63), "#ece9e0"]);
  return join(all);
};

const bench = () => {
  const all: Piece[] = [];
  for (const z of [-0.16, 0.0, 0.16]) all.push([box(1.6, 0.04, 0.13, 0, 0.45, z), WOOD]);
  for (const y of [0.62, 0.76, 0.9]) all.push([box(1.6, 0.1, 0.035, 0, y, -0.27 - (y - 0.62) * 0.2), WOOD]);
  for (const x of [-0.7, 0.7]) all.push([box(0.05, 0.45, 0.05, x, 0.22, 0.18), IRON], [box(0.05, 0.95, 0.05, x, 0.47, -0.27), IRON], [box(0.05, 0.05, 0.5, x, 0.64, -0.02), IRON], [box(0.05, 0.2, 0.05, x, 0.54, 0.2), IRON]);
  return join(all);
};

const bin = () => join([[pole(0.27, 0.95, 0, 0, 0, 0.27, 16), "#1d2422"], [pole(0.29, 0.05, 0, 0.62, 0, 0.29, 16), "#a88a3c"], [pole(0.3, 0.05, 0, 0.92, 0, 0.3, 16), "#1d2422"], [pole(0.2, 0.18, 0, 0.97, 0, 0.2, 12), "#0a0c0b"], [ball(0.3, 0, 1.15, 0, 0.35), "#1d2422"]]);
const bollard = () => join([[pole(0.085, 0.1), BLACK], [pole(0.065, 0.86, 0, 0, 0, 0.055), BLACK], [pole(0.068, 0.07, 0, 0.72, 0), WHITE], [pole(0.075, 0.035, 0, 0.86, 0), BLACK], [ball(0.07, 0, 0.93, 0), BLACK]]);
const beacon = () => join([...Array.from({ length: 8 }, (_, i): Piece => [pole(0.055, 0.31, 0, i * 0.31), i % 2 ? WHITE : BLACK]), [ball(0.17, 0, 2.6, 0), "#f0941c"], [pole(0.07, 0.05, 0, 2.43, 0), BLACK]]);
const lights = () => join([[pole(0.055, 3.1), "#33383b"], [box(0.5, 1.12, 0.025, 0, 2.72, 0.02), "#101213"], [box(0.55, 1.17, 0.015, 0, 2.72, 0.012), WHITE], [box(0.29, 0.92, 0.16, 0, 2.72, 0.1), "#17191a"], [new THREE.CylinderGeometry(0.1, 0.1, 0.03, 14).rotateX(Math.PI / 2).translate(0, 3.0, 0.19), "#4d1512"], [new THREE.CylinderGeometry(0.1, 0.1, 0.03, 14).rotateX(Math.PI / 2).translate(0, 2.72, 0.19), "#4f3a10"], [new THREE.CylinderGeometry(0.1, 0.1, 0.03, 14).rotateX(Math.PI / 2).translate(0, 2.44, 0.19), "#39f08a"], [box(0.14, 0.26, 0.1, 0.06, 1.1, 0.03), "#d7b21b"]]);
const stands = () => {
  const all: Piece[] = [];
  for (const x of [-0.8, 0, 0.8]) for (const [g] of [[box(0.05, 0.78, 0.05, x, 0.39, -0.36)], [box(0.05, 0.78, 0.05, x, 0.39, 0.36)], [box(0.05, 0.05, 0.77, x, 0.78, 0)]] as const) all.push([g, "#a4abb0"]);
  return join(all);
};
const flagpole = () => join([[pole(0.06, 8, 0, 0, 0, 0.035), WHITE], [ball(0.07, 0, 8.05, 0), "#c9a63a"], [box(1.5, 0.78, 0.012, 0.79, 7.5, 0), "#f1f1ee"], [box(1.5, 0.15, 0.016, 0.79, 7.5, 0), "#c8102e"], [box(0.15, 0.78, 0.016, 0.79, 7.5, 0), "#c8102e"]]);
const cabinet = () => join([[box(0.8, 0.1, 0.42, 0, 0.05, 0), "#77787a"], [box(0.78, 1.12, 0.38, 0, 0.62, 0), "#2f4a37"], [box(0.82, 0.05, 0.42, 0, 1.2, 0), "#2f4a37"], [box(0.012, 1.0, 0.01, 0, 0.62, 0.192), "#1d3023"]]);
const signpost = () => join([[pole(0.05, 2.75), "#1f2b22"], [ball(0.075, 0, 2.8, 0), "#1f2b22"], [box(0.85, 0.15, 0.03, 0.45, 2.55, 0), "#1f4a2f"], [box(0.7, 0.045, 0.034, 0.43, 2.55, 0), "#e6dfbf"], [box(0.03, 0.15, 0.8, 0, 2.36, -0.42), "#1f4a2f"], [box(0.034, 0.045, 0.66, 0, 2.36, -0.4), "#e6dfbf"]]);
const memorial = () => join([[box(3.0, 0.2, 3.0, 0, 0.1, 0), STONE], [box(2.2, 0.2, 2.2, 0, 0.3, 0), STONE], [box(1.45, 0.22, 1.45, 0, 0.5, 0), STONE], [box(0.86, 0.95, 0.86, 0, 1.08, 0), "#bdb39d"], [box(0.98, 0.1, 0.98, 0, 1.6, 0), STONE], [box(0.6, 0.5, 0.01, 0, 1.1, 0.436), "#5b5a52"], [new THREE.CylinderGeometry(0.17, 0.25, 2.7, 8).translate(0, 3.0, 0), "#bdb39d"], [box(0.24, 0.95, 0.2, 0, 4.65, 0), "#bdb39d"], [box(0.86, 0.22, 0.2, 0, 4.72, 0), "#bdb39d"]]);

/** The number that scripts/gardens.mjs gives each kind, its shape, and how many can stand around someone. */
export const PROPS: Record<number, [shape: () => THREE.BufferGeometry, most: number]> = { 10: [postBox, 40], 11: [phoneBox, 24], 12: [busStop, 40], 13: [shelter, 24], 14: [bench, 120], 15: [bin, 100], 16: [bollard, 400], 17: [beacon, 40], 18: [lights, 60], 19: [stands, 80], 20: [flagpole, 12], 21: [cabinet, 60], 22: [signpost, 40], 23: [memorial, 6] };

export const propVertex = /* glsl */ `
  attribute vec4 aColor; varying vec4 vColor; varying vec3 vN; varying vec3 vSeen; varying float vDist; varying float vUp;
  void main() { vColor = aColor; vN = mat3(instanceMatrix) * normal; vUp = position.y; vec4 at = instanceMatrix * vec4(position, 1.0); vSeen = at.xyz - cameraPosition; vec4 mv = modelViewMatrix * at; vDist = -mv.z; gl_Position = projectionMatrix * mv; }
`;
export const propFragment = /* glsl */ `
  uniform vec3 uSun, uBeam, uShade, uSky; uniform float uReach;
  varying vec4 vColor; varying vec3 vN; varying vec3 vSeen; varying float vDist; varying float vUp;
  float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main() {
    if (smoothstep(uReach, uReach * 0.85, vDist) < hash(floor(gl_FragCoord.xy) + 0.5)) discard;
    vec3 n = normalize(vN), look = normalize(vSeen); if (dot(n, look) > 0.0) n = -n;
    float graze = pow(1.0 - clamp(-dot(look, n), 0.0, 1.0), 4.0), gloss = pow(max(dot(reflect(look, n), uSun), 0.0), 40.0);
    vec3 c = vColor.rgb * (0.60 * uShade + 0.50 * uBeam * max(dot(n, uSun), 0.0)) * (0.80 + 0.20 * smoothstep(0.0, 0.4, vUp));
    c = mix(c, uSky * uShade, 0.05 + 0.30 * graze) + 0.22 * gloss * uBeam;
    gl_FragColor = vec4(c, min(1.0, vColor.a + (vColor.a < 0.99 ? 0.4 * graze : 0.0)));
  }
`;
