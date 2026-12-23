#!/usr/bin/env python3
"""godot_asset_lint: read-only asset / import linter for Godot 4 projects.

Checks (see README.md): texture size, power-of-two, VRAM compression, mipmaps, normal-map flags,
giant files, GLB summary + embedded-texture duplicates, orphan .import files, missing res://
references, exact duplicate files, possibly-unused assets, license-log coverage, stale import
cache and repo junk.

Never writes inside the project. Exit codes: 0 ok, 1 findings at/above --fail-on, 2 bad input,
3 environment problem.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

VERSION = "1.0.0"
TOOL = "godot_asset_lint"

SEV_ORDER = {"info": 0, "warn": 1, "error": 2}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".tga", ".bmp", ".svg"}
MODEL_EXT = {".glb", ".gltf", ".obj", ".fbx"}
AUDIO_EXT = {".ogg", ".wav", ".mp3"}
FONT_EXT = {".ttf", ".otf", ".woff", ".woff2"}
TEXT_REF_EXT = (".gd", ".tscn", ".tres", ".gdshader", ".gdshaderinc", ".json", ".cfg", ".godot", ".theme")
SKIP_DIRS = {".godot", ".git", "__pycache__", ".pytest_cache"}

DEFAULT_CONFIG: Dict[str, Any] = {
    "ui_globs": ["assets/ui/**", "icon.svg"],
    "nongame_globs": ["renders/**", "logs/**", "docs/**", "addons/**", "tests/**"],
    "two_d_globs": ["assets/ui/**", "assets/cutscenes/**", "icon.svg"],
    "max_texture_dim": 2048,
    "max_texture_dim_2d": 4096,
    "giant_file_mb": 4.0,
    "giant_model_mb": 16.0,
    "license_logs": [],
    "license_ignore_globs": ["addons/**", "icon.svg", "renders/**", "logs/**", "docs/**"],
    "unused_ignore_globs": [],
    "junk_globs": ["*.tmp", "*.temp", "*~", "*.orig", "*.rej", "*.swp", "core", "core.[0-9]*",
                   "nohup.out", "*.pyc", "Thumbs.db", ".DS_Store"],
}


class LintInputError(Exception):
    pass


class LintEnvError(Exception):
    pass


def _matches(rel: str, globs: Iterable[str]) -> bool:
    for g in globs:
        if fnmatch.fnmatchcase(rel, g):
            return True
        if g.endswith("/**") and (rel == g[:-3] or rel.startswith(g[:-2])):
            return True
    return False


def _walk(root: Path) -> Iterable[Tuple[Path, List[str], List[str]]]:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        yield Path(dirpath), dirnames, sorted(filenames)


def _rel(root: Path, p: Path) -> str:
    return p.relative_to(root).as_posix()


def _mb(n: int) -> float:
    return round(n / 1e6, 2)


def _is_pot(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


def parse_import(path: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return out
    for line in text.splitlines():
        if "=" in line and not line.startswith("["):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def glb_chunks(path: Path) -> Tuple[Optional[Dict[str, Any]], bytes]:
    try:
        data = path.read_bytes()
    except OSError:
        return None, b""
    if len(data) < 20 or data[:4] != b"glTF":
        return None, b""
    try:
        clen = struct.unpack("<I", data[12:16])[0]
        j = json.loads(data[20:20 + clen].decode("utf-8"))
    except (struct.error, ValueError):
        return None, b""
    off = 20 + clen
    bin_ = b""
    if off + 8 <= len(data):
        blen, btype = struct.unpack("<I4s", data[off:off + 8])
        if btype == b"BIN\x00":
            bin_ = data[off + 8:off + 8 + blen]
    return j, bin_


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Report:
    def __init__(self) -> None:
        self.findings: List[Dict[str, Any]] = []
        self.stats: Dict[str, Any] = {}

    def add(self, check: str, severity: str, path: str, message: str, **extra: Any) -> None:
        f = {"check": check, "severity": severity, "path": path, "message": message}
        f.update(extra)
        self.findings.append(f)


def check_textures(root: Path, cfg: Dict[str, Any], rep: Report, files: List[Path]) -> None:
    try:
        from PIL import Image
    except ImportError as e:  # pragma: no cover
        raise LintEnvError("Pillow is required to read image sizes") from e
    n_img = 0
    total = 0
    for p in files:
        ext = p.suffix.lower()
        if ext not in IMAGE_EXT or ext == ".svg":
            continue
        rel = _rel(root, p)
        n_img += 1
        size = p.stat().st_size
        total += size
        try:
            with Image.open(p) as im:
                w, h = im.size
                mode = im.mode
        except Exception as e:
            rep.add("unreadable_image", "error", rel, "cannot read image: %s" % e)
            continue
        nongame = _matches(rel, cfg["nongame_globs"])
        two_d = _matches(rel, cfg["two_d_globs"]) or _matches(rel, cfg["ui_globs"])
        imp_path = p.with_name(p.name + ".import")
        imp = parse_import(imp_path) if imp_path.exists() else None

        limit = cfg["max_texture_dim_2d"] if two_d else cfg["max_texture_dim"]
        if max(w, h) > limit and not nongame:
            rep.add("texture_oversized", "warn", rel, "%dx%d exceeds %dpx on the long side" % (w, h, limit),
                    width=w, height=h, bytes=size)
        if not (_is_pot(w) and _is_pot(h)) and not two_d and not nongame:
            rep.add("texture_npot", "warn", rel,
                    "%dx%d is not power-of-two (mipmaps/VRAM compression less effective)" % (w, h),
                    width=w, height=h)
        if size > cfg["giant_file_mb"] * 1e6:
            rep.add("giant_file", "warn", rel, "%s MB image (%dx%d %s)" % (_mb(size), w, h, mode), bytes=size)
        if imp is None:
            if not nongame:
                rep.add("missing_import", "info", rel, "no .import sidecar (not imported by Godot yet, or excluded)")
            continue
        if nongame:
            continue
        cmode = imp.get("compress/mode")
        mips = imp.get("mipmaps/generate")
        nmap = imp.get("compress/normal_map")
        low = p.stem.lower()
        is_normal = bool(re.search(r"(^|[_\-])(normal|nor|nrm)([_\-.]|$)", low)) or "_nor_" in p.name.lower()
        if not two_d:
            if cmode is not None and cmode != "2":
                rep.add("texture_not_vram_compressed", "warn", rel,
                        "compress/mode=%s (3D textures should use 2 = VRAM Compressed)" % cmode, compress_mode=cmode)
            if mips == "false":
                rep.add("texture_no_mipmaps", "warn", rel,
                        "mipmaps/generate=false on a 3D texture (aliasing/shimmer at distance)")
            if is_normal and nmap == "0":
                rep.add("normal_map_flag", "warn", rel, "looks like a normal map but compress/normal_map=0")
        elif mips == "true" and _matches(rel, cfg["ui_globs"]):
            rep.add("ui_mipmaps", "info", rel, "UI texture has mipmaps on (harmless, slightly more memory)")
    rep.stats["images"] = n_img
    rep.stats["images_mb"] = _mb(total)


def check_models(root: Path, cfg: Dict[str, Any], rep: Report, files: List[Path]) -> None:
    models = []
    hashes: Dict[str, List[str]] = defaultdict(list)
    for p in files:
        if p.suffix.lower() in IMAGE_EXT:
            try:
                hashes[md5_file(p)].append(_rel(root, p))
            except OSError:
                pass
    for p in files:
        if p.suffix.lower() != ".glb":
            continue
        rel = _rel(root, p)
        size = p.stat().st_size
        j, bin_ = glb_chunks(p)
        if j is None:
            rep.add("unreadable_model", "error", rel, "not a valid GLB")
            continue
        meshes = j.get("meshes", [])
        acc = j.get("accessors", [])
        tris = prims = morphs = 0
        for m in meshes:
            for pr in m.get("primitives", []):
                prims += 1
                morphs += len(pr.get("targets", []))
                if "indices" in pr and pr["indices"] < len(acc):
                    tris += acc[pr["indices"]].get("count", 0) // 3
                elif "POSITION" in pr.get("attributes", {}):
                    tris += acc[pr["attributes"]["POSITION"]].get("count", 0) // 3
        bvs = j.get("bufferViews", [])
        img_bytes = dup_png = dup_bytes = 0
        for im in j.get("images", []):
            bv_i = im.get("bufferView")
            if bv_i is None or bv_i >= len(bvs):
                continue
            bv = bvs[bv_i]
            data = bin_[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv.get("byteLength", 0)]
            img_bytes += len(data)
            h = hashlib.md5(data).hexdigest()
            if any(str(Path(s).parent) == str(Path(rel).parent) for s in hashes.get(h, [])):
                dup_png += 1
                dup_bytes += len(data)
        imp_path = p.with_name(p.name + ".import")
        imp = parse_import(imp_path) if imp_path.exists() else {}
        lods = imp.get("meshes/generate_lods")
        models.append({"path": rel, "mb": _mb(size), "triangles": tris, "primitives": prims, "meshes": len(meshes),
                       "morph_targets": morphs, "animations": len(j.get("animations", [])),
                       "skins": len(j.get("skins", [])), "embedded_images": len(j.get("images", [])),
                       "embedded_image_mb": _mb(img_bytes), "embedded_images_with_identical_sibling_png": dup_png,
                       "generate_lods": lods})
        if size > cfg["giant_model_mb"] * 1e6:
            rep.add("giant_file", "warn", rel, "%s MB model, %s MB of it embedded textures" % (_mb(size), _mb(img_bytes)),
                    bytes=size)
        if dup_png:
            rep.add("embedded_texture_duplicate", "info", rel,
                    "%d embedded textures are byte-identical to PNG files beside the model (%s MB stored twice on disk)"
                    % (dup_png, _mb(dup_bytes)), duplicate_mb=_mb(dup_bytes))
        if lods == "false" and tris > 500:
            rep.add("lods_disabled", "warn", rel, "meshes/generate_lods=false on a %d-triangle model" % tris)
        if not imp_path.exists():
            rep.add("missing_import", "info", rel, "no .import sidecar")
    rep.stats["models"] = models


def check_import_sidecars(root: Path, rep: Report, files: List[Path]) -> None:
    names = set(files)
    orphans = 0
    for p in files:
        if p.name.endswith(".import"):
            src = p.with_name(p.name[:-len(".import")])
            if src not in names:
                orphans += 1
                rep.add("orphan_import", "warn", _rel(root, p), "sidecar without its source file %s" % src.name)
        elif p.name.endswith(".uid"):
            src = p.with_name(p.name[:-4])
            if src not in names:
                rep.add("orphan_uid", "info", _rel(root, p), ".uid sidecar without %s" % src.name)
    rep.stats["orphan_imports"] = orphans


RES_RE = re.compile(r"res://[^\s\"'\),\]\}]+")


def _strip_comment(line: str, suffix: str) -> str:
    if suffix not in (".gd", ".gdshader", ".gdshaderinc"):
        return line
    out = []
    q = None
    for ch in line:
        if q:
            out.append(ch)
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            out.append(ch)
        elif ch == "#":
            break
        else:
            out.append(ch)
    return "".join(out)


def _guarded_optional(root: Path, ref: str, srcs: List[str]) -> bool:
    for src in srcs:
        try:
            t = (root / src).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return False
        if ref not in t or not ("file_exists" in t or "ResourceLoader.exists" in t):
            return False
    return True


def check_references(root: Path, rep: Report, files: List[Path]) -> None:
    missing: Dict[str, Set[str]] = defaultdict(set)
    dynamic: Set[str] = set()
    total = 0
    for p in files:
        if not (p.name.endswith(TEXT_REF_EXT) or p.name == "project.godot"):
            continue
        rel = _rel(root, p)
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            code = _strip_comment(line, p.suffix.lower())
            for m in RES_RE.finditer(code):
                ref = m.group(0).rstrip(".:;")
                tail = code[m.end():]
                total += 1
                if ("%" in ref or "<" in ref or tail.lstrip().startswith(("+", "%")) or ref.endswith(("_", "/"))):
                    dynamic.add(ref)
                    continue
                target = root / ref[len("res://"):]
                if not target.exists():
                    # extension-less take prefix, e.g. play_take("res://audio/sfx/fight/whiff", 3) -> whiff_1.ogg
                    if not target.suffix and target.parent.is_dir() and any(
                            f.name.startswith(target.name) for f in target.parent.iterdir()):
                        continue
                    missing[ref].add(rel)
    for ref in sorted(missing):
        srcs = sorted(missing[ref])
        target = root / ref[len("res://"):]
        if all(".example." in x for x in srcs):
            rep.add("missing_reference_example", "info", ref, "referenced only by an example file", referenced_by=srcs)
        elif _guarded_optional(root, ref, srcs):
            rep.add("missing_reference_optional", "warn", ref,
                    "not found, but the code checks that it exists first (optional content)", referenced_by=srcs)
        elif not target.suffix:
            rep.add("missing_reference_optional", "warn", ref,
                    "folder or extension-less path not found (optional mount, lab path or generated folder?)",
                    referenced_by=srcs)
        else:
            rep.add("missing_reference", "error", ref, "referenced but not found", referenced_by=srcs)
    rep.stats["res_references"] = total
    rep.stats["dynamic_references_skipped"] = len(dynamic)
    rep.stats["missing_references"] = len(missing)


def check_duplicates(root: Path, cfg: Dict[str, Any], rep: Report, files: List[Path]) -> None:
    groups: Dict[str, List[Path]] = defaultdict(list)
    for p in files:
        if p.name.endswith((".import", ".uid", ".md5")):
            continue
        try:
            if p.stat().st_size < 1024:
                continue
            groups[md5_file(p)].append(p)
        except OSError:
            continue
    dups = []
    waste = 0
    for ps in groups.values():
        if len(ps) < 2:
            continue
        rels = sorted(_rel(root, p) for p in ps)
        size = ps[0].stat().st_size
        w = size * (len(ps) - 1)
        waste += w
        dups.append({"files": rels, "wasted_bytes": w})
    dups.sort(key=lambda d: (-d["wasted_bytes"], d["files"]))
    for d in dups:
        sev = "info" if all(_matches(f, cfg["nongame_globs"]) for f in d["files"]) else "warn"
        rep.add("duplicate_file", sev, d["files"][0],
                "%d identical copies, %s MB duplicated" % (len(d["files"]), _mb(d["wasted_bytes"])), copies=d["files"])
    rep.stats["duplicate_groups"] = len(dups)
    rep.stats["duplicate_wasted_mb"] = _mb(waste)


def _read_all_text(root: Path, files: List[Path]) -> Dict[str, str]:
    out = {}
    for p in files:
        if p.name.endswith(TEXT_REF_EXT) or p.suffix.lower() in (".md", ".txt", ".py", ".csv"):
            try:
                out[_rel(root, p)] = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                pass
    return out


def check_unused(root: Path, cfg: Dict[str, Any], rep: Report, files: List[Path]) -> None:
    blob = "\n".join(_read_all_text(root, files).values())
    prefixes = [pre for pre in re.findall(r"[A-Za-z0-9_\-]+(?=%s)", blob) if len(pre) >= 4]
    dir_listing = bool(re.search(r"get_files|DirAccess|\*\.", blob))
    model_bytes = []
    for m in files:
        if m.suffix.lower() == ".glb":
            try:
                model_bytes.append((m, m.read_bytes()))
            except OSError:
                pass
    unused = []
    for p in files:
        rel = _rel(root, p)
        if not rel.startswith("assets/") or p.suffix.lower() not in (IMAGE_EXT | MODEL_EXT | AUDIO_EXT):
            continue
        if _matches(rel, cfg["unused_ignore_globs"]):
            continue
        name, stem = p.name, p.stem
        if name in blob or rel in blob:
            continue
        nb = name.encode()
        if any(nb in data for m, data in model_bytes if m != p):
            continue
        if any(stem.startswith(pre) for pre in prefixes):
            continue
        parent = Path(rel).parent.as_posix()
        if dir_listing and (parent in blob or Path(rel).parent.name + "/" in blob):
            continue
        unused.append(rel)
    for rel in sorted(unused):
        rep.add("possibly_unused", "info", rel,
                "file name not found in scripts, scenes, data, docs or models (may be loaded dynamically)")
    rep.stats["possibly_unused"] = len(unused)


def check_licenses(root: Path, cfg: Dict[str, Any], rep: Report, files: List[Path]) -> None:
    logs: List[Path] = []
    for cand in ["CREDITS.txt", "docs/art_assets_and_licenses.md", "LICENSES.md", "LICENSE.md"]:
        if (root / cand).exists():
            logs.append(root / cand)
    for extra in cfg["license_logs"]:
        ep = Path(extra)
        if not ep.is_absolute():
            ep = root / ep
        if ep.exists():
            logs.append(ep)
        else:
            rep.add("license_log_missing", "warn", str(extra), "configured license log not found")
    if not logs:
        rep.add("license_log_missing", "error", ".", "no license log found (CREDITS.txt / docs/art_assets_and_licenses.md)")
        return
    text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in logs)
    rep.stats["license_logs"] = sorted({_rel(root, p) if root in p.parents else str(p) for p in logs})
    folders: Dict[str, List[str]] = defaultdict(list)
    for p in files:
        rel = _rel(root, p)
        if p.suffix.lower() not in (IMAGE_EXT | MODEL_EXT | AUDIO_EXT | FONT_EXT):
            continue
        if _matches(rel, cfg["license_ignore_globs"]):
            continue
        folders[Path(rel).parent.as_posix()].append(rel)
    uncovered = []
    for folder in sorted(folders):
        members = folders[folder]
        if folder != "." and (folder in text or (folder + "/*") in text):
            continue
        unmentioned = [m for m in members if Path(m).name not in text and m not in text]
        if not unmentioned:
            continue
        uncovered.append({"folder": folder, "files": len(unmentioned)})
        rep.add("license_unlogged", "warn", folder + "/",
                "%d asset file(s) not covered by folder or file name in the license logs" % len(unmentioned),
                examples=sorted(unmentioned)[:5])
    rep.stats["license_uncovered_folders"] = uncovered


def check_cache_and_junk(root: Path, cfg: Dict[str, Any], rep: Report, files: List[Path]) -> None:
    imp_dir = root / ".godot" / "imported"
    if imp_dir.is_dir():
        refs: Set[str] = set()
        for p in files:
            if p.name.endswith(".import"):
                try:
                    for m in re.finditer(r"\.godot/imported/([^\"\]\s,]+)", p.read_text(errors="replace")):
                        refs.add(m.group(1))
                except OSError:
                    pass
        listing = sorted(os.listdir(imp_dir))
        outs = [f for f in listing if not f.endswith(".md5")]

        def stem(f: str) -> str:
            n, rest = f.rsplit("-", 1)
            return n + "-" + rest.split(".")[0]

        ref_stems = {stem(f) for f in refs if "-" in f}
        stale = [f for f in outs if f not in refs and "-" in f and stem(f) not in ref_stems]
        extra = [f for f in outs if f not in refs and "-" in f and stem(f) in ref_stems]
        sz = lambda fs: _mb(sum((imp_dir / f).stat().st_size for f in fs))
        rep.stats["import_cache"] = {"total_mb": sz(listing), "outputs": len(outs), "referenced": len(refs),
                                     "stale_old_versions": len(stale), "stale_mb": sz(stale),
                                     "unreferenced_current_variants": len(extra), "unreferenced_current_mb": sz(extra)}
        if stale:
            rep.add("stale_import_cache", "info", ".godot/imported/",
                    "%d cached outputs (%s MB) belong to older versions or removed sources" % (len(stale), sz(stale)),
                    examples=sorted(stale)[:10])
        if extra:
            rep.add("import_cache_extra_variants", "info", ".godot/imported/",
                    "%d cached files (%s MB) sit beside current imports but are not referenced (usually the plain "
                    ".ctex left from before VRAM compression was switched on)" % (len(extra), sz(extra)),
                    examples=sorted(extra)[:5])
    junk: List[Tuple[str, int]] = []
    for p in files:
        if ".bak" in p.name:
            continue
        if _matches(p.name, cfg["junk_globs"]):
            junk.append((_rel(root, p), p.stat().st_size))
    for dirpath, dirnames, _ in os.walk(root):
        if ".godot" in Path(dirpath).parts:
            continue
        for d in dirnames:
            if d in ("__pycache__", ".pytest_cache"):
                dp = Path(dirpath) / d
                junk.append((_rel(root, dp) + "/", sum(f.stat().st_size for f in dp.rglob("*") if f.is_file())))
    logs = [p for p in files if p.suffix.lower() in (".log", ".jsonl") and ".bak" not in p.name]
    log_bytes = sum(p.stat().st_size for p in logs)
    if logs:
        rep.add("log_files", "info", "logs/" if (root / "logs").is_dir() else ".",
                "%d log files (%s MB) in the project tree" % (len(logs), _mb(log_bytes)),
                largest=[[_mb(p.stat().st_size), _rel(root, p)]
                         for p in sorted(logs, key=lambda q: (-q.stat().st_size, _rel(root, q)))[:5]])
    for rel, size in sorted(junk):
        rep.add("junk_file", "info", rel, "temp/cache file (%s MB)" % _mb(size))
    rep.stats["junk_files"] = len(junk)
    rep.stats["log_files"] = len(logs)
    rep.stats["log_mb"] = _mb(log_bytes)
    rep.stats["backup_files_kept"] = sum(1 for p in files if ".bak" in p.name)


def load_config(path: Optional[Path]) -> Dict[str, Any]:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if path is None:
        return cfg
    if not path.is_file():
        raise LintInputError("config not found: %s" % path)
    try:
        user = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise LintInputError("config is not valid JSON: %s" % e) from e
    if not isinstance(user, dict):
        raise LintInputError("config must be a JSON object")
    for k, v in user.items():
        if k not in cfg:
            raise LintInputError("unknown config key: %s" % k)
        cfg[k] = v
    return cfg


def lint_project(project: Path, cfg: Dict[str, Any]) -> Dict[str, Any]:
    if not project.is_dir():
        raise LintInputError("project folder not found: %s" % project)
    if not (project / "project.godot").is_file():
        raise LintInputError("not a Godot project (no project.godot): %s" % project)
    files: List[Path] = []
    for dirpath, _, filenames in _walk(project):
        for f in filenames:
            files.append(dirpath / f)
    files.sort(key=lambda p: _rel(project, p))
    rep = Report()
    check_textures(project, cfg, rep, files)
    check_models(project, cfg, rep, files)
    check_import_sidecars(project, rep, files)
    check_references(project, rep, files)
    check_duplicates(project, cfg, rep, files)
    check_unused(project, cfg, rep, files)
    check_licenses(project, cfg, rep, files)
    check_cache_and_junk(project, cfg, rep, files)
    rep.findings.sort(key=lambda f: (-SEV_ORDER[f["severity"]], f["check"], f["path"]))
    counts: Dict[str, int] = defaultdict(int)
    by_check: Dict[str, int] = defaultdict(int)
    for f in rep.findings:
        counts[f["severity"]] += 1
        by_check[f["check"]] += 1
    return {
        "tool": TOOL, "version": VERSION, "project": str(project),
        "summary": {"errors": counts["error"], "warnings": counts["warn"], "info": counts["info"],
                    "by_check": dict(sorted(by_check.items()))},
        "stats": rep.stats,
        "findings": rep.findings,
        "config": cfg,
    }


def render_markdown(report: Dict[str, Any], max_per_check: int = 40) -> str:
    s = report["summary"]
    lines = ["# %s report" % TOOL, "", "Project: %s  " % report["project"],
             "Findings: **%d errors**, **%d warnings**, %d info" % (s["errors"], s["warnings"], s["info"]), "",
             "| Check | Count |", "|---|---|"]
    for k, v in s["by_check"].items():
        lines.append("| %s | %d |" % (k, v))
    st = report["stats"]
    lines += ["", "## Stats", ""]
    for k in ("images", "images_mb", "orphan_imports", "res_references", "dynamic_references_skipped",
              "missing_references", "duplicate_groups", "duplicate_wasted_mb", "possibly_unused", "log_files",
              "log_mb", "junk_files", "backup_files_kept"):
        if k in st:
            lines.append("- %s: %s" % (k, st[k]))
    if "import_cache" in st:
        lines.append("- import_cache: %s" % json.dumps(st["import_cache"], sort_keys=True))
    if "license_logs" in st:
        lines.append("- license_logs: %s" % ", ".join(st["license_logs"]))
    if st.get("models"):
        lines += ["", "## Models (GLB)", "",
                  "| Model | MB | Tris | Prims | Morph targets | Anims | Embedded imgs | Embedded MB | Dup sibling PNG | LODs |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for m in st["models"]:
            lines.append("| %s | %s | %d | %d | %d | %d | %d | %s | %d | %s |" % (
                m["path"], m["mb"], m["triangles"], m["primitives"], m["morph_targets"], m["animations"],
                m["embedded_images"], m["embedded_image_mb"], m["embedded_images_with_identical_sibling_png"],
                m["generate_lods"]))
    lines += ["", "## Findings", ""]
    grouped: Dict[Tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    for f in report["findings"]:
        grouped[(f["severity"], f["check"])].append(f)
    for sev, check in sorted(grouped, key=lambda k: (-SEV_ORDER[k[0]], k[1])):
        items = grouped[(sev, check)]
        lines += ["### [%s] %s (%d)" % (sev, check, len(items)), ""]
        for f in items[:max_per_check]:
            extra = ""
            if "referenced_by" in f:
                extra = " (from " + ", ".join(f["referenced_by"][:4]) + ")"
            if "copies" in f:
                extra = " (" + ", ".join(f["copies"]) + ")"
            lines.append("- %s: %s%s" % (f["path"], f["message"], extra))
        if len(items) > max_per_check:
            lines.append("- ... %d more (see JSON)" % (len(items) - max_per_check))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog=TOOL, description="Read-only asset/import linter for Godot 4 projects.")
    ap.add_argument("project", help="Godot project folder (contains project.godot)")
    ap.add_argument("--config", help="JSON config overriding defaults")
    ap.add_argument("--license-log", action="append", default=[], help="extra license log (repeatable)")
    ap.add_argument("--out", help="folder for report.md and report.json")
    ap.add_argument("--json-out")
    ap.add_argument("--md-out")
    ap.add_argument("--fail-on", choices=["error", "warn", "never"], default="error")
    ap.add_argument("--quiet", action="store_true", help="do not print the markdown report")
    ap.add_argument("--version", action="version", version="%s %s" % (TOOL, VERSION))
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code not in (0, None) else 0
    try:
        cfg = load_config(Path(a.config) if a.config else None)
        cfg["license_logs"] = list(cfg["license_logs"]) + list(a.license_log)
        report = lint_project(Path(a.project).resolve(), cfg)
    except LintInputError as e:
        print("%s: error: %s" % (TOOL, e), file=sys.stderr)
        return 2
    except LintEnvError as e:
        print("%s: environment: %s" % (TOOL, e), file=sys.stderr)
        return 3
    md = render_markdown(report)
    js = json.dumps(report, indent=2, sort_keys=True) + "\n"
    try:
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / "report.md").write_text(md, encoding="utf-8")
            (out / "report.json").write_text(js, encoding="utf-8")
        if a.md_out:
            Path(a.md_out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.md_out).write_text(md, encoding="utf-8")
        if a.json_out:
            Path(a.json_out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.json_out).write_text(js, encoding="utf-8")
    except OSError as e:
        print("%s: cannot write report: %s" % (TOOL, e), file=sys.stderr)
        return 3
    if not a.quiet:
        print(md)
    s = report["summary"]
    if a.fail_on == "error" and s["errors"]:
        return 1
    if a.fail_on == "warn" and (s["errors"] or s["warnings"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
