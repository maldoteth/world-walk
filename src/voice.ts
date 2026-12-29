// Talking to people nearby. Voices go straight from one person to the other; the room only introduces them.
export const CLEAR = 4, HEAR = 60, MOST = 12;
/** Lines open a little before someone can be heard, and close well after. */
export const LINK = 80, UNLINK = 120;
/** How loud someone is, from 1 beside you to 0 out of hearing. */
export const loud = (far: number) => (1 - Math.min(1, Math.max(0, (far - CLEAR) / (HEAR - CLEAR)))) ** 2;
/** Who to have a line with: whoever is close, and those already on it until they are well away. */
export function callable(people: { id: string; far: number }[], open: ReadonlySet<string>) {
  return people.filter(({ id, far }) => far < (open.has(id) ? UNLINK : LINK)).sort((a, b) => a.far - b.far).slice(0, MOST).map((p) => p.id);
}

type Heard = { gain: GainNode; pan: StereoPannerNode; meter: AnalyserNode; from: MediaStreamAudioSourceNode; element: HTMLAudioElement };
type Line = { pc: RTCPeerConnection; heard: Heard | null; ice: RTCIceCandidateInit[]; ready: boolean; at: number };
type Note = { sdp?: RTCSessionDescriptionInit; ice?: RTCIceCandidateInit };
const PATIENCE = 12_000;
const HELPERS: RTCConfiguration = { iceServers: [{ urls: ["stun:stun.cloudflare.com:3478", "stun:stun.l.google.com:19302"] }] };

export function voice(send: (to: string, note: string) => void) {
  let context: AudioContext | null = null, mic: MediaStream | null = null, on = false, me = "", turn = 0;
  const lines = new Map<string, Line>(), level = new Uint8Array(256);
  const close = (id: string) => {
    const l = lines.get(id);
    if (!l) return;
    lines.delete(id);
    l.pc.onicecandidate = l.pc.ontrack = null;
    l.pc.close();
    if (l.heard) { l.heard.from.disconnect(); l.heard.gain.disconnect(); l.heard.pan.disconnect(); l.heard.element.srcObject = null; }
  };
  const hang = () => { for (const id of [...lines.keys()]) close(id); };
  const listen = (l: Line, track: MediaStreamTrack) => {
    if (!context || l.heard) return;
    const stream = new MediaStream([track]), element = new Audio();
    // Chrome only decodes a voice once an element plays it. The sound itself goes through the gain.
    element.muted = true; element.srcObject = stream; element.play().catch(() => {});
    const from = context.createMediaStreamSource(stream), gain = context.createGain(), pan = context.createStereoPanner(), meter = context.createAnalyser();
    meter.fftSize = 256; gain.gain.value = 0;
    from.connect(meter); from.connect(gain).connect(pan).connect(context.destination);
    l.heard = { gain, pan, meter, from, element };
  };
  const line = (id: string): Line => {
    const pc = new RTCPeerConnection(HELPERS), l: Line = { pc, heard: null, ice: [], ready: false, at: Date.now() };
    lines.set(id, l);
    pc.onicecandidate = ({ candidate }) => { if (candidate) send(id, JSON.stringify({ ice: candidate } satisfies Note)); };
    pc.ontrack = ({ track }) => listen(l, track);
    return l;
  };
  const speak = ({ pc }: Line) => { const track = mic?.getAudioTracks()[0]; if (track) pc.addTrack(track, mic!); };
  const call = async (id: string) => {
    const l = line(id);
    speak(l);
    await l.pc.setLocalDescription();
    if (lines.get(id) === l) send(id, JSON.stringify({ sdp: l.pc.localDescription! } satisfies Note));
  };
  const settle = async (l: Line, sdp: RTCSessionDescriptionInit) => { await l.pc.setRemoteDescription(sdp); l.ready = true; for (const c of l.ice.splice(0)) await l.pc.addIceCandidate(c).catch(() => {}); };

  return {
    get on() { return on; },
    /** Opens the microphone. Throws when the browser or the person says no. */
    async start() {
      const mine = ++turn;
      context ??= new AudioContext();
      void context.resume();
      const got = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
      if (mine !== turn) return got.getTracks().forEach((t) => t.stop());
      mic = got; on = true;
    },
    /** Hangs up on everyone and lets go of the microphone. */
    stop() { turn++; on = false; hang(); mic?.getTracks().forEach((t) => t.stop()); mic = null; },
    /** A new place in a room comes with a new id, so every line starts again. */
    joined(id: string) { me = id; hang(); },
    gone: close,
    /** A message from someone's line. */
    async heard(id: string, raw: string) {
      if (!on || !me) return;
      let note: Note;
      try { note = JSON.parse(raw); } catch { return; }
      try {
        if (note?.sdp?.type === "offer") {
          // The lower id always calls, so two people never call each other at once.
          if (id > me || (!lines.has(id) && lines.size >= MOST + 4)) return;
          close(id);
          const l = line(id);
          await l.pc.setRemoteDescription(note.sdp);
          speak(l);
          await l.pc.setLocalDescription();
          l.ready = true;
          for (const c of l.ice.splice(0)) await l.pc.addIceCandidate(c).catch(() => {});
          if (lines.get(id) === l) send(id, JSON.stringify({ sdp: l.pc.localDescription! } satisfies Note));
          return;
        }
        const l = lines.get(id);
        if (!l) return;
        if (note?.sdp?.type === "answer" && l.pc.signalingState === "have-local-offer") await settle(l, note.sdp);
        else if (note?.ice) { if (l.ready) await l.pc.addIceCandidate(note.ice).catch(() => {}); else if (l.ice.length < 40) l.ice.push(note.ice); }
      } catch { close(id); }
    },
    /** Opens, closes and balances the lines. `side` is -1 for the left and 1 for the right. */
    place(people: { id: string; far: number; side: number }[]) {
      if (!on || !me || !context) return;
      const want = new Set(callable(people, new Set(lines.keys()))), now = Date.now();
      for (const [id, l] of lines) {
        const state = l.pc.connectionState, stuck = state !== "connected" && now - l.at > PATIENCE;
        if (state === "connected") l.at = now;
        // Whoever was called waits for the caller to hang up first, unless they are gone.
        if (state === "failed" || state === "closed" || stuck || (!want.has(id) && (id > me || !people.some((p) => p.id === id && p.far < UNLINK)))) close(id);
      }
      for (const id of want) if (id > me && !lines.has(id)) call(id).catch(() => close(id));
      for (const { id, far, side } of people) {
        const h = lines.get(id)?.heard;
        if (!h) continue;
        h.gain.gain.setTargetAtTime(loud(far), context.currentTime, 0.08);
        // Someone right beside you is in both ears.
        h.pan.pan.setTargetAtTime(Math.max(-0.8, Math.min(0.8, side * Math.min(1, far / 8))), context.currentTime, 0.08);
      }
    },
    talking(id: string) {
      const h = lines.get(id)?.heard;
      if (!h || h.gain.gain.value < 0.01) return false;
      h.meter.getByteTimeDomainData(level);
      return level.some((v) => Math.abs(v - 128) > 7);
    },
    lines: () => [...lines].map(([id, l]) => ({ id, state: l.pc.connectionState, gain: l.heard?.gain.gain.value ?? 0 })),
  };
}
