import { STYLES } from "opencities/engine";
import { metersBetween } from "./grid.ts";

// Red brick, flint and white render under clay and slate, on green ground, for the towns and villages of southern England.
STYLES["england"] ??= { ...STYLES.london, walls: ["#9c5b44", "#a9684e", "#8d5140", "#d9d2c3", "#b9a68c", "#e4dfd4", "#a39a8b"], roofs: ["#7a7c7e", "#8d8b87", "#66696d"], ground: "#8f9b72", green: "#64863f", wild: "#6f8a4c", tiles: ["#8a4f3b", "#7a4636", "#9a5c44", "#5a5f64", "#6b5148"], glass: 0.3 };
// Somewhere nobody has described yet: the plain city look, on greener ground.
STYLES["country"] ??= { ...STYLES.city, ground: "#969a7e", tiles: STYLES.newengland.tiles, glass: 0.4 };

// Rose and ocher earth plaster with flat roof terraces.
STYLES["maghreb"] ??= { ...STYLES.baghdad, walls: ["#d8ac90", "#cf9f82", "#dfb89d", "#e0c3a8", "#d3a88c", "#e6d2ba"], roofs: ["#c39a80", "#b58c72", "#cfae96"] };
// Whitewashed cubes with flat roofs.
STYLES["islands"] ??= { ...STYLES["tel-aviv"], walls: ["#f3f1ec", "#efece5", "#f5f3ef", "#e9e3d6", "#f1ede4", "#e6dcc8"], roofs: ["#e2ddd2", "#d6d0c3", "#ebe7de"], tiles: undefined };
// Red-brown timber, pale yellow and white under dark or clay tiles.
STYLES["nordic"] ??= { ...STYLES.turku, walls: ["#93483a", "#a05544", "#e2cf9c", "#e8e4d9", "#cfd3cf", "#d9bd86"], tiles: ["#4f5459", "#5d6166", "#8a4f3b", "#7a4636"], ground: "#8f9b78" };

// Brick in many colors, now and then painted, under steep red tiles.
STYLES["lowlands"] ??= { ...STYLES.england, walls: ["#9a5d47", "#8a5341", "#a86d52", "#b98a66", "#d9cdb4", "#c9b08a", "#7e4d3e", "#e6e0d0"] };

// Brick and cream plaster with flat roofs, for the plains of northern India and Pakistan.
STYLES["punjab"] ??= { ...STYLES.mumbai, walls: ["#b98a6e", "#d9ccb0", "#c9a184", "#e2d8c4", "#a87660", "#d2bf9e", "#c8bfae"], roofs: ["#b9ad9b", "#c4b8a4", "#aca08f"], tiles: undefined };

