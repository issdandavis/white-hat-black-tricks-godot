"""Asset catalogue: list props under asset_root and measure .glb bounding boxes (footprint + height).

Measurement walks the glTF scene graph (node TRS/matrix) and transforms each mesh's POSITION accessor
min/max box, so it works for the art-work props (metres, origin bottom-centre, +Z front).
"""
import json
import math
import os
import struct

from .errors import BadInput


def _mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _node_matrix(n):
    if "matrix" in n:
        m = n["matrix"]  # column-major
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    tx, ty, tz = n.get("translation", [0, 0, 0])
    qx, qy, qz, qw = n.get("rotation", [0, 0, 0, 1])
    sx, sy, sz = n.get("scale", [1, 1, 1])
    r = [[1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
         [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)],
         [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)]]
    return [[r[0][0] * sx, r[0][1] * sy, r[0][2] * sz, tx],
            [r[1][0] * sx, r[1][1] * sy, r[1][2] * sz, ty],
            [r[2][0] * sx, r[2][1] * sy, r[2][2] * sz, tz],
            [0, 0, 0, 1]]


def read_glb_json(path):
    with open(path, "rb") as f:
        head = f.read(12)
        if len(head) < 12 or head[:4] != b"glTF":
            raise BadInput(f"{path} is not a binary glTF (.glb) file")
        clen, ctype = struct.unpack("<II", f.read(8))
        if ctype != 0x4E4F534A:
            raise BadInput(f"{path}: first chunk is not JSON")
        return json.loads(f.read(clen).decode("utf-8"))


def glb_bounds(path):
    """(min[3], max[3]) in metres, or None if the file has no measurable meshes."""
    g = read_glb_json(path)
    nodes, meshes, acc = g.get("nodes", []), g.get("meshes", []), g.get("accessors", [])
    scene = g.get("scenes", [{}])[g.get("scene", 0)] if g.get("scenes") else {"nodes": list(range(len(nodes)))}
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    eye = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    stack = [(i, eye) for i in scene.get("nodes", [])]
    seen = 0
    while stack:
        i, parent = stack.pop()
        seen += 1
        if seen > 100000:
            break
        n = nodes[i]
        m = _mat_mul(parent, _node_matrix(n))
        if "mesh" in n:
            for prim in meshes[n["mesh"]].get("primitives", []):
                a = acc[prim.get("attributes", {}).get("POSITION", -1)] if "POSITION" in prim.get("attributes", {}) else None
                if not a or "min" not in a or "max" not in a:
                    continue
                for cx in (a["min"][0], a["max"][0]):
                    for cy in (a["min"][1], a["max"][1]):
                        for cz in (a["min"][2], a["max"][2]):
                            p = [m[r][0] * cx + m[r][1] * cy + m[r][2] * cz + m[r][3] for r in range(3)]
                            for k in range(3):
                                lo[k], hi[k] = min(lo[k], p[k]), max(hi[k], p[k])
        for c in n.get("children", []):
            stack.append((c, m))
    if lo[0] == math.inf:
        return None
    return lo, hi


def scan(asset_root, exts=(".glb",), measure=True):
    """{relative_path: {"footprint": [w, d], "height": h, "min": [...], "max": [...]}}"""
    if not os.path.isdir(asset_root):
        raise BadInput(f"asset_root {asset_root!r} is not a directory")
    out = {}
    for dp, dns, fns in os.walk(asset_root):
        dns[:] = sorted(d for d in dns if not d.startswith("."))
        for fn in sorted(fns):
            if os.path.splitext(fn)[1].lower() not in exts:
                continue
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, asset_root).replace(os.sep, "/")
            info = {}
            if measure and fn.lower().endswith(".glb"):
                try:
                    b = glb_bounds(full)
                except (BadInput, ValueError, KeyError, IndexError, struct.error):
                    b = None
                if b:
                    lo, hi = b
                    info = {"footprint": [round(max(hi[0] - lo[0], 0.01), 4), round(max(hi[2] - lo[2], 0.01), 4)],
                            "height": round(max(hi[1] - lo[1], 0.01), 4),
                            "min": [round(v, 4) for v in lo], "max": [round(v, 4) for v in hi]}
            out[rel] = info
    return out
