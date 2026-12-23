"""Deterministic offline playtester backend (provider ``mock``): same interface as ChatClient, no network.

Scenarios (``--mock-scenario``):
  explore        sensible heuristic player: answers menus, follows the objective, visits places, talks to people
  stuck          pushes forward into whatever blocks it with varying args (trips the stuck detector, not the repeat detector)
  loop           alternates two harmless actions forever (trips the action-loop detector)
  malformed      first ``bad_turns`` replies are garbage but the repair re-prompt succeeds (tests recovery)
  malformed-hard every reply is garbage (the run aborts as llm_unusable)
  bug            like explore, and flags a bug at turn ``bug_turn``
  llm-error      raises a server LLMError at turn ``error_turn``
  done-early     says done:true at turn ``done_turn``
  plan           replays a list from --mock-plan FILE (JSON list of decision objects or raw strings)
"""
from __future__ import annotations

import json
import random
from typing import Any, Dict, List, Optional

from .client import ChatResult, LLMError, Totals
from .prompts import OBS_MARK, PLACES_MARK

SCENARIOS = ["explore", "stuck", "loop", "malformed", "malformed-hard", "bug", "llm-error", "done-early", "plan"]


def _tail_json(text: str, mark: str) -> Any:
    i = text.rfind(mark)
    if i < 0:
        return None
    line = text[i + len(mark):].split("\n", 1)[0]
    try:
        return json.loads(line)
    except ValueError:
        return None


def _text_of(msg: Dict[str, Any]) -> str:
    c = msg.get("content")
    if isinstance(c, list):
        return "".join(b.get("text", "") for b in c if isinstance(b, dict))
    return str(c or "")


def _goal_line(sysm: str) -> str:
    for ln in sysm.splitlines():
        if ln.startswith("Your goal:"):
            return ln
    return ""


