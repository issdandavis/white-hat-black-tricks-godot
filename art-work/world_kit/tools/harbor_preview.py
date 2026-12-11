"""Top-down eye-check of the harbor layout (terrain hillshade + roads + placements). python3 harbor_preview.py [out.png] [x0 x1 z0 z1]"""
import json, os, sys, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
KIT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
M = json.load(open(os.path.join(KIT, "terrain", "heightmap_meta.json"))); W, H, SP = M["width"], M["height"], M["spacing_m"]
Y = M["min_elevation_m"] + np.fromfile(os.path.join(KIT, "terrain", "valley_heightmap.r16"), "<u2").reshape(H, W) / 65535.0 * (M["max_elevation_m"] - M["min_elevation_m"])
L = json.load(open(os.path.join(KIT, "districts", "harbor_layout.json"))); TL = json.load(open(os.path.join(KIT, "districts", "town_layout.json")))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KIT, "previews", "harbor_layout_topdown.png")
win = [float(v) for v in sys.argv[2:6]] if len(sys.argv) >= 6 else [-800, 700, -800, 260]
ext = [M["min_x"], M["min_x"] + (W - 1) * SP, M["min_z"] + (H - 1) * SP, M["min_z"]]
gz, gx = np.gradient(Y, SP); shade = np.clip(0.6 + (gx * -0.7 + gz * -0.7) * 1.5, 0, 1)
col = plt.cm.gist_earth(0.35 + 0.6 * np.clip(Y / 200, 0, 1))[..., :3] * shade[..., None]
col[Y < L["sea_y"]] = [0.18, 0.33, 0.38]
fig, ax = plt.subplots(figsize=(16, 11.5)); ax.imshow(col, extent=ext)
sty = dict(arterial=("#f4f1e8", 3.2), shore_road=("#e8e0c8", 2.6), grid=("#ffffff", 2.0), alley=("#bbbbbb", 1.0), trail=("#c87f4a", 1.4),
           contour=("#ffd27a", 2.0), connector=("#ffb347", 2.0), spit=("#d8c9a0", 2.6))
for r in L["roads"]:
    P = np.array(r["xz"]); c, w = sty.get(r["type"], ("m", 1)); ax.plot(P[:, 0], P[:, 1], color=c, lw=w)
for s in L["stairs"]: ax.plot([s["top"][0], s["bottom"][0]], [s["top"][1], s["bottom"][1]], "m:", lw=2)
for b in L["bridges"]: ax.plot(*b["xz"], "s", color="#8b5a2b", ms=5)
for d in L["dead_ends"]: ax.plot(*d["xz"], "rx", ms=8)
for d in L["sidewalk_ends"]: ax.plot(*d["xz"], "y^", ms=6)
for lot in L["lots"]: ax.plot(*lot["xz"], "s", color="#c0392b" if lot.get("job") else "#555", ms=7 if lot.get("job") else 4)
for lm in L["lamps"]: ax.plot(lm["xz"][0], lm["xz"][1], ".", color={"sodium": "#ff9e45", "led_cool": "#cfe0ff", "led_warm": "#ffd0a0", "porch": "#ffc48a"}.get(lm["kind"], "w"), ms=3)
wf = L["waterfront"]
for k in ("pier", "plaza", "ferry", "marina"):
    v = wf[k]; p = v.get("root", v.get("xz", v.get("center")))
    if p: ax.plot(*p, "o", color="#00e5ff", ms=9); ax.annotate(k, p, color="w", fontsize=11, xytext=(6, 6), textcoords="offset points")
for lot in L["lots"]:
    if lot.get("job"): ax.annotate(lot["job"], lot["xz"], color="#ffcccc", fontsize=10, xytext=(6, -12), textcoords="offset points")
for b in TL["buildings"]: ax.plot(*b["xz"], "s", color="#333", ms=3)
ax.add_patch(plt.Rectangle((0, 0), 120, 80, fill=False, ec="red", lw=1.5, ls="--")); ax.annotate("Codet test box", (2, 76), color="r", fontsize=8)
ax.set_xlim(win[0], win[1]); ax.set_ylim(win[3], win[2]); ax.set_title("Harbor End: organic road layout from our heightmap (rules R1-R8)"); ax.set_aspect("equal")
fig.tight_layout(); fig.savefig(out, dpi=90); print(out)
