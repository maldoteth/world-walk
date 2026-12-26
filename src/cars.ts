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

/** What people here buy: mostly gray, black and white, then blue and red. */
export const PAINTS = ["#f1f1ef", "#34363c", "#b8bcc3", "#8f2f28", "#3a557f", "#17181b", "#74787f", "#e6e6e2", "#22354f", "#565a5f", "#a9adb2", "#7d1d1b", "#2c4538"];

/** Half of the shared shape, because the map counts in half meters: small cars, ordinary ones, and tall ones such as family vans. */
export const sizeOf = (i: number): [number, number, number] => [[0.5, 0.5, 0.5], [0.475, 0.505, 0.455], [0.51, 0.545, 0.52], [0.5, 0.49, 0.525]][(i * 7) % 4] as [number, number, number];

/** Outlines of an ordinary hatchback, in half meters, from the nose back: how far along, how high the bodywork is there, and half its width. */
const SHAPE: [number, number, number][] = [[4.3, 1.02, 1.28], [4.24, 1.3, 1.46], [4.08, 1.5, 1.6], [3.8, 1.64, 1.69], [3.4, 1.74, 1.75], [2.9, 1.83, 1.78], [2.3, 1.92, 1.79], [1.9, 1.99, 1.79], [1.5, 2.25, 1.79], [1.1, 2.5, 1.79], [0.7, 2.7, 1.79], [0.3, 2.82, 1.79], [-0.3, 2.9, 1.79], [-1, 2.93, 1.79], [-1.8, 2.9, 1.79], [-2.5, 2.83, 1.78], [-3.1, 2.73, 1.76], [-3.35, 2.6, 1.74], [-3.65, 2.3, 1.71], [-3.92, 2.0, 1.66], [-4.12, 1.72, 1.6], [-4.22, 1.35, 1.54], [-4.26, 1.0, 1.44]];

/** A car seen from close by, drawn in one go for the whole street: rounded bodywork, a cabin with sloping glass, four wheels, mirrors and the shade beneath it. Its paint is in CAR. */
export function nearCar() {
  const position: number[] = [], index: number[] = [], across = 9, mix = (a: number, b: number, t: number) => a + (b - a) * t;
  // The shade comes first, so the bodywork is drawn over it.
  position.push(-2.15, 0.16, -4.75, 2.15, 0.16, -4.75, 2.15, 0.16, 4.75, -2.15, 0.16, 4.75);
  index.push(0, 2, 1, 0, 3, 2);
  const start = position.length / 3;
  for (const [z, top, wide] of SHAPE) {
    const belt = mix(1.98, 1.84, Math.min(1, Math.max(0, (z + 3) / 5))), up = Math.min(1, Math.max(0, (top - belt) / 0.45)), shoulder = Math.min(belt, top - 0.1), roof = 1.24, low = Math.abs(z) > 4 ? 0.55 : 0.42;
    const half: [number, number][] = [
      [wide - 0.14, low], [wide - 0.02, Math.min(low + 0.16, top - 0.3)], [wide, Math.min(1.0, top - 0.22)], [wide - 0.015, Math.min(1.45, top - 0.16)], [wide - 0.09, shoulder],
      [mix(wide * 0.9, wide - 0.17, up), mix(mix(shoulder, top, 0.45), shoulder + 0.06, up)], [mix(wide * 0.7, roof + 0.1, up), mix(top - 0.03, top - 0.24, up)], [mix(wide * 0.4, roof - 0.16, up), mix(top - 0.006, top - 0.05, up)], [0, top],
    ];
    for (const [x, y] of half) position.push(x, y, z);
    for (const [x, y] of half) position.push(-x, y, z);
  }
  const ring = across * 2;
  for (let s = 0; s + 1 < SHAPE.length; s++) for (const side of [0, 1]) for (let i = 0; i + 1 < across; i++) {
    const a = start + s * ring + side * across + i, b = a + 1, c = a + ring, d = c + 1;
    if (side) index.push(a, b, c, b, d, c); else index.push(a, c, b, b, c, d);
  }
  // The nose and the tail.
  for (const [s, front] of [[0, true], [SHAPE.length - 1, false]] as const) for (const side of [0, 1]) {
    const first = start + s * ring + side * across, middle = position.length / 3;
    position.push(0, 0.55, SHAPE[s][0]);
    for (let i = 0; i + 1 < across; i++) if ((side === 1) !== front) index.push(middle, first + i, first + i + 1); else index.push(middle, first + i + 1, first + i);
  }
  const body = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(position, 3));
  body.setIndex(index);
  body.computeVertexNormals();
  const parts = [body.toNonIndexed()];
  for (const x of [-1, 1]) {
    for (const z of [-2.6, 2.6]) {
      const tire = new THREE.CylinderGeometry(0.64, 0.64, 0.42, 22, 1).rotateZ(Math.PI / 2).translate(x * 1.62, 0.64, z);
      parts.push(tire.toNonIndexed());
    }
    const mirror = new THREE.SphereGeometry(1, 8, 6).scale(0.22, 0.14, 0.11).translate(x * 1.8, 2.07, 1.36);
    parts.push(mirror.toNonIndexed());
  }
  for (const p of parts) p.deleteAttribute("uv");
  return mergeGeometries(parts);
}

