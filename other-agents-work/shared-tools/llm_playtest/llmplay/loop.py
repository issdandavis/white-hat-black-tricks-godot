"""The playtest loop: observe -> ask the model -> validate -> act on the bridge -> detect anomalies -> repeat."""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from . import PROTOCOL, REPORT_SCHEMA, __version__
from .actions import DEFAULT_ACTIONS, Decision, DecisionError, fallback, parse_decision
from .bridge import BridgeBusy, BridgeClient, BridgeError, BridgeProtocolError
from .client import ChatResult, LLMAuthError, LLMError
from .detectors import (EXPECTED_CODES, Coverage, Escalator, Finding, Step, detect_action_loop, detect_error_streak, detect_stuck,
                        goal_success, movement_intent, obs_position, obs_signature)
from .frames import FrameSource
from .prompts import build_messages, repair_message, result_summary, system_prompt, user_turn_text
from .actions import SEVERITIES


@dataclass
class Config:
    max_steps: int = 30
    max_wall_s: float = 900.0
    max_total_tokens: int = 0                  # 0 = unlimited
    seed: int = 1
    start: str = "day1"
    do_reset: bool = True
    history_window: int = 6
    repair_attempts: int = 1
    malformed_abort: int = 5                   # consecutive turns with no usable decision
    llm_error_abort: int = 3                   # consecutive LLM API failures
    stuck_window: int = 6
    stuck_eps: float = 0.5
    loop_repeat: int = 4
    loop_cycles: int = 3
    error_streak: int = 5
    patience: int = 3
    fail_on: str = "major"
    require_goal: bool = False
    stop_on_success: bool = True
    game_timeout_s: Optional[float] = None     # per-action sim-time budget sent to the bridge as timeout_s
    allowed: List[str] = field(default_factory=lambda: list(DEFAULT_ACTIONS))


def sev_ge(a: str, b: str) -> bool:
    return SEVERITIES.index(a) >= SEVERITIES.index(b)


def _pct(vals: List[float], q: float) -> float:
    if not vals:
        return 0.0
    v = sorted(vals)
    return round(v[min(len(v) - 1, int(round(q * (len(v) - 1))))], 3)


def _lat(vals: List[float]) -> Dict[str, float]:
    return {"n": len(vals), "mean": round(sum(vals) / len(vals), 3) if vals else 0.0, "p50": _pct(vals, 0.5), "p95": _pct(vals, 0.95),
            "max": round(max(vals), 3) if vals else 0.0}


