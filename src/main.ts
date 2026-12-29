import { type CityView, isRide, mountCity, PAINTS, type Region, regions, type Shown, type Time, type View, WAYS } from "opencities/engine";
import { AIR, apart, cleanName, HOVER, type Online, type Person, type Spot } from "../rooms/protocol.ts";
import { type Hit, searching } from "./find.ts";
import { yards } from "./gardens.ts";
import { shopsBy } from "./shops.ts";
import { readSpot, spotLink } from "./link.ts";
import { cellAt, isLive, metersBetween, regionOf, regionsAround } from "./live/grid.ts";
import { beginIn, lookAt, nameAt, serve } from "./live/serve.ts";
import type { Known } from "./live/styles.ts";
import { coatNumber, people, wayNumber } from "./people.ts";
import { online, rooms } from "./rooms.ts";
import { LINK, voice } from "./voice.ts";
import { BASE, CAR, FOLDER, LOOKS, type PaintName, type Walker, type Way } from "./stage.ts";

type City = Known & { names?: Region["names" & keyof Region] };
const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const button = (text: string, act: () => void, more: Partial<HTMLButtonElement> = {}) => { const b = document.createElement("button"); b.type = "button"; b.textContent = text; Object.assign(b, more); b.addEventListener("click", act); return b; };
const saved = { get: (k: string) => { try { return localStorage.getItem(`walk-${k}`); } catch { return null; } }, set: (k: string, v: string) => { try { localStorage.setItem(`walk-${k}`, v); } catch { /* Storage is blocked. */ } } };
const world = $("world"), steer = $("steer"), hud = $("hud");

/** Somewhere to begin for people who don't know where to go. */
const IDEAS: Hit[] = [
  { name: "London", where: "", at: [51.5005, -0.1243] }, { name: "Winchester", where: "", at: [51.0605, -1.3131], town: true }, { name: "Brighton", where: "", at: [50.8225, -0.1372], town: true }, { name: "Guildford", where: "", at: [51.2362, -0.5735], town: true }, { name: "Portsmouth", where: "", at: [50.7955, -1.1075], town: true }, { name: "New York", where: "", at: [40.758, -73.9855] }, { name: "Paris", where: "", at: [48.8606, 2.2945] }, { name: "Tokyo", where: "", at: [35.6595, 139.7005] },
];
const WAY_NAMES: Record<string, string> = { walk: "On foot", coupe: "Car", carpet: "Magic carpet", duck: "Giant duck", tub: "Bathtub", cloud: "Cloud" };
/** OpenCities adds and drops ways to get around, so one that we haven't named yet goes by its own name. */
const wayName = (w: Way) => WAY_NAMES[w] ?? w[0].toUpperCase() + w.slice(1);
/** What the sky button goes through. */
const SKIES: { name: string; time: Time; weather: Parameters<CityView["weather"]>[0] }[] = [
  { name: "Afternoon", time: "afternoon", weather: null }, { name: "Sunset", time: "sunset", weather: null }, { name: "Night", time: "night", weather: null }, { name: "Sunrise", time: "sunrise", weather: null }, { name: "Noon", time: "noon", weather: null },
  { name: "Rain", time: "afternoon", weather: "rain" }, { name: "Rainy night", time: "night", weather: "rain" }, { name: "Snow", time: "noon", weather: "snow" }, { name: "Snowy night", time: "night", weather: "snow" },
];
const dress = (view: CityView) => { view.weather(SKIES[sky].weather); view.time(SKIES[sky].time); };

let toastTimer: ReturnType<typeof setTimeout> | undefined;
function toast(text: string | null, stay = false) { const t = $("toast"); clearTimeout(toastTimer); t.hidden = !text; if (text) { t.textContent = text; if (!stay) toastTimer = setTimeout(() => (t.hidden = true), 3500); } }

