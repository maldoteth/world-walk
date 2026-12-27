// OpenCities draws real postboxes, from the postboxes.json of a place. A town of ours that isn't part of OpenCities yet gets that file from its street furniture. See scripts/furniture.mjs.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

/** `folder` is a town in the copy of OpenCities, and `list` its street furniture. */
export function postboxes(folder, list) {
  const file = join(folder, "postboxes.json");
  // Theirs is newer, and also knows which ones hang on a wall.
  if (existsSync(file) || !existsSync(list)) return;
  const { post = [] } = JSON.parse(readFileSync(list, "utf8"));
  if (post.length) writeFileSync(file, JSON.stringify({ source: "OpenStreetMap contributors", license: "ODbL", boxes: post.map(([lat, lon], i) => [`p${i}`, lat, lon]) }));
}
