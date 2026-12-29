// What the page and the rooms say to each other.

/** Where someone is and what they are doing: latitude, longitude, meters above the sea, heading, meters per second, what they do as bits, how they get around, the paint, and how fast they rise. */
export type Spot = [lat: number, lon: number, up: number, turn: number, speed: number, bits: number, way: number, coat: number, rising: number];
export const AIR = 1, HOVER = 2, WAVE = 4;
export type Person = { id: string; name: string; look: string; spot: Spot; /** Their microphone is on. */ voice?: boolean };
export type Online = { name: string; look: string; at: [lat: number, lon: number]; room: string; id: string };
export type ToRoom = { t: "hi"; name: string; look: string; spot: Spot } | { t: "at"; spot: Spot } | { t: "say"; text: string } | { t: "who"; name: string; look: string } | { t: "voice"; on: boolean } | { t: "line"; to: string; note: string };
export type FromRoom =
  | { t: "you"; id: string; people: Person[] }
  | { t: "in"; person: Person }
  | { t: "at"; list: [id: string, spot: Spot][] }
  | { t: "say"; id: string; name: string; text: string }
  | { t: "out"; id: string }
  | { t: "voice"; id: string; on: boolean }
  /** How two microphones find each other. */
  | { t: "line"; id: string; note: string }
  | { t: "full" };

/** Rooms are large areas, so people almost never cross from one to the next. The lines are placed away from big cities. */
export const WIDE = 2.8125, TALL = 2.5;
export const roomOf = ([lat, lon]: readonly [number, number]) => `${Math.floor((lat + 90 - 2.4) / TALL)}_${Math.floor((((lon + 180 - 1.7675) % 360) + 360) % 360 / WIDE)}`;
/** How far people see and hear each other, in meters. */
export const NEAR = 4000;
/** How close two people must be to open a voice line, in meters. Hearing ends well before that. */
export const CALL = 200;
export const apart = (a: readonly number[], b: readonly number[]) => Math.hypot((a[0] - b[0]) * 111_320, (((((a[1] - b[1] + 180) % 360) + 360) % 360) - 180) * 111_320 * Math.cos((a[0] * Math.PI) / 180));

export const cleanName = (v: unknown) => (typeof v === "string" ? v.replace(/[\p{C}<>]/gu, "").replace(/\s+/g, " ").trim().slice(0, 20) : "") || "Walker";
export const cleanLook = (v: unknown) => (typeof v === "string" && /^[a-h]$/.test(v) ? v : "a");
/** Chat is plain words: no addresses to click, and nothing invisible. */
export const cleanText = (v: unknown) => (typeof v === "string" ? v.replace(/\p{C}/gu, " ").replace(/(https?:\/\/|www\.)\S+/gi, "[link]").replace(/\s+/g, " ").trim().slice(0, 200) : "");
export function cleanSpot(v: unknown): Spot | null {
  if (!Array.isArray(v) || v.length !== 9 || !v.every((n) => typeof n === "number" && Number.isFinite(n))) return null;
  const [lat, lon, up, turn, speed, bits, way, coat, rising] = v as Spot;
  if (Math.abs(lat) > 85.1 || Math.abs(lon) > 180 || Math.abs(up) > 20_000) return null;
  const to = (n: number, most: number) => Math.max(0, Math.min(most, Math.floor(n)));
  return [lat, lon, up, turn % (Math.PI * 2), Math.max(-400, Math.min(400, speed)), to(bits, 7), to(way, 20), to(coat, 10), Math.max(-300, Math.min(300, rising))];
}
