// The rooms people meet in. Each one is a Durable Object that passes on where everyone nearby is and what they say. Nothing is stored.
import { apart, cleanLook, cleanName, cleanSpot, cleanText, type FromRoom, NEAR, type Online, type Person, roomOf, type Spot, type ToRoom } from "./protocol.ts";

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
      const words = (searchParams.get("q") ?? "").trim().slice(0, 100).toLowerCase(), near = [searchParams.get("lat"), searchParams.get("lon")].map((n) => Math.round(Number(n) || 0));
      if (words.length < 2) return Response.json([], { headers: cors });
      const key = new Request(`https://find/${encodeURIComponent(words)}/${near.join("/")}`), kept = await caches.default.match(key);
      const hits = kept ? await kept.json() : await look(words, near);
      if (!hits) return new Response("Search isn't answering.", { status: 502, headers: cors });
      if (!kept) await caches.default.put(key, Response.json(hits, { headers: { "cache-control": "public, max-age=604800" } }));
      return Response.json(hits, { headers: cors });
    }
    if (pathname === "/join") {
      const lat = Number(searchParams.get("lat")), lon = Number(searchParams.get("lon"));
      if (request.headers.get("upgrade") !== "websocket" || !(Math.abs(lat) <= 85.1) || !(Math.abs(lon) <= 180)) return new Response("Say where.", { status: 400 });
      const room = roomOf([lat, lon]);
      return env.ROOMS.get(env.ROOMS.idFromName(room)).fetch(new Request(`https://room/${room}`, request));
    }
    return new Response("Nothing here.", { status: 404, headers: cors });
  },
  /** New cities arrive on OpenCities every day, so the site is built again when their list has changed. */
  async scheduled(_: unknown, env: Env) { if (env.REBUILD) await env.LOBBY.get(env.LOBBY.idFromName("lobby")).fetch("https://lobby/look", { method: "POST" }); },
};

type Hit = { name: string; where: string; at: [lat: number, lon: number] };
const list = (...parts: (string | undefined)[]) => [...new Set(parts.filter(Boolean))].slice(0, 3).join(", ");
/** Finds a place by its name: streets and landmarks first, and towns alone when that service is down. */
async function look(words: string, [lat, lon]: number[]): Promise<Hit[] | null> {
  const ask = (url: string) => fetch(url, { headers: { "user-agent": "world-walk" }, signal: AbortSignal.timeout(6000) }).then((r) => (r.ok ? (r.json() as Promise<any>) : null)).catch(() => null);
  const photon = await ask(`https://photon.komoot.io/api/?${new URLSearchParams({ q: words, limit: "8", lang: "en", ...((lat || lon) && { lat: String(lat), lon: String(lon), location_bias_scale: "0.1" }) } as Record<string, string>)}`);
  if (photon) {
    const seen = new Set<string>();
    return (photon.features as any[]).flatMap(({ geometry: { coordinates: [x, y] }, properties: p }): Hit[] => {
      const name: string = p.name ?? [p.housenumber, p.street].filter(Boolean).join(" "), where = list(...[p.name ? p.street : undefined, p.district, p.city, p.county, p.state, p.country].filter((v) => v !== name));
      if (!name || Math.abs(y) > 84 || seen.has(name + where)) return [];
      seen.add(name + where);
      return [{ name, where, at: [y, x] }];
    });
  }
  const towns = await ask(`https://geocoding-api.open-meteo.com/v1/search?${new URLSearchParams({ name: words, count: "8", language: "en" })}`);
  return towns && ((towns.results ?? []) as any[]).map((p) => ({ name: p.name, where: list(p.admin2, p.admin1, p.country), at: [p.latitude, p.longitude] as [number, number] }));
}

type Seat = Person & { /** Messages left before they have to wait, and when they last spoke. */ words: number; spoke: number; at: number; /** Moves in this second. */ moves: number; second: number };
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
  private out({ id, name, look, spot }: Seat): Person { return { id, name, look, spot }; }

  webSocketMessage(ws: WebSocket, raw: string | ArrayBuffer) {
    if (typeof raw !== "string" || raw.length > 1000) return;
    let m: ToRoom;
    try { m = JSON.parse(raw); } catch { return; }
    let me = this.people.get(ws);
    const now = Date.now();
    if (m?.t === "hi" && !me) {
      const spot = cleanSpot(m.spot);
      if (!spot) return ws.close(1008, "spot");
      me = { id: crypto.randomUUID().slice(0, 8), name: cleanName(m.name), look: cleanLook(m.look), spot, words: 5, spoke: now, at: now, moves: 0, second: now };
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
