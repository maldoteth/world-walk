// Finds the shops, cafes and pubs of the town around someone, by name or by kind, the nearest first.
import type { Hit } from "./find.ts";

type Row = { name: string; kind: string; spots: [lat: number, lon: number][] };
type Shop = Row & { at: [lat: number, lon: number]; away: number };

/** The map's own words for what a shop sells, as people say them. */
const SAID: Record<string, string> = { yes: "shop", doityourself: "DIY store", car: "car dealer", car_repair: "garage", trade: "trade counter", alcohol: "off-licence", mobile_phone: "phone shop", jewelry: "jeweller", beauty: "beauty salon", books: "bookshop", clothes: "clothes shop", shoes: "shoe shop", charity: "charity shop", convenience: "corner shop", gas: "petrol station" };
export const said = (kind: string) => SAID[kind] ?? kind.replace(/[_-]+/g, " ");
/** Every word people might type for a kind of shop. */
const words = (kind: string) => { const word = said(kind), plain = kind.replace(/[_-]+/g, " "); return [word, `${word}s`, plain, `${plain}s`, ...(kind === "cafe" ? ["coffee"] : [])]; };

/** Each shop at its branch closest to someone, and those in order of how far they are. */
export function near(rows: Row[], [lat, lon]: [number, number]): Shop[] {
  const wide = Math.cos((lat * Math.PI) / 180), far = (s: [number, number]) => Math.hypot(s[0] - lat, (s[1] - lon) * wide) * 111_320;
  return rows.filter((r) => r.spots.length).map((r) => { const at = r.spots.reduce((a, b) => (far(b) < far(a) ? b : a)); return { ...r, at, away: far(at) }; }).sort((a, b) => a.away - b.away);
}
const distance = (m: number) => (m < 950 ? `${Math.max(10, Math.round(m / 10) * 10)} m` : `${(m / 1000).toFixed(1)} km`);
export const hitOf = ({ name, kind, at, away }: Shop): Hit => { const word = said(kind); return { name, where: `${word[0].toUpperCase()}${word.slice(1)}, ${distance(away)} away`, at }; };

type Street = { shops: { name?: string; kind: string; at: [lat: number, lon: number] }[] };
/** A place's list for the search, or the shops in the streets of a part of the world that is made on the spot. */
async function rowsIn(folder: string, shopRows: (list: never) => Row[]): Promise<Row[]> {
  const live = folder.includes("/live/"), r = await fetch(`${folder}/${live ? "street" : "shops"}.json`);
  if (!r.ok) throw new Error(`Shops answered ${r.status}.`);
  const made = await r.json();
  return live ? (made as Street).shops.flatMap(({ name, kind, at }) => (name ? [{ name, kind, spots: [at] }] : [])) : shopRows(made as never);
}

/** `sure` is false when it only fits apart from typing mistakes, and `kind` is true when someone asked for a kind of shop, such as a cafe. */
type Found = { hits: Hit[]; sure: boolean; kind?: boolean };
const kept = new Map<string, Promise<Row[]>>();
/** What fits in one place. */
export async function shopsBy(query: string, folder: string, at: [number, number]): Promise<Found> {
  try {
    const { entry, find, shopRows } = await import("opencities-site/lib/find.ts");
    let rows = kept.get(folder);
    if (!rows) kept.set(folder, (rows = rowsIn(folder, shopRows)));
    rows.catch(() => kept.delete(folder));
    const { found, exact } = find(near(await rows, at).map((s) => entry(s, [s.name, ...words(s.kind)])), query);
    const typed = query.trim().toLowerCase();
    return { hits: found.slice(0, exact ? 4 : 2).map(hitOf), sure: exact, kind: found.some((s) => words(s.kind).some((w) => w.toLowerCase() === typed)) };
  } catch { return { hits: [], sure: true }; }
}

/** Shops first, except when someone typed the whole name of a town. A few towns are called Cafe, but whoever types that wants a coffee. */
export function together(query: string, world: Hit[], { hits, sure, kind }: Found): Hit[] {
  if (!sure) return world.length ? world : hits;
  const same = (h: Hit) => !kind && h.town && h.name.toLowerCase() === query.trim().toLowerCase();
  // The world's search knows many of the same shops.
  const other = world.filter((w) => !hits.some((h) => h.name === w.name && Math.hypot(h.at[0] - w.at[0], h.at[1] - w.at[1]) < 0.002));
  return [...other.filter(same), ...hits, ...other.filter((h) => !same(h))].slice(0, hits.length > 2 ? 6 : 9);
}
