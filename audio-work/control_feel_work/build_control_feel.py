"""Control-feel audio pack (MELON DIABLO): UI, footsteps (asphalt/wood/grass, walk + run), sword swing/hit, sprint breath.
All layers are CC0 recordings: Freesound CC0 previews (third_party/freesound_cc0, licence checked per page) and Kenney CC0 packs.
No synthesis. Run: python3 build_control_feel.py  -> ../sfx/control_feel/**, ../../studio/handoff/gamer-grok/control_feel/**, ../tools/control_feel_manifest.json
"""
import os, json, shutil, subprocess
import numpy as np, soundfile as sf
from cflib import *
from level import level, true_peak

A = os.path.abspath(os.path.join(HERE, ".."))
OUT1 = os.path.join(A, "sfx", "control_feel")
OUT2 = os.path.abspath(os.path.join(A, "..", "studio", "handoff", "gamer-grok", "control_feel"))
MAN = []

def write_ogg(path, x, q=6):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    x = stereo(x)
    tmp = path + ".tmp.wav"
    sf.write(tmp, x.astype(np.float32), SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", str(q), path], check=True)
    os.remove(tmp)

ONLY = [t for t in os.environ.get("ONLY", "").split(",") if t]
def encode_safe(y, ceil_db=-1.6, iters=3):
    """Vorbis encoding can raise the true peak slightly; pre-attenuate so the encoded file stays <= -1.5 dBTP."""
    from cflib import stereo as _st
    for _ in range(iters):
        tmp = "/tmp/cf_enc_test.wav"
        sf.write(tmp, _st(y).astype(np.float32), SR, subtype="PCM_24")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "6", "/tmp/cf_enc_test.ogg"], check=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "/tmp/cf_enc_test.ogg", "-f", "f32le", "-"], capture_output=True).stdout
        z = np.frombuffer(raw, np.float32)
        tp = true_peak(z)
        if tp <= ceil_db + 0.05:
            break
        y = y * 10 ** ((ceil_db - tp) / 20)
    return y

def save(rel, x, target, src, group, max_clip_db=1.5):
    if ONLY and not any(t in rel for t in ONLY):
        return None
    y, clip = level(x, target, max_clip_db=max_clip_db)
    y = encode_safe(y, -1.6)
    p1 = os.path.join(OUT1, rel + ".ogg")
    write_ogg(p1, y)
    p2 = os.path.join(OUT2, rel + ".ogg")
    os.makedirs(os.path.dirname(p2), exist_ok=True)
    shutil.copy2(p1, p2)
    MAN.append(dict(file="sfx/control_feel/" + rel + ".ogg", dur=round(len(y) / SR, 3), src=src, group=group, target=target, softclip_db=round(float(clip), 2)))
    print(f"  {rel:48s} {len(y)/SR:5.3f}s  softclip {clip:4.1f} dB")
    return y

def onset_trim(x, head_db=-40, pre_ms=1.5):
    e, w = env_db(x, 0.5)
    idx = np.where(e > head_db)[0]
    s = max(0, idx[0] * w - int(pre_ms / 1000 * SR))
    return x[s:]

def tail_cut(x, rel_db=-42, tail_ms=15, max_len=None):
    e, w = env_db(x, 1.0)
    idx = np.where(e > rel_db)[0]
    end = min(len(x), (idx[-1] + 1) * w + int(tail_ms / 1000 * SR))
    if max_len: end = min(end, int(max_len * SR))
    return x[:end]

# ------------------------------------------------------------------ UI
def ui():
    g = "ui"
    K_cas = lambda n: kenney("casino", n)
    # interact / use: three different real casino-chip clicks (tactile, short)
    for i, (nm, a, b) in enumerate([("chip-lay-1", 0.040, 0.17), ("chips-stack-2", 0.006, 0.15), ("chips-collide-2", 0.024, 0.19)], 1):
        x = slice_(K_cas(nm), a, b)
        x = onset_trim(x, -38)
        x = tail_cut(x, -45, 8, 0.16)
        x = hp(x, 180, 2)
        x = fades(x, 0.0008, 0.02)
        save(f"ui/ui_interact_{i}", x, -20, f"Kenney Casino Audio {nm}.ogg (CC0), trimmed, high-pass 180 Hz", g)
    # confirm: two rising plucked tones (A4 -> E5), the second a real pluck resampled up a fifth
    p = kenney("interface", "pluck_001")
    p1 = fades(tail_cut(onset_trim(p, -40), -45, 8, 0.16), 0.0008, 0.05)
    p2 = fades(tail_cut(onset_trim(speed(p, 1.5), -40), -45, 8, 0.18), 0.0008, 0.06)
    x = mix([(0.0, p1, 0.8), (0.085, p2, 1.0)])
    x = fades(x, 0.002, 0.05)
    save("ui/ui_confirm", x, -20, "Kenney Interface Sounds pluck_001.ogg (CC0): two plucks, 2nd resampled up a perfect fifth (rising A4 -> E5)", g)
    # cancel / back: two falling plucked tones (E5 -> A4)
    q1 = fades(tail_cut(onset_trim(speed(p, 1.5), -40), -45, 8, 0.15), 0.0008, 0.05)
    q2 = fades(tail_cut(onset_trim(p, -40), -45, 8, 0.20), 0.0008, 0.07)
    x = mix([(0.0, q1, 0.85), (0.08, q2, 1.0)])
    x = lp(x, 6000, 2)
    x = fades(x, 0.0008, 0.06)
    save("ui/ui_cancel", x, -20, "Kenney Interface Sounds pluck_001.ogg (CC0): two plucks, 1st resampled up a fifth (falling E5 -> A4), gentle low-pass 6 kHz", g)
    # hover / move tick: tiny soft wooden tick
    x = kenney("interface", "select_001")
    x = onset_trim(x, -40)
    x = tail_cut(x, -45, 5, 0.06)
    x = fades(x, 0.0015, 0.012)
    save("ui/ui_hover_tick", x, -20, "Kenney Interface Sounds select_001.ogg (CC0), trimmed", g)

