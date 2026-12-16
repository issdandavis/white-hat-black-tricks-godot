"""Reference ``arcade-sim/1`` stdio server over the builtin cabinets.

It is the executable spec for arcade_lab's Godot side (tools/arcade_stdio.gd): same ops, same reply shapes.
Run:  python3 -m arcadeh.server   (or: arcade-test serve)
"""
from __future__ import annotations

import base64
import io
import json
import sys
from typing import Any, Dict, Optional, TextIO

from . import SIM_PROTOCOL, cabinets


def arcade_state(sim) -> Dict[str, Any]:
    return {"obs": sim.observe(), "events": sim.events(), "done": sim.is_done(), "score": sim.score(),
            "state_hash": sim.state_hash(), "outcome": sim.outcome()}


def handle(req: Dict[str, Any], ctx: Dict[str, Any]) -> Dict[str, Any]:
    op = req.get("op")
    if op == "hello":
        return {"ok": True, "protocol": SIM_PROTOCOL, "cabinets": sorted(cabinets.CABINETS), "engine": "arcade_harness-reference"}
    if op == "manifest":
        try:
            return {"ok": True, "manifest": cabinets.get(str(req.get("cabinet"))).MANIFEST}
        except KeyError as e:
            return {"ok": False, "error": {"code": "unknown_cabinet", "message": str(e)}}
    if op == "reset":
        cab = str(req.get("cabinet"))
        try:
            sim = cabinets.new_sim(cab)
            sim.reset(int(req.get("seed", 0)), req.get("tuning") or {})
        except KeyError as e:
            return {"ok": False, "error": {"code": "unknown_cabinet", "message": str(e)}}
        except ValueError as e:
            return {"ok": False, "error": {"code": "bad_tuning", "message": str(e)}}
        ctx["sim"], ctx["cab"] = sim, cab
        sim.events()
        return {"ok": True, **arcade_state(sim)}
    sim = ctx.get("sim")
    if op in ("step", "frame", "snapshot") and sim is None:
        return {"ok": False, "error": {"code": "no_episode", "message": "send reset first"}}
    if op == "step":
        frames = max(1, min(600, int(req.get("frames", 1))))
        inputs = req.get("inputs") or {}
        evs = []
        for _ in range(frames):
            if sim.is_done():
                break
            sim.step(inputs)
            evs.extend(sim.events())
        st = arcade_state(sim)
        st["events"] = evs + st["events"]
        return {"ok": True, **st}
    if op == "snapshot":
        return {"ok": True, "snapshot": sim.snapshot()}
    if op == "frame":
        mod = cabinets.get(ctx["cab"])
        img = mod.render(sim.snapshot(), req.get("view") or {})
        buf = io.BytesIO()
        img.save(buf, "PNG")
        return {"ok": True, "png_b64": base64.b64encode(buf.getvalue()).decode()}
    if op == "bye":
        return {"ok": True, "bye": True}
    return {"ok": False, "error": {"code": "unknown_op", "message": f"unknown op {op!r}"}}


def serve(inp: Optional[TextIO] = None, out: Optional[TextIO] = None, banner: bool = True) -> int:
    inp, out = inp or sys.stdin, out or sys.stdout
    if banner:
        out.write("arcade_harness reference sim server (" + SIM_PROTOCOL + ")\n")   # non-JSON line, like Godot's banner
        out.flush()
    ctx: Dict[str, Any] = {}
    for line in inp:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            rep = handle(req, ctx) if isinstance(req, dict) else {"ok": False, "error": {"code": "bad_request", "message": "not an object"}}
        except ValueError as e:
            rep = {"ok": False, "error": {"code": "bad_json", "message": str(e)}}
        except Exception as e:  # keep serving; the harness counts this as a sim error
            rep = {"ok": False, "error": {"code": "sim_error", "message": f"{type(e).__name__}: {e}"}}
        out.write(json.dumps(rep, separators=(",", ":")) + "\n")
        out.flush()
        if rep.get("bye"):
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(serve())
