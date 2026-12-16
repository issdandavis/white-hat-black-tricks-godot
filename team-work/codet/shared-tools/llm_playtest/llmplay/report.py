"""Markdown + JSON report writers."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


def _cell(v: Any, n: int = 90) -> str:
    s = str(v if v is not None else "").replace("|", "\\|").replace("\n", " ")
    return s if len(s) <= n else s[: n - 1] + "…"


def render_markdown(rep: Dict[str, Any]) -> str:
    g, run, llm, br, cov = rep["goal"], rep["run"], rep["llm"], rep["bridge"], rep["coverage"]
    meta = rep.get("meta", {})
    L = [f"# Playtest report: {g['title']}", "",
         f"**Verdict: {rep['verdict'].upper()}** (exit {rep['exit_code']}) | stop reason: `{rep['stop_reason']}` | {run['steps_taken']}/{run['max_steps']} steps | {rep['wall_s']} s",
         "", f"- Model: `{meta.get('provider', '?')}` / `{meta.get('model', '?')}`" + (f" ({meta.get('scenario')})" if meta.get("scenario") else ""),
         f"- Target: {meta.get('target', '?')} | seed {run['seed']} | protocol `{rep['protocol']}` | vision: {'on' if run['vision'] else 'off'}",
         f"- Goal: {g['text']}",
         f"- Goal state: model said done = {g['model_claimed_done']}, model goal_met = {g['model_goal_met']}, machine conditions met = {g['conditions_met']} {g['success_conditions'] or ''}", ""]
    L += ["## Failures", ""]
    if rep["failures"]:
        L += ["| step | severity | kind | count | detail |", "|---|---|---|---|---|"]
        L += [f"| {f['step']} | {f['severity']} | {f['kind']} | {f.get('count', 1)} | {_cell(f['detail'], 160)} |" for f in rep["failures"]]
    else:
        L.append("None.")
    L += ["", "## All anomalies and bug flags", ""]
    if rep["anomalies"]:
        L += ["| step | severity | kind | source | recovered | detail |", "|---|---|---|---|---|---|"]
        L += [f"| {a['step']} | {a['severity']} | {a['kind']} | {a['source']} | {'yes' if a.get('recovered') else ''} | {_cell(a['detail'], 140)} |" for a in rep["anomalies"]]
    else:
        L.append("None.")
    L += ["", "## Coverage", "",
          f"- Places visited ({cov['n_places']}): {', '.join(cov['places_visited']) or 'none'}",
          f"- Areas: {', '.join(cov['areas_visited']) or 'none'}",
          f"- Interactables seen: {cov['interactables_seen']} | interacted with: {', '.join(cov['interacted']) or 'none'} | talked to: {', '.join(cov['talked_to']) or 'none'}",
          f"- Menus seen: {', '.join(cov['menus_seen']) or 'none'} | speakers: {', '.join(cov['speakers']) or 'none'}",
          f"- Distance walked: {cov['distance_m']} m | bounds (x,z): {cov['bounds_xz']}",
          f"- Actions used: {cov['actions_used']} | bridge errors by code: {cov['bridge_errors_by_code'] or 'none'}", "",
          "## Latency and tokens", "",
          f"- LLM latency (s): mean {llm['latency_s']['mean']}, p50 {llm['latency_s']['p50']}, p95 {llm['latency_s']['p95']}, max {llm['latency_s']['max']} over {llm['calls']} calls ({llm['retries']} retries)",
          f"- Bridge latency (s): mean {br['latency_s']['mean']}, p95 {br['latency_s']['p95']}, max {br['latency_s']['max']} over {br['calls']} calls",
          f"- Tokens: {llm['tokens']['prompt']} prompt + {llm['tokens']['completion']} completion = {llm['tokens']['total']}",
          f"- Model output quality: malformed replies {llm['malformed_replies']}, repaired {llm['repaired']}, fallbacks {llm['fallbacks']}, LLM API errors {llm['llm_errors']}, dropped args {llm['dropped_args']}",
          f"- Frames: sent {llm['frames_sent']}, missing {llm['frames_missing']}", "", "## Transcript", "",
          "| # | action | args | result | thought / note |", "|---|---|---|---|---|"]
    for s in rep["steps"]:
        if s.get("done"):
            res = f"DONE (goal_met={s.get('goal_met')})"
        elif s.get("bridge_ok") is None:
            res = s.get("error", "no bridge call")
        elif s["bridge_ok"]:
            res = f"ok @ {s.get('place')} {s.get('clock') or ''}"
        else:
            res = f"ERR {s['error']['code']}"
        flags = (" 🐞 " + s["bug_flag"]["summary"]) if s.get("bug_flag") else ""
        tag = " (repaired)" if s.get("repaired") else (" (fallback)" if s.get("fallback") else "")
        L.append(f"| {s['n']} | {s['action']}{tag} | {_cell(json.dumps(s['args'], separators=(',', ':')), 60)} | {_cell(res, 50)} | {_cell((s.get('thought') or '') + ' ' + (s.get('note') or '') + flags, 150)} |")
    return "\n".join(L) + "\n"


def write_reports(rep: Dict[str, Any], out_dir: Path) -> Dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    jp, mp = out_dir / "report.json", out_dir / "report.md"
    jp.write_text(json.dumps(rep, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    mp.write_text(render_markdown(rep), encoding="utf-8")
    return {"json": str(jp), "md": str(mp)}
