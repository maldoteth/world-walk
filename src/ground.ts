import * as THREE from "three";

/** How many squares of the ground, along each side, are drawn as one piece: about a kilometer. */
const PIECE = 64;
/** The ground in pieces, so the graphics card can leave out the ones that nobody sees. */
export function inPieces(last: number, piece: (bounds: { x0: number; z0: number; x1: number; z1: number }) => THREE.Mesh) {
  const all = new THREE.Object3D();
  for (let z0 = 0; z0 < last; z0 += PIECE) for (let x0 = 0; x0 < last; x0 += PIECE) {
    const one = piece({ x0, z0, x1: Math.min(last, x0 + PIECE), z1: Math.min(last, z0 + PIECE) });
    one.geometry.computeBoundingBox();
    one.userData.veiled = true;
    all.add(one);
  }
  return all;
}

/** Cuts a wide shape into squares, so the ones out of view or behind houses cost nothing. They share its corners. */
export function inSquares(whole: THREE.Mesh<THREE.BufferGeometry, THREE.Material>, across = 14) {
  const { position } = whole.geometry.attributes, order = whole.geometry.index!, all = new THREE.Group(), parts = new Map<number, { corners: number[]; box: THREE.Box3 }>(), p = new THREE.Vector3();
  whole.geometry.computeBoundingBox();
  const { min, max } = whole.geometry.boundingBox!, square = (at: number, from: number, to: number) => Math.min(across - 1, Math.floor(((at - from) / (to - from || 1)) * across));
  for (let i = 0; i < order.count; i += 3) {
    const first = order.getX(i), key = square(position.getX(first), min.x, max.x) * across + square(position.getZ(first), min.z, max.z);
    let part = parts.get(key);
    if (!part) parts.set(key, (part = { corners: [], box: new THREE.Box3() }));
    for (let k = 0; k < 3; k++) { const c = order.getX(i + k); part.corners.push(c); part.box.expandByPoint(p.fromBufferAttribute(position, c)); }
  }
  for (const { corners, box } of parts.values()) {
    const g = new THREE.BufferGeometry();
    for (const [name, values] of Object.entries(whole.geometry.attributes)) g.setAttribute(name, values);
    g.setIndex(corners);
    g.boundingBox = box;
    g.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
    const one = new THREE.Mesh(g, whole.material);
    one.renderOrder = whole.renderOrder;
    one.userData.veiled = true;
    all.add(one);
  }
  return all;
}

