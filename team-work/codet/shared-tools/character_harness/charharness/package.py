"""Character package layout, loading and validation.

Layout (``wbt-character-package/1``)::

    <char>/
      character.json        manifest (id, names, license, original, files, assets)
      npc/<id>.json         the agentic_npc definition (exactly one is the primary character)
      world/overlay.json    optional: places + smart objects (+ events) merged onto the base world
      tests/spec.json       declarative assertions (routine, needs, smart objects, guardrails, bridge probes)
      LICENSES.md           licence log (every asset/dependency, SPDX id)
      roster_entry.txt      optional: TownRoster snippet for the game side
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from agentic_npc.errors import Issue  # noqa: E402
from agentic_npc.jsonschema_lite import validate as schema_validate  # noqa: E402

from . import OVERLAY_FORMAT, PACKAGE_FORMAT, SPEC_FORMAT
from .schemas import MANIFEST_SCHEMA, OVERLAY_SCHEMA, SPEC_SCHEMA

ALLOWED_LICENSES = frozenset({"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "Zlib", "CC0-1.0", "CC-BY-3.0", "CC-BY-4.0"})
RESERVED_NAMES = frozenset({"jules", "mara", "theo", "ines", "izack", "player"})
SAFE_REL = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_./-]*$")


class PackageError(Exception):
    def __init__(self, path: str, issues: Sequence[Issue]):
        self.path = path
        self.issues = list(issues)
        super().__init__(f"{path}: " + "; ".join(f"{i.path}: {i.message}" for i in self.issues if i.severity == "error"))


@dataclass
class Package:
    root: Path
    manifest: Dict[str, Any]
    definition: Dict[str, Any]            # raw (un-normalized) primary NPC definition
    definition_path: Path
    overlay: Dict[str, Any]
    spec: Dict[str, Any]
    extra_definitions: List[Path] = field(default_factory=list)

    @property
    def id(self) -> str:
        return self.manifest["id"]

    @property
    def engine_name(self) -> str:
        return self.manifest["engine_name"]


def _read_json(path: Path, what: str, issues: List[Issue]) -> Optional[Any]:
    if not path.is_file():
        issues.append(Issue(what, f"file not found: {path}"))
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        issues.append(Issue(what, f"invalid JSON in {path.name}: line {e.lineno} col {e.colno}: {e.msg}"))
        return None


def _safe_path(root: Path, rel: str, what: str, issues: List[Issue]) -> Optional[Path]:
    if not isinstance(rel, str) or not SAFE_REL.match(rel) or ".." in Path(rel).parts or rel.startswith("/"):
        issues.append(Issue(what, f"unsafe or invalid relative path {rel!r}"))
        return None
    p = (root / rel)
    try:
        p.resolve().relative_to(root.resolve())
    except ValueError:
        issues.append(Issue(what, f"path {rel!r} escapes the package folder"))
        return None
    return p


def load_package(path: Any) -> Package:
    """Load without semantic validation (raises PackageError for missing/invalid files)."""
    root = Path(path)
    issues: List[Issue] = []
    if not root.is_dir():
        raise PackageError(str(root), [Issue("$", "package folder not found")])
    man = _read_json(root / "character.json", "character.json", issues)
    if man is None:
        raise PackageError(str(root), issues)
    issues += [Issue("character.json" + i.path[1:], i.message, i.severity) for i in schema_validate(man, MANIFEST_SCHEMA)]
    if any(i.severity == "error" for i in issues):
        raise PackageError(str(root), issues)
    files = man["files"]
    dpath = _safe_path(root, files["definition"], "files.definition", issues)
    definition = _read_json(dpath, files["definition"], issues) if dpath else None
    overlay: Dict[str, Any] = {"format": OVERLAY_FORMAT, "places": [], "objects": []}
    if files.get("world_overlay"):
        opath = _safe_path(root, files["world_overlay"], "files.world_overlay", issues)
        ov = _read_json(opath, files["world_overlay"], issues) if opath else None
        if ov is not None:
            overlay = ov
    spec: Dict[str, Any] = {}
    spath = _safe_path(root, files["spec"], "files.spec", issues)
    sp = _read_json(spath, files["spec"], issues) if spath else None
    if sp is not None:
        spec = sp
    extra = []
    for rel in files.get("extra_definitions", []):
        p = _safe_path(root, rel, "files.extra_definitions", issues)
        if p is not None:
            extra.append(p)
    if issues or definition is None:
        raise PackageError(str(root), issues or [Issue("$", "no definition")])
    return Package(root, man, definition, dpath, overlay, spec, extra)


# ---------------------------------------------------------------- game-side name lookups (read-only)
def game_names(game_root: Path) -> Dict[str, Any]:
    """Names the game already uses: roster engine names, brain definition ids, SPOTS markers, districts, offer kinds."""
    out: Dict[str, Any] = {"roster": set(), "spots": {}, "districts": [], "offer_kinds": set(), "defs": set()}
    sc = game_root / "godot_slice" / "scripts"
    for fn in ("town_roster.gd", "npc_roster.gd"):
        f = sc / fn
        if f.is_file():
            for m in re.finditer(r'"name":\s*"([^"]+)"', f.read_text(encoding="utf-8")):
                out["roster"].add(m.group(1))
    td = sc / "town_data.gd"
    if td.is_file():
        t = td.read_text(encoding="utf-8")
        line = next((ln for ln in t.splitlines() if ln.startswith("const SPOTS")), "")
        for m in re.finditer(r'"(\w+)":\s*\[(-?[\d.]+),\s*(-?[\d.]+)', line):
            out["spots"][m.group(1)] = (float(m.group(2)), float(m.group(3)))
        dl = next((ln for ln in t.splitlines() if ln.startswith("const DISTRICTS")), "")
        for m in re.finditer(r'\["[^"]*",\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+),\s*"[^"]*",\s*"([a-z]+)"', dl):
            out["districts"].append((float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5)))
    wb = sc / "world_builder.gd"
    if wb.is_file():
        for m in re.finditer(r'add_spot\("(\w+)",\s*Vector3\((-?[\d.]+),\s*[-\d.]+,\s*(-?[\d.]+)\)', wb.read_text(encoding="utf-8")):
            out["spots"].setdefault(m.group(1), (float(m.group(2)), float(m.group(3))))
    so = sc / "smart_objects.gd"
    if so.is_file():
        t = so.read_text(encoding="utf-8")
        i = t.find("const OFFERS")
        j = t.find("\n}", i)
        out["offer_kinds"] = set(re.findall(r'^\t"(\w+)":\s*\[', t[i:j], re.M))
    for d in (game_root / "tools" / "agentic_npc_godot" / "data" / "npcs",):
        if d.is_dir():
            for f in d.glob("*.json"):
                try:
                    j = json.loads(f.read_text(encoding="utf-8"))
                    out["defs"].add(j["id"])
                    out["roster"].add(j["identity"].get("engine_name", ""))
                except Exception:
                    pass
    return out


def _base_name(s: str) -> str:
    return re.sub(r"[*]|\(.*?\)", "", s).strip().lower()


def validate_package(path: Any, game_root: Optional[Path] = None, base_world: Any = None,
                     other_packages: Sequence[Path] = ()) -> List[Issue]:
    """Every problem with a package (errors fail the harness; warnings are advice)."""
    from .runner import build_context      # late import: runner imports package
    issues: List[Issue] = []
    E = lambda p, m: issues.append(Issue(p, m))                      # noqa: E731
    W = lambda p, m: issues.append(Issue(p, m, "warning"))           # noqa: E731
    try:
        pkg = load_package(path)
    except PackageError as e:
        return e.issues
    man = pkg.manifest
    if man["format"] != PACKAGE_FORMAT:
        E("character.json.format", f"expected {PACKAGE_FORMAT!r}")
    # --- licences + originality
    if man["license"] not in ALLOWED_LICENSES:
        E("character.json.license", f"licence {man['license']!r} not allowed; use one of {sorted(ALLOWED_LICENSES)}")
    if man.get("original") is not True:
        E("character.json.original", "must be true: characters must be original (no borrowed IP)")
    for i, a in enumerate(man.get("assets", [])):
        if a["license"] not in ALLOWED_LICENSES:
            E(f"character.json.assets[{i}].license", f"{a['license']!r} not allowed ({a['path']})")
        ap = _safe_path(pkg.root, a["path"], f"assets[{i}].path", issues)
        if ap is not None and not ap.exists():
            E(f"character.json.assets[{i}].path", f"asset file missing: {a['path']}")
    lic = pkg.root / "LICENSES.md"
    if not lic.is_file():
        E("LICENSES.md", "licence log missing (list the package licence and every asset with its SPDX id)")
    else:
        txt = lic.read_text(encoding="utf-8")
        if man["license"] not in txt:
            E("LICENSES.md", f"does not mention the package licence {man['license']}")
        for a in man.get("assets", []):
            if a["path"] not in txt:
                E("LICENSES.md", f"asset {a['path']} is not logged")
    # --- identity / names
    ident = pkg.definition.get("identity", {})
    if pkg.definition.get("id") != man["id"]:
        E("npc.id", f"definition id {pkg.definition.get('id')!r} != manifest id {man['id']!r}")
    if ident.get("engine_name") != man["engine_name"]:
        E("npc.identity.engine_name", f"{ident.get('engine_name')!r} != manifest engine_name {man['engine_name']!r}")
    if _base_name(man["display_name"]) in RESERVED_NAMES or man["id"] in RESERVED_NAMES:
        E("character.json.id", "name is reserved (Jules, Mara, Theo, Ines, Izack, player)")
    taken: Dict[str, str] = {}
    if game_root is not None:
        gn = game_names(game_root)
        for r in gn["roster"]:
            taken[_base_name(r)] = f"game roster '{r}'"
        for r in gn["defs"]:
            taken[r.lower()] = "an existing brain definition"
    for other in other_packages:
        try:
            om = json.loads((Path(other) / "character.json").read_text(encoding="utf-8"))
            if Path(other).resolve() != pkg.root.resolve():
                taken[_base_name(om["display_name"])] = f"package {om['id']}"
                taken[om["id"]] = f"package {om['id']}"
        except Exception:
            pass
    for nm in (_base_name(man["display_name"]), man["id"].lower()):
        if nm in taken:
            E("character.json.display_name", f"name '{nm}' clashes with {taken[nm]}")
    # --- smart-object / overlay structure
    for i, e in enumerate(schema_validate(pkg.overlay, OVERLAY_SCHEMA)):
        issues.append(Issue("overlay" + e.path[1:], e.message, e.severity))
    for i, e in enumerate(schema_validate(pkg.spec, SPEC_SCHEMA)):
        issues.append(Issue("spec" + e.path[1:], e.message, e.severity))
    if any(i.severity == "error" for i in issues):
        return issues
    if pkg.spec.get("format") != SPEC_FORMAT:
        E("spec.format", f"expected {SPEC_FORMAT!r}")
    # --- the NPC definition against the merged world (uses the kit's schema + semantic + world + HARD RULE checks)
    try:
        ctx = build_context(pkg, base_world=base_world)
    except PackageError as e:
        return issues + e.issues
    for it in ctx.definition_issues:
        issues.append(it)
    # --- spec cross refs
    world = ctx.world
    sp = pkg.spec
    for r in sp.get("routine", []):
        if r["place"] not in world.places:
            E(f"spec.routine[{r['id']}].place", f"unknown place '{r['place']}' in the merged world")
    for oid in list(sp.get("smart_objects", {}).get("must_use", [])) + list(sp.get("smart_objects", {}).get("min_uses_per_day", {})):
        if oid not in world.objects:
            E("spec.smart_objects", f"unknown object '{oid}'")
    for f in sp.get("forbidden", []):
        if f["place"] not in world.places:
            E("spec.forbidden", f"unknown place '{f['place']}'")
    for n in sp.get("needs", {}).get("rules", {}):
        if n not in ctx.defs[0]["needs"]:
            E("spec.needs.rules", f"NPC has no need '{n}'")
    # --- game names (read-only): markers, positions, zones, offer kinds
    if game_root is not None:
        gn = game_names(game_root)
        if not gn["spots"]:
            W("game", f"no spots found under {game_root}/godot_slice/scripts (game checks skipped)")
        else:
            for p in pkg.overlay.get("places", []):
                mk = p.get("engine_spot", p["id"])
                if mk not in gn["spots"]:
                    E(f"overlay.places[{p['id']}]", f"marker '{mk}' is not a spot in town_data.gd/world_builder.gd")
                else:
                    gx, gz = gn["spots"][mk]
                    if abs(gx - p["pos"][0]) > 1.0 or abs(gz - p["pos"][1]) > 1.0:
                        E(f"overlay.places[{p['id']}].pos", f"{p['pos']} differs from the game spot ({gx}, {gz})")
                if gn["districts"] and p.get("area"):
                    x, z = p["pos"][0], p["pos"][1]
                    inside = [zz for x0, z0, x1, z1, zz in gn["districts"] if x0 <= x <= x1 and z0 <= z <= z1]
                    if inside and p["area"] not in inside:
                        E(f"overlay.places[{p['id']}].area", f"at {p['pos']} the game zone is {inside}, package says {p['area']}")
            for o in pkg.overlay.get("objects", []):
                k = o.get("kind")
                if k and gn["offer_kinds"] and k not in gn["offer_kinds"]:
                    W(f"overlay.objects[{o['id']}].kind", f"kind '{k}' is not an OFFERS key in smart_objects.gd ({sorted(gn['offer_kinds'])})")
    return issues


def has_errors(issues: Sequence[Issue]) -> bool:
    return any(i.severity == "error" for i in issues)
