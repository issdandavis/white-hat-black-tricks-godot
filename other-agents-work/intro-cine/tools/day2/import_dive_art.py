#!/usr/bin/env python3
"""Bring Graphy 2's Dive art (art-work/dive/) into the game with shared materials.

Each glb embeds its own 2K textures, so ten kit pieces would load bronze_albedo_2k ten times.
This writes a copy of every glb with the images stripped (geometry, skins, clips, material
names and factors kept), records which texture each material used in data/dive_materials.json,
and copies the 1K textures once to assets/dive/textures/. scripts/dive_env_lampwell.gd then
builds ONE StandardMaterial3D per material name and shares it across every piece and enemy.
"""
import json, struct, os, shutil, glob, re
ART = "../art-work/dive"
OUT = "assets/dive"
def read(p):
    b = open(p, "rb").read()
    jl = struct.unpack_from("<I", b, 12)[0]
    j = json.loads(b[20:20 + jl])
    off = 20 + jl
    bl = struct.unpack_from("<I", b, off)[0]
    return j, b[off + 8: off + 8 + bl]
def write(p, j, binb):
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    binb += b"\0" * ((4 - len(binb) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(binb)
    with open(p, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON")); f.write(js)
        f.write(struct.pack("<I4s", len(binb), b"BIN\0")); f.write(binb)
mats = {}
os.makedirs(OUT + "/textures", exist_ok=True)
os.makedirs(OUT + "/shaders", exist_ok=True)
for sub in ["lampwell", "enemies"]:
    os.makedirs(f"{OUT}/{sub}", exist_ok=True)
    for p in sorted(glob.glob(f"{ART}/{sub}/*.glb")):
        j, binb = read(p)
        imgname = lambda ti: j["images"][j["textures"][ti]["source"]].get("name", "")
        for m in j.get("materials", []):
            rec = mats.setdefault(m["name"], {})
            pbr = m.get("pbrMetallicRoughness", {})
            if "baseColorTexture" in pbr: rec["albedo"] = re.sub(r"_2k$", "", imgname(pbr.pop("baseColorTexture")["index"]))
            if "metallicRoughnessTexture" in pbr: rec["orm"] = re.sub(r"_2k$", "", imgname(pbr.pop("metallicRoughnessTexture")["index"]))
            if "occlusionTexture" in m: m.pop("occlusionTexture")
            if "normalTexture" in m: rec["normal"] = re.sub(r"_2k$", "", imgname(m.pop("normalTexture")["index"]))
            if "emissiveTexture" in m: m.pop("emissiveTexture")
            rec.setdefault("factor", pbr.get("baseColorFactor", [1, 1, 1, 1]))
            rec.setdefault("metallic", pbr.get("metallicFactor", 1.0))
            rec.setdefault("roughness", pbr.get("roughnessFactor", 1.0))
            if "emissiveFactor" in m: rec.setdefault("emissive", m["emissiveFactor"])
            if m.get("alphaMode") == "BLEND": rec["blend"] = True
            for ext in ["extensions"]:
                if ext in m and "KHR_materials_emissive_strength" in m[ext]:
                    rec["emissive_strength"] = m[ext]["KHR_materials_emissive_strength"]["emissiveStrength"]
        for k in ["images", "textures", "samplers"]:
            j.pop(k, None)
        # compact the BIN: keep only buffer views that accessors (or sparse) use
        used = sorted({a["bufferView"] for a in j["accessors"] if "bufferView" in a} |
                      {a["sparse"][x]["bufferView"] for a in j["accessors"] if "sparse" in a for x in ("indices", "values")})
        remap = {}; nb = bytearray(); views = []
        for old in used:
            bv = dict(j["bufferViews"][old])
            data = binb[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
            while len(nb) % 4: nb.append(0)
            bv["byteOffset"] = len(nb); bv["buffer"] = 0
            nb += data
            remap[old] = len(views); views.append(bv)
        for a in j["accessors"]:
            if "bufferView" in a: a["bufferView"] = remap[a["bufferView"]]
            if "sparse" in a:
                for x in ("indices", "values"): a["sparse"][x]["bufferView"] = remap[a["sparse"][x]["bufferView"]]
        j["bufferViews"] = views
        j["buffers"] = [{"byteLength": len(nb)}]
        dst = f"{OUT}/{sub}/{os.path.basename(p)}"
        write(dst, j, bytes(nb))
        print(f"{os.path.basename(p)}: {os.path.getsize(p)//1024} KB -> {os.path.getsize(dst)//1024} KB")
need = set()
for rec in mats.values():
    for k in ("albedo", "orm", "normal"):
        if k in rec: need.add(rec[k])
for t in sorted(need):
    src = None
    for sub in ["lampwell", "enemies"]:
        c = f"{ART}/{sub}/textures/{t}_1k.jpg"
        if os.path.exists(c): src = c; break
    if src: shutil.copy(src, f"{OUT}/textures/{t}_1k.jpg")
    else: print("MISSING 1k", t)
for s in glob.glob(f"{ART}/lampwell/shaders/*.gdshader"):
    shutil.copy(s, f"{OUT}/shaders/")
shutil.copy(f"{ART}/enemies/enemy_stats.json", f"{OUT}/enemies/enemy_stats.json")
json.dump({"source": "art-work/dive (Graphy 2), shared by tools/day2/import_dive_art.py", "materials": mats}, open("data/dive_materials.json", "w"), indent=1)
print(len(mats), "materials,", len(need), "textures")
