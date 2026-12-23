#!/usr/bin/env python3
"""pass_sheet: labeled contact sheets across graphics passes, with image-diff scores.

Collects screenshots from one folder per pass (matched by file name), lays them out as a grid
(rows = passes or shots), and scores each cell against the previous pass and against a baseline
pass using shot_diff's pixel-difference % and SSIM. Never launches Godot; only reads images.

Exit codes: 0 ok, 1 regressions / missing required shots, 2 bad input, 3 environment problem.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

VERSION = "1.0.0"
TOOL = "pass_sheet"
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "shot_diff"))
try:
    import shot_diff  # noqa: E402
    from PIL import Image, ImageDraw, ImageFont  # noqa: E402
except ImportError as _e:  # pragma: no cover
    shot_diff = None
    _IMPORT_ERR = _e

BG = (22, 20, 26)
FG = (232, 228, 220)
DIM = (160, 156, 150)
ACCENT = (255, 205, 120)
BAD = (240, 110, 100)
MISSING_BG = (48, 40, 44)


class InputError(Exception):
    pass


def _font(size: int, bold: bool = False):
    names = ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"] if bold else ["DejaVuSans.ttf"]
    for n in names:
        try:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + n, size)
        except OSError:
            continue
    return ImageFont.load_default()


def parse_pass(spec: str) -> Tuple[str, Path]:
    if "=" not in spec:
        raise InputError("--pass expects LABEL=DIR, got %r" % spec)
    label, d = spec.split("=", 1)
    label = label.strip()
    p = Path(d.strip())
    if not label:
        raise InputError("empty pass label in %r" % spec)
    if not p.is_dir():
        raise InputError("pass folder not found: %s" % p)
    return label, p


def collect(folder: Path, include: Optional[str], exclude: Optional[str]) -> Dict[str, Path]:
    out: Dict[str, Path] = {}
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in IMG_EXT:
            continue
        key = p.relative_to(folder).as_posix()
        if include and not re.search(include, key):
            continue
        if exclude and re.search(exclude, key):
            continue
        out[key] = p
    return out


def score(base: Path, cand: Path, tolerance: int) -> Dict[str, Any]:
    m, _, _, _ = shot_diff.compare_image_pair(base, cand, key=base.name, tolerance=tolerance)
    return {"diff_pct": None if m.diff_pct is None else round(float(m.diff_pct), 3),
            "ssim": None if m.ssim is None else round(float(m.ssim), 4),
            "size_mismatch": bool(m.size_mismatch),
            "status": m.status}


def _fit(im, w: int, h: int):
    im = im.convert("RGB")
    s = min(w / im.width, h / im.height)
    nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
    return im.resize((nw, nh), Image.LANCZOS)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _guard_match(key: str, patterns: List[str]) -> bool:
    for g in patterns:
        if fnmatch.fnmatchcase(key, g):
            return True
        try:
            if re.search(g, key):
                return True
        except re.error:
            pass
    return False


def build(passes: List[Tuple[str, Path]], *, include: Optional[str], exclude: Optional[str],
          baseline: Optional[str], tolerance: int, keys_mode: str,
          guard: Optional[List[str]], stable_diff: float, stable_ssim: float,
          expect_change: Optional[List[str]], change_diff: float,
          rows: str) -> Dict[str, Any]:
    labels = [l for l, _ in passes]
    if len(set(labels)) != len(labels):
        raise InputError("pass labels must be unique")
    sets = {l: collect(d, include, exclude) for l, d in passes}
    for l in labels:
        if not sets[l]:
            raise InputError("pass %r has no matching images" % l)
    if baseline is None:
        baseline = labels[0]
    if baseline not in labels:
        raise InputError("baseline %r is not one of the passes" % baseline)
    all_keys = set().union(*[set(s) for s in sets.values()])
    if keys_mode == "common":
        keys = sorted(k for k in all_keys if all(k in sets[l] for l in labels))
    else:
        keys = sorted(all_keys)
    if not keys:
        raise InputError("no shot names are shared by all passes (use --keys union to show partial rows)")
    cells: List[Dict[str, Any]] = []
    flags: List[Dict[str, Any]] = []
    for key in keys:
        for i, l in enumerate(labels):
            p = sets[l].get(key)
            cell: Dict[str, Any] = {"shot": key, "pass": l, "path": str(p) if p else None}
            if p is None:
                cell["missing"] = True
                cells.append(cell)
                continue
            cell["sha256"] = _sha(p)
            try:
                with Image.open(p) as im:
                    cell["size"] = list(im.size)
            except Exception:
                cell["unreadable"] = True
            if i > 0:
                prev = sets[labels[i - 1]].get(key)
                if prev is not None:
                    cell["vs_prev"] = dict(score(prev, p, tolerance), against=labels[i - 1])
            if l != baseline:
                b = sets[baseline].get(key)
                if b is not None:
                    cell["vs_baseline"] = dict(score(b, p, tolerance), against=baseline)
            cells.append(cell)
    by = {(c["shot"], c["pass"]): c for c in cells}
    for c in cells:
        if c.get("missing"):
            flags.append({"kind": "missing", "shot": c["shot"], "pass": c["pass"],
                          "message": "shot missing in this pass"})
    if guard:
        for key in keys:
            if not _guard_match(key, guard):
                continue
            for i in range(1, len(labels)):
                v = by[(key, labels[i])].get("vs_prev")
                if not v or v["diff_pct"] is None:
                    continue
                if v["diff_pct"] > stable_diff or (v["ssim"] is not None and v["ssim"] < stable_ssim):
                    flags.append({"kind": "guard_changed", "shot": key, "pass": labels[i],
                                  "against": labels[i - 1], "diff_pct": v["diff_pct"], "ssim": v["ssim"],
                                  "message": "guarded shot changed by %.2f%% (SSIM %s)" % (v["diff_pct"], v["ssim"])})
    if expect_change:
        for l in expect_change:
            if l not in labels or labels.index(l) == 0:
                raise InputError("--expect-change %r must name a pass after the first" % l)
            i = labels.index(l)
            for key in keys:
                v = by[(key, l)].get("vs_prev")
                if v and v["diff_pct"] is not None and v["diff_pct"] < change_diff:
                    flags.append({"kind": "no_visible_change", "shot": key, "pass": l, "against": labels[i - 1],
                                  "diff_pct": v["diff_pct"],
                                  "message": "only %.3f%% changed vs %s; the pass may not have been applied"
                                             % (v["diff_pct"], labels[i - 1])})
    seen = set()
    for c in cells:
        for k in ("vs_prev", "vs_baseline"):
            if c.get(k, {}).get("size_mismatch") and (c["shot"], c["pass"], k) not in seen:
                seen.add((c["shot"], c["pass"], k))
                flags.append({"kind": "size_mismatch", "shot": c["shot"], "pass": c["pass"],
                              "message": "image size differs from %s (compared after resizing)" % c[k]["against"]})
    flags.sort(key=lambda f: (f["kind"], f["shot"], f["pass"]))
    return {"tool": TOOL, "version": VERSION,
            "passes": [{"label": l, "dir": str(d), "images": len(sets[l])} for l, d in passes],
            "baseline": baseline, "shots": keys, "rows": rows,
            "thresholds": {"tolerance": tolerance, "stable_diff_pct": stable_diff, "stable_ssim": stable_ssim,
                           "change_diff_pct": change_diff, "guard": guard or [],
                           "expect_change": expect_change or []},
            "cells": cells, "flags": flags,
            "summary": {"passes": len(labels), "shots": len(keys), "flags": len(flags),
                        "missing": sum(1 for f in flags if f["kind"] == "missing"),
                        "guard_changed": sum(1 for f in flags if f["kind"] == "guard_changed"),
                        "no_visible_change": sum(1 for f in flags if f["kind"] == "no_visible_change"),
                        "size_mismatch": sum(1 for f in flags if f["kind"] == "size_mismatch")}}


def _caption(cell: Dict[str, Any], baseline: str) -> Tuple[str, Tuple[int, int, int]]:
    if cell.get("missing"):
        return "missing", BAD
    v = cell.get("vs_prev")
    if not v:
        return ("baseline" if cell["pass"] == baseline else ""), DIM
    if v["diff_pct"] is None:
        return "unreadable", BAD
    txt = "vs %s: d %.1f%%  SSIM %s" % (v["against"], v["diff_pct"],
                                        "%.3f" % v["ssim"] if v["ssim"] is not None else "-")
    return txt, (DIM if v["diff_pct"] < 0.05 else ACCENT)


def _ellipsize(d, text: str, font, width: int) -> str:
    if d.textlength(text, font=font) <= width:
        return text
    t = text
    while t and d.textlength(t + "...", font=font) > width:
        t = t[:-1]
    return t + "..."


def _short_label(d, text: str, font, width: int) -> str:
    """Fit a shot name: drop the extension, then elide the middle so both ends stay readable."""
    if d.textlength(text, font=font) <= width:
        return text
    stem = re.sub(r"\.(png|jpg|jpeg|webp)$", "", text, flags=re.I)
    if d.textlength(stem, font=font) <= width:
        return stem
    a, b = len(stem) // 2, len(stem) - len(stem) // 2
    while a > 1 and b < len(stem) - 1:
        cand = stem[:a] + "..." + stem[b:]
        if d.textlength(cand, font=font) <= width:
            return cand
        a -= 1
        b += 1
    return _ellipsize(d, stem, font, width)


def _wrap(text: str, n: int) -> List[str]:
    parts = re.split(r"([_ ])", text)
    lines, cur = [], ""
    for w in parts:
        if len(cur) + len(w) > n and cur:
            lines.append(cur.rstrip("_ "))
            cur = "" if w in "_ " else w
        else:
            cur += w
    if cur:
        lines.append(cur.rstrip("_ "))
    return lines[:4]


def render_sheet(report: Dict[str, Any], out: Path, *, cell_w: int, title: Optional[str]) -> None:
    labels = [p["label"] for p in report["passes"]]
    shots = report["shots"]
    by = {(c["shot"], c["pass"]): c for c in report["cells"]}
    aspect = 9 / 16
    for c in report["cells"]:
        if c.get("size"):
            aspect = c["size"][1] / c["size"][0]
            break
    cell_h = max(1, round(cell_w * aspect))
    pad, label_w, top, head_h, cap_h = 10, 200, 64, 34, 22
    f_title, f_head, f_lab, f_cap = _font(26, True), _font(18, True), _font(16), _font(13)
    flagged = {(f["shot"], f["pass"]) for f in report["flags"] if f["kind"] in ("guard_changed", "no_visible_change")}
    if report["rows"] == "passes":
        row_names, col_names = labels, shots
    else:
        row_names, col_names = shots, labels
    nrows, ncols = len(row_names), len(col_names)
    W = pad + label_w + ncols * (cell_w + pad)
    H = top + head_h + nrows * (cell_h + cap_h + pad) + pad
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 16), title or ("Graphics passes: " + " -> ".join(labels)), font=f_title, fill=ACCENT)
    for j, name in enumerate(col_names):
        x = pad + label_w + j * (cell_w + pad)
        d.text((x, top + 6), _short_label(d, name, f_head, cell_w), font=f_head, fill=FG)
    for i, rname in enumerate(row_names):
        y = top + head_h + i * (cell_h + cap_h + pad)
        lines = _wrap(rname, 22)
        for k, line in enumerate(lines):
            d.text((pad, y + cell_h // 2 - 10 * len(lines) + k * 20), line, font=f_lab, fill=FG)
        for j in range(ncols):
            if report["rows"] == "passes":
                shot, lab = shots[j], labels[i]
            else:
                shot, lab = shots[i], labels[j]
            c = by[(shot, lab)]
            x = pad + label_w + j * (cell_w + pad)
            if c.get("missing") or c.get("unreadable"):
                d.rectangle([x, y, x + cell_w, y + cell_h], fill=MISSING_BG)
                d.text((x + 12, y + cell_h // 2 - 8), "missing" if c.get("missing") else "unreadable",
                       font=f_head, fill=BAD)
            else:
                with Image.open(c["path"]) as im:
                    fit = _fit(im, cell_w, cell_h)
                sheet.paste(fit, (x + (cell_w - fit.width) // 2, y + (cell_h - fit.height) // 2))
            if (shot, lab) in flagged:
                d.rectangle([x - 2, y - 2, x + cell_w + 2, y + cell_h + 2], outline=BAD, width=3)
            cap, col = _caption(c, report["baseline"])
            if cap:
                d.text((x, y + cell_h + 3), _ellipsize(d, cap, f_cap, cell_w), font=f_cap, fill=col)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".jpg", ".jpeg"):
        sheet.save(out, quality=90)
    else:
        sheet.save(out)


def render_markdown(report: Dict[str, Any], sheet_path: Optional[Path]) -> str:
    s = report["summary"]
    labels = [p["label"] for p in report["passes"]]
    by = {(c["shot"], c["pass"]): c for c in report["cells"]}
    L = ["# %s report" % TOOL, "",
         "Passes: " + " -> ".join("%s (%d images)" % (p["label"], p["images"]) for p in report["passes"]) + "  ",
         "Baseline: %s. Shots: %d. Flags: %d (missing %d, guarded shots changed %d, no visible change %d, "
         "size mismatch %d)" % (report["baseline"], s["shots"], s["flags"], s["missing"], s["guard_changed"],
                                s["no_visible_change"], s["size_mismatch"]), ""]
    if sheet_path:
        L += ["Contact sheet: %s" % sheet_path, ""]
    L += ["Scores are vs the previous pass: changed-pixel % / SSIM. Later passes also list the score vs the baseline.", ""]
    L.append("| Shot | " + " | ".join(labels) + " |")
    L.append("|---|" + "---|" * len(labels))
    for shot in report["shots"]:
        row = []
        for lab in labels:
            c = by[(shot, lab)]
            if c.get("missing"):
                row.append("missing")
                continue
            v = c.get("vs_prev")
            b = c.get("vs_baseline")
            if not v:
                txt = "-" if not b else "%.2f%% / %s (vs %s)" % (b["diff_pct"] or 0, b["ssim"], b["against"])
            else:
                txt = "%.2f%% / %s" % (v["diff_pct"] or 0, v["ssim"])
                if b and b is not v and b["against"] != v["against"]:
                    txt += "; vs %s %.2f%% / %s" % (b["against"], b["diff_pct"] or 0, b["ssim"])
            row.append(txt)
        L.append("| %s | %s |" % (shot, " | ".join(row)))
    L += ["", "## Flags", ""]
    if not report["flags"]:
        L.append("None.")
    for f in report["flags"]:
        L.append("- [%s] %s / %s: %s" % (f["kind"], f["shot"], f["pass"], f["message"]))
    return "\n".join(L) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog=TOOL, description="Labeled contact sheet across graphics passes with diff scores.")
    ap.add_argument("--pass", dest="passes", action="append", metavar="LABEL=DIR",
                    help="a pass, in order (repeat)")
    ap.add_argument("--baseline", help="pass label used as baseline (default: first)")
    ap.add_argument("--include", help="regex: only shots whose name matches")
    ap.add_argument("--exclude", help="regex: skip shots whose name matches")
    ap.add_argument("--keys", choices=["union", "common"], default="union")
    ap.add_argument("--rows", choices=["passes", "shots"], default="passes",
                    help="passes = one row per pass (like the faces sheet); shots = one row per shot")
    ap.add_argument("--cell-width", type=int, default=320)
    ap.add_argument("--title")
    ap.add_argument("--tolerance", type=int, default=8, help="per-channel delta counted as changed (default 8)")
    ap.add_argument("--guard", action="append", help="glob/regex of shots that must stay unchanged (repeat)")
    ap.add_argument("--stable-diff", type=float, default=0.5, help="guard: max changed-pixel %% (default 0.5)")
    ap.add_argument("--stable-ssim", type=float, default=0.99, help="guard: min SSIM (default 0.99)")
    ap.add_argument("--expect-change", action="append", help="pass label that must differ from the previous pass")
    ap.add_argument("--change-diff", type=float, default=0.05, help="expect-change: min changed-pixel %% (default 0.05)")
    ap.add_argument("--fail-on-missing", action="store_true")
    ap.add_argument("--sheet", help="output contact sheet (.png/.jpg)")
    ap.add_argument("--json-out")
    ap.add_argument("--md-out")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--version", action="version", version="%s %s" % (TOOL, VERSION))
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code not in (0, None) else 0
    if shot_diff is None:
        print("%s: environment: %s" % (TOOL, _IMPORT_ERR), file=sys.stderr)
        return 3
    try:
        if not a.passes:
            raise InputError("give at least one --pass LABEL=DIR")
        if a.cell_width < 32 or a.cell_width > 4096:
            raise InputError("--cell-width must be between 32 and 4096")
        for rx in (a.include, a.exclude):
            if rx:
                try:
                    re.compile(rx)
                except re.error as e:
                    raise InputError("bad regex %r: %s" % (rx, e))
        passes = [parse_pass(s) for s in a.passes]
        report = build(passes, include=a.include, exclude=a.exclude, baseline=a.baseline, tolerance=a.tolerance,
                       keys_mode=a.keys, guard=a.guard, stable_diff=a.stable_diff, stable_ssim=a.stable_ssim,
                       expect_change=a.expect_change, change_diff=a.change_diff, rows=a.rows)
        sheet = Path(a.sheet) if a.sheet else None
        if sheet:
            render_sheet(report, sheet, cell_w=a.cell_width, title=a.title)
        md = render_markdown(report, sheet)
        if a.md_out:
            Path(a.md_out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.md_out).write_text(md, encoding="utf-8")
        if a.json_out:
            Path(a.json_out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.json_out).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except InputError as e:
        print("%s: error: %s" % (TOOL, e), file=sys.stderr)
        return 2
    except OSError as e:
        print("%s: cannot read/write: %s" % (TOOL, e), file=sys.stderr)
        return 3
    if not a.quiet:
        print(md)
    s = report["summary"]
    if s["guard_changed"] or s["no_visible_change"] or (a.fail_on_missing and s["missing"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
