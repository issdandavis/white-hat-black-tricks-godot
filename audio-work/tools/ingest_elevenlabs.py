"""Turn ElevenLabs hero-line audio into game-ready files in ../voice/elevenlabs/<speaker>/<id>.ogg  (44.1 kHz stereo, -18 LUFS, 6 ms fade in, 40 ms fade out).
Sources:
  1. the 27 audition clips already rendered by New Bot 1 (rows with el_src in voice/lines.csv; eleven_v3, free tier)
  2. new generations from this job (voice/elevenlabs/_generations.json: generation_id per row id; eleven_v4, 1 take each, free tier)
     Pass the saved creative_get_flow_run_status result files as arguments:  python3 ingest_elevenlabs.py status1.txt status2.txt
     (they carry a signed content_url per generation; raw mp3s are kept in voice/elevenlabs/_raw/ so nothing is downloaded twice).
FREE-TIER NOTICE: ElevenLabs free-tier output is non-commercial and needs attribution. Re-generate every voice/elevenlabs file on a paid plan
(same prompts are in lines.csv 'tagged') before any commercial release."""
import csv, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from voice_common import A, level_clip
from synthlib import SR, write_ogg
D = os.path.join(A, "voice", "elevenlabs"); RAW = os.path.join(D, "_raw"); os.makedirs(RAW, exist_ok=True)
rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(A, "voice", "lines.csv"), encoding="utf-8"))}
gens = json.load(open(os.path.join(D, "_generations.json")))

def urls_from(files):
    """Status files can hold several JSON objects (one per session) inside a wrapper tag."""
    m, dec = {}, json.JSONDecoder()
    for f in files:
        t = open(f).read(); i = t.find("{")
        while 0 <= i < len(t):
            try:
                d, j = dec.raw_decode(t, i)
            except ValueError:
                i = t.find("{", i + 1); continue
            for g in d.get("generations", []) if isinstance(d, dict) else []:
                if g.get("content_url"): m[g["id"]] = (g["content_url"], g.get("duration_secs"))
            i = t.find("{", j)
    return m

def convert(src, rid, who, note):
    x, sr = sf.read(src) if not src.endswith(".mp3") else (None, None)
    if x is None:
        wav = "/tmp/_el.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ar", str(SR), "-ac", "2", wav], check=True); x, sr = sf.read(wav)
    if x.ndim == 1: x = np.stack([x, x], 1)
    a = np.max(np.abs(x), axis=1); idx = np.flatnonzero(a > a.max() * 10 ** (-52 / 20))
    x = x[max(0, idx[0] - int(0.010 * SR)): idx[-1] + int(0.050 * SR)].copy()
    fi, fo = int(0.006 * SR), int(0.040 * SR)
    x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    x = np.concatenate([np.zeros((int(0.010 * SR), 2)), x, np.zeros((int(0.02 * SR), 2))])
    x = level_clip(x, -18.0, -1.5)
    out = os.path.join(D, who, rid + ".ogg"); write_ogg(out, x); return len(x) / SR

if __name__ == "__main__":
    urls = urls_from(sys.argv[1:])
    done = []
    for rid, r in rows.items():
        if r["engine"] != "elevenlabs": continue
        raw = None
        if r["el_src"]:
            raw = os.path.join(A, r["el_src"])
        elif rid in gens:
            g = gens[rid]; raw = os.path.join(RAW, g["generation_id"] + ".mp3")
            if not os.path.exists(raw):
                if g["generation_id"] not in urls: print("no url for", rid); continue
                subprocess.run(["curl", "-s", "-m", "90", "-o", raw, urls[g["generation_id"]][0]], check=True)
        if not raw or not os.path.exists(raw) or os.path.getsize(raw) < 2000: print("missing audio for", rid, raw); continue
        dur = convert(raw, rid, r["speaker"], "")
        done.append((rid, r["speaker"], r["el_voice"], round(dur, 2)))
    json.dump(done, open(os.path.join(D, "_ingested.json"), "w"))
    print(len(done), "files in voice/elevenlabs/")
