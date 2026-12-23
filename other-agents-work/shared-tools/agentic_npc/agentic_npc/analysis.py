"""Turn a simulation log into per-tick states and summary stats (used by report, inspect and diff)."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Union

from .errors import DefinitionError, Issue
from .sim import LOG_FORMAT


def load_log(src: Union[str, Path, Dict[str, Any]]) -> Dict[str, Any]:
    if isinstance(src, dict):
        log = src
        name = "<log>"
    else:
        p = Path(src)
        name = str(p)
        if not p.is_file():
            raise DefinitionError(name, [Issue("$", "log file not found")])
        try:
            with open(p, encoding="utf-8") as f:
                log = json.load(f)
        except json.JSONDecodeError as e:
            raise DefinitionError(name, [Issue(f"line {e.lineno}", f"invalid JSON: {e.msg}")]) from None
    if not isinstance(log, dict) or log.get("format") != LOG_FORMAT:
        raise DefinitionError(name, [Issue("$.format", f"not an agentic_npc log (expected format '{LOG_FORMAT}')")])
    for k in ("meta", "npcs", "events", "final"):
        if k not in log:
            raise DefinitionError(name, [Issue("$", f"log is missing '{k}'")])
    return log


def per_tick(log: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
    """{npc: [{tick, t, goal, activity, place}] for every tick} reconstructed from events."""
    T = int(log["meta"]["ticks"])
    by: Dict[str, Dict[int, List[Dict[str, Any]]]] = {}
    times: Dict[int, str] = {}
    for e in log["events"]:
        by.setdefault(e["npc"], {}).setdefault(e["tick"], []).append(e)
        times[e["tick"]] = e["t"]
    out: Dict[str, List[Dict[str, Any]]] = {}
    for npc in sorted(log["npcs"]):
        st = {"goal": None, "activity": "idle", "place": log["npcs"][npc]["start"]["location"]}
        rows = []
        evs = by.get(npc, {})
        for t in range(T):
            for e in evs.get(t, []):
                ty = e["type"]
                if ty == "decide":
                    st["goal"] = e["goal"]
                elif ty == "move":
                    st["activity"] = "walking"
                elif ty == "arrive":
                    st["place"] = e["place"]
                    st["activity"] = "arrived"
                elif ty == "act":
                    st["activity"] = e["action"]
                    st["place"] = e["place"]
                elif ty == "act_end":
                    st["activity"] = "between"
            rows.append({"tick": t, "t": times.get(t, ""), **st})
            if st["activity"] in ("arrived",):
                st["activity"] = "between"
        out[npc] = rows
    return out


def shares(rows: List[Dict[str, Any]], key: str) -> Dict[str, float]:
    c = Counter(str(r[key]) for r in rows)
    n = max(1, len(rows))
    return {k: v / n for k, v in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))}


def npc_events(log: Dict[str, Any], npc: str, types=None) -> List[Dict[str, Any]]:
    return [e for e in log["events"] if e["npc"] == npc and (types is None or e["type"] in types)]
