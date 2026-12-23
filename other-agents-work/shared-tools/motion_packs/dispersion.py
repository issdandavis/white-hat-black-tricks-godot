"""Dispersion Manifold Class for Matrix-Style Motion Skill Packs (MIT, original).

Feeds loaded motion skill packs into a goal-conditioned inclined manifold warped by MatrixSurfaceIntegral:
- Top skills and seeded beginnings kite up along an inclined ridge toward the goal.
- Local and non-local hidden states form explicit valleys around and away from the ridge.
- Perspective-tilt duality (view_perspective('peak') vs view_perspective('valley')) frames the goal
  as either the highest peak (ascent/reward view) or lowest incline/basin (energy-minimization view)
  like an optical illusion, preserving exact skill ordering and valley structure.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import numpy as np

from .body_dofs import array_to_pose_dict
from .matrix_integral import MatrixSurfaceIntegral
from .pack_loader import ClipRecord, SkillBank, SkillPack

FEATURE_KEYS = [
    "mean_horiz_speed",
    "max_horiz_speed",
    "total_displacement",
    "root_y_mean",
    "root_y_min",
    "upper_energy",
    "lower_energy",
    "upper_lower_ratio",
    "knee_flex_mean",
    "waist_bend_mean",
    "arm_raise_score",
]

# Goal feature weight presets (applied to standardized clip features)
GOAL_PRESETS: dict[str, dict[str, float]] = {
    "walk": {
        "mean_horiz_speed": 1.6,
        "total_displacement": 1.2,
        "root_y_mean": 1.0,
        "lower_energy": 0.6,
        "waist_bend_mean": -0.6,
    },
    "stand": {
        "root_y_mean": 1.8,
        "root_y_min": 1.2,
        "waist_bend_mean": -1.2,
        "mean_horiz_speed": -0.8,
        "lower_energy": -0.6,
    },
    "crawl": {
        "root_y_mean": -1.6,
        "root_y_min": -1.4,
        "knee_flex_mean": 1.0,
        "waist_bend_mean": 1.0,
        "mean_horiz_speed": 0.5,
    },
    "getup": {
        "root_y_min": -1.2,
        "root_y_mean": 0.8,
        "lower_energy": 1.0,
        "knee_flex_mean": 0.8,
    },
    "combat_ufc": {
        "upper_energy": 1.5,
        "lower_energy": 0.9,
        "arm_raise_score": 1.0,
        "root_y_mean": 0.5,
    },
    "tactical_fps": {
        "mean_horiz_speed": 0.9,
        "knee_flex_mean": 0.8,
        "arm_raise_score": 0.9,
        "waist_bend_mean": 0.6,
    },
    "vr_interact": {
        "upper_lower_ratio": 1.4,
        "arm_raise_score": 1.2,
        "upper_energy": 0.8,
        "mean_horiz_speed": -0.5,
    },
    # Added Dec 17, 2026 from Graphy 2's mocap art packs handoff (HANDOFF.md)
    "parkour_agility": {"max_horiz_speed": 1.4, "lower_energy": 1.2, "total_displacement": 0.8, "root_y_min": -0.5},
    "stealth_crouch": {"knee_flex_mean": 1.4, "waist_bend_mean": 1.0, "mean_horiz_speed": 0.4, "root_y_mean": -0.6, "upper_energy": -0.4},
}


@dataclass
class EmbeddedSkill:
    clip: ClipRecord
    goal_score: float       # normalized [0, 1], higher = closer to goal
    x: float                # domain x coordinate (goal-aligned axis)
    y: float                # domain y coordinate (dispersion/style axis)
    row: int
    col: int
    surface_z_peak: float   # height in peak perspective


@dataclass
class HiddenValley:
    row: int
    col: int
    x: float
    y: float
    depth: float
    locality: str           # "local" or "nonlocal"
    nearest_clip_id: str
    distance_to_ridge: float


class Dispersion:
    """Inclined manifold & hidden-state valley organizer over loaded motion skill packs."""

    def __init__(
        self,
        source: SkillBank | SkillPack | list[SkillPack],
        goal: str | dict[str, float] = "walk",
        rows: int = 24,
        cols: int = 24,
        xlim: tuple[float, float] = (0.0, 1.0),
        ylim: tuple[float, float] = (0.0, 1.0),
        incline_slope: float = 1.25,
        ridge_gain: float = 0.55,
        warp_strength: float = 0.35,
    ) -> None:
        if isinstance(source, SkillBank):
            self.clips = source.all_clips
            self.pack_names = source.pack_names
        elif isinstance(source, SkillPack):
            self.clips = list(source.clips)
            self.pack_names = [source.pack_name]
        else:
            self.clips = [c for p in source for c in p.clips]
            self.pack_names = [p.pack_name for p in source]

        if not self.clips:
            raise ValueError("Dispersion requires at least one clip")

        self.rows = int(rows)
        self.cols = int(cols)
        self.xlim = xlim
        self.ylim = ylim
        self.incline_slope = float(incline_slope)
        self.ridge_gain = float(ridge_gain)
        self.warp_strength = float(warp_strength)

        self.integral = MatrixSurfaceIntegral(
            rows=self.rows,
            cols=self.cols,
            xlim=self.xlim,
            ylim=self.ylim,
            default_sigma=0.14,
            stiffness=1.0,
        )
        self.goal_name: str = ""
        self.goal_weights: dict[str, float] = {}
        self.goal_xy: tuple[float, float] = (self.xlim[1] - 0.04, 0.5 * (self.ylim[0] + self.ylim[1]))
        self.embedded: list[EmbeddedSkill] = []
        self.z_peak: np.ndarray = np.zeros((self.rows, self.cols), dtype=np.float64)
        self.valleys: list[HiddenValley] = []

        self.set_goal(goal)

    def _feature_matrix(self) -> np.ndarray:
        raw = np.array([[c.features.get(k, 0.0) for k in FEATURE_KEYS] for c in self.clips], dtype=np.float64)
        mu = np.mean(raw, axis=0)
        sd = np.std(raw, axis=0) + 1e-8
        return (raw - mu) / sd

    def set_goal(self, goal: str | dict[str, float]) -> None:
        """Retilt the inclined manifold toward a named preset or custom feature-weight goal."""
        if isinstance(goal, str):
            if goal not in GOAL_PRESETS:
                raise ValueError(f"Unknown goal '{goal}'. Valid presets: {sorted(GOAL_PRESETS)}")
            self.goal_name = goal
            self.goal_weights = dict(GOAL_PRESETS[goal])
        else:
            self.goal_name = "custom"
            self.goal_weights = {k: float(v) for k, v in goal.items()}

        fmat = self._feature_matrix()
        wvec = np.array([self.goal_weights.get(k, 0.0) for k in FEATURE_KEYS], dtype=np.float64)
        raw_scores = fmat @ wvec

        # Add a gentle pack-tag alignment bonus when goal matches pack name
        for i, c in enumerate(self.clips):
            if self.goal_name == c.pack_name or (self.goal_name in ("walk", "stand", "getup") and c.pack_name == "locomotion"):
                raw_scores[i] += 0.45

        s_min, s_max = float(np.min(raw_scores)), float(np.max(raw_scores))
        norm_scores = (raw_scores - s_min) / (s_max - s_min + 1e-9)

        # Secondary dispersion coordinate (orthogonal kinematic spread via SVD / PCA)
        if fmat.shape[0] >= 2:
            _, _, vt = np.linalg.svd(fmat, full_matrices=False)
            disp_axis = fmat @ vt[0]
            if np.abs(np.corrcoef(disp_axis, norm_scores)[0, 1]) > 0.85 and vt.shape[0] > 1:
                disp_axis = fmat @ vt[1]
        else:
            disp_axis = np.zeros(fmat.shape[0], dtype=np.float64)
        d_min, d_max = float(np.min(disp_axis)), float(np.max(disp_axis))
        norm_disp = (disp_axis - d_min) / (d_max - d_min + 1e-9)

        # Embed skills onto the rectangular domain:
        # High goal_score skills converge toward the ridge centerline y_mid and advance along x toward goal_xy
        x_lo, x_hi = self.xlim
        y_lo, y_hi = self.ylim
        y_mid = 0.5 * (y_lo + y_hi)

        self.integral.clear_weights()
        temp_coords: list[tuple[ClipRecord, float, float, float, int, int]] = []
        for i, clip in enumerate(self.clips):
            sc = float(norm_scores[i])
            x = x_lo + (0.12 + 0.76 * sc) * (x_hi - x_lo)
            # Kiting envelope: top skills tighten toward the inclined ridge, weaker skills disperse wider into valleys
            spread = (1.0 - 0.55 * sc) * (norm_disp[i] - 0.5)
            y = float(np.clip(y_mid + 0.78 * spread * (y_hi - y_lo), y_lo + 0.08 * (y_hi - y_lo), y_hi - 0.08 * (y_hi - y_lo)))
            col = int(np.clip((x - x_lo) / self.integral.dx, 0, self.cols - 1))
            row = int(np.clip((y - y_lo) / self.integral.dy, 0, self.rows - 1))
            temp_coords.append((clip, sc, x, y, row, col))

        # Sort descending by goal_score so the highest-scoring skill is the first weight placed on the rectangle
        temp_coords.sort(key=lambda t: t[1], reverse=True)
        for clip, sc, x, y, row, col in temp_coords:
            weight = self.warp_strength * (0.35 + 0.65 * sc)
            self.integral.add_weight_xy(x, y, weight=weight, sigma=0.11 + 0.04 * (1.0 - sc))

        # Build the inclined manifold Z_peak(x, y):
        # 1) Linear incline tilting cleanly up toward goal_xy = (x_max, y_mid)
        X, Y = self.integral.X, self.integral.Y
        xn = (X - x_lo) / (x_hi - x_lo)
        yn = (Y - y_mid) / (0.5 * (y_hi - y_lo) + 1e-12)
        incline = self.incline_slope * xn

        # 2) Inclined kiting ridge along y_mid rising toward the goal peak
        ridge = self.ridge_gain * np.exp(-(yn ** 2) / 0.22) * (0.35 + 0.65 * xn)

        # 3) MatrixSurfaceIntegral warping + harmonic valley pockets (local near ridge, non-local in flanks)
        phi = self.integral.surface_height()  # negative wells under weights
        # Local valleys flank the ridge; non-local valleys sit deeper in the outer domain
        # Distinct interior valley pockets: local basins flank the ridge (|yn| ~ 0.42); non-local basins sit in outer domain (|yn| ~ 0.74)
        local_pocket = -0.52 * np.exp(-((np.abs(yn) - 0.42) ** 2) / 0.022) * (0.5 + 0.5 * np.sin(3.5 * np.pi * xn)) ** 2
        nonlocal_pocket = -0.78 * np.exp(-((np.abs(yn) - 0.74) ** 2) / 0.020) * (0.5 + 0.5 * np.cos(3.0 * np.pi * xn)) ** 2

        # Peak-mode height: highest peak sits cleanly at goal_xy (xn -> 1, yn -> 0)
        goal_peak = 0.65 * np.exp(-((xn - 0.96) ** 2 + (0.5 * yn) ** 2) / 0.04)
        self.z_peak = incline + ridge + 0.25 * phi + local_pocket + nonlocal_pocket + goal_peak

        self.embedded = [
            EmbeddedSkill(
                clip=clip,
                goal_score=sc,
                x=x,
                y=y,
                row=row,
                col=col,
                surface_z_peak=float(self.z_peak[row, col]),
            )
            for clip, sc, x, y, row, col in temp_coords
        ]
        self._detect_valleys()

    def _detect_valleys(self) -> None:
        """Identify local minima basins (hidden states) on the manifold and classify local vs non-local."""
        z = self.z_peak
        y_mid = 0.5 * (self.ylim[0] + self.ylim[1])
        half_y = 0.5 * (self.ylim[1] - self.ylim[0])
        found: list[HiddenValley] = []

        for r in range(1, self.rows - 1):
            for c in range(1, self.cols - 1):
                patch = z[r - 1 : r + 2, c - 1 : c + 2]
                val = z[r, c]
                if val <= np.min(patch) + 1e-12 and val < np.max(patch) - 1e-6:
                    x = float(self.integral.X[r, c])
                    y = float(self.integral.Y[r, c])
                    dist_ridge = abs(y - y_mid) / (half_y + 1e-12)
                    locality = "local" if dist_ridge < 0.58 else "nonlocal"
                    nearest = min(self.embedded, key=lambda e: (e.x - x) ** 2 + (e.y - y) ** 2)
                    depth = float(np.mean(patch) - val)
                    found.append(
                        HiddenValley(
                            row=r,
                            col=c,
                            x=x,
                            y=y,
                            depth=depth,
                            locality=locality,
                            nearest_clip_id=nearest.clip.clip_id,
                            distance_to_ridge=round(dist_ridge, 4),
                        )
                    )
        found.sort(key=lambda v: v.depth, reverse=True)
        self.valleys = found

    def get_local_valleys(self) -> list[HiddenValley]:
        """Return hidden-state valleys adjacent to the inclined skill ridge."""
        return [v for v in self.valleys if v.locality == "local"]

    def get_nonlocal_valleys(self) -> list[HiddenValley]:
        """Return non-local hidden-state valleys across the wider matrix domain."""
        return [v for v in self.valleys if v.locality == "nonlocal"]

    def view_perspective(self, mode: str = "peak") -> dict[str, Any]:
        """Optical-illusion perspective-tilt duality.

        - mode='peak': goal sits at the HIGHEST peak (ascent / reward view).
        - mode='valley': sign-dual perspective flip where the same goal sits at the LOWEST incline/basin
          (energy-minimization / gravity-roll view), preserving exact skill ordering & valley topology.
        """
        if mode not in ("peak", "valley"):
            raise ValueError("mode must be 'peak' or 'valley'")
        z_min, z_max = float(np.min(self.z_peak)), float(np.max(self.z_peak))
        if mode == "peak":
            z = self.z_peak.copy()
            goal_idx = tuple(int(i) for i in np.unravel_index(int(np.argmax(z)), z.shape))
            goal_is_extreme = "highest_peak"
            view_angles = {"elev": 32.0, "azim": -128.0}
        else:
            # Exact perspective-tilt dual reflection preserving all relative distances and orderings
            z = (z_max + z_min) - self.z_peak
            goal_idx = tuple(int(i) for i in np.unravel_index(int(np.argmin(z)), z.shape))
            goal_is_extreme = "lowest_incline"
            view_angles = {"elev": 32.0, "azim": 52.0}

        return {
            "mode": mode,
            "Z": z,
            "X": self.integral.X,
            "Y": self.integral.Y,
            "goal_cell": goal_idx,
            "goal_value": float(z[goal_idx]),
            "goal_is_extreme": goal_is_extreme,
            "view_angles": view_angles,
            "ranked_clip_ids": [e.clip.clip_id for e in self.embedded],
        }

    def sample_seeds(
        self,
        goal: str | dict[str, float] | None = None,
        k: int = 5,
        mode: str = "ridge",
    ) -> list[dict[str, Any]]:
        """Sample top-k 20-DOF seeded beginnings along the inclined ridge or from hidden-state valleys."""
        if goal is not None and goal != self.goal_name:
            self.set_goal(goal)

        if mode == "ridge":
            chosen = self.embedded[:k]
            return [
                {
                    "clip_id": e.clip.clip_id,
                    "pack_name": e.clip.pack_name,
                    "description": e.clip.description,
                    "goal_score": round(e.goal_score, 4),
                    "manifold_xy": (round(e.x, 4), round(e.y, 4)),
                    "source_mode": "ridge",
                    "q0": e.clip.seed_states["initial"].copy(),
                    "q_peak": e.clip.seed_states["peak_action"].copy(),
                    "pose_dict": array_to_pose_dict(e.clip.seed_states["initial"]),
                }
                for e in chosen
            ]

        if mode in ("local_valley", "nonlocal_valley"):
            vlist = self.get_local_valleys() if mode == "local_valley" else self.get_nonlocal_valleys()
            out: list[dict[str, Any]] = []
            for v in vlist[:k]:
                # Blend two nearest clips around the hidden valley to synthesize a valley hidden-state seed
                by_dist = sorted(self.embedded, key=lambda e: (e.x - v.x) ** 2 + (e.y - v.y) ** 2)
                c0 = by_dist[0].clip
                c1 = by_dist[1].clip if len(by_dist) > 1 else c0
                q_seed = 0.65 * c0.seed_states["mid_cycle"] + 0.35 * c1.seed_states["initial"]
                out.append(
                    {
                        "clip_id": f"{c0.clip_id}+{c1.clip_id}",
                        "pack_name": c0.pack_name,
                        "description": f"Hidden-state {v.locality} valley near {c0.clip_id}",
                        "goal_score": round(by_dist[0].goal_score, 4),
                        "manifold_xy": (round(v.x, 4), round(v.y, 4)),
                        "source_mode": mode,
                        "q0": q_seed,
                        "q_peak": c0.seed_states["peak_action"].copy(),
                        "pose_dict": array_to_pose_dict(q_seed),
                    }
                )
            return out

        if mode == "mixed":
            n_ridge = max(1, (k + 1) // 2)
            n_loc = max(0, (k - n_ridge + 1) // 2)
            n_non = max(0, k - n_ridge - n_loc)
            return (
                self.sample_seeds(k=n_ridge, mode="ridge")
                + self.sample_seeds(k=n_loc, mode="local_valley")
                + self.sample_seeds(k=n_non, mode="nonlocal_valley")
            )[:k]

        raise ValueError(f"Unknown sampling mode '{mode}'")

    def plot_manifold(self, output_path: str | Path) -> Path:
        """Render a 3-panel visualization showing Peak View, Valley View, and Bent-Rectangle Matrix Integral."""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        vp_peak = self.view_perspective("peak")
        vp_val = self.view_perspective("valley")
        tilts = self.integral.cell_tilts()
        flux = self.integral.integrate_flux()

        fig = plt.figure(figsize=(18, 5.8), dpi=140)
        fig.patch.set_facecolor("#0f1218")

        # Panel 1: Peak Perspective View
        ax1 = fig.add_subplot(1, 3, 1, projection="3d")
        ax1.set_facecolor("#0f1218")
        ax1.plot_surface(vp_peak["X"], vp_peak["Y"], vp_peak["Z"], cmap="viridis", alpha=0.84, edgecolor="none")
        top5 = self.embedded[:6]
        ax1.scatter(
            [e.x for e in top5],
            [e.y for e in top5],
            [vp_peak["Z"][e.row, e.col] + 0.06 for e in top5],
            color="#ffdf5d", s=55, edgecolors="#111", label="Top Skill Seeds (Ridge)", depthshade=False,
        )
        loc_v = self.get_local_valleys()[:4]
        non_v = self.get_nonlocal_valleys()[:4]
        if loc_v:
            ax1.scatter(
                [v.x for v in loc_v], [v.y for v in loc_v],
                [vp_peak["Z"][v.row, v.col] + 0.04 for v in loc_v],
                color="#38bdf8", marker="v", s=50, label="Local Valleys", depthshade=False,
            )
        if non_v:
            ax1.scatter(
                [v.x for v in non_v], [v.y for v in non_v],
                [vp_peak["Z"][v.row, v.col] + 0.04 for v in non_v],
                color="#f472b6", marker="D", s=45, label="Non-local Valleys", depthshade=False,
            )
        gr, gc = vp_peak["goal_cell"]
        ax1.scatter([vp_peak["X"][gr, gc]], [vp_peak["Y"][gr, gc]], [vp_peak["Z"][gr, gc] + 0.12],
                    color="#ef4444", marker="*", s=160, label="Goal Peak", depthshade=False)
        ax1.view_init(elev=vp_peak["view_angles"]["elev"], azim=vp_peak["view_angles"]["azim"])
        ax1.set_title(f"Peak Perspective (goal='{self.goal_name}')\nGoal at Highest Peak", color="white", fontsize=11)
        ax1.set_xlabel("Goal Axis x", color="#cbd5e1")
        ax1.set_ylabel("Dispersion y", color="#cbd5e1")
        ax1.set_zlabel("Elevation", color="#cbd5e1")
        ax1.tick_params(colors="#94a3b8", labelsize=8)
        ax1.legend(loc="upper left", fontsize=7.5, facecolor="#1e2430", labelcolor="white")

        # Panel 2: Valley Perspective View (optical-illusion perspective flip)
        ax2 = fig.add_subplot(1, 3, 2, projection="3d")
        ax2.set_facecolor("#0f1218")
        ax2.plot_surface(vp_val["X"], vp_val["Y"], vp_val["Z"], cmap="plasma", alpha=0.84, edgecolor="none")
        ax2.scatter(
            [e.x for e in top5],
            [e.y for e in top5],
            [vp_val["Z"][e.row, e.col] + 0.06 for e in top5],
            color="#ffdf5d", s=55, edgecolors="#111", label="Top Skill Seeds (Descent)", depthshade=False,
        )
        gr2, gc2 = vp_val["goal_cell"]
        ax2.scatter([vp_val["X"][gr2, gc2]], [vp_val["Y"][gr2, gc2]], [vp_val["Z"][gr2, gc2] - 0.08],
                    color="#22c55e", marker="*", s=160, label="Goal Basin (Lowest Incline)", depthshade=False)
        ax2.view_init(elev=vp_val["view_angles"]["elev"], azim=vp_val["view_angles"]["azim"])
        ax2.set_title("Valley Perspective (Optical-Illusion Flip)\nSame Goal at Lowest Incline", color="white", fontsize=11)
        ax2.set_xlabel("Goal Axis x", color="#cbd5e1")
        ax2.set_ylabel("Dispersion y", color="#cbd5e1")
        ax2.set_zlabel("Potential", color="#cbd5e1")
        ax2.tick_params(colors="#94a3b8", labelsize=8)
        ax2.legend(loc="upper left", fontsize=7.5, facecolor="#1e2430", labelcolor="white")

        # Panel 3: Bent-Rectangle MatrixSurfaceIntegral & Tilted Normals
        ax3 = fig.add_subplot(1, 3, 3)
        ax3.set_facecolor("#0f1218")
        phi = self.integral.surface_height()
        im = ax3.contourf(self.integral.X, self.integral.Y, phi, levels=18, cmap="cividis")
        step = max(1, self.rows // 12)
        ax3.quiver(
            self.integral.X[::step, ::step],
            self.integral.Y[::step, ::step],
            tilts["normals"][::step, ::step, 0],
            tilts["normals"][::step, ::step, 1],
            color="#f8fafc", alpha=0.85, scale=10.0, width=0.004,
        )
        pack_colors = {"locomotion": "#22c55e", "combat_ufc": "#ef4444", "tactical_fps": "#f59e0b", "vr_interact": "#38bdf8"}
        seen_packs: set[str] = set()
        for e in self.embedded:
            lbl = e.clip.pack_name if e.clip.pack_name not in seen_packs else None
            seen_packs.add(e.clip.pack_name)
            ax3.scatter([e.x], [e.y], color=pack_colors.get(e.clip.pack_name, "#ffffff"), s=48, edgecolors="#0f1218", label=lbl, zorder=5)
        cbar = fig.colorbar(im, ax=ax3, fraction=0.046, pad=0.04)
        cbar.ax.tick_params(colors="#cbd5e1", labelsize=8)
        cbar.set_label("Warp Potential phi(x,y)", color="#cbd5e1", fontsize=8.5)
        ax3.set_title(
            f"MatrixSurfaceIntegral (Bent Rectangle)\n"
            f"Flat={flux['flat_area']:.3f} -> Warped={flux['surface_area']:.4f} (+{flux['excess_area']:.4f})",
            color="white", fontsize=10.5,
        )
        ax3.set_xlabel("Goal Axis x", color="#cbd5e1")
        ax3.set_ylabel("Dispersion y", color="#cbd5e1")
        ax3.tick_params(colors="#94a3b8", labelsize=8)
        ax3.legend(loc="lower left", fontsize=7.5, facecolor="#1e2430", labelcolor="white")

        fig.suptitle(
            f"Matrix Skill Packs + Dispersion Manifold ({len(self.clips)} real CMU mocap clips across {len(self.pack_names)} packs)",
            color="white", fontsize=13, fontweight="bold", y=0.99,
        )
        plt.tight_layout(rect=[0, 0, 1, 0.94])
        fig.savefig(out, facecolor=fig.get_facecolor())
        plt.close(fig)
        return out