# ------------------------------------------------------------------ footsteps
def foot(rel, x, a, b, hp_hz, target, src, group, tail_db=-40, max_len=0.42, fout=0.03, rate=1.0):
    s = slice_(x, a, b)
    s = hp(s, hp_hz, 4)
    if rate != 1.0: s = speed(s, rate)
    s = onset_trim(s, -36, 1.5)
    s = tail_cut(s, tail_db, 10, max_len)
    s = fades(s, 0.001, fout)
    save(rel, s, target, src, group)

def footsteps():
    asp_w = fs(637556); asp_r = fs(777606)
    src_aw = "freesound #637556 'footsteps shoes walk road asphalt hard.flac' by kyles (CC0), one step (heel + toe) sliced, high-pass 70 Hz"
    for i, (a, b) in enumerate([(0.705, 1.02), (1.355, 1.66), (3.105, 3.40), (4.315, 4.62), (5.465, 5.70), (7.595, 7.88)], 1):
        foot(f"footsteps/asphalt/footstep_asphalt_walk_{i:02d}", asp_w, a, b, 70, -18, src_aw, "footsteps_walk")
    src_ar = "freesound #777606 'Footsteps boots run on asphalt' by YannSauvin (CC0), one step sliced, high-pass 80 Hz"
    for i, (a, b) in enumerate([(1.475, 1.72), (2.085, 2.34), (7.135, 7.38)], 1):
        foot(f"footsteps/asphalt/footstep_asphalt_run_{i:02d}", asp_r, a, b, 80, -17, src_ar, "footsteps_run", max_len=0.26, fout=0.025)
    hw = fs(682875); ww = fs(543685)
    for i, (x, a, b, s) in enumerate([
            (ww, 11.165, 11.55, "freesound #543685 'Footsteps_Wood_Walk_Mono.wav' by Nox_Sound (CC0)"),
            (ww, 0.965, 1.40, "freesound #543685 'Footsteps_Wood_Walk_Mono.wav' by Nox_Sound (CC0)"),
            (ww, 1.835, 2.30, "freesound #543685 'Footsteps_Wood_Walk_Mono.wav' by Nox_Sound (CC0)"),
            (ww, 22.965, 23.40, "freesound #543685 'Footsteps_Wood_Walk_Mono.wav' by Nox_Sound (CC0)"),
            (ww, 7.795, 8.25, "freesound #543685 'Footsteps_Wood_Walk_Mono.wav' by Nox_Sound (CC0)"),
            (ww, 8.835, 9.30, "freesound #543685 'Footsteps_Wood_Walk_Mono.wav' by Nox_Sound (CC0)")], 1):
        foot(f"footsteps/wood/footstep_wood_walk_{i:02d}", x, a, b, 60, -18, s + ", one step sliced, high-pass 60 Hz", "footsteps_walk", max_len=0.45)
    wr = fs(682772)
    src_wr = "freesound #682772 'Running footsteps on wood.WAV' by thomasanthony321 (CC0), one step sliced, high-pass 60 Hz"
    for i, (a, b) in enumerate([(0.02, 0.26), (0.56, 0.80), (1.71, 1.96)], 1):
        foot(f"footsteps/wood/footstep_wood_run_{i:02d}", wr, a, b, 60, -17, src_wr, "footsteps_run", max_len=0.26, fout=0.025)
    gw = fs(521587)
    src_gw = "freesound #521587 'Hiking Boot Footsteps on Grass' by Fission9 (CC0), one step sliced, high-pass 50 Hz"
    for i, (a, b) in enumerate([(0.055, 0.62), (0.765, 1.25), (1.455, 1.95), (2.225, 2.75), (3.005, 3.50)], 1):
        foot(f"footsteps/grass/footstep_grass_walk_{i:02d}", gw, a, b, 50, -18, src_gw, "footsteps_walk", max_len=0.5, fout=0.04)
    src_gr = "freesound #521587 'Hiking Boot Footsteps on Grass' by Fission9 (CC0), one step sliced, played 15% faster (shorter, slightly brighter running step), high-pass 50 Hz"
    for i, (a, b) in enumerate([(3.745, 4.20), (0.765, 1.20), (2.225, 2.65)], 1):
        foot(f"footsteps/grass/footstep_grass_run_{i:02d}", gw, a, b, 50, -17, src_gr, "footsteps_run", max_len=0.32, fout=0.03, rate=1.15)

