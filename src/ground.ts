import * as THREE from "three";

/** How many squares of the ground, along each side, are drawn as one piece: about a kilometer. */
const PIECE = 64;
/** The ground in pieces, so the graphics card can leave out the ones that nobody sees. */
export function inPieces(last: number, piece: (bounds: { x0: number; z0: number; x1: number; z1: number }) => THREE.Mesh) {
  const all = new THREE.Object3D();
  for (let z0 = 0; z0 < last; z0 += PIECE) for (let x0 = 0; x0 < last; x0 += PIECE) all.add(piece({ x0, z0, x1: Math.min(last, x0 + PIECE), z1: Math.min(last, z0 + PIECE) }));
  return all;
}

/** Grass blades, gravel and worn tarmac close to a walker, in the colors that the photo has there. A photo from above has about two dots a meter, which is a smear at eye height. */
export const groundTools = /* glsl */ `
  float speck(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(speck(i), speck(i + vec2(1.0, 0.0)), f.x), mix(speck(i + vec2(0.0, 1.0)), speck(i + vec2(1.0, 1.0)), f.x), f.y); }
`;
export const groundNear = /* glsl */ `
    {
      float px = length(fwidth(vPos.xz)), close = (1.0 - smoothstep(30.0, 150.0, vDist)) * uPhoto, fine = close * (1.0 - smoothstep(0.02, 0.09, px));
      if (close > 0.0) {
        float lawn = smoothstep(0.99, 1.10, real.g / max(max(real.r, real.b), 0.001)), light = dot(real, vec3(0.3, 0.59, 0.11));
        vec2 p = vPos.xz + 0.35 * vec2(cloud(vPos.xz * 1.3), cloud(vPos.zx * 1.3 + 9.0));
        // Grass: patches, tufts, then blades that lean different ways.
        float patches = cloud(p * 0.45) - 0.5, tufts = cloud(p * 5.0) * 0.6 + cloud(p * 11.0) * 0.4 - 0.5;
        float lean = cloud(p * 0.9) * 3.0, blades = cloud(vec2(p.x * cos(lean) - p.y * sin(lean), (p.x * sin(lean) + p.y * cos(lean)) * 0.28) * 46.0) - 0.5;
        vec3 grass = mix(real, vec3(0.33, 0.42, 0.17) * (0.45 + 1.3 * light), 0.35);
        grass *= 1.0 + close * (0.30 * patches + 0.55 * tufts) + fine * 0.75 * blades;
        grass = mix(grass, grass * vec3(1.22, 1.10, 0.72), close * smoothstep(0.1, 0.4, patches + 0.3 * tufts));
        // Hard ground: small stones, stains and a few cracks.
        float stones = speck(floor(vPos.xz * 42.0)) - 0.5, stains = cloud(p * 0.8) * 0.6 + cloud(p * 2.7) * 0.4 - 0.5, crack = 1.0 - smoothstep(0.0, 0.035, abs(cloud(p * 0.55 + 31.0) - 0.5));
        vec3 hard = real * (1.0 + close * 0.22 * stains + fine * (0.20 * stones + 0.16 * (cloud(vPos.xz * 19.0) - 0.5)));
        hard *= 1.0 - fine * 0.22 * crack;
        real = mix(hard, grass, lawn);
      }
    }
`;
