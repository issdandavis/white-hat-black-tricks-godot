"""report.json + report.md + charts for one lab run (spec 3.5 'report.json + report.md + frames/')."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image, ImageDraw

from .bots import DOCS
from .gates import P1_TARGETS, gate_status
from .render import font

GATE_NAMES = {"P0": "Contract", "P1": "Skill ladder", "P2": "Robustness", "P3": "Readability", "P4": "Human check", "P5": "Port pack"}
BOT_COLORS = {"ORACLE": (92, 225, 230), "PRO": (120, 200, 120), "HUMAN-ISH": (255, 204, 64), "NAIVE": (255, 140, 60),
              "RANDOM": (170, 170, 190), "SPAMMER": (255, 61, 107)}


def _bar(v: float, width: int = 20) -> str:
    n = int(round(v * width))
    return "#" * n + "." * (width - n)


def separation_chart(ladder: Dict[str, Any], path: Path) -> Path:
    bots = list(ladder["bots"].keys())
    W, H, pad = 640, 300, 50
    img = Image.new("RGB", (W, H), (20, 18, 31))
    d = ImageDraw.Draw(img)
    d.text((pad, 8), "Bot ladder separation (win rate, 95% CI; shaded = P1 target band)", fill=(240, 240, 250), font=font(13))
    bw = (W - 2 * pad) / max(1, len(bots))
    y0, y1 = H - 40, 40
    for g in (0, 0.25, 0.5, 0.75, 1.0):
        y = y0 - (y0 - y1) * g
        d.line([(pad, y), (W - pad, y)], fill=(50, 48, 70))
        d.text((8, y - 6), f"{int(g * 100)}%", fill=(170, 170, 190), font=font(10))
    for i, b in enumerate(bots):
        s = ladder["bots"][b]
        x = pad + i * bw
        if b in P1_TARGETS:
            lo, hi = P1_TARGETS[b]
            d.rectangle([x + 4, y0 - (y0 - y1) * hi, x + bw - 4, y0 - (y0 - y1) * lo], fill=(40, 52, 60))
        top = y0 - (y0 - y1) * s["win_rate"]
        d.rectangle([x + bw * 0.25, top, x + bw * 0.75, y0], fill=BOT_COLORS.get(b, (200, 200, 200)))
        lo_ci, hi_ci = s["win_ci95"]
        cx = x + bw / 2
        d.line([(cx, y0 - (y0 - y1) * lo_ci), (cx, y0 - (y0 - y1) * hi_ci)], fill=(255, 255, 255), width=2)
        d.text((x + 6, y0 + 6), b, fill=(230, 230, 240), font=font(11))
        d.text((x + bw * 0.3, top - 16), f"{s['win_rate']:.0%}", fill=(240, 240, 250), font=font(11))
    img.save(path)
    return path


def sweep_chart(sweeps: List[Dict[str, Any]], path: Path) -> Path:
    n = max(1, len(sweeps))
    W, ph = 640, 130
    img = Image.new("RGB", (W, ph * n + 10), (20, 18, 31))
    d = ImageDraw.Draw(img)
    for k, sw in enumerate(sweeps):
        oy = k * ph + 5
        bot = sw["bot"]
        vals = [pt[bot]["win_rate"] for pt in sw["points"]]
        d.text((10, oy), f"{sw['name']} sweep ({bot} win rate)", fill=(240, 240, 250), font=font(12))
        x0, x1, y0, y1 = 60, W - 30, oy + ph - 25, oy + 20
        lo, hi = P1_TARGETS.get(bot, (0, 1))
        d.rectangle([x0, y0 - (y0 - y1) * hi, x1, y0 - (y0 - y1) * lo], fill=(40, 52, 60))
        pts = [(x0 + (x1 - x0) * i / max(1, len(vals) - 1), y0 - (y0 - y1) * v) for i, v in enumerate(vals)]
        if len(pts) > 1:
            d.line(pts, fill=(255, 204, 64), width=2)
        for (x, y), pt in zip(pts, sw["points"]):
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 204, 64))
            d.text((x - 14, y0 + 4), str(pt["label"]), fill=(170, 170, 190), font=font(9))
        d.text((10, y1), "100%", fill=(150, 150, 170), font=font(9))
        d.text((10, y0 - 10), "0%", fill=(150, 150, 170), font=font(9))
    img.save(path)
    return path


def write(report: Dict[str, Any], out_dir: Path) -> Dict[str, str]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {"json": str(out_dir / "report.json"), "md": str(out_dir / "report.md")}
    separation_chart(report["ladder"], out_dir / "separation.png")
    paths["separation_png"] = str(out_dir / "separation.png")
    if report.get("sweeps"):
        sweep_chart(report["sweeps"], out_dir / "sweeps.png")
        paths["sweeps_png"] = str(out_dir / "sweeps.png")
    p5 = report["gates"]["P5"]
    if p5.get("status") != "blocked" and p5.get("entries"):
        tdir = out_dir / "tuning"
        tdir.mkdir(exist_ok=True)
        tp = tdir / f"{p5['mechanic']}.json"
        tp.write_text(json.dumps({"status": p5["status"], "entries": p5["entries"]}, indent=2))
        paths["tuning"] = str(tp)
    report["artifacts"] = {k: str(Path(v).relative_to(out_dir)) for k, v in paths.items()}
    Path(paths["json"]).write_text(json.dumps(report, indent=2, default=str))
    Path(paths["md"]).write_text(markdown(report))
    return paths


def markdown(r: Dict[str, Any]) -> str:
    L: List[str] = []
    f_all = r["findings"]
    verdict = {0: "PASS", 1: "FAIL (P0/P1)", 2: "BAD INPUT"}[r["exit_code"]]
    L.append(f"# Arcade Lab tuning report: {r['manifest'].get('title', r['cabinet'])} (`{r['cabinet']}`)")
    L.append("")
    L.append(f"- **run_id:** `{r['run_id']}` · **verdict:** **{verdict}** (exit {r['exit_code']}) · harness `{r['harness_version']}`")
    L.append(f"- **sim:** `{json.dumps(r['sim'])}` · **seed:** {r['seed']} · **episodes/bot:** {r['ladder']['episodes']} · "
             f"**sweep episodes/point:** {r.get('sweep_episodes')}")
    L.append(f"- **tuning overrides:** `{json.dumps(r['ladder']['tuning'])}` (everything else = cabinet defaults = today's game numbers)")
    L.append(f"- **reproduce:** `{r['reproduce']}`")
    L.append("")
    L.append("## Promotion gates (spec 3.7)")
    L.append("")
    L.append("| Gate | Name | Status |")
    L.append("|---|---|---|")
    for g in ("P0", "P1", "P2", "P3", "P4", "P5"):
        st = r["gates"][g]["status"]
        L.append(f"| {g} | {GATE_NAMES[g]} | {st} |")
    L.append("")
    L.append("## Findings (prioritized P0 -> P5, fail -> warn -> info)")
    L.append("")
    if not f_all:
        L.append("None.")
    for f in f_all:
        L.append(f"- **[{f['gate']} {f['severity'].upper()}]** {f['title']}" + (f" — {f['detail']}" if f["detail"] else "")
                 + (f" *Fix:* {f['suggestion']}" if f["suggestion"] else ""))
    L.append("")
    L.append("## Bot ladder (action model, headless, seeded)")
    L.append("")
    L.append("| Bot | Model | Win rate | 95% CI | P1 target | Mean score | Best | Survival | Top fail reasons |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for b, s in r["ladder"]["bots"].items():
        tgt = P1_TARGETS.get(b)
        tg = f"{tgt[0]:.0%}-{tgt[1]:.0%}" if tgt else "-"
        fr = ", ".join(f"{k} {v}" for k, v in list(s["fail_reasons"].items())[:3]) or "-"
        L.append(f"| {b} | {DOCS.get(b, '')} | {s['win_rate']:.1%} | {s['win_ci95'][0]:.0%}-{s['win_ci95'][1]:.0%} | {tg} | "
                 f"{s['mean_score']} | {s['best_score']} | {s['mean_survival']:.0%} | {fr} |")
    L.append("")
    L.append("Separation curve (win rate):")
    L.append("")
    L.append("```")
    for b, s in r["ladder"]["bots"].items():
        L.append(f"{b:<10} {_bar(s['win_rate'])} {s['win_rate']:6.1%}")
    L.append("```")
    L.append("")
    L.append("![separation](separation.png)")
    if r.get("sweeps"):
        L.append("")
        L.append("## Sensitivity sweeps (P2, 7 points each)")
        L.append("")
        for sw in r["sweeps"]:
            bot = sw["bot"]
            row = " · ".join(f"{pt['label']}: {pt[bot]['win_rate']:.0%}" for pt in sw["points"])
            L.append(f"- **{sw['name']}** ({bot}): {row}")
        L.append("")
        L.append("![sweeps](sweeps.png)")
    L.append("")
    L.append("## Vision rubric (paused frames, spec 3.5)")
    L.append("")
    rb = r.get("rubric")
    if not rb:
        L.append("Not run.")
    else:
        vb = rb["vision"]
        L.append(f"Backend: `{vb.get('backend')}`" + (f" model `{vb.get('model')}`, {vb.get('calls')}/{vb.get('max_calls')} calls" if vb.get("backend") != "offline" else " (pixel metrics only)")
                 + f" · {rb['passed']}/5 pass · gate {'PASS' if rb['gate_pass'] else 'FAIL'} (needs >= 4/5 and V4)")
        L.append("")
        L.append("| # | Check | Pass | Metric | Model |")
        L.append("|---|---|---|---|---|")
        from .gates import _item_detail
        for it, v in rb["items"].items():
            m = v.get("model")
            ms = "-" if not m else (f"{m.get('pass_votes')}/{m.get('asks')} votes" + (f", accuracy {m['accuracy']:.0%}" if m.get("accuracy") is not None else ""))
            L.append(f"| {it} | {v['name']} | {'yes' if v['pass'] else 'NO'} | {_item_detail(it, v)} | {ms} |")
        L.append("")
        L.append("![contact sheet](contact_sheet.png)" if r.get("frames_dir") == "." else f"Frames: `{r.get('frames_dir')}`")
    p5 = r["gates"]["P5"]
    L.append("")
    L.append(f"## P5 port pack: {p5['status']}")
    L.append("")
    if p5.get("entries"):
        L.append("| key | value | default | bot | confidence | why |")
        L.append("|---|---|---|---|---|---|")
        for e in p5["entries"]:
            L.append(f"| {e['key']} | {e['value']} | {e['default']} | {e['bot']} | {e['confidence']} | {e['why']} |")
    L.append("")
    L.append("*Vision scores are advisory. A 2D cabinet result is a starting point, not a proof: the 3D game confirms it.*")
    return "\n".join(L) + "\n"
