"""Milestone 1: Park-to-Cafe-Row living-town schedules (extends skatepark_npcs).

Deterministic daily routines for the 8 Harbor End skaters plus 5 town/cafe locals
across 4 connected districts (harbor_skatepark, front_st_corridor, cafe_row,
campus_classes) and 5 daily blocks. Pure function of
(seed, time_block, sim_time_s, traffic_vehicles): no wall clock, no global RNG.
Randomness only comes from XorShift32.for_stream(seed, block_index, npc_id, purpose).

Street geometry is copied read-only from the live build (godot_slice):
  Front St centre z 4.5, width 9 -> carriageway z in [0, 9] (TownData.ROADS)
  sidewalks w/2 + 1.5 m from the centre -> south z -1.5, north z 10.5 (data/traffic_lanes.json peds)
  Cafe Row mid-block crosswalk x -0.5 (traffic_lanes.json peds.midblock)
  Front St east of Ferry Way is one-way eastbound (+x)
  doors (Interiors.DOORS): cafe_row_coffee (15, -3.3), harbor_pawn (30, -3.4), skatepark (40, -3.4)
  3A stairs bottom (7.2, -1.5); Pixel Arcade front (-16, 12.2)  [across Front St]
The skatepark and cafe/pawn interiors are separately loaded scenes (Interiors.BASE),
so positions there are room-local (frame "park_local" / "interior_local").

The GDScript port milestone1_npc_schedule_bridge.gd mirrors this file exactly.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from typing import Any, Dict, List, Optional

from .rng import XorShift32

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_ROOT = os.path.dirname(HERE)
DEFAULT_DATA = os.path.join(TOOL_ROOT, "data", "milestone1_town_schedules.json")
DEFAULT_BANK = "/workspace/college-hacker-game/godot_slice/data/motion_packs"

# Peyton's 4 canonical M1 slots (studio/MASTER_ROADMAP_DEC18.md 4.2 / MILESTONE1_ROADMAP_GATE.md #15)
BLOCKS = ["morning_pre_class", "midday_class_bell_rush", "afternoon_cafe_row_hangout", "dusk_string_lights"]
DISTRICTS = ["harbor_skatepark", "front_st_corridor", "cafe_row", "campus_classes"]

STATE_KEYS = ["npc_id", "name", "kind", "block", "district", "zone", "activity", "state",
              "frame", "pos", "route_id", "route_progress", "on_crosswalk", "yielding",
              "yield_reason", "yield_vehicle", "interior", "animation_clip_id",
              "reaction_delegate", "present"]

_R = 1000.0


def _r3(x: float) -> float:
    return math.floor(x * _R + 0.5) / _R


def load_bank_ids(bank_dir: str = DEFAULT_BANK) -> List[str]:
    ids: List[str] = []
    man = os.path.join(bank_dir, "manifest.json")
    with open(man, "r", encoding="utf-8") as f:
        m = json.load(f)
    for _pack, info in sorted(m["packs"].items()):
        ids.extend(info["clip_ids"])
    return ids


class TownScheduleError(ValueError):
    pass


class TownSchedules:
    """Resolves every Milestone 1 NPC's district / zone / route / yield state."""

    def __init__(self, seed: int = 7, data_path: str = DEFAULT_DATA):
        with open(data_path, "r", encoding="utf-8") as f:
            self.cfg: Dict[str, Any] = json.load(f)
        self.data_path = data_path
        self.seed = int(seed)
        self.nodes: Dict[str, Dict[str, Any]] = self.cfg["nodes"]
        self.edges: Dict[str, Dict[str, Any]] = {}
        for e in self.cfg["edges"]:
            self.edges[self._ekey(e["a"], e["b"])] = e
        self.cast: List[Dict[str, Any]] = self.cfg["cast"]
        self.by_id = {c["npc_id"]: c for c in self.cast}
        self.cast_order = [c["npc_id"] for c in self.cast]
        self.tuning = self.cfg["tuning"]

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _ekey(a: str, b: str) -> str:
        return a + ">" + b if a < b else b + ">" + a

    def canonical_block(self, block: str) -> str:
        """Accept a canonical slot key or a director day phase (morning/midday/golden_hour/dusk)."""
        if block in BLOCKS:
            return block
        return str(self.cfg.get("slot_aliases", {}).get(block, block))

    def slot_for_minute(self, minute: float) -> str:
        """Town clock minute-of-day -> canonical slot (slot windows in the JSON blocks table)."""
        m = float(minute) % 1440.0
        for b in BLOCKS:
            info = self.cfg["blocks"][b]
            if float(info["start_min"]) <= m < float(info["end_min"]):
                return b
        return BLOCKS[0] if m < float(self.cfg["blocks"][BLOCKS[0]]["end_min"]) else BLOCKS[-1]

    def block_index(self, block: str) -> int:
        block = self.canonical_block(block)
        if block not in BLOCKS:
            raise TownScheduleError("unknown time_block %r (want one of %s)" % (block, BLOCKS))
        return BLOCKS.index(block)

    def edge(self, a: str, b: str) -> Dict[str, Any]:
        e = self.edges.get(self._ekey(a, b))
        if e is None:
            raise TownScheduleError("no edge %s-%s" % (a, b))
        return e

    def route_nodes(self, a: str, b: str) -> List[str]:
        """Deterministic shortest path (Dijkstra, lexicographic tie-break)."""
        if a == b:
            return [a]
        adj: Dict[str, List[str]] = {n: [] for n in self.nodes}
        for e in self.cfg["edges"]:
            adj[e["a"]].append(e["b"])
            adj[e["b"]].append(e["a"])
        for n in adj:
            adj[n].sort()
        dist = {a: 0.0}
        prev: Dict[str, str] = {}
        done = set()
        while True:
            cur = None
            for n in sorted(dist):
                if n not in done and (cur is None or dist[n] < dist[cur] - 1e-9):
                    cur = n
            if cur is None or cur == b:
                break
            done.add(cur)
            for nb in adj[cur]:
                nd = dist[cur] + float(self.edge(cur, nb)["len"])
                if nb not in dist or nd < dist[nb] - 1e-9:
                    dist[nb] = nd
                    prev[nb] = cur
        if b not in dist:
            raise TownScheduleError("no route %s -> %s" % (a, b))
        path = [b]
        while path[-1] != a:
            path.append(prev[path[-1]])
        return list(reversed(path))

    def _slot(self, npc: Dict[str, Any], bi: int) -> Dict[str, Any]:
        return npc["schedule"][BLOCKS[bi]]

    def _prev_node(self, npc: Dict[str, Any], bi: int) -> str:
        return npc["home"] if bi == 0 else self._slot(npc, bi - 1)["node"]

    # ------------------------------------------------------------ vehicles
    @staticmethod
    def _veh_list(traffic_vehicles: Optional[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        out = []
        for i, v in enumerate(traffic_vehicles or []):
            out.append({"id": str(v.get("id", "veh_%d" % i)), "x": float(v["x"]), "z": float(v["z"]),
                        "vx": float(v.get("vx", 0.0)), "half_len": float(v.get("half_len", 2.3)),
                        "order": i})
        return out

    def vehicle_gap(self, cw: Dict[str, Any], v: Dict[str, Any]) -> float:
        """Bumper-to-crosswalk gap along the road (m); 0 if the vehicle overlaps the crossing band."""
        half_band = float(cw["half_band_m"])
        if abs(v["z"] - float(cw["road_c"])) > float(cw["road_half_w"]) + 1.0:
            return 1e9   # not on this road
        return max(0.0, abs(v["x"] - float(cw["x"])) - half_band - v["half_len"])

    def crosswalk_threat(self, cw_id: str, vehicles: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        cw = self.cfg["crosswalks"][cw_id]
        gap_min = float(self.tuning["min_vehicle_gap_m"])
        best = None
        for v in vehicles:
            g = self.vehicle_gap(cw, v)
            if g >= gap_min:
                continue
            approaching = (v["x"] < float(cw["x"]) and v["vx"] >= -0.1) or \
                          (v["x"] > float(cw["x"]) and v["vx"] <= 0.1) or g <= 0.0
            if not approaching:
                continue   # already passed and driving away
            if best is None or g < best["gap"] - 1e-9:
                best = {"id": v["id"], "gap": g}
        return best

    # ------------------------------------------------------------ resolve
    def resolve_npc(self, npc_id: str, block: str, sim_time_s: float,
                    traffic_vehicles: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        bi = self.block_index(block)
        block = BLOCKS[bi]
        npc = self.by_id[npc_id]
        slot = self._slot(npc, bi)
        vehicles = self._veh_list(traffic_vehicles)
        t = max(0.0, float(sim_time_s))
        start = self._prev_node(npc, bi)
        dest = slot["node"]
        path = self.route_nodes(start, dest)
        rng = XorShift32.for_stream(self.seed, bi, npc_id, "depart")
        depart = float(self.tuning["depart_jitter_s"]) * rng.next_float() if len(path) > 1 else 0.0
        speed = float(npc.get("speed_mps", self.tuning["walk_speed_mps"]))
        if slot.get("mode") == "skate":
            speed = float(npc.get("skate_speed_mps", self.tuning["skate_speed_mps"]))

        segs = []
        total = 0.0
        for i in range(1, len(path)):
            e = self.edge(path[i - 1], path[i])
            L = float(e["len"])
            segs.append((path[i - 1], path[i], e, L))
            total += L

        state = "at_spot"
        yielding = False
        yield_reason = ""
        yield_vehicle = ""
        s = 0.0
        arrival_t = depart
        if len(path) > 1:
            if t < depart:
                state = "departing"
            else:
                budget_t = t - depart
                for (a, b, e, L) in segs:
                    seg_t = L / speed
                    if e["kind"] == "cross":
                        threat = self.crosswalk_threat(e["crosswalk"], vehicles)
                        if threat is not None and budget_t > 1e-9:
                            # hold at the kerb: the crossing cannot start while a vehicle is inside the gap
                            state = "crosswalk_wait"
                            yielding = True
                            yield_reason = "vehicle_within_gap"
                            yield_vehicle = threat["id"]
                            budget_t = 0.0
                            break
                    if budget_t >= seg_t - 1e-9:
                        s += L
                        budget_t -= seg_t
                    else:
                        s += max(0.0, budget_t) * speed
                        budget_t = 0.0
                        if state != "crosswalk_wait":
                            state = "crossing" if e["kind"] == "cross" else "traveling"
                        break
                arrival_t = depart + total / speed
                if s >= total - 1e-6 and state not in ("crosswalk_wait",):
                    state = "at_spot"
            if state in ("departing",):
                s = 0.0

        # locate s on the path
        node_here = path[0]
        pos_node_a, pos_node_b, frac = path[0], path[0], 0.0
        on_cross = False
        acc = 0.0
        for (a, b, e, L) in segs:
            if s <= acc + L + 1e-9:
                frac = 0.0 if L <= 0 else min(1.0, max(0.0, (s - acc) / L))
                pos_node_a, pos_node_b = a, b
                on_cross = e["kind"] == "cross" and 0.02 < frac < 0.98
                break
            acc += L
        na, nb = self.nodes[pos_node_a], self.nodes[pos_node_b]
        seg_kind = "walk"
        for (a, b, e, L) in segs:
            if a == pos_node_a and b == pos_node_b:
                seg_kind = e["kind"]
        if seg_kind in ("door", "portal") or na["frame"] != nb["frame"]:
            # scene transition (Interiors fade): hold at the street door, then appear at the room spawn
            use_b = frac >= 0.5
            here = nb if use_b else na
            frame = here["frame"]
            px, pz = float(here["pos"][0]), float(here["pos"][1])
            if state in ("traveling", "crossing"):
                state = "entering" if nb.get("interior") else "exiting"
        else:
            frame = na["frame"]
            px = float(na["pos"][0]) + (float(nb["pos"][0]) - float(na["pos"][0])) * frac
            pz = float(na["pos"][1]) + (float(nb["pos"][1]) - float(na["pos"][1])) * frac
            here = nb if frac >= 0.5 else na
        arrived = state == "at_spot" and len(path) >= 1 and s >= total - 1e-6

        interior = ""
        district = here["district"]
        zone = here["zone"]
        activity = "walking"
        clip = self.cfg["clips"]["walk_carry_board"] if slot.get("mode") == "skate" else self.cfg["clips"]["walk"]
        if state == "crosswalk_wait":
            activity = "waiting_to_cross"
            clip = self.cfg["clips"]["wait"]
        if arrived:
            dn = self.nodes[dest]
            district, zone, frame = dn["district"], dn["zone"], dn["frame"]
            px, pz = float(dn["pos"][0]), float(dn["pos"][1])
            activity = slot["activity"]
            clip = slot["clip"]
            interior = dn.get("interior", "")
            if interior:
                state = "inside"
            elif dn.get("door_of"):
                state = "at_door"
        progress = 1.0 if total <= 0 else min(1.0, s / total)
        present = not (arrived and bool(slot.get("absent", False)))
        delegate = "skatepark" if (arrived and district == "harbor_skatepark" and npc["kind"] == "skater") else ""
        return {
            "npc_id": npc_id, "name": npc["name"], "kind": npc["kind"], "block": block,
            "district": district, "zone": zone, "activity": activity, "state": state,
            "frame": frame, "pos": [_r3(px), _r3(pz)],
            "route_id": "%s>%s" % (start, dest), "route_progress": _r3(progress),
            "on_crosswalk": bool(on_cross), "yielding": yielding, "yield_reason": yield_reason,
            "yield_vehicle": yield_vehicle, "interior": interior, "animation_clip_id": clip,
            "reaction_delegate": delegate, "present": present,
            "depart_s": _r3(depart), "arrive_s": _r3(arrival_t),
        }

    def resolve(self, block: str, sim_time_s: float,
                traffic_vehicles: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        block = BLOCKS[self.block_index(block)]
        npcs = [self.resolve_npc(n, block, sim_time_s, traffic_vehicles) for n in self.cast_order]
        occ: Dict[str, List[str]] = {}
        for r in npcs:
            if r["state"] == "inside" and r["interior"]:
                occ.setdefault(r["interior"], []).append(r["npc_id"])
        return {"block": block, "sim_time_s": _r3(float(sim_time_s)), "seed": self.seed,
                "npcs": npcs, "interior_occupancy": {k: sorted(v) for k, v in sorted(occ.items())}}

    def delegate_park_reaction(self, director: Any, event: Dict[str, Any]) -> Dict[str, Any]:
        """Park-local reactions stay with the existing SkateparkNPCEngine / SkateparkNpcDirector."""
        return director.handle_event(event)

    # ------------------------------------------------------------ invariants
    def on_carriageway_outside_crosswalk(self, frame: str, x: float, z: float) -> bool:
        if frame != "world":
            return False
        g = self.cfg["geometry"]
        if abs(z - g["front_st_c"]) < g["front_st_half_w"] - 0.05:
            for cw in self.cfg["crosswalks"].values():
                if abs(x - cw["x"]) <= cw["half_band_m"]:
                    return False
            return True
        return False

    # ------------------------------------------------------------ replay
    def replay_day(self, step_s: float = 10.0, traffic_fn=None) -> List[Dict[str, Any]]:
        out = []
        for b in BLOCKS:
            dur = float(self.cfg["blocks"][b]["duration_s"])
            t = 0.0
            while t <= dur + 1e-9:
                veh = traffic_fn(b, t) if traffic_fn else []
                out.append(self.resolve(b, t, veh))
                t += step_s
        return out

    @staticmethod
    def state_hash(frames: List[Dict[str, Any]]) -> str:
        parts = []
        for fr in frames:
            for n in fr["npcs"]:
                parts.append("%s:%s:%s:%s:%s:%.3f:%.3f:%s:%s" % (
                    fr["block"], n["npc_id"], n["district"], n["zone"], n["state"],
                    n["pos"][0], n["pos"][1], n["animation_clip_id"], n["yield_vehicle"]))
        return hashlib.md5("|".join(parts).encode("utf-8")).hexdigest()

    def validate(self, bank_ids: Optional[List[str]] = None) -> List[str]:
        errs: List[str] = []
        bank = set(bank_ids if bank_ids is not None else load_bank_ids())
        for nid, n in self.nodes.items():
            if n["district"] not in DISTRICTS:
                errs.append("node %s bad district %s" % (nid, n["district"]))
        for c in self.cast:
            for b in BLOCKS:
                if b not in c["schedule"]:
                    errs.append("%s missing block %s" % (c["npc_id"], b))
                    continue
                sl = c["schedule"][b]
                if sl["node"] not in self.nodes:
                    errs.append("%s %s unknown node %s" % (c["npc_id"], b, sl["node"]))
                if sl["clip"] not in bank:
                    errs.append("%s %s clip %s not in bank" % (c["npc_id"], b, sl["clip"]))
        for k, v in self.cfg["clips"].items():
            if v not in bank:
                errs.append("clips.%s %s not in bank" % (k, v))
        for e in self.cfg["edges"]:
            a, b = self.nodes[e["a"]], self.nodes[e["b"]]
            if e["kind"] not in ("walk", "cross", "door", "portal"):
                errs.append("edge %s-%s bad kind" % (e["a"], e["b"]))
            if e["kind"] == "walk" and a["frame"] == "world" and b["frame"] == "world":
                for k in range(11):
                    x = a["pos"][0] + (b["pos"][0] - a["pos"][0]) * k / 10.0
                    z = a["pos"][1] + (b["pos"][1] - a["pos"][1]) * k / 10.0
                    if self.on_carriageway_outside_crosswalk("world", x, z):
                        errs.append("walk edge %s-%s enters the carriageway" % (e["a"], e["b"]))
                        break
        return errs


def export_config() -> Dict[str, Any]:
    with open(DEFAULT_DATA, "r", encoding="utf-8") as f:
        return json.load(f)