/** What every point of a car is made of, read from where it is on the bodywork: glass, lamps, wheels, plates, gaps between the doors, and paint with the sky in it. */
export const CAR = /* glsl */ `
    vec3 p = vAt; float side = abs(p.x), e = max(length(fwidth(p.yz)), 0.004);
    vec3 n0 = normalize(vN);
    if (abs(p.y - 0.16) < 0.001 && n0.y > 0.99) {
      vec2 q = max(abs(p.xz) - vec2(1.55, 4.0), 0.0);
      gl_FragColor = vec4(0.0, 0.0, 0.0, 0.75 * (1.0 - smoothstep(0.0, 0.85, length(q))) * (1.0 - smoothstep(uFar * 0.2, uFar * 0.6, vDist)));
      return;
    }
    vec3 n = n0, look = normalize(vFrom), bounce = reflect(look, n);
    #define EDGE(a, b, v) (smoothstep((a) - e, (a) + e, v) * (1.0 - smoothstep((b) - e, (b) + e, v)))
    // The street that shows in paint and glass: sky above, houses at eye level, tarmac below.
    vec3 seen = mix(mix(uHorizon, uMid, smoothstep(0.1, 0.5, bounce.y)), uSky, smoothstep(0.4, 0.95, bounce.y));
    seen = mix(vec3(0.30, 0.29, 0.28) * uGround, seen, smoothstep(0.10, 0.22, bounce.y + 0.05 * sin(atan(bounce.z, bounce.x) * 9.0)));
    float graze = pow(1.0 - clamp(-dot(look, n), 0.0, 1.0), 4.0);
    vec3 light = 0.60 * uShade + 0.46 * uBeam / vec3(1.0, 0.91, 0.76) * max(dot(n, uSun), 0.0);
    vec3 c = vColor; float shine = 0.05 + 0.55 * graze, glow = 0.0;
    vec3 glowing = vec3(0.0);
    bool wheel = side > 1.822 && p.y < 1.4 || (p.y < 0.41);
    float axle = length(vec2(abs(p.z) - 2.6, p.y - 0.64));
    if (p.y > 1.92 && p.y < 2.22 && p.z > 1.24 && p.z < 1.48 && side > 1.66) { c = vColor * (vEnd < -0.2 ? 0.25 : 1.0); }
    else if (wheel) {
      // An alloy wheel with five double spokes in a tire.
      float turn = atan(p.y - 0.64, p.z - sign(p.z) * 2.6), five = abs(fract(turn * 5.0 / 6.28318 + 0.5) - 0.5) * 6.28318 / 5.0 * axle;
      c = vec3(0.045, 0.045, 0.048); shine = 0.02;
      if (side > 1.82) {
        float rim = EDGE(0.405, 0.455, axle), spoke = EDGE(0.035, 0.115, five) * step(axle, 0.43), hub = 1.0 - smoothstep(0.10 - e, 0.10 + e, axle);
        c = mix(c, vec3(0.018), 1.0 - step(0.43, axle));
        c = mix(c, vec3(0.56, 0.57, 0.59), max(max(rim, spoke), hub));
        shine = 0.03 + 0.25 * max(rim, max(spoke, hub));
      }
    } else {
      float belt = mix(1.98, 1.84, clamp((p.z + 3.0) / 5.0, 0.0, 1.0));
      bool lengthwise = side > 1.2 && p.z < 1.75 && p.z > -3.4;
      // The arches, sills and lower bumpers.
      float dark = (1.0 - smoothstep(0.735 - e, 0.735 + e, axle)) * step(1.4, side);
      dark = max(dark, 1.0 - smoothstep(0.62 - e, 0.62 + e, p.y));
      // Gaps between the doors, the bonnet and the hatch.
      float gap = 0.0, w = max(0.007, e * 0.6), high = step(0.74, p.y) * step(p.y, belt - 0.02);
      if (side > 1.55) gap = high * max(max(1.0 - smoothstep(w, w * 2.0, abs(p.z - 1.32 - 0.10 * (p.y - 1.4))), 1.0 - smoothstep(w, w * 2.0, abs(p.z + 0.42))), (1.0 - smoothstep(w, w * 2.0, abs(p.z + 1.72 + 0.16 * (p.y - 1.4)))) * step(0.76, axle));
      if (p.z > 1.95 && side < 1.62 && n.y > 0.35) gap = max(gap, 1.0 - smoothstep(w, w * 2.0, abs(side - 1.42 - 0.05 * (p.z - 3.0))));
      if (p.z < -3.6 && side < 1.5) gap = max(gap, max((1.0 - smoothstep(w, w * 2.0, abs(p.y - 1.06))) * step(side, 1.28), (1.0 - smoothstep(w, w * 2.0, abs(side - 1.30))) * step(1.06, p.y)));
      gap *= clamp(0.02 / e, 0.0, 0.8);
      // Handles.
      float handle = side > 1.6 ? EDGE(1.60, 1.665, p.y) * max(EDGE(-0.30, 0.02, p.z), EDGE(-1.62, -1.30, p.z)) : 0.0;
      c = mix(c, vec3(0.035), max(dark, 0.85 * gap));
      c = mix(c, vColor * 0.55, 0.7 * handle);
      shine = mix(shine, 0.02, dark);
      // Glass: the doors, the windscreen and the hatch, with a dark pillar between the doors.
      float roofline = 2.93 - 0.055 * (p.z + 1.0) * (p.z + 1.0) - 0.27;
      float door = lengthwise ? EDGE(belt + 0.07, roofline, p.y) * (1.0 - smoothstep(-e, e, p.z - 1.66 + (p.y - 1.95) * 1.42)) * smoothstep(-e, e, p.z + 3.02 - (p.y - 1.95) * 0.55) : 0.0;
      float t = clamp((p.y - 1.98) / 0.74, 0.0, 1.0);
      float screen = p.z > 0.6 && p.z < 1.95 && n.y > 0.12 ? (1.0 - smoothstep(-e, e, side - mix(1.48, 1.13, t))) * EDGE(2.02, 2.68, p.y) : 0.0;
      float hatch = p.z < -3.18 && p.z > -3.95 ? (1.0 - smoothstep(-e, e, side - mix(1.34, 1.08, t))) * EDGE(2.06, 2.62, p.y) : 0.0;
      if (screen > 0.5) door = 0.0;
      float glass = max(door, max(screen, hatch)), post = door * (1.0 - smoothstep(0.055 - e, 0.055 + e, abs(p.z + 0.42)));
      c = mix(c, vec3(0.045, 0.055, 0.06), glass);
      c = mix(c, vec3(0.02), post);
      shine = mix(shine, 0.16 + 0.7 * graze, glass * (1.0 - post));
      // The front: grille, lamps and a white plate. The back: red lamps and a yellow one, as in Britain.
      if (p.z > 3.55) {
        float grille = max(EDGE(0.66, 0.92, p.y) * (1.0 - smoothstep(1.0 - e, 1.0 + e, side)), EDGE(1.27, 1.42, p.y) * (1.0 - smoothstep(0.80 - e, 0.80 + e, side)));
        c = mix(c, vec3(0.03) + 0.05 * step(0.5, fract(p.y * 16.0)) * clamp(0.02 / e, 0.0, 1.0), grille * step(0.3, n.z));
        float lamp = EDGE(1.26 + 0.05 * (side - 0.9), 1.50 + 0.10 * (side - 0.9), p.y) * smoothstep(0.92 - e, 0.92 + e, side) * step(3.62, p.z);
        float bulb = 1.0 - smoothstep(0.07, 0.10, length(vec2(side - 1.18, p.y - 1.39)));
        c = mix(c, mix(vec3(0.20, 0.21, 0.23), vec3(0.95), max(bulb, 0.8 * EDGE(1.265, 1.295, p.y - 0.05 * (side - 0.9)))), lamp);
        shine = mix(shine, 0.18 + 0.5 * graze, lamp);
        glow = lamp; glowing = vec3(1.0, 0.94, 0.82) * (0.55 + 0.45 * bulb);
      } else if (p.z < -3.6) {
        float lamp = EDGE(1.42, 1.86 - 0.1 * (1.6 - side), p.y) * smoothstep(1.02 - e, 1.02 + e, side + 0.25 * (p.y - 1.6)) * step(p.z, -3.72);
        c = mix(c, mix(vec3(0.42, 0.03, 0.03), vec3(0.75, 0.72, 0.70), EDGE(1.52, 1.60, p.y)), lamp);
        shine = mix(shine, 0.10 + 0.4 * graze, lamp);
        glow = lamp; glowing = vec3(0.85, 0.08, 0.05);
      }
      float front = step(4.05, p.z), back = step(p.z, -4.0), base = front > 0.5 ? 0.97 : 1.13;
      float plate = max(front, back) * (1.0 - smoothstep(0.52 - e, 0.52 + e, side)) * EDGE(base, base + 0.22, p.y);
      if (plate > 0.0) {
        // Seven letters and numbers, with a space after the fourth.
        float at = (p.x * (front > 0.5 ? 1.0 : -1.0) + 0.46) / 0.92 * 7.6, k = floor(at < 4.0 ? at : at - 0.6), in_ = at < 4.0 ? fract(at) : fract(at - 0.6), row = (p.y - base) / 0.22;
        float ink = at > 0.0 && k < 7.0 && !(at >= 4.0 && at < 4.6) ? EDGE(0.2, 0.8, row) * step(0.16, in_) * step(in_, 0.84) * step(0.42, fract(sin(k * 12.9 + floor(in_ * 3.0) * 78.2 + floor(row * 5.0) * 37.7 + floor(vColor.r * 40.0)) * 4375.5)) : 0.0;
        c = mix(c, mix(front > 0.5 ? vec3(0.90) : vec3(0.93, 0.76, 0.16), vec3(0.05), ink * clamp(0.02 / e, 0.25, 1.0)), plate);
        shine = mix(shine, 0.03, plate); glow *= 1.0 - plate;
      }
    }
    c = c * light + uGlare * 0.5 * pow(max(dot(bounce, uSun), 0.0), 90.0) * shine * 4.0;
    c = mix(c, seen, clamp(shine, 0.0, 0.85));
    c = mix(c, glowing, glow * uNight);
    gl_FragColor = vec4(mix(c, uHorizon, smoothstep(uFar * 0.32, uFar * 1.25, vDist)), 1.0);
    return;
`;
