#!/usr/bin/env python3
"""Bake Graphy 2's jules_meter_* clips (art-work/characters/3d/jules.glb) into additive
per-bone rotations for scripts/meter_pose.gd. Output: data/jules_meter_poses.json.
Delta for clip C on bone B = inverse(neutral[B]) * C[B] (local space, last key)."""
import json, struct, sys, math
SRC = sys.argv[1] if len(sys.argv) > 1 else "../art-work/characters/3d/jules.glb"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data/jules_meter_poses.json"
b = open(SRC, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
j = json.loads(b[20:20 + jl])
bin_off = 20 + jl + 8
CT = {5126: ("f", 4)}
NC = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}
def acc(i):
    a = j["accessors"][i]; bv = j["bufferViews"][a["bufferView"]]
    fmt, sz = CT[a["componentType"]]; n = NC[a["type"]]
    off = bin_off + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", sz * n)
    return [struct.unpack_from("<" + fmt * n, b, off + k * stride) for k in range(a["count"])]
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz)
def qinv(q): return (-q[0], -q[1], -q[2], q[3])
clips = {}
for an in j["animations"]:
    if not an["name"].startswith("jules_meter_"):
        continue
    rot = {}
    for ch in an["channels"]:
        if ch["target"].get("path") != "rotation":
            continue
        name = j["nodes"][ch["target"]["node"]]["name"]
        s = an["samplers"][ch["sampler"]]
        rot[name] = acc(s["output"])[-1]
    clips[an["name"].replace("jules_meter_", "")] = rot
neu = clips["neutral"]
out = {"source": "art-work/characters/3d/jules.glb (jules_meter_*)", "clips": {}}
for k in ["kind", "cold", "rule", "rebel"]:
    d = {}
    for bone, q in clips[k].items():
        dq = qmul(qinv(neu.get(bone, (0, 0, 0, 1))), q)
        ang = 2 * math.degrees(math.acos(max(-1, min(1, abs(dq[3])))))
        if ang > 0.05:
            d[bone] = [round(x, 6) for x in dq]
    out["clips"][k] = d
    print(k, {bn: round(2 * math.degrees(math.acos(min(1, abs(v[3])))), 2) for bn, v in d.items()})
json.dump(out, open(OUT, "w"), indent=1)
print("wrote", OUT)
