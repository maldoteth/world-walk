// After the app is built: puts the cities next to it, and gives every place an address of its own that search engines and shared links can read.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { together } from "./together.mjs";

const here = join(dirname(fileURLToPath(import.meta.url)), ".."), dist = join(here, "dist"), files = join(here, ".upstream/site/public"), json = (f) => JSON.parse(readFileSync(f, "utf8"));
// The whole map in one file is only for old viewers, and is the largest part by far.
const LEAVE = /\/(scene\.json|edits\.json|about|works\.json|credits\.json)$/;
cpSync(join(files, "places"), join(dist, "places"), { recursive: true, filter: (f) => !LEAVE.test(f) && !(f.endsWith("/base.json") && existsSync(join(dirname(f), "base-packed.json"))) });
cpSync(join(files, "drive"), join(dist, "drive"), { recursive: true });
// Their licenses ask to come along with what is used.
for (const name of ["LICENSE", "DATA-LICENSE.md"]) cpSync(join(here, ".upstream", name), join(dist, "licenses", `opencities-${name.toLowerCase().replace(/\.md$/, "")}.txt`));

const shell = readFileSync(join(dist, "index.html"), "utf8"), site = /<link rel="canonical" href="([^"]+?)\/"/.exec(shell)[1], places = json(join(files, "places/looks.json")), towns = json(join(here, "scripts/towns.json")), index = json(join(files, "places/index.json"));
const safe = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]), slug = (s) => s.toLowerCase().replace(/'/g, "").replace(/[^a-z0-9]+/g, "-");
for (const { id } of places) together(join(dist, "places", id));
const urls = ["/"];
function page(path, { name, where, at, picture, more = "" }) {
  const title = safe(`Walk around ${name} in 3D, together | World Walk`), text = safe(`Explore ${name}${where ? `, ${where}` : ""} in 3D in your browser. Walk, drive or fly down its real streets with friends and whoever else is there. Free, nothing to install.`), url = `${site}${path}`;
  const html = shell
    .replace(/<title>[^<]*<\/title>/, `<title>${title}</title>`)
    .replace(/(<meta name="description" content=")[^"]*/, `$1${text}`).replace(/(<meta property="og:title" content=")[^"]*/, `$1${title}`).replace(/(<meta property="og:description" content=")[^"]*/, `$1${text}`)
    .replace(/(<link rel="canonical" href=")[^"]*/, `$1${url}`).replace(/(<meta property="og:url" content=")[^"]*/, `$1${url}`)
    .replace(/(<meta property="og:image" content=")[^"]*/, `$1${picture ? `${site}${picture}` : `${site}/share.jpg`}`)
    .replace(/<script type="application\/ld\+json">.*?<\/script>/s, () => `<script type="application/ld+json">${JSON.stringify({ "@context": "https://schema.org", "@type": "Place", name, url, geo: { "@type": "GeoCoordinates", latitude: at[0], longitude: at[1] }, ...(where && { containedInPlace: { "@type": "Place", name: where } }) }).replace(/</g, "\\u003c")}</script>\n<meta name="walk-at" content="${at.join(",")}">\n<meta name="walk-name" content="${safe(name)}">`)
    .replace("</main>", () => `</main>\n<noscript><h1>Walk around ${safe(name)} in 3D</h1><p>${text}</p>${more}</noscript>`);
  // A plain file, because a folder's page would answer at an address ending in a slash.
  mkdirSync(dirname(join(dist, path)), { recursive: true });
  writeFileSync(join(dist, `${path}.html`), html);
  urls.push(path);
}
/** The picture that a shared link shows, where the place has one. */
const picture = (id) => existsSync(join(files, "places", id, "preview.jpg")) && `/places/${id}/preview.jpg`;
for (const p of places) {
  const from = json(join(files, "places", p.id, "place.json")), { region, country } = index.find((i) => i.id === p.id);
  page(`/${p.id}`, { name: p.name, where: [region, country].filter(Boolean).join(", "), at: from.walk?.at ?? from.view?.at ?? p.center, picture: picture(p.id) });
}
const FACES = { Hampshire: "gb/winchester", Surrey: "gb/guildford", Sussex: "gb/brighton" }, COUNTIES = { Hampshire: [51.0605, -1.3131], Surrey: [51.2362, -0.5735], Sussex: [50.8225, -0.1372] };
for (const [county, at] of Object.entries(COUNTIES)) {
  const own = towns.filter((t) => t.county === county), path = `/${slug(county)}`;
  page(path, { name: county, where: "England", at, picture: picture(FACES[county]), more: `<ul>${own.map((t) => `<li><a href="${path}/${slug(t.name)}">${safe(t.name)}</a></li>`).join("")}</ul>` });
  for (const t of own) page(`${path}/${slug(t.name)}`, { name: t.name, where: `${county}, England`, at: t.at, picture: picture(`gb/${slug(t.name)}`) });
}
writeFileSync(join(dist, "sitemap.xml"), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((u) => `<url><loc>${site}${u}</loc></url>`).join("\n")}\n</urlset>\n`);
writeFileSync(join(dist, "robots.txt"), `User-agent: *\nAllow: /\nDisallow: /places/\nAllow: /places/*/preview.jpg\n\nSitemap: ${site}/sitemap.xml\n`);
writeFileSync(join(dist, "_headers"), `/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
/app/*
  Cache-Control: public, max-age=31536000, immutable
/avatars/*
  Cache-Control: public, max-age=86400
/drive/*
  Cache-Control: public, max-age=86400
/places/:country/:place/squares/*
  Cache-Control: public, max-age=31536000, immutable
`);
const count = readdirSync(dist, { recursive: true, withFileTypes: true }).filter((f) => f.isFile()).length;
console.log(`${urls.length} pages ready, ${count} files`);
// Cloudflare Pages takes at most 20,000 files.
if (count > 17000) console.warn("The site is close to the most files that its host allows. Put more squares together in scripts/together.mjs.");
