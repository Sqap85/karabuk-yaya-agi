"""Karabük pilot çalışması. Kayıtlı OSM kesitinden tüm analiz katmanlarını üretir."""
import json
from pathlib import Path
import networkx as nx
from pyproj import Transformer
from shapely.geometry import Point, Polygon, LineString, mapping, box, shape
from shapely import transform, unary_union

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "veri"
to_m = Transformer.from_crs(4326, 32636, always_xy=True).transform
to_ll = Transformer.from_crs(32636, 4326, always_xy=True).transform
START, TIP, STREET = 6446159351, 13906592468, 6446159319
NORTH, SOUTH, FORK = 2057881770, 13688158517, 2057717525
BAZAAR, BUS = 2057717496, 2057880855
PLACES = {START:"Hastane çevresi", BAZAAR:"Çarşı", BUS:"Otogar çevresi"}
FOCUS = {1442083300:"Onur Park", 1493860048:"Anneler Parkı", 375674482:"Millet Bahçesi"}
WALK = {"footway", "pedestrian", "path"}
ALLOWED = WALK | {"steps", "living_street", "path", "service", "residential",
                  "unclassified", "tertiary", "tertiary_link", "secondary", "primary"}
BLOCK = {"no", "private", "restricted", "customers"}
raw = json.loads((DATA / "osm.json").read_text())
assert not raw.get("remark"), raw.get("remark")
nodes = {n["id"]: n for n in raw["elements"] if n["type"] == "node"}
xy = {i: to_m(n["lon"], n["lat"]) for i, n in nodes.items()}
ways = [w for w in raw["elements"] if w["type"] == "way"]
layers = {k: [] for k in ("parklar", "yollar", "odaklar", "oneri", "rotalar", "park_ici", "gecisler", "kesimler")}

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
for n, ad in PLACES.items():
    assert not any(p.contains(Point(xy[n])) for p in parks.values())
    add("odaklar", Point(xy[n]), dugum=n, ad=ad)
green = unary_union(list(parks.values()))
g = nx.Graph()
window = transform(box(32.608, 41.190, 32.633, 41.213), to_m, interleaved=False)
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
        if not g.has_edge(a,b) or h in WALK:
            g.add_edge(a,b,m=m,road=w["id"],kind=h)

obstacles = json.loads((DATA/"engeller.geojson").read_text())
shapes = [transform(shape(o["geometry"]),to_m,interleaved=False) for o in obstacles["features"]]
# Ara düğümler planlama taslağıdır. Bu çizgiler hiçbir zaman mevcut grafa eklenmez.
drafts = {
    "P1":(TIP,[],STREET,"Onur Park çıkışı"),
    "P2":(NORTH,[(32.61885,41.20168),(32.61906,41.20135)],SOUTH,"Anneler Parkı geçişi"),
    "P3":(FORK,[(32.61847,41.19658),(32.61946,41.19655),(32.62044,41.19688),
                (32.62135,41.19705),(32.62249,41.19719),(32.62365,41.19719)],BUS,"Millet Bahçesi kolu")
}
sections={}
def segment(code,geom,start,end,name,kind):
    prop=dict(kod=code,bas=start,son=end,ad=name,tur=kind,uzunluk_m=round(geom.length,1))
    sections[code]=(geom,prop)
    add("kesimler",geom,**prop)
    if kind=="gecis":
        conflicts=sum(geom.intersects(o) for o in shapes)
        assert conflicts==0, (code,conflicts)
        add("oneri",geom,**prop,cakisma=int(conflicts),durum="Kavramsal öneri")
for code,(a,via,b,label) in drafts.items():
    segment(code,LineString([xy[a],*[to_m(*pt) for pt in via],xy[b]]),a,b,label,"gecis")

def shortest(a,b,graph=g):
    path=nx.dijkstra_path(graph,a,b,weight="m")
    geom=LineString([xy[n] for n in path])
    assert abs(geom.length-nx.path_weight(graph,path,"m"))<.001
    return geom

