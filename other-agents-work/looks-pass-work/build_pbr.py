# Build tiered PBR texture pack (CC0 Poly Haven) for godot_slice/assets/materials/pbr/
import json, pathlib
from PIL import Image
import numpy as np
A = pathlib.Path("/workspace/college-hacker-game/art-work")
DL = pathlib.Path("/workspace/looks-pass-work/dl")
OUT = pathlib.Path("/workspace/looks-pass-work/pbr")
HERO = ["asphalt_02", "concrete_pavement", "leafy_grass", "white_stucco_02", "red_brick_03", "wood_floor_worn", "grass_path_3"]
REST = ["white_plaster_02", "concrete_floor_worn_001", "rectangular_parquet", "wooden_planks", "roof_tiles_14", "roof_slates_03",
        "dirty_carpet", "dry_mud_field_001", "withered_grass", "worn_corrugated_iron", "concrete_floor_damaged_01"]
def src(id, m):
    for p in [A / "city/textures_2k" / id / f"{id}_{m}_2k.jpg", DL / f"{id}_{m}_2k.jpg", A / "materials/harbor_end" / id / f"{id}_{m}_1k.jpg"]:
        if p.exists():
            return p
    raise SystemExit(f"missing {id} {m}")
meta = {}
for id in HERO + REST:
    d = OUT / id; d.mkdir(parents=True, exist_ok=True)
    for m, short in [("diff", "diff"), ("nor_gl", "nor"), ("rough", "rough")]:
        im = Image.open(src(id, m)).convert("L" if m == "rough" else "RGB")
        sizes = {"512": 512, "1k": 1024}
        if id in HERO and im.width >= 2048:
            sizes["2k"] = 2048
        for tag, s in sizes.items():
            r = im if im.width == s else im.resize((s, s), Image.LANCZOS)
            r.save(d / f"{id}_{short}_{tag}.jpg", quality=90)
        if m == "diff":
            a = np.asarray(im.resize((256, 256)), dtype=np.float64) / 255.0
            lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
            meta[id] = {"mean_lin": [round(float(x), 5) for x in lin.reshape(-1, 3).mean(0)], "hero": id in HERO,
                        "src": str(src(id, m)).replace("/workspace/college-hacker-game/", "").replace("/workspace/looks-pass-work/dl/", "dl.polyhaven.org 2k: ")}
    j = A / "materials/harbor_end" / id / f"{id}.json"
    if j.exists():
        info = json.load(open(j)); meta[id]["authors"] = info["authors"]; meta[id]["url"] = info["url"]
    else:
        meta[id]["url"] = f"https://polyhaven.com/a/{id}"
json.dump(meta, open(OUT / "pbr_sets.json", "w"), indent=1)
print(len(meta), "sets")
