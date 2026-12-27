// Which map draws a spot is looked up in a picture of who owns what, one dot for every 45 meters. Squares of the world reach 30 meters past
// their own edge, so with dots any larger than that, the strip along a seam went to a map that has no streets or houses there.

/** The most dots that picture may have. Three squares of the world side by side need up to 440,000. */
export const DOTS = 512 * 1024;

/** Answers who owns a dot, and works it out for a block of 8 by 8 at once where all of it has the same owner. */
export function owners(cols: number, spot: (i: number, j: number) => number) {
  const wide = Math.ceil(cols / 8), blocks = new Map<number, number>(), MIXED = -1;
  return (i: number, j: number) => {
    const a = i >> 3, b = j >> 3, key = b * wide + a;
    let who = blocks.get(key);
    if (who === undefined) {
      const x = a * 8, y = b * 8, first = spot(x, y);
      who = [[7, 0], [0, 7], [7, 7], [3, 3]].every(([p, q]) => spot(x + p, y + q) === first) ? first : MIXED;
      blocks.set(key, who);
    }
    return who === MIXED ? spot(i, j) : who;
  };
}
