"""Stitch a ~85 s preview reel (MP3) of the loops, stingers, SFX and ambience.
Run: python3 make_reel.py  -> ../preview_reel.mp3, plus a printed timeline."""
import os, subprocess, tempfile
import numpy as np, soundfile as sf
from synthlib import SR, limiter, lufs, fade, to_stereo

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
cache = {}


def load(rel):
    if rel not in cache:
        x, sr = sf.read(os.path.join(A, rel))
        assert sr == SR
        cache[rel] = to_stereo(x) if x.ndim == 1 else x
    return cache[rel]


total = 92.0
out = np.zeros((int(total * SR), 2))
timeline = []


def put(t, x, gain_db=0.0, label=None):
    i = int(t * SR)
    k = min(len(x), len(out) - i)
    out[i:i + k] += x[:k] * 10 ** (gain_db / 20)
    if label:
        timeline.append((t, label))


def seg(rel, start_in, dur, fin=1.0, fout=1.5):
    x = load(rel)
    n = int(dur * SR)
    s = int(start_in * SR)
    idx = (s + np.arange(n)) % len(x)      # wraps like a loop, so any slice length works
    y = x[idx].copy()
    y[: int(fin * SR)] *= np.linspace(0, 1, int(fin * SR))[:, None]
    y[-int(fout * SR):] *= np.linspace(1, 0, int(fout * SR))[:, None]
    return y


t = 0.0
put(t, seg("music/campus_day.ogg", 0, 21, 0.8, 1.5), 0, "campus_day (lo-fi daytime loop)")
# CampusOS SFX demo over the room bed
t0 = 19.5
put(t0, seg("ambience/amb_campusos_room.ogg", 0, 17, 1.0, 1.5), 12.0, "CampusOS SFX demo over amb_campusos_room")
ev = [
    (0.6, "sfx/ui_campusos_boot.ogg", 4, "ui_campusos_boot"),
    (4.7, "sfx/ui_window_open.ogg", 4, "ui_window_open"),
    (5.2, "sfx/ui_terminal_type_burst.ogg", 8, "ui_terminal_type_burst + key clicks"),
    (6.9, "sfx/ui_key_enter.ogg", 8, None),
    (7.4, "sfx/ui_login_fail.ogg", 4, "ui_login_fail"),
    (8.4, "sfx/ui_login_success.ogg", 4, "ui_login_success"),
    (10.0, "sfx/ui_notification.ogg", 4, "ui_notification"),
    (11.2, "sfx/ui_check_fail.ogg", 4, "ui_check_fail"),
    (11.8, "sfx/ui_check_pass.ogg", 4, "ui_check_pass"),
    (12.8, "sfx/ui_submit_upload.ogg", 4, "ui_submit_upload"),
    (14.7, "sfx/ui_alert_intrusion.ogg", 4, "ui_alert_intrusion"),
]
for off, rel, g, lab in ev:
    put(t0 + off, load(rel), g, lab)
for i, off in enumerate([5.0, 7.0]):
    pass
# tension loop
t1 = 35.5
put(t1, seg("music/campusos_tension.ogg", 0, 21, 1.5, 1.5), 0, "campusos_tension (hacking loop)")
# stingers
t2 = 55.0
for i, (nm, d) in enumerate([("discovery", 4.4), ("access_granted", 3.4), ("alert_caught", 4.6)]):
    put(t2, load(f"music/stinger_{nm}.ogg"), 0, "stinger_" + nm)
    t2 += d
# night + waterfront
t3 = t2 - 0.5
put(t3, seg("music/night_town.ogg", 0, 20, 1.2, 3.0), 0, "night_town (night loop)")
put(t3 + 1.0, seg("ambience/amb_harbor_waterfront.ogg", 0, 15, 1.5, 2.0), 6.0, "amb_harbor_waterfront under it")
t4 = t3 + 19.0
put(t4, load("music/stinger_mission_complete.ogg"), 0, "stinger_mission_complete")
end = t4 + 4.6
out = out[: int(end * SR)]
out = fade(out, 0.01, 0.8)
# loudness: -16 LUFS integrated, -1 dBTP-ish
out = out * 10 ** ((-16 - lufs(out)) / 20)
out = limiter(out, -1.5)
with tempfile.TemporaryDirectory() as td:
    w = os.path.join(td, "r.wav")
    sf.write(w, out.astype(np.float32), SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libmp3lame", "-b:a", "192k",
                    "-metadata", "title=White Hat, Black Tricks - first audio pass (MELON DIABLO)",
                    os.path.join(A, "preview_reel.mp3")], check=True)
print(f"reel {len(out) / SR:.1f}s  {lufs(out):.1f} LUFS")
for tt, lab in sorted(timeline):
    print(f"  {int(tt // 60)}:{tt % 60:04.1f}  {lab}")
