#!/usr/bin/env python3
"""Static lint for a cabinet (spec 3.6 step 3). Defence in depth, NOT a sandbox.

    python3 tools/lint_cabinet.py parry_pulse        # exit 0 clean, 1 findings
sim.gd must be pure logic: no OS./Time./Engine./FileAccess/DirAccess/HTTP/JavaScriptBridge/ClassDB.instantiate,
no load()/preload() at all, no Node/scene-tree access, and it must extend ArcadeSim.
view.gd may draw, but may not touch files, network, OS, or load anything outside its own folder.
"""
import json
import os
import re
import sys

LAB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
COMMON = [r"\bOS\.", r"\bTime\.", r"\bFileAccess\b", r"\bDirAccess\b", r"\bHTTPRequest\b", r"\bHTTPClient\b", r"\bStreamPeer",
          r"\bTCPServer\b", r"\bPacketPeer", r"\bJavaScriptBridge\b", r"ClassDB\.instantiate", r"\bExpression\b", r"\bGDScript\.new",
          r"\bResourceSaver\b", r"\bProjectSettings\b", r"\bInput\.", r"\bThread\b", r"\bOS\b"]
SIM_ONLY = [r"\bload\(", r"\bpreload\(", r"\bget_tree\(", r"\bget_node", r"\bEngine\.", r"\bextends\s+Node", r"\bNode\.new", r"\brandomize\(", r"\brandf\(\)\s*$"]
REQUIRED = ["cabinet.json", "sim.gd", "view.tscn", "README.md", "tuning.json"]


def lint(cid):
    d = os.path.join(LAB, "cabinets", cid)
    out = []
    for f in REQUIRED:
        if not os.path.exists(os.path.join(d, f)):
            out.append("missing %s" % f)
    try:
        m = json.load(open(os.path.join(d, "cabinet.json")))
        for k in ("id", "title", "version", "tick_hz", "inputs", "tunables"):
            if k not in m:
                out.append("cabinet.json: missing %s" % k)
        if m.get("id") != cid:
            out.append("cabinet.json: id %r != folder %r" % (m.get("id"), cid))
        if m.get("tick_hz") != 60:
            out.append("cabinet.json: tick_hz must be 60")
        # optional "mechanic": names the P5 tuning pack (data/tuning/<mechanic>.json); arcade_list reports it, falling back to id
        if "mechanic" in m and (not isinstance(m["mechanic"], str) or not re.fullmatch(r"[a-z][a-z0-9_]*", m["mechanic"])):
            out.append("cabinet.json: mechanic must be a lower_snake_case string (e.g. \"dive_melee\")")
    except Exception as e:
        out.append("cabinet.json: %s" % e)
    for fn, pats in (("sim.gd", COMMON + SIM_ONLY), ("view.gd", COMMON)):
        p = os.path.join(d, fn)
        if not os.path.exists(p):
            continue
        for i, line in enumerate(open(p), 1):
            code = line.split("#", 1)[0]
            for pat in pats:
                if re.search(pat, code):
                    out.append("%s:%d forbidden %s: %s" % (fn, i, pat, line.strip()[:90]))
            for m in re.finditer(r'res://[^"\']+', code):
                if not m.group(0).startswith("res://cabinets/%s/" % cid):
                    out.append("%s:%d path outside the cabinet: %s" % (fn, i, m.group(0)))
    sim = open(os.path.join(d, "sim.gd")).read() if os.path.exists(os.path.join(d, "sim.gd")) else ""
    if not re.search(r"^extends\s+ArcadeSim\b", sim, re.M):
        out.append("sim.gd must start with 'extends ArcadeSim'")
    if re.search(r"^class_name\b", sim, re.M):
        out.append("sim.gd must not declare class_name (cabinets load by path)")
    return out


if __name__ == "__main__":
    cid = sys.argv[1] if len(sys.argv) > 1 else "parry_pulse"
    f = lint(cid)
    for x in f:
        print("LINT", x)
    print("LINT_OK %s" % cid if not f else "LINT_FAIL %s (%d)" % (cid, len(f)))
    sys.exit(1 if f else 0)
