// Puts mapped street furniture (furniture/gb, see scripts/furniture.mjs) where it can stand, all but the post boxes, which OpenCities draws (scripts/postboxes.mjs): beside the road and not in it, and facing it. A zebra crossing gets its stripes and its two beacons.
import { existsSync, readFileSync } from "node:fs";

/** Painted on the road: a zebra crossing, and one with traffic lights. */
export const ZEBRA = 8, STUDS = 9;
/** The numbers that src/props.ts has shapes for. */
export const PHONE = 11, BUS = 12, SHELTER = 13, BENCH = 14, BIN = 15, BOLLARD = 16, BEACON = 17, LIGHTS = 18, BIKES = 19, FLAG = 20, CABINET = 21, SIGNPOST = 22, MEMORIAL = 23;
const STAND = { phone: PHONE, bus: BUS, shelter: SHELTER, bench: BENCH, bin: BIN, bollard: BOLLARD, bikes: BIKES, flag: FLAG, cabinet: CABINET, signpost: SIGNPOST, memorial: MEMORIAL };
/** How far from the edge of the road the middle of each stands at least, in half meters like everything here. */
const CLEAR = { [SHELTER]: 2.6, [BENCH]: 2, [PHONE]: 2, [MEMORIAL]: 4, [BIKES]: 1.8 };
/** People walk among these, in streets where nobody drives. */
const ON_FOOT = 5;

/** `file` is one town's list, `spot` turns latitude and longitude into the map's own numbers, `near` tells the streets around a spot, and `full` whether a house stands there. Six numbers for each thing, as in scripts/gardens.mjs: what it is, where, the compass direction it faces, and two more. */
export function furnish(file, spot, near, full) {
  if (!existsSync(file)) return [];
  const list = JSON.parse(readFileSync(file, "utf8")), out = [], taken = new Map();
  /** Whether nothing of the same kind stands within `far` yet. */
  const free = (kind, x, y, far) => { const all = taken.get(kind) ?? []; if (all.some(([a, b]) => Math.hypot(a - x, b - y) < far)) return false; all.push([x, y]); taken.set(kind, all); return true; };
  const put = (kind, x, y, dx, dy, more = 0) => { const v = [Math.round(x * 4), Math.round(y * 4)]; if (v.every((q) => Math.abs(q) < 32700)) out.push(kind, ...v, Math.round(((((Math.atan2(dx, dy) * 180) / Math.PI) % 360) + 360) % 360 * 4), more, Math.abs(Math.round(x * 7 + y * 13)) % 1000); };
  const street = (x, y) => near(x, y).reduce((best, s) => { const d = s.away(x, y) - s.wide; return !best || d < best.d ? { d, s } : best; }, null);
  /** Moves something out of the road, and says which way the road is from there. */
  const beside = (x, y, clear) => {
    const at = street(x, y);
    if (!at) return [x, y, 0, -1];
    const [qx, qy] = at.s.nearest(x, y), off = Math.hypot(x - qx, y - qy), [ox, oy] = off > 0.2 ? [(x - qx) / off, (y - qy) / off] : [-at.s.dir[1], at.s.dir[0]], need = at.s.wide <= ON_FOOT ? 0 : at.s.wide + clear;
    return off >= need ? [x, y, -ox, -oy] : [qx + ox * need, qy + oy * need, -ox, -oy];
  };
  const stand = (kind, at, more, far) => {
    let [x, y, dx, dy] = beside(...at, CLEAR[kind] ?? 1.2);
    for (let i = 0; i < 4 && full(x, y); i++) { x += dx * 1.4; y += dy * 1.4; }
    const s = street(x, y);
    if (full(x, y) || (s && s.s.wide > ON_FOOT && s.d < 0.5) || !free(kind, x, y, far)) return;
    if (kind === BENCH && more !== undefined) { dx = Math.sin((more * Math.PI) / 180); dy = Math.cos((more * Math.PI) / 180); }
    put(kind, x, y, dx, dy);
  };
  for (const [name, kind] of Object.entries(STAND)) for (const [lat, lon, more] of list[name] ?? []) stand(kind, spot(lat, lon), more, kind === BOLLARD || kind === BIN ? 1 : kind === SHELTER ? 12 : 2);
  // A bus stop with a shelter that isn't on the map by itself.
  for (const [lat, lon, more] of list.bus ?? []) if (more) { const [x, y, dx, dy] = beside(...spot(lat, lon), CLEAR[SHELTER]); if (!full(x + dy * 5, y - dx * 5) && !full(x + dy * 5 - dx * 2, y - dx * 5 - dy * 2)) { const s = street(x + dy * 5, y - dx * 5); if ((!s || s.d > 1.5) && free(SHELTER, x + dy * 5, y - dx * 5, 24)) put(SHELTER, x + dy * 5, y - dx * 5, dx, dy); } }
  for (const [lat, lon, signals] of list.zebra ?? []) {
    const [x, y] = spot(lat, lon), at = street(x, y);
    if (!at || at.s.wide <= ON_FOOT || at.s.away(x, y) > 3 || !free(ZEBRA, x, y, 14)) continue;
    const [qx, qy] = at.s.nearest(x, y), [dx, dy] = at.s.dir, w = at.s.wide, straight = [-16, 16].every((t) => near(qx + dx * t, qy + dy * t).some((s) => s.away(qx + dx * t, qy + dy * t) < 1.2 && s.wide === w));
    put(signals ? STUDS : ZEBRA, qx, qy, dx, dy, Math.round(w * 4) + (straight ? 256 : 0));
    // On the left of each driver, just before the crossing.
    for (const way of [1, -1]) { const px = qx - dx * way * (signals ? 4.6 : 3.8) - dy * way * (w + 1), py = qy - dy * way * (signals ? 4.6 : 3.8) + dx * way * (w + 1); if (!full(px, py)) put(signals ? LIGHTS : BEACON, px, py, -dx * way, -dy * way); }
  }
  return out;
}

/** Where a town's traffic lights are, east and south in meters. The engine puts its own at every large crossing, and leaves out the ones that aren't here. */
export function litOf(file, spot) {
  if (!existsSync(file)) return undefined;
  return (JSON.parse(readFileSync(file, "utf8")).lights ?? []).flatMap(([lat, lon]) => { const [x, y] = spot(lat, lon); return [Math.round(x / 2), Math.round(-y / 2)]; });
}
