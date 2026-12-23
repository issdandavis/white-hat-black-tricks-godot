"""External prop catalog (Graphy 2's World Graphics Kit `prop_catalog.json`) for world_build.

What a catalog gives an export:
  * license-checked props: only `original` or `CC0` are accepted (house rule). Any other value, or a missing
    one, rejects the WHOLE catalog (BadInput, exit 2) so nothing unlicensed can slip in beside good props.
  * `replaces`: a prop that replaces a `builtin:*` placeholder (e.g. builtin:tree -> fir_a / fir_b / alder).
    Several props may replace the same builtin; the pick is deterministic per entity id (stable across
    re-exports, no RNG), weighted by the optional `replace_weight` (default 1).
  * `visibility_range` (+ `visibility_range_margin`) and `multimesh` per prop. multimesh=false props are never
    batched; props with a `light_anchor` get a SpotLight3D and are never batched either.
  * explicit placement: an entity whose asset path is a catalog `glb_path` (relative to the catalog folder,
    or relative to the world's asset_root when the kit lives under it, e.g. `world_kit/props/boulder_a.glb`)
    is a catalog prop: it is referenced at `<install_path><glb_path>` (default res://world_kit/), not copied.

Catalog JSON (kit layout): {"kit", "install_path", "units", "props": [{"id", "glb_path", "license",
"visibility_range", "visibility_range_margin", "multimesh", "replaces"?, "light_anchor"?, "light_color"?,
"replace_weight"?, ...}]}. Extra keys are kept and ignored.
"""
import hashlib
import json
import os
import re

from .errors import BadInput
from .model import BUILTIN_ASSETS

ALLOWED_LICENSES = ("original", "cc0")
DEFAULT_INSTALL = "res://world_kit/"
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\-]{0,63}$")
LIGHT_DEFAULTS = {"light_energy": 5.0, "light_range": 26.0, "light_spot_angle": 68.0,
                  "light_spot_attenuation": 0.9, "light_color": "#FF9A3C"}


def _norm(p):
    return os.path.normpath(str(p).replace("\\", "/")).replace(os.sep, "/")


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf")


