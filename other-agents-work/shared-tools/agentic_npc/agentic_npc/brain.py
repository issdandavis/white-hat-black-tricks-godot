"""The NPC brain: perception -> memory -> goal selection (utility) -> GOAP plan -> action, one tick at a time.

Modes:
  * ``core``  needs + schedule + planner + seeded jitter only. This is exactly what the Godot addon
              (npc_brain.gd) runs, and the parity test checks the two agree decision-for-decision.
  * ``full``  core + perception, short/long-term memory (memory biases goal scores), chat partners and
              relationships, world-event effects, dialogue lines and periodic reflection.

House rule (TEAM_BOARD / npc.gd): NPC targets come only from their own data (schedule, home, world places),
never from the player's position. The player can be *perceived* (``player_present`` events), never targeted.
"""
from __future__ import annotations

import math
from typing import Sequence, Any, Dict, List, Optional

from . import catalog, timeutil
from .dialogue import DialogueBackend, LineRequest, TemplateBackend
from .errors import GuardrailViolation
from .memory import STORE_THRESHOLD, LongTermMemory, ShortTermMemory
from .definition import format_affordance
from . import gossip
from .planner import plan_need, validate_plan
from .rng import XorShift32

MODES = ("core", "full")
PLAYER_IDS = {"player", "jules"}


def r4(x: float) -> float:
    return round(float(x), 4)