// Which maps there are.
let cities: Region[] = [], known: City[] = [];
/** The hand-made city at a spot, or else that part of the world. */
const regionAt = (at: [number, number]): Region => {
  const inside = (r: Region) => r.reach - Math.max(Math.abs(at[0] - r.center[0]) * 111_320, Math.abs(at[1] - r.center[1]) * 111_320 * Math.cos((r.center[0] * Math.PI) / 180));
  return cities.filter((c) => !c.link && inside(c) > 60).sort((a, b) => inside(b) - inside(a))[0] ?? regionOf(cellAt(at));
};
/** Everything someone could walk to from a spot, about 100 km around. */
const areasAt = (at: [number, number], with_: Region[]) => { const list = [...cities, ...regionsAround(at, 16)]; for (const r of with_) if (!list.some((a) => a.id === r.id)) list.push(r); return list; };

// What is on the screen.
let region: Region, shown: { node: HTMLElement; view: CityView; remove: () => void } | null = null, walker: Walker | null = null, roam: ReturnType<typeof regions> | null = null, middle: [number, number] = [0, 0], walking = false, moving = false, /** The map shows its own opening view. */ home = false;
let name = cleanName(saved.get("name") ?? ""), look = LOOKS.includes(saved.get("look") ?? "") ? saved.get("look")! : LOOKS[Math.floor(Math.random() * LOOKS.length)], way: Way = "walk", coat: PaintName = "red", sky = 0, me = "";
let target: Hit | null = null;
const muted = new Set<string>();
const crowd = people($("tags"), (p) => menu(p));
const line = rooms({
  all: (list, id) => { me = id; talk.joined(id); crowd.all(list.filter((p) => !muted.has(p.name))); counted(); }, came: (p) => { if (!muted.has(p.name)) crowd.add(p); counted(); }, went: (id) => { talk.gone(id); crowd.remove(id); if (around) around = { total: around.total - 1, people: around.people.filter((p) => p.id !== id) }; counted(); }, moved: crowd.move,
  said: (id, who, text) => { if (muted.has(who)) return; if (id !== me) crowd.say(id, text); say(who, text, id === me); },
  voice: (id, on) => { crowd.voice(id, on); if (!on) talk.gone(id); }, line: (id, note) => { if (crowd.list().some((p) => p.id === id)) void talk.heard(id, note); },
  state: (s) => { $("crowd").classList.toggle("on", s === "on"); if (s === "full") toast("This area is full, so you are walking alone for now."); void count(); },
});

/** Talking out loud to whoever is near. Both people turn it on, so nobody is on a line they didn't ask for. */
const talk = voice((to, note) => line.line(to, note));
let asking = false, told = 0;
async function speak() {
  if (asking) return;
  const b = $("voice"), show = () => { b.setAttribute("aria-pressed", String(talk.on)); b.setAttribute("aria-label", talk.on ? "Turn voice chat off" : "Talk to people near you"); b.title = `${b.getAttribute("aria-label")} (T)`; };
  if (talk.on) { talk.stop(); line.voice(false); for (const p of crowd.list()) crowd.talking(p.id, false); show(); return toast("Voice chat off"); }
  asking = true;
  try { await talk.start(); line.voice(true); toast("Voice chat on. The closer people are, the louder they get."); } catch (e) { toast((e as Error).name === "NotAllowedError" ? "Allow the microphone for this page, then try again." : "No microphone found."); } finally { asking = false; show(); }
}
function voices() {
  const near = crowd.voices();
  if (talk.on) { talk.place(near); for (const p of near) crowd.talking(p.id, talk.talking(p.id)); return; }
  const first = near.find((p) => p.far < LINK);
  if (first && Date.now() - told > 180_000) { told = Date.now(); toast(`${first.name} has voice chat on. ${matchMedia("(pointer: coarse)").matches ? "Tap the microphone" : "Press T"} to talk.`); }
}

