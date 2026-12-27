// Finds any place on Earth by its name.
import { API } from "./rooms.ts";
import { together } from "./shops.ts";

export type Hit = { name: string; where: string; at: [lat: number, lon: number]; /** A whole town, so people begin in its main street instead of right at the spot. */ town?: boolean; /** Which way to look from the spot, in compass degrees. */ facing?: number };
export async function find(words: string, near: [number, number] | null, signal: AbortSignal): Promise<Hit[]> {
  // A pasted latitude and longitude goes right there.
  const spot = /^\s*(-?\d+(?:\.\d+)?)\s*[, ]\s*(-?\d+(?:\.\d+)?)\s*$/.exec(words);
  if (spot && Math.abs(Number(spot[1])) < 84 && Math.abs(Number(spot[2])) <= 180) return [{ name: "This spot", where: `${spot[1]}, ${spot[2]}`, at: [Number(spot[1]), Number(spot[2])] }];
  const r = await fetch(`${API}/find?${new URLSearchParams({ q: words, ...(near && { lat: near[0].toFixed(0), lon: near[1].toFixed(0) }) })}`, { signal });
  if (!r.ok) throw new Error(`Search answered ${r.status}.`);
  return r.json() as Promise<Hit[]>;
}

/** Makes a text field suggest places as someone types. `local` finds shops in the town around them. */
export function searching(field: HTMLInputElement, list: HTMLElement, near: () => [number, number] | null, pick: (hit: Hit) => void, local?: (words: string) => ReturnType<typeof import("./shops.ts").shopsBy>) {
  let timer: ReturnType<typeof setTimeout> | undefined, asked: AbortController | null = null, hits: Hit[] = [];
  const close = () => { list.hidden = true; }, line = (text: string) => { const li = document.createElement("li"); li.textContent = text; list.replaceChildren(li); list.hidden = false; };
  const choose = (h: Hit) => { close(); field.value = h.name; pick(h); };
  const look = async () => {
    const words = field.value.trim();
    asked?.abort();
    if (words.length < 2) { hits = []; return close(); }
    const mine = (asked = new AbortController());
    try {
      const shops = local?.(words) ?? { hits: [], sure: true };
      const world = await find(words, near(), mine.signal).catch(async (e) => { if (mine.signal.aborted || !(await shops).hits.length) throw e; return []; });
      hits = together(words, world, await shops);
      if (mine.signal.aborted) return;
      if (!hits.length) return line("Nothing by that name.");
      list.replaceChildren(...hits.map((h) => { const li = document.createElement("li"), b = document.createElement("button"), s = document.createElement("small"); b.type = "button"; b.textContent = h.name; s.textContent = h.where; b.append(s); b.addEventListener("click", () => choose(h)); li.append(b); return li; }));
      list.hidden = false;
    } catch { if (!mine.signal.aborted) line("Search isn't answering. Try again in a moment."); }
  };
  field.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(look, 280); });
  field.addEventListener("keydown", async (e) => {
    e.stopPropagation();
    if (e.key === "ArrowDown") { e.preventDefault(); list.querySelector("button")?.focus(); }
    if (e.key === "Escape") close();
    if (e.key === "Enter" && field.value.trim()) { e.preventDefault(); clearTimeout(timer); await look(); if (hits[0]) choose(hits[0]); }
  });
  field.addEventListener("blur", () => setTimeout(() => { if (!list.contains(document.activeElement)) close(); }, 200));
  return { close };
}
