#!/usr/bin/env python3
"""Import a character package from studio/handoff/gamer-grok/<pkg>/ into the slice (Dec 9 brief, Part 1c).

    python3 import_character.py <pkg_dir> [--look look.json] [--speed 2.2] [--dry]

Format: docs/characters/HANDOFF_FORMAT.md. Steps (stops at the first hard failure, writes nothing then):
  1. hold if note.md says it waits on Issac's review/approval
  2. find the NPC-kit definition (character.json with schema_version, or manifest files.definition)
  3. licence: package licence must be original / MIT / Apache-2.0 / BSD / Zlib / CC0 / CC-BY; NC, SA, ND or
     no licence at all = reject. Media files (audio, images, models) are never auto-imported: listed for review.
  4. hard rules: no id/place/marker named jules_* or the player; npc validate --strict on the merged world
  5. every overlay place must be a real engine spot (town_data.gd SPOTS, smart_props.gd SPOTS, world JSON)
  6. write data/npcs/<id>.json, merge overlay places/objects into data/npc_worlds/harbor_end_slice.json,
     add data/agentic_cast.json[id] (look from the package's "look", else --look)
Appends one row per run to docs/characters/import_log.md. Exit 0 = imported, 2 = held, 1 = rejected.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SLICE = os.path.abspath(os.path.join(HERE, "..", ".."))
KIT = "/workspace/shared-tools/agentic_npc/npc"
WORLD = os.path.join(SLICE, "data", "npc_worlds", "harbor_end_slice.json")
CAST = os.path.join(SLICE, "data", "agentic_cast.json")
LOG = os.path.join(SLICE, "docs", "characters", "import_log.md")
OK_LIC = re.compile(r"\b(original|MIT|Apache-2\.0|BSD-[23]-Clause|BSD|Zlib|CC0(-1\.0)?|CC-BY(-[34]\.0)?)\b", re.I)
BAD_LIC = re.compile(r"(\bNC\b|-NC\b|NonCommercial|-SA\b|\bSA\b|ShareAlike|-ND\b|NoDerivatives|all rights reserved)", re.I)
MEDIA = (".ogg", ".mp3", ".wav", ".flac", ".png", ".jpg", ".jpeg", ".webp", ".glb", ".gltf", ".blend", ".fbx", ".obj")
PLAYER = re.compile(r"(^|[^a-z])(jules|player)([^a-z]|$)", re.I)


def engine_spots():
    spots = set()
    td = open(os.path.join(SLICE, "scripts", "town_data.gd")).read()
    m = re.search(r"const SPOTS := \{(.*?)\}\n", td, re.S)
    spots |= set(re.findall(r'"([a-z0-9_]+)": \[', m.group(1)))
    sp = open(os.path.join(SLICE, "scripts", "smart_props.gd")).read()
    m = re.search(r"const SPOTS := \{(.*?)\n\}", sp, re.S)
    spots |= set(re.findall(r'"([a-z0-9_]+)": \[', m.group(1)))
    wb = open(os.path.join(SLICE, "scripts", "world_builder.gd")).read()
    spots |= set(re.findall(r'spots\["([a-z0-9_]+)"\]', wb))
    spots |= set(re.findall(r'^\s*"([a-z0-9_]+)": \{"pos"', wb, re.M))
    for p in json.load(open(WORLD))["places"]:   # already-mapped places (and their engine spots)
        spots.add(p.get("engine_spot", p["id"]))
    return spots


def log_row(pkg, verdict, why, extra=""):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    new = not os.path.exists(LOG)
    with open(LOG, "a") as f:
        if new:
            f.write("# Character package import log\n\nWritten by `tools/agent_client/import_character.py`. Times are PT.\n\n"
                    "| time | package | verdict | why | licence / media |\n|---|---|---|---|---|\n")
        f.write("| %s | %s | %s | %s | %s |\n" % (time.strftime("%Y-%m-%d %H:%M"), pkg, verdict, why.replace("|", "/"), extra.replace("|", "/")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pkg")
    ap.add_argument("--look", help="JSON file with a PersonModel look (#RRGGBB colours) when the package has none")
    ap.add_argument("--speed", type=float, default=None)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    pkg = os.path.abspath(a.pkg)
    name = os.path.basename(pkg.rstrip("/"))
    out = {"package": name, "checks": []}

    def fail(code, why, extra=""):
        print("IMPORT %s %s: %s" % (name, code.upper(), why))
        if not a.dry:
            log_row(name, code, why, extra)
        sys.exit(2 if code == "held" else 1)

    files = sorted(os.path.relpath(os.path.join(dp, f), pkg) for dp, _, fs in os.walk(pkg) for f in fs)
    note = open(os.path.join(pkg, "note.md")).read() if os.path.exists(os.path.join(pkg, "note.md")) else ""
    if re.search(r"PENDING ISSAC|done-when:\s*\**\s*Issac has reviewed|before going into the build", note, re.I):
        fail("held", "note.md: waits on Issac's review before anything goes into godot_slice")
    # 2. definition + manifest
    manifest, defn, overlay = {}, None, None
    for cand in ["character.json", "package.json", "manifest.json"]:
        p = os.path.join(pkg, cand)
        if os.path.exists(p):
            d = json.load(open(p))
            if "schema_version" in d and "schedule" in d:
                defn = d
            else:
                manifest = d
    if manifest.get("files", {}).get("definition"):
        defn = json.load(open(os.path.join(pkg, manifest["files"]["definition"])))
    if defn is None:
        for f in files:
            if f.startswith("npc/") and f.endswith(".json"):
                defn = json.load(open(os.path.join(pkg, f)))
    if defn is None:
        fail("rejected", "no NPC-kit definition (character.json with schema_version + schedule, or npc/<id>.json)",
             "files: " + ", ".join(files[:8]))
    for cand in [manifest.get("files", {}).get("world_overlay"), "world_overlay.json", "world/overlay.json"]:
        if cand and os.path.exists(os.path.join(pkg, cand)):
            overlay = json.load(open(os.path.join(pkg, cand)))
            break
    cid = str(defn["id"])
    # 3. licence
    lic_text = " ".join(str(x) for x in [manifest.get("license", ""), defn.get("meta", {}).get("license", ""),
                                          defn.get("meta", {}).get("licence", "")])
    for lf in ["LICENSES.md", "LICENSE", "LICENSE.md", "licence.md"]:
        if os.path.exists(os.path.join(pkg, lf)):
            lic_text += " " + open(os.path.join(pkg, lf)).read()
    lic_line = re.sub(r"\s+", " ", lic_text).strip()[:120]
    if BAD_LIC.search(lic_text.replace("CC-BY-3.0/4.0", "")):
        fail("rejected", "licence names NC / SA / ND", lic_line)
    if not OK_LIC.search(lic_text):
        fail("rejected", "no licence stated (unknown)", lic_line or "none")
    media = [f for f in files if f.lower().endswith(MEDIA)]
    # 4. hard rules
    for key in [cid, str(defn["identity"].get("engine_name", "")), str(defn["identity"].get("home", ""))]:
        if PLAYER.search(key) or key.lower().startswith("jules_"):
            fail("rejected", "names the player: %s" % key)
    for s in defn.get("schedule", []):
        if str(s["place"]).lower().startswith("jules") or PLAYER.search(str(s["place"])):
            fail("rejected", "schedule place names the player: %s (HARD RULE: NPCs never follow Jules)" % s["place"])
    # 5. engine spots
    world = json.load(open(WORLD))
    have = {p["id"]: p for p in world["places"]}
    spots = engine_spots()
    new_places = (overlay or {}).get("places", [])
    for p in new_places:
        es = p.get("engine_spot", p["id"])
        if es.lower().startswith("jules"):
            fail("rejected", "overlay marker %s is a jules_* marker" % es)
        if es not in spots:
            fail("rejected", "overlay place %s has no engine spot '%s' in the slice" % (p["id"], es))
    for s in defn.get("schedule", []):
        if s["place"] not in have and s["place"] not in {p["id"] for p in new_places}:
            fail("rejected", "schedule place %s is in neither the world nor the overlay" % s["place"])
    # merged world
    merged = json.loads(json.dumps(world))
    for p in new_places:
        if p["id"] in have:
            tgt = next(x for x in merged["places"] if x["id"] == p["id"])
            for af in p.get("affords", []):
                if af not in tgt["affords"]:
                    tgt["affords"].append(af)
        else:
            merged["places"].append(p)
    objs = merged.setdefault("objects", [])
    oids = {o["id"] for o in objs}
    for o in (overlay or {}).get("objects", []):
        if o["id"] not in oids:
            objs.append(o)
    tmpd = tempfile.mkdtemp()
    wtmp = os.path.join(tmpd, "world.json")
    dtmp = os.path.join(tmpd, cid + ".json")
    json.dump(merged, open(wtmp, "w"), indent=2)
    json.dump(defn, open(dtmp, "w"), indent=2)
    v = subprocess.run([KIT, "validate", dtmp, "--world", wtmp, "--strict"], capture_output=True, text=True)
    if v.returncode != 0:
        fail("rejected", "npc validate --strict failed: " + " ; ".join(l.strip() for l in v.stdout.splitlines() if "error" in l or "warning" in l)[:300])
    # look
    look = manifest.get("look") or defn.get("look")
    if look is None and a.look:
        look = json.load(open(a.look))
    if look is None:
        fail("rejected", "no look: add \"look\" (PersonModel parts) to the manifest, or pass --look")
    speed = a.speed or float(defn["identity"].get("speed", 2.2))
    if a.dry:
        print("IMPORT %s DRY-OK id=%s places+%d objects+%d media(not imported)=%d" % (name, cid, len(new_places), len((overlay or {}).get("objects", [])), len(media)))
        return
    # 6. write
    shutil.copy(WORLD, WORLD + ".bak-import-" + time.strftime("%Y%m%d-%H%M%S"))
    json.dump(merged, open(WORLD, "w"), indent=2)
    open(WORLD, "a").write("\n")
    json.dump(defn, open(os.path.join(SLICE, "data", "npcs", cid + ".json"), "w"), indent=2)
    open(os.path.join(SLICE, "data", "npcs", cid + ".json"), "a").write("\n")
    cast = json.load(open(CAST))
    cast[cid] = {"speed": speed, "source": "imported %s from studio/handoff/gamer-grok/%s (%s)" % (time.strftime("%Y-%m-%d"), name, lic_line[:60]),
                 "look": look}
    json.dump(cast, open(CAST, "w"), indent=2)
    open(CAST, "a").write("\n")
    log_row(name, "imported", "id `%s`, %d overlay places, %d objects" % (cid, len(new_places), len((overlay or {}).get("objects", []))),
            lic_line[:80] + ("; media NOT imported (needs own review): " + ", ".join(media) if media else ""))
    print("IMPORT %s OK id=%s" % (name, cid))


if __name__ == "__main__":
    main()