# ------------------------------------------------------------------ sword
def sword():
    for i, (fid, a, b, s) in enumerate([
            (876166, 0.0, 0.44, "freesound #876166 'Fantasy Sword Swing Whoosh (Game SFX)' by Assetsmith (CC0)"),
            (877976, 0.0, 0.55, "freesound #877976 'Swish Swipe Short' by Qvantor (CC0)"),
            (507466, 0.20, 0.90, "freesound #507466 'Clean fast Swoosh.aiff' by Danjocross (CC0)")], 1):
        x = slice_(fs(fid), a, b)
        x = hp(x, 150, 2)
        x = onset_trim(x, -42, 3)
        x = tail_cut(x, -45, 15)
        x = fades(x, 0.004, 0.04)
        save(f"sword/sword_swing_{i}", x, -18, s + ", trimmed, high-pass 150 Hz", "sword")
    # hits: flesh thud, cloth-ish thud, metal clang
    pil = onset_trim(hp(slice_(fs(872227), 0.075, 0.40), 50, 2), -36)
    pun = onset_trim(kenney("impact", "impactPunch_medium_000"), -40)
    x = mix([(0.0, pun, 1.0), (0.0, pil, 0.7)])
    x = tail_cut(x, -45, 15, 0.45); x = fades(x, 0.0008, 0.05)
    save("sword/sword_hit_1_flesh", x, -18, "Kenney Impact Sounds impactPunch_medium_000.ogg (CC0) + freesound #872227 'Soft Impact - Pillow Hit' by KoimeMatsuchiya (CC0), layered", "sword")
    cl = onset_trim(kenney("rpg", "cloth4"), -40)
    x = mix([(0.0, pil, 1.0), (0.0, cl, 0.55)])
    x = tail_cut(x, -45, 15, 0.45); x = fades(x, 0.0008, 0.05)
    save("sword/sword_hit_2_cloth", x, -18, "freesound #872227 'Soft Impact - Pillow Hit' by KoimeMatsuchiya (CC0) + Kenney RPG Audio cloth4.ogg (CC0), layered", "sword")
    m = hp(slice_(fs(334169), 0.0605, 0.52), 120, 4)
    m = onset_trim(m, -34, 1.0)
    m = tail_cut(m, -50, 20, 0.5); m = fades(m, 0.0015, 0.08)
    save("sword/sword_hit_3_metal", m, -18, "freesound #334169 'Sword Clash' by loudernoises (CC0), one clash sliced, high-pass 120 Hz", "sword")

# ------------------------------------------------------------------ breath
def breath():
    b = hp(fs(151215), 140, 4)
    src = "freesound #151215 'Female Breathing Heavily (2)' by OwlStorm (CC0), one exertion exhale sliced, high-pass 140 Hz"
    for i, (a, e) in enumerate([(0.10, 0.50), (0.92, 1.28), (1.74, 2.12), (2.52, 2.90)], 1):
        x = slice_(b, a, e)
        x = onset_trim(x, -38, 4)
        x = tail_cut(x, -40, 15)
        x = fades(x, 0.012, 0.05)
        save(f"breath/sprint_breath_{i}", x, -18, src, "breath")

if __name__ == "__main__":
    ui(); footsteps(); sword(); breath()
    mp = os.path.join(A, "tools", "control_feel_manifest.json")
    old = json.load(open(mp)) if os.path.exists(mp) else []
    det_p = os.path.join(HERE, "control_feel_details.json")
    det = json.load(open(det_p)) if os.path.exists(det_p) else {}
    for r in old:
        if isinstance(r, dict): det[r["file"]] = r
    for r in MAN: det[r["file"]] = r
    json.dump(det, open(det_p, "w"), indent=1)
    triples = [[k, det[k]["dur"], det[k]["src"]] for k in sorted(det)]
    json.dump(triples, open(mp, "w"), indent=1)
    print(len(MAN), "files")
