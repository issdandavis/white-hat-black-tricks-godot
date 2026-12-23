"""Skatepark NPC Reactions & Day-Cycle Hangout Engine.

Deterministic: the whole session is a pure function of
(seed, time_of_day changes, skate events). Randomness only comes from
``XorShift32.for_stream(seed, event_index, npc_id, purpose)``, the same
pattern as ``agentic_npc.rng``.

No third-party dependencies.
"""
from __future__ import annotations

import copy
import json
import math
from typing import Any, Dict, List, Optional

from .rng import XorShift32
from .roster import (ACTIVITIES, ADJACENCY, AUDIO_CUES, BARKS, CAST, CLIPS, PHASES, PHASE_INFO,
                     SCHEMA_VERSION, TUNING, ZONE_IDS, ZONES)

PAYLOAD_KEYS = ["npc_id", "target_zone", "facing_target", "reaction_type", "intensity", "bark_text",
                "animation_clip_id", "emotion_tag", "duration_s", "audio_cue"]
EVENT_TYPES = ["trick_landed", "trick_combo_milestone", "bail", "carve_line", "near_miss"]
BAIL_SEVERITIES = ["minor", "hard"]


class SkateEventError(ValueError):
    """Raised for malformed skate events."""


def _dist(a: str, b: str) -> float:
    (ax, az), (bx, bz) = ZONES[a]["pos"], ZONES[b]["pos"]
    return math.hypot(ax - bx, az - bz)


def _r3(x: float) -> float:
    return round(float(x) + 0.0, 3)


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def zone_visible(npc_zone: str, event_zone: str) -> bool:
    """Line of sight: same zone or adjacent zones within sight radius."""
    if npc_zone == event_zone:
        return True
    if event_zone in ADJACENCY.get(npc_zone, []):
        return _dist(npc_zone, event_zone) <= TUNING["sight_radius_m"]
    return False


