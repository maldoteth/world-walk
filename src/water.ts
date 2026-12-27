// The sea, rivers and lakes: small waves that mirror the sky and glitter in the sun. OpenCities draws pale ovals that drift over one color.
import * as THREE from "three";

/** How many dots the picture of the waves has along each side, and how many waves are in it. */
const SIZE = 128, WAVES = 34;

let made: THREE.DataTexture | null = null;
/** How steep the water is at each spot, east and south, and how high. It repeats without a seam, because every wave fits a whole number of times. */
export function waves() {
  if (made) return made;
  const all = Array.from({ length: WAVES }, (_, i) => {
    // Shorter waves are lower. Most run with the wind, some across it. The numbers only have to look like chance.
    const chance = (n: number) => { const x = Math.sin(i * 127.1 + n * 311.7) * 43758.5453; return x - Math.floor(x); };
    const many = 2 + 20 * (i / WAVES) ** 1.6, way = 0.6 + (chance(1) + chance(2) - 1) * 1.7, x = Math.round(many * Math.cos(way)), y = Math.round(many * Math.sin(way)), size = Math.max(1, Math.hypot(x, y));
    return { x, y, tall: 1 / size ** 1.15, turn: chance(3) * Math.PI * 2 };
  });
  const rows = new Float32Array(SIZE * SIZE * 3);
  for (const { x, y, tall, turn } of all) for (let j = 0; j < SIZE; j++) for (let i = 0; i < SIZE; i++) {
    const at = ((i * x + j * y) / SIZE) * Math.PI * 2 + turn, up = Math.cos(at) * tall, k = (j * SIZE + i) * 3;
    rows[k] += up * x; rows[k + 1] += up * y; rows[k + 2] += Math.sin(at) * tall;
  }
  const most = [0, 1, 2].map((c) => { let m = 1e-6; for (let k = c; k < rows.length; k += 3) m = Math.max(m, Math.abs(rows[k])); return m; }), steep = Math.max(most[0], most[1]);
  const data = new Uint8Array(SIZE * SIZE * 4);
  for (let k = 0; k < SIZE * SIZE; k++) {
    data[k * 4] = 127.5 + (rows[k * 3] / steep) * 127.5;
    data[k * 4 + 1] = 127.5 + (rows[k * 3 + 1] / steep) * 127.5;
    data[k * 4 + 2] = 127.5 + (rows[k * 3 + 2] / most[2]) * 127.5;
    data[k * 4 + 3] = 255;
  }
  made = new THREE.DataTexture(data, SIZE, SIZE);
  made.wrapS = made.wrapT = THREE.RepeatWrapping;
  made.magFilter = THREE.LinearFilter;
  // From far away the waves run together into a smooth sheet, so nothing shimmers.
  made.minFilter = THREE.LinearMipmapLinearFilter;
  made.generateMipmaps = true;
  made.anisotropy = 4;
  made.needsUpdate = true;
  return made;
}

/** The color of water at a spot, in the shader. `c` is its own color, by day or night. */
export const seaTools = /* glsl */ `
  uniform sampler2D uWaves; uniform float uClock; uniform float uCloudy; uniform vec3 uSky; uniform vec3 uMid;
  vec3 mirrored(vec3 c, vec3 at, float far) {
    vec2 p = at.xz;
    // Ripples, short waves and a slow swell, each on its own way.
    vec2 ripple = texture2D(uWaves, p / 9.0 + vec2(0.021, 0.013) * uClock).xy - 0.5;
    vec2 wave = texture2D(uWaves, mat2(0.8, 0.6, -0.6, 0.8) * p / 43.0 - vec2(0.011, 0.006) * uClock).xy - 0.5;
    vec2 swell = texture2D(uWaves, mat2(0.28, -0.96, 0.96, 0.28) * p / 190.0 + vec2(0.0022, 0.004) * uClock).xy - 0.5;
    float gust = texture2D(uWaves, mat2(0.6, 0.8, -0.8, 0.6) * p / 1500.0 + 0.0006 * uClock).z - 0.5;
    // From far away only their average shows. Drawn one by one, they would look woven.
    float calm = 1.0 - 0.86 * smoothstep(60.0, 900.0, far);
    vec2 slope = (ripple * 0.24 + wave * 0.2 * calm + swell * 0.13 * calm) * (1.0 + 0.9 * gust);
    vec3 eye = normalize(cameraPosition - at), n = normalize(vec3(-slope.x, 1.0, -slope.y)), r = reflect(-eye, n);
    float up = abs(r.y);
    vec3 sky = mix(mix(uHorizon, uMid, smoothstep(0.0, 0.28, up)), uSky, smoothstep(0.2, 0.8, up));
    // Under clouds there is no blue to mirror, and the water turns gray.
    sky = mix(sky, uHorizon * 0.92, uCloudy);
    c = mix(c, dot(c, vec3(0.3, 0.55, 0.15)) * vec3(0.86, 0.98, 1.02), uCloudy * 0.75);
    // The lower someone looks across water, the more of the sky it mirrors. Rough water never becomes a perfect mirror.
    float mirror = 0.03 + 0.5 * pow(1.0 - max(dot(eye, n), 0.0), 4.0);
    // Wind darkens some of it, and the side of a wave that faces up shows more of what is below.
    c *= 1.0 + 0.2 * gust + 0.6 * dot(slope, vec2(0.7, 0.7));
    c = mix(c, sky, mirror);
    // The sun, broken into sparks up close and into a wide path far away.
    float sun = max(dot(r, normalize(uDisc)), 0.0), away = smoothstep(80.0, 1200.0, far);
    c += uGlare * (pow(sun, mix(260.0, 40.0, away)) * mix(0.9, 0.22, away)) * (1.0 - uCloudy);
    return c;
  }
`;
