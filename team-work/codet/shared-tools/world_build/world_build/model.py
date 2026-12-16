"""World config (world.json), region grid math and input-validation helpers."""
import json
import math
import os
import re

from .errors import BadInput

SCHEMA = "world_build/1"
REGION_RE = re.compile(r"^r(\d{1,4})_(\d{1,4})$")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:\-]{0,95}$")
AGENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.@\-]{0,63}$")
ARCHETYPE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/\-]{0,127}$")
TAG_RE = re.compile(r"^[a-z0-9][a-z0-9_\-:]{0,47}$")
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

# Terrain/zone layer. Colours echo docs/research/harbor_end_town_map.md districts + basic terrain.
DEFAULT_ZONE_TYPES = {
    "grass": "#7dbf5a", "road": "#55555f", "sidewalk": "#b9b4ad", "plaza": "#e8d9b0",
    "water": "#3d8fd1", "sand": "#e9d48f", "lot": "#a39b8f", "park": "#5fa84a",
    "caferow": "#f6a37a", "downtown": "#ffd36b", "college": "#8fd3ff", "heights": "#b9f27c",
    "yards": "#c9b6ff", "waterfront": "#7fe7e0",
}
DEFAULT_PATH_KINDS = ["road", "street", "footpath", "rail", "bus", "skate_line"]
# Placeholder kit for town-scale pieces that have no .glb yet (the game builds these procedurally in
# godot_slice/scripts/art_kit.gd). Exported as simple primitive meshes; Gamer Grok can map them to kit calls.
BUILTIN_ASSETS = {
    "builtin:building": {"footprint": [10.0, 8.0], "height": 9.0, "shape": "box", "color": "#d8cfc4"},
    "builtin:shop": {"footprint": [8.0, 6.0], "height": 5.0, "shape": "box", "color": "#f6a37a"},
    "builtin:house": {"footprint": [7.0, 7.0], "height": 6.0, "shape": "box", "color": "#ffd9e6"},
    "builtin:tree": {"footprint": [1.6, 1.6], "height": 5.0, "shape": "cylinder", "color": "#3f8f3a"},
    "builtin:lamp": {"footprint": [0.4, 0.4], "height": 4.5, "shape": "cylinder", "color": "#ffcc40"},
    "builtin:bench": {"footprint": [1.8, 0.6], "height": 0.8, "shape": "box", "color": "#8a5a3c"},
    "builtin:planter": {"footprint": [1.2, 1.2], "height": 0.7, "shape": "box", "color": "#6e8b3d"},
    "builtin:bus_shelter": {"footprint": [4.0, 1.6], "height": 2.6, "shape": "box", "color": "#9aa7b8"},
    "builtin:crate": {"footprint": [1.0, 1.0], "height": 1.0, "shape": "box", "color": "#b07d48"},
    "builtin:table": {"footprint": [0.9, 0.9], "height": 0.95, "shape": "box", "color": "#c7a27a"},
    "builtin:ledge": {"footprint": [4.0, 0.6], "height": 0.5, "shape": "box", "color": "#ff3d6b"},
    "builtin:rail": {"footprint": [5.0, 0.15], "height": 0.55, "shape": "box", "color": "#ff3d6b"},
    "builtin:container": {"footprint": [12.0, 2.6], "height": 2.6, "shape": "box", "color": "#ff7a59"},
}

# Player live-build structure pieces (Fortnite-style 4 m grid; tools/player_build_godot/addon/player_build/pieces.json
# is the in-game twin of this table and a test keeps the two equal). Unlike the placeholders above these export WITH
# collision (StaticBody3D) so players can walk, jump and skate on them. Local frame: origin = bottom centre of the
# footprint, +x along the piece's width, +z along its depth, y up. `footprint`/`height` are the bookkeeping box used
# for collisions/clearance (inset so grid neighbours touch but never overlap); `parts` are the visual + collision solids:
#   box    {"size": [w, h, d], "center": [x, y, z]}
#   wedge  {"size": [w, h, d], "center": [x, y, z]}  ramp: rises from y=bottom at +z to y=top at -z, full width
#   gable  {"size": [w, h, d], "center": [x, y, z]}  roof: triangle across x (ridge at x=0 along z)
STRUCTURE_GRID = {"cell": 4.0, "level": 4.0, "thickness": 0.2}
STRUCTURE_PIECES = {
    "builtin:build_wall": {"footprint": [3.6, 0.2], "height": 3.8, "shape": "structure", "color": "#a9bccb",
                           "parts": [{"kind": "box", "size": [3.8, 3.8, 0.2], "center": [0.0, 1.9, 0.0]}]},
    "builtin:build_floor": {"footprint": [4.0, 4.0], "height": 0.2, "shape": "structure", "color": "#8f9aa6",
                            "parts": [{"kind": "box", "size": [4.0, 0.2, 4.0], "center": [0.0, 0.1, 0.0]}]},
    "builtin:build_ramp": {"footprint": [3.6, 3.6], "height": 3.8, "shape": "structure", "color": "#b7a58c",
                           "parts": [{"kind": "wedge", "size": [3.6, 4.0, 4.0], "center": [0.0, 2.0, 0.0]}]},
    "builtin:build_roof": {"footprint": [4.0, 4.0], "height": 1.8, "shape": "structure", "color": "#7d8fa3",
                           "parts": [{"kind": "gable", "size": [4.0, 1.8, 4.0], "center": [0.0, 0.9, 0.0]}]},
    "builtin:build_platform": {"footprint": [3.6, 8.0], "height": 1.25, "shape": "structure", "color": "#a08466",
                               "parts": [{"kind": "box", "size": [3.6, 0.25, 8.0], "center": [0.0, 0.125, 0.0]},
                                         {"kind": "box", "size": [0.12, 1.0, 8.0], "center": [-1.74, 0.75, 0.0]},
                                         {"kind": "box", "size": [0.12, 1.0, 8.0], "center": [1.74, 0.75, 0.0]}]},
    "builtin:build_doorway": {"footprint": [3.6, 0.2], "height": 3.8, "shape": "structure", "color": "#a9bccb",
                              "parts": [{"kind": "box", "size": [1.2, 3.8, 0.2], "center": [-1.3, 1.9, 0.0]},
                                        {"kind": "box", "size": [1.2, 3.8, 0.2], "center": [1.3, 1.9, 0.0]},
                                        {"kind": "box", "size": [1.4, 1.2, 0.2], "center": [0.0, 3.2, 0.0]}]},
}
for _k, _v in STRUCTURE_PIECES.items():
    _v["collide"] = True
