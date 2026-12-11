"""Second-opinion speech check on the FINISHED files (what the player hears), with faster-whisper small.en (MIT) - base.en
(used inside make_lines.py to pick speeds) inserts junk tokens on some clean lines, small.en is the stricter referee.
Writes ../voice/lines_asr_small.json and prints the list of lines that still fail (WER > 0.34 and score < 0.90).
Covers voice/lines (Kokoro), voice/elevenlabs (spoken text without acting tags), voice/overheard is covered through its per-side lines.
Run: /workspace/voice-venv/bin/python qa_asr.py [--only id,id] [--kokoro]"""
import os, sys, re, csv, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(__file__))
from make_lines import norm, wer, score, A
from el_split import n2w
from faster_whisper import WhisperModel
KOK = "--kokoro" in sys.argv     # --kokoro --only id,id : check the Kokoro fallback files instead (writes lines_asr_kokoro.json)
OUT = os.path.join(A, "voice", "lines_asr_kokoro.json" if KOK else "lines_asr_small.json")
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
m = WhisperModel("small.en", device="cpu", compute_type="float32")   # int8 quantisation wrecked accuracy on this box (junk tokens, empty results), float32 is clean
only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
rows = list(csv.DictReader(open(os.path.join(A, "voice", "lines.csv"))))
for r in rows:
    if only and r["id"] not in only: continue
    if r["id"] in res and not only: continue
    p = os.path.join(A, "voice", "elevenlabs" if (r["engine"] == "elevenlabs" and not KOK) else "lines", r["speaker"], r["id"] + ".ogg")
    if not os.path.exists(p): continue
    x, sr = sf.read(p); x = x.mean(1) if x.ndim == 2 else x
    y = resample_poly(x, 160, 441).astype(np.float32); y = y / (np.abs(y).max() + 1e-9) * 0.8
    segs, _ = m.transcribe(y, language="en", beam_size=5, condition_on_previous_text=False)
    h = " ".join(s.text.strip() for s in segs)
    h = re.sub(r"\b(\d+)\.(\d+)\b", lambda mm: n2w(int(mm.group(1))) + " point " + " ".join(n2w(int(d)) for d in mm.group(2)), h)   # 0.71 -> zero point seven one
    h = re.sub(r"\b(\d+)\b", lambda mm: n2w(int(mm.group(1))), h)       # 143 -> one hundred forty three, 1998 -> nineteen ninety eight
    w, sc = wer(r["text"], h), score(r["text"], h)
    res[r["id"]] = {"engine": "kokoro" if KOK else r["engine"], "text": r["text"], "heard": h, "wer": round(w, 3), "score": round(sc, 3), "ok": bool(w <= 0.34 or sc >= 0.90)}
    if len(res) % 25 == 0: json.dump(res, open(OUT, "w"), indent=0)
json.dump(res, open(OUT, "w"), indent=0)
bad = {k: v for k, v in res.items() if not v["ok"]}
for e in ("kokoro", "elevenlabs"):
    s = [v for v in res.values() if v["engine"] == e]
    print(f"{e}: {len(s)} checked, {sum(v['ok'] for v in s)} ok, mean score {np.mean([v['score'] for v in s]):.3f}")
for k, v in bad.items(): print(f"FAIL {k} [{v['engine']}] score {v['score']} wer {v['wer']} | {v['text']} | {v['heard']}")
