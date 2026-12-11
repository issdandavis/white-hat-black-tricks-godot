"""Lampwell Threshold textures: derived from CC0 Poly Haven scans (vendor/polyhaven/) + our own procedural bronze/linen/wood.
Output 2K (ultra/high) and 1K (medium/low) to art-work/dive/lampwell/textures/ and dive/enemies/textures/."""
import numpy as np
from PIL import Image, ImageFilter
from pathlib import Path
V = Path("/workspace/college-hacker-game/art-work/vendor/polyhaven")
O = Path("/workspace/college-hacker-game/art-work/dive/lampwell/textures")
E = Path("/workspace/college-hacker-game/art-work/dive/enemies/textures")
def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32) / 255.0
def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def save(arr, name, folder=O, q=92):
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))
    im.save(folder / f"{name}_2k.jpg", quality=q); im.resize((1024, 1024), Image.Resampling.LANCZOS).save(folder / f"{name}_1k.jpg", quality=q)
def load(n): return np.asarray(Image.open(V / n).convert("RGB").resize((2048, 2048), Image.Resampling.LANCZOS), np.float32) / 255.0
def flatten(lin, sigma=96):
    """Divide out the low-frequency tone (baked light/AO gradients), so rotated/tiled cells do not checker."""
    from PIL import ImageFilter as _F
    Lm = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    big = np.asarray(Image.fromarray(np.clip(Lm * 255, 0, 255).astype(np.uint8)).filter(_F.GaussianBlur(sigma)), np.float32) / 255 + 1e-3
    return np.clip(lin * (Lm.mean() / big)[..., None], 0, 1)
def tint(src, light, dark, keep=0.18, gamma=1.0, lo=0.25, hi=0.80):
    lin = flatten(srgb2lin(src)); L = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    a, b = np.percentile(L, 3), np.percentile(L, 97); t = np.clip((L - a) / (b - a + 1e-6), 0, 1) ** gamma
    t = lo + (hi - lo) * t  # where in the dark->light ramp
    ramp = srgb2lin(dark)[None, None] + (srgb2lin(light) - srgb2lin(dark))[None, None] * ((t - lo) / (hi - lo))[..., None]
    chroma = lin / (L[..., None] + 1e-4) * ramp.mean(-1, keepdims=True)   # original hue, palette brightness
    return lin2srgb(ramp * (1 - keep) + chroma * keep)
def rough_remap(name, lo, hi):
    r = np.asarray(Image.open(V / name).convert("L").resize((2048, 2048), Image.Resampling.LANCZOS), np.float32) / 255.0
    a, b = np.percentile(r, 2), np.percentile(r, 98); return lo + (hi - lo) * np.clip((r - a) / (b - a + 1e-6), 0, 1)
def copy_n(src, dst):
    im = Image.open(V / src).convert("RGB").resize((2048, 2048), Image.Resampling.LANCZOS)
    im.save(O / f"{dst}_2k.jpg", quality=94); im.resize((1024, 1024), Image.Resampling.LANCZOS).save(O / f"{dst}_1k.jpg", quality=94)
def orm(ao, rough, metal, name, folder=O):
    save(np.stack([ao, rough, metal], -1), name, folder)
def gray(n): return np.asarray(Image.open(V / n).convert("L").resize((2048, 2048), Image.Resampling.LANCZOS), np.float32) / 255.0
# --- stone (Poly Haven CC0) ---
LIGHT, JOINT = hexc("#E6DFD0"), hexc("#B7A990")
sets = {"ashlar": "white_sandstone_blocks_02", "block": "large_sandstone_blocks_01", "paving": "seaworn_stone_tiles"}
for dst, src in sets.items():
    light = LIGHT if dst != "paving" else hexc("#DCD3C2")
    dark = JOINT * (0.78 if dst == "paving" else 0.85)
    save(tint(load(f"{src}_diff_2k.jpg"), light, dark, keep=0.10 if dst == "block" else 0.2), f"{dst}_albedo")
    copy_n(f"{src}_nor_gl_2k.jpg", f"{dst}_normal")
    orm(0.35 + 0.65 * gray(f"{src}_ao_2k.jpg"), rough_remap(f"{src}_rough_2k.jpg", 0.72, 0.88), np.zeros((2048, 2048), np.float32), f"{dst}_orm")
# --- procedural (ours): bronze, electrum, linen, wood ---
rng = np.random.default_rng(11)
def fbm(n=2048, oct=6, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); amp = 1.0; tot = 0
    for o in range(oct):
        s = 4 * 2 ** o; g = r.random((s, s)).astype(np.float32)
        up = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.Resampling.BICUBIC), np.float32) / 255
        out += amp * up; tot += amp; amp *= 0.5
    return out / tot
