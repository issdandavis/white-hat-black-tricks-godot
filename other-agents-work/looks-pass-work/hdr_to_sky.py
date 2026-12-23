# Radiance .hdr (RLE RGBE) -> upper-hemisphere sky PNG for the town sky shader (cloud luminance + colour).
import numpy as np
from PIL import Image
def read_hdr(path):
    f = open(path, "rb"); data = f.read()
    i = data.index(b"\n\n") + 2
    j = data.index(b"\n", i); res = data[i:j].decode().split(); H, W = int(res[1]), int(res[3]); p = j + 1
    out = np.zeros((H, W, 4), np.uint8)
    for y in range(H):
        assert data[p] == 2 and data[p+1] == 2; p += 4
        for c in range(4):
            x = 0
            while x < W:
                n = data[p]; p += 1
                if n > 128:
                    n -= 128; out[y, x:x+n, c] = data[p]; p += 1
                else:
                    out[y, x:x+n, c] = np.frombuffer(data[p:p+n], np.uint8); p += n
                x += n
    e = out[..., 3].astype(np.float32)
    scale = np.where(e > 0, np.ldexp(1.0, (e - 136).astype(np.int32)), 0.0)
    return out[..., :3].astype(np.float32) * scale[..., None]
img = read_hdr("/workspace/looks-pass-work/dl/kloofendal_48d_partly_cloudy_puresky_2k.hdr")
H, W, _ = img.shape
top = img[: H // 2]                                   # upper hemisphere (equirect rows 0..H/2)
# hide the sun: clamp the hot spot so it doesn't fight the game's own sun disc
lum = top @ np.array([0.2126, 0.7152, 0.0722])
cap = np.percentile(lum, 99.0)
top = top * np.minimum(1.0, cap / np.maximum(lum, 1e-6))[..., None]
top = top / cap                                        # 0..1 linear
srgb = np.where(top <= 0.0031308, top * 12.92, 1.055 * np.power(np.clip(top, 0, None), 1 / 2.4) - 0.055)
Image.fromarray((np.clip(srgb, 0, 1) * 255).astype(np.uint8)).resize((2048, 512), Image.LANCZOS).save("/workspace/looks-pass-work/sky_kloofendal_48d_upper_2048x512.png")
print(W, H, cap)
