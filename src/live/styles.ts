import { STYLES } from "opencities/engine";
import { metersBetween } from "./grid.ts";

// Red brick, flint and white render under clay and slate, on green ground, for the towns and villages of southern England.
STYLES["england"] ??= { ...STYLES.london, walls: ["#9c5b44", "#a9684e", "#8d5140", "#d9d2c3", "#b9a68c", "#e4dfd4", "#a39a8b"], roofs: ["#7a7c7e", "#8d8b87", "#66696d"], ground: "#8f9b72", green: "#64863f", wild: "#6f8a4c", tiles: ["#8a4f3b", "#7a4636", "#9a5c44", "#5a5f64", "#6b5148"], glass: 0.3 };
// Somewhere nobody has described yet: the plain city look, on greener ground.
STYLES["country"] ??= { ...STYLES.city, ground: "#969a7e", tiles: STYLES.newengland.tiles, glass: 0.4 };

export type Known = { id: string; name: string; center: [number, number]; reach: number; style: string; kind?: string };
/** Houses look like those of the nearest city somebody described, unless that is far away. */
export function styleFor(at: [number, number], known: Known[]) {
  const [lat, lon] = at;
  if (lat > 49.8 && lat < 55.9 && lon > -6 && lon < 1.9) return "england";
  const near = known.filter((k) => k.kind !== "park" && !STYLES[k.style]?.country).map((k) => [metersBetween(at, k.center), k.style] as const).sort((a, b) => a[0] - b[0])[0];
  return near && near[0] < 450_000 ? near[1] : "country";
}
