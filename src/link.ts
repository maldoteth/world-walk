type LatLon = [lat: number, lon: number];

/** The address of a spot, and which way someone looks from it. `yaw` is the walker's own turn, in radians against the clock from north. */
export const spotLink = ([lat, lon]: LatLon, yaw?: number) => `/@${lat.toFixed(5)},${lon.toFixed(5)}${yaw === undefined ? "" : `,${((Math.round((-yaw * 180) / Math.PI) % 360) + 360) % 360}`}`;

/** The spot in such an address, and the compass direction when there is one. Null for any other address. */
export function readSpot(path: string): { at: LatLon; facing?: number } | null {
  const found = /^\/@(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)(?:,(-?\d+(?:\.\d+)?))?/.exec(path);
  if (!found) return null;
  const at: LatLon = [Number(found[1]), Number(found[2])];
  if (Math.abs(at[0]) >= 84 || Math.abs(at[1]) > 180) return null;
  return { at, ...(found[3] !== undefined && { facing: Number(found[3]) }) };
}
