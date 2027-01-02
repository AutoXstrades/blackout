# Blackout — downtown Memphis map data (OpenStreetMap)

Real building footprints and roads for the Beale Street → Mississippi River corridor in downtown Memphis, cleaned for use in the Blackout Three.js survival game.

**© OpenStreetMap contributors.** Data is © OpenStreetMap contributors, available under the Open Database License (ODbL) 1.0: https://www.openstreetmap.org/copyright

## Bounding box

| edge | value |
|---|---|
| south | 35.1378 |
| west | -90.0632 |
| north | 35.1450 |
| east | -90.0510 |

About 800 m north–south by 1,110 m east–west.

The suggested box (lat 35.138..35.145, lon -90.062..-90.052) was checked against OSM and adjusted:

- **West:** at the south edge of the area the Mississippi riverbank is at about lon -90.0626, so -90.062 would have cut the river off there. Moved to -90.0632 so the bank and a strip of river are inside along the whole west side. Riverside Drive and the west end of Beale (Beale meets Riverside at about -90.0580) are inside.
- **East:** -90.052 includes South 2nd Street (about -90.0535 at Beale) but cuts off South B. B. King Boulevard (about -90.0518), the next street east and the east end of the Beale Street entertainment strip. Moved to -90.0510. (OSM has no street named "3rd Street" in this area.)
- **South:** moved from 35.138 to 35.1378 to include the south side of Beale Street and Dr. Martin Luther King Jr Avenue.

**Local origin:** lat 35.1414, lon -90.0571 (bbox center). Local coordinates are meters: **x = east**, **z = south** (north is -z), y = up, which matches the Three.js ground plane. Projection is a local equirectangular approximation (111,320·cos(lat) m per degree lon, 111,132 m per degree lat).

## Files

| file | contents |
|---|---|
| `buildings.json` | Cleaned buildings: `{id, name?, type?, street?, centroid{lat,lon}, centroid_xz[x,z], height_m, levels, height_source, footprint[[lat,lon],...], footprint_xz[[x,z],...], holes?, holes_xz?}` plus a metadata header (bbox, origin, axes, attribution). `id` is `w<osm way id>` / `r<osm relation id>` (`-n` suffix if a relation has several outer rings). |
| `roads.json` | Cleaned roads: `{id, name?, highway, width_m, width_source, lanes?, bridge?, tunnel?, layer?, length_m, points[[lat,lon],...], points_xz[[x,z],...]}` plus the same metadata header. |
| `preview.html` | Self-contained Three.js r128 (CDN) preview with the data embedded, so it opens directly from `file://`. Gray extruded buildings, dark flat road strips, orbit/pan/zoom with mouse or touch, toggles for footways and street names, hover/tap a building for its name and height. |
| `preview_template.html` | Template used to build `preview.html`. |
| `fetch_clean.py` | Fetches from Overpass and cleans the data. `--offline` re-cleans from `raw/`. |
| `build_preview.py` | Embeds the two JSON files into `preview.html`. |
| `clean_summary.json` | Counts from the last cleaning run. |
| `raw/overpass_buildings.json`, `raw/overpass_roads.json` | Raw Overpass JSON responses. |
| `raw/buildings_raw.geojson`, `raw/roads_raw.geojson` | Raw data converted to GeoJSON (before cleaning). |
| `query_buildings.overpass`, `query_roads.overpass` | The Overpass QL queries. |

## Counts

| | raw | cleaned |
|---|---|---|
| buildings | 254 elements (244 `building=*` ways, 3 `building` multipolygon relations → 4 outer rings, 7 `building:part` ways) → 255 polygons | **245** |
| roads (`highway=*` ways) | 614 ways, 3,046 points | **613** segments, 1,766 points |

Buildings removed: 7 `building:part` polygons that sit inside a building outline (Peabody, DoubleTree, Chisca, Hyatt Centric, Mobility Center), 3 tiny footprints under 20 m². No overlapping or duplicate building outlines were found among the `building=*` polygons. Building vertices: 2,109 → 1,729 after Douglas-Peucker simplification (0.75 m).

Road segments by type: footway 348, service 111, tertiary 33, secondary 30, primary 23, residential 20, steps 19, cycleway 15, pedestrian 9, platform 4, path 1. 84 ways were clipped to the bbox; 5 pieces shorter than 1 m after clipping were dropped.

Heights: 5 from `height`, 70 from `building:levels` × 3.5 m, 170 filled with a deterministic default of 2–6 levels (hash of the building id) × 3.5 m. 121 buildings are named. Tallest: One Commerce Square (123 m), First Tennessee Bank Building (101.2 m), Exchange Building (80 m).

## Cleaning steps

1. Fetch `building=*` ways and relations, `building:part` ways and relations, and `highway=*` ways from Overpass (overpass-api.de, with kumi.systems and private.coffee as fallbacks).
2. Assemble multipolygon relations into rings (outer rings stitched from member ways, inner rings kept as holes). Fix invalid polygons with `make_valid`.
3. Project to local meters around the origin.
4. Drop footprints under 20 m² and slivers (2·area/perimeter under 1.5 m).
5. Drop `building:part` polygons that overlap a `building=*` outline by more than 30% of the part's area.
6. Resolve overlaps: if the intersection covers more than 30% of the smaller polygon, drop one. Near-duplicates (IoU ≥ 0.8) keep the one with more tags, otherwise the larger; partial overlaps keep the larger.
7. Simplify with Douglas-Peucker, 0.75 m tolerance, topology preserved.
8. Heights: `height` tag (feet converted), else `building:levels` × 3.5 m, else default 2–6 levels from a hash of the id.
9. Roads: clip to the bbox, simplify at 0.75 m, estimate width from `width`, else `lanes` × 3.3 m + 1 m for drivable roads, else a default by highway type (primary 14, secondary 12, tertiary 10, residential 8, pedestrian 8, service 4.5, footway/cycleway 2.5, steps 2).

## Regenerate

```bash
cd map-data
python3 fetch_clean.py        # fetch + clean (needs shapely >= 2: pip install shapely)
python3 build_preview.py      # rebuild preview.html with embedded data
```

## Preview

Open `map-data/preview.html` in any desktop or mobile browser. Three.js loads from a CDN, so it needs internet the first time; the map data itself is embedded.

## Caveats

- Heights for 170 of 245 buildings are defaults, not real heights. Some tagged values look low, e.g. The Peabody Memphis is tagged `building:levels=2` for its main outline (a 12-level `building:part` sits on top of it and was dropped as part detail).
- Buildings that cross the bbox edge are kept whole, so a few extend past the box (e.g. FedExForum on the east edge). Roads are clipped to the box.
- Most "road" segments are footways, alleys and service roads; filter on `highway` for drivable streets.
- Bridges (Hernando de Soto bridge is outside this box; pedestrian bridges and skywalks are tagged `bridge`) are drawn flat like other roads.