def pnoise(n=2048, f0=8.0, slope=1.6, seed=0, aniso=1.0):
    """Tileable (periodic) noise: white noise shaped in the frequency domain. aniso>1 stretches features along x (brushing)."""
    r = np.random.default_rng(seed); w = r.standard_normal((n, n)).astype(np.float32)
    fy = np.fft.fftfreq(n)[:, None] * n; fx = np.fft.fftfreq(n)[None, :] * n
    k = np.sqrt((fx / aniso) ** 2 + (fy) ** 2) + 1e-3
    F = np.fft.fft2(w) * (1.0 / (1 + (k / f0) ** slope)) * (k > 0.9)
    o = np.real(np.fft.ifft2(F)); o = (o - o.mean()) / (o.std() + 1e-6); return np.clip(0.5 + 0.18 * o, 0, 1).astype(np.float32)
def dimples(n=2048, count=900, rad=34, seed=3):
    """Hammered-metal dimples, tileable: impulses convolved (FFT) with a soft bowl kernel."""
    r = np.random.default_rng(seed); imp = np.zeros((n, n), np.float32)
    imp[r.integers(0, n, count), r.integers(0, n, count)] = r.uniform(0.6, 1.0, count)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); yy = np.minimum(yy, n - yy); xx = np.minimum(xx, n - xx)
    d = np.sqrt(xx ** 2 + yy ** 2) / rad; ker = np.clip(1 - d ** 2, 0, 1) ** 2
    return np.real(np.fft.ifft2(np.fft.fft2(imp) * np.fft.fft2(ker))).astype(np.float32)
n1, n2 = pnoise(f0=6, seed=1), pnoise(f0=10, seed=2)
streak = pnoise(f0=60, slope=1.2, seed=4, aniso=40.0)                       # brushing along U
dim = np.clip(dimples(), 0, 1.4) / 1.4
speck = pnoise(f0=48, slope=2.0, seed=6)
pat = np.clip((speck - 0.72) * 6, 0, 1) * np.clip((n1 - 0.45) * 4, 0, 1)    # sparse small verdigris, only in some regions
base = hexc("#B8864A")[None, None] * (0.94 + 0.12 * (n2[..., None] - 0.5) + 0.10 * (streak[..., None] - 0.5) - 0.06 * dim[..., None])
bronze = base * (1 - pat[..., None]) + hexc("#5E8A72")[None, None] * pat[..., None]
save(bronze, "bronze_albedo")
orm(1 - 0.18 * pat - 0.12 * dim, np.clip(0.30 + 0.14 * (streak - 0.5) + 0.10 * dim + 0.45 * pat, 0, 1), 1 - 0.85 * pat, "bronze_orm")
el = hexc("#E8D6A0")[None, None] * (0.95 + 0.08 * (n2[..., None] - 0.5) + 0.06 * (streak[..., None] - 0.5))
save(el, "electrum_albedo"); orm(np.ones_like(n1), np.clip(0.18 + 0.12 * (streak - 0.5) + 0.06 * n1, 0, 1), np.ones_like(n1), "electrum_orm")
# bronze normal: dimples (strong) + brushing (fine) + patina crust (tileable gradients via np.roll)
hh = 0.8 * (1 - dim) + 0.12 * streak + 0.25 * pat
gx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) * 0.5; gy = (np.roll(hh, -1, 0) - np.roll(hh, 1, 0)) * 0.5; st = 9.0
nrm = np.stack([-gx * st, gy * st, np.ones_like(hh)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
save(nrm * 0.5 + 0.5, "bronze_normal")
fbm = lambda n=2048, oct=6, seed=0: pnoise(n, 8.0, 1.6, seed)
# linen: weave
y, x = np.mgrid[0:2048, 0:2048].astype(np.float32)
weave = 0.5 + 0.25 * np.sin(x / 2048 * 2 * np.pi * 320) * np.sin(y / 2048 * 2 * np.pi * 320) + 0.15 * (fbm(seed=5) - 0.5)
for nm, c in (("linen_teal", "#3A7A74"), ("linen_pale", "#C9D6B8")):
    save(hexc(c)[None, None] * (0.85 + 0.3 * weave[..., None]), nm + "_albedo", E)
save(hexc("#3A7A74")[None, None] * (0.85 + 0.3 * weave[..., None]), "linen_teal_albedo", O)
# wood (spars, staff)
grain = 0.5 + 0.5 * np.sin((x / 2048 * 40 + 6 * fbm(seed=7)) * 2 * np.pi)
for nm, c in (("wood_spar", "#6A4A2A"), ("wood_staff", "#3A2A1C")):
    save(hexc(c)[None, None] * (0.8 + 0.35 * grain[..., None]), nm + "_albedo", E)
for nm in ("bronze_albedo", "bronze_orm", "bronze_normal", "electrum_albedo", "electrum_orm"):
    for r in ("2k", "1k"):
        (E / f"{nm}_{r}.jpg").write_bytes((O / f"{nm}_{r}.jpg").read_bytes())
print("TEX OK", sorted(p.name for p in O.iterdir())[:40])
