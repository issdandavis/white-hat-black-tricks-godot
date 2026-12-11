#!/usr/bin/env python3
"""Pick the final audio for every row of voice/lines.csv and build the overheard scenes from it.
   ElevenLabs file (voice/elevenlabs/<speaker>/<id>.ogg) if it exists and the small.en check passed (voice/lines_asr_small.json);
   otherwise the Kokoro file (voice/lines/<speaker>/<id>.ogg) as fallback.  Writes:
     voice/lines_final.csv   id, speaker, text, engine_used, path, asr_score, asr_heard (the one table a game importer needs)
     voice/overheard/snip_XX.ogg   two/three-person overheard scenes joined from the chosen files (old Kokoro-only scenes are kept in voice/overheard/archive_kokoro/)
Run: python3 build_final_voices.py"""
import os, sys, csv, json, shutil
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from make_lines import A, SR, level_clip, write_ogg
V = os.path.join(A, "voice")
rows = list(csv.DictReader(open(os.path.join(V, "lines.csv"), encoding="utf-8")))
asr = json.load(open(os.path.join(V, "lines_asr_small.json"))) if os.path.exists(os.path.join(V, "lines_asr_small.json")) else {}
asrk = json.load(open(os.path.join(V, "lines_asr_kokoro.json"))) if os.path.exists(os.path.join(V, "lines_asr_kokoro.json")) else {}
OVERRIDE_OK = {"pey_rafa_3": "interjection spelling only: intended 'Ohhh', recogniser wrote 'Oh...'"}   # reviewed by hand against the referee output
out, chosen, nel, nko, nnone = [], {}, 0, 0, 0
for r in rows:
    el = os.path.join(V, "elevenlabs", r["speaker"], r["id"] + ".ogg"); ko = os.path.join(V, "lines", r["speaker"], r["id"] + ".ogg")
    a = asr.get(r["id"])
    if os.path.exists(el) and (a is None or a.get("ok") or r["id"] in OVERRIDE_OK):
        eng, p, sc, h = "elevenlabs", el, (a or {}).get("score", ""), (a or {}).get("heard", "")
    elif os.path.exists(ko):
        k = asrk.get(r["id"], {}); eng, p, sc, h = "kokoro", ko, k.get("score", ""), k.get("heard", "")
    elif os.path.exists(el): eng, p, sc, h = "elevenlabs", el, (a or {}).get("score", ""), (a or {}).get("heard", "")   # ASR failed but no fallback exists
    else: eng, p, sc, h = "none", "", "", ""
    nel += eng == "elevenlabs"; nko += eng == "kokoro"; nnone += eng == "none"
    chosen[r["id"]] = p
    out.append([r["id"], r["speaker"], r["text"], eng, os.path.relpath(p, A) if p else "", sc, h])
with open(os.path.join(V, "lines_final.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id", "speaker", "text", "engine_used", "path", "asr_score", "asr_heard"]); w.writerows(out)
print(f"final: {nel} ElevenLabs, {nko} Kokoro fallback, {nnone} missing, of {len(rows)} rows")
# overheard scenes
groups = {}
for r in rows:
    if r.get("group"): groups.setdefault(r["group"], []).append(r)
OD = os.path.join(V, "overheard"); AR = os.path.join(OD, "archive_kokoro"); os.makedirs(AR, exist_ok=True)
for g, rs in groups.items():
    files = [chosen[r["id"]] for r in rs]
    if not all(files): continue
    dst = os.path.join(OD, g + ".ogg")
    if os.path.exists(dst) and not os.path.exists(os.path.join(AR, g + ".ogg")): shutil.copy2(dst, os.path.join(AR, g + ".ogg"))
    parts = []
    for i, f in enumerate(files):
        x, _ = sf.read(f)
        if x.ndim == 1: x = np.stack([x, x], 1)
        if i: parts.append(np.zeros((int((0.28 + 0.14 * (i % 2)) * SR), 2)))
        parts.append(x)
    write_ogg(dst, level_clip(np.concatenate(parts), -18.0, -1.5))
    print("  scene", g, f"{sum(len(p) for p in parts)/SR:.1f}s", "+".join("EL" if "/elevenlabs/" in f else "KO" for f in files))