/** Puts a map on the screen, seen from above. */
function open(r: Region, at?: [number, number]) {
  home = !at;
  return new Promise<void>((done, fail) => {
    const node = document.createElement("div");
    world.prepend(node);
    const remove = mountCity(node, {
      place: r.id, base: BASE, label: "3D map", ...(at && { camera: { at, facing: 30, rise: 0.42, distance: 420 } }),
      onReady(view) { const old = shown; shown = { node, view, remove }; region = r; dress(view); if (old) { old.remove(); old.node.remove(); } done(); },
      onError(e) { remove(); node.remove(); fail(e); },
    });
  });
}
const spotNow = (): Spot | null => {
  const p = shown?.view.pass();
  if (!p || !walker) return null;
  const r = (n: number, k: number) => Math.round(n * k) / k;
  return [r(p.at[0], 1e7), r(p.at[1], 1e7), r(p.y, 100), r(p.turn, 100), r(isRide(p.way) ? Math.sign(p.ahead || 1) * walker.speed() : walker.speed(), 10), (p.air ? AIR : 0) | (p.air && p.pack && p.soaring ? HOVER : 0), wayNumber(p.way), coatNumber(p.coat), r(p.rising, 10)];
};
const rest = yards(), garden = () => { const p = shown?.view.pass(); if (walking && p) rest.follow(p.at[0], p.at[1]); };
const settle = (view: Shown["view"], id: string) => void rest.show(view, id).then(garden).catch((e) => console.warn(e));
/** From behind them, through their own eyes, or around them for a photo. */
let sight: View = "behind";
function see(to: View) {
  if (!walker) return;
  walker.setView(to);
  sight = to;
  const posing = to === "orbit";
  document.body.classList.toggle("photo", posing);
  $("photo").hidden = !posing;
  $("eyes").setAttribute("aria-pressed", String(to === "first"));
  if (posing) { closeTray(); big(false); toast(matchMedia("(pointer: coarse)").matches ? "Drag to circle, pinch to zoom" : "Drag to circle, scroll to zoom"); }
  steer.focus({ preventScroll: true });
}
const toggle = (to: View) => see(sight === to ? "behind" : to);
/** A photo of what is on the screen, with the credits of the map on it. */
async function snap() {
  const b = $<HTMLButtonElement>("snap");
  b.disabled = true;
  try {
    const picture = await shown?.view.snapshot();
    if (!picture) throw new Error("No picture.");
    const file = new File([picture], `${($("town").textContent || "world").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "-")}.jpg`, { type: picture.type });
    // A phone saves it from its share sheet.
    if (matchMedia("(pointer: coarse)").matches && navigator.canShare?.({ files: [file] })) await navigator.share({ files: [file] });
    else { const a = document.createElement("a"); a.href = URL.createObjectURL(file); a.download = file.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 10_000); toast("Photo saved"); }
  } catch (e) { if ((e as Error).name !== "AbortError") toast("That photo didn't work. Try again."); } finally { b.disabled = false; }
}
const watch = (w: Walker) => w.watch((d) => { $("hover").setAttribute("aria-pressed", String(d.hovering)); $("down").hidden = !d.high; });