/** Grass blades, gravel and worn tarmac close to a walker, in the colors that the photo has there. A photo from above has about two dots a meter, which is a smear at eye height. */
export const groundTools = /* glsl */ `
  uniform float uGray; uniform float uFresh;
  float speck(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  // The photo's color over the few meters around a spot, without the cars, people and shadows that stood there.
  vec3 around(vec2 at, vec3 here) {
    #if defined(TILED) || defined(STREAMED_SCENERY)
    return here;
    #else
    vec2 near = vec2(at.x, -at.y) - uNearAt, mid = vec2(at.x, -at.y) - uMidAt;
    float outNear = max(abs(near.x), abs(near.y)) / uWidth.x, outMid = max(abs(mid.x), abs(mid.y)) / uWidth.y;
    vec3 c = here;
    if (outMid < 0.98) c = mix(textureLod(uPhotoMid, mid / (2.0 * uWidth.y) + 0.5, 3.0).rgb, here, smoothstep(0.86, 0.98, outMid));
    if (outNear < 0.98) c = mix(textureLod(uPhotoNear, near / (2.0 * uWidth.x) + 0.5, 4.2).rgb, c, smoothstep(0.86, 0.98, outNear));
    return c;
    #endif
  }
  float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(speck(i), speck(i + vec2(1.0, 0.0)), f.x), mix(speck(i + vec2(0.0, 1.0)), speck(i + vec2(1.0, 1.0)), f.x), f.y); }
`;
export const groundNear = /* glsl */ `
    {
      // The map knows where the parks and meadows are. One that a dry summer bleached in the photo is green again, while pale paths and sand stay. Gardens and verges are on no map, but their straw has less blue in it than tarmac has.
      float light = dot(real, vec3(0.3, 0.59, 0.11));
      float park = smoothstep(0.10, 0.22, (plain.g - max(plain.r, plain.b)) / max(plain.g, 0.01)) * (1.0 - smoothstep(0.62, 0.80, light));
      float garden = 0.7 * (1.0 - smoothstep(0.70, 0.79, real.b / max(real.g, 0.001))) * (1.0 - smoothstep(0.50, 0.66, light));
      real = mix(real, light * vec3(0.84, 0.97, 0.62), 0.85 * uFresh * max(park, garden) * smoothstep(-0.015, 0.045, real.r - real.g));
    }
    {
      // Lawns, gardens and the floor of a wood get back the green that a dry summer or an old camera took from the photo. Bright fields need less of it.
      vec3 dull = vec3((real.r + real.g + real.b) / 3.0), own = real - dull;
      float leaf = uFresh * smoothstep(0.05, 0.18, 3.0 * own.g / max(dull.r, 0.08)) * smoothstep(-0.024, 0.016, real.g - real.r) * (1.0 - 0.5 * smoothstep(0.38, 0.6, dull.r));
      real = (dull + own * (1.0 + 0.45 * leaf)) * (1.0 + leaf * vec3(-0.05, 0.06, -0.02)) * (1.0 + 0.4 * leaf * clamp((0.37 - dull.r) / 0.37, 0.0, 1.0));
    }
    {
      // Paving is a little yellow in the photos, never green: it turns the gray of tarmac, and grass a little cooler.
      float most = max(max(real.r, real.b), 0.001), shine = dot(real, vec3(0.3, 0.59, 0.11));
      // The floor of a wood is darker than any road.
      float paved = (1.0 - smoothstep(1.0, 1.05, real.g / most)) * smoothstep(0.66, 0.79, real.b / max(real.g, 0.001)) * smoothstep(0.30, 0.46, shine);
      real = mix(real * mix(vec3(1.0), vec3(0.97, 1.0, 1.06), uGray), shine * vec3(0.84, 0.845, 0.85), 0.8 * paved * uGray);
    }
    {
      float px = length(fwidth(vPos.xz)), close = (1.0 - smoothstep(30.0, 150.0, vDist)) * uPhoto, fine = close * (1.0 - smoothstep(0.02, 0.09, px));
      if (close > 0.0) {
        vec3 calm = around(vPos.xz, real);
        float lawn = smoothstep(0.98, 1.07, mix(real.g / max(max(real.r, real.b), 0.001), calm.g / max(max(calm.r, calm.b), 0.001), 0.75)), light = dot(real, vec3(0.3, 0.59, 0.11));
        vec2 p = vPos.xz + 0.35 * vec2(cloud(vPos.xz * 1.3), cloud(vPos.zx * 1.3 + 9.0));
        // Grass: patches, tufts, then blades that lean different ways.
        float patches = cloud(p * 0.45) - 0.5, tufts = cloud(p * 5.0) * 0.6 + cloud(p * 11.0) * 0.4 - 0.5;
        float lean = cloud(p * 0.9) * 3.0, blades = cloud(vec2(p.x * cos(lean) - p.y * sin(lean), (p.x * sin(lean) + p.y * cos(lean)) * 0.28) * 46.0) - 0.5;
        vec3 grass = mix(real, vec3(0.33, 0.42, 0.17) * (0.45 + 1.3 * light), 0.35);
        grass *= 1.0 + close * (0.30 * patches + 0.55 * tufts) + fine * 0.75 * blades;
        grass = mix(grass, grass * vec3(1.10, 1.03, 0.88), close * smoothstep(0.1, 0.4, patches + 0.3 * tufts));
        // Hard ground: small stones, stains and a few cracks.
        float stones = speck(floor(vPos.xz * 42.0)) - 0.5, stains = cloud(p * 0.8) * 0.6 + cloud(p * 2.7) * 0.4 - 0.5, crack = 1.0 - smoothstep(0.0, 0.035, abs(cloud(p * 0.55 + 31.0) - 0.5));
        // A photo of paving is only blotches at eye height, so just its tone stays.
        float tone = clamp(dot(calm, vec3(0.3, 0.59, 0.11)), 0.30, 0.60);
        vec3 even = mix(calm * tone / max(dot(calm, vec3(0.3, 0.59, 0.11)), 0.05), tone * vec3(1.02, 1.0, 0.95), 0.7);
        vec3 hard = mix(real, even, 0.88 * (1.0 - smoothstep(25.0, 90.0, vDist)) * uPhoto) * (1.0 + close * 0.22 * stains + fine * (0.20 * stones + 0.16 * (cloud(vPos.xz * 19.0) - 0.5)));
        hard *= 1.0 - fine * 0.09 * crack;
        real = mix(hard, grass, lawn);
      }
    }
`;
