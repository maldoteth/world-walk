import type { Skin } from "opencities/engine/explore/streets.ts";

/** Streets in Britain have their own paint and paving. `folder` is where the place's files are, such as places/gb/winchester. */
export const localSkin = (skin: Skin, folder: string): Skin => (/(^|\/)gb\//.test(folder) ? { ...skin, defines: { ...skin.defines, BRITISH: 1 } } : skin);

/** Country lanes have no pavement beside them. Their width ends in .01, see src/live/lanes.ts. */
export const lane = (width: number) => Math.round((width % 1) * 100) === 1;

/** How wide the pavement is, in meters. Past front gardens it is narrow, and the road's width ends in .02 there, see scripts/gardens.mjs. */
export const beside = (width: number) => (Math.round((width % 1) * 100) === 2 ? (width >= 9 ? 2.8 : 2.1) : width >= 9 ? 7 : 4);

/** The color of a street for people on foot: buff and gray slabs in rows across it, worn darker along the middle. */
export const streetTools = /* glsl */ `
  vec3 slabbed(vec2 at, float close, float grain) {
    vec2 q = at.yx / vec2(0.30, 0.42);
    q.y += 0.5 * mod(floor(q.x), 2.0) + 0.3 * hash(vec2(floor(q.x), 4.0));
    float one = hash(floor(q) + 11.0), px = max(length(fwidth(at)), 0.001);
    vec2 edge = min(fract(q), 1.0 - fract(q)) * vec2(0.30, 0.42);
    vec3 c = mix(vec3(0.655, 0.625, 0.575), vec3(0.595, 0.585, 0.565), step(0.62, one)) * (1.0 + 0.12 * grain + 0.13 * (one - 0.5) * close);
    c *= 1.0 - 0.17 * close * (1.0 - smoothstep(0.004, 0.010 + px, min(edge.x, edge.y)));
    return c * (0.95 + 0.05 * smoothstep(0.0, 2.0, abs(at.x)));
  }
`;

/** Dry tarmac: gray, gritty, patched where someone dug it up, and lighter where wheels run. */
export const tarmac = /* glsl */ `
      float px = max(length(fwidth(vPos.xz)), 0.001), gritty = 1.0 - smoothstep(0.012, 0.05, px);
      vec2 dug = vec2(across / 1.7 + 0.5, along / 6.5), hole = fract(dug);
      float patched = step(0.88, hash(floor(dug) + 3.0)) * step(off, half_ - 0.7), rim = 1.0 - smoothstep(0.0, 0.03, min(min(hole.x, 1.0 - hole.x) * 1.7, min(hole.y, 1.0 - hole.y) * 6.5));
      c = vec3(0.415, 0.412, 0.405) * (1.0 + 0.13 * grain + 0.20 * gritty * (hash(floor(vPos.xz * 70.0)) - 0.5) + 0.07 * close * (soft(vPos.xz * 26.0) - 0.5));
      c *= 1.0 - patched * (0.13 + 0.16 * rim * close);
      c *= 1.0 + 0.05 * (1.0 - smoothstep(0.2, 0.55, abs(abs(off - half_ * 0.5) - 0.75)));
      #ifdef BRITISH
      // Streets for people on foot are paved from wall to wall.
      bool onFoot = half_ > 2.4 && half_ < 2.6;
      if (onFoot) c = slabbed(vec2(across, along), close, grain);
      #endif
`;

/** A broken line down the middle of ordinary streets, give way lines at the end of small ones, and double yellow lines along many curbs. */
export const paint = /* glsl */ `
      #ifdef BRITISH
      bool rural = abs(fract(half_ * 2.0) - 0.01) < 0.004;
      bool quiet = abs(fract(half_ * 2.0) - 0.02) < 0.004;
      if (half_ >= 2.7 && half_ < 4.0 && !rural && !quiet) line = max(line, within(off, -1.0, 0.05) * within(fract(along / 6.0), 0.0, 0.36) * step(6.0, free));
      if (vGive > 0.5 && !onFoot) line = max(line, max(within(free, 0.7, 0.9), within(free, 1.2, 1.4)) * within(fract(across / 0.9), 0.0, 0.66) * step(0.15, across) * step(off, half_ - 0.25));
      float yellow = half_ > 2.6 && !rural && !quiet ? max(within(off, half_ - 0.34, half_ - 0.26), within(off, half_ - 0.52, half_ - 0.44)) * step(1.6, free) * step(0.42, hash(floor(vPos.xz / 85.0) + step(0.0, across))) : 0.0;
      c = mix(c, vec3(0.83, 0.68, 0.18), yellow * worn * 0.9);
      #endif
`;

/** How wide a curb is, in meters. */
export const curb = "0.16";

/** Two-by-two-foot slabs in staggered rows. Past front gardens it is tarmac, patched where someone dug it up. */
export const paving = /* glsl */ `
      #ifdef BRITISH
      slab = vec2((off - half_ - 0.14) / 0.6, along / 0.75);
      slab.y += 0.5 * mod(floor(slab.x), 2.0);
      c *= 1.0 + 0.10 * (hash(floor(slab) + 7.0) - 0.5) * close;
      if (abs(fract(half_ * 2.0) - 0.02) < 0.004) {
        float px = max(length(fwidth(vPos.xz)), 0.001), gritty = 1.0 - smoothstep(0.012, 0.05, px), at = along / 4.3 + 7.0 * step(0.0, across);
        c = vec3(0.485, 0.478, 0.465) * (1.0 + 0.10 * grain + 0.22 * gritty * (hash(floor(vPos.xz * 70.0)) - 0.5) + 0.08 * (soft(vPos.xz * 1.7) - 0.5));
        c *= 1.0 - 0.14 * step(0.80, hash(vec2(floor(at), 5.0))) - 0.13 * close * (1.0 - smoothstep(0.0, 0.012 + px, min(fract(at), 1.0 - fract(at)) * 4.3));
        slab = vec2(0.5);
      }
      if (half_ > 2.4 && half_ < 2.6) { c = slabbed(vec2(across, along), close, grain); slab = vec2(0.5); }
      #endif
`;
