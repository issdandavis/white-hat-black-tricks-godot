#!/usr/bin/env python3
"""Learned hand-pose model for Jules/Mara finger poses (pure numpy, no sklearn needed).

Loads hand_pose_model.json (trained on MediaPipe-tracked hands from CC/PD reference videos)
and turns a small set of controls into a full set of anatomical joint angles:

  controls = {index_curl, middle_curl, ring_curl, pinky_curl,      # 0 = straight, 1 = fully curled
              index_spread, middle_spread, ring_spread, pinky_spread,  # deg, + toward the index side
              thumb_mcp_flex, thumb_ip_flex, thumb_cmc_palmar, thumb_cmc_across}  # deg

DIP correction: MediaPipe's fingertip landmarks under-report DIP flexion when the finger is
strongly bent, so the tracked fist is a hook. 'coupled' DIP replaces the decoded DIP with a
quadratic coupling DIP = f(PIP) fitted on the CC0 Quaternius Universal Animation Library
(hand-keyed finger animation), but only where the coupling gives a larger bend than the
video model (never straightens a finger).
"""
import json, os
import numpy as np

FG = ["index", "middle", "ring", "pinky"]

class HandPoseModel:
    def __init__(self, path=None):
        path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_pose_model.json")
        M = json.load(open(path))
        self.M = M
        self.out = M["OUT"]
        self.controls = M["controls"]
        self.powers = np.array(M["poly_powers"], dtype=int)
        self.coef = np.array(M["coef"], dtype=float)          # (n_out, n_terms)
        self.intercept = np.array(M["intercept"], dtype=float)
        self.limits = M["limits"]
        self.dip_coupling = M.get("dip_coupling_ual")

    def _poly(self, u):
        return np.prod(np.power(u[None, :], self.powers), axis=1)

    def decode(self, controls, dip="coupled"):
        u = np.array([float(controls[c]) for c in self.controls])
        y = self.coef @ self._poly(u) + self.intercept
        pose = {n: float(v) for n, v in zip(self.out, y)}
        # spread and thumb are pass-through controls
        for c in self.controls[4:]:
            if c in pose:
                pose[c] = float(controls[c])
        for n, (lo, hi) in self.limits.items():
            if n in pose:
                pose[n] = float(min(max(pose[n], lo), hi))
        if dip == "coupled" and self.dip_coupling:
            for f in FG:
                c = self.dip_coupling[f]["quad"]
                pip = pose[f"{f}_pip_flex"]
                coupled = float(np.polyval(c, pip))
                pose[f"{f}_dip_flex_video"] = pose[f"{f}_dip_flex"]
                pose[f"{f}_dip_flex"] = float(min(max(max(pose[f"{f}_dip_flex"], coupled), -10.0), 85.0))
        return pose

    def named(self, name, dip="coupled"):
        ex = self.M["decoded"][name]
        return self.decode(ex["controls"], dip=dip)

    def named_controls(self, name):
        return dict(self.M["decoded"][name]["controls"])

if __name__ == "__main__":
    import sys
    m = HandPoseModel()
    for n in ["relaxed", "typing", "phone", "open_palm", "fist", "wave"]:
        p = m.named(n)
        print(n, {k: round(v, 1) for k, v in p.items() if "dip" in k})
