// Where someone lands who asks for a spot: beside the street next to it, or right there when it is out in the open. A castle on a beach or the top of a hill can be kilometers from the nearest road.

/** A map's own shapes, in half meters east and north of its middle. */
type Sheet = { inland?: boolean; land: number[][]; water: number[][]; islands?: number[][] };
/** Farther than this from every street, people stand on the spot itself. */
const FAR = 120;

const inside = (ring: number[], x: number, y: number) => {
  let odd = false;
  for (let i = 0, j = ring.length - 2; i < ring.length; j = i, i += 2) if (ring[i + 1] > y !== ring[j + 1] > y && x < ((ring[j] - ring[i]) * (y - ring[i + 1])) / (ring[j + 1] - ring[i + 1]) + ring[i]) odd = !odd;
  return odd;
};

/** Whether a spot, in meters, is dry land. */
export function dry({ inland, land, water, islands = [] }: Sheet, x: number, z: number) {
  const on = (rings: number[][]) => rings.some((r) => inside(r, x * 2, -z * 2));
  return on(islands) || ((inland || !land.length || on(land)) && !on(water));
}

/** The street beside a spot, unless it is too far off and the spot itself is a place to stand. */
export const beside = <S extends { far: number }>(side: S | null, x: number, z: number, sheet?: Sheet) => (side && side.far > FAR && sheet && dry(sheet, x, z) ? null : side);
