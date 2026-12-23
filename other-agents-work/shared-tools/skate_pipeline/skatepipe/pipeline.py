"""Stage orchestration shared by the CLI and the tests."""
from __future__ import annotations

import hashlib
import json
import os
import time
from typing import Dict, List, Optional

from . import __version__, anim_gen, graph as graph_mod, runner, scanner
from .world import HarborWorld, ValleyWorld

DEFAULT_SLICE = "/workspace/college-hacker-game/godot_slice"
DEFAULT_KIT = "/workspace/college-hacker-game/art-work/world_kit"

# showcase runs (telemetry kept + signature clips): preference order per family
SHOWCASE = [
    ("grind", "harbor_end", "grind_50", ["route:L797:6~rev", "ledge:2:edge0", "rail:0", "ledge:0:edge0"]),
    ("grind_board", "harbor_end", "grind_board", ["rail:0", "rail:1", "rail:5"]),
    ("gap_kickflip", "harbor_end", "kickflip", ["stairset:Hill Stairs", "stairset:Laundromat stairs"]),
    ("stair_gap", "harbor_end", "stair_gap", ["stairset:Hill Stairs", "stairset:Laundromat stairs"]),
    ("stairs_roll", "harbor_end", "stair_roll", ["stairset:Hill Stairs"]),
    ("manual", "harbor_end", "manual", ["manualpad:ledge:5", "manualpad:ledge:2", "manualpad:ledge:0"]),
    ("drop_ollie", "harbor_end", "ollie", ["platform:Boardwalk:edge0:1", "platform:Pier:edge1:0"]),
    ("curb_hop", "harbor_end", "curb_hop", ["platform:Boardwalk:edge0:1", "platform:Pier:edge1:0"]),
    ("bail", "harbor_end", "bail_forced", ["platform:Boardwalk:edge0:1", "platform:Pier:edge1:0"]),
    ("bank", "harbor_end", "bank_ride", ["qpipe:0", "qpipe:1"]),
    ("cruise", "valley", "cruise", ["deck:footbridge:deck"]),
    ("valley_grind", "valley", "grind_50", ["footbridge:railL", "footbridge:railR"]),
    ("valley_carve", "valley", "carve", ["trail:seg06", "trail:seg10"]),
]


def world_version(scan: dict) -> str:
    h = hashlib.sha256()
    # content-addressed: file names + sha256 only, so the same data gives the same seeds from any checkout path
    for s in sorted(scan.get("sources", []), key=lambda s: (os.path.basename(s["path"]), s["sha256"])):
        h.update((os.path.basename(s["path"]) + ":" + s["sha256"]).encode())
    return h.hexdigest()[:16]


def load_worlds(scan: dict, slice_dir: Optional[str], kit_dir: Optional[str]) -> Dict[str, object]:
    w = {}
    if "harbor_end" in scan["domains"]:
        w["harbor_end"] = HarborWorld(slice_dir or DEFAULT_SLICE)
    if "valley" in scan["domains"]:
        w["valley"] = ValleyWorld(kit_dir or DEFAULT_KIT)
    return w


