import type { Skin } from "opencities/engine/explore/streets.ts";

/** Streets in Britain have their own paint and paving. `folder` is where the place's files are, such as places/gb/winchester. */
export const localSkin = (skin: Skin, folder: string): Skin => (/(^|\/)gb\//.test(folder) ? { ...skin, defines: { ...skin.defines, BRITISH: 1 } } : skin);

/** Dry tarmac: gray, gritty, patched where someone dug it up, and lighter where wheels run. */
export const tarmac = /* glsl */ `
      float px = max(length(fwidth(vPos.xz)), 0.001), gritty = 1.0 - smoothstep(0.012, 0.05, px);
      vec2 dug = vec2(across / 1.7 + 0.5, along / 6.5), hole = fract(dug);
      float patched = step(0.88, hash(floor(dug) + 3.0)) * step(off, half_ - 0.7), rim = 1.0 - smoothstep(0.0, 0.03, min(min(hole.x, 1.0 - hole.x) * 1.7, min(hole.y, 1.0 - hole.y) * 6.5));
      c = vec3(0.415, 0.412, 0.405) * (1.0 + 0.13 * grain + 0.20 * gritty * (hash(floor(vPos.xz * 70.0)) - 0.5) + 0.07 * close * (soft(vPos.xz * 26.0) - 0.5));
      c *= 1.0 - patched * (0.13 + 0.16 * rim * close);
      c *= 1.0 + 0.05 * (1.0 - smoothstep(0.2, 0.55, abs(abs(off - half_ * 0.5) - 0.75)));
`;

/** A broken line down the middle of ordinary streets, give way lines at the end of small ones, and double yellow lines along many curbs. */
export const paint = /* glsl */ `
      #ifdef BRITISH
      if (half_ >= 2.7 && half_ < 4.0) line = max(line, within(off, -1.0, 0.05) * within(fract(along / 6.0), 0.0, 0.36) * step(6.0, free));
      if (half_ < 3.8) line = max(line, max(within(free, 0.7, 0.9), within(free, 1.2, 1.4)) * within(fract(across / 0.9), 0.0, 0.66) * step(0.15, across) * step(off, half_ - 0.25));
      float yellow = half_ >= 2.5 ? max(within(off, half_ - 0.34, half_ - 0.26), within(off, half_ - 0.52, half_ - 0.44)) * step(1.6, free) * step(0.42, hash(floor(vPos.xz / 85.0) + step(0.0, across))) : 0.0;
      c = mix(c, vec3(0.83, 0.68, 0.18), yellow * worn * 0.9);
      #endif
`;

/** Two-by-two-foot slabs in staggered rows. */
export const paving = /* glsl */ `
      #ifdef BRITISH
      slab = vec2((off - half_ - 0.14) / 0.6, along / 0.75);
      slab.y += 0.5 * mod(floor(slab.x), 2.0);
      c *= 1.0 + 0.10 * (hash(floor(slab) + 7.0) - 0.5) * close;
      #endif
`;
