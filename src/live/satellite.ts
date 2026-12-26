// The real colors of the ground, anywhere in the world: a free picture of the whole planet without a cloud in it, put together from a year of
// satellite passes. Each dot of it is ten meters wide, so the open map's streets are drawn over it and a little texture is added in between.
// It works away from the page, and reads only the pieces of the picture that a place needs.

const API = import.meta.env.VITE_ROOMS as string, STORE = `${/^(localhost|127\.)/.test(API) ? "http" : "https"}://${API}/ground`;
/** Dots in one degree, and along the side of each piece. */
const DEGREE = 12_000, SIDE = 1024, PIECES = Math.ceil(DEGREE / SIDE), METERS = 111_320;

export type Asked = { id: string; center: [lat: number, lon: number]; /** Meters from the middle to the edge. */ half: number; /** Dots along each side of the finished picture. */ size: number; /** Width in meters, then corners in half meters. */ roads: number[][]; /** The corners of every building, in half meters. */ blocks: number[][]; /** Usual colors of flat roofs here. */ roofs: string[] };
export type Painted = { id: string; picture: Blob | null };

type Index = { from: number[]; long: number[] };
const files = new Map<string, Promise<Index | null>>();
/** Where the pieces of one square degree are in its file. Null means open sea. */
function index(name: string) {
  let got = files.get(name);
  if (!got) {
    got = fetch(`${STORE}/${name}/0-8191`).then(async (r) => {
      if (r.status === 404) return null;
      if (!r.ok) throw new Error(`The satellite picture answered ${r.status}.`);
      const b = new DataView(await r.arrayBuffer()), at = b.getUint32(4, true), all: Record<number, number[]> = {};
      for (let i = 0; i < b.getUint16(at, true); i++) {
        const e = at + 2 + i * 12, n = b.getUint32(e + 4, true), tag = b.getUint16(e, true);
        if (tag === 324 || tag === 325) all[tag] = Array.from({ length: n }, (_, k) => b.getUint32(b.getUint32(e + 8, true) + k * 4, true));
      }
      return { from: all[324], long: all[325] };
    });
    files.set(name, got);
    got.catch(() => files.delete(name));
  }
  return got;
}

/** The first rows of one piece: red, green, blue and infrared for each dot. */
async function piece(name: string, { from, long }: Index, n: number, rows: number) {
  const bytes = new Uint8Array(rows * SIDE * 8);
  if (!long[n]) return new Uint16Array(bytes.buffer);
  const r = await fetch(`${STORE}/${name}/${from[n]}-${from[n] + long[n] - 1}`);
  if (!r.ok || !r.body) throw new Error(`The satellite picture answered ${r.status}.`);
  const reader = r.body.pipeThrough(new DecompressionStream("deflate")).getReader();
  for (let at = 0; at < bytes.length; ) {
    const { done, value } = await reader.read();
    if (done) break;
    bytes.set(value.subarray(0, bytes.length - at), at);
    at += value.length;
  }
  // The rest of it lies outside.
  reader.cancel().catch(() => {});
  const v = new Uint16Array(bytes.buffer);
  // Each number is the change from its neighbor.
  for (let y = 0; y < rows; y++) for (let i = y * SIDE * 4 + 4, end = (y + 1) * SIDE * 4; i < end; i++) v[i] += v[i - 4];
  return v;
}

/** From what the satellite measured to how bright a photo of it is, fitted to real aerial photos of four English towns. */
const tone = [[2.5, 0.57], [2.8, 0.648], [2.3, 0.608]].map(([gain, power]) => Uint8ClampedArray.from({ length: 16_384 }, (_, i) => { const v = gain * (i / 10_000) ** power; return 255 * (v < 0.5 ? v : 0.5 + 0.32 * (1 - Math.exp((0.5 - v) / 0.32))); }));
const name = (lat: number, lon: number) => `${lat < 0 ? "S" : "N"}${String(Math.abs(lat)).padStart(2, "0")}${lon < 0 ? "W" : "E"}${String(Math.abs(lon)).padStart(3, "0")}`;

