#!/usr/bin/env python3
"""Fetch and clean OpenStreetMap data for Blackout (downtown Memphis, Beale St -> Mississippi River).

Usage:
  python3 fetch_clean.py            # fetch from Overpass, then clean
  python3 fetch_clean.py --offline  # re-clean from map-data/raw/overpass_*.json

Requires: Python 3.8+, shapely >= 2.0 (pip install shapely / apt install python3-shapely).
Data (c) OpenStreetMap contributors, ODbL.
"""
import json, math, os, sys, hashlib, urllib.request, urllib.parse, collections
from shapely.geometry import Polygon, LineString, MultiLineString, GeometryCollection, box
from shapely.validation import make_valid

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")

# Final bbox (south, west, north, east). Adjusted from the suggested
# 35.138..35.145 / -90.062..-90.052: west edge moved to -90.0632 so the
# Mississippi riverbank (lon ~ -90.0626 at the south edge) is inside, east edge
# moved to -90.0510 to include South 2nd Street and S B.B. King Blvd (3rd St),
# south edge moved to 35.1378 to include the south side of Beale / MLK Ave.
BBOX = dict(south=35.1378, west=-90.0632, north=35.1450, east=-90.0510)
ORIGIN = dict(lat=round((BBOX["south"] + BBOX["north"]) / 2, 7),
              lon=round((BBOX["west"] + BBOX["east"]) / 2, 7))

M_PER_DEG_LAT = 111132.0
M_PER_DEG_LON = 111320.0 * math.cos(math.radians(ORIGIN["lat"]))
LEVEL_M = 3.5
SIMPLIFY_M = 0.75
MIN_AREA_M2 = 20.0
MIN_WIDTH_M = 1.5          # slivers: 2*area/perimeter below this
OVERLAP_FRAC = 0.30        # intersection / smaller area above this => overlap
DUP_IOU = 0.80

ENDPOINTS = ["https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter",
             "https://overpass.private.coffee/api/interpreter"]

def bb():
    return f'{BBOX["south"]},{BBOX["west"]},{BBOX["north"]},{BBOX["east"]}'

QUERIES = {
    "buildings": lambda: f'[out:json][timeout:120];\n(\n  way["building"]({bb()});\n  relation["building"]({bb()});\n  way["building:part"]({bb()});\n  relation["building:part"]({bb()});\n);\nout body geom;\n',
    "roads": lambda: f'[out:json][timeout:120];\nway["highway"]({bb()});\nout body geom;\n',
    "areas": lambda: f'[out:json][timeout:120];\n(\n  way["amenity"="parking"]({bb()});\n  way["leisure"]({bb()});\n  way["landuse"]({bb()});\n  way["natural"]({bb()});\n  node["natural"="tree"]({bb()});\n  way["barrier"]({bb()});\n  node["highway"="traffic_signals"]({bb()});\n);\nout body geom;\n',
}

def fetch():
    os.makedirs(RAW, exist_ok=True)
    for name, qf in QUERIES.items():
        q = qf()
        open(os.path.join(HERE, f"query_{name}.overpass"), "w").write(q)
        last = None
        for ep in ENDPOINTS:
            try:
                req = urllib.request.Request(ep, data=urllib.parse.urlencode({"data": q}).encode(),
                                             headers={"User-Agent": "blackout-map-fetch/1.0"})
                with urllib.request.urlopen(req, timeout=180) as r:
                    body = r.read()
                json.loads(body)
                open(os.path.join(RAW, f"overpass_{name}.json"), "wb").write(body)
                print(f"fetched {name} from {ep} ({len(body)} bytes)")
                break
            except Exception as e:
                last = e
                print(f"{ep} failed for {name}: {e}")
        else:
            raise SystemExit(f"all Overpass endpoints failed for {name}: {last}")

def to_xy(lat, lon):
    return ((lon - ORIGIN["lon"]) * M_PER_DEG_LON, -(lat - ORIGIN["lat"]) * M_PER_DEG_LAT)

def r2(v):
    return round(v, 2)

def parse_len(s):
    if s is None:
        return None
    s = str(s).strip().lower()
    try:
        if s.endswith("'") or "ft" in s or "feet" in s:
            num = s.replace("feet", "").replace("ft", "").replace("'", "").strip()
            return float(num) * 0.3048
        s = s.replace("m", "").strip()
        return float(s)
    except ValueError:
        return None

def parse_levels(s):
    try:
        return float(str(s).split(";")[0])
    except (TypeError, ValueError):
        return None

def default_levels(fid):
    h = int(hashlib.md5(fid.encode()).hexdigest()[:8], 16)
    return 2 + h % 5   # 2..6

def ring_xy(geom):
    return [to_xy(p["lat"], p["lon"]) for p in geom]

