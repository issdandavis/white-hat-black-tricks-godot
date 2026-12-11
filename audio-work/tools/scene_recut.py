"""Re-cut scene packs with ASR word-timestamp alignment (base.en float32; faster than small.en and good enough for locating pauses).
Overwrites voice/scenes/_work/<id>.wav only when the ASR cut succeeds. Usage: /workspace/voice-venv/bin/python tools/scene_recut.py [pack ...]"""
import os, sys, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
import scene_ingest as I
import el_split as E
from synthlib import SR
from faster_whisper import WhisperModel
E._m = WhisperModel(os.environ.get("CUT_MODEL", "base.en"), device="cpu", compute_type="float32"); E._m._ct = "float32"
want = sys.argv[1:]
for pk, P in I.packs.items():
    if len(P["ids"]) < 2 or (want and pk not in want): continue
    gid = I.gen[pk]["generation_id"]; x = E.load(os.path.join(I.RAW, gid + ".mp3"))
    cuts = E.asr_cuts(x, P)
    if not cuts: print(pk, "ASR cut failed; keeping fuzzy", flush=True); continue
    for rid, (s, e) in cuts.items():
        seg = x[s:e]; a = np.abs(seg); idx = np.flatnonzero(a > a.max() * 10 ** (-48 / 20))
        y = seg[max(0, idx[0] - int(0.012 * SR)): idx[-1] + int(0.050 * SR)].astype(np.float64)
        sf.write(os.path.join(I.WORK, rid + ".wav"), y, SR)
    I.rep[pk]["how"] = "asr(base.en)"; json.dump(I.rep, open(I.REPF, "w"), indent=1); print(pk, "recut", len(cuts), flush=True)