function wander(at: [number, number]) {
  roam?.dispose();
  middle = at;
  roam = regions({
    areas: areasAt(at, [region]), first: { id: region.id, node: shown!.node, view: shown!.view, walker: walker!, remove: shown!.remove }, holder: world, base: BASE, folder: FOLDER, avatar: look, car: CAR,
    prepare: dress,
    onCross(to: Region, next: Shown) {
      region = to; shown = next; walker = next.walker; walker.setView(sight);
      crowd.show(next.view); settle(next.view, to.id); watch(next.walker); void small(); void where();
      const got = next.view.pass();
      if (got && (got.way !== way || got.coat !== coat)) void next.walker.use(way, coat, CAR).catch(() => {});
    },
  });
}
/** The main street of a town, or the very spot of anything else. */
async function startOf({ at, town }: Hit, area: Region): ReturnType<typeof beginIn> {
  if (town) return beginIn(at, area, BASE);
  await lookAt(at);
  return { at };
}
/** Turns people toward the building they chose, because they arrive on the street beside it. A shared link says which way to look. */
function face({ at, town, facing }: Hit) {
  const now = spotNow();
  if (town || !now || !walker) return;
  if (facing !== undefined) return walker.look((walker.facing() + (facing * Math.PI) / 180) / 0.005, 0);
  const north = at[0] - now[0], east = (at[1] - now[1]) * Math.cos((at[0] * Math.PI) / 180);
  if (Math.hypot(north, east) * 111_320 < 6) return;
  walker.look((walker.facing() + Math.atan2(east, north)) / 0.005, 0);
}
/** Goes anywhere: across the street or to the other side of the world. */
async function travel(to: Hit) {
  if (moving) return;
  $("search").hidden = true;
  if (!walking) { target = to; $<HTMLInputElement>("where").value = to.name; return; }
  moving = true;
  toast(`Going to ${to.name}`, true);
  try {
    const { at, facing } = await startOf(to, regionAt(to.at));
    const angle = Math.random() * 2 * Math.PI, step = (1.2 + Math.random() * 1.8) / 111_320, spot: [number, number] = [at[0] + Math.sin(angle) * step, at[1] + (Math.cos(angle) * step) / Math.cos((at[0] * Math.PI) / 180)];
    if (metersBetween(middle, spot) > 40_000) wander(spot);
    let ok = await roam!.go(spot);
    // The map can take a second try on a slow connection.
    if (!ok) { await new Promise((r) => setTimeout(r, 1500)); ok = await roam!.go(spot); }
    // They look down the street one way or the other. Turned around, they are put there once more.
    const yaw = (-(facing ?? 0) * Math.PI) / 180;
    if (ok && facing !== undefined && Math.cos(walker!.facing() - yaw) < 0) { walker!.look((walker!.facing() - yaw) / 0.005, 0); await shown!.view.visit(spot); }
    if (ok) face(to);
    toast(ok ? null : `${to.name} didn't open. Check your connection and try again.`);
    if (ok) { link(); void where(); }
  } catch { toast(`${to.name} didn't open. Try again in a moment.`); } finally { moving = false; steer.focus({ preventScroll: true }); }
}

// Names and people.
async function where() {
  const now = shown?.view.pass()?.at;
  if (!now) return;
  const town = isLive(region.id) ? await nameAt(now, region.id) : region.name;
  if (town) { $("town").textContent = town; document.title = `${town} | World Walk`; } else if (!$("town").textContent) $("town").textContent = "Out in the open";
}
let around: { total: number; people: Online[] } | null = null;
async function count() {
  const got = await online();
  if (got) around = got;
  counted();
}
function counted() {
  const n = Math.max(around?.total ?? 0, walking ? crowd.list().length + 1 : 0);
  $("crowd").textContent = n === 1 && walking ? "Just you" : `${n} online`;
  $("who").textContent = !walking && around?.total ? `${around.total} ${around.total === 1 ? "person is" : "people are"} walking right now.` : "";
  if (!$("online").hidden) list();
}
const far = (m: number) => (m < 1000 ? `${Math.round(m / 10) * 10} m` : m < 100_000 ? `${(m / 1000).toFixed(1)} km` : `${Math.round(m / 1000).toLocaleString()} km`);
function list() {
  const box = $("online"), here = shown?.view.pass()?.at, near = new Map(crowd.list().map((p) => [p.id, p])), rows = [...near.values()].map((p) => ({ id: p.id, name: p.name, at: [p.spot[0], p.spot[1]] as [number, number] }));
  for (const p of around?.people ?? []) if (p.id !== me && !near.has(p.id)) rows.push(p);
  const items = rows.filter((p) => !muted.has(p.name)).map((p) => ({ ...p, far: here ? apart(here, p.at) : 0 })).sort((a, b) => a.far - b.far).map((p) => {
    const row = document.createElement("div"), who = document.createElement("span"), small = document.createElement("small");
    who.textContent = p.name; small.textContent = far(p.far); who.append(small);
    row.append(who, button("Mute", () => mute(p.name, p.id)), button("Go to", () => { const now = crowd.list().find((q) => q.id === p.id); box.hidden = true; void travel({ name: p.name, where: "", at: now ? [now.spot[0], now.spot[1]] : p.at }); }));
    return row;
  });
  const empty = document.createElement("p");
  empty.textContent = "Nobody else is walking right now. Send a friend the link to this spot and they will appear next to you.";
  box.replaceChildren(...(items.length ? items : [empty]), button("Copy an invite link", invite));
}
const mute = (who: string, id: string) => { muted.add(who); talk.gone(id); crowd.remove(id); toast(`You won't see or hear ${who}.`); list(); };
function menu(p: Person) { $("online").hidden = false; $("crowd").setAttribute("aria-expanded", "true"); list(); void p; }
function say(who: string, text: string, mine: boolean) {
  const li = document.createElement("li"), b = document.createElement("b"), lines = $("lines");
  b.textContent = `${mine ? "You" : who}: `; li.append(b, text); lines.append(li);
  while (lines.children.length > 40) lines.firstChild!.remove();
  setTimeout(() => li.classList.add("old"), 14_000);
}

