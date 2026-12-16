#!/usr/bin/env python3
"""shot_diff: compare two folders of screenshots and flag visual regressions.

Matches files by name (optional regex to normalize names). For each pair,
computes a pixel-difference percentage (over a per-channel tolerance) and
SSIM using Pillow and numpy — no scikit-image required. Writes heatmaps,
side-by-side pair images, and a contact sheet, plus a markdown summary
(optional JSON). Exit 1 when regressions are found, so it can gate checks.
Never launches Godot. Python 3.9+; requires Pillow and numpy.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

PROG = "shot_diff"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
DEFAULT_PERCENT = 1.0
DEFAULT_SSIM = 0.95
DEFAULT_TOLERANCE = 8
DEFAULT_CONTACT_LIMIT = 12
DEFAULT_THUMB_WIDTH = 320
SSIM_SIGMA = 1.5
# ITU-R BT.601 luma coefficients.
_LUMA = np.array([0.299, 0.587, 0.114], dtype=np.float64)

# Preferred fonts for contact-sheet / pair captions; fall back to PIL default.
_FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
)


class ShotDiffError(Exception):
    """Base class; ``exit_code`` is used by the CLI."""

    exit_code = 2


class InputError(ShotDiffError):
    exit_code = 2


@dataclass
class FolderFile:
    """One file found while scanning a folder."""

    path: Path
    rel: str
    key: str
    kind: str  # "image" | "non_image"


@dataclass
class FolderIndex:
    path: Path
    label: str
    images: Dict[str, FolderFile] = field(default_factory=dict)
    non_images: List[FolderFile] = field(default_factory=list)
    unreadable: List[Dict[str, str]] = field(default_factory=list)


@dataclass
class PairMetrics:
    key: str
    baseline_path: str
    candidate_path: str
    baseline_size: Tuple[int, int]
    candidate_size: Tuple[int, int]
    size_mismatch: bool
    compared_size: Optional[Tuple[int, int]]
    diff_pct: Optional[float]
    ssim: Optional[float]
    mean_abs: Optional[float]
    changed_pixels: Optional[int]
    total_pixels: Optional[int]
    status: str  # regression | ok | size_mismatch | unreadable
    pixel_flag: bool
    ssim_flag: bool
    notes: List[str] = field(default_factory=list)
    heatmap_rel: Optional[str] = None
    pair_rel: Optional[str] = None


# ---------------------------------------------------------------------------
# Name normalization and folder scan
# ---------------------------------------------------------------------------

def normalize_key(
    relative: str,
    pattern: Optional[str] = None,
    replace: Optional[str] = None,
) -> str:
    """Turn a relative path into a match key.

    ``pattern`` is applied to the path without its image extension (POSIX
    slashes). If ``replace`` is provided (including an empty string), the key
    is ``re.sub(pattern, replace, stem)``. If ``pattern`` has capturing groups
    and ``replace`` is omitted, the key is the concatenation of the groups
    from the first match (or the original stem if nothing matches). If there
    are no groups, matches are stripped. The original extension is kept so
    ``a.png`` and ``a.jpg`` stay distinct.
    """
    rel = relative.replace("\\", "/")
    path = Path(rel)
    suffix = path.suffix
    stem = rel[: -len(suffix)] if suffix and rel.lower().endswith(suffix.lower()) else rel
    if not pattern:
        return rel
    try:
        rx = re.compile(pattern)
    except re.error as ex:
        raise InputError(f"invalid --name-regex: {ex}") from ex
    if replace is not None:
        new_stem = rx.sub(replace, stem)
    elif rx.groups:
        m = rx.search(stem)
        if m and any(g is not None for g in m.groups()):
            new_stem = "".join(g or "" for g in m.groups())
        else:
            new_stem = stem
    else:
        new_stem = rx.sub("", stem)
    new_stem = new_stem.replace("\\", "/").strip("/")
    if not new_stem:
        raise InputError(
            f"name regex reduced `{rel}` to an empty key; adjust --name-regex / --name-replace"
        )
    return new_stem + suffix


def iter_files(root: Path, recursive: bool) -> Iterable[Path]:
    if recursive:
        for p in sorted(root.rglob("*")):
            if p.is_file() and not p.is_symlink():
                yield p
            elif p.is_file() and p.is_symlink():
                # Include symlinks that resolve to files, but skip broken ones.
                try:
                    if p.resolve().is_file():
                        yield p
                except OSError:
                    continue
    else:
        for p in sorted(root.iterdir()):
            if p.is_file():
                yield p
            elif p.is_symlink():
                try:
                    if p.resolve().is_file():
                        yield p
                except OSError:
                    continue


def scan_folder(
    path: Path,
    *,
    side: str,
    label: Optional[str] = None,
    recursive: bool = False,
    name_regex: Optional[str] = None,
    name_replace: Optional[str] = None,
) -> FolderIndex:
    if not path.exists():
        raise InputError(f"{side} folder not found: {path}")
    if not path.is_dir():
        raise InputError(f"{side} path is not a directory: {path}")
    idx = FolderIndex(path=path.resolve(), label=label or path.name)
    collisions: Dict[str, List[str]] = {}
    for fp in iter_files(path, recursive):
        try:
            rel = fp.relative_to(path).as_posix()
        except ValueError:
            rel = fp.name
        ext = fp.suffix.lower()
        if ext not in IMAGE_EXTS:
            idx.non_images.append(FolderFile(fp, rel, rel, "non_image"))
            continue
        key = normalize_key(rel, name_regex, name_replace)
        rec = FolderFile(fp, rel, key, "image")
        if key in idx.images:
            collisions.setdefault(key, [idx.images[key].rel]).append(rel)
            continue
        idx.images[key] = rec
    if collisions:
        bits = [f"`{k}` <- " + ", ".join(f"`{n}`" for n in names)
                for k, names in sorted(collisions.items())]
        raise InputError(
            f"{side}: --name-regex mapped multiple files to the same key: " + "; ".join(bits)
        )
    return idx


# ---------------------------------------------------------------------------
# Image loading and metrics
# ---------------------------------------------------------------------------

def _as_rgb(im: Image.Image, background: Tuple[int, int, int] = (255, 255, 255)) -> Image.Image:
    """Convert any mode to RGB, compositing alpha onto ``background``."""
    if im.mode == "RGB":
        return im
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", rgba.size, background)
        bg.paste(rgba, mask=rgba.split()[-1])
        return bg
    return im.convert("RGB")


def load_rgb(path: Path) -> Image.Image:
    try:
        with Image.open(path) as im:
            im.load()
            return _as_rgb(im.copy())
    except UnidentifiedImageError as ex:
        raise InputError(f"unreadable image (not a recognized format): {path}") from ex
    except OSError as ex:
        raise InputError(f"could not read image {path}: {ex}") from ex


def _gaussian_kernel1d(sigma: float, truncate: float = 3.0) -> np.ndarray:
    radius = max(1, int(truncate * sigma + 0.5))
    x = np.arange(-radius, radius + 1, dtype=np.float64)
    k = np.exp(-(x * x) / (2.0 * sigma * sigma))
    k /= k.sum()
    return k


def _convolve1d_reflect(data: np.ndarray, kernel: np.ndarray, axis: int) -> np.ndarray:
    pad = len(kernel) // 2
    padded = np.pad(data, [(pad, pad) if i == axis else (0, 0) for i in range(data.ndim)], mode="reflect")
    # Move the convolution axis to the end for a contiguous sliding window.
    moved = np.moveaxis(padded, axis, -1)
    shape = moved.shape[:-1] + (data.shape[axis], len(kernel))
    strides = moved.strides[:-1] + (moved.strides[-1], moved.strides[-1])
    windows = np.lib.stride_tricks.as_strided(moved, shape=shape, strides=strides)
    out = np.tensordot(windows, kernel, axes=([-1], [0]))
    return np.moveaxis(out, -1, axis)


def gaussian_filter_2d(image: np.ndarray, sigma: float = SSIM_SIGMA) -> np.ndarray:
    """Separable Gaussian blur. Uses SciPy when installed, else numpy."""
    try:
        from scipy.ndimage import gaussian_filter as _gf  # type: ignore

        return _gf(image, sigma=sigma, mode="reflect")
    except Exception:
        k = _gaussian_kernel1d(sigma)
        out = _convolve1d_reflect(image.astype(np.float64, copy=False), k, 0)
        return _convolve1d_reflect(out, k, 1)


def to_luma(arr: np.ndarray) -> np.ndarray:
    """``arr`` is HxWx3 uint8 or float; returns float64 luma in 0..255."""
    rgb = arr.astype(np.float64, copy=False)
    return rgb @ _LUMA


def ssim_luma(base: np.ndarray, cand: np.ndarray, sigma: float = SSIM_SIGMA) -> float:
    """Mean SSIM of two same-shaped RGB (or luma) arrays, standard 11x11 Gaussian."""
    if base.shape != cand.shape:
        raise ValueError("ssim_luma requires identical shapes")
    img1 = to_luma(base) if base.ndim == 3 else base.astype(np.float64, copy=False)
    img2 = to_luma(cand) if cand.ndim == 3 else cand.astype(np.float64, copy=False)
    mu1 = gaussian_filter_2d(img1, sigma)
    mu2 = gaussian_filter_2d(img2, sigma)
    mu1_sq = mu1 * mu1
    mu2_sq = mu2 * mu2
    mu1_mu2 = mu1 * mu2
    sigma1_sq = gaussian_filter_2d(img1 * img1, sigma) - mu1_sq
    sigma2_sq = gaussian_filter_2d(img2 * img2, sigma) - mu2_sq
    sigma12 = gaussian_filter_2d(img1 * img2, sigma) - mu1_mu2
    # Numerical noise can push tiny variances slightly negative.
    np.maximum(sigma1_sq, 0.0, out=sigma1_sq)
    np.maximum(sigma2_sq, 0.0, out=sigma2_sq)
    c1 = (0.01 * 255.0) ** 2
    c2 = (0.03 * 255.0) ** 2
    num = (2.0 * mu1_mu2 + c1) * (2.0 * sigma12 + c2)
    den = (mu1_sq + mu2_sq + c1) * (sigma1_sq + sigma2_sq + c2)
    ssim_map = num / den
    return float(np.mean(ssim_map))


def pixel_diff_stats(
    base: np.ndarray,
    cand: np.ndarray,
    tolerance: int,
) -> Tuple[float, int, int, float, np.ndarray]:
    """Return (diff_pct, changed, total, mean_abs, per-pixel max-channel delta uint8)."""
    if base.shape != cand.shape:
        raise ValueError("pixel_diff_stats requires identical shapes")
    # int16 so abs(uint8 - uint8) cannot wrap.
    delta = np.abs(base.astype(np.int16) - cand.astype(np.int16))
    if delta.ndim == 3:
        max_delta = np.max(delta, axis=2)
        mean_abs = float(np.mean(delta))
    else:
        max_delta = delta
        mean_abs = float(np.mean(delta))
    changed = int(np.count_nonzero(max_delta > tolerance))
    total = int(max_delta.size)
    pct = 0.0 if total == 0 else 100.0 * changed / total
    heat = np.clip(max_delta, 0, 255).astype(np.uint8)
    return pct, changed, total, mean_abs, heat


def resize_rgb(im: Image.Image, size: Tuple[int, int]) -> Image.Image:
    if im.size == size:
        return im
    resample = getattr(Image, "Resampling", Image).LANCZOS
    return im.resize(size, resample)


def _heat_to_rgb(heat: np.ndarray) -> Image.Image:
    """Map 0..255 magnitude to a black → yellow → red heatmap."""
    t = heat.astype(np.float64) / 255.0
    r = np.clip(np.where(t < 0.5, t * 2.0 * 255.0, 255.0), 0, 255)
    g = np.clip(np.where(t < 0.5, t * 2.0 * 255.0, (1.0 - (t - 0.5) * 2.0) * 255.0), 0, 255)
    b = np.zeros_like(t)
    rgb = np.stack([r, g, b], axis=2).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def compare_image_pair(
    base_path: Path,
    cand_path: Path,
    *,
    key: str,
    tolerance: int,
    resize_mismatched: bool = True,
) -> Tuple[PairMetrics, Optional[Image.Image], Optional[Image.Image], Optional[Image.Image]]:
    """Compare two images. Returns metrics plus (base_rgb, cand_rgb, heatmap) for writing.

    On a size mismatch, images are resized to the baseline size when
    ``resize_mismatched`` is true so metrics and a heatmap can still be
    produced; ``size_mismatch`` is always recorded.
    """
    notes: List[str] = []
    try:
        base_im = load_rgb(base_path)
        cand_im = load_rgb(cand_path)
    except InputError as ex:
        return (
            PairMetrics(
                key=key,
                baseline_path=str(base_path),
                candidate_path=str(cand_path),
                baseline_size=(0, 0),
                candidate_size=(0, 0),
                size_mismatch=False,
                compared_size=None,
                diff_pct=None,
                ssim=None,
                mean_abs=None,
                changed_pixels=None,
                total_pixels=None,
                status="unreadable",
                pixel_flag=False,
                ssim_flag=False,
                notes=[str(ex)],
            ),
            None,
            None,
            None,
        )

    size_mismatch = base_im.size != cand_im.size
    if size_mismatch:
        notes.append(
            f"size mismatch: baseline {base_im.size[0]}x{base_im.size[1]} vs "
            f"candidate {cand_im.size[0]}x{cand_im.size[1]}"
        )
        if not resize_mismatched:
            return (
                PairMetrics(
                    key=key,
                    baseline_path=str(base_path),
                    candidate_path=str(cand_path),
                    baseline_size=base_im.size,
                    candidate_size=cand_im.size,
                    size_mismatch=True,
                    compared_size=None,
                    diff_pct=None,
                    ssim=None,
                    mean_abs=None,
                    changed_pixels=None,
                    total_pixels=None,
                    status="size_mismatch",
                    pixel_flag=False,
                    ssim_flag=False,
                    notes=notes,
                ),
                base_im,
                cand_im,
                None,
            )
        notes.append(f"candidate resized to baseline {base_im.size[0]}x{base_im.size[1]} for metrics")
        cand_cmp = resize_rgb(cand_im, base_im.size)
        base_cmp = base_im
    else:
        base_cmp = base_im
        cand_cmp = cand_im

    base_arr = np.asarray(base_cmp)
    cand_arr = np.asarray(cand_cmp)
    diff_pct, changed, total, mean_abs, heat = pixel_diff_stats(base_arr, cand_arr, tolerance)
    ssim = ssim_luma(base_arr, cand_arr)
    heatmap = _heat_to_rgb(heat)
    return (
        PairMetrics(
            key=key,
            baseline_path=str(base_path),
            candidate_path=str(cand_path),
            baseline_size=base_im.size,
            candidate_size=cand_im.size,
            size_mismatch=size_mismatch,
            compared_size=base_cmp.size,
            diff_pct=diff_pct,
            ssim=ssim,
            mean_abs=mean_abs,
            changed_pixels=changed,
            total_pixels=total,
            status="ok",  # classified later
            pixel_flag=False,
            ssim_flag=False,
            notes=notes,
        ),
        base_cmp,
        cand_cmp if not size_mismatch else cand_im,
        heatmap,
    )


def classify_pair(
    pair: PairMetrics,
    *,
    percent: Optional[float],
    ssim_min: Optional[float],
    combine: str,
    fail_on_size_mismatch: bool,
) -> PairMetrics:
    if pair.status == "unreadable":
        return pair
    if pair.status == "size_mismatch" and pair.diff_pct is None:
        return pair

    pixel_flag = percent is not None and pair.diff_pct is not None and pair.diff_pct >= percent
    ssim_flag = ssim_min is not None and pair.ssim is not None and pair.ssim < ssim_min
    pair.pixel_flag = bool(pixel_flag)
    pair.ssim_flag = bool(ssim_flag)

    active = []
    if percent is not None:
        active.append(pixel_flag)
    if ssim_min is not None:
        active.append(ssim_flag)
    if not active:
        flagged = False
    elif combine == "all":
        flagged = all(active)
    else:
        flagged = any(active)

    if flagged:
        pair.status = "regression"
    elif pair.size_mismatch and fail_on_size_mismatch:
        pair.status = "regression"
        pair.notes = list(pair.notes) + ["flagged because of size mismatch"]
    else:
        pair.status = "ok"
    return pair


# ---------------------------------------------------------------------------
# Set comparison
# ---------------------------------------------------------------------------

def _safe_stem(key: str) -> str:
    # Keep a readable stem; collapse path separators and odd characters.
    stem = key
    if "." in Path(stem).name:
        # Drop only the last extension for the file stem we write.
        stem = str(Path(stem).with_suffix(""))
    stem = stem.replace("/", "_").replace("\\", "_")
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", stem).strip("._") or "image"
    return stem


def compare_sets(
    baseline: FolderIndex,
    candidate: FolderIndex,
    *,
    tolerance: int = DEFAULT_TOLERANCE,
    percent: Optional[float] = DEFAULT_PERCENT,
    ssim_min: Optional[float] = DEFAULT_SSIM,
    combine: str = "any",
    resize_mismatched: bool = True,
    fail_on_size_mismatch: bool = False,
) -> Dict[str, Any]:
    if combine not in ("any", "all"):
        raise InputError("--combine must be 'any' or 'all'")
    if tolerance < 0 or tolerance > 255:
        raise InputError("--tolerance must be between 0 and 255")

    base_keys = set(baseline.images)
    cand_keys = set(candidate.images)
    common = sorted(base_keys & cand_keys)
    missing_cand = sorted(base_keys - cand_keys)
    missing_base = sorted(cand_keys - base_keys)

    pairs: List[PairMetrics] = []
    artifacts: Dict[str, Tuple[Optional[Image.Image], Optional[Image.Image], Optional[Image.Image]]] = {}

    for key in common:
        b = baseline.images[key]
        c = candidate.images[key]
        metrics, b_im, c_im, heat = compare_image_pair(
            b.path, c.path, key=key, tolerance=tolerance, resize_mismatched=resize_mismatched,
        )
        classify_pair(
            metrics,
            percent=percent,
            ssim_min=ssim_min,
            combine=combine,
            fail_on_size_mismatch=fail_on_size_mismatch,
        )
        if metrics.status != "unreadable":
            stem = _safe_stem(key)
            metrics.heatmap_rel = f"diffs/{stem}_heatmap.png"
            metrics.pair_rel = f"pairs/{stem}_sidebyside.png"
        pairs.append(metrics)
        artifacts[key] = (b_im, c_im, heat)

    def _missing_rows(keys: List[str], index: FolderIndex) -> List[Dict[str, Any]]:
        rows = []
        for k in keys:
            rec = index.images[k]
            rows.append({"key": k, "path": str(rec.path), "rel": rec.rel})
        return rows

    regressions = [p for p in pairs if p.status == "regression"]
    ok_pairs = [p for p in pairs if p.status == "ok"]
    unreadable = [p for p in pairs if p.status == "unreadable"]
    size_mismatches = [p for p in pairs if p.size_mismatch]
    # Rank biggest changes first (higher pixel delta, then lower SSIM).
    def _rank(p: PairMetrics) -> Tuple[float, float, str]:
        dp = p.diff_pct if p.diff_pct is not None else -1.0
        ss = -(p.ssim if p.ssim is not None else 2.0)
        return (dp, ss, p.key)

    pairs_sorted = sorted(pairs, key=_rank, reverse=True)

    failed = bool(regressions)
    report: Dict[str, Any] = {
        "baseline": {
            "path": str(baseline.path),
            "label": baseline.label,
            "images": len(baseline.images),
            "non_images": len(baseline.non_images),
        },
        "candidate": {
            "path": str(candidate.path),
            "label": candidate.label,
            "images": len(candidate.images),
            "non_images": len(candidate.non_images),
        },
        "thresholds": {
            "percent": percent,
            "ssim": ssim_min,
            "tolerance": tolerance,
            "combine": combine,
            "resize_mismatched": resize_mismatched,
            "fail_on_size_mismatch": fail_on_size_mismatch,
        },
        "summary": {
            "compared": len([p for p in pairs if p.status in ("ok", "regression")]),
            "regressions": len(regressions),
            "ok": len(ok_pairs),
            "unreadable": len(unreadable),
            "size_mismatches": len(size_mismatches),
            "missing_from_candidate": len(missing_cand),
            "missing_from_baseline": len(missing_base),
            "ignored_non_images": len(baseline.non_images) + len(candidate.non_images),
            "failed": failed,
        },
        "comparisons": [_pair_dict(p) for p in pairs_sorted],
        "missing_from_candidate": _missing_rows(missing_cand, baseline),
        "missing_from_baseline": _missing_rows(missing_base, candidate),
        "ignored_non_images": {
            "baseline": [{"rel": f.rel, "path": str(f.path)} for f in baseline.non_images],
            "candidate": [{"rel": f.rel, "path": str(f.path)} for f in candidate.non_images],
        },
        "artifacts": {
            "contact_sheet": "contact_sheet.png",
        },
    }
    # Stash images for write_artifacts (not serialized).
    report["_artifacts"] = artifacts
    report["_pairs"] = {p.key: p for p in pairs}
    return report


def _pair_dict(p: PairMetrics) -> Dict[str, Any]:
    return {
        "key": p.key,
        "baseline_path": p.baseline_path,
        "candidate_path": p.candidate_path,
        "baseline_size": list(p.baseline_size),
        "candidate_size": list(p.candidate_size),
        "size_mismatch": p.size_mismatch,
        "compared_size": list(p.compared_size) if p.compared_size else None,
        "diff_pct": _finite_or_none(p.diff_pct),
        "ssim": _finite_or_none(p.ssim),
        "mean_abs": _finite_or_none(p.mean_abs),
        "changed_pixels": p.changed_pixels,
        "total_pixels": p.total_pixels,
        "status": p.status,
        "pixel_flag": p.pixel_flag,
        "ssim_flag": p.ssim_flag,
        "notes": list(p.notes),
        "heatmap": p.heatmap_rel,
        "sidebyside": p.pair_rel,
    }


def _finite_or_none(v: Optional[float]) -> Optional[float]:
    if v is None:
        return None
    if v != v:  # NaN
        return None
    return float(v)


# ---------------------------------------------------------------------------
# Artifact writing (heatmaps, pair sheets, contact sheet)
# ---------------------------------------------------------------------------

def _font(size: int) -> ImageFont.ImageFont:
    for path in _FONT_CANDIDATES:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> Tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def _fit(im: Image.Image, width: int, height: Optional[int] = None) -> Image.Image:
    if width <= 0:
        return im
    w, h = im.size
    if w == 0 or h == 0:
        return im
    if height is None:
        new_h = max(1, int(round(h * (width / w))))
        return resize_rgb(im.convert("RGB") if im.mode != "RGB" else im, (width, new_h))
    # Letterbox into width x height.
    scale = min(width / w, height / h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = resize_rgb(im.convert("RGB") if im.mode != "RGB" else im, (nw, nh))
    canvas = Image.new("RGB", (width, height), (24, 24, 24))
    canvas.paste(resized, ((width - nw) // 2, (height - nh) // 2))
    return canvas


def _caption_bar(
    width: int,
    texts: Sequence[str],
    *,
    fill: Tuple[int, int, int] = (28, 28, 32),
    color: Tuple[int, int, int] = (240, 240, 240),
    font_size: int = 16,
    pad: int = 8,
) -> Image.Image:
    font = _font(font_size)
    # Measure with a dummy image.
    probe = Image.new("RGB", (width, 8))
    draw = ImageDraw.Draw(probe)
    heights = []
    for t in texts:
        _, h = _text_size(draw, t, font)
        heights.append(h)
    bar_h = sum(heights) + pad * 2 + max(0, len(texts) - 1) * 4
    bar = Image.new("RGB", (width, max(bar_h, pad * 2 + 12)), fill)
    draw = ImageDraw.Draw(bar)
    y = pad
    for t, h in zip(texts, heights):
        draw.text((pad, y), t, font=font, fill=color)
        y += h + 4
    return bar


def render_side_by_side(
    base_im: Image.Image,
    cand_im: Image.Image,
    heatmap: Optional[Image.Image],
    *,
    key: str,
    metrics: PairMetrics,
    panel_width: Optional[int] = None,
    labels: Tuple[str, str] = ("baseline", "candidate"),
) -> Image.Image:
    """Three-panel image: baseline | candidate | heatmap, with a caption."""
    # Use a common panel height: the max of the (possibly different) originals,
    # scaled so each panel is panel_width (or the max original width).
    imgs = [base_im.convert("RGB"), cand_im.convert("RGB")]
    if heatmap is not None:
        imgs.append(heatmap.convert("RGB"))
    else:
        imgs.append(Image.new("RGB", base_im.size, (16, 16, 16)))

    if panel_width is None:
        panel_width = max(im.size[0] for im in imgs)
    panel_height = max(1, int(round(max(im.size[1] / im.size[0] for im in imgs) * panel_width)))
    panels = [_fit(im, panel_width, panel_height) for im in imgs]
    gap = 8
    width = panel_width * 3 + gap * 4
    # Per-panel labels.
    font = _font(18)
    label_h = 28
    row = Image.new("RGB", (width, panel_height + label_h), (18, 18, 20))
    draw = ImageDraw.Draw(row)
    names = [labels[0], labels[1], "diff heatmap"]
    x = gap
    for name, panel in zip(names, panels):
        draw.text((x, 4), name, font=font, fill=(220, 220, 220))
        row.paste(panel, (x, label_h))
        x += panel_width + gap

    status = metrics.status.upper()
    dp = "—" if metrics.diff_pct is None else f"{metrics.diff_pct:.3f}%"
    ss = "—" if metrics.ssim is None else f"{metrics.ssim:.4f}"
    size_b = f"{metrics.baseline_size[0]}x{metrics.baseline_size[1]}"
    size_c = f"{metrics.candidate_size[0]}x{metrics.candidate_size[1]}"
    caption = _caption_bar(
        width,
        [
            f"{key}   [{status}]",
            f"pixel Δ {dp}   SSIM {ss}   size {size_b} → {size_c}",
        ],
        fill=(28, 28, 32) if metrics.status != "regression" else (72, 24, 24),
        font_size=18,
    )
    out = Image.new("RGB", (width, caption.size[1] + row.size[1]), (18, 18, 20))
    out.paste(caption, (0, 0))
    out.paste(row, (0, caption.size[1]))
    return out


def render_contact_sheet(
    report: Dict[str, Any],
    *,
    limit: int = DEFAULT_CONTACT_LIMIT,
    thumb_width: int = DEFAULT_THUMB_WIDTH,
    baseline_label: str = "baseline",
    candidate_label: str = "candidate",
) -> Image.Image:
    artifacts: Dict[str, Tuple[Optional[Image.Image], Optional[Image.Image], Optional[Image.Image]]] = report["_artifacts"]
    # Rank: regressions first (already sorted by magnitude), then ok, skip unreadable without images.
    ranked = [p for p in report["comparisons"] if p["key"] in artifacts and artifacts[p["key"]][0] is not None]
    chosen = ranked[: max(0, limit)]
    title_font_size = 22
    if not chosen:
        img = Image.new("RGB", (800, 160), (24, 24, 24))
        bar = _caption_bar(
            800,
            ["Screenshot visual diff — contact sheet", "No comparable image pairs to display."],
            font_size=title_font_size,
        )
        img.paste(bar, (0, 0))
        return img

    rows: List[Image.Image] = []
    pair_map: Dict[str, PairMetrics] = report["_pairs"]
    for p in chosen:
        key = p["key"]
        b_im, c_im, heat = artifacts[key]
        assert b_im is not None and c_im is not None
        rows.append(
            render_side_by_side(
                b_im, c_im, heat,
                key=key,
                metrics=pair_map[key],
                panel_width=thumb_width,
                labels=(baseline_label, candidate_label),
            )
        )
    width = max(r.size[0] for r in rows)
    s = report["summary"]
    status = "FAIL" if s["failed"] else "PASS"
    title = _caption_bar(
        width,
        [
            f"Screenshot visual diff  —  {status}  "
            f"({s['regressions']} regression(s) of {s['compared']} compared, "
            f"showing {len(chosen)} pair(s))",
        ],
        fill=(72, 24, 24) if s["failed"] else (20, 56, 32),
        font_size=title_font_size,
        pad=12,
    )
    gap = 10
    height = title.size[1] + gap + sum(r.size[1] for r in rows) + gap * len(rows)
    sheet = Image.new("RGB", (width, height), (12, 12, 14))
    sheet.paste(title, (0, 0))
    y = title.size[1] + gap
    for r in rows:
        if r.size[0] != width:
            canvas = Image.new("RGB", (width, r.size[1]), (12, 12, 14))
            canvas.paste(r, (0, 0))
            r = canvas
        sheet.paste(r, (0, y))
        y += r.size[1] + gap
    return sheet


def write_artifacts(
    report: Dict[str, Any],
    out_dir: Path,
    *,
    contact_limit: int = DEFAULT_CONTACT_LIMIT,
    thumb_width: int = DEFAULT_THUMB_WIDTH,
    write_heatmaps: bool = True,
    write_pairs: bool = True,
    write_contact: bool = True,
) -> Dict[str, str]:
    """Write heatmaps, side-by-sides, and a contact sheet under ``out_dir``.

    Returns relative paths (from ``out_dir``) of the files written.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    artifacts: Dict[str, Tuple[Optional[Image.Image], Optional[Image.Image], Optional[Image.Image]]] = report["_artifacts"]
    pair_map: Dict[str, PairMetrics] = report["_pairs"]
    written: Dict[str, str] = {}
    b_label = report["baseline"]["label"]
    c_label = report["candidate"]["label"]

    if write_heatmaps or write_pairs:
        (out_dir / "diffs").mkdir(exist_ok=True)
        (out_dir / "pairs").mkdir(exist_ok=True)
        for key, (b_im, c_im, heat) in artifacts.items():
            metrics = pair_map[key]
            if b_im is None:
                continue
            if write_heatmaps and heat is not None and metrics.heatmap_rel:
                dest = out_dir / metrics.heatmap_rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                heat.save(dest, format="PNG")
                written[f"heatmap:{key}"] = metrics.heatmap_rel
            if write_pairs and metrics.pair_rel:
                dest = out_dir / metrics.pair_rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                sheet = render_side_by_side(
                    b_im, c_im if c_im is not None else b_im, heat,
                    key=key, metrics=metrics,
                    panel_width=min(max(b_im.size[0], 160), 640),
                    labels=(b_label, c_label),
                )
                sheet.save(dest, format="PNG")
                written[f"pair:{key}"] = metrics.pair_rel

    if write_contact:
        sheet = render_contact_sheet(
            report,
            limit=contact_limit,
            thumb_width=thumb_width,
            baseline_label=b_label,
            candidate_label=c_label,
        )
        rel = "contact_sheet.png"
        sheet.save(out_dir / rel, format="PNG")
        written["contact_sheet"] = rel
        report["artifacts"]["contact_sheet"] = rel
        report["artifacts"]["contact_sheet_path"] = str((out_dir / rel).resolve())

    report["artifacts"]["out_dir"] = str(out_dir.resolve())
    return written


