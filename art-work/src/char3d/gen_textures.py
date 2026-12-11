"""Painted textures for 3D Jules (system python + Pillow + numpy). Original, made in code."""
import numpy as np, os, math, random
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../characters/3d/textures"))
os.makedirs(OUT, exist_ok=True)

def eye(W=1024, H=512):
    u = (np.arange(W) + 0.5) / W; v = (np.arange(H) + 0.5) / H
    U, V = np.meshgrid(u, v)
    phi = V * 180.0            # image row 0 (top) = v 1 = front pole after PIL flip; see note below
    th = U * 2 * np.pi
    rng = np.random.default_rng(4)
    fib = np.zeros_like(U)
    for k in range(1, 48):
        fib += np.sin(th * k * 3 + rng.uniform(0, 6.28) + phi * 0.2 * rng.uniform(-1, 1)) / (k ** 0.55)
    fib = (fib - fib.min()) / (fib.max() - fib.min())
    sclera = np.ones(U.shape + (3,)) * np.array([236, 228, 220]) / 255
    pink = np.clip((phi - 50) / 60, 0, 1)[..., None]
    sclera = sclera * (1 - 0.22 * pink) + np.array([214, 160, 150]) / 255 * 0.22 * pink
    # a few faint veins
    for k in range(14):
        a0 = rng.uniform(0, 2 * np.pi)
        vein = np.exp(-((th - a0 - 0.05 * np.sin(phi * 0.3 + k)) ** 2) / 0.0004) * np.clip((phi - 45) / 50, 0, 1)
        sclera = sclera * (1 - 0.25 * vein[..., None] * 0.5) + np.array([0.75, 0.3, 0.3]) * 0.12 * vein[..., None]
    mid = np.array([92, 52, 26]) / 255; dark = np.array([30, 16, 9]) / 255; amber = np.array([150, 92, 40]) / 255
    iris = mid * (0.55 + 0.75 * fib[..., None])
    collar = np.exp(-((phi - 13.5) / 2.8) ** 2)[..., None]
    iris = iris * (1 - 0.65 * collar) + amber * 0.65 * collar * (0.6 + 0.7 * fib[..., None])
    limbal = np.clip((phi - 23) / 5, 0, 1)[..., None]
    iris = iris * (1 - limbal) + dark * limbal
    edge = np.clip((29.5 - phi) / 1.4, 0, 1)[..., None]
    col = sclera * (1 - edge) + iris * edge
    pup = np.clip((10.0 - phi) / 0.8, 0, 1)[..., None]
    col = col * (1 - pup) + np.array([0.02, 0.018, 0.018]) * pup
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "jules_eye_albedo.png"))

def brow(W=1024, H=256, seed=3):
    rnd = random.Random(seed)
    big = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for i in range(4200):
        t = rnd.random()                     # 0 = inner end, 1 = outer end
        x = t * W * 2 * 0.98 + 10
        # density + thickness: full in the middle, thinner at the tail
        hgt = (0.85 - 0.45 * t) * H * 2
        y = H - hgt / 2 + rnd.random() * hgt
        if rnd.random() > (1.0 - 0.55 * t ** 2): continue
        ang = math.radians(-70 + 55 * t + rnd.uniform(-12, 12)) if t < 0.2 else math.radians(-18 + 10 * t + rnd.uniform(-10, 10))
        L = rnd.uniform(18, 46)
        x2, y2 = x + L * math.cos(ang), y + L * math.sin(ang)
        c = rnd.randint(8, 24)
        d.line([(x, y), (x2, y2)], fill=(c, c - 4, c - 6, rnd.randint(170, 255)), width=rnd.choice((3, 4, 4, 5)))
    img = big.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
    img.save(os.path.join(OUT, "jules_brow_rgba.png"))

eye(); brow(); print("ok")
