"""P0-P5 promotion gates (spec 3.7) -> prioritized findings + exit code.

Severity: 'fail' (the gate does not pass), 'warn' (passes, but look), 'info'.
Exit code: 1 when any P0 or P1 finding is 'fail' (contract broken, skill ladder broken, or a regression vs a
baseline report); with strict=True also any P2/P3 'fail'. P4 (human) never fails the exit code while pending.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional

P1_TARGETS = {"ORACLE": (0.99, 1.0), "PRO": (0.85, 1.0), "HUMAN-ISH": (0.50, 0.80), "NAIVE": (0.0, 0.25),
              "RANDOM": (0.0, 0.05), "SPAMMER": (0.0, 0.05)}
EXPLOIT_GAP = 0.30        # RANDOM/SPAMMER <= HUMAN-ISH - 30 points
P2_CLIFF = 0.25           # no sweep step moves HUMAN-ISH by > 25 points
P2_EXPLOIT = 0.10         # no exploit policy beats HUMAN-ISH by > 10 points
REGRESSION_DROP = 0.10    # vs --baseline: a bot losing > 10 points of win rate is a P1 regression
HUMAN_TARGET = 0.65       # middle of the HUMAN-ISH band, used for P5 suggestions
SEV_ORDER = {"fail": 0, "warn": 1, "info": 2}


def _f(fid: str, gate: str, sev: str, title: str, detail: str = "", suggestion: str = "", **evidence: Any) -> Dict[str, Any]:
    return {"id": fid, "gate": gate, "severity": sev, "title": title, "detail": detail, "suggestion": suggestion, "evidence": evidence}


def p0(contract: Dict[str, Any], ladder: Dict[str, Any]) -> List[Dict[str, Any]]:
    out = []
    det = contract.get("determinism", {})
    if not det.get("in_process_identical", False):
        out.append(_f("P0-determinism", "P0", "fail", "Same seed twice gave different state hashes",
                      "reset + 600 steps twice in one process must give the same state_hash.",
                      "Remove every source of randomness that is not the sim's own seeded RNG (Time, OS, dictionary order).",
                      hashes=det.get("hashes")))
    fp = det.get("fresh_processes")
    if fp is not None and not fp.get("identical", False):
        out.append(_f("P0-fresh-process", "P0", "fail", f"State hash differs across {fp.get('n')} fresh processes",
                      "Replay-identical hash in 3 fresh processes is the P0 bar.", "Look for per-process state (hash seeds, uninitialised vars).",
                      hashes=fp.get("hashes"), errors=fp.get("errors")))
    for e in contract.get("lint", {}).get("errors", []):
        out.append(_f("P0-lint", "P0", "fail", "Lint / manifest problem", e, "Fix the cabinet folder; lint is defence in depth, not a sandbox."))
    for w in contract.get("lint", {}).get("warnings", []):
        out.append(_f("P0-lint-warn", "P0", "warn", "Lint warning", w))
    errs = sum(b["errors"] for b in ladder["bots"].values())
    runs = sum(b["episodes"] for b in ladder["bots"].values())
    if errs:
        samples = sorted({s for b in ladder["bots"].values() for s in b.get("error_samples", [])})[:3]
        out.append(_f("P0-errors", "P0", "fail", f"{errs} of {runs} episodes raised errors", "; ".join(samples),
                      "P0 needs 0 errors across the ladder runs.", errors=errs, runs=runs))
    tos = sum(b.get("timeouts", 0) for b in ladder["bots"].values())
    if tos:
        out.append(_f("P0-timeouts", "P0", "warn", f"{tos} episodes hit the tick cap without finishing",
                      "", "Make sure every episode can end (is_done) for every policy.", timeouts=tos))
    if runs < 500:
        out.append(_f("P0-sample-size", "P0", "info", f"Only {runs} ladder episodes ran (spec P0 bar: 0 errors in 500)",
                      "", "Re-run with more --episodes before promotion.", runs=runs))
    return out


def p1(ladder: Dict[str, Any], baseline: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    out = []
    b = ladder["bots"]
    wr = {k: v["win_rate"] for k, v in b.items()}
    for bot, (lo, hi) in P1_TARGETS.items():
        if bot not in wr:
            continue
        v = wr[bot]
        if v < lo - 1e-9 or v > hi + 1e-9:
            way = "too hard for" if v < lo else "too easy for"
            out.append(_f(f"P1-{bot}", "P1", "fail", f"{bot} win rate {v:.0%} is outside {lo:.0%}-{hi:.0%}",
                          f"The cabinet is {way} the {bot} tier at this tuning.",
                          _p1_hint(bot, v < lo), bot=bot, win_rate=v, target=[lo, hi], ci95=b[bot]["win_ci95"]))
    if "HUMAN-ISH" in wr:
        for ex in ("RANDOM", "SPAMMER"):
            if ex in wr and wr[ex] > wr["HUMAN-ISH"] - EXPLOIT_GAP + 1e-9:
                out.append(_f(f"P1-gap-{ex}", "P1", "fail", f"{ex} is within 30 points of HUMAN-ISH",
                              f"{ex} {wr[ex]:.0%} vs HUMAN-ISH {wr['HUMAN-ISH']:.0%}.", "Punish blind input (whiff lockout, wasted cooldowns).",
                              bot=ex, win_rate=wr[ex]))
    if wr and min(wr.values()) >= 0.95:
        out.append(_f("P1-degenerate-easy", "P1", "fail", "Degenerate difficulty: every bot wins", "", "Tighten windows or add failure pressure."))
    if wr and max(wr.values()) <= 0.05:
        out.append(_f("P1-broken", "P1", "fail", "Broken mechanic: no bot (not even ORACLE) can clear", "", "Check that a perfect input can succeed at all."))
    order = [k for k in ["ORACLE", "PRO", "HUMAN-ISH", "NAIVE"] if k in wr]
    for hi_b, lo_b in zip(order, order[1:]):
        if wr[hi_b] + 0.02 < wr[lo_b]:
            out.append(_f(f"P1-order-{hi_b}-{lo_b}", "P1", "fail", f"Skill ladder inverted: {lo_b} beats {hi_b}",
                          f"{lo_b} {wr[lo_b]:.0%} > {hi_b} {wr[hi_b]:.0%}: skill is not what wins.", "Look for a mechanic that rewards slowness or luck."))
    if "NAIVE" in wr:
        rest = [wr[k] for k in ("RANDOM", "SPAMMER") if k in wr]
        if rest and max(rest) > wr["NAIVE"] + 0.05:
            out.append(_f("P1-order-blind", "P1", "warn", "A blind policy beats NAIVE", f"best blind {max(rest):.0%} vs NAIVE {wr['NAIVE']:.0%}."))
    if baseline:
        for bot, s in (baseline.get("ladder", {}).get("bots") or {}).items():
            if bot in wr and s.get("episodes", 0) >= 50 and b[bot]["episodes"] >= 50 and wr[bot] < s["win_rate"] - REGRESSION_DROP:
                out.append(_f(f"P1-regression-{bot}", "P1", "fail", f"Regression: {bot} win rate fell {s['win_rate']:.0%} -> {wr[bot]:.0%}",
                              "Compared with the --baseline report.", "Diff the tuning / sim change that caused it.",
                              bot=bot, baseline=s["win_rate"], now=wr[bot]))
    return out


def _p1_hint(bot: str, too_hard: bool) -> str:
    if bot in ("RANDOM", "SPAMMER"):
        return "Blind input is winning: add or lengthen the whiff lockout / cooldown cost."
    if bot == "NAIVE":
        return "Late, kind-blind reactions are winning: shorten tells or mix in more tell kinds."
    if bot == "ORACLE":
        return "Perfect play cannot clear: some pulse is impossible (check windows vs hold times)."
    return ("Widen the window / lengthen tells." if too_hard else "Narrow the window / shorten tells.")


def p2(ladder: Dict[str, Any], sweeps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    b = ladder["bots"]
    for sw in sweeps:
        bot = sw["bot"]
        vals = [pt[bot]["win_rate"] for pt in sw["points"]]
        for i in range(1, len(vals)):
            jump = abs(vals[i] - vals[i - 1])
            if jump > P2_CLIFF + 1e-9:
                out.append(_f(f"P2-cliff-{sw['name']}", "P2", "fail",
                              f"Cliff in {sw['name']} sweep: {bot} moves {jump:.0%} between {sw['points'][i-1]['label']} and {sw['points'][i]['label']}",
                              "A small tuning change makes a big difficulty jump.", "Keep the shipped value away from the cliff, or soften the mechanic.",
                              sweep=sw["name"], values=vals))
                break
        if vals and max(vals) - min(vals) < 0.03:
            out.append(_f(f"P2-flat-{sw['name']}", "P2", "info", f"{sw['name']} barely matters to {bot} over {sw['points'][0]['label']}..{sw['points'][-1]['label']}",
                          f"Win rate spans only {100 * (max(vals) - min(vals)):.1f} points ({min(vals):.0%}..{max(vals):.0%}) across the sweep.",
                          "Either the mechanic is not exercised by this tier, or the number is safe to tune for feel.", sweep=sw["name"], values=vals))
        errs = sum(pt[bot].get("errors", 0) for pt in sw["points"])
        if errs:
            out.append(_f(f"P2-sweep-errors-{sw['name']}", "P2", "fail", f"{errs} errors during the {sw['name']} sweep"))
    if "HUMAN-ISH" in b:
        h = b["HUMAN-ISH"]
        for ex in ("RANDOM", "SPAMMER"):
            if ex in b and b[ex]["win_rate"] > h["win_rate"] + P2_EXPLOIT:
                out.append(_f(f"P2-exploit-{ex}", "P2", "fail", f"Exploit: {ex} beats HUMAN-ISH by more than 10 points",
                              bot=ex, win_rate=b[ex]["win_rate"]))
            if ex in b and b[ex]["best_score"] > h["mean_score"]:
                out.append(_f(f"P2-exploit-score-{ex}", "P2", "warn", f"Exploit score: {ex}'s best run ({b[ex]['best_score']}) beats HUMAN-ISH's mean score ({h['mean_score']})",
                              "Score boards could be farmed by mashing.", "Weight score by clears, or cap score from blind inputs.",
                              bot=ex, best=b[ex]["best_score"], human_mean=h["mean_score"]))
        fr = h.get("fail_reasons") or {}
        hits = {k: v for k, v in fr.items() if k.startswith("hit:")}
        if hits:
            top, n = max(hits.items(), key=lambda kv: kv[1])
            share = n / max(1, sum(hits.values()))
            out.append(_f("P2-top-fail", "P2", "info", f"HUMAN-ISH loses most to '{top}' ({share:.0%} of hits)",
                          "Fail-reason histogram: " + ", ".join(f"{k} {v}" for k, v in fr.items()),
                          "If that pulse type is rare in the mix, it is over-punishing.", reasons=fr))
    return out


def p3(rubric: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if rubric is None:
        return [_f("P3-not-run", "P3", "warn", "Vision rubric not run", "", "Run with capture enabled (default) or arcade-test rubric.")]
    out = []
    gate_fail = not rubric["gate_pass"]
    for it, r in rubric["items"].items():
        if not r["pass"]:
            sev = "fail" if (gate_fail or it == "V4") else "warn"
            out.append(_f(f"P3-{it}", "P3", sev, f"{it} {r['name']} failed", _item_detail(it, r), _item_hint(it), item=it))
        if r.get("disagreement"):
            out.append(_f(f"P3-{it}-disagree", "P3", "info", f"{it}: model and pixel metric disagree",
                          "Vision scores are advisory; look at the contact sheet.", item=it))
    v4 = rubric["items"]["V4"]["metric"]
    if v4.get("worst_ratio", 99) < v4.get("floor", 3.0) * 1.33 and rubric["items"]["V4"]["pass"]:
        out.append(_f("P3-V4-margin", "P3", "info", f"Tell contrast passes with a thin margin ({v4['worst_ratio']}:1 vs floor {v4['floor']}:1)",
                      "Worst case is under protan/deutan simulation.", "Brighten the tell colour or darken what is behind it."))
    return out


def _item_detail(it: str, r: Dict[str, Any]) -> str:
    m = r.get("metric", {})
    if it == "V1":
        return f"{m.get('pass_episodes')}/{m.get('episodes')} strips detected within +/-2 frames (need {m.get('need')})."
    if it == "V2":
        return "; ".join(f"x{v['scale']}: glyph {v['glyph_px']}px (min {v['min_glyph_px']}), contrast {v['contrast']}:1" for v in m.get("variants", []))
    if it == "V3":
        return f"impact energy A={m.get('A', {}).get('impact_energy')} B={m.get('B', {}).get('impact_energy')} ratio={m.get('ratio_a_over_b')} hit-stop ok={m.get('hitstop_ok')}"
    if it == "V4":
        return f"worst contrast {m.get('worst_ratio')}:1 (floor {m.get('floor')}:1)"
    if it == "V5":
        return f"max distractors {m.get('max_distractors')} (cap {m.get('cap')})"
    return ""


def _item_hint(it: str) -> str:
    return {"V1": "Make the tell pop on its first frame (no slow fade-in; strong silhouette).",
            "V2": "Bigger HUD glyphs or higher contrast; check the phone-size frame.",
            "V3": "Add a hit flash and 2-4 frames of hit-stop on a successful parry.",
            "V4": "Tell colour must keep contrast under protan/deutan filters; change hue/brightness.",
            "V5": "Fewer ambient sprites while a tell is active (cap 3)."}[it]


def p4(human_path: Optional[Path]) -> Dict[str, Any]:
    if human_path is None or not Path(human_path).is_file():
        return {"status": "pending", "path": str(human_path) if human_path else None,
                "findings": [_f("P4-pending", "P4", "info", "Human check pending",
                                "Issac (or a named reviewer) plays 5 minutes and records Fun yes/no in human.md.",
                                "Write 'Fun: yes' or 'Fun: no' plus a note to reports/<cabinet>/<run_id>/human.md.")]}
    text = Path(human_path).read_text(errors="replace")
    m = re.search(r"fun\s*[:=]\s*(yes|no)", text, re.I)
    if not m:
        return {"status": "pending", "path": str(human_path), "findings": [_f("P4-unreadable", "P4", "warn", "human.md has no 'Fun: yes|no' line")]}
    yes = m.group(1).lower() == "yes"
    return {"status": "pass" if yes else "fail", "path": str(human_path),
            "findings": [] if yes else [_f("P4-not-fun", "P4", "fail", "Human check: not fun", text.strip()[:300])]}


def p5(manifest: Dict[str, Any], ladder: Dict[str, Any], sweeps: List[Dict[str, Any]], run_id: str, seed_set: Dict[str, Any],
       upstream_ok: bool, human_status: str, base_tuning: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Tuning pack. `value` is the proposal; `default` is the cabinet default. "Keep" means keep the value this run used
    (the --tuning override if any, else the default)."""
    base_tuning = dict(base_tuning or {})
    mech = manifest.get("mechanic") or (manifest.get("targets") or {}).get("mechanic") or manifest.get("id")
    defaults = {k: v for k, v in (manifest.get("tunables") or {}).items() if isinstance(v, (int, float))}
    entries = []
    for sw in sweeps:
        if not sw["points"]:
            continue
        keys = list(sw["points"][0]["tuning"])
        bot = sw["bot"]
        vals = [pt[bot]["win_rate"] for pt in sw["points"]]
        cur = ladder["bots"].get(bot, {}).get("win_rate")
        in_band = cur is not None and P1_TARGETS[bot][0] <= cur <= P1_TARGETS[bot][1] if bot in P1_TARGETS else False
        if max(vals) - min(vals) < 0.03:
            pick, why = None, f"win-rate neutral for {bot} over the sweep; keep today's value (tune it for feel)"
        elif in_band:
            pick, why = None, (f"{bot} {cur:.0%} at this run's tuning is inside the band; keep it" if base_tuning
                               else f"{bot} {cur:.0%} at the default is inside the band; keep today's value")
        else:
            best = min(sw["points"], key=lambda pt: abs(pt[bot]["win_rate"] - HUMAN_TARGET))
            pick, why = best["tuning"], f"closest {sw['name']} sweep point to {bot} {HUMAN_TARGET:.0%} ({best[bot]['win_rate']:.0%})"
        ci = ladder["bots"].get(bot, {}).get("win_ci95", [0, 1])
        conf = "high" if (ci[1] - ci[0]) <= 0.12 else ("medium" if (ci[1] - ci[0]) <= 0.2 else "low")
        for key in keys:
            default = defaults.get(key)
            value = pick[key] if pick else base_tuning.get(key, default)
            if value is None:
                continue
            entries.append({"key": key, "value": value, "default": default, "cabinet_id": manifest.get("id"), "run_id": run_id,
                            "seed_set": seed_set, "bot": bot, "confidence": conf, "why": why, "sweep": sw["name"]})
    if not upstream_ok:
        status = "blocked"
    elif human_status != "pass":
        status = "candidate (blocked on P4 human check)"
    else:
        status = "ready"
    findings = []
    if status == "blocked":
        findings.append(_f("P5-blocked", "P5", "info", "Port pack not exported: P0-P3 must pass first"))
    else:
        findings.append(_f("P5-pack", "P5", "info", f"Port pack {status}: tuning/{mech}.json ({len(entries)} keys)",
                           "Gamer Grok applies it only via data/tuning/<mechanic>.json + TuningDB, then re-runs the regression suite."))
    return {"status": status, "mechanic": mech, "entries": entries, "findings": findings}


def sort_findings(fs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return sorted(fs, key=lambda f: (f["gate"], SEV_ORDER.get(f["severity"], 9), f["id"]))


def gate_status(findings: List[Dict[str, Any]], gate: str) -> str:
    sev = {f["severity"] for f in findings if f["gate"] == gate}
    return "fail" if "fail" in sev else ("warn" if "warn" in sev else "pass")


def exit_code(findings: List[Dict[str, Any]], strict: bool = False) -> int:
    gates = {"P0", "P1"} | ({"P2", "P3"} if strict else set())
    return 1 if any(f["severity"] == "fail" and f["gate"] in gates for f in findings) else 0
