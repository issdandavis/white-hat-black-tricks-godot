"""previews/orie_fernhollow_kit_preview.mp3: all 11 lines, then the 6 footsteps in a walking rhythm, then the motif. -16 LUFS mp3."""
import os, subprocess, numpy as np, soundfile as sf
SR = 44100
K = os.path.dirname(os.path.abspath(__file__)) + "/orie_fernhollow"; O = f"{K}/out"; P = "/workspace/college-hacker-game/audio-work/previews"
def rd(n):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{O}/{n}.ogg", "-ar", "44100", "-ac", "2", "-c:a", "pcm_f32le", "/tmp/_pv.wav"], check=True)
    return sf.read("/tmp/_pv.wav")[0]
order = ["orie_greet_01", "orie_greet_02", "orie_idle_01", "orie_idle_02", "orie_idle_03", "orie_idle_04", "orie_react_surprise_01", "orie_react_hit_01", "orie_react_laugh_01", "orie_goodbye_01", "orie_goodbye_02"]
parts = []
for n in order: parts += [rd(n), np.zeros((int(0.45 * SR), 2))]
parts.append(np.zeros((int(0.6 * SR), 2)))
for i in range(1, 7):
    parts.append(rd(f"orie_footstep_{i:02d}")); parts.append(np.zeros((int(0.28 * SR), 2)))
parts.append(np.zeros((int(0.8 * SR), 2))); parts.append(rd("orie_motif_town_crier"))
y = np.concatenate(parts)
n = int(0.02 * SR); y[:n] *= np.linspace(0, 1, n)[:, None]; n = int(0.4 * SR); y[-n:] *= np.linspace(1, 0, n)[:, None]
sf.write("/tmp/_pv_all.wav", y, SR, subtype="PCM_24")
out = f"{P}/orie_fernhollow_kit_preview.mp3"; adj = 0.0
for _ in range(3):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_pv_all.wav", "-af", f"volume={adj}dB,alimiter=limit=0.84:level=disabled:attack=5:release=60", "-c:a", "libmp3lame", "-b:a", "192k", out], check=True)
    d = subprocess.run(["ffmpeg", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(d.split("I:")[-1].split("LUFS")[0]); Pk = float(d.split("Peak:")[-1].split("dBFS")[0])
    print("lufs", I, "peak", Pk, "dur", round(len(y) / SR, 1))
    if abs(I + 16) < .15: break
    adj += -16 - I