// Links and the small map.
const linkNow = () => { const at = shown?.view.pass()?.at; return at ? spotLink(at, walker?.facing()) : location.pathname; };
const link = () => { try { history.replaceState(null, "", linkNow()); } catch { /* Too many changes in a row. */ } };
async function invite() {
  link();
  const url = location.origin + linkNow(), text = `Come and walk around ${$("town").textContent || "here"} with me`;
  try { if (matchMedia("(pointer: coarse)").matches && navigator.share) await navigator.share({ title: "World Walk", text, url }); else { await navigator.clipboard.writeText(url); toast("Link copied. Whoever opens it lands next to you."); } } catch (e) { if ((e as Error).name !== "AbortError") toast(url); }
}
let drawn: Awaited<ReturnType<CityView["map"]>> = null, turn = 0;
async function small() {
  const mine = ++turn, old = $("map").querySelector("canvas")!, canvas = document.createElement("canvas");
  drawn?.remove(); drawn = null;
  old.replaceWith(canvas);
  const made = await shown!.view.map(canvas, () => { big(false); link(); }, [], (at) => { big(false); void travel({ name: "that spot", where: "", at }); });
  if (mine !== turn) return made?.remove();
  drawn = made;
  if ($("map").classList.contains("big")) drawn?.big(true);
}
function big(on: boolean) { $("map").classList.toggle("big", on); drawn?.big(on); if (!on) steer.focus({ preventScroll: true }); }

// Getting around.
function tray() {
  const coats = document.createElement("div");
  coats.className = "coats";
  coats.append(...(Object.keys(PAINTS) as PaintName[]).map((c) => { const b = button("", () => void use("coupe", c), { className: "coat", title: c, ariaLabel: `${c} car`, ariaPressed: String(c === coat) }); b.style.background = PAINTS[c]; return b; }));
  $("tray").replaceChildren(...WAYS.map((w) => button(wayName(w), () => void use(w), { ariaPressed: String(w === way) })), ...(way === "coupe" ? [coats] : []));
  $("ways").textContent = wayName(way);
}
async function use(next: Way, paint = coat) {
  const before = [way, coat] as const;
  way = next; coat = paint; tray(); help();
  if (next !== "coupe") closeTray();
  try { await walker?.use(next, paint, CAR); } catch { [way, coat] = before; tray(); toast("That didn't load. Try again."); }
  steer.focus({ preventScroll: true });
}
const closeTray = () => { $("tray").hidden = true; $("ways").setAttribute("aria-expanded", "false"); };
let helpTimer: ReturnType<typeof setTimeout> | undefined;
function help() {
  const touch = matchMedia("(pointer: coarse)").matches;
  $("help").textContent = touch ? "Move with the stick, drag to look around" : `${isRide(way) ? "W A S D to drive" : "W A S D to move"}, Shift to go faster, drag to look, Space to jump, H to hover, T to talk, V for your own eyes, P for a photo`;
  $("help").hidden = false;
  clearTimeout(helpTimer);
  helpTimer = setTimeout(() => ($("help").hidden = true), 9000);
}

