// Draws everyone else: their body, what they ride, their name and what they say.
import * as THREE from "three";
import { type CityView, isGear, isRide, PAINTS, WAYS } from "opencities/engine";
import { addTraveler } from "opencities/engine/beside.ts";
import { loadAvatar } from "opencities/engine/explore/avatar.ts";
import { loadRide, type Ride } from "opencities/engine/explore/rides/index.ts";
import { AIR, apart, HOVER, type Person, type Spot } from "../rooms/protocol.ts";
import { CAR, FOLDER, type PaintName, type Stage, stageOf, type Way } from "./stage.ts";

/** People are shown a moment late, so there is always a next spot to move toward. */
const LATE = 260, MOST = 24, SEEN = 900, NAMED = 260;
const COATS = Object.keys(PAINTS) as PaintName[];
type Avatar = Awaited<ReturnType<typeof loadAvatar>>;
type Body = { stage: Stage; avatar: Avatar; ride: Ride | null; rideKey: string; way: Way; was: boolean };
type One = Person & { past: { at: number; spot: Spot }[]; body: Body | null; loading: boolean; tag: HTMLElement; said: ReturnType<typeof setTimeout> | undefined };

export const coatNumber = (c: PaintName) => Math.max(0, COATS.indexOf(c));
export const wayNumber = (w: Way) => Math.max(0, WAYS.indexOf(w));