class PlaytestRun:
    def __init__(self, bridge: BridgeClient, llm: Any, goal: Dict[str, Any], cfg: Config, frames: Optional[FrameSource] = None,
                 meta: Optional[Dict[str, Any]] = None, on_step: Optional[Callable[[Dict[str, Any]], None]] = None,
                 clock: Callable[[], float] = time.monotonic):
        self.bridge, self.llm, self.goal, self.cfg, self.frames = bridge, llm, goal, cfg, frames
        self.meta = dict(meta or {})
        self.on_step, self.clock = on_step, clock
        self.steps: List[Step] = []
        self.records: List[Dict[str, Any]] = []
        self.anomalies: List[Dict[str, Any]] = []
        self.bugs: List[Dict[str, Any]] = []
        self.cov = Coverage()
        self.esc = Escalator(cfg.patience)
        self.llm_lat: List[float] = []
        self.bridge_lat: List[float] = []
        self.stats = {"malformed_replies": 0, "repaired": 0, "fallbacks": 0, "dropped_args": 0, "llm_errors": 0, "frames_sent": 0, "frames_missing": 0}
        self.hello: Dict[str, Any] = {}
        self.places: List[Dict[str, Any]] = []
        self.obs: Dict[str, Any] = {}
        self.stop_reason = ""
        self.auth_failed = False
        self._bad_streak = 0
        self._noted_no_frames = False
        self._llm_err_streak = 0

    # ------------------------------------------------------------------ helpers
    def _anom(self, kind: str, severity: str, step: int, detail: str, source: str = "harness", recovered: bool = False, **extra: Any) -> None:
        self.anomalies.append({"kind": kind, "severity": severity, "step": step, "detail": detail[:400], "source": source,
                               "recovered": recovered, **extra})

    def _bridge_call(self, action: str, step: int, **fields: Any) -> Optional[Dict[str, Any]]:
        try:
            r = self.bridge.call(action, **fields)
        except BridgeBusy as e:
            self._anom("bridge_busy", "critical", step, str(e), "bridge")
        except BridgeError as e:
            kind = {"BridgeTimeout": "bridge_timeout", "BridgeProtocolError": "bridge_protocol_error"}.get(type(e).__name__, "bridge_disconnect")
            self._anom(kind, "critical", step, str(e), "bridge")
        else:
            self.bridge_lat.append(self.bridge.last_latency)
            if isinstance(r.get("obs"), dict) and r["obs"]:
                self.obs = r["obs"]
            return r
        self.stop_reason = self.anomalies[-1]["kind"]
        return None

    # ------------------------------------------------------------------ model turn
    def _ask(self, msgs: List[Dict[str, Any]], step: int) -> Optional[Dict[str, Any]]:
        """One model turn with repair. Returns {decision, raw, lat, usage, repaired} or None when the LLM API is down."""
        lat, usage = 0.0, {"prompt": 0, "completion": 0, "total": 0}
        raw, repaired, reason = "", False, ""
        attempt_msgs = msgs
        for attempt in range(1 + self.cfg.repair_attempts):
            try:
                res: ChatResult = self.llm.chat(attempt_msgs)
            except LLMAuthError as e:
                self.auth_failed = True
                self._anom("llm_auth_failed", "critical", step, str(e), "llm")
                self.stop_reason = "llm_auth_failed"
                return None
            except LLMError as e:
                self.stats["llm_errors"] += 1
                self._llm_err_streak += 1
                self._anom("llm_error", "major", step, str(e), "llm", error_kind=e.kind)
                if self._llm_err_streak >= self.cfg.llm_error_abort:
                    self.stop_reason = "llm_error"
                    return None
                return {"decision": fallback("llm error: " + e.kind), "raw": "", "lat": lat, "usage": usage, "repaired": False, "llm_failed": True}
            self._llm_err_streak = 0
            lat += res.latency_s
            for k in usage:
                usage[k] += res.usage.get(k, 0)
            raw = res.text
            try:
                d = parse_decision(raw, self.cfg.allowed)
                if attempt:
                    repaired = True
                    self.stats["repaired"] += 1
                return {"decision": d, "raw": raw, "lat": lat, "usage": usage, "repaired": repaired}
            except DecisionError as e:
                reason = e.reason
                self.stats["malformed_replies"] += 1
                attempt_msgs = list(msgs) + [{"role": "assistant", "content": raw[:800]}, repair_message(reason)]
        self.stats["fallbacks"] += 1
        return {"decision": fallback(reason), "raw": raw, "lat": lat, "usage": usage, "repaired": False}

    # ------------------------------------------------------------------ main
    def run(self) -> Dict[str, Any]:
        cfg, t0 = self.cfg, self.clock()
        started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        try:
            self._setup()
            if not self.stop_reason:
                self._loop(t0)
        finally:
            pass
        return self._finish(started, self.clock() - t0)

    def _setup(self) -> None:
        h = self._bridge_call("hello", 0)
        if h is None:
            return
        self.hello = h.get("result") or {}
        if self.hello.get("protocol") != PROTOCOL:
            self._anom("protocol_mismatch", "critical", 0, f"expected {PROTOCOL}, bridge says {self.hello.get('protocol')!r}", "bridge")
            self.stop_reason = "protocol_mismatch"
            return
        if self.cfg.do_reset:
            r = self._bridge_call("reset", 0, seed=self.cfg.seed, start=self.cfg.start)
            if r is None:
                return
            if not r.get("ok"):
                self._anom("reset_failed", "critical", 0, json.dumps(r.get("error")), "bridge")
                self.stop_reason = "reset_failed"
                return
        else:
            if self._bridge_call("observe", 0) is None:
                return
        p = self._bridge_call("places", 0)
        if p is None:
            return
        self.places = list((p.get("result") or {}).get("places") or []) if p.get("ok") else []
        if not self.obs:
            self._bridge_call("observe", 0)
        self.cov.observe(self.obs)

    def _loop(self, t0: float) -> None:
        cfg = self.cfg
        allowed = list(cfg.allowed)
        system = system_prompt(self.goal, self.places, allowed, bool(self.frames), cfg.max_steps)
        history: List[Dict[str, str]] = []
        last_action: Optional[Dict[str, Any]] = None
        last_result: Optional[Dict[str, Any]] = None
        hint, frames = "", []
        if self.frames:
            frames = self._grab_initial()
        for n in range(1, cfg.max_steps + 1):
            if self.clock() - t0 > cfg.max_wall_s:
                self.stop_reason = "wall_clock"
                return
            tt = getattr(getattr(self.llm, "totals", None), "total_tokens", 0)
            if cfg.max_total_tokens and tt >= cfg.max_total_tokens:
                self.stop_reason = "token_budget"
                return
            text = user_turn_text(n, cfg.max_steps, self.obs, last_action, last_result, hint)
            msgs = build_messages(system, history, text, frames, cfg.history_window)
            turn = self._ask(msgs, n)
            if turn is None:
                return
            self.llm_lat.append(turn["lat"])
            d: Decision = turn["decision"]
            if turn.get("llm_failed") or d.fallback:
                self._bad_streak += 1
                if self._bad_streak >= cfg.malformed_abort:
                    self._anom("llm_unusable", "major", n, f"{self._bad_streak} turns in a row without a usable decision ({d.fallback_reason})", "llm")
                    self.stop_reason = "llm_unusable"
                    return
            else:
                self._bad_streak = 0
            self.stats["dropped_args"] += len(d.dropped_args)
            if d.bug:
                self.bugs.append({"step": n, "severity": d.bug["severity"], "summary": d.bug["summary"], "action": d.action,
                                  "pos": list(obs_position(self.obs) or []), "place": self.obs.get("place")})
            rec: Dict[str, Any] = {"n": n, "action": d.action, "args": d.args, "thought": d.thought, "note": d.note,
                                   "bug_flag": d.bug, "fallback": d.fallback, "repaired": turn["repaired"],
                                   "llm_s": round(turn["lat"], 3), "tokens": turn["usage"]["total"], "raw": (turn["raw"] or "")[:500]}
            if d.fallback:
                rec["fallback_reason"] = d.fallback_reason
            if d.dropped_args:
                rec["dropped_args"] = d.dropped_args
            if d.done:
                rec.update(done=True, goal_met=d.goal_met, bridge_ok=None)
                self.records.append(rec)
                self.stop_reason = "model_done"
                self._call_on_step(rec)
                return
            req = d.request()
            # NOTE: never set "id" here: interact/talk use "id" for the OBJECT id (the bridge also echoes it as the reply id)
            if cfg.game_timeout_s:
                req["timeout_s"] = cfg.game_timeout_s
            if self.frames:
                req.update(self.frames.request_fields())
            reply = self._bridge_call(d.action, n, **{k: v for k, v in req.items() if k != "action"})
            if reply is None:
                rec.update(bridge_ok=None, error="bridge failure: " + self.anomalies[-1]["kind"])
                self.records.append(rec)
                self._call_on_step(rec)
                return
            ok = bool(reply.get("ok"))
            err = reply.get("error") or {}
            code = str(err.get("code", "")) if not ok else ""
            obs = self.obs
            pos = obs_position(obs)
            self.steps.append(Step(n, d.action, d.args, ok, code, pos, obs_signature(obs), movement_intent(d.action, d.args), str(obs.get("place") or ""),
                              str(err.get("message", ""))[:200] if not ok else ""))
            self.cov.observe(obs)
            self.cov.record_action(d.action, d.args, ok, code)
            rec.update(bridge_ok=ok, bridge_s=round(self.bridge.last_latency, 3), clock=obs.get("clock"), place=obs.get("place"),
                       pos=list(pos) if pos else None)
            if not ok:
                rec["error"] = {"code": code, "message": str(err.get("message", ""))[:200]}
                if code not in EXPECTED_CODES:
                    self._anom("unexpected_error_code", "major", n, f"{d.action} -> {code}: {err.get('message', '')}", "bridge", code=code)
            self.records.append(rec)
            last_action, last_result = d.request(), result_summary(reply)
            history.append({"role": "user", "content": text})
            history.append({"role": "assistant", "content": (turn["raw"] or json.dumps(d.request()))[:600]})
            frames = []
            if self.frames:
                frames = self.frames.from_reply(reply)
                if frames:
                    self.stats["frames_sent"] += len(frames)
                else:
                    self.stats["frames_missing"] += 1
            # detectors
            finds: List[Finding] = [f for f in (detect_stuck(self.steps, cfg.stuck_window, cfg.stuck_eps),
                                                detect_action_loop(self.steps, cfg.loop_repeat, cfg.loop_cycles),
                                                detect_error_streak(self.steps, cfg.error_streak)) if f]
            new, esc = self.esc.update(n, finds)
            hint = ""
            for w in new:
                hint += {"stuck": "You are not making progress: your last movements barely changed your position. Try something different "
                                  "(turn with look, go_to another target, or sprint around the obstacle). ",
                         "action_loop": "You are repeating yourself with no change. Choose a different action or target. ",
                         "error_streak": "Your last several actions all failed; read the error messages and change approach. "}.get(w["kind"], "")
            if self.frames and not frames and not self._noted_no_frames:
                self._noted_no_frames = True
                self._anom("no_frames", "info", n, "vision requested but no frame came back: " + (self.frames.last_reason or "unknown"), "harness")
            self._call_on_step(rec)
            fatal = [e for e in esc if e["kind"] in ("stuck", "action_loop", "error_streak")]
            if fatal:
                self.stop_reason = fatal[0]["kind"]
                return
            if cfg.stop_on_success and self.goal.get("success") and goal_success(self.goal, self.cov, self.obs, n):
                self.stop_reason = "goal_met"
                return
        self.stop_reason = "max_steps"

    def _grab_initial(self) -> list:
        r = self._bridge_call("observe", 0, **self.frames.request_fields())      # type: ignore[union-attr]
        if r is None:
            return []
        fr = self.frames.from_reply(r)                                           # type: ignore[union-attr]
        self.stats["frames_sent" if fr else "frames_missing"] += (len(fr) or 1)
        return fr

    def _call_on_step(self, rec: Dict[str, Any]) -> None:
        if self.on_step:
            self.on_step(rec)

    # ------------------------------------------------------------------ result
    @staticmethod
    def _group(failing: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """One row per (kind, severity): first step, detail of the first, and how many times it happened."""
        out: Dict[Any, Dict[str, Any]] = {}
        for a in failing:
            k = (a["kind"], a["severity"]) if a["kind"] != "llm_bug" else ("llm_bug", a["severity"], a["step"])
            if k in out:
                out[k]["count"] += 1
            else:
                out[k] = {"kind": a["kind"], "severity": a["severity"], "step": a["step"], "detail": a["detail"], "count": 1}
        return list(out.values())

    def _finish(self, started: str, wall: float) -> Dict[str, Any]:
        cfg = self.cfg
        for r in self.esc.all_records():
            self._anom(r["kind"], r["severity"], r["step"], r["detail"], "detector", r["recovered"], escalated=r["escalated"])
        for b in self.bugs:
            self._anom("llm_bug", b["severity"], b["step"], b["summary"], "llm")
        self.anomalies.sort(key=lambda a: (a["step"], a["kind"]))
        failing = [a for a in self.anomalies if sev_ge(a["severity"], cfg.fail_on) and a["kind"] not in ("no_frames",)]
        conds = goal_success(self.goal, self.cov, self.obs, len(self.records)) if self.goal.get("success") else None
        last_done = next((r for r in reversed(self.records) if r.get("done")), None)
        goal_state = {"model_claimed_done": bool(last_done), "model_goal_met": (last_done or {}).get("goal_met"), "conditions_met": conds,
                      "success_conditions": self.goal.get("success") or {}}
        met = conds if conds is not None else (goal_state["model_goal_met"] if last_done else None)
        if cfg.require_goal and not met:
            failing.append({"kind": "goal_not_met", "severity": "major", "step": len(self.records), "detail": "goal not completed", "source": "harness"})
        usage = getattr(self.llm, "totals", None)
        tokens = {"prompt": getattr(usage, "prompt_tokens", 0), "completion": getattr(usage, "completion_tokens", 0),
                  "total": getattr(usage, "total_tokens", 0)}
        if self.auth_failed:
            verdict, code = "error", 2
        elif failing:
            verdict, code = "fail", 1
        else:
            verdict, code = "pass", 0
        rep = {"schema": REPORT_SCHEMA, "tool": "llm_playtest", "version": __version__, "protocol": PROTOCOL,
               "started": started, "wall_s": round(wall, 2), "verdict": verdict, "exit_code": code, "stop_reason": self.stop_reason or "max_steps",
               "goal": {"id": self.goal["id"], "title": self.goal["title"], "text": self.goal["goal"], "persona": self.goal["persona"], **goal_state},
               "run": {"seed": cfg.seed, "start": cfg.start, "max_steps": cfg.max_steps, "steps_taken": len(self.records), "vision": bool(self.frames),
                       "fail_on": cfg.fail_on, "allowed_actions": cfg.allowed, "thresholds": {
                           "stuck_window": cfg.stuck_window, "stuck_eps_m": cfg.stuck_eps, "loop_repeat": cfg.loop_repeat,
                           "loop_cycles": cfg.loop_cycles, "patience": cfg.patience}},
               **{"meta": self.meta},
               "bridge": {"hello": {k: self.hello.get(k) for k in ("protocol", "schema_version", "fast", "headless")}, "calls": self.bridge.calls,
                          "latency_s": _lat(self.bridge_lat)},
               "llm": {"latency_s": _lat([x for x in self.llm_lat if x > 0] or self.llm_lat), "tokens": tokens,
                       "calls": getattr(usage, "calls", 0), "retries": getattr(usage, "retries", 0), **self.stats},
               "failures": self._group(failing),
               "anomalies": self.anomalies, "bugs": self.bugs, "coverage": self.cov.summary(), "steps": self.records}
        return rep