/** What houses are usually like in parts of the world that have no city near them yet. A guess for each, so add a better one if you know a place well. */
const TYPICAL: [lat: number, lon: number, style: string][] = [
  // Europe
  [53.3, -7.5, "england"], [56.8, -4.2, "england"], [47.2, 2.4, "paris"], [48.2, -2.8, "england"], [44.2, 1.2, "rome"], [43.7, 5.6, "rome"], [45.3, 9.8, "rome"], [43.3, 11.5, "rome"], [40.9, 15, "rome"], [37.8, 14, "rome"], [40, 9, "rome"], [45.8, 4.8, "rome"], [44.9, 5.3, "rome"], [45.6, 0.2, "rome"], [48.3, 7.5, "hallertau"], [40.4, -3.7, "rome"], [41.6, 1.5, "rome"], [37.4, -5.2, "portugal"], [51.8, 5, "lowlands"], [51, 3.6, "lowlands"], [53, 6.5, "lowlands"], [51.2, 10, "hallertau"], [47, 9, "hallertau"], [47.3, 13.5, "hallertau"], [55.8, 10, "nordic"], [60.5, 9, "nordic"], [60, 16, "nordic"], [66, 18, "nordic"], [64.5, -19, "nordic"], [57, 24.5, "warsaw"], [47.2, 19.4, "prague"], [44.5, 17.8, "prague"], [45.5, 25, "prague"], [42.5, 24.5, "prague"], [39.3, 22, "rome"], [37, 25.3, "islands"], [50, 30.5, "warsaw"], [55.7, 37.6, "warsaw"], [56, 60, "astana"], [39, 32.5, "rome"],
  // Africa
  [31.6, -8, "maghreb"], [34, -5, "maghreb"], [28.5, -10, "maghreb"], [36.5, 3, "tel-aviv"], [35.8, 10.2, "islands"], [32, 14, "tel-aviv"], [29, 31, "baghdad"], [24.5, 33, "desert"], [15.6, 32.5, "desert"], [14, -4, "desert"], [16, 8, "desert"], [6.5, 1, "mumbai"], [7, 4.5, "mumbai"], [4, 14, "mumbai"], [9, 39, "mumbai"], [-1.5, 36.5, "mumbai"], [-6.5, 36, "mumbai"], [-15, 28, "mumbai"], [-26.5, 28, "sydney"], [-33.5, 19.5, "portugal"], [-19, 47, "mumbai"], [-22, 17, "desert"],
  // Asia
  [24.5, 45, "karbala"], [15.5, 44.5, "desert"], [33, 53, "karbala"], [35, 65, "desert"], [31, 72, "punjab"], [27, 78, "punjab"], [13, 77.5, "mumbai"], [23, 88.5, "mumbai"], [7, 80.5, "singapore"], [41, 66, "karbala"], [47, 106, "astana"], [40, 116, "astana"], [31, 120, "hong-kong"], [30, 104, "hong-kong"], [29.7, 91, "himalaya"], [36.5, 127.8, "tokyo"], [43, 142.5, "tokyo"], [17, 97, "singapore"], [14.5, 101, "singapore"], [14, 108, "singapore"], [-7, 110, "singapore"], [13, 122, "singapore"], [60, 100, "astana"],
  // Oceania
  [-37.5, 145, "sydney"], [-32, 116.5, "sydney"], [-27.5, 152.5, "sydney"], [-24, 134, "desert"], [-41.5, 173.5, "sydney"], [-18, 178, "honolulu"],
  // The Americas
  [45.5, -73.5, "boston"], [43.4, -71.6, "newengland"], [42.4, -72.2, "newengland"], [41.6, -73, "newengland"], [42.8, -76, "newengland"], [51, -113, "vancouver"], [64, -150, "vancouver"], [44, -94, "chicago"], [39, -98, "dallas"], [33.7, -84.4, "newengland"], [28, -82, "honolulu"], [33.4, -112, "desert"], [35.7, -106, "maghreb"], [39.7, -105, "dallas"], [34, -118, "san-francisco"], [20, -99, "rome"], [21, -89, "rio"], [22, -80, "rio"], [18.5, -70, "rio"], [10, -84, "rio"], [6, -74.5, "rome"], [-1, -78.5, "rio"], [-12, -77, "desert"], [-13.5, -72, "rome"], [-15, -71, "maghreb"], [-17, -66, "maghreb"], [-3, -60, "rio"], [-15.8, -48, "rio"], [-34.6, -58.5, "paris"], [-33.5, -70.6, "rio"], [-31, -64, "rio"],
];

export type Known = { id: string; name: string; center: [number, number]; reach: number; style: string; kind?: string };
/** Houses look like those of the nearest city somebody described, or like what is usual there. */
export function styleFor(at: [number, number], known: Known[]) {
  const [lat, lon] = at;
  if (lat > 49.8 && lat < 55.9 && lon > -6 && lon < 1.9) return "england";
  const near = known.filter((k) => k.kind !== "park" && !STYLES[k.style]?.country).map((k) => [metersBetween(at, k.center), k.style] as const);
  const usual = TYPICAL.map(([a, b, style]) => [metersBetween(at, [a, b]), style] as const);
  // A city that somebody described counts for more than a guess.
  const [best] = [...near.map(([m, style]) => [m / 2, style] as const), ...usual].sort((a, b) => a[0] - b[0]);
  return best && best[0] < 2_500_000 ? best[1] : "country";
}
