"""İkinci Overpass kesitini etiketsiz geometri ve sınıf bilgisine indirir."""
import json
import sys
from shapely.geometry import Polygon, LineString, mapping

raw=json.load(sys.stdin)
assert not raw.get("remark")
pts={e["id"]:(e["lon"],e["lat"]) for e in raw["elements"] if e["type"]=="node"}
features=[]
for w in raw["elements"]:
    if w["type"]!="way":
        continue
    kind=next(k for k in ("building","barrier","railway","waterway","natural") if k in w["tags"])
    coords=[pts[i] for i in w["nodes"]]
    geom=Polygon(coords).buffer(0) if len(coords)>3 and coords[0]==coords[-1] else LineString(coords)
    if not geom.is_empty:
        features.append(dict(type="Feature",properties=dict(osm_id=w["id"],sinif=kind),
                             geometry=mapping(geom)))
json.dump(dict(type="FeatureCollection",features=features,tarih=raw["osm3s"]["timestamp_osm_base"]),sys.stdout)