class SkateparkNPCEngine:
    def __init__(self, seed: int = 1, time_of_day: str = "morning"):
        if time_of_day not in PHASES:
            raise ValueError(f"unknown time_of_day {time_of_day!r}; expected one of {PHASES}")
        self.seed = int(seed)
        self.phase = time_of_day
        self.time_s = 0.0
        self.event_index = 0
        self.crowd_hype = float(PHASE_INFO[self.phase]["base_energy"])
        self.combo_count = 0
        self.last_land_t: Optional[float] = None
        self._bark_history: Dict[str, List[int]] = {}
        self._last_bark_text: str = ""
        self._last_ambient_t: float = -1e9
        self._ambient_counter: int = 0
        self.memory: Dict[str, Any] = {
            "tricks_landed": 0,
            "bails_total": 0,
            "clean_streak": 0,
            "bail_streak": 0,
            "best_combo": 0,
            "last_bail_t": None,
            "zone_lands": {},
        }
        self.npcs: Dict[str, Dict[str, Any]] = {}
        for c in CAST:
            self.npcs[c["npc_id"]] = {
                "present": False, "zone": None, "activity": None,
                "busy_until": 0.0, "busy_kind": None, "busy_zone": None,
                "cooldowns": {}, "last_reaction_t": None,
            }
        self._apply_schedule()

    # ------------------------------------------------------------ helpers
    @staticmethod
    def cast_by_id(npc_id: str) -> Dict[str, Any]:
        for c in CAST:
            if c["npc_id"] == npc_id:
                return c
        raise KeyError(npc_id)

    def _stream(self, npc_id: str, purpose: str) -> XorShift32:
        return XorShift32.for_stream(self.seed, self.event_index, npc_id, purpose)

    def _scheduled(self, npc_id: str):
        return self.cast_by_id(npc_id)["schedule"][self.phase]

    def _apply_schedule(self) -> List[Dict[str, Any]]:
        """Snap every NPC to its schedule for the current phase; return moves."""
        moves = []
        for c in CAST:
            nid = c["npc_id"]
            st = self.npcs[nid]
            slot = c["schedule"][self.phase]
            before = (st["present"], st["zone"], st["activity"])
            if slot is None:
                st.update(present=False, zone=None, activity=None)
            else:
                st.update(present=True, zone=slot[0], activity=slot[1])
            st.update(busy_until=0.0, busy_kind=None, busy_zone=None)
            after = (st["present"], st["zone"], st["activity"])
            if before != after:
                moves.append({"npc_id": nid, "from": {"present": before[0], "zone": before[1], "activity": before[2]},
                              "to": {"present": after[0], "zone": after[1], "activity": after[2]}})
        return moves

    def _advance_time(self, t: Optional[float]) -> None:
        if t is None:
            return
        t = float(t)
        if t < self.time_s:
            raise SkateEventError(f"event time {t} is before current time {self.time_s}")
        dt = t - self.time_s
        self.time_s = t
        base = float(PHASE_INFO[self.phase]["base_energy"])
        if self.crowd_hype > base:
            self.crowd_hype = max(base, self.crowd_hype - TUNING["hype_decay_per_s"] * dt)
        # busy NPCs return to their hangout after their cooldown
        for st in self.npcs.values():
            if st["busy_kind"] and self.time_s >= st["busy_until"]:
                st.update(busy_kind=None, busy_zone=None)
        if self.last_land_t is not None and self.time_s - self.last_land_t > TUNING["combo_window_s"] and self.combo_count:
            self.combo_count = 0

    def _on_cooldown(self, nid: str, channel: str) -> bool:
        until = self.npcs[nid]["cooldowns"].get(channel)
        return until is not None and self.time_s < until

    def _set_cooldown(self, nid: str, channel: str) -> None:
        self.npcs[nid]["cooldowns"][channel] = self.time_s + TUNING["cooldown_s"][channel]

    def _bark(self, nid: str, key: str, trick: str = "", zone: str = "") -> str:
        pool = BARKS[key]
        if not pool:
            return ""
        window = min(len(pool) - 1, int(TUNING.get("bark_recency_window", 6)))
        hist = self._bark_history.setdefault(key, [])
        recent = set(hist[-window:]) if window > 0 else set()
        candidates = [i for i in range(len(pool)) if i not in recent]
        if not candidates:
            candidates = list(range(len(pool)))
        name = self.cast_by_id(nid)["name"].split()[0]
        zlabel = ZONES[zone]["label"].lower() if zone else "spot"

        def _fmt(raw: str) -> str:
            return raw.replace("{trick}", trick or "trick").replace("{name}", name).replace("{zone}", zlabel)

        if self._last_bark_text and len(candidates) > 1:
            non_dup = [i for i in candidates if _fmt(pool[i]) != self._last_bark_text]
            if non_dup:
                candidates = non_dup

        idx = self._stream(nid, "bark:" + key).choice(candidates)
        hist.append(idx)
        if len(hist) > max(len(pool), 8):
            del hist[:-max(len(pool), 8)]
        rendered = _fmt(pool[idx])
        if rendered:
            self._last_bark_text = rendered
        return rendered

    def session_reputation(self) -> Dict[str, Any]:
        """Fable-inspired living session reputation and memory summary."""
        m = self.memory
        zl = m["zone_lands"]
        sig_zone = None
        if zl:
            best_z = sorted(zl.items(), key=lambda kv: (-kv[1], kv[0]))[0]
            if best_z[1] >= 2:
                sig_zone = best_z[0]
        comeback = (
            m["last_bail_t"] is not None
            and m["clean_streak"] == 1
            and (self.time_s - float(m["last_bail_t"])) <= float(TUNING.get("comeback_window_s", 35.0))
        )
        if comeback:
            tier = "comeback_kid"
        elif m["best_combo"] >= 5 or m["clean_streak"] >= 4:
            tier = "local_legend"
        elif m["bail_streak"] >= 2:
            tier = "rough_session"
        elif m["clean_streak"] >= 2 or m["tricks_landed"] >= 3:
            tier = "dialed_in"
        else:
            tier = "new_face"
        return {
            "tier": tier,
            "tricks_landed": m["tricks_landed"],
            "bails_total": m["bails_total"],
            "clean_streak": m["clean_streak"],
            "bail_streak": m["bail_streak"],
            "best_combo": m["best_combo"],
            "signature_zone": sig_zone,
        }

    def _payload(self, nid: str, target_zone: str, facing: str, rtype: str, intensity: float,
                 bark_key: Optional[str], clip_slot: str, emotion: str, duration: float,
                 trick: str = "", audio_key: Optional[str] = None) -> Dict[str, Any]:
        return {
            "npc_id": nid,
            "target_zone": target_zone,
            "facing_target": facing,
            "reaction_type": rtype,
            "intensity": _r3(_clamp(intensity)),
            "bark_text": self._bark(nid, bark_key, trick, target_zone) if bark_key else "",
            "animation_clip_id": CLIPS[clip_slot],
            "emotion_tag": emotion,
            "duration_s": _r3(duration),
            "audio_cue": AUDIO_CUES[audio_key or bark_key] if (audio_key or bark_key) else "",
        }

    def present_npcs(self) -> List[str]:
        return [n for n in self.npcs if self.npcs[n]["present"]]

    def crowd(self) -> Dict[str, Any]:
        pres = self.present_npcs()
        by_zone: Dict[str, int] = {z: 0 for z in ZONE_IDS}
        by_activity: Dict[str, int] = {a: 0 for a in ACTIVITIES}
        for n in pres:
            st = self.npcs[n]
            by_zone[st["busy_zone"] or st["zone"]] += 1
            by_activity[st["activity"]] += 1
        return {"phase": self.phase, "present": len(pres), "present_ids": pres,
                "density": _r3(len(pres) / len(CAST)), "energy": _r3(self.crowd_hype),
                "by_zone": by_zone, "by_activity": by_activity}

    # ------------------------------------------------------------ API
    def set_time_of_day(self, phase: str, t: Optional[float] = None) -> Dict[str, Any]:
        if phase not in PHASES:
            raise ValueError(f"unknown time_of_day {phase!r}; expected one of {PHASES}")
        self._advance_time(t)
        self.event_index += 1
        prev = self.phase
        self.phase = phase
        moves = self._apply_schedule()
        self.crowd_hype = float(PHASE_INFO[phase]["base_energy"])
        self.combo_count = 0
        reactions = []
        for m in moves:
            nid = m["npc_id"]
            to = m["to"]
            if not to["present"]:
                reactions.append(self._payload(nid, m["from"]["zone"] or ZONE_IDS[0], "exit", "leave_park", 0.2,
                                               None, "walk", "calm", 3.0))
                continue
            if not m["from"]["present"]:
                rtype, facing = "arrive_park", to["zone"]
            else:
                rtype, facing = "rotate_hangout", to["zone"]
            slot = "idle_" + to["activity"]
            reactions.append(self._payload(nid, to["zone"], facing, rtype, 0.3, None, "walk", "relaxed", 4.0))
            reactions[-1]["idle_clip_id"] = CLIPS[slot]
            reactions[-1]["activity"] = to["activity"]
        return {"kind": "time_of_day", "t": _r3(self.time_s), "event_index": self.event_index,
                "from_phase": prev, "phase": phase, "moves": moves, "reactions": reactions,
                "crowd": self.crowd()}

    def handle_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        ev = self._validate(event)
        self._advance_time(ev.get("t"))
        self.event_index += 1
        etype = ev["type"]
        if etype == "trick_landed":
            reactions, meta = self._trick(ev)
        elif etype == "trick_combo_milestone":
            reactions, meta = self._milestone(ev)
        elif etype == "bail":
            reactions, meta = self._bail(ev)
        else:
            reactions, meta = self._pass_by(ev)
        out = {"kind": "skate_event", "t": _r3(self.time_s), "event_index": self.event_index,
               "phase": self.phase, "event": ev, "reactions": reactions,
               "reputation": self.session_reputation(), "crowd": self.crowd()}
        out.update(meta)
        return out

    # ------------------------------------------------------------ validation
    @staticmethod
    def _validate(event: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(event, dict):
            raise SkateEventError("event must be a dict")
        ev = dict(event)
        etype = ev.get("type")
        if etype not in EVENT_TYPES:
            raise SkateEventError(f"unknown event type {etype!r}; expected one of {EVENT_TYPES}")
        zone = ev.get("zone")
        if zone not in ZONES:
            raise SkateEventError(f"unknown zone {zone!r}; expected one of {ZONE_IDS}")
        if "t" in ev and ev["t"] is not None:
            try:
                ev["t"] = float(ev["t"])
            except (TypeError, ValueError):
                raise SkateEventError("t must be a number")
        if etype == "trick_landed":
            ev["trick"] = str(ev.get("trick", "trick"))
            if "combo" in ev and ev["combo"] is not None:
                ev["combo"] = max(1, int(ev["combo"]))
            ev["air_height"] = max(0.0, float(ev.get("air_height", 0.0)))
            ev["cleanliness"] = _clamp(float(ev.get("cleanliness", 0.8)))
        elif etype == "trick_combo_milestone":
            ev["combo"] = max(1, int(ev.get("combo", 3)))
            ev["trick"] = str(ev.get("trick", "combo"))
        elif etype == "bail":
            sev = ev.get("severity", "minor")
            if sev not in BAIL_SEVERITIES:
                raise SkateEventError(f"unknown bail severity {sev!r}; expected one of {BAIL_SEVERITIES}")
            ev["severity"] = sev
            ev["board_flew"] = bool(ev.get("board_flew", False))
        ev.setdefault("player_id", "player")
        return ev

    # ------------------------------------------------------------ reactions
    def _visible_present(self, zone: str) -> List[str]:
        return [n for n in self.present_npcs() if zone_visible(self.npcs[n]["zone"], zone)]

    def _trick(self, ev):
        zone, trick = ev["zone"], ev["trick"]
        if "combo" in ev and ev["combo"] is not None:
            self.combo_count = ev["combo"]
        else:
            if self.last_land_t is not None and self.time_s - self.last_land_t <= TUNING["combo_window_s"]:
                self.combo_count += 1
            else:
                self.combo_count = 1
        self.last_land_t = self.time_s
        combo = self.combo_count
        self.memory["tricks_landed"] += 1
        self.memory["clean_streak"] += 1
        self.memory["bail_streak"] = 0
        self.memory["best_combo"] = max(self.memory["best_combo"], combo)
        self.memory["zone_lands"][zone] = self.memory["zone_lands"].get(zone, 0) + 1
        rep = self.session_reputation()
        rep_bark_used = False
        air, clean = ev["air_height"], ev["cleanliness"]
        quality = 0.25 + 0.35 * clean + 0.25 * _clamp(air / 2.0) + 0.15 * _clamp((combo - 1) / 4.0)
        big = air >= TUNING["big_air_m"] or combo >= 3 or clean >= 0.95
        reactions, throttled = [], []
        for nid in self._visible_present(zone):
            c = self.cast_by_id(nid)
            st = self.npcs[nid]
            if self._on_cooldown(nid, "trick"):
                throttled.append(nid)
                continue
            same = st["zone"] == zone
            intensity = _clamp(quality * (0.45 + 0.55 * c["hype"]) * (1.0 if same else 0.8)
                               + 0.15 * self.crowd_hype)
            if c["filmer"] >= 0.6 and (big or air >= TUNING["big_clip_air_m"]):
                p = self._payload(nid, zone, ev["player_id"], "film_clip", max(intensity, 0.6), "film",
                                  "film", "focused", 3.0, trick)
            elif intensity >= 0.7:
                key = "cheer_big" if big else "cheer"
                if not rep_bark_used:
                    if rep["tier"] == "comeback_kid":
                        key = "rep_comeback"
                        rep_bark_used = True
                    elif rep["tier"] == "local_legend" and self.memory["clean_streak"] >= 4:
                        key = "rep_legend"
                        rep_bark_used = True
                    elif rep["signature_zone"] == zone and self.memory["zone_lands"].get(zone, 0) >= 3:
                        key = "rep_signature_zone"
                        rep_bark_used = True
                p = self._payload(nid, zone, ev["player_id"], "cheer", intensity, key,
                                  "hype_big" if not big else "hype_dance" if combo >= 5 else "hype_call",
                                  "stoked", 2.5, trick)
            elif intensity >= 0.45:
                roll = self._stream(nid, "trick_variant").next_float()
                if roll < 0.5:
                    p = self._payload(nid, zone, ev["player_id"], "board_tap", intensity, "board_tap",
                                      "board_tap", "approving", 1.8, trick)
                else:
                    p = self._payload(nid, zone, ev["player_id"], "clap", intensity, "clap", "clap",
                                      "approving", 1.8, trick)
            else:
                p = self._payload(nid, zone, ev["player_id"], "nod", intensity, "nod", "nod", "pleased", 1.2, trick)
            p["sees_from_zone"] = st["zone"]
            p["combo"] = combo
            reactions.append(p)
            self._set_cooldown(nid, "trick")
        gain = 0.06 + 0.06 * quality + 0.03 * min(combo, 6)
        self.crowd_hype = _clamp(self.crowd_hype + gain)
        return reactions, {"combo": combo, "throttled": throttled}

    def _milestone(self, ev):
        zone, combo = ev["zone"], ev["combo"]
        tier = "milestone_5" if combo >= 5 else "milestone_3"
        reactions, throttled = [], []
        gatherers = []
        present = self.present_npcs()
        # choose up to 2 gatherers: closest present NPCs not already in the zone, deterministic
        candidates = [n for n in present if self.npcs[n]["zone"] != zone]
        candidates.sort(key=lambda n: (_dist(self.npcs[n]["zone"], zone), n))
        gatherers = candidates[:2] if combo >= 3 else []
        for nid in present:
            c = self.cast_by_id(nid)
            st = self.npcs[nid]
            if self._on_cooldown(nid, "milestone"):
                throttled.append(nid)
                continue
            visible = zone_visible(st["zone"], zone)
            intensity = _clamp(0.55 + 0.08 * min(combo, 6) + 0.25 * c["hype"] - (0.0 if visible else 0.15))
            if nid in gatherers:
                p = self._payload(nid, zone, ev["player_id"], "gather", intensity, "gather", "jog",
                                  "excited", 4.0, ev["trick"])
                st.update(busy_kind="gather", busy_zone=zone, busy_until=self.time_s + 10.0)
            elif c["filmer"] >= 0.6 and visible:
                p = self._payload(nid, zone, ev["player_id"], "film_clip", intensity, "film", "film",
                                  "focused", 3.0, ev["trick"])
            else:
                p = self._payload(nid, zone, ev["player_id"] if visible else zone, "park_callout", intensity,
                                  tier, "hype_dance" if combo >= 5 and c["hype"] >= 0.7 else "hype_call",
                                  "ecstatic" if combo >= 5 else "stoked", 3.0, ev["trick"], audio_key=tier)
            p["combo"] = combo
            p["park_wide"] = True
            reactions.append(p)
            self._set_cooldown(nid, "milestone")
            self.npcs[nid]["cooldowns"]["trick"] = self.time_s + 0.5  # let the hype breathe
        self.crowd_hype = _clamp(self.crowd_hype + (0.3 if combo >= 5 else 0.18))
        return reactions, {"combo": combo, "gatherers": gatherers, "throttled": throttled}

    def _bail(self, ev):
        zone, sev, flew = ev["zone"], ev["severity"], ev["board_flew"]
        hard = sev == "hard"
        self.combo_count = 0
        self.last_land_t = None
        self.memory["bails_total"] += 1
        self.memory["bail_streak"] += 1
        self.memory["clean_streak"] = 0
        self.memory["last_bail_t"] = self.time_s
        reactions, throttled = [], []
        visible = self._visible_present(zone)
        for nid in visible:
            if self._on_cooldown(nid, "bail"):
                throttled.append(nid)
                continue
            c = self.cast_by_id(nid)
            intensity = _clamp((0.75 if hard else 0.4) * (0.6 + 0.4 * c["empathy"]))
            p = self._payload(nid, zone, ev["player_id"], "wince", intensity,
                              "wince_hard" if hard else "wince_minor",
                              "wince_hard" if hard else "wince_minor",
                              "shocked" if hard else "concerned", 1.5)
            p["sees_from_zone"] = self.npcs[nid]["zone"]
            reactions.append(p)
        # helper: most empathetic visible NPC (ties -> roster order)
        helper = None
        pool = [n for n in visible if n not in throttled]
        if pool and (hard or flew or any(self.cast_by_id(n)["empathy"] >= 0.7 for n in pool)):
            helper = sorted(pool, key=lambda n: (-self.cast_by_id(n)["empathy"], CAST.index(self.cast_by_id(n))))[0]
        retriever = None
        if flew and pool:
            order = sorted(pool, key=lambda n: (_dist(self.npcs[n]["zone"], zone), n))
            retriever = next((n for n in order if n != helper), None) or helper
        return_cd = TUNING["bail_return_cooldown_s"][sev]
        if helper:
            st = self.npcs[helper]
            if hard:
                p = self._payload(helper, zone, ev["player_id"], "kneel_check_in", 0.85, "kneel_check",
                                  "kneel_check", "caring", 5.0)
            else:
                p = self._payload(helper, zone, ev["player_id"], "check_in", 0.6, "check_in", "check_in",
                                  "caring", 3.5)
            p["moves_to_zone"] = zone
            reactions.append(p)
            st.update(busy_kind="helping", busy_zone=zone, busy_until=self.time_s + return_cd + p["duration_s"])
        if retriever:
            st = self.npcs[retriever]
            p = self._payload(retriever, zone, "board", "retrieve_board", 0.6, "retrieve_board",
                              "retrieve_board", "helpful", 4.0)
            p["moves_to_zone"] = zone
            reactions.append(p)
            if st["busy_kind"] != "helping":
                st.update(busy_kind="retrieving", busy_zone=zone,
                          busy_until=self.time_s + return_cd + p["duration_s"])
        # encouraging bark from an encourager who isn't busy helping
        enc_pool = [n for n in pool if n not in (helper, retriever)]
        if enc_pool:
            enc = sorted(enc_pool, key=lambda n: (-(self.cast_by_id(n)["hype"] + self.cast_by_id(n)["empathy"]), n))[0]
            enc_bkey = "rep_rough_session" if self.memory["bail_streak"] >= 2 else "encourage"
            reactions.append(self._payload(enc, zone, ev["player_id"], "encourage", 0.55 if hard else 0.4,
                                           enc_bkey, "encourage", "supportive", 2.2))
        for nid in pool:
            self._set_cooldown(nid, "bail")
        self.crowd_hype = _clamp(self.crowd_hype - (0.15 if hard else 0.05), 0.1, 1.0)
        return reactions, {"severity": sev, "board_flew": flew, "helper": helper, "retriever": retriever,
                           "return_cooldown_s": return_cd, "throttled": throttled}

    def _pass_by(self, ev):
        zone, etype = ev["zone"], ev["type"]
        reactions, throttled = [], []
        for nid in self.present_npcs():
            st = self.npcs[nid]
            near = st["zone"] == zone
            if not (near or (etype == "carve_line" and zone_visible(st["zone"], zone))):
                continue
            if self._on_cooldown(nid, "pass"):
                throttled.append(nid)
                continue
            c = self.cast_by_id(nid)
            if etype == "near_miss" and near:
                p = self._payload(nid, zone, ev["player_id"], "sidestep", 0.6, "sidestep", "sidestep",
                                  "startled", 1.0)
            elif c["hype"] < 0.65 and self._stream(nid, "pass_variant").next_float() < 0.5:
                p = self._payload(nid, zone, ev["player_id"], "head_turn", 0.25, None, "head_turn",
                                  "curious", 0.8)
            else:
                key = "impressed" if etype == "carve_line" else "nod"
                p = self._payload(nid, zone, ev["player_id"], "impressed_nod", 0.4, key,
                                  "impressed" if key == "impressed" else "nod", "impressed", 1.2)
            p["sees_from_zone"] = st["zone"]
            reactions.append(p)
            self._set_cooldown(nid, "pass")
        return reactions, {"throttled": throttled}

    def tick_ambient(self, t: float) -> Dict[str, Any]:
        """Deterministic ambient inter-NPC micro-life when the player is cruising or idle.

        Emits either a peer banter exchange between two present skaters in the same/adjacent
        zone or a time-of-day atmosphere callout (morning coffee, golden light, dusk lamps),
        gated by TUNING["ambient_interval_s"].
        """
        self._advance_time(t)
        interval = float(TUNING.get("ambient_interval_s", 14.0))
        if self._last_ambient_t > -1e8 and (self.time_s - self._last_ambient_t) < interval:
            return {"kind": "ambient", "t": _r3(self.time_s), "phase": self.phase,
                    "reactions": [], "reputation": self.session_reputation(), "crowd": self.crowd()}
        present = [n for n in self.present_npcs() if not self.npcs[n]["busy_kind"]]
        if not present:
            return {"kind": "ambient", "t": _r3(self.time_s), "phase": self.phase,
                    "reactions": [], "reputation": self.session_reputation(), "crowd": self.crowd()}

        self._last_ambient_t = self.time_s
        self._ambient_counter += 1
        self.event_index += 1
        reactions: List[Dict[str, Any]] = []

        pairs = []
        for i, a in enumerate(present):
            za = self.npcs[a]["zone"]
            for b in present[i + 1:]:
                zb = self.npcs[b]["zone"]
                if zone_visible(za, zb):
                    pairs.append((a, b))

        if pairs and (self._ambient_counter % 2 == 1):
            speaker, listener = self._stream(present[0], "ambient_pair").choice(pairs)
            sz = self.npcs[speaker]["zone"]
            lz = self.npcs[listener]["zone"]
            p1 = self._payload(speaker, sz, listener, "ambient_banter", 0.35, "ambient_peer",
                               "idle_chatting", "relaxed", 3.0)
            p2 = self._payload(listener, lz, speaker, "ambient_nod", 0.25, "nod",
                               "nod", "relaxed", 1.8)
            reactions.extend([p1, p2])
        else:
            speaker = self._stream(present[0], "ambient_phase").choice(present)
            sz = self.npcs[speaker]["zone"]
            pkey = "ambient_" + self.phase
            p = self._payload(speaker, sz, sz, "ambient_phase_callout", 0.3, pkey,
                              "hype_call" if self.phase == "golden_hour" else "idle_chatting",
                              "relaxed", 2.8)
            reactions.append(p)

        return {"kind": "ambient", "t": _r3(self.time_s), "event_index": self.event_index,
                "phase": self.phase, "reactions": reactions,
                "reputation": self.session_reputation(), "crowd": self.crowd()}

    # ------------------------------------------------------------ state / JSON
    def snapshot(self) -> Dict[str, Any]:
        npcs = {}
        for nid, st in self.npcs.items():
            d = copy.deepcopy(st)
            d["time_of_day_slot"] = self._scheduled(nid)
            npcs[nid] = d
        return {"schema_version": SCHEMA_VERSION, "seed": self.seed, "phase": self.phase,
                "time_s": _r3(self.time_s), "event_index": self.event_index,
                "crowd_hype": _r3(self.crowd_hype), "combo_count": self.combo_count,
                "last_land_t": self.last_land_t, "memory": copy.deepcopy(self.memory),
                "reputation": self.session_reputation(),
                "bark_history": copy.deepcopy(self._bark_history),
                "last_bark_text": self._last_bark_text,
                "last_ambient_t": self._last_ambient_t,
                "ambient_counter": self._ambient_counter,
                "npcs": npcs, "crowd": self.crowd()}

    def to_json(self) -> str:
        return json.dumps(self.snapshot(), indent=2, sort_keys=True)

    @classmethod
    def from_json(cls, text: str) -> "SkateparkNPCEngine":
        d = json.loads(text)
        if d.get("schema_version") != SCHEMA_VERSION:
            raise ValueError(f"unsupported schema_version {d.get('schema_version')!r}")
        eng = cls(seed=d["seed"], time_of_day=d["phase"])
        eng.time_s = float(d["time_s"])
        eng.event_index = int(d["event_index"])
        eng.crowd_hype = float(d["crowd_hype"])
        eng.combo_count = int(d["combo_count"])
        eng.last_land_t = d["last_land_t"]
        if "memory" in d:
            eng.memory = copy.deepcopy(d["memory"])
        if "bark_history" in d:
            eng._bark_history = copy.deepcopy(d["bark_history"])
        eng._last_bark_text = str(d.get("last_bark_text", ""))
        eng._last_ambient_t = float(d.get("last_ambient_t", -1e9))
        eng._ambient_counter = int(d.get("ambient_counter", 0))
        for nid, st in d["npcs"].items():
            if nid not in eng.npcs:
                raise ValueError(f"unknown npc {nid!r} in save")
            eng.npcs[nid] = {k: copy.deepcopy(st[k]) for k in
                             ("present", "zone", "activity", "busy_until", "busy_kind", "busy_zone",
                              "cooldowns", "last_reaction_t")}
        return eng

    def hangout_table(self) -> Dict[str, Any]:
        return {nid: {"zone": st["zone"], "activity": st["activity"], "present": st["present"],
                      "idle_clip_id": CLIPS["idle_" + st["activity"]] if st["present"] else None}
                for nid, st in self.npcs.items()}


def export_config() -> Dict[str, Any]:
    """Everything the GDScript adapter needs, as plain JSON."""
    return {
        "schema_version": SCHEMA_VERSION,
        "payload_keys": PAYLOAD_KEYS,
        "event_types": EVENT_TYPES,
        "bail_severities": BAIL_SEVERITIES,
        "zones": ZONES,
        "zone_ids": ZONE_IDS,
        "adjacency": ADJACENCY,
        "phases": PHASES,
        "phase_info": PHASE_INFO,
        "activities": ACTIVITIES,
        "cast": CAST,
        "clips": CLIPS,
        "barks": BARKS,
        "audio_cues": AUDIO_CUES,
        "tuning": TUNING,
    }
