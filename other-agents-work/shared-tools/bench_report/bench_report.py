#!/usr/bin/env python3
"""bench_report: compare two Godot BENCH logs and flag frame-time / p95 regressions.

Compares runs per scene and quality tier (plus a mode/variant such as crowd_on or
out_off).  Reuses ``godot_headless.parse_markers`` for BENCH line decoding.  Never
launches Godot.  Python 3.9+, standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

_TOOLS_ROOT = Path(__file__).resolve().parent.parent
_GH = str(_TOOLS_ROOT / "godot_headless")
if _GH not in sys.path:
    sys.path.insert(0, _GH)

from godot_headless import GodotToolError, parse_markers  # noqa: E402

PROG = "bench_report"
DEFAULT_PERCENT = 5.0
QUALITY_ORDER = ("low", "medium", "high", "ultra", "lowend", "performance", "quality")
QUALITY_ALIASES = {
    "low": "low",
    "med": "medium",
    "medium": "medium",
    "mid": "medium",
    "high": "high",
    "ultra": "ultra",
    "lowend": "low",
    "low-end": "low",
    "performance": "performance",
    "quality": "quality",
}
# Tokens that name a mode/flag rather than a scene or quality tier.
VARIANT_EXACT = {
    "hero", "nohero", "crowd_on", "crowd_off", "out_on", "out_off",
    "npc_on", "npc_off", "on", "off",
}
SKIP_POS_TOKENS = {
    "start", "end", "load", "done", "ok", "fail", "begin", "finish",
}
AVG_KEYS = ("avg_ms", "mean_ms", "avg", "mean", "frametime_ms", "frame_ms", "frametime")
P95_KEYS = ("p95_ms", "p95", "p95ms")
# Positional tokens that are clearly not scene names (times, bare numbers, flags).
_TIME_TOKEN = re.compile(r"^\d{1,2}:\d{2}(?::\d{2})?$")
_NUM_TOKEN = re.compile(r"^[+-]?\d+(?:\.\d+)?$")
_ROUND_LINE = re.compile(r"^round\s+(\d+)\b", re.I)
_ROUND_TOKEN = re.compile(r"^r(\d+)$", re.I)
_MS_SUFFIX = re.compile(r"ms$", re.I)


class BenchReportError(Exception):
    """Base class; ``exit_code`` is used by the CLI."""

    exit_code = 2


class InputError(BenchReportError):
    exit_code = 2


@dataclass
class Sample:
    scene: str
    quality: str
    variant: str
    avg_ms: Optional[float]
    p95_ms: Optional[float]
    extras: Dict[str, Any] = field(default_factory=dict)
    line: str = ""
    round: Optional[int] = None
    marker: str = "BENCH"


@dataclass
class Issue:
    side: str
    message: str
    line: str = ""


@dataclass
class Aggregated:
    scene: str
    quality: str
    variant: str
    n: int
    avg_ms: Optional[float]
    p95_ms: Optional[float]
    extras: Dict[str, Any] = field(default_factory=dict)

    @property
    def key(self) -> Tuple[str, str, str]:
        return (self.scene, self.quality, self.variant)


@dataclass
class MetricDelta:
    metric: str
    baseline: Optional[float]
    candidate: Optional[float]
    delta_ms: Optional[float]
    delta_pct: Optional[float]
    status: str  # regression | improvement | ok | incomplete


@dataclass
class PairResult:
    scene: str
    quality: str
    variant: str
    n_baseline: int
    n_candidate: int
    metrics: Dict[str, MetricDelta]
    status: str  # regression | improvement | ok | incomplete


@dataclass
class RunExtract:
    path: str
    label: str
    samples: List[Sample]
    aggregated: Dict[Tuple[str, str, str], Aggregated]
    issues: List[Issue]


def parse_ms(value: Any) -> Optional[float]:
    """Parse a milliseconds value from a number or a token like ``126.4ms``."""
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        if value != value:  # NaN
            return None
        return float(value)
    s = str(value).strip().replace(",", "")
    s = _MS_SUFFIX.sub("", s).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _first_ms(src: Dict[str, Any], keys: Sequence[str]) -> Optional[float]:
    for k in keys:
        if k in src:
            v = parse_ms(src[k])
            if v is not None:
                return v
    return None


def _looks_like_metrics(d: Dict[str, Any]) -> bool:
    return _first_ms(d, AVG_KEYS) is not None or _first_ms(d, P95_KEYS) is not None


def _norm_quality(token: str) -> Optional[str]:
    t = token.strip().lower()
    return QUALITY_ALIASES.get(t)


def _is_variant_token(token: str) -> bool:
    t = token.strip().lower()
    if t in VARIANT_EXACT:
        return True
    if t.endswith("_on") or t.endswith("_off"):
        return True
    return False


def _is_noise_token(token: str) -> bool:
    t = token.strip().lower()
    if not t or t in SKIP_POS_TOKENS:
        return True
    if _TIME_TOKEN.match(t) or _NUM_TOKEN.match(t):
        return True
    return False


def _variant_from_json(obj: Dict[str, Any]) -> str:
    parts: List[str] = []
    if "cast" in obj:
        parts.append(f"cast={obj['cast']}")
    if "hero" in obj:
        hv = obj["hero"]
        if isinstance(hv, bool):
            parts.append("hero" if hv else "nohero")
        else:
            parts.append(f"hero={hv}")
    for key in ("crowd", "outskirts", "out", "mode", "flag", "variant"):
        if key in obj and obj[key] is not None:
            parts.append(f"{key}={obj[key]}")
    return ",".join(parts)


def _samples_from_metric_dict(
    d: Dict[str, Any],
    *,
    scene: str,
    quality: str,
    variant: str,
    line: str,
    marker: str,
    rnd: Optional[int],
    extras: Optional[Dict[str, Any]] = None,
) -> Sample:
    extra = dict(extras or {})
    for k in ("draws", "draw_calls", "walkers", "fps", "objects", "triangles", "renderer", "size"):
        if k in d and k not in extra:
            extra[k] = d[k]
    return Sample(
        scene=scene or "default",
        quality=quality,
        variant=variant,
        avg_ms=_first_ms(d, AVG_KEYS),
        p95_ms=_first_ms(d, P95_KEYS),
        extras=extra,
        line=line,
        round=rnd,
        marker=marker,
    )


def _samples_from_json(
    obj: Any,
    *,
    line: str,
    marker: str,
    rnd: Optional[int],
    quality_hint: str = "",
    variant_hint: str = "",
    scene_hint: str = "",
) -> List[Sample]:
    if not isinstance(obj, dict):
        return []
    quality = quality_hint
    if not quality and obj.get("quality") is not None:
        q = _norm_quality(str(obj["quality"]))
        quality = q if q is not None else str(obj["quality"]).strip().lower()
    variant = variant_hint or _variant_from_json(obj)
    scene = scene_hint or (str(obj["scene"]).strip() if obj.get("scene") else "")

    result = obj.get("result")
    samples: List[Sample] = []
    if isinstance(result, dict):
        # Nested day/night (or similar) phases become scenes, optionally prefixed.
        phases = [(k, v) for k, v in result.items() if isinstance(v, dict) and _looks_like_metrics(v)]
        if phases:
            for name, payload in phases:
                sc = f"{scene}/{name}" if scene else str(name)
                samples.append(
                    _samples_from_metric_dict(
                        payload, scene=sc, quality=quality, variant=variant,
                        line=line, marker=marker, rnd=rnd, extras=obj if not scene else {},
                    )
                )
            return samples
        if _looks_like_metrics(result):
            return [_samples_from_metric_dict(
                result, scene=scene or "default", quality=quality, variant=variant,
                line=line, marker=marker, rnd=rnd, extras=obj,
            )]

    if _looks_like_metrics(obj):
        return [_samples_from_metric_dict(
            obj, scene=scene or "default", quality=quality, variant=variant,
            line=line, marker=marker, rnd=rnd,
        )]
    return []


def _positional_tokens(rest: str) -> List[str]:
    """Tokens on a BENCH line that are not key=value (scene, quality, mode)."""
    out: List[str] = []
    for tok in rest.split():
        if "=" in tok:
            continue
        if tok.startswith("{") or tok.endswith("}"):
            continue
        out.append(tok)
    return out


def _classify_tokens(tokens: Sequence[str]) -> Tuple[str, str, str, Optional[int]]:
    """Return (scene, quality, variant, round) from positional tokens."""
    quality = ""
    variants: List[str] = []
    scenes: List[str] = []
    rnd: Optional[int] = None
    for tok in tokens:
        rm = _ROUND_TOKEN.match(tok)
        if rm:
            rnd = int(rm.group(1))
            continue
        if _is_noise_token(tok):
            continue
        q = _norm_quality(tok)
        if q is not None:
            quality = q
            continue
        if _is_variant_token(tok):
            variants.append(tok.strip().lower())
            continue
        scenes.append(tok)
    scene = scenes[-1] if scenes else ""
    # If we swallowed the only name as a variant (unlikely), keep it as scene.
    if not scene and len(variants) == 1 and variants[0] not in VARIANT_EXACT:
        scene = variants.pop()
    variant = ",".join(variants)
    return scene, quality, variant, rnd


def _is_done_marker(marker: str) -> bool:
    return marker.endswith("_DONE") or marker.endswith("_START")


def _record_round_from_line(line: str, current: Optional[int]) -> Optional[int]:
    m = _ROUND_LINE.match(line.strip())
    if m:
        return int(m.group(1))
    return current


def extract_samples(
    text: str,
    markers: Sequence[str] = ("BENCH",),
    *,
    side: str = "log",
) -> Tuple[List[Sample], List[Issue]]:
    """Turn log text into comparable samples.  Never raises on malformed lines."""
    issues: List[Issue] = []
    samples: List[Sample] = []
    try:
        records = parse_markers(text, list(markers))
    except GodotToolError as e:
        raise InputError(str(e)) from e

    rec_by_line: Dict[str, List[Dict[str, Any]]] = {}
    for rec in records:
        rec_by_line.setdefault(str(rec.get("line", "")), []).append(rec)

    current_round: Optional[int] = None
    used: set = set()
    for raw in text.splitlines():
        line = raw.strip()
        current_round = _record_round_from_line(line, current_round)
        recs = rec_by_line.get(line) or rec_by_line.get(raw)
        if not recs:
            continue
        # A raw line may appear more than once; consume records in order.
        rec = None
        for i, candidate in enumerate(recs):
            tag = id(candidate)
            if tag not in used:
                rec = candidate
                used.add(tag)
                break
        if rec is None:
            continue
        marker = str(rec.get("marker", "BENCH"))
        if _is_done_marker(marker):
            continue
        fields = dict(rec.get("fields") or {})
        # A start line like ``BENCH r1 cast=2 nohero start ...`` updates round context.
        pos = _positional_tokens(line[len(marker):].strip() if line.startswith(marker) else line)
        scene_t, quality_t, variant_t, rnd_t = _classify_tokens(pos)
        if rnd_t is not None:
            current_round = rnd_t
        rnd = current_round

        if rec.get("json_error"):
            issues.append(Issue(side, f"malformed JSON ({rec['json_error']})", line))
            continue

        if "json" in rec:
            got = _samples_from_json(
                rec["json"], line=line, marker=marker, rnd=rnd,
                quality_hint=quality_t, variant_hint=variant_t, scene_hint=scene_t,
            )
            if got:
                # Fill empty quality/variant/round from tokens/context if JSON omitted them.
                for s in got:
                    if not s.quality and quality_t:
                        s.quality = quality_t
                    if not s.variant and variant_t:
                        s.variant = variant_t
                    if s.round is None:
                        s.round = rnd
                    # Promote JSON hero/cast already handled; keep extras draws etc.
                    if s.avg_ms is None and s.p95_ms is None:
                        issues.append(Issue(side, "JSON object has no avg/p95 frame times", line))
                    else:
                        samples.append(s)
                continue
            # JSON present but no metrics: treat like a non-result line (e.g. metadata).
            continue

        avg = _first_ms(fields, AVG_KEYS)
        p95 = _first_ms(fields, P95_KEYS)
        # Detect unparsable timing tokens (present but not a number).
        bad_num = False
        for key in AVG_KEYS + P95_KEYS:
            if key in fields and parse_ms(fields[key]) is None:
                issues.append(Issue(side, f"unparsable {key}={fields[key]!r}", line))
                bad_num = True
        if bad_num:
            continue
        if avg is None and p95 is None:
            # Start/progress line with no frame times — skip quietly, unless it
            # looks like a result line that's missing its timings.
            if any(k in fields for k in ("draws", "draw_calls", "walkers", "fps")) or scene_t:
                if fields or scene_t:
                    # A named scene (or draw stats) without timings is malformed.
                    if scene_t or any(k in fields for k in ("draws", "draw_calls", "walkers", "fps")):
                        # But start lines often include a scene-like token? Unlikely.
                        # Only flag when result-ish keys exist, or a scene AND no 'start' token.
                        has_start = any(t.lower() == "start" for t in pos)
                        if not has_start and (scene_t or any(k in fields for k in ("draws", "draw_calls", "walkers"))):
                            issues.append(Issue(side, "BENCH line is missing avg/p95 frame times", line))
            continue
        if not scene_t:
            issues.append(Issue(side, "BENCH line has frame times but no scene name", line))
            scene_t = "default"
        extras = {}
        for k, v in fields.items():
            if k not in AVG_KEYS and k not in P95_KEYS:
                extras[k] = v
        samples.append(Sample(
            scene=scene_t, quality=quality_t, variant=variant_t,
            avg_ms=avg, p95_ms=p95, extras=extras, line=line, round=rnd, marker=marker,
        ))
    return samples, issues


def load_log(
    path: Path,
    markers: Sequence[str] = ("BENCH",),
    *,
    side: str = "log",
    label: Optional[str] = None,
    only_round: Optional[int] = None,
) -> RunExtract:
    if not path.is_file():
        raise InputError(f"log file not found: {path}")
    try:
        text = path.read_text(errors="replace")
    except OSError as e:
        raise InputError(f"cannot read {path}: {e}") from e
    if not text.strip():
        raise InputError(f"empty log: {path}")
    samples, issues = extract_samples(text, markers, side=side)
    if only_round is not None:
        samples = [s for s in samples if s.round == only_round]
    if not samples:
        hint = ""
        if issues:
            hint = f" ({len(issues)} malformed line(s); first: {issues[0].message})"
        elif only_round is not None:
            hint = f" (no samples in round {only_round})"
        raise InputError(f"no comparable BENCH samples in {path}{hint}")
    agg = aggregate(samples)
    return RunExtract(
        path=str(path),
        label=label or path.name,
        samples=samples,
        aggregated=agg,
        issues=issues,
    )


def _mean(values: Iterable[Optional[float]]) -> Optional[float]:
    nums = [v for v in values if v is not None]
    if not nums:
        return None
    return sum(nums) / len(nums)


def aggregate(samples: Sequence[Sample]) -> Dict[Tuple[str, str, str], Aggregated]:
    groups: Dict[Tuple[str, str, str], List[Sample]] = {}
    for s in samples:
        groups.setdefault((s.scene, s.quality, s.variant), []).append(s)
    out: Dict[Tuple[str, str, str], Aggregated] = {}
    for key, group in groups.items():
        extras: Dict[str, Any] = {}
        # Average numeric extras when present; otherwise keep the last value.
        extra_keys = set().union(*(g.extras.keys() for g in group))
        for ek in extra_keys:
            vals = [g.extras.get(ek) for g in group if ek in g.extras]
            nums = [parse_ms(v) for v in vals]
            if nums and all(n is not None for n in nums):
                extras[ek] = _mean(nums)
            else:
                extras[ek] = vals[-1]
        out[key] = Aggregated(
            scene=key[0], quality=key[1], variant=key[2],
            n=len(group),
            avg_ms=_mean(s.avg_ms for s in group),
            p95_ms=_mean(s.p95_ms for s in group),
            extras=extras,
        )
    return out


def _pct(delta: float, baseline: float) -> Optional[float]:
    if baseline == 0:
        if delta == 0:
            return 0.0
        return float("inf") if delta > 0 else float("-inf")
    return (delta / baseline) * 100.0


def classify_delta(
    baseline: Optional[float],
    candidate: Optional[float],
    *,
    percent: Optional[float],
    abs_ms: Optional[float],
    combine: str,
) -> Tuple[Optional[float], Optional[float], str]:
    """Return (delta_ms, delta_pct, status) for one metric.  Higher ms is worse."""
    if baseline is None or candidate is None:
        return None, None, "incomplete"
    delta = candidate - baseline
    pct = _pct(delta, baseline)
    checks_reg: List[bool] = []
    checks_imp: List[bool] = []
    if percent is not None:
        # Infinite pct (baseline 0, candidate > 0) counts as meeting any percent threshold.
        checks_reg.append(delta > 0 and (pct is not None) and (pct >= percent or pct == float("inf")))
        checks_imp.append(delta < 0 and (pct is not None) and ((-pct) >= percent or pct == float("-inf")))
    if abs_ms is not None:
        checks_reg.append(delta >= abs_ms)
        checks_imp.append((-delta) >= abs_ms)
    if not checks_reg and not checks_imp:
        status = "ok"
    else:
        use_all = combine == "all"
        is_reg = all(checks_reg) if use_all else any(checks_reg)
        is_imp = all(checks_imp) if use_all else any(checks_imp)
        if is_reg:
            status = "regression"
        elif is_imp:
            status = "improvement"
        else:
            status = "ok"
    return delta, pct, status


def compare_runs(
    baseline: RunExtract,
    candidate: RunExtract,
    *,
    percent: Optional[float] = DEFAULT_PERCENT,
    abs_ms: Optional[float] = None,
    combine: str = "any",
) -> Dict[str, Any]:
    if combine not in ("any", "all"):
        raise InputError("--combine must be 'any' or 'all'")
    pairs: List[PairResult] = []
    base_keys = set(baseline.aggregated)
    cand_keys = set(candidate.aggregated)
    shared = base_keys & cand_keys
    only_base = base_keys - cand_keys
    only_cand = cand_keys - base_keys

    def key_sort(k: Tuple[str, str, str]) -> Tuple:
        scene, quality, variant = k
        try:
            qn = QUALITY_ORDER.index(quality) if quality in QUALITY_ORDER else 50
        except ValueError:
            qn = 50
        if not quality:
            qn = 99
        return (scene.lower(), qn, quality, variant)

    for key in sorted(shared, key=key_sort):
        b = baseline.aggregated[key]
        c = candidate.aggregated[key]
        metrics: Dict[str, MetricDelta] = {}
        for name, bv, cv in (("avg", b.avg_ms, c.avg_ms), ("p95", b.p95_ms, c.p95_ms)):
            delta, pct, status = classify_delta(bv, cv, percent=percent, abs_ms=abs_ms, combine=combine)
            metrics[name] = MetricDelta(
                metric=name, baseline=bv, candidate=cv,
                delta_ms=delta, delta_pct=pct, status=status,
            )
        statuses = [m.status for m in metrics.values()]
        if "regression" in statuses:
            pair_status = "regression"
        elif "improvement" in statuses and all(s in ("improvement", "ok", "incomplete") for s in statuses):
            pair_status = "improvement" if "ok" not in statuses or any(s == "improvement" for s in statuses) else "ok"
            if "improvement" in statuses:
                pair_status = "improvement"
        elif all(s == "incomplete" for s in statuses):
            pair_status = "incomplete"
        else:
            pair_status = "ok"
        pairs.append(PairResult(
            scene=key[0], quality=key[1], variant=key[2],
            n_baseline=b.n, n_candidate=c.n, metrics=metrics, status=pair_status,
        ))

    def pack_missing(keys, source: RunExtract) -> List[Dict[str, Any]]:
        rows = []
        for k in sorted(keys, key=key_sort):
            a = source.aggregated[k]
            rows.append({
                "scene": a.scene, "quality": a.quality, "variant": a.variant,
                "n": a.n, "avg_ms": a.avg_ms, "p95_ms": a.p95_ms,
            })
        return rows

    regressions = [p for p in pairs if p.status == "regression"]
    improvements = [p for p in pairs if p.status == "improvement"]
    oks = [p for p in pairs if p.status == "ok"]
    incompletes = [p for p in pairs if p.status == "incomplete"]
    report = {
        "baseline": {
            "path": baseline.path, "label": baseline.label,
            "samples": len(baseline.samples), "keys": len(baseline.aggregated),
        },
        "candidate": {
            "path": candidate.path, "label": candidate.label,
            "samples": len(candidate.samples), "keys": len(candidate.aggregated),
        },
        "thresholds": {"percent": percent, "abs_ms": abs_ms, "combine": combine},
        "summary": {
            "compared": len(pairs),
            "regressions": len(regressions),
            "improvements": len(improvements),
            "ok": len(oks),
            "incomplete": len(incompletes),
            "missing_from_candidate": len(only_base),
            "missing_from_baseline": len(only_cand),
            "malformed_baseline": sum(1 for i in baseline.issues if i.side in ("baseline", "log") or True and i.side == "baseline"),
            "malformed_candidate": sum(1 for i in candidate.issues if i.side == "candidate"),
            "failed": bool(regressions),
        },
        "comparisons": [_pair_dict(p) for p in pairs],
        "missing_from_candidate": pack_missing(only_base, baseline),
        "missing_from_baseline": pack_missing(only_cand, candidate),
        "issues": [asdict(i) for i in baseline.issues + candidate.issues],
    }
    # Fix malformed counts even if side was "log"
    report["summary"]["malformed_baseline"] = len(baseline.issues)
    report["summary"]["malformed_candidate"] = len(candidate.issues)
    return report


def _pair_dict(p: PairResult) -> Dict[str, Any]:
    def md(m: MetricDelta) -> Dict[str, Any]:
        return {
            "baseline": m.baseline, "candidate": m.candidate,
            "delta_ms": m.delta_ms, "delta_pct": _finite_or_none(m.delta_pct)
            if m.delta_pct is not None and m.delta_pct not in (float("inf"), float("-inf"))
            else m.delta_pct if m.delta_pct is None else ("inf" if m.delta_pct > 0 else "-inf"),
            "status": m.status,
        }

    return {
        "scene": p.scene, "quality": p.quality, "variant": p.variant,
        "n_baseline": p.n_baseline, "n_candidate": p.n_candidate,
        "metrics": {name: md(m) for name, m in p.metrics.items()},
        "status": p.status,
    }


def _finite_or_none(v: Optional[float]) -> Optional[float]:
    return v


def _fmt_ms(v: Optional[float]) -> str:
    if v is None:
        return "—"
    return f"{v:.1f}ms"


def _fmt_pct(v: Optional[float]) -> str:
    if v is None:
        return "—"
    if v == float("inf"):
        return "+∞%"
    if v == float("-inf"):
        return "-∞%"
    sign = "+" if v > 0 else ""
    return f"{sign}{v:.1f}%"


def _fmt_delta(v: Optional[float]) -> str:
    if v is None:
        return "—"
    sign = "+" if v > 0 else ""
    return f"{sign}{v:.1f}ms"


def _label_quality(q: str) -> str:
    return q if q else "—"


def _label_variant(v: str) -> str:
    return v if v else "—"


def _key_label(scene: str, quality: str, variant: str) -> str:
    parts = [scene]
    if quality:
        parts.append(quality)
    if variant:
        parts.append(variant)
    return " / ".join(parts)


def render_markdown(report: Dict[str, Any]) -> str:
    b = report["baseline"]
    c = report["candidate"]
    t = report["thresholds"]
    s = report["summary"]
    thresh_bits = []
    if t["percent"] is not None:
        thresh_bits.append(f"≥ {t['percent']:g}%")
    if t["abs_ms"] is not None:
        thresh_bits.append(f"≥ {t['abs_ms']:g}ms")
    if not thresh_bits:
        thresh_desc = "no thresholds configured (deltas reported, nothing flagged)"
    elif t["combine"] == "all" and len(thresh_bits) > 1:
        thresh_desc = " and ".join(thresh_bits) + " (both required)"
    else:
        thresh_desc = " or ".join(thresh_bits)

    status = "FAIL" if s["failed"] else "PASS"
    lines: List[str] = [
        "# BENCH regression report",
        "",
        f"- Baseline: `{b['path']}`" + (f" ({b['label']})" if b.get("label") and b["label"] != Path(b["path"]).name else ""),
        f"  {b['samples']} sample(s), {b['keys']} scene+tier key(s)",
        f"- Candidate: `{c['path']}`" + (f" ({c['label']})" if c.get("label") and c["label"] != Path(c["path"]).name else ""),
        f"  {c['samples']} sample(s), {c['keys']} scene+tier key(s)",
        f"- Thresholds: avg or p95 slower by {thresh_desc}",
        "",
        "## Summary",
        "",
        f"- Compared: {s['compared']}",
        f"- Regressions: {s['regressions']}",
        f"- Improvements: {s['improvements']}",
        f"- Unchanged (within threshold): {s['ok']}",
        f"- Missing from candidate: {s['missing_from_candidate']}",
        f"- Missing from baseline: {s['missing_from_baseline']}",
        f"- Malformed / skipped: {s['malformed_baseline']} baseline, {s['malformed_candidate']} candidate",
        f"- Status: **{status}**",
    ]
    if s["compared"] == 0:
        lines.append("- Note: no overlapping scene + quality tier (+ variant) keys; nothing to compare.")
    lines.append("")

    def metric_rows(pairs: List[Dict[str, Any]], want: str) -> List[str]:
        rows = []
        for p in pairs:
            for metric in ("avg", "p95"):
                m = p["metrics"][metric]
                if m["status"] != want:
                    continue
                rows.append(
                    f"| {_esc(p['scene'])} | {_esc(_label_quality(p['quality']))} | "
                    f"{_esc(_label_variant(p['variant']))} | {metric} | "
                    f"{_fmt_ms(m['baseline'])} | {_fmt_ms(m['candidate'])} | "
                    f"{_fmt_delta(m['delta_ms'])} | {_fmt_pct(_pct_from_json(m['delta_pct']))} |"
                )
        return rows

    header = "| Scene | Quality | Variant | Metric | Baseline | Candidate | Δ ms | Δ % |"
    sep = "|---|---|---|---|---|---|---|---|"

    regressions = [p for p in report["comparisons"] if p["status"] == "regression"]
    improvements = [p for p in report["comparisons"] if p["status"] == "improvement"]

    lines.append("## Regressions")
    lines.append("")
    reg_rows = metric_rows(regressions, "regression")
    if not reg_rows:
        lines.append("None.")
    else:
        lines.extend([header, sep, *reg_rows])
    lines.append("")

    lines.append("## Improvements")
    lines.append("")
    imp_rows = metric_rows(improvements, "improvement")
    # Also surface improvement metrics that sit on a mixed (regression) row? Skip;
    # mixed rows are already in Regressions. Pure improvement rows only.
    if not imp_rows:
        lines.append("None.")
    else:
        lines.extend([header, sep, *imp_rows])
    lines.append("")

    def missing_section(title: str, rows: List[Dict[str, Any]]) -> None:
        lines.append(f"## {title}")
        lines.append("")
        if not rows:
            lines.append("None.")
        else:
            for r in rows:
                n = f" n={r['n']}" if r.get("n", 1) != 1 else ""
                lines.append(
                    f"- `{_key_label(r['scene'], r['quality'], r['variant'])}`"
                    f"  (avg {_fmt_ms(r['avg_ms'])}, p95 {_fmt_ms(r['p95_ms'])}{n})"
                )
        lines.append("")

    missing_section("Missing from candidate (present only in baseline)", report["missing_from_candidate"])
    missing_section("Missing from baseline (present only in candidate)", report["missing_from_baseline"])

    issues = report.get("issues") or []
    if issues:
        lines.append("## Notes")
        lines.append("")
        for iss in issues:
            snippet = iss["line"].strip()
            if len(snippet) > 120:
                snippet = snippet[:117] + "..."
            extra = f": `{snippet}`" if snippet else ""
            lines.append(f"- {iss['side']}: {iss['message']}{extra}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _pct_from_json(v: Any) -> Optional[float]:
    if v == "inf":
        return float("inf")
    if v == "-inf":
        return float("-inf")
    if v is None:
        return None
    return float(v)


def _esc(s: str) -> str:
    return s.replace("|", "\\|")


def _json_ready(obj: Any) -> Any:
    """Replace inf with strings so json.dumps does not emit non-standard values."""
    if obj is float("inf"):
        return "inf"
    if obj is float("-inf"):
        return "-inf"
    if isinstance(obj, float) and obj != obj:
        return None
    if isinstance(obj, dict):
        return {k: _json_ready(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_json_ready(v) for v in obj]
    return obj


def report_to_json(report: Dict[str, Any]) -> str:
    return json.dumps(_json_ready(report), indent=2) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        prog=PROG,
        description="Compare two Godot BENCH logs per scene and quality tier; "
                    "flag avg and p95 frame-time slowdowns.",
    )
    ap.add_argument("baseline", help="baseline (older / known-good) log file")
    ap.add_argument("candidate", help="candidate (new) log file")
    ap.add_argument("--percent", type=float, default=DEFAULT_PERCENT, metavar="N",
                    help=f"flag a slowdown of ≥ N percent (default {DEFAULT_PERCENT:g}; set 0 to disable)")
    ap.add_argument("--abs-ms", type=float, default=None, metavar="N",
                    help="flag a slowdown of ≥ N milliseconds (unset = not used)")
    ap.add_argument("--combine", choices=("any", "all"), default="any",
                    help="when both thresholds are set: flag if any or all are met (default any)")
    ap.add_argument("--marker", action="append", default=[],
                    help="log marker to extract, e.g. BENCH (repeatable; default BENCH, which also matches BENCH_*)")
    ap.add_argument("--baseline-label", default=None)
    ap.add_argument("--candidate-label", default=None)
    ap.add_argument("--baseline-round", type=int, default=None, metavar="N",
                    help="only use samples from round N in the baseline log")
    ap.add_argument("--candidate-round", type=int, default=None, metavar="N",
                    help="only use samples from round N in the candidate log")
    ap.add_argument("--json", action="store_true", help="write JSON to stdout instead of markdown")
    ap.add_argument("--json-out", default=None, metavar="FILE", help="write JSON report to FILE")
    ap.add_argument("--md-out", default=None, metavar="FILE", help="write markdown report to FILE")
    ap.add_argument("--fail-on-missing", action="store_true",
                    help="exit 1 also when a scene+tier is present in only one run")
    ap.add_argument("--fail-if-no-overlap", action="store_true",
                    help="exit 1 when the two runs share no scene+tier keys")
    args = ap.parse_args(list(sys.argv[1:] if argv is None else argv))

    try:
        percent: Optional[float]
        if args.percent is None or args.percent == 0:
            percent = None
        elif args.percent < 0:
            raise InputError("--percent must be ≥ 0")
        else:
            percent = args.percent
        abs_ms = args.abs_ms
        if abs_ms is not None and abs_ms < 0:
            raise InputError("--abs-ms must be ≥ 0")
        if abs_ms == 0:
            abs_ms = None
        if percent is None and abs_ms is None:
            raise InputError("at least one of --percent or --abs-ms must be > 0")

        markers = args.marker or ["BENCH"]
        baseline = load_log(
            Path(args.baseline), markers, side="baseline",
            label=args.baseline_label, only_round=args.baseline_round,
        )
        candidate = load_log(
            Path(args.candidate), markers, side="candidate",
            label=args.candidate_label, only_round=args.candidate_round,
        )
        report = compare_runs(baseline, candidate, percent=percent, abs_ms=abs_ms, combine=args.combine)
        md = render_markdown(report)
        js = report_to_json(report)
        if args.md_out:
            Path(args.md_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.md_out).write_text(md)
        if args.json_out:
            Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.json_out).write_text(js)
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
        return 1 if failed else 0
    except BenchReportError as ex:
        print(f"{PROG}: error: {ex}", file=sys.stderr)
        return ex.exit_code
    except OSError as ex:
        print(f"{PROG}: I/O error: {ex}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
