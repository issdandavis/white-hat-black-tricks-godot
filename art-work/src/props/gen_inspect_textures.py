"""Close-up (inspect view) textures for the carved bird and the Name Log notebook. Own procedural art, numpy + Pillow.
Outputs to props/textures/: bird_wood_2k / _normal / _rough, nb_cover_2k / _normal, nb_label_1k, nb_page_blank_2k, nb_page_name_log_1k.
Tileable in U (integer periods) so lathe seams are invisible. Caveat (SIL OFL 1.1) is used only to draw the word 'names'."""
import sys, numpy as np
sys.path.insert(0, "/workspace/college-hacker-game/art-work/src")
from PIL import Image, ImageDraw, ImageFilter
from artlib import font
OUT = "/workspace/college-hacker-game/art-work/props/textures/"
rng = np.random.default_rng(11)

def blur(a, s):
    return np.asarray(Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s))).astype(float) / 255

def noise_tile(h, w, cells_y, cells_x, seed):
    r = np.random.default_rng(seed); g = r.random((cells_y + 1, cells_x))
    g = np.concatenate([g, g[:, :1]], 1)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w + w // cells_x, h), Image.BICUBIC)
    return np.asarray(im).astype(float)[:, :w] / 255

def normal_from_height(hm, strength):
    gx = np.roll(hm, -1, 1) - np.roll(hm, 1, 1); gy = np.roll(hm, -1, 0) - np.roll(hm, 1, 0)
    n = np.stack([-gx * strength, gy * strength, np.ones_like(hm)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)

def bird_wood(S=2048):
    # grain runs along V (up the body). stripes vary across U with wobble; fine fibres; pores; carved chisel facets
    y = np.linspace(0, 1, S)[:, None]; x = np.linspace(0, 1, S, endpoint=False)[None, :]
    wob = 0.012 * np.sin(2 * np.pi * (3 * x) + y * 5) + 0.02 * (noise_tile(S, S, 6, 8, 1) - 0.5)
    ring = 0.5 + 0.5 * np.sin(2 * np.pi * 22 * (x + wob))
    ring = ring ** 1.2
    fib = noise_tile(S, S, 8, 512, 2); fib = 0.6 * fib + 0.4 * noise_tile(S, S, 16, 256, 3)
    pores = (noise_tile(S, S, 256, 384, 4) > 0.86).astype(float) * (0.5 + 0.5 * noise_tile(S, S, 256, 384, 5))
    blotch = noise_tile(S, S, 5, 6, 6)
    g = 0.18 * ring + 0.5 * fib + 0.32 * blotch
    base = np.array([206, 166, 112]) / 255; dark = np.array([150, 106, 62]) / 255
    col = dark * (1 - g[..., None]) + base * g[..., None]
    col *= (1 - 0.25 * pores[..., None])
    col *= 0.94 + 0.12 * blotch[..., None]
    # sapwood warmth variation
    col[..., 0] *= 1 + 0.03 * (blotch - 0.5)
    Image.fromarray((col.clip(0, 1) * 255).astype(np.uint8)).save(OUT + "bird_wood_2k.png")
    # height: grain valleys + pores + chisel facet ripples (low-frequency steps)
    facets = np.floor(noise_tile(S, S, 10, 12, 7) * 6) / 6
    hm = 0.5 * fib + 0.3 * ring - 0.6 * pores + 0.9 * blur(facets, 6)
    Image.fromarray(normal_from_height(hm, 6.0)).resize((1024, 1024), Image.LANCZOS).save(OUT + "bird_wood_normal.png")
    rough = (0.55 + 0.25 * (1 - g) + 0.15 * pores)[..., None].repeat(3, 2).clip(0, 1)
    Image.fromarray((rough * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(OUT + "bird_wood_rough.png")

def nb_cover(S=2048):
    # dark teal cloth (matches the old 512 cover: ~ #21333B) with a visible woven thread, worn edges handled by the mesh bevel
    ys, xs = np.mgrid[0:S, 0:S]; period = 8
    warp = 0.5 + 0.5 * np.sin(2 * np.pi * xs / period); weft = 0.5 + 0.5 * np.sin(2 * np.pi * ys / period)
    chk = ((xs // period + ys // period) % 2)
    weave = np.where(chk == 0, warp, weft) * 0.6 + 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * (xs + ys) / (period * 2)))
    slub = noise_tile(S, S, 64, 64, 8) * 0.5 + 0.5 * noise_tile(S, S, 8, 8, 9)
    wear = noise_tile(S, S, 3, 3, 10)
    k = 0.80 + 0.14 * weave + 0.10 * (slub - 0.5) + 0.06 * (wear - 0.5)
    base = np.array([34, 54, 62]) / 255
    col = base[None, None, :] * k[..., None]
    Image.fromarray((col.clip(0, 1) * 255).astype(np.uint8)).save(OUT + "nb_cover_2k.png")
    Image.fromarray(normal_from_height(weave * 0.8 + 0.3 * slub, 3.0)).resize((1024, 1024), Image.LANCZOS).save(OUT + "nb_cover_normal.png")

def nb_label():
    W, H = 1024, 512
    im = Image.new("RGB", (W, H), (236, 227, 204)); d = ImageDraw.Draw(im)
    n = (rng.normal(scale=3, size=(H, W, 1)))
    arr = np.asarray(im).astype(float) + n; im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 11, H - 11], outline=(112, 92, 70), width=8)
    d.rectangle([26, 26, W - 27, H - 27], outline=(150, 128, 100), width=2)
    f = font("hand", 230, 600); t = "names"; bb = d.textbbox((0, 0), t, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1] - 6), t, font=f, fill=(62, 46, 32))
    # a ballpoint underline
    d.line([(300, 400), (460, 396), (700, 402)], fill=(62, 46, 32), width=5)
    im.save(OUT + "nb_label_1k.png")

def nb_page_blank():
    W, H = 1448, 2048   # 148 x 210 mm page at ~250 dpi
    base = np.array([238, 229, 208], float)
    arr = np.zeros((H, W, 3)) + base
    fib = noise_tile(H, W, 256, 128, 12)
    arr += (fib[..., None] - 0.5) * 9 + rng.normal(scale=1.8, size=(H, W, 1))
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for y in range(270, H - 90, 90): d.line([(80, y), (W - 70, y)], fill=(120, 150, 190, 130), width=3)
    d.line([(212, 0), (212, H)], fill=(210, 90, 90, 150), width=4)
    im.save(OUT + "nb_page_blank_2k.png")

bird_wood(); nb_cover(); nb_label(); nb_page_blank()
import shutil
shutil.copy("/workspace/college-hacker-game/art-work/posters/quiet_name_log_page_1024x1408.png", OUT + "nb_page_name_log_1k.png")
print("inspect textures done")
