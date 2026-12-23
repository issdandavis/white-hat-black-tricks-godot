#!/usr/bin/env python3
"""scene_budget: per-scene performance budget report for Godot 4 projects (read-only).

Two sources, combined when both are given:
  * static: parses .tscn files (nodes, instances, lights, shadow casters) and, because many
    projects build scenes in code, counts node/light constructors in .gd scripts as a
    project-wide "code-built" estimate.
  * runtime: a JSON written by capture_counts.gd (run by the engine owner) with real node,
    light, shadow-caster, mesh and draw-call counts per scene.

Exit codes: 0 within budget, 1 over budget, 2 bad input, 3 environment problem.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

VERSION = "1.0.0"
TOOL = "scene_budget"

LIGHT_TYPES = ("OmniLight3D", "SpotLight3D", "DirectionalLight3D", "Light3D", "Light2D",
               "PointLight2D", "DirectionalLight2D")
MESH_TYPES = ("MeshInstance3D", "MultiMeshInstance3D", "CSGBox3D", "CSGSphere3D", "CSGCylinder3D",
              "CSGMesh3D", "CSGCombiner3D", "CSGPolygon3D", "GridMap", "Sprite3D", "Label3D")

DEFAULT_BUDGET: Dict[str, float] = {
    "nodes": 6000,
    "lights": 64,
    "shadow_lights": 12,
    "mesh_instances": 3000,
    "draw_calls": 1500,
    "primitives": 3000000,
}

NODE_RE = re.compile(r'^\[node\s+(.*)\]\s*$')
ATTR_RE = re.compile(r'(\w+)="([^"]*)"')


class InputError(Exception):
    pass


def parse_tscn(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    nodes: List[Dict[str, Any]] = []
    cur: Optional[Dict[str, Any]] = None
    ext: Dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("[ext_resource"):
            attrs = dict(ATTR_RE.findall(line))
            if "id" in attrs:
                ext[attrs["id"]] = attrs.get("path", "")
            cur = None
            continue
        m = NODE_RE.match(line)
        if m:
            attrs = dict(ATTR_RE.findall(m.group(1)))
            cur = {"name": attrs.get("name", ""), "type": attrs.get("type"), "instance": None,
                   "props": {}}
            im = re.search(r'instance=ExtResource\("?([^")]+)"?\)', m.group(1))
            if im:
                cur["instance"] = ext.get(im.group(1), im.group(1))
            nodes.append(cur)
            continue
        if line.startswith("["):
            cur = None
            continue
        if cur is not None and "=" in line:
            k, v = line.split("=", 1)
            cur["props"][k.strip()] = v.strip()
    lights = [n for n in nodes if n["type"] in LIGHT_TYPES]
    shadow_lights = [n for n in lights if n["props"].get("shadow_enabled") == "true"]
    casters = [n for n in nodes if n["type"] in MESH_TYPES
               and n["props"].get("cast_shadow", "1") not in ("0",)]
    instances = [n["instance"] for n in nodes if n["instance"]]
    scripts = re.findall(r'\[ext_resource[^\]]*type="Script"[^\]]*path="([^"]+)"', text)
    return {"nodes": len(nodes), "lights": len(lights),
            "lights_by_type": dict(sorted(_count(n["type"] for n in lights).items())),
            "shadow_lights": len(shadow_lights), "mesh_instances": sum(1 for n in nodes if n["type"] in MESH_TYPES),
            "shadow_casters": len(casters), "instances": sorted(instances), "scripts": sorted(set(scripts)),
            "types": dict(sorted(_count(n["type"] or "instance" for n in nodes).items()))}


def _count(it) -> Dict[str, int]:
    c: Dict[str, int] = defaultdict(int)
    for x in it:
        c[x] += 1
    return c


CTOR_RE = re.compile(r'\b(' + "|".join(LIGHT_TYPES + MESH_TYPES + (
    "Node3D", "StaticBody3D", "Area3D", "CharacterBody3D", "RigidBody3D", "CollisionShape3D",
    "WorldEnvironment", "Camera3D", "GPUParticles3D", "CPUParticles3D", "Decal", "Label3D",
    "AudioStreamPlayer3D", "AnimationPlayer", "Skeleton3D")) + r')\.new\(')


def scan_scripts(project: Path) -> Dict[str, Any]:
    per_file: Dict[str, Dict[str, int]] = {}
    shadow_on: Dict[str, int] = {}
    for dirpath, dirnames, filenames in os.walk(project):
        dirnames[:] = sorted(d for d in dirnames if d not in (".godot", ".git"))
        for f in sorted(filenames):
            if not f.endswith(".gd"):
                continue
            p = Path(dirpath) / f
            rel = p.relative_to(project).as_posix()
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            code = "\n".join(l.split("#", 1)[0] if '"' not in l.split("#", 1)[0] else l for l in text.splitlines())
            c = _count(m.group(1) for m in CTOR_RE.finditer(code))
            if c:
                per_file[rel] = dict(sorted(c.items()))
            n = len(re.findall(r'shadow_enabled\s*=\s*true', code))
            if n:
                shadow_on[rel] = n
    totals = _count([])
    for c in per_file.values():
        for k, v in c.items():
            totals[k] += v
    lights = sum(v for k, v in totals.items() if k in LIGHT_TYPES)
    return {"constructor_totals": dict(sorted(totals.items())), "light_constructors": lights,
            "shadow_enabled_assignments": sum(shadow_on.values()),
            "shadow_enabled_by_file": dict(sorted(shadow_on.items())),
            "per_file": dict(sorted(per_file.items()))}


def load_budget(path: Optional[Path]) -> Dict[str, float]:
    b = dict(DEFAULT_BUDGET)
    if path is None:
        return b
    if not path.is_file():
        raise InputError("budget file not found: %s" % path)
    try:
        user = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise InputError("budget file is not valid JSON: %s" % e)
    for k, v in user.items():
        if k not in b:
            raise InputError("unknown budget key: %s" % k)
        b[k] = float(v)
    return b


def load_runtime(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        raise InputError("runtime capture not found: %s" % path)
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise InputError("runtime capture is not valid JSON: %s" % e)
    if not isinstance(d, dict) or "scenes" not in d:
        raise InputError("runtime capture must be an object with a 'scenes' list")
    return d


def analyse(project: Path, budget: Dict[str, float], runtime: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not project.is_dir() or not (project / "project.godot").is_file():
        raise InputError("not a Godot project: %s" % project)
    scenes = []
    for dirpath, dirnames, filenames in os.walk(project):
        dirnames[:] = sorted(d for d in dirnames if d not in (".godot", ".git"))
        for f in sorted(filenames):
            if f.endswith(".tscn"):
                p = Path(dirpath) / f
                info = parse_tscn(p)
                info["scene"] = "res://" + p.relative_to(project).as_posix()
                scenes.append(info)
    scenes.sort(key=lambda s: s["scene"])
    scripts = scan_scripts(project)
    over: List[Dict[str, Any]] = []
    rt_rows = []
    if runtime:
        for s in runtime["scenes"]:
            row = dict(s)
            row_over = []
            for key in ("nodes", "lights", "shadow_lights", "mesh_instances", "draw_calls", "primitives"):
                if key in s and s[key] is not None and float(s[key]) > budget[key]:
                    row_over.append({"metric": key, "value": s[key], "budget": budget[key]})
            row["over_budget"] = row_over
            over += [dict(o, scene=s.get("scene")) for o in row_over]
            rt_rows.append(row)
        rt_rows.sort(key=lambda r: str(r.get("scene")))
    code_built = all(s["nodes"] <= 2 for s in scenes if not s["scene"].startswith("res://addons/"))
    return {"tool": TOOL, "version": VERSION, "project": str(project), "budget": budget,
            "scenes_static": scenes, "scripts": scripts, "runtime": rt_rows,
            "runtime_meta": {k: v for k, v in (runtime or {}).items() if k != "scenes"},
            "scenes_are_code_built": code_built,
            "over_budget": over,
            "summary": {"scenes": len(scenes), "runtime_scenes": len(rt_rows), "over_budget": len(over),
                        "static_nodes_total": sum(s["nodes"] for s in scenes),
                        "light_constructors_in_scripts": scripts["light_constructors"]}}


def render_markdown(rep: Dict[str, Any]) -> str:
    s = rep["summary"]
    L = ["# %s report" % TOOL, "", "Project: %s  " % rep["project"],
         "Scenes: %d (.tscn). Runtime captures: %d. Over budget: %d" % (s["scenes"], s["runtime_scenes"], s["over_budget"]),
         "", "Budget: " + ", ".join("%s %g" % (k, v) for k, v in sorted(rep["budget"].items())), ""]
    if rep["scenes_are_code_built"]:
        L += ["Note: the game scenes contain only a root node; the world is built in GDScript at run time. "
              "Static .tscn counts therefore say little, and the script constructor counts below are a "
              "project-wide lower bound (a constructor inside a loop runs many times). Use the runtime capture "
              "for real per-scene numbers.", ""]
    if rep["runtime"]:
        L += ["## Runtime capture", ""]
        meta = rep["runtime_meta"]
        if meta:
            L += ["Capture: " + ", ".join("%s=%s" % (k, meta[k]) for k in sorted(meta)), ""]
        L += ["| Scene | Nodes | Lights | Shadow lights | Mesh instances | Shadow casters | Draw calls | Primitives | Over budget |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in rep["runtime"]:
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                r.get("scene"), r.get("nodes", ""), r.get("lights", ""), r.get("shadow_lights", ""),
                r.get("mesh_instances", ""), r.get("shadow_casters", ""), r.get("draw_calls", ""),
                r.get("primitives", ""), ", ".join(o["metric"] for o in r["over_budget"]) or "-"))
        L.append("")
    L += ["## Static .tscn counts", "", "| Scene | Nodes | Lights | Shadow lights | Mesh instances | Instances |",
          "|---|---|---|---|---|---|"]
    for sc in rep["scenes_static"]:
        L.append("| %s | %d | %d | %d | %d | %d |" % (sc["scene"], sc["nodes"], sc["lights"], sc["shadow_lights"],
                                                    sc["mesh_instances"], len(sc["instances"])))
    sc = rep["scripts"]
    L += ["", "## Code-built nodes (GDScript constructors, project-wide)", "",
          "Light constructors: %d. shadow_enabled = true assignments: %d" % (
              sc["light_constructors"], sc["shadow_enabled_assignments"]), "",
          "| Type | Constructors |", "|---|---|"]
    for k, v in sc["constructor_totals"].items():
        L.append("| %s | %d |" % (k, v))
    L += ["", "| Script | Light constructors |", "|---|---|"]
    for f, c in sc["per_file"].items():
        n = sum(v for k, v in c.items() if k in LIGHT_TYPES)
        if n:
            L.append("| %s | %d (%s) |" % (f, n, ", ".join("%s %d" % (k, v) for k, v in c.items() if k in LIGHT_TYPES)))
    return "\n".join(L) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog=TOOL, description="Per-scene performance budget report for Godot 4 projects.")
    ap.add_argument("project")
    ap.add_argument("--budget", help="JSON budget overrides")
    ap.add_argument("--runtime", help="JSON written by capture_counts.gd")
    ap.add_argument("--out", help="folder for report.md and report.json")
    ap.add_argument("--json-out")
    ap.add_argument("--md-out")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--version", action="version", version="%s %s" % (TOOL, VERSION))
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code not in (0, None) else 0
    try:
        budget = load_budget(Path(a.budget) if a.budget else None)
        rt = load_runtime(Path(a.runtime)) if a.runtime else None
        rep = analyse(Path(a.project).resolve(), budget, rt)
    except InputError as e:
        print("%s: error: %s" % (TOOL, e), file=sys.stderr)
        return 2
    md = render_markdown(rep)
    js = json.dumps(rep, indent=2, sort_keys=True) + "\n"
    try:
        if a.out:
            o = Path(a.out)
            o.mkdir(parents=True, exist_ok=True)
            (o / "report.md").write_text(md, encoding="utf-8")
            (o / "report.json").write_text(js, encoding="utf-8")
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
    return 1 if rep["over_budget"] else 0


if __name__ == "__main__":
    sys.exit(main())
