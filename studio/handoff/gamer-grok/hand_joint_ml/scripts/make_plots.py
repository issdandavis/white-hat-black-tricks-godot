"""Landmark sheets (skeletons only, no source footage) and learned joint-coupling curves."""
import json, numpy as np, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = "/workspace/hand-joint-ml"
D = json.load(open(f"{ROOT}/tracking/hands_clean.json"))
R = D["records"]; names = D["names"]; idx = {n: i for i, n in enumerate(names)}
M = json.load(open(f"{ROOT}/hand_pose_model.json"))
FG = ["index", "middle", "ring", "pinky"]
CONN = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
COL = {"thumb":"#d62728","index":"#ff7f0e","middle":"#2ca02c","ring":"#1f77b4","pinky":"#9467bd"}
def finger_of(a, b):
    j = max(a, b)
    return "thumb" if j <= 4 else "index" if j <= 8 else "middle" if j <= 12 else "ring" if j <= 16 else "pinky"

def draw(ax, rec, title):
    L = np.array(rec["lm"], float)
    xy = L[:, :2].copy(); xy[:, 1] *= -1
    for a, b in CONN:
        c = COL[finger_of(a, b)] if not (a == 0 and b in (5, 17)) else "#555555"
        if a == 5 and b == 9 or a == 9 and b == 13 or a == 13 and b == 17: c = "#555555"
        ax.plot(xy[[a, b], 0], xy[[a, b], 1], color=c, lw=2.2)
    ax.scatter(xy[:, 0], xy[:, 1], s=10, c="k", zorder=3)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    f = rec["feat"]
    def g(n):
        v = f[idx[n]] if isinstance(f, list) else f.get(n)
        return float("nan") if v is None else v
    lines = [title]
    for fg in FG:
        lines.append(f"{fg[:3]} {g(fg+'_mcp_flex'):3.0f}/{g(fg+'_pip_flex'):3.0f}/{g(fg+'_dip_flex'):3.0f}")
    ax.set_title("\n".join(lines), fontsize=7.5, family="monospace")

bycat = collections.defaultdict(list)
for r in R: bycat[r["category"]].append(r)
rng = np.random.default_rng(7)
order = ["typing", "phone", "wave", "gesture", "counting", "sign_language", "mudra", "handwashing", "snap", "hand_motion"]
fig, axes = plt.subplots(4, 6, figsize=(18, 13))
picks = []
for c in order:
    v = bycat.get(c, [])
    if not v: continue
    # prefer hands where the fingers are well spread in the image (larger hand size)
    sizes = [np.ptp(np.array(r["lm"])[:, 0]) + np.ptp(np.array(r["lm"])[:, 1]) for r in v]
    cand = np.argsort(sizes)[len(v)//2:]
    for k in rng.choice(cand, size=min(3 if c in ("typing", "sign_language") else 2, len(cand)), replace=False):
        picks.append((c, v[k]))
# add most-closed hands (fist-like)
closed = sorted(R, key=lambda r: -np.mean([r["feat"][idx[f+"_pip_flex"]] for f in FG]))
seen = set()
for r in closed:
    if r["video"] in seen: continue
    seen.add(r["video"]); picks.append(("closed/" + r["category"], r))
    if len(seen) == 3: break
for ax in axes.flat: ax.axis("off")
for ax, (c, r) in zip(axes.flat, picks):
    ax.axis("on"); draw(ax, r, c)
fig.suptitle("Tracked hands: MediaPipe 21-landmark skeletons (landmark coordinates only, no source footage)\nlabels = MCP/PIP/DIP flexion in degrees", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(f"{ROOT}/plots/tracked_landmarks_sheet.png", dpi=110)
plt.close(fig)
print("landmark picks", len(picks))

# ---- coupling curves ----
X = np.array([[np.nan if v is None else v for v in r["feat"]] for r in R], float)
U = json.load(open(f"{ROOT}/ual/ual_features_fixed.json"))
XU = np.array([[u[n] for n in names] for u in U])
key = np.round(XU / 2).astype(int); _, uu = np.unique(key, axis=0, return_index=True); XU = XU[uu]
fig, axes = plt.subplots(2, 4, figsize=(20, 9.5))
for k, fg in enumerate(FG):
    pip = X[:, idx[fg+"_pip_flex"]]; dip = X[:, idx[fg+"_dip_flex"]]
    ax = axes[0, k]
    ax.scatter(pip, dip, s=3, alpha=0.15, c="#1f77b4", label="tracked video hands")
    bins = np.arange(-20, 111, 10)
    cx, cy = [], []
    for b0, b1 in zip(bins[:-1], bins[1:]):
        m = (pip >= b0) & (pip < b1)
        if m.sum() >= 8: cx.append((b0+b1)/2); cy.append(np.nanmedian(dip[m]))
    ax.plot(cx, cy, "o-", c="#0b3d91", lw=2, label="video median per PIP bin")
    up = XU[:, idx[fg+"_pip_flex"]]; ud = XU[:, idx[fg+"_dip_flex"]]
    ax.scatter(up, ud, s=4, alpha=0.2, c="#2ca02c", label="CC0 Quaternius UAL poses")
    xs = np.linspace(-5, 95, 100)
    ax.plot(xs, np.polyval(M["dip_coupling_ual"][fg]["quad"], xs), "-", c="#006400", lw=2.2, label="UAL quadratic fit (DIP correction)")
    ax.set_title(f"{fg}: DIP vs PIP flexion"); ax.set_xlabel("PIP flexion (deg)"); ax.set_ylabel("DIP flexion (deg)")
    ax.set_ylim(-40, 110); ax.grid(alpha=0.3)
    if k == 0: ax.legend(fontsize=8, loc="upper left")
    ax = axes[1, k]
    mcp = X[:, idx[fg+"_mcp_flex"]]
    ax.scatter(mcp, pip, s=3, alpha=0.15, c="#ff7f0e")
    cx, cy = [], []
    for b0, b1 in zip(np.arange(-30, 111, 10)[:-1], np.arange(-30, 111, 10)[1:]):
        m = (mcp >= b0) & (mcp < b1)
        if m.sum() >= 8: cx.append((b0+b1)/2); cy.append(np.nanmedian(pip[m]))
    ax.plot(cx, cy, "o-", c="#a04000", lw=2, label="video median per MCP bin")
    cm = M["curl_models"][fg]
    # model curve: vary this finger's curl 0..1 with other controls at the relaxed exemplar
    ax.set_title(f"{fg}: PIP vs MCP flexion (corr {np.corrcoef(mcp[~np.isnan(mcp)], pip[~np.isnan(pip)])[0,1]:.2f})")
    ax.set_xlabel("MCP flexion (deg)"); ax.set_ylabel("PIP flexion (deg)"); ax.grid(alpha=0.3)
    if k == 0: ax.legend(fontsize=8)
fig.suptitle("Learned joint coupling: video-tracked hands (blue/orange) vs CC0 animation poses (green). "
             "Video DIP flattens at high PIP because MediaPipe under-reads fingertip bend.", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(f"{ROOT}/plots/joint_coupling_curves.png", dpi=110)
plt.close(fig)
print("coupling done")