def write_json(path, obj, indent=1):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", newline="\n") as f:
        json.dump(obj, f, indent=indent, sort_keys=True)


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, separators=(",", ":"), sort_keys=True) + "\n")


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def run_suite(scan: dict, graph: dict, worlds: dict, out_dir: str, k_seeds=8, bands=("slow", "med", "fast"),
              kinds=None, limit=None, domains=None, telemetry="showcase", progress=None) -> dict:
    wv = world_version(scan)
    th = scan["thresholds"]
    results, positions = [], {}
    keep: Dict[str, List[dict]] = {}
    showcase_ids = {}
    t0 = time.time()
    for dom in sorted(graph["domains"]):
        if domains and dom not in domains:
            continue
        gdom = graph["domains"][dom]
        nodes = {n["id"]: n for n in gdom["nodes"]}
        specs = runner.plan_suite(gdom, scan["domains"][dom], dom, wv, k_seeds, bands, kinds, limit)
        for i, sp in enumerate(specs):
            res, ticks = runner.run_one(worlds[dom], nodes, sp, th, record=True)
            results.append(res)
            bad = next((t for t in ticks if t["state"] == "bail" or "wall_hit" in t["events"] or "stuck" in t["events"]), ticks[-1] if ticks else None)
            positions[sp.run_id] = bad["pos"] if bad else None
            if telemetry == "all":
                write_jsonl(os.path.join(out_dir, "telemetry", sp.file_stem + ".jsonl"), ticks)
            elif telemetry == "showcase":
                for fam, d, man, prefs in SHOWCASE:
                    if d != dom or man != sp.maneuver or fam in showcase_ids:
                        continue
                    fid = sp.edge.get("feature", "") + ("~rev" if sp.edge.get("direction") == "rev" else "")
                    if fid in prefs and sp.band == "med" and sp.k == 0:
                        want_pass = man != "bail_forced"
                        ok = (res["outcome"] == "PASS") if want_pass else (res["outcome"] == "BAIL")
                        if ok:
                            prev = keep.get(fam)
                            rank = prefs.index(fid)
                            if prev is None or rank < showcase_ids.get(fam + "#rank", 99):
                                keep[fam] = ticks
                                showcase_ids[fam + "#rank"] = rank
                                showcase_ids[fam + "#run"] = sp.run_id
            if progress and i % 200 == 0:
                progress("%s %d/%d (%.0fs)" % (dom, i, len(specs), time.time() - t0))
    # fallbacks: any PASS (med, k0) of the family maneuver when none of the preferred features passed
    if telemetry == "showcase":
        for fam, d, man, prefs in SHOWCASE:
            if fam in keep:
                continue
            cand = sorted((r for r in results if r["run"].startswith(d + "/") and r["maneuver"] == man and r["band"] == "med"
                           and r["k"] == 0 and r["outcome"] == ("BAIL" if man == "bail_forced" else "PASS")), key=lambda r: r["run"])
            if cand:
                r = cand[0]
                gdom = graph["domains"][d]
                e = next(e for e in gdom["edges"] if e["id"] == r["edge"])
                feats = {f["id"]: f for f in scan["domains"][d]["features"]}
                sp = runner.RunSpec(d, e, man, "med", 0, int(r["seed"]), feats.get(e.get("feature")))
                _, ticks = runner.run_one(worlds[d], {n["id"]: n for n in gdom["nodes"]}, sp, th, record=True)
                keep[fam] = ticks
                showcase_ids[fam + "#run"] = sp.run_id
        index = []
        for fam, ticks in sorted(keep.items()):
            stem = runner.RunSpec.__new__(runner.RunSpec)
            rid = showcase_ids[fam + "#run"]
            fname = "".join(c if c.isalnum() or c in "-_." else "_" for c in rid.replace("/", "__")) + ".jsonl"
            write_jsonl(os.path.join(out_dir, "telemetry", fname), ticks)
            index.append({"family": fam, "run": rid, "file": "telemetry/" + fname, "ticks": len(ticks),
                          "telemetry_hash": next(r.get("telemetry_hash") for r in results if r["run"] == rid) if any(r["run"] == rid for r in results) else None})
        write_json(os.path.join(out_dir, "telemetry", "index.json"), index)
    rep = runner.suite_report(results)
    rep.update({"world_version": wv, "k_seeds": k_seeds, "bands": list(bands), "wall_time_s": round(time.time() - t0, 1),
                "tick_hz": runner.TICK_HZ, "backend": "offline (player.gd constants)"})
    write_json(os.path.join(out_dir, "skate_report.json"), rep)
    write_json(os.path.join(out_dir, "snags.json"), runner.snags(results, positions))
    write_jsonl(os.path.join(out_dir, "runs.jsonl"), [{k: v for k, v in r.items() if k != "events"} for r in results])
    return rep


def export_anim(scan: dict, worlds: dict, telemetry_dir: str, out_dir: str, report: Optional[dict] = None) -> dict:
    idx_path = os.path.join(telemetry_dir, "index.json")
    with open(idx_path) as f:
        index = json.load(f)
    runs = {}
    for it in index:
        runs[it["family"]] = read_jsonl(os.path.join(os.path.dirname(telemetry_dir), it["file"]) if not os.path.isabs(it["file"]) else it["file"])
    clips = anim_gen.template_clips(runs)
    fit = {}
    stairs = scan["domains"].get("harbor_end", {}).get("features", [])
    stairs_info = None
    if "harbor_end" in worlds:
        stairs_info = worlds["harbor_end"].stairs_info
    rows = {(r["edge"], r["maneuver"], r["band"]): r for r in (report or {}).get("rows", [])}
    for it in index:
        ticks = runs[it["family"]]
        parts = it["run"].split("/")
        name = "sig_" + "".join(c if c.isalnum() else "_" for c in (parts[1] + "_" + parts[2] + "_" + parts[3])).strip("_").lower()
        name = name.replace("__", "_")
        env = {"entry_speed": [ticks[0]["speed"], ticks[0]["speed"]], "lateral_tolerance_m": 0.3, "run": it["run"]}
        c = anim_gen.signature_clip(name, ticks, env)
        dom = parts[0]
        fit[name] = anim_gen.fit_check(c, ticks, worlds[dom], stairs_info if dom == "harbor_end" else None)
        clips.append(c)
    man = anim_gen.export(clips, out_dir, fit)
    return man