BUILTIN_ASSETS.update(STRUCTURE_PIECES)


def is_structure(asset):
    """True for player live-build structure pieces (exported with collision)."""
    return asset in STRUCTURE_PIECES
DIRS = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0),
        "NE": (1, -1), "NW": (-1, -1), "SE": (1, 1), "SW": (-1, 1)}


def region_id(col, row):
    return f"r{col}_{row}"


def parse_region_id(rid):
    m = REGION_RE.match(str(rid))
    if not m:
        raise BadInput(f"bad region id {rid!r}: expected r<col>_<row>, e.g. r0_1")
    return int(m.group(1)), int(m.group(2))


def check_id(kind, value):
    if not isinstance(value, str) or not ID_RE.match(value):
        raise BadInput(f"bad {kind} {value!r}: use 1-96 chars of letters, digits, _ . : - (start with a letter/digit)")
    return value


def check_agent(agent):
    if not agent or not isinstance(agent, str) or not AGENT_RE.match(agent):
        raise BadInput(f"bad agent id {agent!r}: use 1-64 chars of letters, digits, _ . @ - (set --agent or WB_AGENT)")
    return agent


def num(name, v, lo=None, hi=None, allow_none=False):
    if v is None and allow_none:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise BadInput(f"{name} must be a finite number, got {v!r}")
    if lo is not None and v < lo:
        raise BadInput(f"{name} must be >= {lo}, got {v}")
    if hi is not None and v > hi:
        raise BadInput(f"{name} must be <= {hi}, got {v}")
    return float(v)


def vec(name, v, n):
    if not isinstance(v, (list, tuple)) or len(v) != n:
        raise BadInput(f"{name} must be a list of {n} numbers, got {v!r}")
    return [num(f"{name}[{i}]", x) for i, x in enumerate(v)]


def tags(v):
    if v is None:
        return []
    if isinstance(v, str):
        v = [t for t in v.split(",") if t]
    if not isinstance(v, list):
        raise BadInput(f"tags must be a list of strings, got {v!r}")
    out = []
    for t in v:
        if not isinstance(t, str) or not TAG_RE.match(t):
            raise BadInput(f"bad tag {t!r}: lowercase letters, digits, _ - : (max 48 chars)")
        if t not in out:
            out.append(t)
    return out


