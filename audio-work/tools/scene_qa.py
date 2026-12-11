"""Whisper (faster-whisper small.en, float32) check of every scene: the dry stem and the full mix are transcribed and compared with the script.
Per scene: WER (word error rate, token edit distance), per-line match (words heard inside the line's time window vs the expected words), loudness/peak facts.
Writes scenes/<id>/<id>_qa_asr.json and scenes/QA_SCENES.txt.   Run: /workspace/voice-venv/bin/python tools/scene_qa.py [scene_id ...]"""
import os, sys, re, json, difflib
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(__file__))
import el_split as E
from synthlib import SR
A = E.A; OUT = os.path.join(A, "scenes")
from faster_whisper import WhisperModel
M = WhisperModel("small.en", device="cpu", compute_type="float32")
M_MIX = WhisperModel(os.environ.get("QA_MIX_MODEL", "small.en"), device="cpu", compute_type="float32")
def words(path, model=None):
    model = model or M
    x, sr = sf.read(path); x = x.mean(1) if x.ndim == 2 else x; x = x / (np.abs(x).max() + 1e-9) * 0.8
    segs, _ = model.transcribe(resample_poly(x, 160, 441).astype(np.float32), language="en", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    hw = []
    for sg in segs:
        for w in sg.words:
            for t in E.toks(w.word): hw.append((t, w.start, w.end))
    return hw
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
def check(hw, lines, slack=0.35):
    exp_all = [t for L in lines for t in E.toks(L["text"])]
    wer = lev(exp_all, [h[0] for h in hw]) / max(1, len(exp_all)); per = []
    for L in lines:
        et = E.toks(L["text"]); got = [h[0] for h in hw if h[1] >= L["start"] - slack and h[2] <= L["end"] + slack + 0.15]
        sc = difflib.SequenceMatcher(None, et, got, autojunk=False).ratio() if et else 1.0
        per.append(dict(id=L["id"], speaker=L["speaker"], score=round(sc, 3), heard=" ".join(got)))
    return wer, per
if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(d for d in os.listdir(OUT) if os.path.isfile(os.path.join(OUT, d, d + "_timing.json")))
    ALL = sorted(d for d in os.listdir(OUT) if os.path.isfile(os.path.join(OUT, d, d + "_timing.json")))
    rep = []
    for sid in ids:
        od = os.path.join(OUT, sid); J = json.load(open(os.path.join(od, sid + "_timing.json")))
        res = dict(scene=sid)
        for kind, fn in (("dry_stem", sid + "_dry_dialogue.ogg"), ("full_mix", sid + "_full.mp3")):
            hw = words(os.path.join(od, fn), M if kind == "dry_stem" else M_MIX); wer, per = check(hw, J["lines"])
            res[kind] = dict(wer=round(wer, 3), lines_below_0_85=[p for p in per if p["score"] < 0.85], mean_line_score=round(float(np.mean([p["score"] for p in per])), 3))
            if kind == "dry_stem": res["per_line"] = per
        x, _ = sf.read(os.path.join(od, sid + "_full.mp3")); res["mp3_lufs"] = round(pyln.Meter(SR).integrated_loudness(x), 2); res["mp3_peak_dbfs"] = round(20 * np.log10(np.abs(x).max()), 2); res["duration"] = round(len(x) / SR, 1)
        json.dump(res, open(os.path.join(od, sid + "_qa_asr.json"), "w"), indent=1); rep.append(res)
        print(sid, "stem WER", res["dry_stem"]["wer"], "mix WER", res["full_mix"]["wer"], "lines<0.85 stem/mix:", len(res["dry_stem"]["lines_below_0_85"]), len(res["full_mix"]["lines_below_0_85"]), flush=True)
    rep = [json.load(open(os.path.join(OUT, d, d + "_qa_asr.json"))) for d in ALL if os.path.isfile(os.path.join(OUT, d, d + "_qa_asr.json"))]
    T = ["SCENES QA (faster-whisper small.en float32; WER = word error rate vs the script, lower is better; ASR is a referee, not ears)", ""]
    for r in rep:
        T.append(f"{r['scene']}: {r['duration']} s, mp3 {r['mp3_lufs']} LUFS peak {r['mp3_peak_dbfs']} dBFS | dry stem WER {r['dry_stem']['wer']} (mean line score {r['dry_stem']['mean_line_score']}) | full mix WER {r['full_mix']['wer']} (mean {r['full_mix']['mean_line_score']})")
        for p in r["dry_stem"]["lines_below_0_85"]: T.append(f"    stem line {p['id']} [{p['speaker']}] score {p['score']} heard: {p['heard']}")
        for p in r["full_mix"]["lines_below_0_85"]: T.append(f"    mix  line {p['id']} [{p['speaker']}] score {p['score']} heard: {p['heard']}")
    open(os.path.join(OUT, "QA_SCENES.txt"), "w").write("\n".join(T) + "\n"); print("\n".join(T))
