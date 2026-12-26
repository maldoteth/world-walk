/** What walls outside Britain look like from the street: brick or plaster, window frames, sills and shutters, front doors and shopfronts. From far away they stay as OpenCities draws them. */
export const fronts = /* glsl */ `
  {
    float run = vPos.x * -n.z + vPos.z * n.x, y = vWall.y, dot2 = max(length(vec2(dFdx(run), dFdy(run))), fwidth(y));
    float there = 1.0 - smoothstep(0.09, 0.26, dot2), close = 1.0 - smoothstep(0.02, 0.07, dot2);
    if (there > 0.0 && (facade < 0.5 || facade > 1.5)) {
      vec3 paint0 = paint, glass0 = glass; float pane0 = pane;
      float bay = facade < 0.5 ? 3.4 : facade < 2.5 ? 4.2 : 2.8, storey = span / floors, style = hash(vec3(seed, 6.2, 1.3));
      float wear = grain(vec2(run, y) * 0.55 + seed) * 0.6 + grain(vec2(run, y) * 2.1 + seed) * 0.4;
      if (paint.r - paint.b > 0.17 && paint.r < 0.70) {
        float row = floor(y / 0.075), k = run / 0.225 + 0.5 * mod(row, 2.0);
        float joint = 1.0 - smoothstep(0.004, 0.012 + dot2, min(min(fract(k), 1.0 - fract(k)) * 0.225, min(fract(y / 0.075), 1.0 - fract(y / 0.075)) * 0.075));
        paint *= (0.90 + 0.2 * wear) * (1.0 + close * (hash(vec3(floor(k), row, seed)) - 0.5) * 0.36);
        paint = mix(paint, vec3(0.68, 0.64, 0.58), joint * close * 0.45);
      } else {
        paint *= 0.94 + 0.09 * wear + close * 0.10 * (grain(vec2(run, y) * 9.0 + seed) - 0.5);
        // Rain leaves streaks, and splashes darken the foot of a wall.
        paint *= 1.0 - 0.07 * smoothstep(0.52, 0.95, grain(vec2(run * 2.3, y * 0.2) + seed));
        paint *= 1.0 - 0.16 * (1.0 - smoothstep(0.1, 0.7, y + 0.3 * wear));
      }
      vec3 trim = style < 0.45 ? vec3(0.88, 0.87, 0.84) : style < 0.6 ? vec3(0.24, 0.26, 0.28) : style < 0.8 ? vec3(0.42, 0.30, 0.20) : vec3(0.70, 0.68, 0.62);
      float tone = hash(vec3(floor(base > 0.0 && y < base ? vWall.x * 0.5 : cell.x), seed, 12.0));
      vec3 coat = tone < 0.18 ? vec3(0.12, 0.17, 0.24) : tone < 0.34 ? vec3(0.13, 0.24, 0.19) : tone < 0.5 ? vec3(0.17, 0.16, 0.16) : tone < 0.62 ? vec3(0.42, 0.14, 0.13) : tone < 0.74 ? vec3(0.84, 0.81, 0.74) : tone < 0.87 ? vec3(0.45, 0.30, 0.19) : vec3(0.36, 0.46, 0.47);
      if (base > 0.0 && y < base) {
        if (hash(vec3(seed, 3.9, 8.8)) > 0.4) {
          // A shop: a painted frame with a board on top, a low panel, tall panes and a door.
          float sx = (fract(vWall.x * 0.5) - 0.5) * 2.0 * bay, way = abs(sx - 0.35 * bay);
          paint = mix(paint, coat, gate(abs(sx), -1.0, bay - 0.2, dot2) * gate(y, -1.0, 4.05, dot2));
          paint *= 1.0 + 0.14 * gate(y, 3.92, 4.05, dot2) - 0.35 * gate(y, 3.12, 3.24, dot2);
          pane = gate(y, way < 0.6 ? 0.06 : 0.55, 3.12, dot2) * gate(abs(sx), -1.0, bay - 0.38, dot2);
          pane *= (1.0 - gate(abs(way - 0.66), -1.0, 0.055, dot2)) * (1.0 - gate(abs(sx + 0.32 * bay), -1.0, 0.035, dot2)) * (1.0 - gate(abs(y - 2.42), -1.0, 0.04, dot2));
          vec3 goods = mix(vec3(0.28, 0.23, 0.18), vec3(0.74, 0.63, 0.46), grain(vec2(run * 1.7, y * 2.1) + tone * 40.0));
          glass = mix(mix(vec3(0.13, 0.16, 0.19), mirrored, 0.22 + 0.5 * graze), goods, 0.55 * (1.0 - smoothstep(1.5, 2.9, y)));
          // Some are closed today.
          if (fract(tone * 7.0) > 0.86) { pane = 0.0; if (abs(sx) < bay - 0.38 && y < 3.12) paint = vec3(0.50, 0.51, 0.51) * (0.86 + 0.24 * close * smoothstep(0.1, 0.5, fract(y / 0.11)) + 0.08 * wear); }
        } else {
          // Nobody sells anything here: blocks of stone, windows with deep frames, and a tall door.
          float wx = abs(fract(vWall.x) - 0.5) * bay, bed = min(fract(y / 0.46), 1.0 - fract(y / 0.46)) * 0.46;
          paint *= 1.0 - 0.22 * (1.0 - smoothstep(0.008, 0.02 + dot2, bed)) * close;
          bool door = hash(vec3(floor(vWall.x), seed, 9.0)) > 0.8;
          float half2 = door ? 0.85 : 0.6, low = door ? 0.0 : 1.05, high = door ? 3.1 : 3.3, in2 = min(half2 - wx, min(door ? 9.0 : y - low, high - y));
          paint = mix(paint, min(paint * 1.12 + 0.02, vec3(0.96)), gate(-in2, 0.0, 0.17, dot2));
          pane = 0.0;
          if (door) paint = mix(paint, coat * (0.9 + 0.12 * wear) * (1.0 - 0.4 * close * max(gate(wx, -1.0, 0.012, dot2), 1.0 - smoothstep(0.012, 0.03, abs(max(abs(wx - 0.43) - 0.25, abs(mod(y, 1.45) - 0.75) - 0.5))))), gate(-in2, -9.0, 0.0, dot2));
          else {
            float bars = max(1.0 - smoothstep(0.06, 0.06 + dot2, in2), max(gate(wx, -1.0, 0.03, dot2), gate(abs(y - 2.6), -1.0, 0.025, dot2)));
            pane = gate(-in2, -9.0, 0.0, dot2) * (1.0 - bars);
            paint = mix(paint, trim, gate(-in2, -9.0, 0.0, dot2) * bars);
          }
        }
      } else if (facade < 0.5 && body > 0.5) {
        vec2 size = (hole.yw - hole.xz) * vec2(bay, storey), q = (within - hole.xz) * vec2(bay, storey);
        float wx = abs(q.x - size.x * 0.5), in2 = min(size.x * 0.5 - wx, min(q.y, size.y - q.y));
        if (base < 0.5 && cell.y < 0.5 && hash(vec3(cell.x, seed, 9.0)) > 0.74) {
          // Low houses have their front door between the windows.
          float leaf = gate(wx, -1.0, 0.5, dot2) * gate(y, -1.0, 2.15, dot2);
          paint = mix(paint, min(paint * 1.12 + 0.02, vec3(0.96)), gate(wx, -1.0, 0.64, dot2) * gate(y, -1.0, 2.31, dot2));
          paint = mix(paint, coat * (1.0 - 0.35 * close * (1.0 - smoothstep(0.012, 0.03, abs(max(wx - 0.32, abs(mod(y, 1.0) - 0.55) - 0.32))))), leaf);
          pane = 0.0;
        } else {
          float bars = max(1.0 - smoothstep(0.06, 0.06 + dot2, in2), gate(wx, -1.0, 0.032, dot2));
          if (style > 0.3) bars = max(bars, gate(abs(q.y - size.y * 0.7), -1.0, 0.024, dot2));
          float ledge = gate(wx, -1.0, size.x * 0.5 + 0.1, dot2);
          if (hash(vec3(seed, 4.1, 3.3)) > 0.4) paint = mix(paint, min(paint * 1.12 + 0.02, vec3(0.96)), gate(-in2, 0.0, 0.14, dot2));
          paint *= 1.0 + ledge * (0.16 * gate(q.y, -0.10, 0.0, dot2) - 0.26 * gate(q.y, -0.20, -0.10, dot2));
          paint = mix(paint, trim, pane * bars);
          pane *= 1.0 - bars;
          // Around warm seas, where roofs are pale and warm too, windows have shutters.
          if (uRoofs[0].r - uRoofs[0].b > 0.062 && hash(vec3(seed, 9.3, 2.2)) > 0.3) {
            vec3 slat = dot(paint0, vec3(0.3, 0.59, 0.11)) > 0.87 ? vec3(0.22, 0.40, 0.58) : style < 0.35 ? vec3(0.23, 0.34, 0.26) : style < 0.7 ? vec3(0.40, 0.28, 0.19) : vec3(0.52, 0.58, 0.56);
            slat *= 0.80 + 0.26 * close * smoothstep(0.2, 0.6, fract(q.y / 0.075)) + 0.13 * (1.0 - close);
            bool shut = hash(vec3(cell.yx, seed + 9.0)) > 0.78;
            float wing = gate(q.y, -0.03, size.y + 0.03, dot2) * (shut ? gate(wx, 0.012, size.x * 0.5, dot2) : gate(wx, size.x * 0.5 + 0.03, size.x * 0.96, dot2));
            paint = mix(paint, slat, wing);
            pane *= 1.0 - wing;
          }
        }
      }
      paint = mix(paint0, paint, there); glass = mix(glass0, glass, there); pane = mix(pane0, pane, there);
    }
  }
`;

