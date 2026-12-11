"""QA for the control-feel pack: format, length, peak/true peak, loudness, leading silence, clicks, onset shape."""
import os, sys, json, glob, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from click_detect import events
from loud import ungated, mom_max, gated
from level import true_peak
SR = 44100
D = os.environ.get("QA_DIR", os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sfx", "control_feel")))
def lead_silence_ms(x, rel_db=-40):
    a = np.max(np.abs(x), axis=1)
    idx = np.where(a > a.max() * 10 ** (rel_db / 20))[0]
    return idx[0] / SR * 1000
def edge_levels(x):
    a = np.max(np.abs(x), axis=1); pk = a.max()
    w = int(0.001 * SR)
    return 20*np.log10(a[:w].max()/pk + 1e-12), 20*np.log10(a[-w:].max()/pk + 1e-12), 20*np.log10(abs(x[0]).max()/pk + 1e-12), 20*np.log10(abs(x[-1]).max()/pk + 1e-12)
rows = []
for p in sorted(glob.glob(D + "/**/*.ogg", recursive=True)):
    x, sr = sf.read(p)
    info = sf.info(p)
    rel = os.path.relpath(p, D)
    pk = 20 * np.log10(np.abs(x).max() + 1e-12)
    tp = true_peak(x)
    u = ungated(x); m = mom_max(x); g = gated(x)
    ls = lead_silence_ms(x)
    ev = events(x.mean(1), sr)
    # ignore 'clicks' that are the intended onset transient at the very start (<3 ms)
    ev2 = [e for e in ev if e[0] > 0.003]
    h1, t1, s0, sN = edge_levels(x)
    rows.append(dict(file=rel, sr=sr, ch=x.shape[1], codec=info.subtype, dur=round(len(x)/sr, 3), peak=round(pk, 2), tp=round(tp, 2),
                     lufs_ungated=round(u, 2), lufs_mom400=round(m, 2), lufs_gated_padded=round(g, 2), lead_ms=round(ls, 2),
                     clicks=len(ev2), click_at=[round(e[0], 3) for e in ev2[:4]], start_1ms=round(h1, 1), end_1ms=round(t1, 1)))
hdr = f"{'file':50s} {'sr':>5s} ch {'dur':>6s} {'peak':>6s} {'TP':>6s} {'ungated':>7s} {'mom400':>7s} {'gated':>7s} {'lead':>5s} {'clk':>3s} {'st1ms':>6s} {'end1ms':>6s}"
print(hdr)
for r in rows:
    print(f"{r['file']:50s} {r['sr']:5d} {r['ch']:2d} {r['dur']:6.3f} {r['peak']:6.2f} {r['tp']:6.2f} {r['lufs_ungated']:7.2f} {r['lufs_mom400']:7.2f} {r['lufs_gated_padded']:7.2f} {r['lead_ms']:5.2f} {r['clicks']:3d} {r['start_1ms']:6.1f} {r['end_1ms']:6.1f}  {r['click_at'] if r['clicks'] else ''}")
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "qa_rows.json"), "w"), indent=1)
