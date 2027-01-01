"""Karabük pilot çalışması. Kayıtlı OSM kesitinden tüm analiz katmanlarını üretir."""
import json
from pathlib import Path
import networkx as nx
from pyproj import Transformer
from shapely.geometry import Point, Polygon, LineString, mapping, box
from shapely import transform, unary_union

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "veri"
to_m = Transformer.from_crs(4326, 32636, always_xy=True).transform
to_ll = Transformer.from_crs(32636, 4326, always_xy=True).transform
START, STREET = 13906592468, 6446159319
TARGETS = {"anneler": 13688158519, "millet": 6446590491}
PARKS = {1442083300: START, 1493860048: TARGETS["anneler"], 375674482: TARGETS["millet"]}
WALK = {"footway", "pedestrian"}
ALLOWED = WALK | {"steps", "living_street", "path", "service", "residential",
                  "unclassified", "tertiary", "tertiary_link", "secondary", "primary"}
BLOCK = {"no", "private", "restricted", "customers"}
raw = json.loads((DATA / "osm.json").read_text())
assert not raw.get("remark"), raw.get("remark")
nodes = {n["id"]: n for n in raw["elements"] if n["type"] == "node"}
xy = {i: to_m(n["lon"], n["lat"]) for i, n in nodes.items()}
ways = [w for w in raw["elements"] if w["type"] == "way"]
layers = {k: [] for k in ("parklar", "yollar", "odaklar", "oneri", "rotalar", "tampon")}

def add(layer, geom, **props):
    assert geom.is_valid and not geom.is_empty
    layers[layer].append(dict(type="Feature", properties=props,
                              geometry=mapping(transform(geom, to_ll, interleaved=False))))

def permitted(t):
    return t.get("foot", t.get("access")) not in BLOCK and "barrier" not in t

parks = {}
for w in ways:
    t = w.get("tags", {})
    ids = w["nodes"]
    if t.get("leisure") != "park" or not permitted(t) or ids[0] != ids[-1]:
        continue
    p = Polygon([xy[i] for i in ids])
    parks[w["id"]] = p
    add("parklar", p, osm_id=w["id"], ad=t.get("name", "İsimsiz park"), alan_m2=round(p.area))
    if w["id"] in PARKS:
        n = PARKS[w["id"]]
        assert p.distance(Point(xy[n])) < 10
        add("odaklar", Point(xy[n]), dugum=n, park_id=w["id"], ad=t["name"],
            uzaklik_m=round(p.distance(Point(xy[n])), 1))
green = unary_union(list(parks.values()))
zone = green.buffer(50)
zone100 = green.buffer(100)
add("tampon", zone, mesafe_m=50)
g = nx.Graph()
# Ağ tüm sorgudan, yalnız görselleştirme için yol katmanı pilot çevresinden.
window = transform(box(32.602, 41.190, 32.639, 41.214), to_m, interleaved=False)
for w in ways:
    t = w.get("tags", {})
    h = t.get("highway")
    if not h or len(w["nodes"]) < 2:
        continue
    ok = h in ALLOWED and permitted(t) and t.get("area") != "yes"
    ids = w["nodes"]
    geom = LineString([xy[i] for i in ids])
    if geom.intersects(window):
        add("yollar", geom, osm_id=w["id"], ad=t.get("name", ""), sinif=h,
            aday=ok, yaya=h in WALK | {"steps", "path"})
    if not ok:
        continue
    for a, b in zip(ids, ids[1:]):
        if xy[a] == xy[b] or not all(permitted(nodes[i].get("tags", {})) for i in (a,b)):
            continue
        seg = LineString([xy[a], xy[b]])
        m = seg.length
        near = seg.intersection(zone).length
        cost = (m - .45 * near) * (.8 if h in WALK else 1)
        if not g.has_edge(a, b) or g[a][b]["cost"] > cost:
            g.add_edge(a, b, m=m, cost=cost, road=w["id"])

# Tek, elle seçilmiş sınama. İki nokta arasında gerçek geçiş varsayılmaz.
gap = LineString([xy[START], xy[STREET]])
assert g.degree(START) == 1 and not g.has_edge(START, STREET) and gap.length < 15
assert any(e["road"] == 687627594 for e in g[STREET].values())
detour = nx.shortest_path_length(g, START, STREET, weight="m")
trial = g.copy()
trial.add_edge(START, STREET, m=gap.length, road="P1")
add("oneri", gap, kod="P1", bas=START, son=STREET, uzunluk_m=round(gap.length, 2),
    ag_m=round(detour, 2), durum="Varsayım • saha kontrolü gerekli")
print("Park / düğüm / kenar", len(parks), len(g), g.size(), "P1", gap.length, detour)

for key, end in TARGETS.items():
    for mode, graph, weight in [("kisa", g, "m"), ("yesil", g, "cost"), ("oneri", trial, "m")]:
        path = nx.dijkstra_path(graph, START, end, weight=weight)
        route = LineString([xy[i] for i in path])
        length = route.length
        assert abs(length - nx.path_weight(graph, path, "m")) < .001
        assert length >= Point(xy[START]).distance(Point(xy[end])) - .001
        assert all(window.contains(Point(xy[n])) for n in path)
        if mode == "kisa":
            baseline = length
        if mode == "oneri":
            assert length <= baseline + .001
        if mode == "yesil":
            assert length >= baseline - .001
        near = route.intersection(zone).length
        near100 = route.intersection(zone100).length
        assert 0 <= near <= near100 + 1e-5 <= length + .001
        props = dict(hedef=key, tur=mode, bas=START, son=end, uzunluk_m=round(length, 1),
                     yakin_m=round(near, 1), oran=round(100*near/length, 1),
                     oran100=round(100*near100/length, 1), fark_m=round(length-baseline, 1),
                     p1=STREET in path and path[1] == STREET)
        print(props)
        add("rotalar", route, **props)

bundle = {"tarih": raw["osm3s"]["timestamp_osm_base"][:10]}
for k, features in layers.items():
    bundle[k] = dict(type="FeatureCollection", features=features)
    (DATA / (k+".geojson")).write_text(json.dumps(bundle[k], ensure_ascii=False))
# file:// üzerinden de çalışması için katmanların tarayıcı kopyası.
(ROOT/"katmanlar.js").write_text("window.CBS="+json.dumps(bundle, ensure_ascii=False)+";\n")