def stitch(segments):
    """Join member way segments into closed rings (list of point lists)."""
    segs = [list(s) for s in segments if len(s) >= 2]
    rings = []
    while segs:
        cur = segs.pop(0)
        changed = True
        while cur[0] != cur[-1] and changed:
            changed = False
            for i, s in enumerate(segs):
                if s[0] == cur[-1]:
                    cur += s[1:]
                elif s[-1] == cur[-1]:
                    cur += s[::-1][1:]
                elif s[-1] == cur[0]:
                    cur = s[:-1] + cur
                elif s[0] == cur[0]:
                    cur = s[::-1][:-1] + cur
                else:
                    continue
                segs.pop(i)
                changed = True
                break
        rings.append(cur)
    return rings

def key(p):
    return (round(p["lat"], 7), round(p["lon"], 7))

def build_candidates(data):
    cands = []
    skipped = collections.Counter()
    for e in data["elements"]:
        tags = e.get("tags", {})
        is_part = "building" not in tags and "building:part" in tags
        fid_base = f'{"r" if e["type"] == "relation" else "w"}{e["id"]}'
        polys = []  # (outer latlon list, [holes latlon lists])
        if e["type"] == "way":
            g = e.get("geometry") or []
            if len(g) < 4:
                skipped["too_few_points"] += 1
                continue
            polys.append((g, []))
        else:
            outers = [[key(p) for p in m.get("geometry", [])] for m in e["members"] if m.get("role") == "outer" and m.get("geometry")]
            inners = [[key(p) for p in m.get("geometry", [])] for m in e["members"] if m.get("role") == "inner" and m.get("geometry")]
            outers = stitch(outers)
            inners = [r for r in stitch(inners) if len(r) >= 4]
            for o in outers:
                if len(o) < 4 or o[0] != o[-1]:
                    skipped["unclosed_relation_ring"] += 1
                    continue
                op = Polygon([to_xy(*p) for p in o])
                holes = [h for h in inners if op.contains(Polygon([to_xy(*p) for p in h]).representative_point())]
                polys.append(([{"lat": a, "lon": b} for a, b in o], [[{"lat": a, "lon": b} for a, b in h] for h in holes]))
        for idx, (outer, holes) in enumerate(polys):
            fid = fid_base + (f"-{idx+1}" if len(polys) > 1 else "")
            poly = Polygon(ring_xy(outer), [ring_xy(h) for h in holes])
            if not poly.is_valid:
                fixed = make_valid(poly)
                parts = [g for g in getattr(fixed, "geoms", [fixed]) if isinstance(g, Polygon)]
                if not parts:
                    skipped["invalid"] += 1
                    continue
                poly = max(parts, key=lambda g: g.area)
            cands.append(dict(id=fid, osm_type=e["type"], osm_id=e["id"], tags=tags, is_part=is_part,
                              outer=outer, holes=holes, poly=poly))
    return cands, skipped

def geojson_buildings(cands):
    feats = []
    for c in cands:
        coords = [[[p["lon"], p["lat"]] for p in c["outer"]]] + [[[p["lon"], p["lat"]] for p in h] for h in c["holes"]]
        feats.append({"type": "Feature", "id": c["id"], "properties": dict(c["tags"], **{"@id": c["id"]}),
                      "geometry": {"type": "Polygon", "coordinates": coords}})
    return {"type": "FeatureCollection", "features": feats}

def geojson_roads(data):
    feats = []
    for e in data["elements"]:
        g = e.get("geometry") or []
        feats.append({"type": "Feature", "id": f'w{e["id"]}', "properties": dict(e.get("tags", {}), **{"@id": f'w{e["id"]}'}),
                      "geometry": {"type": "LineString", "coordinates": [[p["lon"], p["lat"]] for p in g]}})
    return {"type": "FeatureCollection", "features": feats}

def ntags(c):
    return len(c["tags"])

def better(a, b):
    """Return the candidate to KEEP when a and b overlap."""
    if a["is_part"] != b["is_part"]:
        return a if b["is_part"] else b
    aa, ab = a["poly"].area, b["poly"].area
    iou = a["poly"].intersection(b["poly"]).area / max(a["poly"].union(b["poly"]).area, 1e-9)
    if iou >= DUP_IOU:  # duplicate: prefer more tags, then larger
        if ntags(a) != ntags(b):
            return a if ntags(a) > ntags(b) else b
        return a if aa >= ab else b
    return a if aa >= ab else b   # partial overlap: keep larger

