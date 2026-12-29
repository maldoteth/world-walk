// The rooms people meet in. Each one is a Durable Object that passes on where everyone nearby is and what they say. Nothing is stored.
import { apart, CALL, cleanLook, cleanName, cleanSpot, cleanText, type FromRoom, NEAR, type Online, type Person, roomOf, type Spot, type ToRoom } from "./protocol.ts";

type Env = { ROOMS: DurableObjectNamespace; LOBBY: DurableObjectNamespace; /** Sites that may join, separated by commas. */ SITES: string; /** Starts a new build of the site. */ REBUILD?: string };
const MOST = 250, TICK = 120, REPORT = 5000, QUIET = 90_000;

const allowed = (request: Request, env: Env) => {
  const from = request.headers.get("origin");
  if (!from) return null;
  let host: string;
  try { host = new URL(from).hostname; } catch { return null; }
  return env.SITES.split(",").some((s) => host === s || (s.startsWith("*.") && host.endsWith(s.slice(1)))) ? from : null;
};

export default {
  async fetch(request: Request, env: Env) {
    const { pathname, searchParams } = new URL(request.url), from = allowed(request, env);
    if (!from) return new Response("Not from here.", { status: 403 });
    const cors = { "access-control-allow-origin": from, vary: "origin" };
    if (pathname === "/online") {
      const r = await env.LOBBY.get(env.LOBBY.idFromName("lobby")).fetch("https://lobby/online");
      return new Response(r.body, { headers: { ...cors, "content-type": "application/json", "cache-control": "public, max-age=3" } });
    }
    if (pathname === "/find") {
      const words = (searchParams.get("q") ?? "").trim().slice(0, 100).toLowerCase(), cf = request.cf as { latitude?: string; longitude?: string } | undefined, near = [searchParams.get("lat") ?? cf?.latitude, searchParams.get("lon") ?? cf?.longitude].map((n) => Math.round(Number(n) || 0));
      if (words.length < 2) return Response.json([], { headers: cors });
      const key = new Request(`https://find/4/${encodeURIComponent(words)}/${near.join("/")}`), kept = await caches.default.match(key);
      const { hits, days } = kept ? { hits: await kept.json(), days: 0 } : await look(words, near);
      if (!hits) return new Response("Search isn't answering.", { status: 502, headers: cors });
      if (!kept) await caches.default.put(key, Response.json(hits, { headers: { "cache-control": `public, max-age=${days * 86400}` } }));
      return Response.json(hits, { headers: cors });
    }
    // One piece of the free satellite picture of the world. Its store doesn't let web pages read it directly.
    const piece = /^\/ground\/([NS]\d\d)([EW]\d{3})\/(\d{1,10})-(\d{1,10})$/.exec(pathname);
    if (piece) {
      const [, lat, lon, from, to] = piece;
      if (!(Number(to) - Number(from) < 9e6)) return new Response("Too much at once.", { status: 400, headers: cors });
      const r = await fetch(`https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/${lat}/ESA_WorldCover_10m_2021_v200_${lat}${lon}_S2RGBNIR.tif`, { headers: { range: `bytes=${from}-${to}` }, cache: "no-store" });
      // The open sea has no picture. It is a whole answer of its own here, so browsers may keep it.
      const found = r.status === 206, none = r.status === 404 || r.status === 403;
      return new Response(found ? r.body : null, { status: found ? 200 : none ? 404 : 502, headers: { ...cors, "content-type": "application/octet-stream", ...((found || none) && { "cache-control": "public, max-age=31536000, immutable" }) } });
    }
    if (pathname === "/join") {
      const lat = Number(searchParams.get("lat")), lon = Number(searchParams.get("lon"));
      if (request.headers.get("upgrade") !== "websocket" || !(Math.abs(lat) <= 85.1) || !(Math.abs(lon) <= 180)) return new Response("Say where.", { status: 400 });
      const room = roomOf([lat, lon]);
      return env.ROOMS.get(env.ROOMS.idFromName(room)).fetch(new Request(`https://room/${room}`, request));
    }
    return new Response("Nothing here.", { status: 404, headers: cors });
  },
  /** New cities arrive on OpenCities every day, so twice a day the site is built again if anything has changed. */
  async scheduled(_: unknown, env: Env) { if (env.REBUILD) await env.LOBBY.get(env.LOBBY.idFromName("lobby")).fetch("https://lobby/look", { method: "POST" }); },
};

