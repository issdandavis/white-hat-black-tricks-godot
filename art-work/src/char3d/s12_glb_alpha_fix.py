"""Post-fix the exported jules.glb: hair cards and brow strands use alpha-clip (MASK) instead of alpha blend, and the skin normal map gets scale 2,
so Godot draws them depth-sorted-free and without needing TAA. usage: python3 s12_glb_alpha_fix.py path/to/jules.glb"""
import json, struct, sys
p = sys.argv[1]; b = bytearray(open(p, "rb").read())
n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); rest = b[20 + n:]
for m in j["materials"]:
    if m["name"].endswith("_HairCards") or m["name"].endswith("_BrowStrands"):
        m["alphaMode"] = "MASK"; m["alphaCutoff"] = 0.22 if "Brow" in m["name"] else 0.42; m["doubleSided"] = True; print("MASK", m["name"])
    # Dec 5: the soft brow base card was only 55 % opaque (read pale in Godot) and the lash bands were 40-50 % opaque dark sheets (read as heavy rings at distance)
    if m["name"].endswith("_Brows") and "pbrMetallicRoughness" in m: m["pbrMetallicRoughness"].setdefault("baseColorFactor", [1.0, 1.0, 1.0, 1.0])[3] = 0.85; print("BROWS alpha 0.85", m["name"])
    if m["name"].endswith("_Lashes") and "pbrMetallicRoughness" in m: m["pbrMetallicRoughness"].setdefault("baseColorFactor", [1.0, 1.0, 1.0, 1.0])[3] = 0.22; print("LASHES alpha 0.22", m["name"])
    # Dec 9 (Gus*): the mustache is a single sheet like the brows; draw both sides
    if "_Mustache" in m["name"]: m["doubleSided"] = True; print("DOUBLE", m["name"])
    # the 2K body bake spreads the whole body over one atlas, so pores come out soft: push the skin normal 2x
    if (m["name"].endswith("_Skin_GLB") or m["name"].endswith("_Face_GLB")) and "normalTexture" in m:
        m["normalTexture"]["scale"] = 1.5 if m["name"].endswith("_Face_GLB") else 2.0; print("NORMAL scale", m["name"], m["normalTexture"]["scale"])
s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * ((4 - len(s) % 4) % 4)
out = b[:12] + struct.pack("<I", len(s)) + b"JSON" + s + rest
out[8:12] = struct.pack("<I", len(out)); open(p, "wb").write(out); print("OK", len(out))