class MockClient:
    def __init__(self, scenario: str = "explore", seed: int = 0, plan: Optional[List[Any]] = None, bad_turns: int = 2,
                 bug_turn: int = 5, error_turn: int = 3, done_turn: int = 4):
        if scenario not in SCENARIOS:
            raise ValueError(f"unknown mock scenario {scenario!r}; choose from {', '.join(SCENARIOS)}")
        if scenario == "plan" and not plan:
            raise ValueError("scenario 'plan' needs --mock-plan FILE with a non-empty JSON list")
        self.scenario, self.plan = scenario, list(plan or [])
        self.rng = random.Random(seed)
        self.bad_turns, self.bug_turn, self.error_turn, self.done_turn = bad_turns, bug_turn, error_turn, done_turn
        self.turn = 0
        self.model = "mock-playtester"
        self.totals = Totals()
        self.visited: List[str] = []
        self.talked: set = set()
        self.used: set = set()
        self.approached: set = set()
        self.obj_tries: Dict[str, int] = {}
        self.follow_objective = False
        self.name = "mock"
        self.vision_frames_seen = 0

    def __repr__(self) -> str:
        return f"MockClient(scenario={self.scenario!r})"

    def describe(self) -> Dict[str, Any]:
        return {"base_url": "mock://offline", "model": self.model, "scenario": self.scenario}

    # ------------------------------------------------------------------
    def chat(self, messages: List[Dict[str, Any]]) -> ChatResult:
        last = messages[-1]
        text = _text_of(last)
        if isinstance(last.get("content"), list):
            self.vision_frames_seen += sum(1 for b in last["content"] if isinstance(b, dict) and b.get("type") == "image_url")
        repair = text.startswith("Your last reply could not be used")
        if not repair:
            self.turn += 1
        t = self.turn
        obs = _tail_json(text, OBS_MARK) or {}
        sysm = _text_of(messages[0]) if messages and messages[0].get("role") == "system" else ""
        places = _tail_json(sysm, PLACES_MARK) or []
        self.follow_objective = "objective" in _goal_line(sysm).lower()
        out = self._decide(t, repair, obs, places)
        if not isinstance(out, str):
            out = json.dumps(out)
        pt = sum(len(_text_of(m)) for m in messages) // 4
        ct = max(1, len(out) // 4)
        res = ChatResult(out, {"prompt": pt, "completion": ct, "total": pt + ct}, 0.0, 1, self.model, "stop")
        tt = self.totals
        tt.calls += 1
        tt.prompt_tokens += pt
        tt.completion_tokens += ct
        tt.total_tokens += pt + ct
        tt.latencies.append(0.0)
        return res

    # ------------------------------------------------------------------
    def _decide(self, t: int, repair: bool, obs: Dict[str, Any], places: List[Dict[str, Any]]) -> Any:
        sc = self.scenario
        if sc == "plan":
            item = self.plan[(t - 1) % len(self.plan)] if not repair else self.plan[(t - 1) % len(self.plan)]
            return item
        if sc == "llm-error" and t >= self.error_turn:
            raise LLMError("mock server error (scenario llm-error)", "server", 500, 4)
        if sc == "malformed-hard":
            return "I think I should walk over there, but I'm not sure. {action: go_to"
        if sc == "malformed" and t <= self.bad_turns and not repair:
            return "Sure! I will go to the objective now. ```json {action go_to} ```"
        if sc == "stuck":
            return self._d("low", {"move": [0, -1], "frames": 10 + t, "buttons": {"sprint": True}}, "pushing forward")
        if sc == "loop":
            if t % 2:
                return self._d("low", {"look": [0.5, 0]}, "look right")
            return self._d("low", {"look": [-0.5, 0]}, "look left")
        d = self._explore(obs, places, self.follow_objective)
        if sc == "bug" and t == self.bug_turn:
            d["bug_flag"] = {"severity": "major", "summary": "mock: the prop at my feet has no collision"}
        if sc == "done-early" and t >= self.done_turn:
            d["done"] = True
            d["goal_met"] = True
        return d

    @staticmethod
    def _d(action: str, args: Dict[str, Any], thought: str = "", note: str = "") -> Dict[str, Any]:
        return {"action": action, "args": args, "thought": thought, "observation_note": note, "bug_flag": None, "done": False}

    def _explore(self, obs: Dict[str, Any], places: List[Dict[str, Any]], follow_objective: bool = False) -> Dict[str, Any]:
        """Heuristic player. NOTE obs.dialogue lingers on screen in the real game after a line is spoken, so it is never used to decide."""
        place = obs.get("place")
        if place and place not in self.visited:
            self.visited.append(place)
        if obs.get("menu"):
            ch = obs["menu"].get("choices") or []
            return self._d("choose", {"index": ch[0]["index"] if ch else 0}, "answer the menu")
        near = obs.get("nearby") or []
        by_id = {str(n.get("id")): n for n in near}
        ob = obs.get("objective") or {}
        tid = ob.get("target_id")
        if follow_objective and tid and self.obj_tries.get(str(tid), 0) < 3:
            dist = ob.get("target_dist")
            if dist is None or float(dist) > 2.5:
                self.obj_tries[str(tid)] = self.obj_tries.get(str(tid), 0) + (1 if dist is not None and float(dist) < 5 else 0)
                return self._d("go_to", {"target": "objective"}, "follow the objective")
            self.obj_tries[str(tid)] = self.obj_tries.get(str(tid), 0) + 1
            person = "talk" in ((by_id.get(str(tid)) or {}).get("verbs") or [])
            return self._d("talk" if person else "interact", {"id": str(tid)}, "do the objective")
        for n in near:
            if "talk" in (n.get("verbs") or []) and n.get("id") not in self.talked and (n.get("d") or 99) <= 12:
                if (n.get("d") or 0) > 3.0 and n["id"] not in self.approached:
                    self.approached.add(n["id"])
                    return self._d("go_to", {"target": n["id"], "gait": "walk"}, "walk up to " + str(n.get("name")))
                self.talked.add(n["id"])
                return self._d("talk", {"id": n["id"]}, "say hi")
        for n in near:
            verbs = [v for v in (n.get("verbs") or []) if v != "talk"]
            nid = str(n.get("id"))
            if verbs and n.get("kind") != "person" and nid not in self.used:
                if (n.get("d") or 0) > 2.5 and nid not in self.approached:
                    self.approached.add(nid)
                    return self._d("go_to", {"target": nid, "gait": "jog"}, "approach " + str(n.get("name")))
                self.used.add(nid)
                return self._d("interact", {"id": nid}, "use " + str(n.get("name")))
        unvisited = [p for p in places if p.get("id") not in self.visited]
        if unvisited:
            p = unvisited[0] if self.rng.random() < 0.5 else self.rng.choice(unvisited)
            return self._d("go_to", {"target": p["id"]}, "visit " + str(p.get("name") or p.get("id")))
        return self._d("wait", {"minutes": 5}, "nothing left to do", "explored everything reachable")
