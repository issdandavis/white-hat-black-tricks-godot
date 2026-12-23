"""Read the world kit's r16 heightmap exactly as heightmap_meta.json documents it."""
from __future__ import annotations

import json
import math
import os
from typing import Tuple

import numpy as np


class Heightfield:
    def __init__(self, heights: np.ndarray, meta: dict):
        self.h = heights.astype(np.float64)
        self.meta = meta
        self.min_x = float(meta["min_x"])
        self.min_z = float(meta["min_z"])
        self.dx = float(meta["spacing_m"])
        self.rows, self.cols = self.h.shape

    @classmethod
    def load(cls, r16_path: str, meta_path: str = None) -> "Heightfield":
        meta_path = meta_path or os.path.join(os.path.dirname(r16_path), "heightmap_meta.json")
        with open(meta_path) as f:
            meta = json.load(f)
        w, hgt = int(meta["width"]), int(meta["height"])
        raw = np.fromfile(r16_path, dtype="<u2")
        if raw.size != w * hgt:
            raise ValueError("r16 size %d != %dx%d from meta" % (raw.size, w, hgt))
        lo, hi = float(meta["min_elevation_m"]), float(meta["max_elevation_m"])
        y = lo + raw.reshape(hgt, w).astype(np.float64) / 65535.0 * (hi - lo)
        return cls(y, meta)

    @classmethod
    def synthetic(cls, heights, spacing=2.0, min_x=0.0, min_z=0.0) -> "Heightfield":
        a = np.asarray(heights, dtype=np.float64)
        meta = {"width": a.shape[1], "height": a.shape[0], "min_x": min_x, "min_z": min_z, "spacing_m": spacing,
                "max_x": min_x + (a.shape[1] - 1) * spacing, "max_z": min_z + (a.shape[0] - 1) * spacing,
                "min_elevation_m": float(a.min()), "max_elevation_m": float(a.max())}
        return cls(a, meta)

    def inside(self, x: float, z: float) -> bool:
        c = (x - self.min_x) / self.dx
        r = (z - self.min_z) / self.dx
        return 0 <= c <= self.cols - 1 and 0 <= r <= self.rows - 1

    def height_at(self, x: float, z: float) -> float:
        c = min(max((x - self.min_x) / self.dx, 0.0), self.cols - 1.000001)
        r = min(max((z - self.min_z) / self.dx, 0.0), self.rows - 1.000001)
        c0, r0 = int(c), int(r)
        fc, fr = c - c0, r - r0
        h = self.h
        top = h[r0, c0] * (1 - fc) + h[r0, c0 + 1] * fc
        bot = h[r0 + 1, c0] * (1 - fc) + h[r0 + 1, c0 + 1] * fc
        return float(top * (1 - fr) + bot * fr)

    def normal_at(self, x: float, z: float) -> Tuple[float, float, float]:
        e = self.dx
        dhdx = (self.height_at(x + e, z) - self.height_at(x - e, z)) / (2 * e)
        dhdz = (self.height_at(x, z + e) - self.height_at(x, z - e)) / (2 * e)
        n = (-dhdx, 1.0, -dhdz)
        l = math.sqrt(n[0] ** 2 + 1 + n[2] ** 2)
        return (n[0] / l, n[1] / l, n[2] / l)

    def grade_grid(self) -> Tuple[np.ndarray, np.ndarray]:
        """Per-cell slope grade (rise/run) and downhill direction (radians, atan2(x, z) like player.gd heading)."""
        gz, gx = np.gradient(self.h, self.dx)
        grade = np.hypot(gx, gz)
        aspect = np.arctan2(-gx, -gz)
        return grade, aspect

    def curvature_grid(self) -> np.ndarray:
        h = self.h
        lap = np.zeros_like(h)
        lap[1:-1, 1:-1] = (h[:-2, 1:-1] + h[2:, 1:-1] + h[1:-1, :-2] + h[1:-1, 2:] - 4 * h[1:-1, 1:-1]) / (self.dx ** 2)
        return lap