type Hit = { name: string; where: string; at: [lat: number, lon: number]; town?: boolean };
const list = (...parts: (string | undefined)[]) => [...new Set(parts.filter(Boolean))].slice(0, 3).join(", ");
/** Finds a place by its name: every street and landmark on the map, or towns and known landmarks when that service is down. */
async function look(words: string, [lat, lon]: number[]): Promise<{ hits: Hit[] | null; days: number }> {
  const ask = (url: string, q: Record<string, string>) => fetch(`${url}?${new URLSearchParams(q)}`, { headers: { "user-agent": "world-walk" }, signal: AbortSignal.timeout(5000) })
    .then((r) => { if (!r.ok) throw new Error(`${r.status}`); return r.json() as Promise<any>; })
    .catch((e) => { console.warn(new URL(url).hostname, String(e)); return null; });
  const photon = await ask("https://photon.komoot.io/api/", { q: words, limit: "8", lang: "en", ...((lat || lon) && { lat: String(lat), lon: String(lon), location_bias_scale: "0.1" }) });
  const seen = new Set<string>(), once = (list: Hit[]) => list.filter((h) => h.name && Math.abs(h.at[0]) <= 84 && !seen.has(h.name + h.where) && seen.add(h.name + h.where));
  if (photon) {
    const hits: Hit[] = once((photon.features as any[]).map(({ geometry: { coordinates: [x, y] }, properties: p }) => {
      const name: string = p.name ?? [p.housenumber, p.street].filter(Boolean).join(" ");
      return { name, where: list(...[p.name ? p.street : undefined, p.district, p.city, p.county, p.state, p.country].filter((v) => v !== name)), at: [y, x], ...(/^(place|boundary)$/.test(p.osm_key) && /^(city|district|locality)$/.test(p.type) && { town: true }) };
    }));
    // The town itself comes before its station and bus stops.
    const town = hits.find((h) => h.town && h.name.toLowerCase().includes(words) && apart(h.at, hits[0].at) < 20_000);
    return { days: 7, hits: town ? [town, ...hits.filter((h) => h !== town)] : hits };
  }
  const [towns, known] = await Promise.all([
    ask("https://geocoding-api.open-meteo.com/v1/search", { name: words, count: "20", language: "en" }),
    ask("https://en.wikipedia.org/w/api.php", { action: "query", format: "json", generator: "search", gsrsearch: words, gsrlimit: "10", prop: "coordinates|description", colimit: "10" }),
  ]);
  if (!towns && !known) return { hits: null, days: 0 };
  // Big places first, and nearer ones ahead of those far away.
  const weight = (p: any) => Math.log10((p.population ?? 0) + 10) - ((lat || lon) ? Math.min(3, apart([lat, lon], [p.latitude, p.longitude]) / 1e6) : 0);
  const big: Hit[] = ((towns?.results ?? []) as any[]).filter((p) => /^PPL/.test(p.feature_code) && p.name.toLowerCase().startsWith(words)).sort((a, b) => weight(b) - weight(a)).map((p) => ({ name: p.name, where: list(p.admin2, p.admin1, p.country), at: [p.latitude, p.longitude], town: true }));
  const sights: Hit[] = (Object.values(known?.query?.pages ?? {}) as any[]).filter((p) => p.coordinates).sort((a, b) => a.index - b.index).map((p) => ({ name: p.title, where: p.description ?? "", at: [p.coordinates[0].lat, p.coordinates[0].lon], ...(/^(\w+ )?(city|town|village|suburb)\b/i.test(p.description ?? "") && { town: true }) }));
  return { days: 0.1, hits: once([...big.slice(0, 4), ...sights]).slice(0, 8) };
}