class WorldConfig:
    """Parsed, validated world.json."""

    def __init__(self, data, root=None):
        self.raw = data
        self.root = root
        if data.get("schema") != SCHEMA:
            raise BadInput(f"world.json schema must be {SCHEMA!r}, got {data.get('schema')!r}")
        self.name = data.get("name") or "world"
        check_id("world name", self.name)
        self.region_size = num("region_size", data.get("region_size"), lo=1.0, hi=10000.0)
        self.cols = int(num("cols", data.get("cols"), lo=1, hi=1000))
        self.rows = int(num("rows", data.get("rows"), lo=1, hi=1000))
        self.origin = vec("origin", data.get("origin", [0.0, 0.0]), 2)
        self.seam_width = num("seam_width", data.get("seam_width", 4.0), lo=0.0, hi=self.region_size / 2)
        self.min_clearance = num("min_clearance", data.get("min_clearance", 0.25), lo=0.0)
        self.port_tolerance = num("port_tolerance", data.get("port_tolerance", 0.5), lo=0.0)
        self.default_ttl = num("default_ttl", data.get("default_ttl", 300), lo=1, hi=86400)
        # auto-taken seam leases last this long after the last op that touched the seam (renewed per op)
        self.seam_ttl = num("seam_ttl", data.get("seam_ttl", 60), lo=0.1, hi=86400)
        b = data.get("npc_budget", {}) or {}
        self.npc_per_region = int(num("npc_budget.per_region", b.get("per_region", 8), lo=0))
        self.npc_total = int(num("npc_budget.total", b.get("total", 64), lo=0))
        self.asset_root = data.get("asset_root") or ""
        self.asset_exts = [e.lower() for e in data.get("asset_exts", [".glb", ".gltf", ".tscn", ".scn"])]
        zt = data.get("zone_types", DEFAULT_ZONE_TYPES)
        if not isinstance(zt, dict) or not zt:
            raise BadInput("zone_types must be a non-empty {name: '#rrggbb'} object")
        for k, c in zt.items():
            check_id("zone type", k)
            if not isinstance(c, str) or not HEX_RE.match(c):
                raise BadInput(f"zone type {k!r} colour must be #rrggbb, got {c!r}")
        self.zone_types = dict(zt)
        self.path_kinds = list(data.get("path_kinds", DEFAULT_PATH_KINDS))
        self.assets = dict(data.get("assets", {}) or {})
        self.godot = dict(data.get("godot", {}) or {})
        self.default_footprint = vec("default_footprint", data.get("default_footprint", [1.0, 1.0]), 2)

    # ---- grid -------------------------------------------------------------------------------
    def region_ids(self):
        return [region_id(c, r) for r in range(self.rows) for c in range(self.cols)]

    def has_region(self, rid):
        try:
            c, r = parse_region_id(rid)
        except BadInput:
            return False
        return 0 <= c < self.cols and 0 <= r < self.rows

    def check_region(self, rid):
        c, r = parse_region_id(rid)
        if not (0 <= c < self.cols and 0 <= r < self.rows):
            raise BadInput(f"region {rid} is outside the {self.cols}x{self.rows} grid (r0_0 .. r{self.cols-1}_{self.rows-1})")
        return rid

    def bounds(self, rid):
        c, r = parse_region_id(rid)
        x0 = self.origin[0] + c * self.region_size
        z0 = self.origin[1] + r * self.region_size
        return (x0, z0, x0 + self.region_size, z0 + self.region_size)

    def world_bounds(self):
        return (self.origin[0], self.origin[1], self.origin[0] + self.cols * self.region_size,
                self.origin[1] + self.rows * self.region_size)

    def region_at(self, x, z):
        """Region containing point (x, z); points exactly on an inner border go to the east/south region."""
        c = int(math.floor((x - self.origin[0]) / self.region_size))
        r = int(math.floor((z - self.origin[1]) / self.region_size))
        X1, Z1 = self.world_bounds()[2:]
        if abs(x - X1) < 1e-9:
            c = self.cols - 1
        if abs(z - Z1) < 1e-9:
            r = self.rows - 1
        if not (0 <= c < self.cols and 0 <= r < self.rows):
            raise BadInput(f"point ({x:g}, {z:g}) is outside the world bounds {self.world_bounds()}")
        return region_id(c, r)

    def neighbor(self, rid, d):
        c, r = parse_region_id(rid)
        dc, dr = DIRS[d]
        n = (c + dc, r + dr)
        if 0 <= n[0] < self.cols and 0 <= n[1] < self.rows:
            return region_id(*n)
        return None

    def neighbors(self, rid):
        return {d: n for d in DIRS if (n := self.neighbor(rid, d))}

    def seam_dirs_touched(self, rid, box):
        """Directions whose seam band (width seam_width, inside rid) the bbox touches."""
        x0, z0, x1, z1 = self.bounds(rid)
        bx0, bz0, bx1, bz1 = box
        B = self.seam_width
        if B <= 0:
            return []
        w, e, n, s = bx0 < x0 + B, bx1 > x1 - B, bz0 < z0 + B, bz1 > z1 - B
        hit = []
        for d, flag in (("W", w), ("E", e), ("N", n), ("S", s),
                        ("NW", n and w), ("NE", n and e), ("SW", s and w), ("SE", s and e)):
            if flag and self.neighbor(rid, d):
                hit.append(d)
        return hit

    def seam_keys(self, rid, box):
        return sorted(seam_key(rid, self.neighbor(rid, d)) for d in self.seam_dirs_touched(rid, box))

    # ---- assets -----------------------------------------------------------------------------
    def asset_info(self, asset):
        info = self.assets.get(asset) or BUILTIN_ASSETS.get(asset) or {}
        fp = info.get("footprint") or self.default_footprint
        return {"footprint": [float(fp[0]), float(fp[1])], "height": float(info.get("height", 1.0))}

    def asset_abspath(self, asset):
        if asset.startswith("builtin:"):
            return None
        return os.path.join(self.asset_root, asset) if self.asset_root else asset


def seam_key(a, b):
    x, y = sorted([a, b])
    return f"seam:{x}|{y}"


def load_config(world_dir):
    p = os.path.join(world_dir, "world.json")
    if not os.path.isfile(p):
        raise BadInput(f"no world at {world_dir!r} (missing world.json); run `wb init` first")
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise BadInput(f"world.json is not valid JSON: {e}")
    return WorldConfig(data, root=world_dir)
