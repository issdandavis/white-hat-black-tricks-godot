"""Seeded episode runner + bot ladder statistics (the action-model half of spec 3.5)."""
from __future__ import annotations

import math
import random
import statistics
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from typing import Any, Dict, List, Optional, Sequence

from . import cabinets
from . import policies
from .bots import LADDER, decide, make_bot
from .seeds import derive_seed
from .sim import ArcadeSim, SimError


@dataclass(frozen=True)
class SimSpec:
    """How to get a sim: builtin reference, an external stdio process (arcade_lab), or the game's AgentBridge."""
    cabinet: str
    kind: str = "builtin"                 # builtin | stdio | bridge
    cmd: tuple = ()                       # stdio: argv
    port: int = 8765                      # bridge
    timeout_s: float = 30.0
    launch: tuple = ()                    # bridge: argv that starts the bridge (fresh engine per sim)

    def public(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {"cabinet": self.cabinet, "kind": self.kind}
        if self.kind == "stdio":
            d["cmd"] = list(self.cmd)
        if self.kind == "bridge":
            d["port"] = self.port
            if self.launch:
                d["launch"] = list(self.launch)
        return d


def make_sim(spec: SimSpec) -> ArcadeSim:
    if spec.kind == "builtin":
        return cabinets.new_sim(spec.cabinet)
    if spec.kind == "stdio":
        from .external import StdioSim
        return StdioSim(list(spec.cmd), spec.cabinet, timeout_s=spec.timeout_s)
    if spec.kind == "bridge":
        from .external import BridgeSim
        launch = [a.replace("{port}", str(spec.port)) for a in spec.launch] or None
        return BridgeSim(spec.cabinet, port=spec.port, timeout_s=spec.timeout_s, launch=launch)
    raise ValueError(f"unknown sim kind {spec.kind!r}")


def manifest_for(spec: SimSpec, sim: Optional[ArcadeSim] = None) -> Dict[str, Any]:
    if spec.kind == "builtin":
        return dict(cabinets.get(spec.cabinet).MANIFEST)
    own = sim is None
    sim = sim or make_sim(spec)
    try:
        return sim.manifest()  # type: ignore[attr-defined]
    finally:
        if own:
            sim.close()


def cabinet_module(cabinet_id: str):
    return policies.get(cabinet_id)


def advance(sim: ArcadeSim, inputs: Dict[str, Any], frames: int) -> None:
    """Hold `inputs` for `frames` ticks (one round trip for external sims; stops early when done)."""
    if frames > 1 and hasattr(sim, "step_frames"):
        sim.step_frames(inputs, frames)  # type: ignore[attr-defined]
        return
    for _ in range(frames):
        if sim.is_done():
            break
        sim.step(inputs)


def run_episode(sim: ArcadeSim, cabinet_id: str, manifest: Dict[str, Any], bot: str, ep_seed: int, bot_seed: int,
                tuning: Optional[Dict[str, Any]] = None, max_ticks: int = 60 * 600,
                record: bool = False, record_events: bool = False, stop_at: Optional[set] = None,
                on_tick=None) -> Dict[str, Any]:
    """One seeded episode. Never raises for sim errors: they are recorded (P0 counts them)."""
    res: Dict[str, Any] = {"bot": bot, "seed": ep_seed, "win": False, "score": 0, "survival": 0.0, "ticks": 0,
                           "fail_reasons": {}, "state_hash": None, "error": None}
    trace: List[Dict[str, Any]] = []
    try:
        policy = make_bot(bot, cabinet_module(cabinet_id), manifest, random.Random(bot_seed))
        sim.reset(ep_seed, tuning or {})
        sim.events()
        ticks = 0
        events: List[Dict[str, Any]] = []
        stops = sorted(stop_at or ())
        while not sim.is_done() and ticks < max_ticks:
            obs = sim.observe()
            if record:
                trace.append(sim.snapshot())
            inputs, n = decide(policy, obs)
            if record:
                n = 1
            if stops:                               # land exactly on requested ticks (capture)
                nxt = next((s for s in stops if s > ticks), None)
                if nxt is not None:
                    n = min(n, nxt - ticks)
            n = max(1, min(n, max_ticks - ticks))
            advance(sim, inputs, n)
            ticks += n
            if record_events:
                events.extend(sim.events())
            if on_tick is not None:
                on_tick(ticks, sim)
        if record:
            trace.append(sim.snapshot())
        if record_events:
            res["events"] = events
        out = sim.outcome() or {}
        res.update(win=bool(out.get("win")), score=int(sim.score()), survival=float(out.get("survival", 0.0)),
                   ticks=ticks, fail_reasons=dict(out.get("fail_reasons", {})), state_hash=sim.state_hash(),
                   timeout=bool(out.get("timeout")) or (ticks >= max_ticks and not sim.is_done()))
    except (SimError, ValueError, KeyError, TypeError, ZeroDivisionError, IndexError, AttributeError) as e:
        if isinstance(e, ValueError) and "unknown tunable" in str(e):
            raise
        res["error"] = f"{type(e).__name__}: {e}"
    if record:
        res["trace"] = trace
    return res


def episode_seeds(seed: int, i: int, bot: str) -> tuple:
    # common random numbers: every bot faces the same episode seeds; bots get their own decision RNG
    return derive_seed(seed, "episode", i), derive_seed(seed, "bot", bot, i)


def _chunk(args: tuple) -> List[Dict[str, Any]]:
    spec, bot, seed, idxs, tuning = args
    sim = make_sim(spec)
    try:
        try:
            man = manifest_for(spec, sim)
        except SimError as e:
            if spec.cabinet in cabinets.CABINETS:
                man = dict(cabinets.get(spec.cabinet).MANIFEST)
            else:
                return [{"bot": bot, "seed": episode_seeds(seed, i, bot)[0], "win": False, "score": 0, "survival": 0.0, "ticks": 0,
                         "fail_reasons": {}, "state_hash": None, "error": f"SimError: manifest: {e}"} for i in idxs]
        return [run_episode(sim, spec.cabinet, man, bot, *episode_seeds(seed, i, bot), tuning=tuning) for i in idxs]
    finally:
        sim.close()


def run_bot(spec: SimSpec, bot: str, seed: int, episodes: int, tuning: Optional[Dict[str, Any]] = None,
            jobs: int = 1) -> List[Dict[str, Any]]:
    idxs = list(range(episodes))
    parallel_ok = spec.kind in ("builtin", "stdio") or (spec.kind == "bridge" and any("{port}" in a for a in spec.launch))
    if jobs <= 1 or not parallel_ok or episodes < 40:
        return _chunk((spec, bot, seed, idxs, tuning))
    k = min(jobs, max(1, episodes // 20))
    parts = [idxs[i::k] for i in range(k)]
    specs = [replace(spec, port=spec.port + i) if spec.kind == "bridge" else spec for i in range(k)]
    import multiprocessing as mp
    import threading
    ctx = mp.get_context("fork" if threading.active_count() == 1 and "fork" in mp.get_all_start_methods() else "spawn")
    with ProcessPoolExecutor(max_workers=k, mp_context=ctx) as ex:
        chunks = list(ex.map(_chunk, [(sp, bot, seed, p, tuning) for sp, p in zip(specs, parts)]))
    by_seed: Dict[int, Dict[str, Any]] = {}
    for c, p in zip(chunks, parts):
        for i, r in zip(p, c):
            by_seed[i] = r
    return [by_seed[i] for i in idxs]


def wilson(k: int, n: int, z: float = 1.96) -> tuple:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (round(max(0.0, c - h), 4), round(min(1.0, c + h), 4))


def summarize(results: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(results)
    ok = [r for r in results if not r.get("error")]
    wins = sum(1 for r in ok if r["win"])
    scores = [r["score"] for r in ok] or [0]
    fails: Dict[str, int] = {}
    for r in ok:
        for k, v in r["fail_reasons"].items():
            fails[k] = fails.get(k, 0) + int(v)
    clear_ticks = [r["ticks"] for r in ok if r["win"]]
    return {"episodes": n, "errors": n - len(ok), "wins": wins, "win_rate": round(wins / n, 4) if n else 0.0,
            "win_ci95": wilson(wins, n), "mean_score": round(statistics.fmean(scores), 2),
            "sd_score": round(statistics.pstdev(scores), 2) if len(scores) > 1 else 0.0,
            "best_score": max(scores), "mean_survival": round(statistics.fmean([r["survival"] for r in ok]), 4) if ok else 0.0,
            "mean_clear_s": round(statistics.fmean(clear_ticks) / 60, 3) if clear_ticks else None,
            "timeouts": sum(1 for r in ok if r.get("timeout")),
            "fail_reasons": dict(sorted(fails.items(), key=lambda kv: -kv[1])),
            "error_samples": sorted({r["error"] for r in results if r.get("error")})[:3]}


def run_ladder(spec: SimSpec, seed: int, episodes: int, bots: Sequence[str] = LADDER,
               tuning: Optional[Dict[str, Any]] = None, jobs: int = 1, keep_episodes: bool = False) -> Dict[str, Any]:
    out: Dict[str, Any] = {"seed": seed, "episodes": episodes, "tuning": dict(tuning or {}), "bots": {}}
    for b in bots:
        rs = run_bot(spec, b.upper(), seed, episodes, tuning, jobs)
        s = summarize(rs)
        if keep_episodes:
            s["results"] = rs
        out["bots"][b.upper()] = s
    return out


def run_sweeps(spec: SimSpec, seed: int, episodes: int, sweeps: List[Dict[str, Any]], bot: str = "HUMAN-ISH",
               base_tuning: Optional[Dict[str, Any]] = None, jobs: int = 1, extra_bots: Sequence[str] = ()) -> List[Dict[str, Any]]:
    out = []
    for sw in sweeps:
        pts = []
        for pt in sw["points"]:
            tun = {**(base_tuning or {}), **pt["tuning"]}
            row = {"label": pt["label"], "tuning": pt["tuning"]}
            for b in [bot, *extra_bots]:
                s = summarize(run_bot(spec, b, seed, episodes, tun, jobs))
                row[b] = {"win_rate": s["win_rate"], "mean_score": s["mean_score"], "errors": s["errors"]}
            pts.append(row)
        out.append({"name": sw["name"], "bot": bot, "points": pts})
    return out


def determinism_trace(spec: SimSpec, seed: int, ticks: int = 600, tuning: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """reset + N steps driven by a seeded RANDOM bot; returns the final state_hash and a rolling digest."""
    from .seeds import canonical_hash
    sim = make_sim(spec)
    try:
        man = manifest_for(spec, sim)
        bot = make_bot("RANDOM", None, man, random.Random(derive_seed(seed, "det")))
        sim.reset(seed, tuning or {})
        hashes = []
        for i in range(ticks):
            if sim.is_done():
                sim.reset(derive_seed(seed, "det-reset", i), tuning or {})
            sim.step(bot.act(sim.observe()))
            if i % 60 == 59:
                hashes.append(sim.state_hash())
        return {"state_hash": sim.state_hash(), "rolling": canonical_hash(hashes), "ticks": ticks}
    finally:
        sim.close()
