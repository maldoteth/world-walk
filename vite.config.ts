import { createReadStream, existsSync, statSync } from "node:fs";
import { dirname, extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig, type Plugin } from "vite";
import { emptied, needsNode } from "./scripts/browser.mjs";
import { HOOKS, hook } from "./scripts/hooks.mjs";

const here = dirname(fileURLToPath(import.meta.url)), upstream = join(here, ".upstream"), engine = join(upstream, "packages/opencities/src"), files = join(upstream, "site/public");
const TYPES: Record<string, string> = { ".json": "application/json", ".webp": "image/webp", ".jpg": "image/jpeg" };

/** OpenCities as it is on GitHub right now, with the few changed lines from scripts/hooks.mjs. */
function opencities(): Plugin {
  const seen = new Set<string>();
  return {
    name: "opencities",
    enforce: "pre",
    resolveId(id, from) {
      if (id === "opencities/engine") return join(engine, "engine/index.ts");
      if (id.startsWith("world-walk/")) return join(here, "src", id.slice(11));
      if (id.startsWith("opencities-site/")) return join(upstream, "site/src", id.slice(16));
      if (id.startsWith("opencities/")) return join(engine, id.slice(11));
      // Otherwise the page would open and the live maps wouldn't. A build that stops here uses the last OpenCities that fits.
      if (id.startsWith("node:") && from?.startsWith(engine)) throw new Error(`${from} needs ${id}, which a page doesn't have. See scripts/browser.mjs.`);
      if (from?.startsWith(join(engine, "builder")) && needsNode(id)) return `\0empty:${needsNode(id)}`;
    },
    load(id) {
      if (id.startsWith("\0empty:")) return emptied(id.slice(7), join(engine, "builder", `${id.slice(7)}.mjs`));
    },
    transform(code, id) {
      const file = id.split("?")[0];
      if (!file.startsWith(engine)) return;
      const name = file.slice(engine.length + 1);
      if (!(name in HOOKS)) return;
      seen.add(name);
      return { code: hook(name, code), map: null };
    },
    // While working on it, the cities come straight from the OpenCities folder.
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const path = normalize(decodeURIComponent((req.url ?? "").split("?")[0])), file = join(files, path);
        if (!/^\/(places|drive)\//.test(path) || !existsSync(file) || !statSync(file).isFile()) return next();
        res.setHeader("content-type", TYPES[extname(file)] ?? "application/octet-stream");
        createReadStream(file).pipe(res);
      });
    },
  };
}

export default defineConfig({
  plugins: [opencities()],
  worker: { format: "es", plugins: () => [opencities()] },
  resolve: { dedupe: ["three"], preserveSymlinks: true },
  build: { target: "es2022", chunkSizeWarningLimit: 1500, rollupOptions: { output: { entryFileNames: "app/[name]-[hash].js", chunkFileNames: "app/[name]-[hash].js", assetFileNames: "app/[name]-[hash][extname]" } } },
  server: { fs: { strict: false } },
});
