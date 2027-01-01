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
TIP, STREET = 13906592468, 6446159319
CASES = {
    "kampus": (5362110690, 9122951268, "Batı yaya yolu", "Doğu servis yolu"),
    "onur": (6446159351, 6446159299, "Hastane çevresi", "Nilüfer Sokak"),
}
FOCUS = {555822421: "Batı parkı", 555822428: "Doğu parkı", 1442083300: "Onur Park"}
WALK = {"footway", "pedestrian", "path"}
ALLOWED = WALK | {"steps", "living_street", "path", "service", "residential",
                  "unclassified", "tertiary", "tertiary_link", "secondary", "primary"}
BLOCK = {"no", "private", "restricted", "customers"}
raw = json.loads((DATA / "osm.json").read_text())
assert not raw.get("remark"), raw.get("remark")
nodes = {n["id"]: n for n in raw["elements"] if n["type"] == "node"}
xy = {i: to_m(n["lon"], n["lat"]) for i, n in nodes.items()}
ways = [w for w in raw["elements"] if w["type"] == "way"]
layers = {k: [] for k in ("parklar", "yollar", "odaklar", "oneri", "rotalar", "park_ici", "gecisler")}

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
for case, (start, end, a, b) in CASES.items():
    for n, ad, role in [(start, a, "A"), (end, b, "B")]:
        assert not any(p.covers(Point(xy[n])) for p in parks.values())
        add("odaklar", Point(xy[n]), dugum=n, ad=ad, rol=role, hedef=case)
green = unary_union(list(parks.values()))
g = nx.Graph()
window = transform(box(32.602, 41.190, 32.668, 41.216), to_m, interleaved=False)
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
        # Sadece parkın içinde kalan yaya yolu ve patika parçasını ödüllendir.
        inside = seg.intersection(green).difference(green.boundary).length if h in WALK else 0
        cost = m - .65 * inside
        if not g.has_edge(a, b) or g[a][b]["cost"] > cost:
            g.add_edge(a, b, m=m, cost=cost, road=w["id"], inside=inside)

gap = LineString([xy[TIP], xy[STREET]])
assert g.degree(TIP) == 1 and not g.has_edge(TIP, STREET) and gap.length < 15
assert any(e["road"] == 687627594 for e in g[STREET].values())
detour = nx.shortest_path_length(g, TIP, STREET, weight="m")
trial = g.copy()
trial.add_edge(TIP, STREET, m=gap.length, cost=gap.length, inside=0, road="P1")
add("oneri", gap, kod="P1", bas=TIP, son=STREET, uzunluk_m=round(gap.length, 2),
    ag_m=round(detour, 2), durum="Varsayım • saha kontrolü gerekli")

for case, (start, end, _, _) in CASES.items():
    current = nx.dijkstra_path(g, start, end, weight="cost")
    if case == "onur":
        assert nx.path_weight(g, current, "inside") < .01
    alternatives = [("kisa", g, "m"), ("yesil", g, "cost") if case == "kampus"
                    else ("oneri", trial, "cost")]
    for mode, graph, weight in alternatives:
        path = nx.dijkstra_path(graph, start, end, weight=weight)
        route = LineString([xy[i] for i in path])
        length = route.length
        assert route.is_simple and window.contains(route)
        assert abs(length - nx.path_weight(graph, path, "m")) < .001
        uses_p1 = any(graph[a][b]["road"] == "P1" for a,b in zip(path, path[1:]))
        assert uses_p1 == (mode == "oneri")
        if mode == "kisa":
            baseline = length
        # Bu iki örnekte tüm park kesişimlerinin yaya çizgisi olduğunu ayrıca doğrula.
        inside = nx.path_weight(graph, path, "inside")
        assert abs(inside - route.intersection(green).length) < .01
        count = 0
        for pid, park in parks.items():
            part = route.intersection(park)
            if part.length < .01:
                continue
            assert part.geom_type == "LineString" and pid in FOCUS
            endpoints = sorted([Point(part.coords[0]), Point(part.coords[-1])],key=route.project)
            assert endpoints[0].distance(endpoints[1]) > 1
            assert all(park.boundary.distance(pt) < .01 for pt in endpoints)
            attrs = dict(hedef=case, tur=mode, park_id=pid, ad=FOCUS[pid])
            add("park_ici", part, **attrs, metre=round(part.length,1))
            for pt, role in zip(endpoints, ["Giriş","Çıkış"]):
                add("gecisler", pt, **attrs, rol=role, sira_m=round(route.project(pt),1))
            count += 1
        assert count == {"kisa":0, "yesil":2, "oneri":1}[mode]
        props = dict(hedef=case, tur=mode, bas=start, son=end, uzunluk_m=round(length,1),
                     park_m=round(inside,1), oran=round(100*inside/length,1),
                     fark_m=round(length-baseline,1), park_sayisi=count, p1=uses_p1)
        print(props)
        add("rotalar", route, **props)

bundle = {"tarih": raw["osm3s"]["timestamp_osm_base"][:10]}
for k, features in layers.items():
    bundle[k] = dict(type="FeatureCollection", features=features)
    (DATA / (k+".geojson")).write_text(json.dumps(bundle[k], ensure_ascii=False))
# file:// üzerinden de çalışması için katmanların tarayıcı kopyası.
(ROOT/"katmanlar.js").write_text("window.CBS="+json.dumps(bundle, ensure_ascii=False)+";\n")
