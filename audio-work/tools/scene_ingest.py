"""Ingest scene packs: status files -> download mp3 -> ASR-guided cuts -> raw per-line wavs (voice/scenes/_work/<id>.wav, un-levelled, 44.1 kHz mono).
Usage: /workspace/voice-venv/bin/python tools/scene_ingest.py <status_file> [...]"""
import os, sys, json, subprocess, time
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
import el_split as E
from synthlib import SR
A = E.A; D = os.path.join(A, "voice", "scenes"); RAW = os.path.join(D, "_raw"); WORK = os.path.join(D, "_work")
for p in (RAW, WORK): os.makedirs(p, exist_ok=True)
E.D = D      # el_split helpers read pack text from <D>/_packs
packs = {p["pack"]: p for p in json.load(open(os.path.join(D, "_packs.json")))}
GENF = os.path.join(D, "_packs_gen.json"); gen = json.load(open(GENF)) if os.path.exists(GENF) else {}
REPF = os.path.join(D, "_split_report.json"); rep = json.load(open(REPF)) if os.path.exists(REPF) else {}
def pack_for(prompt):
    p = prompt.strip()
    for k in packs:
        txt = open(os.path.join(D, "_packs", k + ".txt"), encoding="utf-8").read().strip()
        if txt.startswith(p[:150]) and len(p) >= min(len(txt), 40): return k
if __name__ == "__main__":
    urls = E.urls_from(sys.argv[1:])
    for gid, u in urls.items():
        pk = pack_for(u["prompt"])
        if not pk: print("no scene pack for", gid, u["prompt"][:50]); continue
        if rep.get(pk, {}).get("done"): continue
        raw = os.path.join(RAW, gid + ".mp3")
        if not os.path.exists(raw) or os.path.getsize(raw) < 2000:
            ok = False
            for t in range(6):
                r = subprocess.run(["curl", "-s", "-m", "120", "-o", raw, u["url"]])
                if r.returncode == 0 and os.path.getsize(raw) > 1000: ok = True; break
                time.sleep(2 + 2 * t)
            if not ok: print("DOWNLOAD FAILED", pk); continue
        gen[pk] = dict(generation_id=gid, credits=u["credits"], session_id=u["session"], flow_id=u["flow"], voice=packs[pk]["voice"], voice_id=packs[pk]["voice_id"], model="eleven_v4", take=1)
        json.dump(gen, open(GENF, "w"), indent=1)
        x = E.load(raw); P = packs[pk]; how = "single"
        if len(P["ids"]) == 1: cuts = {P["ids"][0]: (0, len(x))}
        else:
            cuts = None if os.environ.get("FUZZY") else E.asr_cuts(x, P); how = "asr"
            if not cuts:
                sel = E.fuzzy_cuts(x, P); how = "fuzzy"
                if sel: pts = [0] + [c for c, L in sel] + [len(x)]; cuts = {rid: (pts[i], pts[i + 1]) for i, rid in enumerate(P["ids"])}
        if not cuts: rep[pk] = dict(done=False, error="no cuts"); print(pk, "NO CUTS"); json.dump(rep, open(REPF, "w"), indent=1); continue
        wrote = []
        for rid, (s, e) in cuts.items():
            seg = x[s:e]; a = np.abs(seg); idx = np.flatnonzero(a > a.max() * 10 ** (-48 / 20))
            y = seg[max(0, idx[0] - int(0.012 * SR)): idx[-1] + int(0.050 * SR)].astype(np.float64)
            sf.write(os.path.join(WORK, rid + ".wav"), y, SR); wrote.append((rid, round(len(y) / SR, 2)))
        rep[pk] = dict(done=True, how=how, generation_id=gid, wrote=wrote, audio_secs=round(len(x) / SR, 1))
        json.dump(rep, open(REPF, "w"), indent=1)
        print(pk, P["speaker"], how, len(wrote), "lines", round(len(x) / SR, 1), "s", flush=True)