const KEYS: Record<string, string> = { KeyW: "up", ArrowUp: "up", KeyS: "down", ArrowDown: "down", KeyA: "left", ArrowLeft: "left", KeyD: "right", ArrowRight: "right", ShiftLeft: "fast", ShiftRight: "fast" };
function controls() {
  const typing = (e: Event) => e.target instanceof HTMLInputElement, words = $<HTMLInputElement>("words");
  addEventListener("keydown", (e) => {
    if (!walking || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === "Escape") { if (sight === "orbit") see("behind"); else if (!$("search").hidden) $("search").hidden = true; else if (!$("tray").hidden) closeTray(); else if (!$("online").hidden) $("online").hidden = true; else big(false); steer.focus({ preventScroll: true }); return; }
    if (typing(e) || !$("search").hidden) return;
    if (e.code === "Space" && e.target instanceof HTMLButtonElement) return;
    const once = { Space: () => walker?.jump(), KeyH: () => walker?.hover(), KeyF: () => $("ways").click(), KeyV: () => toggle("first"), KeyP: () => toggle("orbit"), KeyT: () => void speak(), KeyM: () => big(!$("map").classList.contains("big")), Slash: () => $("find").click(), Enter: () => words.focus() }[e.code];
    if (once && !(e.code === "Enter" && e.target instanceof HTMLButtonElement)) { e.preventDefault(); if (!e.repeat) once(); }
    const key = KEYS[e.code];
    // While the camera circles them, they hold still.
    if (key && sight !== "orbit") { e.preventDefault(); walker?.held.add(key); if (key === "fast" && !e.repeat) walker?.dive(true); }
  });
  addEventListener("keyup", (e) => { const key = KEYS[e.code]; if (key) walker?.held.delete(key); if (key === "fast") walker?.dive(false); });
  const still = () => { walker?.held.clear(); walker?.dive(false); };
  addEventListener("blur", still); words.addEventListener("focus", still);
  /** The fingers on the picture. One looks around, and two zoom a photo. */
  const fingers = new Map<number, [x: number, y: number]>(), gap = () => { const [a, b] = [...fingers.values()]; return Math.max(1, Math.hypot(a[0] - b[0], a[1] - b[1])); };
  steer.addEventListener("pointerdown", (e) => { if (fingers.size > (sight === "orbit" ? 1 : 0)) return; closeTray(); (document.activeElement as HTMLElement | null)?.blur(); fingers.set(e.pointerId, [e.clientX, e.clientY]); steer.setPointerCapture(e.pointerId); });
  steer.addEventListener("pointermove", (e) => {
    const was = fingers.get(e.pointerId);
    if (!was) return;
    const before = fingers.size === 2 ? gap() : 0;
    fingers.set(e.pointerId, [e.clientX, e.clientY]);
    if (before) walker?.zoom(before / gap()); else walker?.look(e.clientX - was[0], e.clientY - was[1]);
  });
  for (const end of ["pointerup", "pointercancel"] as const) steer.addEventListener(end, (e) => fingers.delete(e.pointerId));
  steer.addEventListener("wheel", (e) => { if (sight !== "orbit") return; e.preventDefault(); walker?.zoom(Math.exp(Math.max(-60, Math.min(60, e.deltaY)) * (e.ctrlKey ? 0.012 : 0.0035))); }, { passive: false });
  const stick = $("stick"), knob = stick.firstElementChild as HTMLElement, R = 44;
  const push = (e: PointerEvent) => { const r = stick.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2, k = Math.min(1, R / (Math.hypot(x, y) || 1)); knob.style.transform = `translate(${x * k}px, ${y * k}px)`; walker?.push((x * k) / R, (-y * k) / R); };
  stick.addEventListener("pointerdown", (e) => { stick.setPointerCapture(e.pointerId); push(e); });
  stick.addEventListener("pointermove", (e) => { if (stick.hasPointerCapture(e.pointerId)) push(e); });
  for (const end of ["pointerup", "pointercancel"] as const) stick.addEventListener(end, () => { knob.style.transform = ""; walker?.push(0, 0); });

  $("jump").addEventListener("click", () => walker?.jump());
  $("hover").addEventListener("click", () => walker?.hover());
  $("down").addEventListener("pointerdown", () => walker?.dive(true));
  for (const end of ["pointerup", "pointercancel", "pointerleave"] as const) $("down").addEventListener(end, () => walker?.dive(false));
  $("ways").addEventListener("click", () => { const t = $("tray"); t.hidden = !t.hidden; $("ways").setAttribute("aria-expanded", String(!t.hidden)); });
  for (const id of ["jump", "hover", "ways", "down"]) $(id).addEventListener("mousedown", (e) => e.preventDefault());
  $("map").querySelector("button")!.addEventListener("click", () => big(!$("map").classList.contains("big")));
  $("find").addEventListener("click", () => { $("search").hidden = false; $<HTMLInputElement>("to").value = ""; $("to").focus(); });
  $("search").addEventListener("pointerdown", (e) => { if (e.target === e.currentTarget) $("search").hidden = true; });
  $("share").addEventListener("click", () => void invite());
  $("sky").addEventListener("click", () => { sky = (sky + 1) % SKIES.length; if (shown) dress(shown.view); toast(SKIES[sky].name); });
  $("voice").addEventListener("click", () => void speak());
  $("eyes").addEventListener("click", () => toggle("first"));
  $("pose").addEventListener("click", () => toggle("orbit"));
  $("back").addEventListener("click", () => see("behind"));
  $("snap").addEventListener("click", () => void snap());
  $("crowd").addEventListener("click", () => { const box = $("online"); box.hidden = !box.hidden; $("crowd").setAttribute("aria-expanded", String(!box.hidden)); if (!box.hidden) { list(); void count(); } });
  words.addEventListener("keydown", (e) => { e.stopPropagation(); if (e.key === "Escape") steer.focus({ preventScroll: true }); });
  words.form!.addEventListener("submit", (e) => { e.preventDefault(); if (words.value.trim()) line.say(words.value.trim()); words.value = ""; if (!matchMedia("(pointer: coarse)").matches) steer.focus({ preventScroll: true }); });
  $("search").querySelector("form")!.addEventListener("submit", (e) => e.preventDefault());
}

