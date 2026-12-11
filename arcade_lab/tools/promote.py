#!/usr/bin/env python3
"""Copy a lab cabinet into the game (Gamer Grok ONLY, after the promotion gate, spec 3.7).

    python3 tools/promote.py parry_pulse            # lint, then copy into godot_slice/arcade/approved/parry_pulse/
Copies cabinet.json, sim.gd, view.gd, view.tscn, tuning.json, README.md (never bots.gd or reports), rewrites
res://cabinets/<id>/ -> res://arcade/approved/<id>/ and adds the id to godot_slice/arcade/approved/index.json.
Back up godot_slice first (standing rule).
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lint_cabinet import LAB, lint  # noqa: E402

SLICE = os.path.abspath(os.path.join(LAB, "..", "godot_slice"))
FILES = ["cabinet.json", "sim.gd", "view.gd", "view.tscn", "tuning.json", "README.md"]

cid = sys.argv[1]
f = lint(cid)
if f:
    print("\n".join(f))
    sys.exit("PROMOTE_REFUSED lint failed")
src = os.path.join(LAB, "cabinets", cid)
dst = os.path.join(SLICE, "arcade", "approved", cid)
os.makedirs(dst, exist_ok=True)
for fn in FILES:
    p = os.path.join(src, fn)
    if not os.path.exists(p):
        continue
    t = open(p).read().replace("res://cabinets/%s/" % cid, "res://arcade/approved/%s/" % cid)
    open(os.path.join(dst, fn), "w").write(t)
idx_p = os.path.join(SLICE, "arcade", "approved", "index.json")
idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {"approved": [], "note": "Only ids listed here load in the game (ArcadeHost). Gamer Grok edits this file."}
if cid not in idx["approved"]:
    idx["approved"].append(cid)
json.dump(idx, open(idx_p, "w"), indent=2)
open(idx_p, "a").write("\n")
print("PROMOTED %s -> %s" % (cid, dst))