async function seen([lat0, lon0]: [number, number], half: number) {
  const tall = half / METERS, wide = tall / Math.cos((lat0 * Math.PI) / 180);
  // Dots, counted from the north pole and the date line. One more on each side, so the edge is smooth.
  const x0 = (lon0 - wide + 180) * DEGREE, y0 = (90 - lat0 - tall) * DEGREE, left = Math.floor(x0) - 1, top = Math.floor(y0) - 1, across = Math.ceil(wide * 2 * DEGREE) + 3, down = Math.ceil(tall * 2 * DEGREE) + 3;
  const out = new ImageData(across, down), green = new ImageData(across, down), jobs: Promise<void>[] = [];
  let any = false;
  for (let gy = Math.floor(top / DEGREE); gy * DEGREE < top + down; gy++) for (let gx = Math.floor(left / DEGREE); gx * DEGREE < left + across; gx++) jobs.push((async () => {
    const own = name(89 - gy, ((gx + 360) % 360) - 180), file = await index(own);
    if (!file) return;
    const l = left - gx * DEGREE, t = top - gy * DEGREE, pick = (a: number, n: number) => { const p: number[] = []; for (let i = Math.max(0, Math.floor(a / SIDE)); i < PIECES && i * SIDE < a + n; i++) p.push(i); return p; };
    await Promise.all(pick(t, down).flatMap((j) => pick(l, across).map(async (i) => {
      const last = Math.min(SIDE, DEGREE - j * SIDE, t + down - j * SIDE), v = await piece(own, file, j * PIECES + i, last);
      for (let y = Math.max(0, t - j * SIDE); y < last; y++) for (let x = Math.max(0, l - i * SIDE); x < Math.min(SIDE, DEGREE - i * SIDE, l + across - i * SIDE); x++) {
        const from = (y * SIDE + x) * 4, to = ((j * SIDE + y - t) * across + i * SIDE + x - l) * 4;
        if (!v[from + 1]) continue;
        for (let k = 0; k < 3; k++) out.data[to + k] = tone[k][Math.min(16_383, v[from + k])];
        // Plants throw back far more infrared than red.
        green.data[to] = (255 * (v[from + 3] - v[from])) / (v[from + 3] + v[from]);
        out.data[to + 3] = green.data[to + 3] = 255;
        any = true;
      }
    })));
  })());
  await Promise.all(jobs);
  return any ? { out, green, x: x0 - left, y: y0 - top, w: wide * 2 * DEGREE, h: tall * 2 * DEGREE } : null;
}

/** Hedges, tracks and the edges of fields stand out a little more than ten meters allow. */
function crisp({ data, width, height }: ImageData) {
  const before = data.slice(), row = width * 4;
  for (let y = 1; y < height - 1; y++) for (let x = 1; x < width - 1; x++) for (let i = (y * width + x) * 4, k = 0; k < 3; k++, i++) {
    const around = (before[i - 4] + before[i + 4] + before[i - row] + before[i + row]) / 4;
    data[i] = before[i] + Math.max(-26, Math.min(26, (before[i] - around) * 0.9));
  }
}

/** Soft random numbers from -0.5 to 0.5, the same ones every time. */
const CHANCE = Float32Array.from({ length: 1 << 18 }, (_, i) => { const v = Math.sin(i * 12.9898 + 4.1414) * 43758.5453; return v - Math.floor(v) - 0.5; });
/** The same in patches of so many dots. */
const patchesOf = (cell: number, shift: number) => (x: number, y: number) => {
  const u = x / cell + shift, v = y / cell + shift, cx = Math.floor(u), cy = Math.floor(v), fx = u - cx, fy = v - cy, at = (a: number, b: number) => CHANCE[(((cy + b) & 511) << 9) + ((cx + a) & 511)];
  return (at(0, 0) * (1 - fx) + at(1, 0) * fx) * (1 - fy) + (at(0, 1) * (1 - fx) + at(1, 1) * fx) * fy;
};
const step = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };

