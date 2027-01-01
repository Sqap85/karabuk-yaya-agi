"""Overpass yanıtından yalnızca analizde gerekli verileri sakla."""
import json
import sys

raw = json.load(sys.stdin)
if raw.get("remark"):
    raise ValueError(raw["remark"])
ways = [w for w in raw["elements"] if w["type"] == "way" and
        ("highway" in w.get("tags", {}) or w.get("tags", {}).get("leisure") == "park")]
ids = {i for w in ways for i in w["nodes"]}
nodes = [n for n in raw["elements"] if n["type"] == "node" and n["id"] in ids]
raw["elements"] = nodes + ways
for e in raw["elements"]:
    if "tags" in e:
        e["tags"] = {k:v for k,v in e["tags"].items()
                     if k in {"highway","name","access","foot","area","barrier","leisure"}}
json.dump(raw,sys.stdout,ensure_ascii=False)
