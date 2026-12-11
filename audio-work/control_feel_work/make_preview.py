"""Build ../previews/control_feel_preview.mp3: every control-feel file in group order,
0.45 s between files, 1.1 s between groups. Files are used as delivered (no re-levelling)."""
import os, subprocess
import numpy as np, soundfile as sf
SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "sfx", "control_feel")
OUT = os.path.join(HERE, "..", "previews", "control_feel_preview.mp3")
def dec(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ar", str(SR), "-f", "f32le", "-ac", "2", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
groups = [
    ("UI", ["ui/ui_interact_1", "ui/ui_interact_2", "ui/ui_interact_3", "ui/ui_confirm", "ui/ui_cancel", "ui/ui_hover_tick"]),
    ("Asphalt walk", [f"footsteps/asphalt/footstep_asphalt_walk_{i:02d}" for i in range(1, 7)]),
    ("Asphalt run", [f"footsteps/asphalt/footstep_asphalt_run_{i:02d}" for i in range(1, 4)]),
    ("Wood walk", [f"footsteps/wood/footstep_wood_walk_{i:02d}" for i in range(1, 7)]),
    ("Wood run", [f"footsteps/wood/footstep_wood_run_{i:02d}" for i in range(1, 4)]),
    ("Grass walk", [f"footsteps/grass/footstep_grass_walk_{i:02d}" for i in range(1, 6)]),
    ("Grass run", [f"footsteps/grass/footstep_grass_run_{i:02d}" for i in range(1, 4)]),
    ("Sword swing", [f"sword/sword_swing_{i}" for i in range(1, 4)]),
    ("Sword hit", ["sword/sword_hit_1_flesh", "sword/sword_hit_2_cloth", "sword/sword_hit_3_metal"]),
    ("Sprint breath", [f"breath/sprint_breath_{i}" for i in range(1, 5)]),
]
parts = [np.zeros((int(0.3 * SR), 2), np.float32)]
timeline = []
t = 0.3
for gi, (name, files) in enumerate(groups):
    if gi: parts.append(np.zeros((int(1.1 * SR), 2), np.float32)); t += 1.1
    timeline.append((name, []))
    for fi, f in enumerate(files):
        if fi: parts.append(np.zeros((int(0.45 * SR), 2), np.float32)); t += 0.45
        x = dec(os.path.join(SRC, f + ".ogg"))
        timeline[-1][1].append((round(t, 2), os.path.basename(f)))
        parts.append(x); t += len(x) / SR
parts.append(np.zeros((int(0.6 * SR), 2), np.float32))
y = np.concatenate(parts)
tmp = "/tmp/cf_preview.wav"
sf.write(tmp, y, SR, subtype="PCM_24")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-c:a", "libmp3lame", "-q:a", "2", OUT], check=True)
print(f"{OUT}: {len(y)/SR:.1f}s")
for name, items in timeline:
    print(f"{name:14s}", "  ".join(f"{tt:6.2f} {n}" for tt, n in items))