# ---------------------------------------------------------------------------
# Markdown / JSON
# ---------------------------------------------------------------------------

def _esc(s: str) -> str:
    return s.replace("|", "\\|")


def _fmt_pct(v: Optional[float]) -> str:
    if v is None:
        return "—"
    return f"{v:.3f}%"


def _fmt_ssim(v: Optional[float]) -> str:
    if v is None:
        return "—"
    return f"{v:.4f}"


def _fmt_size(pair: Dict[str, Any]) -> str:
    b = pair.get("baseline_size") or [0, 0]
    c = pair.get("candidate_size") or [0, 0]
    bs = f"{b[0]}x{b[1]}"
    cs = f"{c[0]}x{c[1]}"
    if bs == cs:
        return bs
    return f"{bs} → {cs}"


def _thresh_desc(t: Dict[str, Any]) -> str:
    bits = []
    if t["percent"] is not None:
        bits.append(f"pixel Δ ≥ {t['percent']:g}% (tolerance {t['tolerance']})")
    if t["ssim"] is not None:
        bits.append(f"SSIM < {t['ssim']:g}")
    if not bits:
        return "no thresholds configured (deltas reported, nothing flagged)"
    if t["combine"] == "all" and len(bits) > 1:
        return " and ".join(bits) + " (both required)"
    return " or ".join(bits)