def scan_and_graph(slice_dir, kit_dir, thresholds=None):
    sc = scanner.scan(slice_dir, kit_dir, thresholds)
    worlds = load_worlds(sc, slice_dir, kit_dir)
    gr = graph_mod.build(sc, slice_dir, kit_dir, worlds)
    return sc, gr, worlds


def summary_md(scan: dict, graph: dict, rep: dict, man: dict, wall: float, godot: Optional[dict] = None) -> str:
    L = ["# Skate pipeline vertical slice", "",
         "skatepipe %s · world_version `%s` · %d seeds × %s · %.0f s wall" % (__version__, rep.get("world_version"), rep.get("k_seeds", 0),
                                                                          "/".join(rep.get("bands", [])), wall), "",
         "## S0 scan (real data)", ""]
    for s in scan["sources"]:
        L.append("- `%s` (%s) sha256 `%s`" % (s["path"], s["role"], s["sha256"][:12]))
    L += ["", "| domain | feature counts |", "|---|---|"]
    for d, c in scan["counts"].items():
        L.append("| %s | %s |" % (d, ", ".join("%s %d" % kv for kv in sorted(c.items()))))
    v = scan["domains"].get("valley")
    if v:
        hf = v["heightfield"]
        L += ["", "Valley heightfield: %d cells @ %.0f m, rollable (grade ≤ %.2f) %.1f %%, grade p50 %.3f / p90 %.3f, cliff cells %d." % (
            hf["cells"], hf["spacing_m"], scan["thresholds"]["roll_max_grade"], 100 * hf["rollable_fraction"], hf["grade_p50"], hf["grade_p90"], hf["cliff_cells"])]
        if v.get("trail_check"):
            tc = v["trail_check"]
            L.append("Trail polyline vs r16: %d points, mean |dy| %.3f m, max |dy| %.2f m (kit: %.0f m, median grade %.1f %%)." % (
                tc["points"], tc["mean_abs_dy"], tc["max_abs_dy_vs_r16"], tc["kit_stats"]["length_m"], tc["kit_stats"]["median_grade_pct_30m"]))
    L += ["", "## S1 graph", "", "| domain | nodes | edges | edge kinds | reachable feature edges | unreachable |", "|---|---|---|---|---|---|"]
    for d, g in graph["domains"].items():
        r = g["reachability"]
        L.append("| %s | %d | %d | %s | %d | %d |" % (d, len(g["nodes"]), len(g["edges"]), ", ".join("%s %d" % kv for kv in sorted(g["edge_kinds"].items())),
                                                    len(r["coverage_universe"]), len(r["unreachable_feature_edges"])))
    L += ["", "## S2/S3 suite", "", "%d runs, pass rate %.1f %%: %s" % (rep["runs"], 100 * rep["pass_rate"], ", ".join("%s %d" % kv for kv in sorted(rep["outcomes"].items()))), ""]
    agg = {}
    for row in rep["rows"]:
        k = (row["kind"], row["maneuver"])
        a = agg.setdefault(k, {"runs": 0, "pass": 0.0, "out": {}})
        a["runs"] += row["runs"]
        a["pass"] += row["pass_rate"] * row["runs"]
        for o, n in row["outcomes"].items():
            a["out"][o] = a["out"].get(o, 0) + n
    L += ["| edge kind | maneuver | runs | pass % | outcomes |", "|---|---|---|---|---|"]
    for (k, m), a in sorted(agg.items()):
        L.append("| %s | %s | %d | %.0f | %s |" % (k, m, a["runs"], 100 * a["pass"] / a["runs"], ", ".join("%s %d" % kv for kv in sorted(a["out"].items()))))
    L += ["", "## S4 clips", "", "%d clips (`anim/skate_gen.tres` node tracks, `anim/skate_gen_bone.tres` prop_board bone) · fps %d" % (len(man["clips"]), man["fps"]), "",
          "| clip | family | length s | keys | fit check |", "|---|---|---|---|---|"]
    for c in man["clips"]:
        fc = c.get("fit_check") or {}
        fit = "—" if not fc.get("checked") else ("green" if fc.get("green") else "flag: clip %d float %d foot %d timing %d stairs-gap %.2f m" % (
            fc["clip_violations"], fc["float_violations"], fc["foot_socket_violations"], fc["timing_max_ticks"], fc["visual_stairs_gap_m"]))
        L.append("| %s | %s | %.3f | %d | %s |" % (c["name"], c["family"], c["length"], c["keys"], fit))
    gaps = [(c["name"], c["fit_check"]["visual_stairs_gap_m"]) for c in man["clips"] if (c.get("fit_check") or {}).get("visual_stairs_gap_m")]
    if gaps:
        L += ["", "Visual-vs-collision stairs gap (wheels ride the smooth slab, the drawn treads sit up to one riser above): " +
              ", ".join("%s %.3f m" % g for g in gaps)]
    if godot:
        L += ["", "## Godot verification", ""]
        if godot.get("skipped"):
            L.append("Skipped: " + godot["skipped"])
        else:
            v = godot.get("verify") or {}
            L.append("%s · clean scratch project · node clips %s/%d, bone clips %s/%d, events %s/%s, errors %d, warnings %d → **%s**" % (
                godot.get("godot"), v.get("clips"), len(man["clips"]), v.get("bone_clips"), len(man["clips"]), v.get("events_fired"),
                v.get("events_expected"), len(godot.get("errors", [])), len(godot.get("warnings", [])), "PASS" if godot.get("ok") else "FAIL"))
    return "\n".join(L) + "\n"