/** From the start card into the world. */
async function begin() {
  const go = $<HTMLButtonElement>("go"), field = $<HTMLInputElement>("name");
  go.disabled = true; go.textContent = "Stepping in";
  name = cleanName(field.value);
  saved.set("name", name); saved.set("look", look);
  try {
    const there = target ? regionAt(target.at) : region, begins = target ? await startOf(target, there) : null, aim = begins?.at ?? target?.at;
    if (there.id !== region.id) { go.textContent = `Building ${target!.name}`; await open(there, begins?.own ? undefined : aim); }
    // Seen from its own opening view, a map puts people at its own starting spot by itself.
    const at = begins?.own && home ? undefined : aim;
    const w = await shown!.view.explore(FOLDER, look, at, begins?.facing);
    if (!w) throw new Error("Nobody could enter.");
    walker = w; walking = true;
    if (target) face(target);
    $("start").hidden = true; hud.hidden = steer.hidden = false;
    dress(shown!.view);
    crowd.show(shown!.view); watch(w); tray(); help();
    const spot = spotNow()!;
    wander([spot[0], spot[1]]);
    line.enter(name, look, spot);
    void where(); link();
    // The small map can wait until the street stands.
    setTimeout(() => void small(), 900);
    setTimeout(() => settle(shown!.view, region.id), 400);
    setInterval(garden, 700);
    setInterval(voices, 150);
    steer.focus({ preventScroll: true });
    setInterval(() => { const s = spotNow(); if (s) line.move(s); }, 130);
    setInterval(() => { void where(); link(); const s = spotNow(); if (s && !moving && metersBetween(middle, [s[0], s[1]]) > 55_000 && roam && !roam.status().pending) wander([s[0], s[1]]); }, 5000);
    setInterval(() => void count(), 12_000);
    void count();
  } catch (e) { console.error(e); go.disabled = false; go.textContent = "Try again"; toast("This place didn't open. Try again, or pick another one."); }
}