type Seat = Person & { /** Messages left before they have to wait, and when they last spoke. */ words: number; spoke: number; at: number; /** Moves in this second. */ moves: number; second: number; /** Voice messages left before they have to wait. */ calls: number; called: number };
export class Room {
  private readonly people = new Map<WebSocket, Seat>();
  private readonly moved = new Set<Seat>();
  private ticking = false;
  private told = 0;
  private name = "";
  constructor(private readonly state: DurableObjectState, private readonly env: Env) {
    // After a rest, whoever is still here is picked up from their connection.
    for (const ws of state.getWebSockets()) { const seat = ws.deserializeAttachment() as (Seat & { room: string }) | null; if (seat) { this.people.set(ws, seat); this.name = seat.room; } }
  }

  async fetch(request: Request) {
    this.name = new URL(request.url).pathname.slice(1);
    const { 0: theirs, 1: ours } = new WebSocketPair();
    this.state.acceptWebSocket(ours);
    if (this.state.getWebSockets().length > MOST) { ours.send(JSON.stringify({ t: "full" } satisfies FromRoom)); ours.close(1013, "full"); }
    return new Response(null, { status: 101, webSocket: theirs });
  }

  private send(ws: WebSocket, m: FromRoom) { try { ws.send(JSON.stringify(m)); } catch { /* They are leaving. */ } }
  private others(me: Seat, m: FromRoom) { for (const [ws, p] of this.people) if (p !== me && apart(p.spot, me.spot) < NEAR) this.send(ws, m); }
  private out({ id, name, look, spot, voice }: Seat): Person { return { id, name, look, spot, ...(voice && { voice }) }; }

  webSocketMessage(ws: WebSocket, raw: string | ArrayBuffer) {
    if (typeof raw !== "string" || raw.length > 12_000) return;
    let m: ToRoom;
    try { m = JSON.parse(raw); } catch { return; }
    // Only the two ends of a voice line have that much to say.
    if (raw.length > 1000 && m?.t !== "line") return;
    let me = this.people.get(ws);
    const now = Date.now();
    if (m?.t === "hi" && !me) {
      const spot = cleanSpot(m.spot);
      if (!spot) return ws.close(1008, "spot");
      me = { id: crypto.randomUUID().slice(0, 8), name: cleanName(m.name), look: cleanLook(m.look), spot, words: 5, spoke: now, at: now, moves: 0, second: now, calls: 200, called: now };
      this.people.set(ws, me);
      ws.serializeAttachment({ ...me, room: this.name });
      this.send(ws, { t: "you", id: me.id, people: [...this.people.values()].filter((p) => p !== me && apart(p.spot, me!.spot) < NEAR).map(this.out) });
      this.others(me, { t: "in", person: this.out(me) });
      void this.report(true);
      return;
    }
    if (!me) return;
    if (m.t === "at") {
      if (now - me.second > 1000) { me.second = now; me.moves = 0; }
      const spot = ++me.moves > 20 ? null : cleanSpot(m.spot);
      if (!spot) return;
      const was = me.spot, far = apart(was, spot);
      me.spot = spot;
      // Whoever comes into view, or leaves it, is introduced or taken away.
      for (const [other, p] of this.people) {
        if (p === me) continue;
        const before = apart(was, p.spot) < NEAR, after = apart(spot, p.spot) < NEAR;
        if (before === after) continue;
        this.send(other, after ? { t: "in", person: this.out(me) } : { t: "out", id: me.id });
        this.send(ws, after ? { t: "in", person: this.out(p) } : { t: "out", id: p.id });
      }
      this.moved.add(me);
      if (far > 300 || now - me.at > 20_000) { me.at = now; ws.serializeAttachment({ ...me, room: this.name }); }
      if (!this.ticking) { this.ticking = true; setTimeout(() => this.tick(), TICK); }
      void this.report(false);
    } else if (m.t === "say") {
      me.words = Math.min(5, me.words + (now - me.spoke) / 1500);
      me.spoke = now;
      const text = cleanText(m.text);
      if (!text || me.words < 1) return;
      me.words--;
      const said: FromRoom = { t: "say", id: me.id, name: me.name, text };
      this.others(me, said);
      this.send(ws, said);
    } else if (m.t === "who") {
      me.name = cleanName(m.name); me.look = cleanLook(m.look);
      ws.serializeAttachment({ ...me, room: this.name });
      this.others(me, { t: "in", person: this.out(me) });
    } else if (m.t === "voice") {
      const on = m.on === true;
      if (on === Boolean(me.voice)) return;
      me.voice = on;
      ws.serializeAttachment({ ...me, room: this.name });
      this.others(me, { t: "voice", id: me.id, on });
    } else if (m.t === "line") {
      me.calls = Math.min(200, (me.calls ?? 200) + ((now - (me.called ?? now)) / 1000) * 20);
      me.called = now;
      if (!me.voice || typeof m.note !== "string" || me.calls < 1) return;
      me.calls--;
      // Only between two people who both turned their microphone on, and stand near each other.
      for (const [other, p] of this.people) if (p.id === m.to && p !== me && p.voice && apart(p.spot, me.spot) < CALL) return this.send(other, { t: "line", id: me.id, note: m.note });
    }
  }
  private tick() {
    this.ticking = false;
    const moved = [...this.moved];
    this.moved.clear();
    for (const [ws, me] of this.people) {
      const list = moved.filter((p) => p !== me && apart(p.spot, me.spot) < NEAR).map((p): [string, Spot] => [p.id, p.spot]);
      if (list.length) this.send(ws, { t: "at", list });
    }
  }
  private leave(ws: WebSocket) {
    const me = this.people.get(ws);
    if (!me) return;
    this.people.delete(ws); this.moved.delete(me);
    this.others(me, { t: "out", id: me.id });
    return this.report(true);
  }
  webSocketClose(ws: WebSocket) { try { ws.close(); } catch { /* It is already closed. */ } return this.leave(ws); }
  webSocketError(ws: WebSocket) { return this.leave(ws); }

