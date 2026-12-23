"""Shared drawing + colour-science helpers (Pillow only, deterministic)."""
from __future__ import annotations

from functools import lru_cache
from typing import Tuple

from PIL import ImageFont

RGB = Tuple[int, int, int]

PALETTE = {
    "bg": "#14121F",        # night navy
    "coral": "#FF3D6B",     # project palette: tells
    "gold": "#FFCC40",      # project palette: rings / dodge
    "cyan": "#5CE1E6",      # project HUD accent
    "core": "#7C8AB0",
    "hud_bg": "#0B0A12",
    "hud_text": "#F4F1FF",
    "particle": "#8A5CF6",
}


def hex_rgb(h: str) -> RGB:
    h = h.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"bad colour {h!r}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


@lru_cache(maxsize=32)
def font(px: int):
    try:
        return ImageFont.load_default(size=px)   # Pillow >= 10.1 bundled scalable font
    except TypeError:                            # very old Pillow
        return ImageFont.load_default()


def mix(a: RGB, b: RGB, t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))  # type: ignore[return-value]


# ---- WCAG 2.x relative luminance / contrast and colour-vision-deficiency simulation (Machado et al. 2009, severity 1.0)
def _lin(c: float) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _unlin(v: float) -> int:
    v = max(0.0, min(1.0, v))
    s = v * 12.92 if v <= 0.0031308 else 1.055 * (v ** (1 / 2.4)) - 0.055
    return int(round(s * 255))


def luminance(rgb) -> float:
    r, g, b = (_lin(float(x)) for x in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a, b) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


CVD = {
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
}


def simulate_cvd(rgb, kind: str) -> RGB:
    if kind == "normal":
        return tuple(int(x) for x in rgb[:3])  # type: ignore[return-value]
    m = CVD[kind]
    lin = [_lin(float(x)) for x in rgb[:3]]
    out = [sum(m[i][j] * lin[j] for j in range(3)) for i in range(3)]
    return tuple(_unlin(v) for v in out)  # type: ignore[return-value]
