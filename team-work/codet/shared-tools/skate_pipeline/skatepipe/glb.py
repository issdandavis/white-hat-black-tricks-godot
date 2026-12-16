"""Minimal, dependency-free glTF 2.0 binary (.glb) reader: nodes, transforms, mesh positions, indices.

Enough to measure collider meshes (`*_col-convcolonly`) exported by Blender for the world kit.
"""
from __future__ import annotations

import json
import math
import struct
from typing import Dict, List, Tuple

_COMP = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
_NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class GLBError(ValueError):
    pass


def read_glb(path: str) -> Tuple[dict, bytes]:
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 20 or data[:4] != b"glTF":
        raise GLBError("not a GLB file: %s" % path)
    version, total = struct.unpack("<II", data[4:12])
    if version != 2:
        raise GLBError("unsupported glTF version %d" % version)
    off = 12
    js, binc = None, b""
    while off + 8 <= min(total, len(data)):
        clen, ctype = struct.unpack("<II", data[off:off + 8])
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    if js is None:
        raise GLBError("GLB has no JSON chunk: %s" % path)
    return js, binc


def accessor(js: dict, binc: bytes, idx: int) -> List[tuple]:
    acc = js["accessors"][idx]
    bv = js["bufferViews"][acc["bufferView"]]
    fmt, size = _COMP[acc["componentType"]]
    n = _NCOMP[acc["type"]]
    stride = bv.get("byteStride") or size * n
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    out = []
    for i in range(acc["count"]):
        o = base + i * stride
        out.append(struct.unpack_from("<" + fmt * n, binc, o))
    return out


def _quat_to_m3(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def node_matrix(node: dict) -> List[List[float]]:
    if "matrix" in node:
        m = node["matrix"]
        return [[m[0], m[4], m[8], m[12]], [m[1], m[5], m[9], m[13]], [m[2], m[6], m[10], m[14]], [0, 0, 0, 1]]
    t = node.get("translation", [0, 0, 0])
    r = _quat_to_m3(node.get("rotation", [0, 0, 0, 1]))
    s = node.get("scale", [1, 1, 1])
    return [[r[0][0] * s[0], r[0][1] * s[1], r[0][2] * s[2], t[0]],
            [r[1][0] * s[0], r[1][1] * s[1], r[1][2] * s[2], t[1]],
            [r[2][0] * s[0], r[2][1] * s[1], r[2][2] * s[2], t[2]], [0, 0, 0, 1]]


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2] + m[0][3],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2] + m[1][3],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2] + m[2][3])


def mesh_nodes(path: str) -> List[Dict]:
    """Every node with a mesh, in glTF (Y-up, metres) scene space:
    [{name, points:[(x,y,z)], tris:[(i,j,k)], aabb:[min,max]}]."""
    js, binc = read_glb(path)
    nodes = js.get("nodes", [])
    out = []
    scene = js.get("scenes", [{}])[js.get("scene", 0)] if js.get("scenes") else {"nodes": list(range(len(nodes)))}

    def walk(ni, parent):
        node = nodes[ni]
        m = _mul(parent, node_matrix(node))
        if "mesh" in node:
            pts, tris = [], []
            for prim in js["meshes"][node["mesh"]]["primitives"]:
                if prim.get("mode", 4) != 4 or "POSITION" not in prim["attributes"]:
                    continue
                base = len(pts)
                pts.extend(_apply(m, p) for p in accessor(js, binc, prim["attributes"]["POSITION"]))
                if "indices" in prim:
                    ix = [i[0] for i in accessor(js, binc, prim["indices"])]
                else:
                    ix = list(range(len(pts) - base))
                tris.extend((base + ix[i], base + ix[i + 1], base + ix[i + 2]) for i in range(0, len(ix) - 2, 3))
            if pts:
                mn = tuple(min(p[k] for p in pts) for k in range(3))
                mx = tuple(max(p[k] for p in pts) for k in range(3))
                out.append({"name": node.get("name", "node%d" % ni), "points": pts, "tris": tris, "aabb": [mn, mx]})
        for c in node.get("children", []):
            walk(c, m)

    ident = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    for ni in scene.get("nodes", []):
        walk(ni, ident)
    return out


def face_normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
    return (0.0, 1.0, 0.0) if l < 1e-12 else (n[0] / l, n[1] / l, n[2] / l), l * 0.5