class Catalog:
    def __init__(self, props, path=None, kit="", install_path=DEFAULT_INSTALL, allowed=ALLOWED_LICENSES):
        self.props = props            # {id: normalized prop dict}
        self.path = path
        self.dir = os.path.dirname(os.path.abspath(path)) if path else None
        self.kit = kit
        self.install_path = install_path
        self.allowed = tuple(allowed)
        self._by_glb = {p["glb_path"]: p for p in props.values()}
        self.replacements = {}
        for p in sorted(props.values(), key=lambda q: q["id"]):
            if p.get("replaces"):
                self.replacements.setdefault(p["replaces"], []).append(p)

    # ---- loading ---------------------------------------------------------------------------
    @classmethod
    def load(cls, path, allowed=ALLOWED_LICENSES, check_files=True):
        path = os.fspath(path)
        if not os.path.isfile(path):
            raise BadInput(f"catalog {path!r} not found")
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except OSError as e:
            raise BadInput(f"cannot read catalog {path!r}: {e}")
        except json.JSONDecodeError as e:
            raise BadInput(f"catalog {path!r} is not valid JSON: {e}")
        return cls.from_dict(data, path=path, allowed=allowed, check_files=check_files)

    @classmethod
    def from_dict(cls, data, path=None, allowed=ALLOWED_LICENSES, check_files=True):
        allowed = tuple(a.lower() for a in allowed)
        if not allowed or any(a not in ALLOWED_LICENSES for a in allowed):
            raise BadInput(f"allowed licenses may only be a subset of {list(ALLOWED_LICENSES)} (house rule), got {list(allowed)}")
        if not isinstance(data, dict) or not isinstance(data.get("props"), list) or not data["props"]:
            raise BadInput("catalog must be an object with a non-empty 'props' list")
        install = data.get("install_path") or DEFAULT_INSTALL
        if not isinstance(install, str) or not install.startswith("res://"):
            raise BadInput(f"catalog install_path must start with res://, got {install!r}")
        if not install.endswith("/"):
            install += "/"
        base = os.path.dirname(os.path.abspath(path)) if path else None
        problems, props = [], {}
        for i, raw in enumerate(data["props"]):
            where = f"props[{i}]"
            if not isinstance(raw, dict):
                problems.append(f"{where} is not an object")
                continue
            pid = raw.get("id")
            where = f"prop {pid!r}" if isinstance(pid, str) else where
            if not isinstance(pid, str) or not ID_RE.match(pid):
                problems.append(f"{where}: id must be 1-64 chars of letters, digits, _ -")
                continue
            if pid in props:
                problems.append(f"{where}: duplicate id")
                continue
            lic = raw.get("license")
            lic_n = lic.strip().lower() if isinstance(lic, str) else ""
            if lic_n not in allowed:
                problems.append(f"{where}: license {lic!r} is not allowed (only {' / '.join(allowed)}; "
                                "unlicensed or other licenses are rejected)")
                continue
            glb = raw.get("glb_path")
            if not isinstance(glb, str) or not glb.strip():
                problems.append(f"{where}: glb_path missing")
                continue
            g = _norm(glb.strip())
            if g.startswith("/") or g == ".." or g.startswith("../") or re.match(r"^[A-Za-z]:", g) or "://" in g:
                problems.append(f"{where}: glb_path {glb!r} must be relative to the catalog folder with no '..'")
                continue
            if os.path.splitext(g)[1].lower() not in (".glb", ".gltf"):
                problems.append(f"{where}: glb_path {glb!r} must be a .glb or .gltf")
                continue
            vr = raw.get("visibility_range")
            if not _is_num(vr) or vr <= 0:
                problems.append(f"{where}: visibility_range must be a number > 0, got {vr!r}")
                continue
            vm = raw.get("visibility_range_margin", 0)
            if not _is_num(vm) or vm < 0:
                problems.append(f"{where}: visibility_range_margin must be a number >= 0, got {vm!r}")
                continue
            mm = raw.get("multimesh", False)
            if not isinstance(mm, bool):
                problems.append(f"{where}: multimesh must be true or false, got {mm!r}")
                continue
            rep = raw.get("replaces")
            if rep is not None and rep not in BUILTIN_ASSETS:
                problems.append(f"{where}: replaces {rep!r} is not a known builtin ({', '.join(sorted(BUILTIN_ASSETS))})")
                continue
            wt = raw.get("replace_weight", 1)
            if not _is_num(wt) or wt <= 0:
                problems.append(f"{where}: replace_weight must be a number > 0, got {wt!r}")
                continue
            anchor = raw.get("light_anchor")
            if anchor is not None and not (isinstance(anchor, list) and len(anchor) == 3 and all(_is_num(v) for v in anchor)):
                problems.append(f"{where}: light_anchor must be [x, y, z]")
                continue
            if check_files and base is not None:
                fp = os.path.join(base, g)
                if not os.path.isfile(fp):
                    problems.append(f"{where}: glb {g!r} not found next to the catalog ({base})")
                    continue
            p = dict(raw)
            p.update({"id": pid, "glb_path": g, "license": lic.strip(), "license_kind": lic_n,
                      "visibility_range": float(vr), "visibility_range_margin": float(vm),
                      "multimesh": mm, "replaces": rep, "replace_weight": float(wt)})
            props[pid] = p
        if problems:
            raise BadInput("catalog rejected: " + "; ".join(problems), problems=problems)
        return cls(props, path=path, kit=str(data.get("kit") or ""), install_path=install, allowed=allowed)

    # ---- lookups ---------------------------------------------------------------------------
    def res_path(self, prop):
        return self.install_path + prop["glb_path"]

    def vis(self, prop):
        return {"begin": 0.0, "end": prop["visibility_range"], "end_margin": prop["visibility_range_margin"],
                "fade_mode": 0}

    def can_batch(self, prop):
        return bool(prop["multimesh"]) and not prop.get("light_anchor")

    def light(self, prop):
        """SpotLight3D settings for a prop with a light_anchor, else None."""
        if not prop.get("light_anchor"):
            return None
        d = dict(LIGHT_DEFAULTS)
        for k in LIGHT_DEFAULTS:
            if k in prop:
                d[k] = prop[k]
        d["anchor"] = [float(v) for v in prop["light_anchor"]]
        return d

    def match_asset(self, asset, asset_root=""):
        """The catalog prop an entity asset path refers to, or None."""
        if not asset or asset.startswith("builtin:"):
            return None
        a = _norm(asset)
        if a in self._by_glb:
            return self._by_glb[a]
        for pre in self.asset_prefixes(asset_root):
            if pre and a.startswith(pre + "/") and a[len(pre) + 1:] in self._by_glb:
                return self._by_glb[a[len(pre) + 1:]]
        return None

    def asset_prefixes(self, asset_root=""):
        """Catalog folder relative to asset_root ('' if the catalog is not under it)."""
        out = []
        if self.dir and asset_root:
            rel = os.path.relpath(self.dir, os.path.abspath(asset_root)).replace(os.sep, "/")
            if rel != "." and not rel.startswith(".."):
                out.append(_norm(rel))
        return out

    def pick_replacement(self, builtin, entity_id):
        """Deterministic weighted pick of the prop replacing `builtin` for this entity id (None if none)."""
        cands = self.replacements.get(builtin)
        if not cands:
            return None
        total = sum(c["replace_weight"] for c in cands)
        h = int(hashlib.sha256(f"{builtin}|{entity_id}".encode("utf-8")).hexdigest()[:12], 16) / float(16 ** 12)
        t = h * total
        for c in cands:
            t -= c["replace_weight"]
            if t < 0:
                return c
        return cands[-1]

    def license_record(self, prop, asset=None):
        kind = prop["license_kind"]
        return {"path": asset or prop["glb_path"], "license": prop["license"],
                "source": f"{self.kit or 'external catalog'} ({os.path.basename(self.path or 'prop_catalog.json')}, prop {prop['id']})",
                "kind": kind, "allowed": True, "placeholder": False,
                "catalog_id": prop["id"], "res_path": self.res_path(prop),
                "visibility_range": prop["visibility_range"], "multimesh": prop["multimesh"],
                "replaces": prop["replaces"]}

    def index_records(self, asset_root=""):
        """Records for licenses.LicenseIndex so validate/export treat catalog glbs as licensed."""
        recs = []
        for p in self.props.values():
            pats = [p["glb_path"]] + [f"{pre}/{p['glb_path']}" for pre in self.asset_prefixes(asset_root)]
            for pat in pats:
                recs.append({"pattern": pat, "license": p["license"], "kind": p["license_kind"],
                             "source": f"{self.kit or 'catalog'} prop_catalog.json", "origin": "catalog"})
        return recs

    def summary(self):
        return {"path": os.path.abspath(self.path) if self.path else None, "kit": self.kit,
                "install_path": self.install_path, "props": len(self.props),
                "replaces": {k: [p["id"] for p in v] for k, v in sorted(self.replacements.items())},
                "allowed_licenses": list(self.allowed)}