def render_markdown(report: Dict[str, Any]) -> str:
    b = report["baseline"]
    c = report["candidate"]
    t = report["thresholds"]
    s = report["summary"]
    status = "FAIL" if s["failed"] else "PASS"
    out_dir = (report.get("artifacts") or {}).get("out_dir")
    contact = (report.get("artifacts") or {}).get("contact_sheet")

    lines: List[str] = [
        "# Screenshot visual diff",
        "",
        f"- Baseline: `{b['path']}`" + (f" ({b['label']})" if b.get("label") else ""),
        f"  {b['images']} image(s), {b['non_images']} non-image file(s)",
        f"- Candidate: `{c['path']}`" + (f" ({c['label']})" if c.get("label") else ""),
        f"  {c['images']} image(s), {c['non_images']} non-image file(s)",
        f"- Thresholds: {_thresh_desc(t)}",
        "",
        "## Summary",
        "",
        f"- Compared: {s['compared']}",
        f"- Regressions: {s['regressions']}",
        f"- Unchanged (within threshold): {s['ok']}",
        f"- Size mismatches: {s['size_mismatches']}",
        f"- Unreadable pairs: {s['unreadable']}",
        f"- Missing from candidate: {s['missing_from_candidate']}",
        f"- Missing from baseline: {s['missing_from_baseline']}",
        f"- Ignored non-image files: {s['ignored_non_images']}",
        f"- Status: **{status}**",
    ]
    if s["compared"] == 0:
        lines.append("- Note: no overlapping image keys; nothing to compare.")
    if out_dir:
        lines.append(f"- Artifacts: `{out_dir}`")
    if contact and out_dir:
        # Relative image so the markdown file in --out is viewable as a report.
        lines.append("")
        lines.append(f"![contact sheet]({contact})")
    lines.append("")

    header = "| Name | Pixel Δ % | SSIM | Size | Flags | Heatmap |"
    sep = "|---|---:|---:|---|---|---|"

    def rows_for(status_want: str) -> List[str]:
        out = []
        for p in report["comparisons"]:
            if p["status"] != status_want:
                continue
            flags = []
            if p.get("pixel_flag"):
                flags.append("pixel")
            if p.get("ssim_flag"):
                flags.append("ssim")
            if p.get("size_mismatch"):
                flags.append("size")
            heat = p.get("heatmap") or "—"
            if heat != "—":
                heat = f"[view]({heat})"
            out.append(
                f"| `{_esc(p['key'])}` | {_fmt_pct(p.get('diff_pct'))} | "
                f"{_fmt_ssim(p.get('ssim'))} | {_fmt_size(p)} | "
                f"{', '.join(flags) or '—'} | {heat} |"
            )
        return out

    def section(title: str, status_want: str) -> None:
        lines.append(f"## {title}")
        lines.append("")
        rows = rows_for(status_want)
        if not rows:
            lines.append("None.")
        else:
            lines.extend([header, sep, *rows])
        lines.append("")

    section("Regressions (largest first)", "regression")
    section("Unchanged (within threshold)", "ok")

    # Size-mismatch pairs that were not classified as regressions still show here
    # if we skipped metrics; when metrics were computed they already appear above
    # with a "size" flag. List any leftover size_mismatch status separately.
    leftover_size = [p for p in report["comparisons"] if p["status"] == "size_mismatch"]
    if leftover_size or s["size_mismatches"]:
        lines.append("## Size mismatches")
        lines.append("")
        flagged = [p for p in report["comparisons"] if p.get("size_mismatch")]
        if not flagged:
            lines.append("None.")
        else:
            for p in flagged:
                note = "; ".join(p.get("notes") or []) or "sizes differ"
                lines.append(
                    f"- `{_esc(p['key'])}`  {_fmt_size(p)}"
                    + (f"  — {note}" if note else "")
                )
        lines.append("")

    unreadable = [p for p in report["comparisons"] if p["status"] == "unreadable"]
    if unreadable:
        lines.append("## Unreadable")
        lines.append("")
        for p in unreadable:
            note = "; ".join(p.get("notes") or []) or "could not read"
            lines.append(f"- `{_esc(p['key'])}`  — {note}")
        lines.append("")

    def missing_section(title: str, rows: List[Dict[str, Any]]) -> None:
        lines.append(f"## {title}")
        lines.append("")
        if not rows:
            lines.append("None.")
        else:
            for r in rows:
                lines.append(f"- `{_esc(r['key'])}`  (`{r['rel']}`)")
        lines.append("")

    missing_section("Missing from candidate (present only in baseline)", report["missing_from_candidate"])
    missing_section("Missing from baseline (present only in candidate)", report["missing_from_baseline"])

    ign = report.get("ignored_non_images") or {}
    base_ign = ign.get("baseline") or []
    cand_ign = ign.get("candidate") or []
    lines.append("## Ignored non-image files")
    lines.append("")
    if not base_ign and not cand_ign:
        lines.append("None.")
    else:
        for side, items in (("baseline", base_ign), ("candidate", cand_ign)):
            for r in items:
                lines.append(f"- {side}: `{_esc(r['rel'])}`")
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _json_ready(obj: Any) -> Any:
    if obj is float("inf"):
        return "inf"
    if obj is float("-inf"):
        return "-inf"
    if isinstance(obj, float) and obj != obj:
        return None
    if isinstance(obj, dict):
        return {k: _json_ready(v) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [_json_ready(v) for v in obj]
    return obj


def report_to_json(report: Dict[str, Any]) -> str:
    return json.dumps(_json_ready(report), indent=2) + "\n"


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        prog=PROG,
        description="Compare two folders of screenshots, write a visual diff "
                    "(heatmap + contact sheet), and flag changes over a threshold.",
    )
    ap.add_argument("baseline", help="baseline (older / known-good) screenshot folder")
    ap.add_argument("candidate", help="candidate (new) screenshot folder")
    ap.add_argument("--out", required=True, metavar="DIR",
                    help="output folder for heatmaps, pair images, contact sheet, and the report")
    ap.add_argument("--percent", type=float, default=DEFAULT_PERCENT, metavar="N",
                    help=f"flag a pixel-diff of ≥ N percent (default {DEFAULT_PERCENT:g}; set 0 to disable)")
    ap.add_argument("--ssim", type=float, default=DEFAULT_SSIM, metavar="N",
                    help=f"flag when SSIM is < N (default {DEFAULT_SSIM:g}; set 0 to disable)")
    ap.add_argument("--tolerance", type=int, default=DEFAULT_TOLERANCE, metavar="N",
                    help=f"per-channel 0–255 delta ignored when counting changed pixels (default {DEFAULT_TOLERANCE})")
    ap.add_argument("--combine", choices=("any", "all"), default="any",
                    help="when both thresholds are set: flag if any or all are met (default any)")
    ap.add_argument("--name-regex", default=None, metavar="REGEX",
                    help="normalize file names before matching (see README)")
    ap.add_argument("--name-replace", default=None, metavar="REPL",
                    help="replacement passed to re.sub with --name-regex (default: strip matches, "
                         "or use capture groups if REPL is omitted)")
    ap.add_argument("--recursive", "-r", action="store_true",
                    help="scan folders recursively (keys include relative subpaths)")
    ap.add_argument("--baseline-label", default=None)
    ap.add_argument("--candidate-label", default=None)
    ap.add_argument("--json", action="store_true", help="write JSON to stdout instead of markdown")
    ap.add_argument("--json-out", default=None, metavar="FILE", help="write JSON report to FILE")
    ap.add_argument("--md-out", default=None, metavar="FILE", help="write markdown report to FILE "
                    f"(also written to <out>/shot-diff.md)")
    ap.add_argument("--no-images", action="store_true",
                    help="skip writing heatmaps / pair images / contact sheet (report only)")
    ap.add_argument("--contact-limit", type=int, default=DEFAULT_CONTACT_LIMIT, metavar="N",
                    help=f"max pairs on the contact sheet (default {DEFAULT_CONTACT_LIMIT})")
    ap.add_argument("--thumb-width", type=int, default=DEFAULT_THUMB_WIDTH, metavar="N",
                    help=f"contact-sheet panel width in pixels (default {DEFAULT_THUMB_WIDTH})")
    ap.add_argument("--no-resize", action="store_true",
                    help="do not resize size-mismatched pairs; skip metrics and mark them size_mismatch")
    ap.add_argument("--fail-on-missing", action="store_true",
                    help="exit 1 also when an image key is present in only one folder")
    ap.add_argument("--fail-if-no-overlap", action="store_true",
                    help="exit 1 when the two folders share no image keys")
    ap.add_argument("--fail-on-size-mismatch", action="store_true",
                    help="exit 1 when any compared pair has different pixel dimensions")
    ap.add_argument("--fail-on-unreadable", action="store_true",
                    help="exit 1 when a matched pair cannot be decoded")
    args = ap.parse_args(list(sys.argv[1:] if argv is None else argv))

    try:
        percent: Optional[float]
        if args.percent is None or args.percent == 0:
            percent = None
        elif args.percent < 0:
            raise InputError("--percent must be ≥ 0")
        else:
            percent = args.percent

        ssim_min: Optional[float]
        if args.ssim is None or args.ssim == 0:
            ssim_min = None
        elif args.ssim < 0 or args.ssim > 1:
            raise InputError("--ssim must be between 0 and 1 (0 disables)")
        else:
            ssim_min = args.ssim

        if percent is None and ssim_min is None:
            raise InputError("at least one of --percent or --ssim must be > 0")

        if args.tolerance < 0 or args.tolerance > 255:
            raise InputError("--tolerance must be between 0 and 255")
        if args.contact_limit < 0:
            raise InputError("--contact-limit must be ≥ 0")
        if args.thumb_width < 16:
            raise InputError("--thumb-width must be ≥ 16")

        # If the user passed --name-replace without a regex, that's a mistake.
        if args.name_replace is not None and args.name_regex is None:
            raise InputError("--name-replace requires --name-regex")

        baseline = scan_folder(
            Path(args.baseline),
            side="baseline",
            label=args.baseline_label,
            recursive=args.recursive,
            name_regex=args.name_regex,
            name_replace=args.name_replace,
        )
        candidate = scan_folder(
            Path(args.candidate),
            side="candidate",
            label=args.candidate_label,
            recursive=args.recursive,
            name_regex=args.name_regex,
            name_replace=args.name_replace,
        )
        if not baseline.images and not candidate.images:
            raise InputError(
                f"no images found in either folder "
                f"(looked for {', '.join(sorted(IMAGE_EXTS))})"
            )

        report = compare_sets(
            baseline, candidate,
            tolerance=args.tolerance,
            percent=percent,
            ssim_min=ssim_min,
            combine=args.combine,
            resize_mismatched=not args.no_resize,
            fail_on_size_mismatch=args.fail_on_size_mismatch,
        )

        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        if not args.no_images:
            write_artifacts(
                report, out_dir,
                contact_limit=args.contact_limit,
                thumb_width=args.thumb_width,
            )
        else:
            report["artifacts"]["out_dir"] = str(out_dir.resolve())

        md = render_markdown(report)
        js = report_to_json(report)
        md_default = out_dir / "shot-diff.md"
        md_default.write_text(md, encoding="utf-8")
        if args.md_out:
            md_path = Path(args.md_out)
            md_path.parent.mkdir(parents=True, exist_ok=True)
            md_path.write_text(md, encoding="utf-8")
        if args.json_out:
            js_path = Path(args.json_out)
            js_path.parent.mkdir(parents=True, exist_ok=True)
            js_path.write_text(js, encoding="utf-8")
        else:
            # Always leave a JSON copy next to the markdown in --out for other agents.
            (out_dir / "shot-diff.json").write_text(js, encoding="utf-8")

        if args.json:
            sys.stdout.write(js)
        else:
            sys.stdout.write(md)

        failed = bool(report["summary"]["failed"])
        if args.fail_on_missing and (
            report["summary"]["missing_from_candidate"] or report["summary"]["missing_from_baseline"]
        ):
            failed = True
        if args.fail_if_no_overlap and report["summary"]["compared"] == 0:
            failed = True
        if args.fail_on_unreadable and report["summary"]["unreadable"]:
            failed = True
        return 1 if failed else 0
    except ShotDiffError as ex:
        print(f"{PROG}: error: {ex}", file=sys.stderr)
        return ex.exit_code
    except OSError as ex:
        print(f"{PROG}: I/O error: {ex}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