def clean_buildings(cands):
    stats = collections.Counter()
    keep = []
    for c in cands:
        p = c["poly"]
        if p.area < MIN_AREA_M2:
            stats["dropped_tiny_area"] += 1
            continue
        if 2 * p.area / p.length < MIN_WIDTH_M:
            stats["dropped_sliver"] += 1
            continue
        keep.append(c)
    # parts fully/mostly inside a real building outline are redundant detail
    outlines = [c for c in keep if not c["is_part"]]
    kept2 = []
    for c in keep:
        if c["is_part"]:
            inside = any(o["poly"].intersection(c["poly"]).area / c["poly"].area > OVERLAP_FRAC for o in outlines)
            if inside:
                stats["dropped_building_part_inside_outline"] += 1
                continue
        kept2.append(c)
    # overlap resolution, larger-first so the kept polygon is stable
    kept2.sort(key=lambda c: -c["poly"].area)
    final = []
    for c in kept2:
        drop = False
        for i, f in enumerate(final):
            if not f["poly"].intersects(c["poly"]):
                continue
            inter = f["poly"].intersection(c["poly"]).area
            small = min(f["poly"].area, c["poly"].area)
            if small > 0 and inter / small > OVERLAP_FRAC:
                k = better(f, c)
                if k is c:
                    final[i] = c
                    stats["dropped_overlap_replaced"] += 1
                else:
                    stats["dropped_overlap"] += 1
                drop = True
                break
        if not drop:
            final.append(c)
    return final, stats

def ring_latlon_from_xy(coords):
    out = []
    for x, z in coords:
        lon = ORIGIN["lon"] + x / M_PER_DEG_LON
        lat = ORIGIN["lat"] - z / M_PER_DEG_LAT
        out.append([round(lat, 7), round(lon, 7)])
    return out

def export_buildings(final):
    out = []
    src = collections.Counter()
    for c in sorted(final, key=lambda c: c["id"]):
        simp = c["poly"].simplify(SIMPLIFY_M, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon) or simp.area < MIN_AREA_M2:
            simp = c["poly"]
        tags = c["tags"]
        h = parse_len(tags.get("height"))
        lv = parse_levels(tags.get("building:levels"))
        if h is not None and h > 0:
            source = "height"
            levels = lv if lv else round(h / LEVEL_M, 1)
        elif lv is not None and lv > 0:
            source = "levels"
            levels = lv
            h = lv * LEVEL_M
        else:
            source = "default"
            levels = default_levels(c["id"])
            h = levels * LEVEL_M
        src[source] += 1
        cen = simp.centroid
        clat = ORIGIN["lat"] - cen.y / M_PER_DEG_LAT
        clon = ORIGIN["lon"] + cen.x / M_PER_DEG_LON
        fp = ring_latlon_from_xy(list(simp.exterior.coords))
        rec = {"id": c["id"]}
        if tags.get("name"):
            rec["name"] = tags["name"]
        btype = tags.get("building") if tags.get("building") not in (None, "yes") else None
        if btype:
            rec["type"] = btype
        elif c["is_part"]:
            rec["type"] = "building:part"
        rec.update({
            "centroid": {"lat": round(clat, 7), "lon": round(clon, 7)},
            "centroid_xz": [r2(cen.x), r2(cen.y)],
            "height_m": round(h, 1),
            "levels": levels,
            "height_source": source,
            "footprint": fp,
            "footprint_xz": [[r2(x), r2(z)] for x, z in simp.exterior.coords],
        })
        holes = [list(r.coords) for r in simp.interiors]
        if holes:
            rec["holes"] = [ring_latlon_from_xy(hh) for hh in holes]
            rec["holes_xz"] = [[[r2(x), r2(z)] for x, z in hh] for hh in holes]
        if tags.get("addr:street"):
            rec["street"] = (tags.get("addr:housenumber", "") + " " + tags["addr:street"]).strip()
        out.append(rec)
    return out, src

WIDTH = {"motorway": 16, "trunk": 14, "primary": 14, "secondary": 12, "tertiary": 10,
         "unclassified": 8, "residential": 8, "living_street": 6, "service": 4.5,
         "pedestrian": 8, "footway": 2.5, "cycleway": 2.5, "path": 2, "steps": 2,
         "track": 3, "platform": 3, "corridor": 2}
DRIVABLE = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street"}

def road_width(tags):
    w = parse_len(tags.get("width"))
    if w and 0.5 < w < 60:
        return round(w, 1), "width"
    hw = tags.get("highway")
    base = WIDTH.get(hw, 6)
    try:
        lanes = float(tags.get("lanes"))
        if hw in DRIVABLE and lanes > 0:
            return round(max(base * 0.6, lanes * 3.3 + 1.0), 1), "lanes"
    except (TypeError, ValueError):
        pass
    return base, "highway_default"

