"""previews/voices_preview_v5.mp3 - a walk through a busy Bully/GTA-style campus, then a main-character sampler.
Part A (~30 s): the new real-word crowd walla (ambience/amb_crowd_campus_day.ogg) as a bed; NPC barks (walk-by, idle, react,
greeting, bump) are dropped in as the player passes, each panned across the stereo field with a pass-by sweep, plus
two overheard two-person snippets that sit a little back in the mix.
Part B (~35 s): main-character sampler (ElevenLabs paid-plan lines, 0.45 s gaps, each with a short fade in/out).
v5 uses ElevenLabs voices for the NPC barks and the main cast (final picks from voice/lines_final.csv; failed-ASR lines fall back to Kokoro).  Joined with a 0.6 s crossfade; mastered to -16 LUFS (decoded mp3 re-measured and nudged once).
Run: /workspace/voice-venv/bin/python make_voice_preview.py"""
import os, sys, csv, json, subprocess, soundfile as sf, numpy as np, pyloudnorm as pyln
A = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from synthlib import SR, master, write_ogg
rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(A, "voice", "lines.csv")))}
fin = {r["id"]: r for r in csv.DictReader(open(os.path.join(A, "voice", "lines_final.csv")))}

def clip(lid, el=None):
    p = os.path.join(A, fin[lid]["path"])
    x, sr = sf.read(p); assert sr == SR
    return (x if x.ndim == 2 else np.stack([x, x], 1)).astype(np.float64)
def fade(x, a=0.008, b=0.04):
    x = x.copy(); n = int(a * SR); m = int(b * SR)
    x[:n] *= np.linspace(0, 1, n)[:, None]; x[-m:] *= np.linspace(1, 0, m)[:, None]
    return x
def place(buf, x, t, pan=0.0, sweep=0.0, gain=1.0):
    """pan: -1..1 at start; sweep: how far it travels by the end (walking past)."""
    n = len(x); mono = x.mean(1) * gain
    p = np.clip(pan + sweep * np.linspace(0, 1, n), -1, 1); a = (p + 1) * np.pi / 4
    st = np.stack([mono * np.cos(a), mono * np.sin(a)], 1)
    i = int(t * SR); e = min(i + n, len(buf)); buf[i:e] += st[: e - i]

# ---------------- Part A
bed, sr = sf.read(os.path.join(A, "ambience", "amb_crowd_campus_day.ogg")); assert sr == SR
LA = 40.0
A_len = int(LA * SR)
bedA = np.concatenate([bed[int(6 * SR):], bed[:int(6 * SR)]])[:A_len].copy()      # start mid-loop; 56 s loop is longer than the part
bedA = fade(bedA, 0.6, 1.2)
buf = bedA * 1.0
def pick(ctx, who):
    ids = [k for k, r in rows.items() if r["speaker"] == who and f"_{ctx}_" in k and fin[k]["engine_used"] == "elevenlabs" and float(fin[k]["asr_score"] or 0) >= 0.9]
    return ids[0] if ids else None
events = [("maya", "walkby", 1.4, -0.9, 1.4), ("kai", "idle", 4.4, 0.8, -0.9), ("priya", "react", 7.4, -0.4, 0.5),
          ("ottilie", "greet", 10.2, 0.5, 0.0), ("omar", "bump", 13.2, 0.0, 0.0), ("june", "walkby", 15.6, 0.9, -1.6),
          ("hale", "idle", 18.6, -0.7, 0.3), ("ruby", "react", 21.6, 0.6, -0.4), ("leo", "walkby", 24.2, -0.8, 1.3),
          ("barista", "greet", 27.0, 0.3, 0.0), ("felix", "idle", 29.8, 0.8, -1.2), ("rider", "idle", 33.0, -0.5, 0.4)]
used = []
for who, ctx, t, pan, sw in events:
    lid = pick(ctx, who)
    if lid is None:
        print("skip", who, ctx); continue
    place(buf, fade(clip(lid)), t, pan, sw, 1.0 if ctx != "bump" else 1.15); used.append((t, lid, rows[lid]["text"]))
snips = sorted(f for f in os.listdir(os.path.join(A, "voice", "overheard")) if f.endswith(".ogg"))
for fn, t, pan in [("snip_03.ogg", 6.0, 0.55), ("snip_08.ogg", 17.0, -0.5), ("snip_05.ogg", 31.0, 0.5)]:
    if fn in snips:
        x, _ = sf.read(os.path.join(A, "voice", "overheard", fn)); x = fade(np.stack([x, x], 1) if x.ndim == 1 else x)
        place(buf, x, t, pan, 0.0, 0.55); used.append((t, fn, "overheard snippet"))
# ---------------- Part B
B_ids = [("vo_tk_knight_01", True), ("vo_tan_knight_07", True), ("vo_pip_knight_03", True), ("vo_mara_a_laugh_s2", True), ("vo_theo_respect_05", True),
         ("vo_gus_odyssey_01", True), ("vo_dean_claim_05", True), ("vo_izack_door", True), ("vo_herald_win_01", True), ("vo_tt_dragon", True)]
GAP = int(0.45 * SR)
parts = []
for lid, el in B_ids:
    if lid not in rows: print("missing", lid); continue
    parts += [fade(clip(lid, el)), np.zeros((GAP, 2))]
B = np.concatenate(parts)
XF = int(0.6 * SR)
total = len(buf) + len(B) - XF
mix = np.zeros((total, 2))
mix[:len(buf)] += buf * np.concatenate([np.ones(len(buf) - XF), np.linspace(1, 0, XF)])[:, None]
mix[len(buf) - XF:] += B * np.concatenate([np.linspace(0, 1, XF), np.ones(len(B) - XF)])[:, None]
mix = master(mix, -16.0, -2.5, passes=4)
tmp = "/workspace/voice-scratch/_vp5.wav"; sf.write(tmp, mix.astype(np.float32), SR, subtype="PCM_24")
out = os.path.join(A, "previews", "voices_preview_v5.mp3")
def enc(g=0.0):
    sf.write(tmp, (mix * 10 ** (g / 20)).astype(np.float32), SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libmp3lame", "-b:a", "192k",
                    "-metadata", "title=Harbor End voices v5 - campus walk + main cast (MELON DIABLO)", out], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "/workspace/voice-scratch/_vp5d.wav"], check=True)
    x, _ = sf.read("/workspace/voice-scratch/_vp5d.wav")
    return pyln.Meter(SR).integrated_loudness(x), 20 * np.log10(np.abs(x).max()), len(x) / SR
L, pk, dur = enc()
if abs(L + 16) > 0.08 and pk + (-16 - L) < -1.6:
    L, pk, dur = enc(-16 - L)
print(f"wrote {out}  {dur:.1f}s  decoded LUFS {L:.2f}  peak {pk:.2f} dBFS")
print("Part A events (s):"); [print(f"  {t:5.1f}  {i}  {x}") for t, i, x in used]
print("Part B (after %.1f s):" % (LA - 0.6)); [print("  ", lid, fin[lid]["engine_used"], rows[lid]["speaker"], rows[lid]["text"][:60]) for lid, el in B_ids if lid in rows]