/** Facade number of a church, temple or mosque on the live maps. OpenCities leaves such walls bare, as number 5. */
export const SACRED = 5.3;
/** Bare walls up close: courses of stone, and tall arched windows in a place of worship. */
export const bare = /* glsl */ `
  else if (facade < 5.5) {
    float run = vPos.x * -n.z + vPos.z * n.x, y = vWall.y, dot2 = max(length(vec2(dFdx(run), dFdy(run))), fwidth(y));
    float there = 1.0 - smoothstep(0.09, 0.26, dot2), close = 1.0 - smoothstep(0.02, 0.07, dot2);
    if (there > 0.0) {
      float row = floor(y / 0.42), k = run / 0.86 + 0.5 * mod(row, 2.0) + hash(vec3(row, seed, 4.0));
      float joint = 1.0 - smoothstep(0.006, 0.016 + dot2, min(min(fract(k), 1.0 - fract(k)) * 0.86, min(fract(y / 0.42), 1.0 - fract(y / 0.42)) * 0.42));
      paint *= 1.0 + there * (0.12 * (grain(vec2(run, y) * 0.55 + seed) - 0.5) + 0.08 * close * (grain(vec2(run, y) * 9.0) - 0.5) + 0.07 * close * (hash(vec3(floor(k), row, seed)) - 0.5));
      paint *= 1.0 - 0.18 * joint * close;
      if (facade > 5.1 && tall > 3.5) {
        float wx = abs(fract(vWall.x) - 0.5) * 3.0, half2 = clamp(tall * 0.065, 0.26, 0.62), sill = tall * 0.32, spring = tall * 0.66;
        // How far a spot is outside the opening: straight sides, and half a circle on top.
        float away = max(y < spring ? wx - half2 : length(vec2(wx, y - spring)) - half2, sill - y), on = step(0.2, hash(vec3(floor(vWall.x), seed, 21.0))) * there;
        paint = mix(paint, min(paint * 1.14 + 0.03, vec3(0.96)), gate(away, -9.0, 0.2, dot2) * on);
        float bars = max(1.0 - smoothstep(0.05, 0.05 + dot2, -away), max(gate(wx, -1.0, 0.025, dot2), 1.0 - smoothstep(0.02, 0.02 + dot2, min(fract(y / 0.7), 1.0 - fract(y / 0.7)) * 0.7)));
        pane = gate(away, -9.0, 0.0, dot2) * on;
        glass = mix(mix(vec3(0.11, 0.13, 0.16), mix(uHorizon, uMid, 0.6), 0.14 + 0.4 * pow(1.0 - max(dot(n, eye), 0.0), 3.0)), vec3(0.16, 0.15, 0.14), bars * close);
        lamp = 0.4;
      }
    }
  }
`;
