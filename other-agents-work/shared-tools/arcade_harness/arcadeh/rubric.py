"""The spec's 5-item vision rubric (section 3.5), evaluated on a frames.json capture.

Every item has a cheap programmatic metric (always run; deterministic) and, when a vision backend is given,
model verdicts on up to `runs` independent asks. Default policy 'both': an item passes when its metric passes
and (if a model was asked) the model majority agrees. V4 is script-only by design.

V1 tell readability  - first frame where the tell is visible vs the known tell tick: within +/-2 sampled frames in >= 8/10.
V2 HUD legibility    - glyph height + WCAG contrast at 1x and phone-size; with a model: exact transcription >= 95 %.
V3 juice / hit-stop  - frame-difference energy at impact (current juice A vs no-juice B) + held hit-stop frames;
                       with a model: position-swapped A/B preference, consistent in >= 2 of 3.
V4 colour + contrast - tell vs background contrast under normal / protan / deutan simulation >= floor.
V5 clutter           - salient distractor blobs on screen while a tell is active < cap (default 3).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw

from . import FRAMES_SCHEMA
from .render import contrast_ratio, font, simulate_cvd

DEFAULTS: Dict[str, Any] = {
    "v1_tolerance_frames": 2, "v1_pass_episodes": 8, "v1_of_episodes": 10, "v1_min_px": 60, "change_level": 40,
    "v2_min_glyph_px": {"1.0": 8, "phone": 5}, "v2_min_contrast": 4.5, "v2_min_accuracy": 0.95,
    "v3_min_energy": 1.0, "v3_min_ratio_vs_b": 1.5, "v3_min_prefer": 2,
    "v4_floor": 3.0,
    "v5_cap": 3, "v5_min_area": 9, "v5_salience": 60,
    "runs": 3, "policy": "both",
}
ITEMS = ["V1", "V2", "V3", "V4", "V5"]
NAMES = {"V1": "Tell readability", "V2": "HUD legibility", "V3": "Juice / hit-stop", "V4": "Colour and contrast (CVD)", "V5": "Clutter"}


class RubricInputError(Exception):
    """frames.json missing or malformed (CLI exit 2)."""


def load_index(path: Path) -> Tuple[Dict[str, Any], Path]:
    path = Path(path)
    if path.is_dir():
        path = path / "frames.json"
    if not path.is_file():
        raise RubricInputError(f"no frames.json at {path}")
    try:
        idx = json.loads(path.read_text())
    except ValueError as e:
        raise RubricInputError(f"frames.json is not JSON: {e}")
    if not isinstance(idx, dict) or idx.get("schema") != FRAMES_SCHEMA:
        raise RubricInputError(f"frames.json schema must be {FRAMES_SCHEMA!r}")
    for k in ("tell_strips", "hud", "impact"):
        if k not in idx:
            raise RubricInputError(f"frames.json missing {k!r}")
    return idx, path.parent


class Frames:
    def __init__(self, root: Path, idx: Dict[str, Any]) -> None:
        self.root, self.idx = root, idx
        self._cache: Dict[str, np.ndarray] = {}

    def img(self, rel: str) -> Image.Image:
        p = self.root / rel
        if not p.is_file():
            raise RubricInputError(f"missing frame {rel}")
        return Image.open(p).convert("RGB")

    def arr(self, rel: str) -> np.ndarray:
        if rel not in self._cache:
            self._cache[rel] = np.asarray(self.img(rel), dtype=np.int16)
        return self._cache[rel]

    def keep_mask(self, shape, extra: Optional[List[List[int]]] = None, scale: float = 1.0) -> np.ndarray:
        m = np.ones(shape[:2], dtype=bool)
        for x0, y0, x1, y1 in list(self.idx.get("hud_regions", [])) + list(self.idx.get("ignore_regions", [])) + list(extra or []):
            m[max(0, int(y0 * scale)):max(0, int(y1 * scale)), max(0, int(x0 * scale)):max(0, int(x1 * scale))] = False
        return m


def _changed(a: np.ndarray, b: np.ndarray, level: int) -> np.ndarray:
    return np.abs(a - b).max(axis=2) > level


def _label(mask: np.ndarray) -> Tuple[np.ndarray, int]:
    try:
        from scipy import ndimage
        lab, n = ndimage.label(mask)
        return lab, int(n)
    except ImportError:  # small BFS fallback
        lab = np.zeros(mask.shape, dtype=np.int32)
        n = 0
        h, w = mask.shape
        for y in range(h):
            for x in range(w):
                if mask[y, x] and not lab[y, x]:
                    n += 1
                    stack = [(y, x)]
                    lab[y, x] = n
                    while stack:
                        cy, cx = stack.pop()
                        for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                                lab[ny, nx] = n
                                stack.append((ny, nx))
        return lab, n


def _strip_image(fr: Frames, files: List[str], labels: bool = True) -> Image.Image:
    ims = [fr.img(f) for f in files]
    w, h = ims[0].size
    sheet = Image.new("RGB", (len(ims) * (w + 6), h + 22), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        sheet.paste(im, (i * (w + 6), 22))
        if labels:
            d.text((i * (w + 6) + 4, 2), f"frame {i}", fill=(255, 255, 255), font=font(16))
    return sheet


# ------------------------------------------------------------------------------------------------ items
def v1(fr: Frames, cfg: Dict[str, Any], vision=None) -> Dict[str, Any]:
    eps = []
    for s in fr.idx["tell_strips"][: cfg["v1_of_episodes"]]:
        arrs = [fr.arr(f) for f in s["files"]]
        keep = fr.keep_mask(arrs[0].shape)
        diffs = [int((_changed(arrs[k], arrs[k - 1], cfg["change_level"]) & keep).sum()) for k in range(1, len(arrs))]
        noise = min(diffs) if diffs else 0
        thresh = max(cfg["v1_min_px"], 4 * noise)
        det = next((k for k in range(1, len(arrs)) if diffs[k - 1] > thresh), None)
        ok = det is not None and abs(det - s["truth_index"]) <= cfg["v1_tolerance_frames"]
        eps.append({"episode": s["episode"], "kind": s.get("kind"), "truth_index": s["truth_index"], "detected": det,
                    "pass": ok, "changed_px": diffs, "threshold_px": thresh})
    n_ok = sum(e["pass"] for e in eps)
    need = min(cfg["v1_pass_episodes"], len(eps)) if len(eps) < cfg["v1_of_episodes"] else cfg["v1_pass_episodes"]
    res: Dict[str, Any] = {"metric_pass": bool(eps) and n_ok >= need, "metric": {"episodes": len(eps), "pass_episodes": n_ok,
                           "need": need, "detail": eps}}
    if vision is not None:
        verdicts = []
        for s, e in list(zip(fr.idx["tell_strips"], eps))[: cfg["runs"]]:
            prompt = ("These are 7 consecutive paused frames (frame 0 to frame 6, left to right) from a small 2D arcade game. "
                      "A threat (arrow or ring) moves toward the grey core. In which frame does it FIRST look like an attack is "
                      'coming? Reply {"first_attack_frame": <0-6 or null>}.')
            r = vision.ask("V1", prompt, [_strip_image(fr, s["files"])], {"detected": e["detected"], "truth": s["truth_index"]})
            if r is None:
                continue
            got = r.get("first_attack_frame")
            ok = isinstance(got, int) and abs(got - s["truth_index"]) <= cfg["v1_tolerance_frames"]
            verdicts.append({"episode": s["episode"], "answer": got, "pass": ok})
        res["model"] = _majority(verdicts)
    return res


def _text_metrics(a: np.ndarray, box: List[int]) -> Dict[str, Any]:
    x0, y0, x1, y1 = box
    crop = a[y0:y1, x0:x1].astype(np.float64)
    if crop.size == 0:
        return {"glyph_px": 0, "contrast": 1.0}
    c = crop / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lum = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
    bg = float(np.median(lum))
    ink = np.abs(lum - bg) > 0.15
    if not ink.any():
        return {"glyph_px": 0, "contrast": 1.0}
    rows = np.where(ink.any(axis=1))[0]
    runs, start, prev = [], rows[0], rows[0]
    for r in rows[1:]:
        if r != prev + 1:
            runs.append(prev - start + 1)
            start = r
        prev = r
    runs.append(prev - start + 1)
    fg = float(np.percentile(lum[ink], 90 if lum[ink].mean() > bg else 10))
    hi, lo = max(fg, bg), min(fg, bg)
    return {"glyph_px": int(max(runs)), "contrast": round((hi + 0.05) / (lo + 0.05), 2)}


def same_reading(got: Any, truth: Any) -> bool:
    """Exact transcription, ignoring only zero-padding of numbers ("00.0" == "0.0", "000150" == "150")."""
    g, t = str(got if got is not None else "").strip().upper(), str(truth).strip().upper()
    if g == t:
        return True
    try:
        return float(g) == float(t)
    except ValueError:
        return False


def v2(fr: Frames, cfg: Dict[str, Any], vision=None) -> Dict[str, Any]:
    rows = []
    for hd in fr.idx["hud"]:
        m = _text_metrics(fr.arr(hd["file"]), hd["text_box"])
        key = "1.0" if float(hd.get("scale", 1.0)) >= 0.999 else "phone"
        need = cfg["v2_min_glyph_px"][key]
        ok = m["glyph_px"] >= need and m["contrast"] >= cfg["v2_min_contrast"]
        rows.append({"file": hd["file"], "scale": hd.get("scale", 1.0), **m, "min_glyph_px": need, "legible": ok})
    res: Dict[str, Any] = {"metric_pass": bool(rows) and all(r["legible"] for r in rows), "metric": {"variants": rows}}
    if vision is not None:
        verdicts, fields_ok, fields_n = [], 0, 0
        hud = fr.idx["hud"]
        for i in range(min(cfg["runs"], max(1, len(hud)) * 2)):
            hd, row = hud[i % len(hud)], rows[i % len(hud)]
            fields = fr.idx.get("hud_fields") or {"score": "the digits after SCORE", "timer": "the number after T", "hp": "the value after HP, like 3/3"}
            prompt = ("Read the HUD of this arcade game screen exactly as printed. Reply with one JSON object with these keys: "
                      + "; ".join(f'"{k}": {v}' for k, v in fields.items() if k in hd["truth"]) + ".")
            r = vision.ask("V2", prompt, [fr.img(hd["file"])], {"truth": hd["truth"], "legible": row["legible"]})
            if r is None:
                continue
            match = {k: same_reading(r.get(k, ""), v) for k, v in hd["truth"].items()}
            fields_ok += sum(match.values())
            fields_n += len(match)
            verdicts.append({"file": hd["file"], "answer": {k: r.get(k) for k in hd["truth"]}, "match": match, "pass": all(match.values())})
        acc = round(fields_ok / fields_n, 4) if fields_n else None
        res["model"] = {**_majority(verdicts), "accuracy": acc,
                        "pass": None if acc is None else acc >= cfg["v2_min_accuracy"]}
    return res


def _energy(arrs: List[np.ndarray], keep: np.ndarray) -> List[float]:
    out = []
    for k in range(1, len(arrs)):
        d = np.abs(arrs[k] - arrs[k - 1]).astype(np.float64).mean(axis=2)
        out.append(round(float(d[keep].mean()), 4))
    return out


def v3(fr: Frames, cfg: Dict[str, Any], vision=None) -> Dict[str, Any]:
    imp = fr.idx.get("impact") or {}
    if "A" not in imp:
        return {"metric_pass": False, "metric": {"error": "no impact strip captured"}}
    out: Dict[str, Any] = {}
    for var in ("A", "B"):
        if var not in imp:
            continue
        arrs = [fr.arr(f) for f in imp[var]["files"]]
        keep = np.ones(arrs[0].shape[:2], dtype=bool)
        for x0, y0, x1, y1 in fr.idx.get("hud_regions", []):
            keep[y0:y1, x0:x1] = False
        e = _energy(arrs, keep)
        i = imp[var]["impact_index"]
        held = 0
        for v in e[i:]:
            if v < 0.05:
                held += 1
            else:
                break
        out[var] = {"energy": e, "impact_energy": e[i - 1] if i - 1 < len(e) else 0.0, "held_frames": held,
                    "declared_hitstop": imp[var].get("hitstop_frames", 0)}
    a, b = out["A"], out.get("B")
    ratio = round(a["impact_energy"] / max(1e-6, b["impact_energy"]), 3) if b else None
    hs_ok = a["declared_hitstop"] == 0 or a["held_frames"] >= min(2, a["declared_hitstop"])
    ok = a["impact_energy"] >= cfg["v3_min_energy"] and (ratio is None or ratio >= cfg["v3_min_ratio_vs_b"]) and hs_ok
    res: Dict[str, Any] = {"metric_pass": ok, "metric": {**out, "ratio_a_over_b": ratio, "hitstop_ok": hs_ok}}
    if vision is not None and b:
        verdicts = []
        for run in range(cfg["runs"]):
            a_side = "left" if run % 2 == 0 else "right"       # position swap
            sa, sb = _strip_image(fr, imp["A"]["files"][:7], False), _strip_image(fr, imp["B"]["files"][:7], False)
            pair = Image.new("RGB", (sa.width, sa.height * 2 + 30), (0, 0, 0))
            first, second = (sa, sb) if a_side == "left" else (sb, sa)
            pair.paste(first, (0, 20))
            pair.paste(second, (0, sa.height + 30))
            d = ImageDraw.Draw(pair)
            d.text((4, 2), "LEFT (top row)", fill=(255, 255, 255), font=font(14))
            d.text((4, sa.height + 12), "RIGHT (bottom row)", fill=(255, 255, 255), font=font(14))
            prompt = ("Two feedback variants of the same parry impact in a 2D arcade game, each a strip of paused frames. "
                      "Which variant makes the successful hit read more clearly and feel punchier? "
                      'The top row is called "left", the bottom row "right". Reply {"prefer": "left"|"right"}.')
            r = vision.ask("V3", prompt, [pair], {"a_side": a_side, "metric_pass": ok})
            if r is None:
                continue
            verdicts.append({"run": run, "a_side": a_side, "answer": r.get("prefer"), "pass": r.get("prefer") == a_side})
        m = _majority(verdicts)
        # consistent preference, and not just position bias: A must win from both sides when both were shown
        sides_won = {v["a_side"] for v in verdicts if v["pass"]}
        sides_shown = {v["a_side"] for v in verdicts}
        m["pass"] = (sum(v["pass"] for v in verdicts) >= cfg["v3_min_prefer"] and sides_won == sides_shown) if verdicts else None
        m["position_bias"] = bool(verdicts) and len({v["answer"] for v in verdicts}) == 1 and len(sides_shown) > 1
        res["model"] = m
    return res


def v4(fr: Frames, cfg: Dict[str, Any], vision=None) -> Dict[str, Any]:
    rows = []
    for s in fr.idx["tell_strips"]:
        a0, a1 = fr.arr(s["files"][0]), fr.arr(s["files"][-1])
        keep = fr.keep_mask(a0.shape)
        box = (s.get("tell_boxes") or [None])[-1]
        if box:
            bm = np.zeros(keep.shape, dtype=bool)
            bm[max(0, box[1]):max(0, box[3]), max(0, box[0]):max(0, box[2])] = True
            keep &= bm
        mask = _changed(a1, a0, 20) & keep
        if mask.sum() < 4:
            rows.append({"episode": s["episode"], "min_ratio": 1.0, "note": "tell not visible"})
            continue
        tell = tuple(int(x) for x in np.median(a1[mask], axis=0))
        bg = tuple(int(x) for x in np.median(a0[mask], axis=0))
        ratios = {k: round(contrast_ratio(simulate_cvd(tell, k), simulate_cvd(bg, k)), 2) for k in ("normal", "protan", "deutan")}
        rows.append({"episode": s["episode"], "kind": s.get("kind"), "tell_rgb": tell, "bg_rgb": bg, "ratios": ratios,
                     "min_ratio": min(ratios.values())})
    worst = min((r["min_ratio"] for r in rows), default=1.0)
    return {"metric_pass": bool(rows) and worst >= cfg["v4_floor"], "metric": {"floor": cfg["v4_floor"], "worst_ratio": worst, "detail": rows},
            "script_only": True}


def v5(fr: Frames, cfg: Dict[str, Any], vision=None) -> Dict[str, Any]:
    rows = []
    for s in fr.idx["tell_strips"]:
        k = min(len(s["files"]) - 1, s["truth_index"] + 1)
        a = fr.arr(s["files"][k])
        box = (s.get("tell_boxes") or [None] * len(s["files"]))[k]
        keep = fr.keep_mask(a.shape, [box] if box else None)
        bgc = np.median(a.reshape(-1, 3), axis=0)
        sal = (np.abs(a - bgc).max(axis=2) > cfg["v5_salience"]) & keep
        lab, n = _label(sal)
        sizes = np.bincount(lab.ravel())[1:] if n else np.array([])
        big = [j + 1 for j, sz in enumerate(sizes) if sz >= cfg["v5_min_area"]]
        if not box:     # no tell box from the capture: drop blobs that changed since the pre-tell frame (the tell itself)
            tmask = _changed(a, fr.arr(s["files"][0]), 20)
            big = [j for j in big if tmask[lab == j].mean() < 0.3]
        count = len(big)
        rows.append({"episode": s["episode"], "file": s["files"][k], "distractors": count})
    worst = max((r["distractors"] for r in rows), default=0)
    res: Dict[str, Any] = {"metric_pass": bool(rows) and worst < cfg["v5_cap"], "metric": {"cap": cfg["v5_cap"], "max_distractors": worst, "detail": rows}}
    if vision is not None and rows:
        r0 = max(rows, key=lambda r: r["distractors"])
        prompt = ("This is a paused frame from a 2D arcade game while an attack tell is on screen. Count the DISTRACTORS: "
                  "salient objects that are NOT the incoming attack (arrow/ring), NOT the grey core in the middle and NOT the HUD bars. "
                  'Reply {"distractors": <int>}.')
        r = vision.ask("V5", prompt, [fr.img(r0["file"])], {"count": r0["distractors"]})
        verdicts = [] if r is None else [{"file": r0["file"], "answer": r.get("distractors"),
                                          "pass": isinstance(r.get("distractors"), int) and r["distractors"] < cfg["v5_cap"]}]
        res["model"] = _majority(verdicts)
    return res


def _majority(verdicts: List[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(verdicts)
    k = sum(1 for v in verdicts if v.get("pass"))
    return {"asks": n, "pass_votes": k, "pass": (k * 2 > n) if n else None, "verdicts": verdicts}


FUNCS = {"V1": v1, "V2": v2, "V3": v3, "V4": v4, "V5": v5}


def evaluate(frames_path: Path, vision=None, cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    cfg = {**DEFAULTS, **(cfg or {})}
    idx, root = load_index(frames_path)
    fr = Frames(root, idx)
    items: Dict[str, Any] = {}
    for it in ITEMS:
        r = FUNCS[it](fr, cfg, vision if it != "V4" else None)
        model = r.get("model")
        model_pass = None if not model else model.get("pass")
        if cfg["policy"] == "both" and model_pass is not None:
            r["pass"] = bool(r["metric_pass"]) and bool(model_pass)
        else:
            r["pass"] = bool(r["metric_pass"])
        r["disagreement"] = model_pass is not None and bool(model_pass) != bool(r["metric_pass"])
        r["name"] = NAMES[it]
        items[it] = r
    passed = sum(1 for it in ITEMS if items[it]["pass"])
    return {"items": items, "passed": passed, "of": len(ITEMS), "gate_pass": passed >= 4 and items["V4"]["pass"],
            "runs": cfg["runs"], "policy": cfg["policy"], "vision": vision.public() if vision is not None else {"backend": "offline"},
            "frames": str(Path(frames_path))}
