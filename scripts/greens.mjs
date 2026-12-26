// Aerial surveys were flown in different summers, and in some of them every lawn is the color of straw. This notes how much of its green each place's photo has lost, for the ground's own shader to give back. See src/ground.ts.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import sharp from "sharp";

/** How far green stands above the other two colors in a photo of a fresh English summer. */
const FRESH = 23;

/** From 0, for a photo as green as it should be, to 1. `pixels` holds red, green and blue, one after another. */
export function faded(pixels) {
  let over = 0;
  for (let i = 0; i < pixels.length; i += 3) over += pixels[i + 1] - (pixels[i] + pixels[i + 2]) / 2;
  return Math.round(Math.max(0, Math.min(1, (FRESH - over / (pixels.length / 3)) / 10)) * 100) / 100;
}

/** Writes how faded the photos of this place are into its place.json. */
export async function greens(folder) {
  const photo = join(folder, "mid-small.webp"), file = join(folder, "place.json");
  if (!existsSync(photo)) return 0;
  const fresh = faded(await sharp(photo).resize(256, 256).removeAlpha().raw().toBuffer());
  writeFileSync(file, JSON.stringify({ ...JSON.parse(readFileSync(file, "utf8")), fresh }, null, 2));
  return fresh;
}
