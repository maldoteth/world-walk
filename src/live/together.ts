// Takes apart the files in which scripts/together.mjs put several squares of a city.

/** How many shared files stay in memory while some of their squares haven't been asked for. */
const KEEP = 60;

/** Answers for the squares that share a file. `load` gets the text of a file next to the squares. */
export function sharing(load: (path: string) => Promise<string>) {
  const places = new Map<string, Map<string, [file: number, line: number]>>(), open = new Map<string, Promise<string[]>>();
  return {
    /** Which squares of a place share a file, from its place.json. */
    learn(id: string, files: string[][] = []) { places.set(id, new Map(files.flatMap((names, f) => names.map((n, l): [string, [number, number]] => [n, [f, l]])))); },
    /** The text of a square, or null when it has a file of its own. */
    async square(id: string, folder: string, name: string) {
      const spot = places.get(id)?.get(name);
      if (!spot) return null;
      const path = `${id}/${folder}/together-${spot[0]}.txt`;
      let lines = open.get(path);
      if (!lines) {
        lines = load(path).then((t) => t.split("\n"));
        open.set(path, lines);
        lines.catch(() => open.delete(path));
        for (const old of open.keys()) { if (open.size <= KEEP) break; open.delete(old); }
      }
      return (await lines)[spot[1]] ?? null;
    },
  };
}
