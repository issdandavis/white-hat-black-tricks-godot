"""Micro-loop overlay frames. Each loop = a base master + 1-3 variant renders (same scene and camera, one small pose change, same paint/Krita finish).
We diff each variant against the base, keep only the changed region (blurred, thresholded, feathered) as an RGBA PNG cropped to its box,
and write loops.json with the box position, frame order and timings for Godot. Frame 'rest' is just the base (no overlay).
usage: python3 md_loops.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
from md_strip8 import art
from scipy import ndimage as ndi

A = "/workspace/college-hacker-game/art-work/cutscenes"
# loop id, folder, panel it belongs to, base tag, [(frame name, variant tag)], timing note dict
LOOPS = [
 ("md25_breath", "moving_day_test", "Moving Day 25 landing hold (md_r3_25_landing_hold)", "p8b", [("up", "p8_breath", 10)],
  dict(kind="breath", seq=[("rest", 2.4), ("up", 1.2), ("rest", 1.0)], fade=0.7, loop="crossfade 0.7 s in / 0.7 s out; pause 0.8 s between cycles; keep running under the choice card, never during a spoken line",
       blink="NOT exported: at this 28mm framing the eyes are ~3 px, the rendered blink differs from the base by <35/255 on a handful of pixels, so it cannot be seen. Breath carries the hold.")),
 ("lb17_breath", "last_bus_stop", "Last Bus 17 'eleven minutes' (lb_r3_17_eleven_minutes)", "lb4", [("up", "lb4_breath", 14)],
  dict(kind="breath", seq=[("rest", 3.0), ("up", 1.6), ("rest", 1.2)], fade=1.0, loop="slower than Moving Day: crossfade 1.0 s, pause 1.2 s between cycles",
       blink="NOT exported: through the bus glass the eyes are sub-pixel; the rendered blink is below the grain. Breath only.")),
 ("lb19_eyes", "last_bus_stop", "Last Bus 19 'keep doing that' (lb_r3_19_keep_doing_that)", "lb4b", [("open", "lb4b_open", 12)],
  dict(kind="eyes_lift_once", seq=[("rest", 1.6), ("open", 1.1), ("rest", 0.0)], fade=0.25, loop="the base has her lids low and dreamy; play ONCE after 'You weren't talking.': lids lift (open) for ~1.1 s then settle back. Half-blink render was within render grain of the base, so 2 states only. No cycle, never auto-advance")),
 ("md02_strap", "moving_day_test", "Moving Day 2 doorway (md_r3_02_bus_doorway)", "p1b", [("shift", "p1b_strap", 45)],
  dict(kind="strap", seq=[("rest", 2.0), ("shift", 0.35), ("rest", 0.0)], fade=0.12, loop="once on the silent hold: backpack/shoulder hitch; a second hitch only if the player lingers")),
]

def overlay(base, var, thr=7, blur=4, pad=14):
    b = np.asarray(base.convert("RGB"), np.float32); v = np.asarray(var.convert("RGB"), np.float32)
    d = np.abs(b - v).max(axis=2)
    d = ndi.gaussian_filter(d, blur)
    m = d > thr
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=10))
    if n == 0: return None
    # keep the biggest few regions (the real change), drop speckle
    sizes = ndi.sum(m, lab, range(1, n + 1)); keep = [i + 1 for i, s in enumerate(sizes) if s > max(60, 0.12 * max(sizes))]
    mm = np.isin(lab, keep) & ndi.binary_dilation(m, iterations=10)
    ys, xs = np.where(mm); y0, y1, x0, x1 = max(0, ys.min() - pad), min(b.shape[0], ys.max() + pad), max(0, xs.min() - pad), min(b.shape[1], xs.max() + pad)
    a = ndi.gaussian_filter(ndi.binary_dilation(mm, iterations=6).astype(np.float32), 5)
    a = np.clip(a * 1.6, 0, 1)
    rgba = np.dstack([v, a * 255]).astype(np.uint8)[y0:y1, x0:x1]
    return Image.fromarray(rgba, "RGBA"), (x0, y0, x1 - x0, y1 - y0)

def main():
    out = {}
    for lid, folder, panel, base_tag, frames, tm in LOOPS:
        base = art(base_tag).resize((2208, 1242), Image.LANCZOS)
        d = f"{A}/{folder}/loops"; os.makedirs(d, exist_ok=True)
        fr = []
        for fname, vtag, thr in frames:
            var = art(vtag).resize((2208, 1242), Image.LANCZOS)
            r = overlay(base, var, thr=thr)
            if r is None: print("NO CHANGE", lid, fname); continue
            im, box = r; box = [int(v) for v in box]; path = f"{d}/{lid}_{fname}.png"; im.save(path)
            fr.append(dict(name=fname, file=f"loops/{lid}_{fname}.png", x=box[0], y=box[1], w=box[2], h=box[3]))
            print("WROTE", path, box, flush=True)
        # also a tiny preview strip of the sequence on the base crop
        if fr:
            x0 = min(f["x"] for f in fr); y0 = min(f["y"] for f in fr); x1 = max(f["x"] + f["w"] for f in fr); y1 = max(f["y"] + f["h"] for f in fr)
            tiles = [base.crop((x0, y0, x1, y1))]
            for f in fr:
                t = base.crop((x0, y0, x1, y1)).convert("RGBA"); o = Image.open(f"{A}/{folder}/{f['file']}"); t.alpha_composite(o, (f["x"] - x0, f["y"] - y0)); tiles.append(t.convert("RGB"))
            pv = Image.new("RGB", (sum(t.width for t in tiles) + 8 * (len(tiles) - 1), tiles[0].height), (30, 28, 52))
            xx = 0
            for t in tiles: pv.paste(t, (xx, 0)); xx += t.width + 8
            pv.save(f"{d}/{lid}_preview.png")
        out.setdefault(folder, {})[lid] = dict(panel=panel, base=base_tag, frames=fr, **tm)
    for folder, loops in out.items():
        json.dump(dict(note="overlay frames are RGBA PNGs the size of the changed box; place each at (x, y) in the 2208x1242 master space, scaled with the panel", loops=loops), open(f"{A}/{folder}/loops/loops.json", "w"), indent=1)
    print("LOOPS DONE")

if __name__ == "__main__":
    main()