GODOT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "godot")


def godot_verify(anim_dir: str, godot_bin: str, scratch: str, timeout=300) -> dict:
    """Copy the clips + rig into a clean scratch Godot project, import, run verify_clips.gd headless.
    Returns {"ok", "errors", "warnings", "verify": {...}, "log": path}. Never touches any other project."""
    import re
    import shutil
    import subprocess
    if os.path.exists(scratch):
        shutil.rmtree(scratch)
    dst = os.path.join(scratch, "skate_gen")
    os.makedirs(dst)
    with open(os.path.join(scratch, "project.godot"), "w", newline="\n") as f:
        f.write('config_version=5\n\n[application]\n\nconfig/name="skate_gen_verify"\nconfig/features=PackedStringArray("4.7")\n')
    for fn in ("skate_gen.tres", "skate_gen_bone.tres", "skate_clips.json"):
        shutil.copy(os.path.join(anim_dir, fn), dst)
    for fn in ("skate_rig.gd", "skate_rig_test.tscn", "verify_clips.gd"):
        shutil.copy(os.path.join(GODOT_DIR, fn), dst)
    shutil.copytree(os.path.join(anim_dir, "clips"), os.path.join(dst, "clips"))
    logs = []
    for args in (["--headless", "--path", scratch, "--import"],
                 ["--headless", "--path", scratch, "-s", "res://skate_gen/verify_clips.gd"]):
        p = subprocess.run([godot_bin] + args, capture_output=True, text=True, timeout=timeout)
        logs.append("$ godot %s\n(exit %d)\n%s\n%s" % (" ".join(args), p.returncode, p.stdout, p.stderr))
    text = "\n".join(logs)
    log_path = os.path.join(scratch, "verify.log")
    with open(log_path, "w") as f:
        f.write(text)
    errors = [l for l in text.splitlines() if re.match(r"\s*(ERROR|SCRIPT ERROR|USER ERROR)", l)]
    warnings = [l for l in text.splitlines() if re.match(r"\s*(WARNING|USER WARNING|SCRIPT WARNING)", l)]
    m = re.search(r"SKATE_VERIFY (\{.*\})", text)
    verify = json.loads(m.group(1)) if m else None
    return {"ok": bool(verify and verify.get("ok")) and not errors and not warnings, "errors": errors, "warnings": warnings,
            "verify": verify, "log": log_path, "godot": subprocess.run([godot_bin, "--version"], capture_output=True, text=True).stdout.strip()}
