"""QA for the voice work: format, loudness, peak, clipping, edge clicks (babble/barks/spoken), loop seams and level (crowd beds).
Writes ../QA_VOICES.txt. Short clips (< 1 s) are measured with the clip looped, because a loudness meter needs 0.4 s of audio."""
import glob, os, numpy as np, soundfile as sf
from voice_common import measure_lufs, A
rows, bad = [], []
def check(rel, lo, hi, peak_max=-1.0, loop=False):
    x, sr = sf.read(os.path.join(A, rel)); info = sf.info(os.path.join(A, rel))
    L = measure_lufs(x); pk = 20 * np.log10(np.abs(x).max() + 1e-12)
    clip = int((np.abs(x) > 0.99).sum()); edge = float(max(np.abs(x[0]).max(), np.abs(x[-1]).max()))
    extra = ""
    if loop:
        step = np.percentile(np.max(np.abs(np.diff(x, axis=0)), axis=1), 99)
        s = np.max(np.abs(x[0] - x[-1])) / step
        # also compare the 20 ms of level either side of the seam
        w = int(0.02 * sr); a = np.sqrt(np.mean(x[-w:] ** 2)); b = np.sqrt(np.mean(x[:w] ** 2))
        extra = f"seam jump {s:.2f}x typical step; 20 ms level across seam {20*np.log10(a/(b+1e-12)):+.1f} dB"
        if s > 1.5: bad.append((rel, "seam"))
    ok = lo <= L <= hi and pk <= peak_max and clip == 0 and sr == 44100 and info.channels == 2 and (loop or edge < 0.02) and not np.isnan(x).any()
    if not ok: bad.append((rel, f"LUFS {L:.1f} peak {pk:.1f} clip {clip} edge {edge:.3f}"))
    rows.append(f"{'OK ' if ok else 'BAD'} {rel:55s} {len(x)/sr:6.2f}s {sr}Hz {info.channels}ch LUFS {L:6.1f} peak {pk:5.1f} clip {clip} edge {edge:.4f} {extra}")
for p in sorted(glob.glob(f"{A}/ambience/amb_crowd*.ogg")):
    check(os.path.relpath(p, A), -30.5, -25.5, -3.0, loop=True)
for p in sorted(glob.glob(f"{A}/voice/lines/*/*.ogg")) + sorted(glob.glob(f"{A}/voice/overheard/*.ogg")) + sorted(glob.glob(f"{A}/voice/elevenlabs/*/*.ogg")):
    check(os.path.relpath(p, A), -19.5, -16.5)
for p in sorted(glob.glob(f"{A}/voice/spoken_samples/*.ogg")):
    check(os.path.relpath(p, A), -19.0, -17.0)
# ---- script coverage and the speech-recogniser check recorded by make_lines.py (faster-whisper base.en)
import csv, json
from collections import Counter
cov, ws = [], []
csvrows = list(csv.DictReader(open(os.path.join(A, "voice", "lines.csv"))))
man = json.load(open(os.path.join(A, "voice", "lines_manifest.json")))
miss = [r["id"] for r in csvrows if not os.path.exists(os.path.join(A, "voice", "elevenlabs" if r["engine"] == "elevenlabs" else "lines", r["speaker"], r["id"] + ".ogg"))]
cov.append(f"lines.csv rows {len(csvrows)}: Kokoro {sum(r['engine'] != 'elevenlabs' for r in csvrows)}, ElevenLabs {sum(r['engine'] == 'elevenlabs' for r in csvrows)}; rows with no audio file: {len(miss)} {miss[:8]}")
for r in csvrows:
    if r["engine"] != "elevenlabs" and r["id"] not in man: miss.append(r["id"] + " (not in manifest)")
st = Counter(v.get("status") for v in man.values())
cov.append(f"older check recorded while rendering the Kokoro fallback lines (base.en/int8, unreliable, kept for reference): {dict(st)}; mean match score {np.mean([v.get('score', 0) for v in man.values()]):.3f}")
for k, v in []:
    if v.get("status") != "ok":
        ws.append(f"CHECK {k}: intended \"{v.get('text')}\" heard \"{v.get('heard')}\" score {v.get('score')}")
fa = os.path.join(A, "voice", "lines_asr_small.json")
if os.path.exists(fa):
    sm = json.load(open(fa)); el = {k: v for k, v in sm.items() if v.get("engine") == "elevenlabs"}; ko = {k: v for k, v in sm.items() if v.get("engine") != "elevenlabs"}
    for nm, d in (("ElevenLabs", el), ("Kokoro", ko)):
        if d:
            cov.append(f"referee check (faster-whisper small.en, float32) on {nm} files: {len(d)} checked, {sum(v['ok'] for v in d.values())} pass, mean match score {np.mean([v['score'] for v in d.values()]):.3f}, mean WER {np.mean([v['wer'] for v in d.values()]):.3f}")
    for k, v in sorted(sm.items()):
        if not v["ok"]: ws.append(f"FAIL small.en {v.get('engine')} {k}: intended \"{v['text']}\" heard \"{v['heard']}\" score {v['score']} wer {v['wer']}")
ff = os.path.join(A, "voice", "lines_final.csv")
if os.path.exists(ff):
    fr = list(csv.DictReader(open(ff, encoding="utf-8"))); cc = Counter(r["engine_used"] for r in fr)
    cov.append(f"final picks (voice/lines_final.csv): {dict(cc)}")
snips = len(glob.glob(f"{A}/voice/overheard/*.ogg"))
cov.append(f"overheard snippets: {snips}")
if miss: bad.append(("coverage", f"{len(miss)} rows without audio"))
head = ["Voice QA (tools/verify_voice.py).  Targets: crowd beds -26 to -30 LUFS, loops seamless; voice lines (voice/lines, overheard, elevenlabs) and spoken samples about -18 LUFS (+-1.5);",
        "peak at or below -1.0 dBFS (sample peak; the .ogg decode overshoots the -1.5 write ceiling by up to 0.3 dB) for voice (-3 for beds); no samples above 0.99; no click at the first or last sample; 44.1 kHz stereo.",
        f"Files checked: {len(rows)}   Problems: {len(bad)}", ""] + cov + [""] + ws + [""]
open(os.path.join(A, "QA_VOICES.txt"), "w").write("\n".join(head + rows) + "\n")
print("\n".join(head)); print("\n".join(r for r in rows if r.startswith("BAD") or "ambience" in r))
print("\n".join(ws))
for b in bad: print("PROBLEM", b)
