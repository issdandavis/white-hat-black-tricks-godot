"""Tiny glTF 2.0 (.glb) writer for numpy meshes. Ours (project)."""
import json, struct, numpy as np
class GLB:
    def __init__(self): self.bufs = []; self.off = 0; self.views = []; self.acc = []; self.meshes = []; self.nodes = []; self.mats = []
    def _view(self, data, target):
        b = data.tobytes(); pad = (-len(b)) % 4; self.bufs.append(b + b"\0" * pad)
        self.views.append({"buffer": 0, "byteOffset": self.off, "byteLength": len(b), "target": target}); self.off += len(b) + pad
        return len(self.views) - 1
    def _acc(self, arr, ctype, typ, target, mm=False):
        a = {"bufferView": self._view(arr, target), "componentType": ctype, "count": int(arr.shape[0]), "type": typ}
        if mm: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
        self.acc.append(a); return len(self.acc) - 1
    def material(self, name, color=(0.5, 0.5, 0.5, 1), rough=0.8, metal=0.0, blend=False):
        m = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": list(color), "metallicFactor": metal, "roughnessFactor": rough}}
        if blend: m["alphaMode"] = "BLEND"
        self.mats.append(m); return len(self.mats) - 1
    def mesh(self, name, pos, nor, uv, tri, mat, translation=(0, 0, 0)):
        pos = np.asarray(pos, np.float32); nor = np.asarray(nor, np.float32); uv = np.asarray(uv, np.float32)
        it = np.uint16 if pos.shape[0] < 65535 else np.uint32
        ia = self._acc(np.asarray(tri).astype(it).ravel(), 5123 if it is np.uint16 else 5125, "SCALAR", 34963)
        att = {"POSITION": self._acc(pos, 5126, "VEC3", 34962, True), "NORMAL": self._acc(nor, 5126, "VEC3", 34962), "TEXCOORD_0": self._acc(uv, 5126, "VEC2", 34962)}
        self.meshes.append({"name": name, "primitives": [{"attributes": att, "indices": ia, "material": mat}]})
        self.nodes.append({"name": name, "mesh": len(self.meshes) - 1, "translation": [float(t) for t in translation]})
    def save(self, path, root="root"):
        nodes = self.nodes + [{"name": root, "children": list(range(len(self.nodes)))}]
        gl = {"asset": {"version": "2.0", "generator": "Graphy 2 gltf_min (ours)"}, "scene": 0, "scenes": [{"nodes": [len(nodes) - 1]}],
              "nodes": nodes, "meshes": self.meshes, "materials": self.mats, "accessors": self.acc, "bufferViews": self.views, "buffers": [{"byteLength": self.off}]}
        js = json.dumps(gl, separators=(",", ":")).encode(); js += b" " * ((-len(js)) % 4); binb = b"".join(self.bufs)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(binb)))
            f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack("<II", len(binb), 0x004E4942)); f.write(binb)