class NpcBrain:
    def __init__(self, defn: Dict[str, Any], world, seed: int = 0, mode: str = "full",
                 tick_minutes: Optional[int] = None, dialogue: Optional[DialogueBackend] = None,
                 start_day: int = 1, start_minute: int = 360):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}, got {mode!r}")
        self.d = defn
        self.id: str = defn["id"]
        self.world = world
        self.mode = mode
        self.core = catalog.core()
        self.tick_minutes = int(self.core["tick_minutes"] if tick_minutes is None else tick_minutes)
        if not 1 <= self.tick_minutes <= 60:
            raise ValueError("tick_minutes must be 1..60")
        self.dt_h = self.tick_minutes / 60.0
        self.actions = catalog.actions_for(defn)
        self.need_order = [n for n in catalog.need_ids() if n in defn["needs"]]
        self.needs: Dict[str, float] = {n: float(defn["needs"][n]["start"]) for n in self.need_order}
        self.traits = defn["personality"]["traits"]
        self.tuning = defn["tuning"]
        self.seed = int(seed)
        self.rng = XorShift32.for_stream(seed, self.id)
        self.say_rng = XorShift32.for_stream(seed, self.id, "dialogue")
        self.dialogue = dialogue or TemplateBackend()
        self.facts: frozenset = frozenset()
        self.location: str = self._initial_place(start_day, start_minute)
        self.plan: Optional[List[Dict[str, str]]] = None
        self.step_idx = 0
        self.step_ticks = 0
        self.travel_left = 0
        self.moved = False  # a move started this tick (the game body is still walking there)
        self.goal: Optional[str] = None
        self.goal_entry: Optional[Dict[str, Any]] = None
        self.since_eval = 0
        self.sched_key = "\u0000unset"
        self.critical_handled: set = set()
        # full-mode state
        self.stm = ShortTermMemory(self.tuning["stm_capacity"])
        self.ltm = LongTermMemory(self.tuning["ltm_capacity"], self.tuning["memory_decay"])
        for k in defn["knowledge"]:
            self.ltm.seed(k["key"], k["fact"], k["importance"], k.get("need_hint"),
                         shareable=k.get("shareable", True), origin=self.id)
        self.rel: Dict[str, Dict[str, float]] = {r["target"]: {"affinity": float(r["affinity"]), "familiarity": float(r["familiarity"])}
                                                 for r in defn["relationships"]}
        self._prev_percepts: set = set()
        self.inbox: List[Dict[str, Any]] = []
        self.partner: Optional[str] = None
        self.lines_said = 0
        self.outbox: List[Dict[str, Any]] = []
        self.doing: Optional[str] = None          # action currently being performed (for decay_mult / commit)
        self.obj: Optional[Dict[str, Any]] = None  # smart object claimed for the current action (world.claim)
        self.obj_adv: Dict[str, Any] = {}          # that object's advertisement for the action's affordance
        self.names: Dict[str, str] = {}           # other NPC ids -> display names (set by the simulation)
        self._said_entries: set = set()
        self._started = False

    # ---------------------------------------------------------------- setup
    def _initial_place(self, day: int, minute: int) -> str:
        ident = self.d["identity"]
        e = self.schedule_entry(day, minute)
        for cand in (ident.get("start_place"), e["place"] if e else None, ident.get("home")):
            if cand and self.world.has(cand):
                return cand
        return self.world.place_ids[0]

    # ---------------------------------------------------------------- schedule
    def schedule_entry(self, day: int, minute: int) -> Optional[Dict[str, Any]]:
        wd_today = timeutil.weekday(self.world.start_weekday, day)
        wd_prev = timeutil.WEEKDAYS[(timeutil.WEEKDAYS.index(wd_today) + 6) % 7]
        for s in self.d["schedule"]:
            a, b = timeutil.parse_hhmm(s["from"]), timeutil.parse_hhmm(s["to"])
            if not timeutil.in_window(minute, a, b):
                continue
            wd = wd_prev if (a > b and minute < b) else wd_today
            if wd in s["days"]:
                return s
        return None

    # ---------------------------------------------------------------- utility
    def trait_mod(self, need: str) -> float:
        tn = _TRAIT_NEEDS.get(need)
        if not tn:
            return 1.0
        m = 0.5
        for trait in sorted(tn):
            m += tn[trait] * float(self.traits[trait])
        return m

    def drive_mult(self, need: str) -> float:
        m = 1.0
        for dr in self.d["drives"]:
            if dr["need"] == need:
                m *= float(dr["multiplier"])
        return m

    def evaluate(self, day: int, minute: int) -> List[Dict[str, Any]]:
        """Score every candidate goal (draws one jitter per goal, in canonical order) and attach plans."""
        c = self.core
        cands: List[Dict[str, Any]] = []
        rnd = float(self.tuning["randomness"])
        for n in self.need_order:
            spec = self.d["needs"][n]
            u = 1.0 - self.needs[n]
            if u < 0.0:
                u = 0.0
            urgency = math.pow(u, float(c["urgency_exponent"]))
            tm = self.trait_mod(n)
            dm = self.drive_mult(n)
            base = float(spec["weight"]) * urgency * tm * dm
            comp = {"weight": float(spec["weight"]), "urgency": urgency, "trait_mod": tm, "drive_mult": dm, "base": base}
            cands.append({"goal": n, "kind": "need", "components": comp})
        entry = self.schedule_entry(day, minute)
        if entry is not None:
            consc = float(self.traits["conscientiousness"])
            base = float(self.tuning["schedule_adherence"]) * (float(c["schedule_base"]) + float(c["schedule_conscientiousness"]) * consc)
            dm = self.drive_mult("schedule")
            pr = float(entry.get("priority", 1.0))
            base = base * dm * pr
            cands.append({"goal": "schedule", "kind": "schedule", "entry": entry["id"],
                          "components": {"adherence": float(self.tuning["schedule_adherence"]), "drive_mult": dm, "priority": pr, "base": base}})
        cands.append({"goal": "idle", "kind": "idle", "components": {"base": float(c["idle_base"])}})
        for cd in cands:
            comp = cd["components"]
            jitter = (self.rng.next_float() - 0.5) * 2.0 * rnd
            inertia = float(c["inertia"]) if (self.plan is not None and self.goal == cd["goal"]) else 0.0
            mem = self.ltm.need_bonus(cd["goal"]) if (self.mode == "full" and cd["kind"] == "need") else 0.0
            comp["inertia"] = inertia
            comp["memory"] = mem
            comp["jitter"] = jitter
            cd["total"] = comp["base"] + inertia + mem + jitter
            plan = self._plan_for(cd, entry, minute)
            cd["feasible"] = plan is not None
            cd["plan"] = plan["steps"] if plan else None
            cd["plan_cost"] = plan["cost"] if plan else None
        return cands

    def _plan_for(self, cd: Dict[str, Any], entry: Optional[Dict[str, Any]], minute: int) -> Optional[Dict[str, Any]]:
        if cd["kind"] == "need":
            bias = self._company_bias if self.mode == "full" else None
            return plan_need(cd["goal"], self.d, self.actions, self.world, self.location, self.facts, minute, self.core, bias)
        if cd["kind"] == "schedule":
            if not self.world.has(entry["place"]) or entry["action"] not in self.actions:
                return None
            sa = self.actions[entry["action"]]
            if sa["affordance"]:
                aff = format_affordance(sa["affordance"], self.d)
                if self.world.object_only(entry["place"], aff) and not self.world.objects_offering(entry["place"], aff, minute, self.id):
                    return None      # only smart objects offer it here and none is free/open right now
            dist = self.world.distance(self.location, entry["place"])
            cost = float(self.actions[entry["action"]]["cost"]) + (dist / float(self.d["identity"]["speed"]) / 60.0) * float(self.core["travel_cost_per_minute"])
            return {"steps": [{"action": entry["action"], "place": entry["place"]}], "cost": cost}
        return {"steps": [{"action": "idle", "place": self.location}], "cost": float(self.actions["idle"]["cost"])}

    def _company_bias(self, a: Dict[str, Any], place: str) -> float:
        """Full mode: social actions get cheaper where memory says liked NPCs hang out."""
        if "social" not in a["tags"]:
            return 0.0
        total = 0.0
        suffix = "@" + place
        for key, f in self.ltm.facts.items():
            if key.startswith("saw:") and key.endswith(suffix):
                who = key[4:-len(suffix)]
                aff = self.rel.get(who, {"affinity": 0.0})["affinity"]
                if aff > -0.2:
                    total += f["strength"] * (aff + 0.2)
        return -min(float(self.core["company_bonus"]), total * float(self.core["company_bonus"]))

    @staticmethod
    def pick(cands: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        best = None
        for cd in cands:
            if cd["feasible"] and (best is None or cd["total"] > best["total"]):
                best = cd
        return best

    # ---------------------------------------------------------------- tick
    def tick(self, tick: int, day: int, minute: int, presence: Dict[str, List[str]], active_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        ev: List[Dict[str, Any]] = []
        self.moved = False
        self.world.set_time(day)
        t = timeutil.fmt(day, minute)
        base = {"tick": tick, "t": t, "npc": self.id}
        E = lambda typ, **kw: ev.append({**base, "type": typ, **kw})  # noqa: E731
        decay_mult: Dict[str, float] = {}
        if self.mode == "full":
            self._perceive(tick, day, minute, presence, active_events, E, decay_mult)
        # needs decay
        amult = self.actions[self.doing]["decay_mult"] if self.doing else {}
        for n in self.need_order:
            v = self.needs[n] - float(self.d["needs"][n]["decay_per_hour"]) * self.dt_h * decay_mult.get(n, 1.0) * float(amult.get(n, 1.0))
            self.needs[n] = 0.0 if v < 0.0 else v
        # decide
        reason = self._decision_reason(day, minute)
        if reason is not None:
            self._decide(tick, day, minute, reason, E)
        # act
        self._execute(tick, day, minute, presence, E)
        if self.mode == "full":
            for k in self.ltm.decay_tick():
                E("forget", key=k)
            n = int(self.tuning["reflect_every_ticks"])
            if n > 0 and tick % n == n - 1:
                txt = self.dialogue.reflect(self.d, self.stm.recent(), self.say_rng)
                if txt:
                    key = f"reflection:d{day}:{minute:04d}"
                    self.ltm.reinforce(key, txt, 0.6, None, tick)
                    E("reflect", text=txt)
        return ev

    def _decision_reason(self, day: int, minute: int) -> Optional[str]:
        if self.travel_left > 0:
            return None
        e = self.schedule_entry(day, minute)
        key = e["id"] if e else ""
        for n in self.need_order:
            if self.needs[n] >= float(self.core["critical_threshold"]):
                self.critical_handled.discard(n)
        if self.plan is None:
            self.sched_key = key
            return "plan_done" if self._started else "start"
        committed = self.doing is not None and bool(self.actions[self.doing]["commit"])
        crit = float(self.core["commit_critical_threshold"] if committed else self.core["critical_threshold"])
        for n in self.need_order:
            if self.needs[n] < crit and self.goal != n and n not in self.critical_handled:
                self.critical_handled.add(n)
                self.sched_key = key
                return "critical:" + n
        if key != self.sched_key:
            self.sched_key = key
            if not committed:
                return "schedule_change"
        if (not committed and self.step_idx == len(self.plan) - 1
                and self.step_ticks >= int(self.actions[self.plan[self.step_idx]["action"]]["min_ticks"])
                and self.since_eval >= int(self.core["reconsider_ticks"])):
            return "reconsider"
        return None

    def _decide(self, tick: int, day: int, minute: int, reason: str, E) -> None:
        self._started = True
        self.since_eval = 0
        cands = self.evaluate(day, minute)
        best = self.pick(cands)
        if best is None:  # cannot happen while 'idle' is allowed, kept for safety
            return
        if reason == "reconsider":
            cur = next((c for c in cands if c["goal"] == self.goal), None)
            if cur is not None and cur["feasible"] and best["total"] < cur["total"] + float(self.core["hysteresis"]):
                return
            if best["goal"] == self.goal:
                return
        self._guard(best["plan"])
        same = (self.plan is not None and best["goal"] == self.goal and best["plan"] == self.plan[self.step_idx:])
        E("decide", reason=reason, goal=best["goal"], total=r4(best["total"]), plan=best["plan"],
          entry=best.get("entry"), needs={k: r4(v) for k, v in self.needs.items()}, kept_progress=same,
          candidates=[_cand_out(c) for c in sorted(cands, key=lambda c: (-c["total"], c["goal"]))])
        if same:
            self.plan = best["plan"]
            self.step_idx = 0
            if best["kind"] == "schedule":
                self.goal_entry = next(s for s in self.d["schedule"] if s["id"] == best["entry"])
            return
        if self.plan is not None and self.step_ticks > 0:
            E("act_end", action=self.plan[self.step_idx]["action"], place=self.location, ticks=self.step_ticks, interrupted=True,
              **self._obj_kw())
            self._release()
        self.goal = best["goal"]
        self.goal_entry = None
        if best["kind"] == "schedule":
            self.goal_entry = next(s for s in self.d["schedule"] if s["id"] == best["entry"])
        self.plan = best["plan"]
        self.step_idx = 0
        self.step_ticks = 0
        self.doing = None
        self.partner = None

    def _guard(self, steps: Optional[List[Dict[str, str]]]) -> None:
        probs = validate_plan(steps, self.world)
        if probs:
            raise GuardrailViolation(f"{self.id}: {'; '.join(probs)} (NPCs never seek the player)")

    def _execute(self, tick: int, day: int, minute: int, presence: Dict[str, List[str]], E) -> None:
        if self.plan is None:
            return
        step = self.plan[self.step_idx]
        if self.travel_left > 0:
            self.travel_left -= 1
            if self.travel_left == 0:
                self.location = step["place"]
                E("arrive", place=self.location)
            return
        if self.location != step["place"]:
            tm = self.world.travel_minutes(self.location, step["place"], float(self.d["identity"]["speed"]))
            ticks = max(1, int(math.ceil(tm / self.tick_minutes - 1e-9)))
            E("move", frm=self.location, to=step["place"], minutes=r4(tm))
            self.moved = True
            self.travel_left = ticks - 1
            if self.travel_left == 0:
                self.location = step["place"]
                E("arrive", place=self.location)
            return
        a = self.actions[step["action"]]
        final = self.step_idx == len(self.plan) - 1
        if self.step_ticks == 0:
            self.obj, self.obj_adv = None, {}
            if a["affordance"]:
                aff = format_affordance(a["affordance"], self.d)
                if self.world.object_only(self.location, aff):
                    o = self.world.claim(self.location, aff, minute, self.id)
                    if o is None:      # raced: the object filled up / closed since planning
                        E("blocked", action=a["id"], place=self.location, affordance=aff)
                        self.plan = None
                        self.goal = None
                        self.goal_entry = None
                        self.step_idx = 0
                        self.step_ticks = 0
                        self.doing = None
                        self.partner = None
                        return
                else:
                    o = self.world.claim(self.location, aff, minute, self.id)   # optional bonus object, if one is free
                if o is not None:
                    self.obj, self.obj_adv = o, self.world.advert(o, aff)
            fs = set(self.facts) - set(a["del"])
            fs |= set(a["post"])
            self.facts = frozenset(fs)
            self.doing = a["id"]
            E("act", action=a["id"], place=self.location, goal=self.goal, **self._obj_kw())
            if self.obj is not None:
                E("use_object", object=self.obj["id"], action=a["id"], place=self.location)
            if self.mode == "full":
                self._on_act_start(a, tick, day, minute, presence, E)
        scale = 1.0
        if self.mode == "full" and "social" in a["tags"] and not self.partner:
            scale = 0.3   # talking to nobody only helps a little
        for n in self.need_order:
            r = a["needs"].get(n, 0.0)
            if self.obj is not None:
                if r > 0:
                    r = float(r) * float(self.obj_adv.get("mult", {}).get(n, 1.0))
                r = float(r) + float(self.obj_adv.get("needs", {}).get(n, 0.0))
            if r:
                v = self.needs[n] + float(r) * self.dt_h * (scale if r > 0 else 1.0)
                self.needs[n] = 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)
        if self.mode == "full" and a["id"] == "chat" and self.partner:
            self._chat_tick(tick)
        self.step_ticks += 1
        self.since_eval += 1
        done = False
        if self.step_ticks >= int(a["max_ticks"]):
            done = True
        elif self.step_ticks >= int(a["min_ticks"]):
            if not final:
                done = True
            elif self.goal in self.needs:
                done = self.needs[self.goal] >= float(self.core["satisfied_threshold"])
            elif self.goal == "idle":
                done = True
            elif self.goal == "schedule":
                e = self.schedule_entry(day, minute)
                done = e is None or self.goal_entry is None or e["id"] != self.goal_entry["id"]
        if done:
            E("act_end", action=a["id"], place=self.location, ticks=self.step_ticks, interrupted=False, **self._obj_kw())
            self._release()
            self.doing = None
            self.step_idx += 1
            self.step_ticks = 0
            if self.step_idx >= len(self.plan):
                self.plan = None
                self.goal = None
                self.goal_entry = None
                self.step_idx = 0
                self.partner = None

    def _obj_kw(self) -> Dict[str, Any]:
        return {"object": self.obj["id"]} if self.obj is not None else {}

    def _release(self) -> None:
        if self.obj is not None:
            self.world.release(self.obj["id"], self.id)
        self.obj, self.obj_adv = None, {}

    # ---------------------------------------------------------------- full mode
    def _perceive(self, tick, day, minute, presence, events, E, decay_mult) -> None:
        here = None if self.travel_left > 0 else self.location
        percepts: List[Dict[str, Any]] = []
        if here is not None:
            for other in presence.get(here, []):
                if other == self.id:
                    continue
                r = self.rel.get(other, {"affinity": 0.0, "familiarity": 0.0})
                imp = min(1.0, 0.15 + 0.4 * r["familiarity"] + 0.3 * abs(r["affinity"]))
                percepts.append({"key": f"saw:{other}@{here}", "kind": "saw", "who": other, "importance": imp, "need_hint": "social" if r["affinity"] > 0.3 else None,
                                 "summary": f"saw {self.names.get(other, other)} at {_pl(self.world, here)}"})
        for e in events:
            if not self.world.event_reaches(e, here):
                continue
            for n, m in (e.get("need_decay_mult") or {}).items():
                decay_mult[n] = decay_mult.get(n, 1.0) * float(m)
            percepts.append({"key": f"event:{e['type']}@{here}", "kind": "event", "type": e["type"], "event": e["id"],
                             "importance": float(e.get("importance", 0.5)), "need_hint": e.get("need_hint"),
                             "summary": e.get("text") or f"{e['type'].replace('_', ' ')} at {_pl(self.world, here)}"})
        for m in sorted(self.inbox, key=lambda m: (m["from"], m["tick"])):
            r = self.rel.setdefault(m["from"], {"affinity": 0.0, "familiarity": 0.0})
            r["familiarity"] = min(1.0, r["familiarity"] + 0.01)
            if "social" in self.needs:
                self.needs["social"] = min(1.0, self.needs["social"] + 0.1 * self.dt_h)
            percepts.append({"key": f"chat:{m['from']}", "kind": "chatted", "who": m["from"], "importance": min(1.0, 0.35 + 0.3 * r["familiarity"]),
                             "need_hint": "social", "summary": f"chatted with {self.names.get(m['from'], m['from'])}"})
        heard = sorted((m for m in self.inbox if "fact" in m), key=lambda m: (m["from"], m["tick"]))
        self.inbox = []
        for m in heard:
            self._hear_gossip(m, tick, E)
        keys = set()
        for p in percepts:
            keys.add(p["key"])
            onset = p["key"] not in self._prev_percepts
            self.stm.add({"tick": tick, **{k: v for k, v in p.items() if k != "key"}, "key": p["key"]})
            if onset:
                E("perceive", what=p["key"], summary=p["summary"], importance=r4(p["importance"]))
                if p["kind"] == "event":
                    pool = "player_present" if p["type"] == "player_present" else p["type"]
                    self._say(pool, tick, day, minute, E, chance=True)
            if p["importance"] >= STORE_THRESHOLD:
                new, evicted = self.ltm.reinforce(p["key"], p["summary"], p["importance"], p.get("need_hint"), tick)
                if new:
                    E("remember", key=p["key"], text=p["summary"], importance=r4(p["importance"]))
                for k in evicted:
                    E("forget", key=k)
        self._prev_percepts = keys

    def _hear_gossip(self, m: Dict[str, Any], tick: int, E) -> None:
        p = m.get("fact")
        if not gossip.valid_packet(p) or p.get("told_by") != m["from"]:
            return
        status, evicted = self.ltm.learn_gossip(p, tick)
        if status in ("learned", "stronger"):
            E("gossip", key=p["key"], text=p["text"], told_by=p["told_by"], origin=p["origin"], hops=p["hops"],
              confidence=p["confidence"], status=status)
        for k in evicted:
            E("forget", key=k)

    def _on_act_start(self, a, tick, day, minute, presence, E) -> None:
        if a["id"] == "chat":
            here = presence.get(self.location, [])
            others = [o for o in here if o != self.id]
            if others:
                def k(o):
                    r = self.rel.get(o, {"affinity": 0.0, "familiarity": 0.0})
                    return (-(r["affinity"] + r["familiarity"]), o)
                self.partner = sorted(others, key=k)[0]
                E("chat", partner=self.partner, place=self.location)
        fixed = None
        if self.goal == "schedule" and self.goal_entry and self.goal_entry.get("line") and self.step_idx == len(self.plan) - 1:
            k = (day, self.goal_entry["id"])
            if k not in self._said_entries:      # authored schedule lines are said once per block per day
                self._said_entries.add(k)
                fixed = self.goal_entry["line"]
        self._say(a["line_pool"], tick, day, minute, E, chance=fixed is None, fixed=fixed)

    def _chat_tick(self, tick: int) -> None:
        r = self.rel.setdefault(self.partner, {"affinity": 0.0, "familiarity": 0.0})
        r["familiarity"] = min(1.0, r["familiarity"] + 0.02)
        a = r["affinity"] + 0.01 * (float(self.traits["agreeableness"]) - 0.4)
        r["affinity"] = max(-1.0, min(1.0, a))
        msg: Dict[str, Any] = {"to": self.partner, "from": self.id, "tick": tick}
        if self.step_ticks == 0:      # one fact per chat (on the chat's first tick)
            f = gossip.pick_fact(self.ltm.facts, self.seed, self.id, self.partner, tick)
            if f is not None:
                msg["fact"] = gossip.make_packet(f, self.id)
        self.outbox.append(msg)

    def _say(self, pool, tick, day, minute, E, chance=True, fixed=None) -> None:
        roll = self.say_rng.next_float()
        if chance and roll >= float(self.tuning["chattiness"]):
            return
        ctx = {"name": self.d["identity"]["display_name"], "place": _pl(self.world, self.location),
               "time": timeutil.fmt_hhmm(minute)}
        if self.partner:
            ctx["partner"] = self.names.get(self.partner, self.partner)
        mem = [f["text"] for f in self.ltm.top(4)]
        res = self.dialogue.line(LineRequest(self.d, pool, ctx, mem, fixed), self.say_rng)
        if res and res.text:
            self.lines_said += 1
            E("say", pool=pool, text=res.text, source=res.source, partner=self.partner)

    # ---------------------------------------------------------------- snapshots
    # ------------------------------------------------------------------ game intent (mirrors npc_brain.gd make_intent)
    def current_place(self) -> str:
        if self.plan is not None and self.step_idx < len(self.plan):
            return self.plan[self.step_idx]["place"]
        return self.location

    def intent(self, nearby: Sequence[str] = ()) -> Dict[str, Any]:
        """The brain's state as the game-facing intent: go_to(marker) | talk_to(id) | play(gesture) | idle.
        nearby = NPC ids at the same marker. HARD RULE: never targets the player (check_intent)."""
        marker = self.world.engine_spot(self.current_place())
        if self.moved or (self.plan is not None and self.step_idx < len(self.plan) and (
                self.travel_left > 0 or self.location != self.plan[self.step_idx]["place"])):
            it = {"type": "go_to", "marker": marker, "place": self.location if self.moved and self.travel_left == 0 else self.current_place()}
        elif not self.doing:
            it = {"type": "idle", "marker": marker}
        else:
            it = None
            if self.doing == "chat":
                aff = {r["target"]: float(r["affinity"]) for r in self.d["relationships"]}
                best, best_aff = "", float("-inf")
                for other in sorted(str(x) for x in nearby):
                    if other == self.id or _is_forbidden_target(other):
                        continue
                    if aff.get(other, 0.0) > best_aff:
                        best, best_aff = other, aff.get(other, 0.0)
                if best:
                    it = {"type": "talk_to", "id": best, "marker": marker, "action": self.doing}
            if it is None:
                g = self.actions[self.doing].get("gesture", "gesture")
                it = ({"type": "idle", "marker": marker, "action": self.doing} if not g
                      else {"type": "play", "gesture": g, "marker": marker, "action": self.doing})
            if self.obj is not None:      # smart object in use (additive keys; absent when no object)
                it["object"] = self.obj["id"]
                if self.obj.get("engine_object"):
                    it["engine_object"] = self.obj["engine_object"]
        return check_intent(it, self.world)

    def snapshot(self) -> Dict[str, Any]:
        return {"location": self.location, "goal": self.goal, "needs": {k: r4(v) for k, v in self.needs.items()},
                "facts": sorted(self.facts),
                **({"object": self.obj["id"]} if self.obj is not None else {}),
                "relationships": {k: {"affinity": r4(v["affinity"]), "familiarity": r4(v["familiarity"])} for k, v in sorted(self.rel.items())},
                "top_memories": [{"key": f["key"], "text": f["text"], "strength": r4(f["strength"]), "importance": r4(f["importance"]), "count": f["count"]}
                                 for f in self.ltm.top(6)],
                **({"heard": [{"key": f["key"], "told_by": f["told_by"], "origin": f["origin"], "hops": f["hops"],
                               "confidence": f["confidence"]}
                              for f in sorted(self.ltm.facts.values(), key=lambda f: f["key"]) if f.get("heard")]}
                   if any(f.get("heard") for f in self.ltm.facts.values()) else {})}


_TRAIT_NEEDS = catalog.load_catalog()["trait_needs"]
INTENT_TYPES = ("go_to", "talk_to", "play", "idle")


def _is_forbidden_target(s: str) -> bool:
    from .definition import FOLLOW_RE, _mentions_player
    return _mentions_player(s) or FOLLOW_RE.search(s) is not None


def check_intent(it: Dict[str, Any], world) -> Dict[str, Any]:
    """HARD RULE gate: raise GuardrailViolation for any intent aimed at the player (the tools fail loudly;
    the GDScript twin logs an error and returns idle instead, so the shipped game never crashes)."""
    typ = it.get("type")
    if typ not in INTENT_TYPES:
        raise GuardrailViolation(f"unknown intent type {typ!r}")
    if _is_forbidden_target(str(it.get("marker", ""))) or _is_forbidden_target(str(it.get("place", ""))):
        raise GuardrailViolation(f"intent {it} targets the player; NPCs never follow Jules")
    if typ == "talk_to" and _is_forbidden_target(str(it.get("id", ""))):
        raise GuardrailViolation(f"talk_to {it.get('id')!r} targets the player; NPCs never follow Jules")
    if typ == "go_to" and not world.has(str(it.get("place", ""))):
        raise GuardrailViolation(f"go_to {it.get('place')!r} is not a world place")
    return it


def _pl(world, pid: Optional[str]) -> str:
    if pid is None:
        return "the road"
    p = world.places.get(pid)
    return (p.get("label") if p else None) or pid.replace("_", " ")


def _cand_out(c: Dict[str, Any]) -> Dict[str, Any]:
    out = {"goal": c["goal"], "total": r4(c["total"]), "feasible": c["feasible"],
           "components": {k: r4(v) for k, v in c["components"].items()}, "plan": c["plan"]}
    if c.get("entry"):
        out["entry"] = c["entry"]
    if c.get("plan_cost") is not None:
        out["plan_cost"] = r4(c["plan_cost"])
    return out
