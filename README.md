# World Walk

Walk anywhere in the world in 3D, together. Pick a town, a street or a random spot, and walk, drive or fly around it with whoever else is there.

**Built on [OpenCities](https://opencities.dev)** by William Zhu and contributors ([source](https://github.com/william-wei-zhu/opencities)). Their engine draws the world and their hand-made cities are all here. Every city they add shows up on its own.

## What this adds

- **Everywhere else.** Where OpenCities has no city yet, the streets, buildings, water, trees and hills around you are built from open map data as you walk.
- **Other people.** See who's nearby, talk to them by voice or in writing (voices fade with distance), and share a link to exactly where you're standing.
- **People to play as.** Eight characters who walk, run and jump.

## Run it

```sh
npm install
npm run cities   # fetches the newest OpenCities and its cities
npm run dev
```

The rooms people meet in are a Cloudflare Worker in `rooms/`. Run it with `npx wrangler dev -c rooms/wrangler.jsonc` and start the app with `VITE_ROOMS=localhost:8787`.

- `src/live` turns map tiles into places the OpenCities engine can open. The open map seldom says what a house looks like, so roofs, walls and fronts are the usual ones for that part of the world, churches, mosques and temples get the shape that is usual there (or their measured height, where somebody recorded it), and streets without any mapped houses get typical rows. None of that is a record of a real building.
- In our English towns, `scripts/unseen.mjs` does the same for the few homes that the laser scan missed, such as new estates and holiday parks. `scripts/fronts.mjs` finds the side of every house that faces its street, so front doors and shop windows are there, and cuts the long rows of old high streets into the separate houses that stand in them. The map doesn't say what covers each house, so hanging tiles, oak frames and painted boards are only what is usual in that area. `scripts/greens.mjs` measures how much green a town's aerial photo has lost, and `src/ground.ts` gives it back.
- `scripts/sheds.mjs` lowers garages and sheds that a tree in the scan made as tall as a house, and `scripts/terraces.mjs` gives long, slim buildings under pitched roofs the brick, sashes and doors of a terrace instead of the look of an office block.
- `scripts/gardens.mjs` adds what stands in front of the homes in those towns: walls, hedges, fences, drives and parked cars. How deep a garden is follows from the street and the house, and it is a lawn where the aerial photo is green. Who has a hedge and who has a wall is chance. It also decides how wide each pavement is, and which country roads have none.
- Post boxes, phone boxes, bus stops, zebra crossings, benches and war memorials stand where OpenStreetMap has them. The "Read street furniture" action reads them into `furniture/`, `scripts/furnish.mjs` puts them beside the road, and `src/props.ts` draws them. The post boxes are OpenCities' own, and `scripts/postboxes.mjs` tells it where ours are.
- `scripts/hooks.mjs` holds the few small changes made to the engine. They're applied while building, so OpenCities stays untouched and easy to update. If one no longer fits, `scripts/build.mjs` builds with the last OpenCities that did (`scripts/known.json`), and says so.
- `npm run cities` then `node scripts/build-town.mjs Winchester map.osm.pbf` builds a detailed town. The "Build towns" action does it on GitHub.
- `places/` is for cities made here before they're part of OpenCities.
- `scripts/town.mjs` gets one of our towns ready for the newest OpenCities. `scripts/cities.mjs` runs several side by side.
- `src/shops.ts` finds the nearest shop, pub or cafe around someone, with the search from OpenCities.
- `src/behind.ts` keeps it smooth: someone in a street sees the houses around them, so whatever those hide isn't drawn. `src/smooth.ts` waits for the graphics card without stopping anyone.

## Credits

- [OpenCities](https://github.com/william-wei-zhu/opencities), MIT. City data under the [ODbL](https://opendatacommons.org/licenses/odbl/). The leaves and bark up close came to it from [Jetpack City](https://github.com/dannomayernotabot/jetpack-city), MIT. Their license texts are at `/licenses/` on the site.
- Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL. Tiles by [OpenFreeMap](https://openfreemap.org) © [OpenMapTiles](https://openmaptiles.org).
- Ground colors everywhere else from [ESA WorldCover](https://esa-worldcover.org) 2021, © ESA WorldCover project, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium. `src/live/satellite.ts` turns them into the ground of a map.
- Roofs, chimneys, trees and ground in our English towns from the Environment Agency's [National LIDAR Programme](https://www.data.gov.uk/dataset/f0db0249-f17b-4036-9e65-309148c97ce4/national-lidar-programme), and photos from above by Hampshire County Council. Surrey's photos are the [Surrey Air Survey](https://wiki.openstreetmap.org/wiki/Surrey_Air_Survey) by Surrey County Council. The ground of the Sussex towns is painted from the laser scan and satellite colors, and contains modified [Copernicus Sentinel](https://dataspace.copernicus.eu) data 2022 and 2023. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). `tools/england` turns them into a town.
- Heights from [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) by Mapzen, with their [sources](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
- Characters and movement from [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), MIT.
- Search by [Photon](https://photon.komoot.io), with [Open-Meteo](https://open-meteo.com) and [Wikipedia](https://www.wikipedia.org) as backup.
