"""Collision-level world models the scanner, graph and runner all query.

HarborWorld  - Harbor End from godot_slice/scripts/town_data.gd (+ literal route edges in town_builder.gd and the
               laundromat stairs in world_builder.gd). Mirrors what town_builder.gd builds as StaticBody3D.
ValleyWorld  - the world kit valley: r16 heightfield (HeightMapShape3D at 2 m) + placed footbridge (glb colliders)
               + sodium streetlamp poles + surface masks.
Both are read-only views of the source files.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from . import gdparse, glb
from .heightfield import Heightfield

GRAVITY = 9.81  # godot_slice/project.godot physics/3d/default_gravity


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _norm(v):
    l = math.sqrt(sum(c * c for c in v))
    return tuple(c / l for c in v) if l > 1e-12 else (0.0, 1.0, 0.0)


@dataclass
class Solid:
    """Oriented box / inclined slab. Local +z = (sin yaw, cos yaw) (player.gd heading convention)."""
    id: str
    kind: str
    cx: float
    cz: float
    hx: float
    hz: float
    yaw: float
    y_a: float            # top height at local z = -hz
    y_b: float            # top height at local z = +hz
    thickness: float      # top - bottom
    surface: str = "paved"
    collide: bool = True
    meta: dict = field(default_factory=dict)

    def local(self, x, z):
        dx, dz = x - self.cx, z - self.cz
        s, c = math.sin(self.yaw), math.cos(self.yaw)
        return dx * c - dz * s, dx * s + dz * c

    def contains(self, x, z, pad=0.0):
        lx, lz = self.local(x, z)
        return abs(lx) <= self.hx + pad and abs(lz) <= self.hz + pad

    def top(self, x, z):
        _, lz = self.local(x, z)
        t = min(max((lz + self.hz) / (2 * self.hz), 0.0), 1.0) if self.hz > 0 else 0.0
        return self.y_a + (self.y_b - self.y_a) * t

    def bottom(self, x, z):
        return self.top(x, z) - self.thickness

    def normal(self):
        if self.hz <= 0 or abs(self.y_b - self.y_a) < 1e-9:
            return (0.0, 1.0, 0.0)
        s = (self.y_b - self.y_a) / (2 * self.hz)
        fx, fz = math.sin(self.yaw), math.cos(self.yaw)
        return _norm((-s * fx, 1.0, -s * fz))

    def grade(self):
        return abs(self.y_b - self.y_a) / (2 * self.hz) if self.hz > 0 else 0.0

    def corners(self):
        s, c = math.sin(self.yaw), math.cos(self.yaw)
        out = []
        for lx, lz in [(-self.hx, -self.hz), (self.hx, -self.hz), (self.hx, self.hz), (-self.hx, self.hz)]:
            out.append((self.cx + lx * c + lz * s, self.cz - lx * s + lz * c))
        return out

    def to_json(self):
        return {"id": self.id, "kind": self.kind, "center_xz": [r6(self.cx), r6(self.cz)], "half_xz": [r6(self.hx), r6(self.hz)],
                "yaw": r6(self.yaw), "top_a": r6(self.y_a), "top_b": r6(self.y_b), "thickness": r6(self.thickness),
                "surface": self.surface, "collide": self.collide, "grade": r6(self.grade())}


def box_solid(id, kind, x1, z1, x2, z2, y0, y1, surface="paved", collide=True, meta=None) -> Solid:
    return Solid(id, kind, (x1 + x2) / 2, (z1 + z2) / 2, abs(x2 - x1) / 2, abs(z2 - z1) / 2, 0.0, y1, y1, y1 - y0,
                 surface, collide, meta or {})


def slab_solid(id, kind, a, b, width, thickness, surface="paved", collide=True, meta=None) -> Solid:
    """Inclined slab from point a=(x,y,z) (low/start) to b (end), like town_builder.gd slab_between."""
    dx, dz = b[0] - a[0], b[2] - a[2]
    run = math.hypot(dx, dz)
    yaw = math.atan2(dx, dz)
    return Solid(id, kind, (a[0] + b[0]) / 2, (a[2] + b[2]) / 2, width / 2, run / 2, yaw, a[1], b[1], thickness,
                 surface, collide, meta or {})


def r6(v):
    return round(float(v), 6)


@dataclass
class GrindEdge:
    id: str
    kind: str        # rail | ledge
    a: Tuple[float, float, float]
    b: Tuple[float, float, float]
    source: str
    meta: dict = field(default_factory=dict)

    @property
    def length(self):
        return math.dist(self.a, self.b)

    def to_json(self):
        return {"id": self.id, "kind": self.kind, "a": [r6(c) for c in self.a], "b": [r6(c) for c in self.b],
                "length": r6(self.length), "source": self.source, **({"meta": self.meta} if self.meta else {})}


@dataclass
class Support:
    y: float
    normal: Tuple[float, float, float]
    surface: str
    tag: str
    sloped: bool = False


class BaseWorld:
    name = "base"
    solids: List[Solid]
    grind_edges: List[GrindEdge]
    sources: List[dict]

    def base_ground(self, x, z) -> Support:
        raise NotImplementedError

    def _candidates(self, x, z):
        out = [self.base_ground(x, z)]
        for s in self._solids_near(x, z):
            if s.collide and s.contains(x, z):
                out.append(Support(s.top(x, z), s.normal(), s.surface, s.id, abs(s.y_b - s.y_a) > 1e-9))
        return out

    def _solids_near(self, x, z):
        key = (int(math.floor(x / self._cell)), int(math.floor(z / self._cell)))
        return self._grid.get(key, ())

    def _index(self, cell=16.0):
        self._cell = cell
        self._grid: Dict[tuple, list] = {}
        for s in self.solids:
            xs = [c[0] for c in s.corners()]
            zs = [c[1] for c in s.corners()]
            for gx in range(int(math.floor(min(xs) / cell)), int(math.floor(max(xs) / cell)) + 1):
                for gz in range(int(math.floor(min(zs) / cell)), int(math.floor(max(zs) / cell)) + 1):
                    self._grid.setdefault((gx, gz), []).append(s)

    def support(self, x, z, y_ref: Optional[float] = None, step: float = 0.06, slope_step: float = 0.0) -> Support:
        """Highest collision surface at (x, z) that a board at height y_ref can stand on.
        `step` = seam a flat-topped box may stick up; `slope_step` = extra rise allowed on inclined slabs / terrain."""
        cands = self._candidates(x, z)
        if y_ref is None:
            return max(cands, key=lambda c: c.y)
        ok = [c for c in cands if c.y <= y_ref + step + (slope_step if (c.sloped or c.tag == "terrain") else 0.0)]
        return max(ok, key=lambda c: c.y) if ok else min(cands, key=lambda c: c.y)

    def blocker(self, x, z, y_ref: float, step: float = 0.06, height: float = 1.6, slope_step: float = 0.0) -> Optional[Solid]:
        """A collider that would stop a rider whose board is at y_ref (wall / step too tall).
        Flat-topped boxes may stick up `step`; inclined slabs `step + slope_step` (you roll up their low end)."""
        for s in self._solids_near(x, z):
            if not s.collide or not s.contains(x, z):
                continue
            top = s.top(x, z)
            tol = step + (slope_step if abs(s.y_b - s.y_a) > 1e-9 else 0.0)
            if top > y_ref + tol and s.bottom(x, z) < y_ref + height:
                return s
        return None

    def surface_at(self, x, z) -> str:
        return self.support(x, z).surface


class HarborWorld(BaseWorld):
    """Harbor End collision proxy built from TownData (exact numbers from town_data.gd)."""
    name = "harbor_end"

    def __init__(self, slice_dir: str):
        self.slice_dir = slice_dir
        td_path = os.path.join(slice_dir, "scripts", "town_data.gd")
        tb_path = os.path.join(slice_dir, "scripts", "town_builder.gd")
        wb_path = os.path.join(slice_dir, "scripts", "world_builder.gd")
        ad_path = os.path.join(slice_dir, "scripts", "art_direction.gd")
        for p in (td_path,):
            if not os.path.isfile(p):
                raise FileNotFoundError(p)
        self.td = gdparse.parse_file(td_path)
        self.sources = [{"path": td_path, "sha256": sha256_file(td_path), "role": "TownData constants"}]
        self.warnings: List[str] = []
        self.riser_target = 0.17
        if os.path.isfile(ad_path):
            m = re.search(r'"stair_riser_target":\s*([0-9.]+)', open(ad_path, encoding="utf-8").read())
            if m:
                self.riser_target = float(m.group(1))
            self.sources.append({"path": ad_path, "sha256": sha256_file(ad_path), "role": "ArtDirection.SCALE"})
        self.floor_y = 3.5
        wb_text = ""
        if os.path.isfile(wb_path):
            wb_text = open(wb_path, encoding="utf-8").read()
            self.floor_y = float(gdparse.parse_consts(wb_text).get("FLOOR_Y", 3.5))
            self.sources.append({"path": wb_path, "sha256": sha256_file(wb_path), "role": "Cafe Row block (laundromat stairs)"})
        self.literal_edges = []
        if os.path.isfile(tb_path):
            tb = open(tb_path, encoding="utf-8").read()
            self.literal_edges = gdparse.literal_route_edges(tb, {"WorldBuilder.FLOOR_Y": self.floor_y})
            self.sources.append({"path": tb_path, "sha256": sha256_file(tb_path), "role": "literal RouteNet edges"})
        self.solids = []
        self.grind_edges = []
        self.stairs_info = []
        self._build(wb_text)
        self._index()

    # TownData.ground_y port (ramps, then stairs, then highest platform)
    def td_ground_y(self, x, z):
        for r in self.td["RAMPS"]:
            if r[0] <= x <= r[2] and r[1] <= z <= r[3]:
                return self._ramp_y(r, x, z)
        for s in self.td["STAIRS"]:
            if s[0] <= x <= s[1] and s[2] <= z <= s[3]:
                return s[4] + (s[5] - s[4]) * (z - s[2]) / (s[3] - s[2])
        y = 0.0
        for p in self.td["PLATFORMS"]:
            if p[0] <= x <= p[2] and p[1] <= z <= p[3]:
                y = max(y, p[4])
        return y

    @staticmethod
    def _ramp_y(r, x, z):
        d = str(r[6])
        if d == "z-":
            t = (r[3] - z) / (r[3] - r[1])
        elif d == "z+":
            t = (z - r[1]) / (r[3] - r[1])
        elif d == "x+":
            t = (x - r[0]) / (r[2] - r[0])
        else:
            t = (r[2] - x) / (r[2] - r[0])
        return r[4] + (r[5] - r[4]) * min(max(t, 0.0), 1.0)

    def base_ground(self, x, z):
        return Support(0.0, (0.0, 1.0, 0.0), "paved", "ground")

    def _build(self, wb_text: str):
        td = self.td
        for i, p in enumerate(td["PLATFORMS"]):
            name = p[6]
            bottom = -2.5 if name in ("Boardwalk", "Pier") else -1.0
            surf = "grass" if name.startswith("Heights") and not name.endswith(" C") else "paved"
            self.solids.append(box_solid("platform:%s" % name, "platform", p[0], p[1], p[2], p[3], bottom, p[4], surf,
                                         meta={"name": name}))
        for i, r in enumerate(td["RAMPS"]):
            x1, z1, x2, z2 = r[0], r[1], r[2], r[3]
            d = str(r[6])
            if d == "z-":
                a, b, w = ((x1 + x2) / 2, r[4], z2), ((x1 + x2) / 2, r[5], z1), x2 - x1
            elif d == "z+":
                a, b, w = ((x1 + x2) / 2, r[4], z1), ((x1 + x2) / 2, r[5], z2), x2 - x1
            elif d == "x+":
                a, b, w = (x1, r[4], (z1 + z2) / 2), (x2, r[5], (z1 + z2) / 2), z2 - z1
            else:
                a, b, w = (x2, r[4], (z1 + z2) / 2), (x1, r[5], (z1 + z2) / 2), z2 - z1
            self.solids.append(slab_solid("ramp:%s" % r[7], "ramp", a, b, w, 0.5, meta={"name": r[7]}))
        for s in td["STAIRS"]:
            x1, x2, zt, zb, yt, yb, name = s
            drop = yt - yb
            n = int(math.ceil(drop / self.riser_target - 1e-9))
            # town_builder.gd: visible steps have collide=false; the collider is a smooth slab (bottom -> top)
            self.solids.append(slab_solid("stairs:%s" % name, "stairs", ((x1 + x2) / 2, yb, zb), ((x1 + x2) / 2, yt, zt),
                                          x2 - x1, 0.4, meta={"name": name, "steps": n}))
            self.stairs_info.append({"name": name, "x1": x1, "x2": x2, "z_top": zt, "z_bottom": zb, "y_top": yt,
                                     "y_bottom": yb, "steps": n, "collision_profile": "smooth_slab",
                                     "source": "town_data.gd STAIRS"})
        for i, b in enumerate(td["BUILDINGS"]):
            cx, cz, w, d, h = b[1], b[2], b[3], b[4], b[5]
            g = self.td_ground_y(cx, cz)
            label = str(b[7]).replace("\n", " ") or "building%d" % i
            self.solids.append(box_solid("building:%d:%s" % (i, label[:24]), "building", cx - w / 2, cz - d / 2, cx + w / 2,
                                         cz + d / 2, g, g + h, "roof", meta={"label": label, "district": b[0]}))
        dp = td.get("DEPOT")
        if dp:
            cx, cz, w, d, h = dp
            for sx in (-1, 1):
                x = cx + sx * w / 2
                self.solids.append(box_solid("depot:pillar%+d" % sx, "wall", x - 0.3, cz - d / 2, x + 0.3, cz + d / 2, 0, h))
        for i, l in enumerate(td["LEDGES"]):
            cx, cz, w, d, h = l[0], l[1], l[2], l[3], l[4]
            g = self.td_ground_y(cx, cz)
            sid = "ledge:%d" % i
            self.solids.append(box_solid(sid, "ledge", cx - w / 2, cz - d / 2, cx + w / 2, cz + d / 2, g, g + h,
                                         meta={"w": w, "d": d, "h": h}))
            # town_builder.gd: route.add_box_top / long edges are grindable "ledge" edges
            y = g + h
            if w >= d:
                for k, zz in enumerate((cz - d / 2, cz + d / 2)):
                    self.grind_edges.append(GrindEdge("%s:edge%d" % (sid, k), "ledge", (cx - w / 2, y, zz), (cx + w / 2, y, zz),
                                                      "town_data.gd LEDGES[%d]" % i, {"height": h, "ground": g}))
            else:
                for k, xx in enumerate((cx - w / 2, cx + w / 2)):
                    self.grind_edges.append(GrindEdge("%s:edge%d" % (sid, k), "ledge", (xx, y, cz - d / 2), (xx, y, cz + d / 2),
                                                      "town_data.gd LEDGES[%d]" % i, {"height": h, "ground": g}))
        for i, r in enumerate(td["RAILS"]):
            a, b = (r[0], r[1], r[2]), (r[3], r[4], r[5])
            self.grind_edges.append(GrindEdge("rail:%d" % i, "rail", a, b, "town_data.gd RAILS[%d]" % i,
                                              {"long_track": math.dist(a, b) > 150.0}))
        for i, q in enumerate(td["QPIPES"]):
            cx, cz, w, h, face = q
            fv = {"n": (0, -1), "e": (1, 0), "w": (-1, 0)}.get(face, (0, 1))
            g = self.td_ground_y(cx, cz)
            a = (cx - fv[0] * 1.6, g, cz - fv[1] * 1.6)
            deck = (cx + fv[0] * 1.8, cz + fv[1] * 1.8)
            b = (deck[0] - fv[0] * 0.6, g + h, deck[1] - fv[1] * 0.6)
            ns = face in ("n", "s")
            self.solids.append(slab_solid("qpipe:%d" % i, "qpipe", a, b, w, 0.3, meta={"face": face, "height": h}))
            dc = (deck[0] + fv[0] * 0.6, deck[1] + fv[1] * 0.6)
            sx, sz = (w, 2.4) if ns else (2.4, w)
            self.solids.append(box_solid("qpipe:%d:deck" % i, "deck", dc[0] - sx / 2, dc[1] - sz / 2, dc[0] + sx / 2, dc[1] + sz / 2, g, g + h))
            if ns:
                ca, cb = (b[0] - w / 2, b[1], b[2]), (b[0] + w / 2, b[1], b[2])
            else:
                ca, cb = (b[0], b[1], b[2] - w / 2), (b[0], b[1], b[2] + w / 2)
            self.grind_edges.append(GrindEdge("qpipe:%d:coping" % i, "rail", ca, cb, "town_data.gd QPIPES[%d]" % i))
        for i, c in enumerate(td["CONTAINERS"]):
            lift = c[6] if len(c) > 6 else 0.0
            cx, cz, sx, sy, sz = c[0], c[1], c[2], c[3], c[4]
            self.solids.append(box_solid("container:%d" % i, "container", cx - sx / 2, cz - sz / 2, cx + sx / 2, cz + sz / 2, lift, lift + sy))
        # literal RouteNet edges in town_builder.gd (Cafe Row block: stair rail, cart, bench, shed)
        for j, e in enumerate(self.literal_edges):
            if e["kind"] not in ("rail", "ledge"):
                continue
            self.grind_edges.append(GrindEdge("route:L%d:%d" % (e["line"], j), e["kind"], tuple(e["a"]), tuple(e["b"]),
                                              "town_builder.gd:%d route.%s" % (e["line"], "add_box_top" if e["source"] == "box_top" else "add")))
            if e["source"] == "box_top" and e["kind"] == "ledge":
                bx = e["box"]
                sid = "routebox:L%d" % e["line"]
                if not any(s.id == sid for s in self.solids):
                    c, s = bx["center"], bx["size"]
                    self.solids.append(box_solid(sid, "ledge", c[0] - s[0] / 2, c[2] - s[2] / 2, c[0] + s[0] / 2, c[2] + s[2] / 2,
                                                 c[1] - s[1] / 2, c[1] + s[1] / 2, meta={"h": s[1]}))
        self._laundromat_stairs(wb_text)

    def _laundromat_stairs(self, wb_text: str):
        if not wb_text:
            return
        m_cnt = re.search(r"for i in range\((\d+)\):\s*#\s*gold nosing", wb_text)
        m_nose = re.search(r"Vector3\(([-0-9.]+),\s*FLOOR_Y \* t[^,]*,\s*([-0-9.]+)\s*-\s*([0-9.]+)\s*\*\s*t\)", wb_text)
        m_w = re.search(r"var slab := box\(b, Vector3\(([0-9.]+),", wb_text)
        if not (m_cnt and m_nose):
            self.warnings.append("world_builder.gd laundromat stairs pattern not found; skipped")
            return
        n = int(m_cnt.group(1))
        x, z0, run = float(m_nose.group(1)), float(m_nose.group(2)), float(m_nose.group(3))
        w = float(m_w.group(1)) if m_w else 2.0
        a, b = (x, 0.0, z0), (x, self.floor_y, z0 - run)
        self.solids.append(slab_solid("stairs:Laundromat stairs", "stairs", a, b, w, 0.2, meta={"name": "Laundromat stairs", "steps": n}))
        self.solids.append(box_solid("landing:Laundromat", "deck", x - 1.1, z0 - run - 4.0, x + 1.1, z0 - run, self.floor_y - 0.2, self.floor_y))
        self.stairs_info.append({"name": "Laundromat stairs", "x1": x - w / 2, "x2": x + w / 2, "z_top": z0 - run, "z_bottom": z0,
                                 "y_top": self.floor_y, "y_bottom": 0.0, "steps": n, "collision_profile": "smooth_slab",
                                 "source": "world_builder.gd exterior stairs"})


class ValleyWorld(BaseWorld):
    """World kit valley: r16 terrain + footbridge + lamp poles + masks."""
    name = "valley"

    def __init__(self, kit_dir: str, load_masks: bool = True):
        self.kit_dir = kit_dir
        r16 = os.path.join(kit_dir, "terrain", "valley_heightmap.r16")
        meta = os.path.join(kit_dir, "terrain", "heightmap_meta.json")
        feats = os.path.join(kit_dir, "data", "features.json")
        cat = os.path.join(kit_dir, "prop_catalog.json")
        for p in (r16, meta, feats):
            if not os.path.isfile(p):
                raise FileNotFoundError(p)
        self.hf = Heightfield.load(r16, meta)
        with open(feats) as f:
            self.features = json.load(f)
        self.catalog = json.load(open(cat)) if os.path.isfile(cat) else {"props": []}
        self.sources = [{"path": p, "sha256": sha256_file(p), "role": role} for p, role in
                        [(r16, "terrain heightmap"), (meta, "heightmap meta"), (feats, "trail/road/bridge/lamps")] +
                        ([(cat, "prop catalog")] if os.path.isfile(cat) else [])]
        self.masks = None
        mpath = os.path.join(kit_dir, "terrain", "terrain_masks.png")
        if load_masks and os.path.isfile(mpath):
            try:
                from PIL import Image
                import numpy as np
                im = Image.open(mpath).convert("RGBA")
                if im.size == (self.hf.cols, self.hf.rows):
                    self.masks = np.asarray(im)
                    self.sources.append({"path": mpath, "sha256": sha256_file(mpath), "role": "R road, G pad, B trail dist/16 m, A wetland"})
            except ImportError:
                pass
        self.solids = []
        self.grind_edges = []
        self.props = {}
        self.warnings = []
        self._place_props()
        self._index(cell=32.0)

    def prop_colliders(self, prop_id: str):
        path = os.path.join(self.kit_dir, "props", prop_id + ".glb")
        if prop_id not in self.props:
            self.props[prop_id] = {"path": path, "nodes": glb.mesh_nodes(path)}
            self.sources.append({"path": path, "sha256": sha256_file(path), "role": "prop mesh + colliders"})
        return [n for n in self.props[prop_id]["nodes"] if "_col" in n["name"]]

    def _place_props(self):
        br = self.features.get("bridge")
        if isinstance(br, dict) and os.path.isfile(os.path.join(self.kit_dir, "props", "footbridge.glb")):
            ox, oy, oz = br["x"], br["y"] - 0.5, br["z"]   # harbor_valley_world.gd: position (x, y-0.5, z)
            yaw = math.radians(br["rot_y"])
            for n in self.prop_colliders("footbridge"):
                (mnx, mny, mnz), (mxx, mxy, mxz) = n["aabb"]
                lcx, lcz = (mnx + mxx) / 2, (mnz + mxz) / 2
                s, c = math.sin(yaw), math.cos(yaw)
                wx, wz = ox + lcx * c + lcz * s, oz - lcx * s + lcz * c   # Godot rotation.y
                hx, hz = (mxx - mnx) / 2, (mxz - mnz) / 2
                if "rail" in n["name"]:
                    a = (wx - hz * s, oy + mxy, wz - hz * c)
                    b = (wx + hz * s, oy + mxy, wz + hz * c)
                    self.grind_edges.append(GrindEdge("footbridge:%s" % n["name"].split("_")[1], "rail", a, b,
                                                      "footbridge.glb %s" % n["name"], {"height_above_deck": r6(mxy - 0.49)}))
                    self.solids.append(Solid("footbridge:%s" % n["name"], "rail_post", wx, wz, hx, hz, yaw, oy + mxy, oy + mxy,
                                             mxy - mny, "wood", True, {"glb_node": n["name"]}))
                else:
                    self.solids.append(Solid("footbridge:deck", "deck", wx, wz, hx, hz, yaw, oy + mxy, oy + mxy, mxy - mny,
                                             "wood", True, {"glb_node": n["name"], "deck_top_local": r6(mxy)}))
        lamps = self.features.get("lamps", [])
        if lamps and os.path.isfile(os.path.join(self.kit_dir, "props", "sodium_streetlamp.glb")):
            col = self.prop_colliders("sodium_streetlamp")
            if col:
                (mnx, mny, mnz), (mxx, mxy, mxz) = col[0]["aabb"]
                r = max(mxx - mnx, mxz - mnz) / 2
                for i, L in enumerate(lamps):
                    y = self.hf.height_at(L[0], L[2])
                    self.solids.append(Solid("lamp:%02d" % i, "pole", L[0], L[2], r, r, 0.0, y + mxy, y + mxy, mxy, "metal"))

    def surface_class(self, x, z) -> str:
        if self.masks is None:
            return "terrain"
        c = int(round((x - self.hf.min_x) / self.hf.dx))
        r = int(round((z - self.hf.min_z) / self.hf.dx))
        if not (0 <= r < self.hf.rows and 0 <= c < self.hf.cols):
            return "out_of_bounds"
        R, G, B, A = (int(v) for v in self.masks[r, c])
        if R > 127:
            return "asphalt"
        if G > 127:
            return "town_gravel"
        if B * 16.0 / 255.0 < 1.25:
            return "trail_dirt"
        if A > 127:
            return "wetland_mud"
        return "forest_duff"

    def base_ground(self, x, z):
        return Support(self.hf.height_at(x, z), self.hf.normal_at(x, z), self.surface_class(x, z), "terrain")