async function paint({ center, half, size, roads, blocks, roofs }: Asked): Promise<Blob | null> {
  const got = await seen(center, half);
  if (!got) return null;
  const sheet = (width: number, height = width) => { const c = new OffscreenCanvas(width, height), pen = c.getContext("2d", { willReadFrequently: true })!; pen.imageSmoothingQuality = "high"; return { c, pen, read: () => pen.getImageData(0, 0, width, height).data }; };
  /** One picture stretched over the whole square, by way of a smaller one to blur it. */
  const over = (from: ImageData, by = 0) => {
    const small = sheet(from.width, from.height), big = sheet(size);
    small.pen.putImageData(from, 0, 0);
    // Where the picture has nothing, there is sea.
    big.pen.fillStyle = "#4f6f7c";
    big.pen.fillRect(0, 0, size, size);
    if (by) { const less = sheet(by); less.pen.drawImage(small.c, got.x, got.y, got.w, got.h, 0, 0, by, by); big.pen.drawImage(less.c, 0, 0, size, size); }
    else big.pen.drawImage(small.c, got.x, got.y, got.w, got.h, 0, 0, size, size);
    return big;
  };
  const green = over(got.green).read(), calm = over(got.out, Math.round(half / 45)).read();
  crisp(got.out);
  const big = over(got.out), pen = big.pen, all = pen.getImageData(0, 0, size, size), d = all.data, meters = (half * 2) / size, k = size / (half * 4);

  // Where nearly everything grows, so do gardens.
  let lush = 0;
  for (let i = 0; i < green.length; i += 4 * 61) lush += green[i];
  lush = step(0.3, 0.6, lush / Math.ceil(green.length / (4 * 61)) / 255);

  // Between houses, a dot of the satellite is half roof and half garden. How green it is says how much of it is lawn, and chance decides where.
  const town = sheet(size / 4), near = new Uint8Array((size / 4) ** 2);
  town.pen.filter = `blur(${Math.round(9 / meters / 4)}px)`;
  town.pen.fillStyle = "#fff";
  town.pen.beginPath();
  for (const l of blocks) {
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (let i = 0; i + 1 < l.length; i += 2) { x0 = Math.min(x0, l[i]); x1 = Math.max(x1, l[i]); y0 = Math.min(y0, l[i + 1]); y1 = Math.max(y1, l[i + 1]); }
    if (x1 - x0 < 5) continue;
    const x = (size / 2 + ((x0 + x1) / 2) * k) / 4, y = (size / 2 - ((y0 + y1) / 2) * k) / 4, r = ((Math.max(x1 - x0, y1 - y0) / 2 + 34) * k) / 4;
    town.pen.moveTo(x + r, y);
    town.pen.arc(x, y, r, 0, Math.PI * 2);
  }
  town.pen.fill();
  town.read().forEach((v, i) => { if (i % 4 === 3) near[i >> 2] = v; });

  const wide = patchesOf(9 / meters, 0), plots = patchesOf(5.5 / meters, 77), fine = patchesOf(2.6 / meters, 190);
  for (let y = 0, i = 0; y < size; y++) for (let x = 0; x < size; x++, i += 4) {
    const built = near[(y >> 2) * (size >> 2) + (x >> 2)] / 255, dot = CHANCE[((y & 511) << 9) + (x & 511)], patch = wide(x, y);
    if (built > 0.02) {
      const lawn = step(-0.06, 0.06, step(0.1 - 0.06 * lush, 0.5 - 0.2 * lush, green[i] / 255) - 0.5 + plots(x, y) * 0.95 + fine(x, y) * 0.4), light = (calm[i] * 0.3 + calm[i + 1] * 0.59 + calm[i + 2] * 0.11) / 255;
      // Paving is what the ground around here is made of, only grayer.
      for (let c = 0; c < 3; c++) {
        const paved = calm[i + c] * 0.45 + 255 * light * [0.56, 0.55, 0.53][c], grass = 255 * light * [0.86, 1.02, 0.56][c];
        d[i + c] += ((paved + (grass - paved) * lawn) - d[i + c]) * built * 0.86;
      }
    }
    // Clumps, bushes and bare patches, stronger where it is green.
    const m = 1 + (patch * 0.8 + dot * 0.45) * (d[i + 1] > d[i] && d[i + 1] > d[i + 2] ? 0.2 : 0.1);
    d[i] *= m; d[i + 1] *= m; d[i + 2] *= m;
  }
  pen.putImageData(all, 0, 0);

  // Streets are narrower than a dot, so they come from the map.
  pen.lineCap = pen.lineJoin = "round";
  for (const [more, color] of [[3.2, "rgb(158 154 146 / 0.55)"], [0, "rgb(112 111 108 / 0.92)"]] as const) {
    pen.strokeStyle = color;
    for (const [w, ...l] of roads) {
      if (more && w > 9) continue;
      pen.lineWidth = Math.max(1, (w + more) / meters);
      pen.beginPath();
      for (let i = 0; i + 1 < l.length; i += 2) pen.lineTo(size / 2 + l[i] * k, size / 2 - l[i + 1] * k);
      pen.stroke();
    }
  }
  // Flat roofs show this picture too: felt, gravel and concrete.
  blocks.forEach((l, n) => {
    const one = CHANCE[(n * 7) & 262_143] + 0.5;
    pen.globalAlpha = 0.8 + 0.2 * CHANCE[(n * 13) & 262_143];
    pen.fillStyle = roofs[Math.floor(one * roofs.length)];
    pen.beginPath();
    for (let i = 0; i + 1 < l.length; i += 2) pen.lineTo(size / 2 + l[i] * k, size / 2 - l[i + 1] * k);
    pen.fill();
  });
  return big.c.convertToBlob({ type: "image/webp", quality: 0.86 });
}

self.onmessage = ({ data }: MessageEvent<Asked>) => {
  const answer = (picture: Blob | null) => (self as unknown as Worker).postMessage({ id: data.id, picture } satisfies Painted);
  paint(data).then(answer, (e) => { console.warn("Ground from above:", e); answer(null); });
};