for code,a,b,name,kind in [
    ("A",START,TIP,"Hastane ve Onur Park","mevcut"),
    ("Y1",STREET,NORTH,"Fatih Caddesi ve Çağlayan Sokak","yesillendirme"),
    ("Y2",SOUTH,2057880941,"Göktürkler ve Necatibey caddeleri","yesillendirme"),
    ("E",2057880941,13688454228,"Merdiven ve kot farkı","kontrol"),
    ("Y3",13688454228,FORK,"Meydan yaklaşımı","yesillendirme"),
    ("C",FORK,BAZAAR,"Çarşı yaklaşımı","mevcut")]:
    segment(code,shortest(a,b),a,b,name,kind)

# Park içine ait uzunluk yalnız kayıtlı yaya yollarında veya yeni taslaklarda sayılır.
walk_lines = unary_union([LineString([xy[a],xy[b]]) for a,b,e in g.edges(data=True)
                          if e["kind"] in WALK and window.contains(Point(xy[a]))])
common=["A","P1","Y1","P2","Y2","E","Y3"]
for key,end,last in [("carsi",BAZAAR,"C"),("otogar",BUS,"P3")]:
    codes=common+[last]
    points=[xy[START]]
    for code in codes:
        line,_=sections[code]
        assert points[-1]==line.coords[0]
        points.extend(list(line.coords)[1:])
    plan=LineString(points)
    assert points[-1]==xy[end] and abs(sum(sections[k][0].length for k in codes)-plan.length)<.001
    base=shortest(START,end)
    for mode,route in [("mevcut",base),("plan",plan)]:
        assert route.is_simple and window.contains(route)
        active=codes if mode=="plan" else []
        planted=sum(sections[k][0].length for k in active if k.startswith("Y"))
        new=sum(sections[k][0].length for k in active if k.startswith("P"))
        interior=0
        for pid,ad in FOCUS.items():
            part=route.intersection(parks[pid])
            if part.length<.01:
                continue
            allowed=unary_union([walk_lines]+[sections[k][0] for k in active if k.startswith("P")])
            if part.difference(allowed.buffer(.001)).length>.01:
                continue
            assert part.geom_type=="LineString"
            ends=sorted([Point(part.coords[0]),Point(part.coords[-1])],key=route.project)
            assert ends[0].distance(ends[1])>1
            assert all(parks[pid].boundary.distance(pt)<.01 for pt in ends)
            interior+=part.length
            props=dict(hedef=key,tur=mode,park_id=pid,ad=ad)
            add("park_ici",part,**props,metre=round(part.length,1))
            for point,role in zip(ends,["Giriş","Çıkış"]):
                add("gecisler",point,**props,rol=role,sira_m=round(route.project(point),1))
        props=dict(hedef=key,tur=mode,bas=START,son=end,uzunluk_m=round(route.length,1),
                   fark_m=round(route.length-base.length,1),park_m=round(interior,1),
                   oran=round(100*interior/route.length,1),yeni_m=round(new,1),
                   yesil_aday_m=round(planted,1),kesimler=",".join(active))
        print(props)
        add("rotalar",route,**props)
no_steps=nx.subgraph_view(g,filter_edge=lambda a,b:g[a][b]["kind"]!="steps")
print("Anneler Parkı–ayrım, merdiven hariç",round(shortest(SOUTH,FORK,no_steps).length,1))
print("Parklar arası en küçük sınır mesafeleri", [round(parks[a].distance(parks[b])) for a,b in
       [(1442083300,1493860048),(1493860048,375674482)]])
bundle={"tarih":raw["osm3s"]["timestamp_osm_base"][:10],"engeller":obstacles}
for k,features in layers.items():
    bundle[k]=dict(type="FeatureCollection",features=features)
    (DATA/(k+".geojson")).write_text(json.dumps(bundle[k],ensure_ascii=False))
(ROOT/"katmanlar.js").write_text("window.CBS="+json.dumps(bundle,ensure_ascii=False)+";\n")