  /** Tells the lobby who is here, to about ten meters. */
  private async report(now: boolean) {
    const time = Date.now();
    if (!now && time - this.told < REPORT) return;
    this.told = time;
    const people: Online[] = [...this.people.values()].map((p) => ({ id: p.id, name: p.name, look: p.look, room: this.name, at: [Math.round(p.spot[0] * 1e4) / 1e4, Math.round(p.spot[1] * 1e4) / 1e4] }));
    await this.env.LOBBY.get(this.env.LOBBY.idFromName("lobby")).fetch("https://lobby/room", { method: "POST", body: JSON.stringify({ room: this.name, people }) }).catch(() => {});
  }
}

/** Knows who is online in the whole world, so friends can find each other. */
export class Lobby {
  private readonly rooms = new Map<string, { people: Online[]; at: number }>();
  constructor(private readonly state: DurableObjectState, private readonly env: Env) {}
  async fetch(request: Request) {
    const { pathname } = new URL(request.url), now = Date.now();
    if (pathname === "/room") {
      const { room, people } = await request.json() as { room: string; people: Online[] };
      if (people.length) this.rooms.set(room, { people, at: now }); else this.rooms.delete(room);
      return new Response("ok");
    }
    if (pathname === "/look") {
      const r = await fetch("https://api.github.com/repos/william-wei-zhu/opencities/commits/main", { headers: { accept: "application/vnd.github.sha", "user-agent": "world-walk" } }), newest = r.ok ? await r.text() : "";
      if (newest && newest !== await this.state.storage.get("built") && this.env.REBUILD && (await fetch(this.env.REBUILD, { method: "POST" })).ok) await this.state.storage.put("built", newest);
      return new Response(newest);
    }
    for (const [k, r] of this.rooms) if (now - r.at > QUIET) this.rooms.delete(k);
    const all = [...this.rooms.values()].flatMap((r) => r.people);
    return Response.json({ total: all.length, people: all.slice(0, 200) });
  }
}
