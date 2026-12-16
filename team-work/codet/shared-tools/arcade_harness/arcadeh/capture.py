"""Paused-frame capture (spec 3.5 'Vision model (looks, paused)').

Lock-step and offline: an episode is recorded tick by tick, then only sampled ticks are drawn:
start, tell onset +/-3 sampled frames (10 episodes for V1), peak action (first parry), the impact strip in two
feedback variants (A = current juice, B = no juice) for V3, the first hit, the end/score frame, and an idle HUD
frame at 1x plus a phone-size downscale for V2. Output: frames/*.png + frames.json (schema arcade-frames/1),
plus contact_sheet.png for the human look at the gate. Budget: <= 200 frames per iteration.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image, ImageDraw

from . import FRAMES_SCHEMA, cabinets
from .ladder import SimSpec, make_sim, manifest_for, run_episode
from .render import font
from .seeds import derive_seed

FRAME_BUDGET = 200
PHONE_SCALE = 0.5   # [O] phone-size downscale of the 480x270 cabinet view


def _first_event_index(trace: List[Dict[str, Any]], types: set) -> Optional[int]:
    for i, s in enumerate(trace):
        if any(e["type"] in types for e in s.get("events", [])):
            return i
    return None


def capture(spec: SimSpec, seed: int, out_dir: Path, tuning: Optional[Dict[str, Any]] = None,
            view: Optional[Dict[str, Any]] = None, strips: int = 10, bot: str = "PRO", step: int = 2) -> Dict[str, Any]:
    mod = cabinets.get(spec.cabinet)          # needs a builtin renderer for this cabinet id
    view = {**mod.VIEW_DEFAULTS, **(view or {})}
    out_dir = Path(out_dir)
    fdir = out_dir / "frames"
    fdir.mkdir(parents=True, exist_ok=True)
    count = 0
    sim = make_sim(spec)
    man = manifest_for(spec, sim)

    def save(img: Image.Image, name: str) -> str:
        nonlocal count
        count += 1
        if count > FRAME_BUDGET:
            raise RuntimeError(f"frame budget {FRAME_BUDGET} exceeded")
        img.save(fdir / name, "PNG")
        return f"frames/{name}"

    def draw(snap: Dict[str, Any], flash: bool = False) -> Image.Image:
        return mod.render(snap, view, flash=flash)

    index: Dict[str, Any] = {"schema": FRAMES_SCHEMA, "cabinet": spec.cabinet, "seed": seed, "bot": bot,
                             "tuning": dict(tuning or {}), "view": view, "size": list(view["size"]),
                             "sample_step_ticks": step, **mod.view_regions(view),
                             "frames": [], "tell_strips": [], "hud": [], "impact": {}}
    try:
        traces = []
        for i in range(strips):
            r = run_episode(sim, spec.cabinet, man, bot, derive_seed(seed, "capture", i), derive_seed(seed, "capture-bot", i),
                            tuning=tuning, record=True)
            if r.get("error"):
                raise RuntimeError(f"capture episode {i} failed: {r['error']}")
            traces.append(r["trace"])
        # ---- V1/V4/V5 tell strips
        for i, tr in enumerate(traces):
            last = tr[-1]
            reached = [p for p in last["pulses"] if p["onset"] < len(tr) - 3 * step - 1 and p["onset"] >= 3 * step]
            if not reached:
                continue
            p = reached[i % len(reached)]
            ticks = [p["onset"] + k * step for k in range(-3, 4)]
            files, boxes = [], []
            for k, t in enumerate(ticks):
                files.append(save(draw(tr[t]), f"tell_e{i:02d}_{k}.png"))
                boxes.append(mod.tell_box(tr[t]))
            index["tell_strips"].append({"episode": i, "pulse": p["id"], "kind": p["kind"], "files": files, "ticks": ticks,
                                         "tell_tick": p["onset"], "truth_index": 3, "tell_boxes": boxes})
        tr = traces[0]
        index["frames"].append({"file": save(draw(tr[0]), "start.png"), "moment": "start", "tick": 0})
        # ---- V2 HUD (idle: no pulse on screen)
        # idle = no pulse on screen, but with a non-trivial score/timer so transcription is a real test
        idle = next((i for i, s in enumerate(tr) if s["obs"]["pulse"] is None and s["score"] > 0 and s["hp"] < s["lives"]), None)
        if idle is None:
            idle = next((i for i, s in enumerate(tr) if s["obs"]["pulse"] is None and s["score"] > 0), None)
        if idle is None:
            idle = next((i for i, s in enumerate(tr) if s["obs"]["pulse"] is None and i > 0), 0)
        hud_img = draw(tr[idle])
        truth = mod.hud_truth(tr[idle])
        index["frames"].append({"file": save(hud_img, "hud_idle.png"), "moment": "idle_hud", "tick": idle})
        index["hud"].append({"file": "frames/hud_idle.png", "scale": 1.0, "truth": truth, "text_box": mod.hud_text_box()})
        w, h = hud_img.size
        phone = hud_img.resize((int(w * PHONE_SCALE), int(h * PHONE_SCALE)), Image.LANCZOS)
        index["hud"].append({"file": save(phone, "hud_phone.png"), "scale": PHONE_SCALE, "truth": truth,
                             "text_box": [int(c * PHONE_SCALE) for c in mod.hud_text_box()]})
        # ---- peak action + V3 impact strips
        pk = _first_event_index(tr, {"parry", "perfect", "dodge"})
        if pk is not None:
            index["frames"].append({"file": save(draw(tr[pk], flash=True), "peak_action.png"), "moment": "peak_action", "tick": pk})
            hs = int(view.get("hitstop_frames", 0))
            for var in ("A", "B"):
                juice = var == "A"
                files = [save(draw(tr[t]), f"impact_{var}_{k}.png") for k, t in enumerate(range(pk - 3, pk))]
                files.append(save(draw(tr[pk], flash=juice), f"impact_{var}_3.png"))
                n_hold = hs if juice else 0
                for k in range(n_hold):                        # hit-stop: the impact frame is held
                    files.append(save(draw(tr[pk], flash=juice), f"impact_{var}_hold{k}.png"))
                for k, t in enumerate(range(pk + 1, min(len(tr), pk + 4))):
                    files.append(save(draw(tr[t]), f"impact_{var}_{4 + k}.png"))
                index["impact"][var] = {"files": files, "impact_index": 3, "hitstop_frames": n_hold,
                                        "variant": "current juice" if juice else "no juice (flash off, no hit-stop)"}
        # ---- hit / failure (fall back to a NAIVE episode if the capture bot never got hit)
        hit_tr, hk = tr, _first_event_index(tr, {"hit"})
        if hk is None:
            r = run_episode(sim, spec.cabinet, man, "NAIVE", derive_seed(seed, "capture-hit"), derive_seed(seed, "capture-hit-bot"),
                            tuning=tuning, record=True)
            hit_tr = r.get("trace") or []
            hk = _first_event_index(hit_tr, {"hit"})
        if hk is not None:
            index["frames"].append({"file": save(draw(hit_tr[hk], flash=True), "hit.png"), "moment": "hit", "tick": hk})
        index["frames"].append({"file": save(draw(tr[-1]), "end.png"), "moment": "end_score",
                                "tick": len(tr) - 1, "truth": mod.hud_truth(tr[-1])})
    finally:
        sim.close()
    index["frame_count"] = count
    (out_dir / "frames.json").write_text(json.dumps(index, indent=2))
    contact_sheet(out_dir, index)
    return index


def contact_sheet(out_dir: Path, index: Dict[str, Any], cols: int = 7, scale: float = 0.4) -> Path:
    """One PNG a human can glance at during the P3/P4 gate."""
    out_dir = Path(out_dir)
    rows: List[List[str]] = []
    rows.append([f["file"] for f in index["frames"]])
    for s in index["tell_strips"][:4]:
        rows.append(s["files"])
    for var in ("A", "B"):
        if var in index["impact"]:
            rows.append(index["impact"][var]["files"][:cols])
    w, h = index["size"]
    tw, th = int(w * scale), int(h * scale)
    sheet = Image.new("RGB", (cols * (tw + 4) + 4, len(rows) * (th + 16) + 4), (24, 24, 30))
    d = ImageDraw.Draw(sheet)
    for r, files in enumerate(rows):
        for c, f in enumerate(files[:cols]):
            im = Image.open(out_dir / f).convert("RGB").resize((tw, th), Image.LANCZOS)
            x, y = 4 + c * (tw + 4), 4 + r * (th + 16)
            sheet.paste(im, (x, y + 12))
            d.text((x, y), Path(f).stem[:24], fill=(200, 200, 210), font=font(9))
    p = out_dir / "contact_sheet.png"
    sheet.save(p)
    return p


# ------------------------------------------------------------------------------------------------ rendered bridge capture
def capture_bridge(spec: SimSpec, seed: int, out_dir: Path, tuning: Optional[Dict[str, Any]] = None, strips: int = 10,
                   bot: str = "PRO", step: int = 2) -> Dict[str, Any]:
    """Paused frames from a *rendered* engine bridge (arcade_lab: `xvfb-run godot --path arcade_lab -- --arcade-bridge`).

    Pass 1 plays each seeded episode and records event ticks. Pass 2 replays the same seeds (the policy is
    stride-invariant), lands exactly on the wanted ticks and asks the bridge for `{"action":"observe","screenshot":true}`
    (renders the paused cabinet viewport without stepping). Frames are copied into out_dir/frames/.
    No B ("no juice") variant: arcade_lab's view has no juice toggle yet, so V3 uses the A strip's energy only.
    """
    import shutil
    from . import policies
    mod = policies.get(spec.cabinet)
    if mod is None or not hasattr(mod, "VIEW"):
        raise RuntimeError(f"no view metadata for cabinet {spec.cabinet!r} (add VIEW + hud_truth to its policy module)")
    out_dir = Path(out_dir)
    fdir = out_dir / "frames"
    fdir.mkdir(parents=True, exist_ok=True)
    view = mod.VIEW
    sim = make_sim(spec)
    count = 0
    index: Dict[str, Any] = {"schema": FRAMES_SCHEMA, "cabinet": spec.cabinet, "seed": seed, "bot": bot, "tuning": dict(tuning or {}),
                             "source": "rendered bridge " + json.dumps(spec.public()), "size": list(view["size"]),
                             "sample_step_ticks": step, "hud_regions": view["hud_regions"], "ignore_regions": view["ignore_regions"],
                             "hud_fields": view.get("hud_fields", {}), "frames": [], "tell_strips": [], "hud": [], "impact": {},
                             "replay_identical": True}
    made: List[Path] = []

    def shot(name: str) -> str:
        nonlocal count
        count += 1
        if count > FRAME_BUDGET:
            raise RuntimeError(f"frame budget {FRAME_BUDGET} exceeded")
        rep = sim.call("observe", screenshot=True)  # type: ignore[attr-defined]
        src = (rep.get("obs") or {}).get("screenshot_path") or ""
        if not src:
            raise RuntimeError("the bridge returned no screenshot: run it rendered (xvfb-run ... --arcade-bridge), not --headless")
        made.append(Path(src))
        shutil.copyfile(src, fdir / name)
        return f"frames/{name}"

    try:
        man = manifest_for(spec, sim)

        def play(i: int, targets: Optional[Dict[int, str]] = None, cb=None):
            ep, bs = derive_seed(seed, "capture", i), derive_seed(seed, "capture-bot", i)
            return run_episode(sim, spec.cabinet, man, bot, ep, bs, tuning=tuning, record_events=True,
                               stop_at=set(targets) if targets else None, on_tick=cb)

        for i in range(strips):
            r1 = play(i)
            if r1.get("error"):
                raise RuntimeError(f"capture episode {i}: {r1['error']}")
            tells = [e["tick"] for e in r1["events"] if e.get("type") == "tell_start" and e["tick"] >= 3 * step]
            if not tells:
                continue
            e = tells[i % len(tells)]
            first = e + 1                                               # first state that shows the tell
            ticks = [first + k * step for k in range(-3, 4)]
            ticks = [t for t in ticks if t <= r1["ticks"]]
            if len(ticks) < 7:
                continue
            targets = {t: f"tell_e{i:02d}_{k}.png" for k, t in enumerate(ticks)}
            extra: Dict[int, str] = {}
            if i == 0:
                evs = r1["events"]
                pk = next((x["tick"] + 1 for x in evs if x.get("type") in ("parry", "perfect")), None)
                hk = next((x["tick"] + 1 for x in evs if x.get("type") == "hit"), None)
                later = [x["tick"] for x in evs if x.get("type") == "tell_start" and pk and x["tick"] > pk + 60]
                idle = (later[0] - 1) if later else None
                extra = {1: "start.png", r1["ticks"]: "end.png"}
                if pk:
                    for k in range(-3, 4):
                        extra.setdefault(pk + k, f"impact_A_{k + 3}.png")
                if hk:
                    extra.setdefault(hk, "hit.png")
                if idle:
                    extra.setdefault(idle, "hud_idle.png")
            files: Dict[str, str] = {}
            truth: Dict[str, Any] = {}

            def cb(t: int, s, _targets={**extra, **targets}) -> None:
                if t in _targets:
                    for name in [n for tt, n in list(targets.items()) + list(extra.items()) if tt == t]:
                        files[name] = shot(name)
                        truth[name] = s.observe()

            r2 = play(i, {**extra, **targets}, cb)
            if r2.get("state_hash") != r1.get("state_hash"):
                index["replay_identical"] = False
            strip_files = [files.get(targets[t]) for t in ticks]
            if all(strip_files):
                index["tell_strips"].append({"episode": i, "files": strip_files, "ticks": ticks, "tell_tick": first,
                                             "truth_index": 3, "tell_boxes": None})
            if i == 0:
                for name, moment in (("start.png", "start"), ("end.png", "end_score"), ("hit.png", "hit"), ("hud_idle.png", "idle_hud")):
                    if name in files:
                        index["frames"].append({"file": files[name], "moment": moment})
                if "hud_idle.png" in files:
                    from PIL import Image
                    t_obs = truth["hud_idle.png"]
                    index["hud"].append({"file": files["hud_idle.png"], "scale": 1.0, "truth": mod.hud_truth(t_obs), "text_box": view["hud_text_box"]})
                    im = Image.open(fdir / "hud_idle.png").convert("RGB")
                    w, h = im.size
                    im.resize((int(w * PHONE_SCALE), int(h * PHONE_SCALE)), Image.LANCZOS).save(fdir / "hud_phone.png")
                    index["hud"].append({"file": "frames/hud_phone.png", "scale": PHONE_SCALE, "truth": mod.hud_truth(t_obs),
                                         "text_box": [int(c * PHONE_SCALE) for c in view["hud_text_box"]]})
                imp = [files.get(f"impact_A_{k}.png") for k in range(7)]
                if all(imp):
                    index["frames"].append({"file": imp[3], "moment": "peak_action"})
                    index["impact"]["A"] = {"files": imp, "impact_index": 3, "hitstop_frames": 0, "variant": "current view (no B toggle in arcade_lab yet)"}
    finally:
        sim.close()
        for p in made:                     # our own temp screenshots in the engine's user:// dir
            try:
                p.unlink()
            except OSError:
                pass
    index["frame_count"] = count
    (out_dir / "frames.json").write_text(json.dumps(index, indent=2))
    contact_sheet(out_dir, index)
    return index
