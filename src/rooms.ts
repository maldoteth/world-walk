// The connection to everyone else. It comes back by itself, and changes rooms when someone travels far.
import { type FromRoom, type Online, type Person, roomOf, type Spot, type ToRoom } from "../rooms/protocol.ts";

const HOST = import.meta.env.VITE_ROOMS as string;
const secure = !/^(localhost|127\.)/.test(HOST);
export const API = `${secure ? "https" : "http"}://${HOST}`;
export const online = () => fetch(`${API}/online`).then((r) => (r.ok ? (r.json() as Promise<{ total: number; people: Online[] }>) : null)).catch(() => null);

export function rooms(on: {
  /** Everyone nearby, after joining or coming back. */
  all: (people: Person[], me: string) => void; came: (p: Person) => void; went: (id: string) => void; moved: (id: string, spot: Spot) => void; said: (id: string, name: string, text: string) => void; state: (s: "on" | "off" | "full") => void; voice: (id: string, on: boolean) => void; line: (id: string, note: string) => void;
}) {
  let ws: WebSocket | null = null, room = "", tries = 0, timer: ReturnType<typeof setTimeout> | undefined, last: Spot | null = null, who = { name: "", look: "a" }, sent = "", over = false, talking = false;
  const send = (m: ToRoom) => { if (ws?.readyState === WebSocket.OPEN) ws.send(JSON.stringify(m)); };
  const join = () => {
    if (!last || over) return;
    clearTimeout(timer);
    const spot = last, mine = new WebSocket(`${secure ? "wss" : "ws"}://${HOST}/join?lat=${spot[0].toFixed(4)}&lon=${spot[1].toFixed(4)}`);
    const old = ws;
    ws = mine; room = roomOf([spot[0], spot[1]]);
    old?.close();
    mine.onopen = () => { if (ws === mine) send({ t: "hi", ...who, spot: last! }); };
    mine.onmessage = ({ data }) => {
      if (ws !== mine) return;
      const m = JSON.parse(data) as FromRoom;
      if (m.t === "you") { tries = 0; on.state("on"); on.all(m.people, m.id); if (talking) send({ t: "voice", on: true }); }
      else if (m.t === "in") on.came(m.person);
      else if (m.t === "at") for (const [id, spot] of m.list) on.moved(id, spot);
      else if (m.t === "say") on.said(m.id, m.name, m.text);
      else if (m.t === "out") on.went(m.id);
      else if (m.t === "voice") on.voice(m.id, m.on);
      else if (m.t === "line") on.line(m.id, m.note);
      else if (m.t === "full") on.state("full");
    };
    mine.onclose = () => { if (ws !== mine || over) return; ws = null; on.state("off"); on.all([], ""); timer = setTimeout(join, Math.min(20_000, 800 * 2 ** tries++)); };
  };
  return {
    /** Says who someone is. The first time, `spot` is where they start. */
    enter(name: string, look: string, spot: Spot) { who = { name, look }; last = spot; join(); },
    rename(name: string, look: string) { who = { name, look }; send({ t: "who", ...who }); },
    move(spot: Spot) {
      last = spot;
      if (ws?.readyState !== WebSocket.OPEN) return;
      if (roomOf([spot[0], spot[1]]) !== room) return join();
      const text = JSON.stringify(spot);
      if (text !== sent) { sent = text; send({ t: "at", spot }); }
    },
    say(text: string) { send({ t: "say", text }); },
    /** Whether this person's microphone is on. */
    voice(on: boolean) { talking = on; send({ t: "voice", on }); },
    line(to: string, note: string) { send({ t: "line", to, note }); },
    leave() { over = true; clearTimeout(timer); ws?.close(); },
  };
}