def export_roads(data):
    clip = box(BBOX["west"], BBOX["south"], BBOX["east"], BBOX["north"])
    out = []
    stats = collections.Counter()
    raw_pts = 0
    clean_pts = 0
    for e in data["elements"]:
        g = e.get("geometry") or []
        if len(g) < 2:
            stats["dropped_short"] += 1
            continue
        raw_pts += len(g)
        tags = e.get("tags", {})
        line = LineString([(p["lon"], p["lat"]) for p in g])
        clipped = line.intersection(clip)
        pieces = []
        if isinstance(clipped, LineString):
            pieces = [clipped]
        elif isinstance(clipped, (MultiLineString, GeometryCollection)):
            pieces = [p for p in clipped.geoms if isinstance(p, LineString)]
        if not pieces:
            stats["dropped_outside_bbox"] += 1
            continue
        if len(pieces) > 1 or not clipped.equals(line):
            stats["clipped_to_bbox"] += 1
        for i, pc in enumerate(pieces):
            # simplify in metric space
            xy = [to_xy(lat, lon) for lon, lat in pc.coords]
            s = LineString(xy).simplify(SIMPLIFY_M, preserve_topology=True)
            xys = list(s.coords)
            if LineString(xys).length < 1.0:
                stats["dropped_tiny_piece"] += 1
                continue
            clean_pts += len(xys)
            ll = ring_latlon_from_xy(xys)
            w, wsrc = road_width(tags)
            rid = f'w{e["id"]}' + (f"-{i+1}" if len(pieces) > 1 else "")
            rec = {"id": rid}
            if tags.get("name"):
                rec["name"] = tags["name"]
            rec["highway"] = tags.get("highway")
            rec["width_m"] = w
            rec["width_source"] = wsrc
            for k in ("lanes", "bridge", "tunnel", "layer", "surface", "footway", "service"):
                if k in tags:
                    rec[k] = tags[k]
            rec["length_m"] = round(s.length, 1)
            rec["points"] = ll
            rec["points_xz"] = [[r2(x), r2(z)] for x, z in xys]
            out.append(rec)
    stats["raw_points"] = raw_pts
    stats["clean_points"] = clean_pts
    return out, stats

def main():
    if "--offline" not in sys.argv:
        fetch()
    braw = json.load(open(os.path.join(RAW, "overpass_buildings.json")))
    rraw = json.load(open(os.path.join(RAW, "overpass_roads.json")))
    cands, skipped = build_candidates(braw)
    json.dump(geojson_buildings(cands), open(os.path.join(RAW, "buildings_raw.geojson"), "w"), indent=1)
    json.dump(geojson_roads(rraw), open(os.path.join(RAW, "roads_raw.geojson"), "w"), indent=1)
    final, bstats = clean_buildings(cands)
    buildings, hsrc = export_buildings(final)
    roads, rstats = export_roads(rraw)

    meta_common = {
        "source": "OpenStreetMap via Overpass API",
        "attribution": "© OpenStreetMap contributors",
        "license": "ODbL 1.0 (https://www.openstreetmap.org/copyright)",
        "osm_base_timestamp": braw.get("osm3s", {}).get("timestamp_osm_base"),
        "bbox": BBOX,
        "origin": ORIGIN,
        "local_axes": "x = meters east of origin, z = meters south of origin (north = -z), y = up; matches Three.js ground plane",
        "projection": "local equirectangular around origin",
    }
    bj = dict(meta_common, count=len(buildings), buildings=buildings)
    rj = dict(meta_common, count=len(roads), roads=roads)
    json.dump(bj, open(os.path.join(HERE, "buildings.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(rj, open(os.path.join(HERE, "roads.json"), "w"), indent=1, ensure_ascii=False)

    raw_b = len(braw["elements"])
    summary = {
        "bbox": BBOX, "origin": ORIGIN,
        "raw_building_elements": raw_b,
        "raw_building_ways": sum(1 for e in braw["elements"] if e["type"] == "way" and "building" in e.get("tags", {})),
        "raw_building_relations": sum(1 for e in braw["elements"] if e["type"] == "relation"),
        "raw_building_parts": sum(1 for e in braw["elements"] if "building" not in e.get("tags", {}) and "building:part" in e.get("tags", {})),
        "candidate_polygons": len(cands),
        "skipped": dict(skipped),
        "building_clean_stats": dict(bstats),
        "cleaned_buildings": len(buildings),
        "height_sources": dict(hsrc),
        "named_buildings": sum(1 for b in buildings if "name" in b),
        "raw_road_ways": len(rraw["elements"]),
        "cleaned_road_segments": len(roads),
        "named_roads": len({r["name"] for r in roads if "name" in r}),
        "road_stats": dict(rstats),
        "road_types": dict(collections.Counter(r["highway"] for r in roads).most_common()),
        "building_vertices_raw": sum(len(c["outer"]) for c in cands),
        "building_vertices_clean": sum(len(b["footprint"]) for b in buildings),
    }
    json.dump(summary, open(os.path.join(HERE, "clean_summary.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))

if __name__ == "__main__":
    main()
