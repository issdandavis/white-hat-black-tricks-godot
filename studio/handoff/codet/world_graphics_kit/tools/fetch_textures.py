"""Download the CC0 Poly Haven PBR sets the kit uses (1K jpg: diff, nor_gl, rough) into ../textures/src/<id>/.
Poly Haven assets are CC0 (polyhaven.com/license). usage: python3 fetch_textures.py"""
import json, os, urllib.request
IDS = ["gravel_floor_02", "stony_dirt_path", "forest_floor", "rock_pitted_mossy", "brown_mud_leaves_01", "pine_bark", "bark_willow",
       "weathered_planks", "mossy_rock", "forest_leaves_02"]
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "textures", "src")
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "whbt-graphy2/1.0"}), timeout=60).read()
log = {}
for i in IDS:
    d = os.path.join(OUT, i); os.makedirs(d, exist_ok=True)
    try:
        files = json.loads(get(f"https://api.polyhaven.com/files/{i}"))
        info = json.loads(get(f"https://api.polyhaven.com/info/{i}"))
    except Exception as e:
        print("FAIL", i, e); continue
    got = []
    for key, name in (("Diffuse", "diff"), ("nor_gl", "nor_gl"), ("Rough", "rough")):
        m = files.get(key) or files.get(key.lower())
        if not m: continue
        u = m["1k"]["jpg"]["url"]; p = os.path.join(d, f"{i}_{name}_1k.jpg")
        if not os.path.exists(p): open(p, "wb").write(get(u))
        got.append(os.path.basename(p))
    log[i] = {"name": info["name"], "authors": list(info["authors"].keys()), "url": f"https://polyhaven.com/a/{i}", "license": "CC0", "files": got,
              "dimensions_mm": info.get("dimensions")}
    print("OK", i, got)
json.dump(log, open(os.path.join(OUT, "SOURCES.json"), "w"), indent=1)
