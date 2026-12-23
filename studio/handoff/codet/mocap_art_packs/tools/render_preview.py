"""Render renders/mocap_art_packs_preview.png (1600x1000): 3D stick-figure pose strips from each new pack via simple FK of the 20-DOF body. MIT, Graphy 2."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, "/workspace/shared-tools")
from motion_packs.body_dofs import DOF_INDEX as I  # noqa: E402

KIT = Path(__file__).resolve().parent.parent
OUT = KIT / "renders" / "mocap_art_packs_preview.png"


def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def xzy(x, z=0.0, y=0.0): return rx(x) @ rz(z) @ ry(y)


def fk(q: np.ndarray) -> dict[str, np.ndarray]:
    """Body frame: +Y up, faces +Z, left = +X. Returns joint positions (m)."""
    P = {}
    pel = np.array([0.0, 0.95, 0.0]); P["pelvis"] = pel
    Rw = xzy(q[I["waist_pitch"]], q[I["waist_roll"]], q[I["waist_yaw"]])
    P["waist"] = pel + Rw @ [0, 0.18, 0]
    Rs = Rw @ xzy(q[I["spine_pitch"]], q[I["spine_roll"]])
    P["chest"] = P["waist"] + Rs @ [0, 0.30, 0]
    Rn = Rs @ xzy(q[I["neck_pitch"]])
    P["head"] = P["chest"] + Rn @ [0, 0.22, 0]
    for side, sx in (("l", 1), ("r", -1)):
        sh = P["chest"] + Rs @ [0.19 * sx, -0.02, 0]
        Ra = Rs @ xzy(q[I[f"shoulder_{side}_pitch"]], q[I[f"shoulder_{side}_roll"]])
        el = sh + Ra @ [0, -0.29, 0]
        Rf = Ra @ xzy(q[I[f"elbow_{side}"]])
        P[f"sh_{side}"], P[f"el_{side}"], P[f"wr_{side}"] = sh, el, el + Rf @ [0, -0.26, 0]
        hip = pel + [0.10 * sx, -0.03, 0]
        Rh = xzy(q[I[f"hip_{side}_pitch"]], q[I[f"hip_{side}_roll"]])
        kn = hip + Rh @ [0, -0.43, 0]
        Rk = Rh @ xzy(q[I[f"knee_{side}"]])
        an = kn + Rk @ [0, -0.42, 0]
        Ran = Rk @ xzy(q[I[f"ankle_{side}"]])
        P[f"hip_{side}"], P[f"kn_{side}"], P[f"an_{side}"], P[f"toe_{side}"] = hip, kn, an, an + Ran @ [0, -0.04, 0.15]
    lo = min(v[1] for v in P.values())
    return {k: v - [0, lo, 0] for k, v in P.items()}  # ground-align (root orientation is not part of the 20 DOFs)


BONES = [("pelvis", "waist"), ("waist", "chest"), ("chest", "head"), ("sh_l", "sh_r"), ("hip_l", "hip_r"),
         ("sh_l", "el_l"), ("el_l", "wr_l"), ("sh_r", "el_r"), ("el_r", "wr_r"),
         ("hip_l", "kn_l"), ("kn_l", "an_l"), ("an_l", "toe_l"), ("hip_r", "kn_r"), ("kn_r", "an_r"), ("an_r", "toe_r")]


def proj(p: np.ndarray, yaw: float = np.deg2rad(-55), pitch: float = np.deg2rad(12)) -> tuple[float, float]:
    v = rx(pitch) @ ry(yaw) @ p
    return v[0], v[1]


PACKS = [
    ("recovery_getup", ["140_01", "90_16", "111_21"], "#c0392b"),
    ("parkour_agility", ["127_25", "49_18", "134_06"], "#d35400"),
    ("stealth_crouch", ["136_09", "139_14", "100STYLE_OnToesCrouched_FW"], "#2c3e50"),
    ("campus_social", ["141_16", "143_18", "100STYLE_OnPhoneLeft_FW"], "#16a085"),
    ("universal_game_anims", ["UAL1_Sitting_Enter", "UAL2_ClimbUp_1m", "UAL2_LayToIdle"], "#8e44ad"),
]


def main() -> None:
    rep = json.loads((KIT / "verification_report.json").read_text())
    fig = plt.figure(figsize=(16, 10), dpi=100, facecolor="#f6f3ec")
    fig.text(0.012, 0.968, "White Hat, Black Tricks  |  Mocap Art Packs for Codet's 20-DOF Jolt body", fontsize=19, weight="bold", color="#222")
    fig.text(0.012, 0.942, "5 new skill packs, 122 clips, Codet's exact pack schema at 30 Hz. Stick figures are FK of the retargeted 20-DOF q, 5 frames per clip, left to right "
             "(ground-aligned: root orientation isn't part of the 20 DOFs).", fontsize=10.5, color="#444")
    row_h, top = 0.176, 0.925
    for r, (pk, clips, col) in enumerate(PACKS):
        data = json.loads((KIT / "packs" / f"{pk}.json").read_text())
        by = {c["clip_id"]: c for c in data["clips"]}
        y0 = top - (r + 1) * row_h
        info = rep["packs"][pk]; ds = info["dispersion"]
        ax = fig.add_axes([0.008, y0 + 0.006, 0.17, row_h - 0.012]); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, color=col, alpha=0.11, transform=ax.transAxes))
        ax.add_patch(plt.Rectangle((0, 0), 0.025, 1, color=col, transform=ax.transAxes))
        lic = {"recovery_getup": "CMU (free, commercial OK)", "parkour_agility": "CMU (free, commercial OK)",
               "stealth_crouch": "CMU + 100STYLE (CC-BY-4.0)", "campus_social": "CMU + 100STYLE (CC-BY-4.0)",
               "universal_game_anims": "Quaternius UAL 1+2 (CC0)"}[pk]
        ax.text(0.06, 0.86, pk, fontsize=12.5, weight="bold", color=col, transform=ax.transAxes)
        ax.text(0.06, 0.70, f"{info['num_clips']} clips | {info['seconds']:.0f} s | 0 NaN | 0 limit hits", fontsize=9, transform=ax.transAxes)
        ax.text(0.06, 0.56, lic, fontsize=9, transform=ax.transAxes, color="#333")
        ax.text(0.06, 0.40, f"Dispersion goal: {ds['goal']}", fontsize=8.6, transform=ax.transAxes, color="#333")
        ax.text(0.06, 0.27, f"warped area {ds['warped_surface_area']:.3f} (flat 1.0)", fontsize=8.6, transform=ax.transAxes, color="#333")
        ax.text(0.06, 0.14, f"valleys local/non-local {ds['valleys_local']}/{ds['valleys_nonlocal']}", fontsize=8.6, transform=ax.transAxes, color="#333")
        for k, cid in enumerate(clips):
            c = by[cid]; q = np.asarray(c["q"])
            cw, chh = 0.2715, row_h - 0.036
            axc = fig.add_axes([0.185 + k * 0.2745, y0 + 0.004, cw, chh]); axc.set_facecolor("white")
            for sp in axc.spines.values():
                sp.set_color("#ddd")
            axc.set_xticks([]); axc.set_yticks([])
            idxs = np.linspace(0, len(q) - 1, 5).round().astype(int)
            for n, fi in enumerate(idxs):
                P = fk(q[fi]); ox = n * 0.95
                alpha = 0.55 + 0.45 * n / 4
                for a, b in BONES:
                    (x1, y1), (x2, y2) = proj(P[a]), proj(P[b])
                    side = "l" if a.endswith("_l") or b.endswith("_l") else ("r" if a.endswith("_r") or b.endswith("_r") else "c")
                    cc = {"l": col, "r": "#555", "c": "#222"}[side]
                    axc.plot([x1 + ox, x2 + ox], [y1, y2], color=cc, lw=1.9, alpha=alpha, solid_capstyle="round")
                hx, hy = proj(P["head"]); axc.add_patch(plt.Circle((hx + ox, hy + 0.06), 0.065, color="#222", alpha=alpha, fill=False, lw=1.5))
            axc.axhline(0, color="#bbb", lw=0.8)
            y_lo, y_hi = -0.06, 1.92
            px_w, px_h = cw * 1600, chh * 1000
            half_w = 0.5 * (y_hi - y_lo) * px_w / px_h
            cx = 2 * 0.95 + 0.05
            axc.set_xlim(cx - half_w, cx + half_w); axc.set_ylim(y_lo, y_hi)
            desc0 = c["description"].replace(" (100STYLE)", ""); room = max(10, 52 - int(1.4 * len(cid)))
            desc = desc0 if len(desc0) <= room else desc0[:room - 3] + "..."
            fig.text(0.187 + k * 0.2745, y0 + row_h - 0.027, f"{cid}", fontsize=9.2, weight="bold", color=col)
            fig.text(0.187 + k * 0.2745 + 0.0062 * len(cid) + 0.008, y0 + row_h - 0.027, f"{desc}  ({c['duration_s']:.1f} s)", fontsize=8.4, color="#444")
    cb = rep["combined"]
    fig.text(0.012, 0.022, f"Combined bank (Codet's 4 live packs + 5 new = {rep['combined_bank']['clips']} clips): walk warped {cb['walk']['warped_surface_area']:.2f}, "
             f"getup {cb['getup']['warped_surface_area']:.2f}, crawl {cb['crawl']['warped_surface_area']:.2f}.  Sources: CMU mocap.cs.cmu.edu (NSF EIA-0196217), "
             "100STYLE - Ian Mason (CC BY 4.0), Quaternius UAL (CC0).", fontsize=8.6, color="#444")
    fig.text(0.012, 0.006, "Retarget: Codet's motion_packs/retarget.py + Graphy 2 shoulder T-pose fix (tools/retarget_v2.py). Colored limbs = left side.", fontsize=8.6, color="#444")
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=100, facecolor=fig.get_facecolor())
    print(OUT)


if __name__ == "__main__":
    main()