async function main() {
  $<HTMLInputElement>("name").value = saved.get("name") ?? "";
  $("looks").append(...LOOKS.map((l, i) => { const b = button("", () => { look = l; for (const o of $("looks").children) o.setAttribute("aria-pressed", String(o === b)); }, { ariaLabel: `Character ${i + 1}`, ariaPressed: String(l === look) }), img = new Image(); img.src = `${FOLDER}/looks/${l}.webp`; img.alt = ""; b.append(img); return b; }));
  const ideas = () => IDEAS.map((h) => button(h.name, () => void travel(h)));
  $("ideas").append(...ideas()); $("more").append(...ideas());
  searching($("where"), $("found"), () => region?.center ?? null, (h) => void travel(h));
  searching($("to"), $("hits"), () => shown?.view.pass()?.at ?? null, (h) => void travel(h), async (words) => { const at = shown?.view.pass()?.at; return at ? shopsBy(words, `${BASE}/${regionAt(at).id}`, at) : { hits: [], sure: true }; });
  controls();
  $("start").addEventListener("submit", (e) => { e.preventDefault(); void begin(); });
  void count();

  [cities, known] = await Promise.all([fetch(`${BASE}/regions.json`).then((r) => r.json()), fetch(`${BASE}/looks.json`).then((r) => r.json())]);
  serve(BASE, cities, known);
  // The address says where to start: /gb/london, or /@51.5,-0.12 for a spot, with /@51.5,-0.12,90 to look east from it.
  const spot = readSpot(location.pathname), id = location.pathname.replace(/^\/|\/$/g, "");
  const own = cities.find((c) => c.id === id), named = document.querySelector<HTMLMetaElement>('meta[name="walk-at"]')?.content.split(",").map(Number) as [number, number] | undefined;
  if (spot) target = { name: "that spot", where: "", ...spot };
  else if (named) {
    const town = document.querySelector<HTMLMetaElement>('meta[name="walk-name"]')!.content;
    $<HTMLInputElement>("where").value = town;
    // A city's own page opens at the city's own view.
    if (!own) target = { name: town, where: "", at: named, town: true };
  }
  const first = target ? regionAt(target.at) : (own ?? cities.find((c) => c.id === "gb/london") ?? regionOf(cellAt([51.5, -0.12])));
  const go = $<HTMLButtonElement>("go");
  try {
    const begins = target ? await startOf(target, first) : null;
    await open(first, begins?.own ? undefined : begins?.at ?? target?.at);
  } catch (e) { console.error(e); target = null; await open(cities.find((c) => c.id === "gb/london")!); toast("That place didn't open, so here is London."); }
  go.disabled = false; go.textContent = "Start walking";
}
// A page that was open while the site got a new version asks for files that are gone. Before anyone walks, it opens again with the new ones.
addEventListener("vite:preloadError", () => {
  if (walking || Date.now() - Number(saved.get("fresh") ?? 0) < 60_000) return;
  saved.set("fresh", String(Date.now()));
  // Without a memory it could go on forever.
  if (saved.get("fresh")) location.reload();
});
main().catch((e) => { console.error(e); $("go").textContent = "This didn't load"; toast(/3D/.test(String(e)) ? "This browser can't show 3D. Try turning on hardware acceleration." : "Something didn't load. Refresh to try again.", true); });
if (import.meta.env.DEV) Object.assign(window, { walk: { status: () => roam?.status(), at: () => shown?.view.pass()?.at, walker: () => walker, crowd, talk, view: () => shown?.view } });