export function people(layer: HTMLElement, onTag: (p: Person) => void) {
  const all = new Map<string, One>();
  let view: CityView | null = null, stage: Stage | null = null, frame = 0, before = performance.now();
  const undress = (p: One) => { const b = p.body; p.body = null; b?.ride?.dispose(); b?.avatar.dispose(); };
  const remove = (id: string) => { const p = all.get(id); if (!p) return; undress(p); p.tag.remove(); all.delete(id); };
  /** A small microphone by the name of whoever has theirs on. */
  const mark = (p: One) => p.tag.classList.toggle("voice", Boolean(p.voice));
  const add = (p: Person) => {
    const had = all.get(p.id);
    if (had) { if (had.look !== p.look) undress(had); Object.assign(had, { voice: false }, p); mark(had); had.tag.querySelector("span")!.textContent = p.name; had.past.push({ at: performance.now(), spot: p.spot }); return; }
    const tag = document.createElement("button"), name = document.createElement("span");
    tag.className = "tag"; tag.hidden = true;
    name.textContent = p.name;
    tag.append(name);
    tag.addEventListener("click", () => { const now = all.get(p.id); if (now) onTag(now); });
    layer.append(tag);
    all.set(p.id, { ...p, past: [{ at: performance.now(), spot: p.spot }], body: null, loading: false, tag, said: undefined });
    mark(all.get(p.id)!);
  };

  const dress = async (p: One, at: Stage) => {
    p.loading = true;
    try {
      const look = p.look, avatar = await loadAvatar(FOLDER, look, at.renderer, at.light);
      if (stage !== at || !all.has(p.id) || p.look !== look || p.body) return avatar.dispose();
      addTraveler(at.scene, avatar.group, avatar.jets);
      p.body = { stage: at, avatar, ride: null, rideKey: "", way: "walk", was: false };
    } catch { /* The next look tries again. */ } finally { setTimeout(() => { p.loading = false; }, p.body ? 0 : 3000); }
  };
  const saddle = async (p: One, body: Body, way: Way, coat: PaintName) => {
    const key = isRide(way) ? `${way} ${coat}` : way;
    if (body.rideKey === key) return;
    body.rideKey = key; body.way = way;
    const old = body.ride;
    body.ride = null; body.avatar.sit(null); body.avatar.group.visible = true; old?.dispose();
    if (!isRide(way)) return body.avatar.wear(isGear(way) ? way : "jetpack");
    const ride = await loadRide(way, coat, CAR, body.stage.renderer, body.stage.light).catch(() => null);
    if (!ride) return;
    if (p.body !== body || body.rideKey !== key) return ride.dispose();
    body.ride = ride;
    addTraveler(body.stage.scene, ride.group, ride.jets);
    body.avatar.group.visible = Boolean(ride.seat);
    body.avatar.sit(ride.sit ?? null);
  };
  /** Where someone is at a moment, between the two spots around it. */
  const between = (p: One, time: number): Spot => {
    while (p.past.length > 2 && p.past[1].at <= time) p.past.shift();
    const [a, b] = p.past;
    if (!b) return a.spot;
    // Someone who traveled appears there at once.
    if (apart(a.spot, b.spot) > 400) return b.spot;
    const t = Math.max(0, Math.min(1, (time - a.at) / Math.max(1, b.at - a.at))), mix = (i: number) => a.spot[i] + (b.spot[i] - a.spot[i]) * t, off = b.spot[3] - a.spot[3];
    return [mix(0), mix(1), mix(2), a.spot[3] + Math.atan2(Math.sin(off), Math.cos(off)) * t, mix(4), b.spot[5], b.spot[6], b.spot[7], mix(8)];
  };

  const eye = new THREE.Vector3(), up = new THREE.Vector3(), right = new THREE.Vector3();
  const step = () => {
    frame = requestAnimationFrame(step);
    const now = performance.now(), dt = Math.min(0.1, (now - before) / 1000), me = view?.pass();
    before = now;
    if (!view || !stage || !me) { for (const p of all.values()) p.tag.hidden = true; return; }
    const { center } = view.place, wide = 111_320 * Math.cos((center[0] * Math.PI) / 180), box = layer.getBoundingClientRect();
    const near = [...all.values()].map((p) => { const spot = between(p, now - LATE); return { p, spot, far: apart(spot, me.at) }; }).sort((a, b) => a.far - b.far);
    near.forEach(({ p, spot, far }, i) => {
      const [lat, lon, high, turn, speed, bits, wayN, coatN, rising] = spot, x = (lon - center[1]) * wide, z = (center[0] - lat) * 111_320, y = high - stage!.low, shown = i < MOST && far < SEEN;
      if (!shown) { if (p.body && far > SEEN * 1.2) undress(p); else if (p.body) p.body.avatar.group.visible = false; p.tag.hidden = true; return; }
      if (p.body && p.body.stage !== stage) undress(p);
      if (!p.body) { if (!p.loading) void dress(p, stage!); }
      const body = p.body, way = WAYS[wayN] ?? "walk", air = Boolean(bits & AIR), hovering = Boolean(bits & HOVER), pace = Math.abs(speed);
      if (body) {
        void saddle(p, body, way, COATS[coatN] ?? "red");
        const { avatar, ride } = body, floor = Math.min(y, stage!.ground(x, z)), carry = isGear(way);
        if (ride) {
          ride.pose(dt, { x, y, z, heading: turn, speed, wheel: 0, slope: 0, high: Math.max(0, y - floor), air, hovering, boost: false, rising });
          if (ride.seat) { ride.seat.getWorldPosition(avatar.group.position); ride.seat.getWorldQuaternion(avatar.group.quaternion); }
        } else {
          avatar.group.visible = true;
          avatar.group.position.set(x, y, z);
          avatar.group.rotation.set(0, turn, 0);
          avatar.hover(hovering, carry || hovering, 0, Math.min(1, pace / 85), hovering ? (rising > 3 ? 1.2 : 0.8) : 0);
          if (air) avatar.fly(Math.max(0, Math.min(1, rising / 9)), Math.max(0, y - floor));
          else { if (body.was) avatar.land(); if (pace > 0.6) avatar.play("run", pace > 30 ? 1.8 : 1.1, pace > 30 ? 0.16 : -0.1); else avatar.play("idle"); }
          body.was = air;
        }
        avatar.step(dt);
      }
      up.set(x, y + 2.25, z);
      const away = up.distanceTo(eye.copy(stage!.camera.position));
      up.project(stage!.camera);
      const hidden = up.z > 1 || away > NAMED || Math.abs(up.x) > 1.05 || Math.abs(up.y) > 1.1;
      p.tag.hidden = hidden;
      if (!hidden) p.tag.style.transform = `translate(${((up.x + 1) / 2) * box.width}px, ${((1 - up.y) / 2) * box.height}px) translate(-50%, -100%) scale(${Math.max(0.7, Math.min(1, 26 / away)).toFixed(3)})`;
    });
  };
  frame = requestAnimationFrame(step);

  return {
    /** Everyone moves over to the map that is on the screen now. */
    show(next: CityView) { for (const p of all.values()) undress(p); view = next; stage = stageOf(next); },
    all(list: Person[]) { const here = new Set(list.map((p) => p.id)); for (const id of [...all.keys()]) if (!here.has(id)) remove(id); list.forEach(add); },
    add, remove,
    move(id: string, spot: Spot) { const p = all.get(id); if (!p) return; p.spot = spot; const at = performance.now(), last = p.past.at(-1)!; if (at - last.at > 600) p.past.push({ at: at - 130, spot: last.spot }); p.past.push({ at, spot }); if (p.past.length > 12) p.past.shift(); },
    say(id: string, text: string) {
      const p = all.get(id);
      if (!p) return;
      const bubble = p.tag.querySelector("em") ?? document.createElement("em");
      p.tag.prepend(bubble);
      bubble.textContent = text;
      clearTimeout(p.said);
      p.said = setTimeout(() => bubble.remove(), 7000);
    },
    list: () => [...all.values()].map(({ id, name, look, spot, voice }) => ({ id, name, look, spot, voice })),
    voice(id: string, on: boolean) { const p = all.get(id); if (p) { p.voice = on; mark(p); } },
    talking(id: string, on: boolean) { all.get(id)?.tag.classList.toggle("talking", on); },
    /** Everyone with a microphone on: how far away they are, height included, and on which side of the picture. */
    voices() {
      const me = view?.pass();
      if (!stage || !me) return [];
      right.setFromMatrixColumn(stage.camera.matrixWorld, 0);
      return [...all.values()].filter((p) => p.voice).map(({ id, name, spot }) => {
        const east = (spot[1] - me.at[1]) * 111_320 * Math.cos((me.at[0] * Math.PI) / 180), south = (me.at[0] - spot[0]) * 111_320, flat = Math.hypot(east, south);
        return { id, name, far: Math.hypot(flat, spot[2] - me.y), side: flat < 0.1 ? 0 : (east * right.x + south * right.z) / flat };
      });
    },
    dispose() { cancelAnimationFrame(frame); for (const id of [...all.keys()]) remove(id); },
  };
}
