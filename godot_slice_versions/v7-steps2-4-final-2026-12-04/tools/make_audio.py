"""Generate the slice's ambient sounds (all synthesized, no samples, no licenses needed).
Run: python3 tools/make_audio.py   -> writes audio/*.wav (22.05 kHz mono 16-bit)."""
import numpy as np, wave, os
SR = 22050
OUT = os.path.join(os.path.dirname(__file__), "..", "audio")
rng = np.random.default_rng(2026)

def lowpass(x, a):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc); y[i] = acc
    return y

def loopify(x, fade=0.25):
    n = int(fade * SR); head = x[:n].copy(); x = x[n:].copy()
    ramp = np.linspace(0, 1, n); x[-n:] = x[-n:] * (1 - ramp) + head * ramp
    return x

def save(name, x, peak=0.6):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("wrote", name, round(len(x) / SR, 2), "s")

def t(sec): return np.arange(int(sec * SR)) / SR

# city day: soft traffic wash + birds
d = 8.25; tt = t(d)
x = lowpass(rng.normal(0, 1, len(tt)), 0.02) * 1.5
for _ in range(9):
    s = rng.uniform(0.3, d - 0.8); f0 = rng.uniform(2500, 4200)
    for k in range(rng.integers(2, 5)):
        st = s + k * 0.11; m = (tt >= st) & (tt < st + 0.08); u = (tt[m] - st) / 0.08
        x[m] += 0.25 * np.sin(2 * np.pi * (f0 + 900 * u) * (tt[m] - st)) * np.sin(np.pi * u)
save("city_day.wav", loopify(x), 0.5)

# night: crickets + far hum
x = 0.15 * lowpass(rng.normal(0, 1, len(tt)), 0.01)
chirp = (np.sin(2 * np.pi * 4.5 * tt) > 0.6) * (np.sin(2 * np.pi * 30 * tt) > 0)
x += 0.25 * np.sin(2 * np.pi * 4300 * tt) * chirp
chirp2 = (np.sin(2 * np.pi * 3.7 * tt + 1) > 0.7) * (np.sin(2 * np.pi * 26 * tt) > 0)
x += 0.18 * np.sin(2 * np.pi * 3900 * tt) * chirp2
save("night.wav", loopify(x), 0.45)

# laundromat: mains hum + tumbling drum
d = 5.0; tt = t(d)
x = 0.5 * np.sin(2 * np.pi * 60 * tt) + 0.3 * np.sin(2 * np.pi * 120 * tt)
x += lowpass(rng.normal(0, 1, len(tt)), 0.05) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * tt)) * 2.0
for k in range(6):   # zipper/button clunks in the drum
    st = 0.4 + k * 0.8; m = (tt >= st) & (tt < st + 0.05)
    x[m] += 0.8 * np.sin(2 * np.pi * 220 * (tt[m] - st)) * np.exp(-(tt[m] - st) * 60)
save("laundromat.wav", loopify(x, 0.2), 0.5)

# cafe murmur + cup clinks + steam
d = 8.25; tt = t(d)
x = lowpass(rng.normal(0, 1, len(tt)), 0.12) - lowpass(rng.normal(0, 1, len(tt)), 0.02)
syll = lowpass(np.abs(rng.normal(0, 1, len(tt))), 0.0015)
x *= syll * 3
for _ in range(7):
    st = rng.uniform(0.2, d - 0.6); m = (tt >= st) & (tt < st + 0.5)
    f = rng.uniform(2200, 3400)
    x[m] += 0.5 * np.sin(2 * np.pi * f * (tt[m] - st)) * np.exp(-(tt[m] - st) * 18)
save("cafe.wav", loopify(x), 0.45)

# neon buzz
d = 2.0; tt = t(d)
x = sum(np.sin(2 * np.pi * 120 * k * tt) / k for k in range(1, 8)) * 0.3
x += 0.05 * rng.normal(0, 1, len(tt))
save("neon_buzz.wav", x, 0.25)

# bus engine idle + chime
d = 3.0; tt = t(d)
x = np.sin(2 * np.pi * 45 * tt) * (0.7 + 0.3 * np.sin(2 * np.pi * 6 * tt)) + 0.4 * lowpass(rng.normal(0, 1, len(tt)), 0.03)
save("bus_engine.wav", x, 0.55)
tt = t(1.2)
x = np.zeros_like(tt)
for st, f in [(0.0, 880), (0.35, 660)]:
    m = tt >= st; x[m] += np.sin(2 * np.pi * f * (tt[m] - st)) * np.exp(-(tt[m] - st) * 4)
save("bus_chime.wav", x, 0.6)

# apartment radio: chill four-chord synth loop (original, 90 bpm)
bpm = 90; beat = 60 / bpm; bars = 4; d = bars * 4 * beat; tt = t(d)
chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 66]]
x = np.zeros_like(tt)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
for b, ch in enumerate(chords):
    st = b * 4 * beat; m = (tt >= st) & (tt < st + 4 * beat); lt = tt[m] - st
    env = np.minimum(1, lt * 4) * np.exp(-lt * 0.35)
    for n in ch:
        x[m] += 0.18 * env * (np.sin(2 * np.pi * hz(n) * lt) + 0.3 * np.sin(2 * np.pi * hz(n) * 2 * lt))
    arp = np.zeros_like(lt)
    for k in range(8):
        s2 = k * beat / 2; mm = (lt >= s2); l2 = lt[mm] - s2
        arp[mm] += 0.22 * np.sin(2 * np.pi * hz(ch[k % 4] + 12) * l2) * np.exp(-l2 * 9)
    x[m] += arp
    kick = np.zeros_like(lt)
    for k in range(4):
        s2 = k * beat; mm = lt >= s2; l2 = lt[mm] - s2
        kick[mm] += 0.6 * np.sin(2 * np.pi * (50 + 80 * np.exp(-l2 * 30)) * l2) * np.exp(-l2 * 12)
    x[m] += kick
save("apartment_radio.wav", x, 0.5)

tt = t(0.12)
save("ui_blip.wav", np.sin(2 * np.pi * (900 + 600 * tt / 0.12) * tt) * np.exp(-tt * 25), 0.4)
tt = t(0.35)
save("hit.wav", lowpass(rng.normal(0, 1, len(tt)), 0.3) * np.exp(-tt * 18) + np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 14), 0.7)
