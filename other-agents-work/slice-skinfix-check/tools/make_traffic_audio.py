"""Dec 11 traffic: synthesize the car horn (original, no samples, no licence needed).
Run: python3 tools/make_traffic_audio.py  -> audio/sfx/traffic/car_horn.ogg (via ffmpeg, libvorbis)."""
import numpy as np, wave, os, subprocess
SR = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "audio", "sfx", "traffic")
os.makedirs(OUT, exist_ok=True)

def horn(dur=0.42, f1=405.0, f2=508.0):
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for f in (f1, f2):            # two-tone car horn: rich odd/even harmonics like a vibrating diaphragm
        for k in range(1, 9):
            x += (0.9 ** k) / k * np.sin(2 * np.pi * f * k * t + 0.3 * k)
    x += 0.15 * np.sign(np.sin(2 * np.pi * f1 * t))      # a bit of buzz
    # gentle low-pass (one pole) so it isn't harsh
    y = np.empty_like(x); acc = 0.0; a = 0.35
    for i, v in enumerate(x):
        acc += a * (v - acc); y[i] = acc
    env = np.ones_like(t)
    att, rel = int(0.018 * SR), int(0.07 * SR)
    env[:att] = np.linspace(0, 1, att)
    env[-rel:] = np.linspace(1, 0, rel)
    return y * env

x = np.concatenate([horn(0.16), np.zeros(int(0.07 * SR)), horn(0.34)])   # "beep-beeep"
x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
wav = os.path.join(OUT, "car_horn.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
ogg = os.path.join(OUT, "car_horn.ogg")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "5", ogg], check=True)
os.remove(wav)
print("wrote", ogg, os.path.getsize(ogg), "bytes")
