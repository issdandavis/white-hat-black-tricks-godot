"""S2 + S3: deterministic seeded maneuver runner with per-tick telemetry.

The physics mirrors godot_slice/scripts/player.gd's board code (constants copied, nothing imported):
push +1.7 m/s every 0.55 s (cap 8.5, 10.5 with Run), friction 0.22 + 0.008 v^2 (5.0 on grass, x0.5 in a manual),
downhill gain g*dot(n_xz, heading), ollie vy = 5.4 + 0.05 v, grind snap within 0.65 m / dy -0.35..+0.55 / vy <= 2,
grind speed max(v, 3.5) and -g*dir.y - 0.35 per second, leave-grind pop 1.2 m/s, bails: wall above 6.5 m/s,
drop above 4.5 m, sideways landing 65..125 deg above 3 m/s. Collision comes from world.py (the same collider set
town_builder.gd / the world kit build). Fixed 60 Hz ticks; one seed -> one trajectory.

A future `--backend bridge` will drive the real game through AgentBridge (`skate_setup` / telemetry hooks in
build step S-3); this offline backend is the reference and the test oracle.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
from typing import Dict, List, Optional, Tuple

from . import SCHEMA_REPORT, SCHEMA_TELEMETRY, __version__
from .graph import air_time, gap_min_speed, ollie_apex
from .world import GRAVITY, BaseWorld, r6

TICK_HZ = 60
DT = 1.0 / TICK_HZ
PUSH, MAX_PUSH, MAX_PUSH_RUN, PUSH_CD = 1.7, 8.5, 10.5, 0.55
OLLIE, OLLIE_GAIN = 5.4, 0.05
FRICTION, GRASS_FRICTION, BRAKE = 0.22, 5.0, 7.0
GRIND_SNAP_H, GRIND_DY_MIN, GRIND_DY_MAX, GRIND_MIN_SPEED, GRIND_DRAG, GRIND_LEAVE_POP = 0.65, -0.35, 0.55, 3.5, 0.35, 1.2
WALL_BAIL, DROP_BAIL = 6.5, 4.5
FLOOR_SNAP, SEAM = 0.40, 0.06
WHEELBASE, TRACK = 0.56, 0.18
WHEELS = {"fl": (-0.09, 0.28), "fr": (0.09, 0.28), "rl": (-0.09, -0.28), "rr": (0.09, -0.28)}   # (x, z) board-local
DECK_Y, GRIP_Y, WHEEL_R = 0.11, 0.13, 0.03
FOOT_FRONT_Z, FOOT_REAR_Z = 0.17, -0.20    # regular stance: left foot forward (FootSocket_L at +z)
PELVIS_STAND = 1.05
CROUCH_LEAD = 0.18
FLIP_MIN, FLIP_MAX = 0.25, 0.30

SPEED_BANDS = {"slow": 0.75, "med": 1.0, "fast": 1.25}
BASE_SPEED = {"grind": 5.0, "gap": None, "drop": 4.5, "curb_hop": 5.0, "manual": 5.0, "bank": 6.0, "stairs": 4.0,
              "stairs_roll": 4.0, "bridge": 4.0, "roll": 5.0, "carry": 0.0}
MANEUVERS_BY_KIND = {
    "grind": ["grind_50", "grind_board"],
    "gap": ["stair_gap", "kickflip"],
    "stairs": ["stair_roll"],
    "stairs_roll": ["stair_roll"],
    "drop": ["curb_drop", "ollie", "bail_forced"],
    "curb_hop": ["curb_hop"],
    "manual": ["manual"],
    "bank": ["bank_ride"],          # quarter pipes; ramps / valley banks get "cruise" / "carve" in plan_suite
    "bridge": ["cruise", "manual"],
    "roll": ["cruise"],
}


def seed_for(world_version: str, edge_id: str, maneuver: str, band: str, k: int) -> int:
    h = hashlib.sha256(("%s|%s|%s|%s|%d" % (world_version, edge_id, maneuver, band, k)).encode()).hexdigest()
    return int(h[:16], 16)


def _quat_yxz(yaw, pitch, roll):
    """Godot Basis.from_euler(Vector3(pitch, yaw, roll)) default order YXZ -> quaternion (x, y, z, w)."""
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    cx, sx = math.cos(pitch / 2), math.sin(pitch / 2)
    cz, sz = math.cos(roll / 2), math.sin(roll / 2)
    # q = qy * qx * qz
    qyx = (cy * sx, sy * cx, -sy * sx, cy * cx)        # (x, y, z, w) of qy*qx
    x1, y1, z1, w1 = qyx
    x2, y2, z2, w2 = 0.0, 0.0, sz, cz
    return (w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2)


def _rot(q, v):
    x, y, z, w = q
    vx, vy, vz = v
    tx, ty, tz = 2 * (y * vz - z * vy), 2 * (z * vx - x * vz), 2 * (x * vy - y * vx)
    return (vx + w * tx + (y * tz - z * ty), vy + w * ty + (z * tx - x * tz), vz + w * tz + (x * ty - y * tx))


def _unit(v):
    l = math.sqrt(sum(c * c for c in v))
    return tuple(c / l for c in v) if l > 1e-12 else (0.0, 1.0, 0.0)


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class RunSpec:
    def __init__(self, domain, edge, maneuver, band, k, seed, feature=None):
        self.domain, self.edge, self.maneuver, self.band, self.k, self.seed = domain, edge, maneuver, band, k, seed
        self.feature = feature or {}
        fid = edge.get("feature") or edge["id"]
        self.run_id = "%s/%s/%s/%s/k%d" % (domain, fid + ("~" + edge.get("direction") if edge.get("direction") == "rev" else ""),
                                           maneuver, band, k)

    @property
    def file_stem(self):
        return "".join(c if c.isalnum() or c in "-_." else "_" for c in self.run_id.replace("/", "__"))


def target_speed(edge, band) -> float:
    kind = edge["kind"]
    if kind == "gap":
        v = edge.get("min_speed") or 6.0
        return min(MAX_PUSH_RUN, max(2.0, v) * {"slow": 0.95, "med": 1.1, "fast": 1.25}[band])
    base = BASE_SPEED.get(kind, 5.0) or 4.0
    return min(MAX_PUSH_RUN, base * SPEED_BANDS[band])


class Sim:
    """One run. All randomness comes from `rng` (seeded per run)."""

    def __init__(self, world: BaseWorld, nodes: Dict[str, dict], spec: RunSpec, th: dict, record=True):
        self.w, self.nodes, self.spec, self.th = world, nodes, spec, th
        self.rng = random.Random(spec.seed)
        self.record = record
        self.ticks: List[dict] = []
        self.events_all: List[Tuple[int, str]] = []
        e = spec.edge
        self.kind = e["kind"]
        self.man = spec.maneuver
        self.jitter = {"lateral": self.rng.uniform(-0.3, 0.3), "speed": self.rng.uniform(-0.1, 0.1),
                       "heading_deg": self.rng.uniform(-5.0, 5.0), "pop_ms": self.rng.uniform(-60.0, 60.0),
                       "balance_phase": self.rng.uniform(0, 2 * math.pi), "balance_rate": self.rng.uniform(1.8, 2.6)}
        self.v_target = target_speed(e, spec.band) * (1 + self.jitter["speed"])
        self._lift = 0.0
        self._tick_count = 0
        self._plan()

    # ----------------------------------------------------------------------------------------- planning
    def _plan(self):
        e = self.spec.edge
        src, dst = self.nodes[e["from"]]["pos"], self.nodes[e["to"]]["pos"]
        trig, trig_h, feat_end = None, 0.0, None
        k = self.kind
        if k == "grind":
            trig, feat_end = e["grind_a"], e["grind_b"]
            trig_h = e["grind_a"][1]
        elif k in ("gap", "stairs", "stairs_roll"):
            f = self.spec.feature
            if f.get("top"):
                trig = [f["top"][0], f["top"][1], f["top"][2]]
                feat_end = f["bottom"]
            else:
                trig, feat_end = src, dst
        elif k in ("drop", "curb_hop"):
            f = self.spec.feature
            a, b = f.get("a", src), f.get("b", dst)
            mx, mz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
            # nearest point on the edge to the src->dst line midpoint
            trig = [mx, a[1], mz]
            trig_h = e.get("rise", 0.0)
            feat_end = dst
        elif k in ("manual", "bridge"):
            trig, feat_end = e["pad_a"], e["pad_b"]
            trig_h = e.get("height", 0.0)
        elif k == "bank" and self.man == "bank_ride":
            trig, feat_end = e.get("bank_a", src), e.get("bank_b", dst)
        else:
            trig, feat_end = dst, dst
        self.trigger = trig
        self.trigger_h = trig_h
        self.feat_end = feat_end
        dx, dz = trig[0] - src[0], trig[2] - src[2]
        L = math.hypot(dx, dz)
        if L < 0.5:
            dx, dz = dst[0] - src[0], dst[2] - src[2]
            L = math.hypot(dx, dz) or 1.0
        self.app_dir = (dx / L, dz / L)
        px, pz = -self.app_dir[1], self.app_dir[0]
        lat = self.jitter["lateral"]
        # run-up: walk back from the entry node until something blocks (max 12 m, min 2 m)
        run_up = 0.0
        y = src[1]
        stopped = False
        while run_up < 12.0:
            x = src[0] - self.app_dir[0] * (run_up + 0.5) + px * lat
            z = src[2] - self.app_dir[1] * (run_up + 0.5) + pz * lat
            if self.w.blocker(x, z, y, step=SEAM, slope_step=0.35) is not None:
                stopped = True
                break
            ny = self.w.support(x, z, y, step=SEAM, slope_step=0.35).y
            if abs(ny - y) > 0.3:
                stopped = True
                break
            y = ny
            run_up += 0.5
        if stopped:
            run_up = max(0.0, run_up - 0.5)   # keep all four wheels on the run-up surface, not on its edge
        self.run_up = max(run_up, 0.0)
        sx, sz = src[0] - self.app_dir[0] * self.run_up + px * lat, src[2] - self.app_dir[1] * self.run_up + pz * lat
        self.start = (sx, self.w.support(sx, sz, src[1] + 0.05).y, sz)
        off = lambda p: (p[0] + px * lat, p[1], p[2] + pz * lat)
        path = [self.start, off(src), off(trig) if k not in ("grind",) else tuple(trig)]
        ride_bank = k == "bank" and self.man == "bank_ride"
        if feat_end is not None and k not in ("drop", "curb_hop") and not ride_bank and feat_end is not dst:
            path.append(tuple(feat_end) if k == "grind" else off(feat_end))
        if not ride_bank:
            path.append(off(dst))
            exit_dir = (dst[0] - path[-2][0], dst[2] - path[-2][2])
            l2 = math.hypot(*exit_dir) or 1.0
            path.append((dst[0] + exit_dir[0] / l2 * 2.0 + px * lat, dst[1], dst[2] + exit_dir[1] / l2 * 2.0 + pz * lat))
        self.path = [p for i, p in enumerate(path) if i == 0 or math.hypot(p[0] - path[i - 1][0], p[2] - path[i - 1][2]) > 0.05]
        self.exit = dst

    # ----------------------------------------------------------------------------------------- sim
    def run(self, max_t=20.0) -> dict:
        x, y, z = self.start
        heading = math.atan2(self.app_dir[0], self.app_dir[1]) + math.radians(self.jitter["heading_deg"])
        speed = self.v_target * 0.8 if self.kind != "carry" else 0.0
        vy = 0.0
        hv = (math.sin(heading) * speed, math.cos(heading) * speed)
        state, phase = "ride", "push"
        seg = 1
        push_cd, push_t = 0.0, 0.0
        takeoff_y, air_t, air_spin = y, 0.0, 0.0
        popped = False
        grind = None
        manual = False
        bail_t, bail_cause = 0.0, None
        land_t, land_fall_v = 9.0, 0.0
        crouch_t = -1.0
        flip_window = None
        prev_heading = heading
        finished = False
        best_progress, best_t = -1e9, 0.0
        entry_speed = None
        speeds = []
        brake_flag = False
        wall_hits = 0
        landing_margin = None
        apex = y
        pop_dist_extra = (self.jitter["pop_ms"] / 1000.0)
        tick = 0
        bank_turned = False
        man_done = False
        apex_info = {"apex_h": 0.0, "air_time": 0.0}
        while tick < int(max_t * TICK_HZ):
            ev = []
            inp_move = [0.0, 0.0]
            jump = False
            sup = self.w.support(x, z, y + 0.01, step=SEAM, slope_step=0.0)
            n = sup.normal
            # ---------------------------------------------------------------- ground
            if state == "ride":
                # pure pursuit along the path
                tgt, seg = self._lookahead(x, z, seg)
                desired = math.atan2(tgt[0] - x, tgt[1] - z)
                turn = (2.8 + (1.5 - 2.8) * min(max(speed / 12.0, 0.0), 1.0)) * DT
                dh = _wrap(desired - heading)
                if self.man == "bank_ride" and (bank_turned or sup.sloped):
                    dh = 0.0   # straight up the transition, straight back down after the kick-turn / coping revert
                heading += max(-turn, min(turn, dh))
                inp_move[0] = -max(-1.0, min(1.0, dh / max(turn, 1e-6)))
                pre_feature = not popped and grind is None and not man_done
                cap = MAX_PUSH_RUN if self.v_target > MAX_PUSH else MAX_PUSH
                brake_flag = False
                if pre_feature and speed < self.v_target - 0.25 and push_cd <= 0.0 and not manual and self.kind != "carry":
                    speed = min(speed + PUSH * (0.6 if sup.surface == "grass" else 1.0), cap)
                    push_cd, push_t = PUSH_CD, 0.001
                    ev.append("push")
                    inp_move[1] = -1.0
                elif (not pre_feature) and speed < 2.5 and push_cd <= 0.0 and not manual and state == "ride" and self.man != "bank_ride" \
                        and self.kind != "carry":
                    speed = min(speed + PUSH * (0.6 if sup.surface == "grass" else 1.0), cap)   # roll-out pushes to reach the exit
                    push_cd, push_t = PUSH_CD, 0.001
                    ev.append("push")
                    inp_move[1] = -1.0
                elif pre_feature and speed > self.v_target + 0.8:
                    speed = max(speed - BRAKE * DT, 0.0)
                    brake_flag = True
                    inp_move[1] = 1.0
                fr = GRASS_FRICTION if sup.surface == "grass" else FRICTION
                if manual:
                    fr *= 0.5
                speed = max(speed - (fr + 0.008 * speed * speed) * DT, 0.0)
                speed += GRAVITY * (n[0] * math.sin(heading) + n[2] * math.cos(heading)) * DT
                speed = max(speed, 0.0)
                # bank ride: run out of speed (or reach the coping) -> kick-turn back down
                near_coping = self.feat_end is not None and math.hypot(self.feat_end[0] - x, self.feat_end[2] - z) < 0.35 + speed * DT
                if self.man == "bank_ride" and not bank_turned and sup.sloped and (speed < 0.6 or near_coping):
                    heading = _wrap(heading + math.pi)
                    bank_turned = True
                    ev.append("kickturn" if speed < 0.6 else "coping_revert")
                    self.coping_speed = speed
                    speed = max(speed, 0.3)
                # maneuver triggers
                d_trig = self._dist_to_trigger(x, z)
                if pre_feature and entry_speed is None and d_trig < 3.0:
                    entry_speed = speed
                fire = False
                need_pop = self.man in ("grind_50", "grind_board", "stair_gap", "kickflip", "ollie", "curb_hop", "manual", "bail_forced") \
                    and not (self.kind == "bridge" and self.man == "manual")
                if pre_feature and need_pop and not popped:
                    vy0 = OLLIE + OLLIE_GAIN * speed
                    lead = self._pop_lead(speed, vy0, y) + pop_dist_extra * speed
                    if crouch_t < 0 and d_trig <= lead + speed * CROUCH_LEAD and self._ahead(x, z):
                        crouch_t = 0.0
                        ev.append("crouch")
                    if d_trig <= lead and self._ahead(x, z):
                        fire = True
                if self.kind == "bridge" and self.man == "manual" and not manual and not man_done and self._dist_to_trigger(x, z) < 0.3:
                    manual = True
                    ev.append("manual_start")
                if fire:
                    vy = OLLIE + OLLIE_GAIN * speed
                    jump = True
                    popped = True
                    takeoff_y, air_t, air_spin = y, 0.0, 0.0
                    state = "air"
                    ev.append("pop")
                    hv = (math.sin(heading) * speed, math.cos(heading) * speed)
                    if self.man == "kickflip":
                        pred = air_time(speed, max(0.0, takeoff_y - (self.feat_end[1] if self.feat_end else y)))
                        dur = min(FLIP_MAX, max(FLIP_MIN, pred * 0.55))
                        flip_window = (0.06, 0.06 + dur)
                if state == "ride":
                    step = speed * DT
                    nx, nz = x + math.sin(heading) * step, z + math.cos(heading) * step
                    seam_here = SEAM + (0.7 * step if (sup.sloped or sup.tag == "terrain") else 0.0)
                    blk = self.w.blocker(nx, nz, y, step=seam_here, slope_step=0.7 * step + 0.02)
                    if blk is not None:
                        wall_hits += 1
                        if speed > WALL_BAIL:
                            bail_cause = "wall"
                        else:
                            ev.append("wall_hit")
                            speed *= 0.3
                    else:
                        ns = self.w.support(nx, nz, y, step=seam_here, slope_step=0.7 * step + 0.02)
                        drop = y - ns.y
                        x, z = nx, nz
                        if drop > FLOOR_SNAP:
                            state = "air"
                            vy = 0.0
                            takeoff_y, air_t, air_spin = y, 0.0, 0.0
                            hv = (math.sin(heading) * speed, math.cos(heading) * speed)
                            ev.append("roll_off")
                        else:
                            if drop > self.th.get("curb_min", 0.08):
                                ev.append("snap_drop")
                            y = ns.y
                        if manual:
                            # a manual belongs to its pad / deck: rolling back onto open ground or terrain ends it
                            if ns.tag not in ("terrain", "ground"):
                                self._manual_on_feature = True
                            elif getattr(self, "_manual_on_feature", False):
                                manual = False
                                man_done = True
                                ev.append("manual_end")
                        if manual and (self.man == "manual") and self._past_feature_end(x, z):
                            manual = False
                            man_done = True
                            ev.append("manual_end")
                        if manual and self.kind == "bridge" and self._past_feature_end(x, z):
                            manual = False
                            man_done = True
                            ev.append("manual_end")
                    hv = (math.sin(heading) * speed, math.cos(heading) * speed)
                    vy = 0.0 if state == "ride" else vy
            # ---------------------------------------------------------------- air
            elif state == "air":
                air_t += DT
                vy -= GRAVITY * DT
                if self.man == "bail_forced" and air_t < 0.40:   # 4.2 rad/s x 0.4 s = 96 deg: inside the 65-125 deg sideways band
                    spin = 4.2 * DT
                    heading -= spin
                    air_spin += spin
                    inp_move[0] = 1.0
                nx, nz = x + hv[0] * DT, z + hv[1] * DT
                ny = y + vy * DT
                apex = max(apex, ny)
                # grind snap (player.gd _try_grind) -- only grind maneuvers look for rails
                if self.man in ("grind_50", "grind_board") and grind is None and self.kind == "grind" and vy <= 2.0:
                    g = self._try_grind(nx, ny, nz, hv)
                    if g is not None:
                        grind = g
                        state = "grind"
                        speed = max(math.hypot(*hv), GRIND_MIN_SPEED)
                        heading = math.atan2(g["dir"][0], g["dir"][2])
                        x, y, z = g["pos"]
                        ev.append("grind_start")
                        apex_info = {"apex_h": apex - takeoff_y, "air_time": air_t}
                if state == "air":
                    blk = self.w.blocker(nx, nz, ny, step=0.02, slope_step=0.0)
                    if blk is not None and blk.top(nx, nz) - ny > 0.25:
                        h = math.hypot(*hv)
                        if h > WALL_BAIL:
                            bail_cause = "wall"
                        else:
                            ev.append("wall_hit")
                            hv = (0.0, 0.0)
                        nx, nz = x, z
                    s2 = self.w.support(nx, nz, max(y, ny) + 0.02, step=0.0)
                    if ny <= s2.y and vy <= 0.0:
                        # landing
                        fall = takeoff_y - s2.y
                        hvl = math.hypot(*hv)
                        mis = 0.0
                        if hvl > 0.5:
                            mis = abs(_wrap(heading - math.atan2(hv[0], hv[1])))
                        x, y, z = nx, s2.y, nz
                        land_fall_v = -vy
                        apex_info = {"apex_h": apex - takeoff_y, "air_time": air_t}
                        landing_margin = self._landing_margin(x, z)
                        if fall > DROP_BAIL:
                            bail_cause = "drop"
                        elif math.radians(65) < mis < math.radians(125) and hvl > 3.0:
                            bail_cause = "sideways"
                        elif flip_window and air_t < flip_window[1] + 0.03:
                            bail_cause = "flip_late"
                        else:
                            if mis >= math.radians(125):
                                heading = _wrap(heading + math.pi)
                                ev.append("land_switch")
                            speed = hvl
                            state = "ride"
                            vy = 0.0
                            land_t = 0.0
                            ev.append("land")
                            if s2.tag.startswith("stairs:"):
                                ev.append("land_on_stairs")
                            if self.man == "manual" and self.kind == "manual" and not man_done:
                                manual = True
                                ev.append("manual_start")
                    else:
                        x, y, z = nx, ny, nz
            # ---------------------------------------------------------------- grind
            elif state == "grind":
                g = grind
                speed += -GRAVITY * g["dir"][1] * DT - GRIND_DRAG * DT
                g["s"] += speed * DT
                x = g["start"][0] + g["dir"][0] * g["s"]
                y = g["start"][1] + g["dir"][1] * g["s"] + 0.02
                z = g["start"][2] + g["dir"][2] * g["s"]
                if g["s"] >= g["len"] or speed < 1.2:
                    vy = GRIND_LEAVE_POP
                    hv = (g["dir"][0] / max(1e-6, math.hypot(g["dir"][0], g["dir"][2])) * speed,
                          g["dir"][2] / max(1e-6, math.hypot(g["dir"][0], g["dir"][2])) * speed)
                    takeoff_y, air_t = y, 0.0
                    apex = y
                    state = "air"
                    ev.append("grind_end")
                    g["done"] = True
            # ---------------------------------------------------------------- bail
            elif state == "bail":
                bail_t += DT
                speed = max(0.0, speed - 6.0 * DT)
                x += math.sin(heading) * speed * DT
                z += math.cos(heading) * speed * DT
                y = self.w.support(x, z, y + 0.3).y
                vy = 0.0
                if bail_t >= 1.0:
                    finished = True
            if bail_cause and state != "bail":
                state = "bail"
                ev.append("bail:%s" % bail_cause)
                bail_t = 0.0
                speed = math.hypot(*hv) if state == "air" else speed
                manual = False
            push_cd -= DT
            if push_t > 0.0:
                push_t += DT * 2.0
                if push_t >= 1.0:
                    push_t = 0.0
            if crouch_t >= 0.0 and not popped:
                crouch_t += DT
            land_t += DT
            # progress / done
            self._tick_count = tick
            prog = self._progress(x, z)
            if prog > best_progress + 0.2:
                best_progress, best_t = prog, tick * DT
            if state == "ride" and (popped or grind or man_done or self.kind in ("roll", "stairs", "stairs_roll", "drop", "bridge", "carry", "bank")):
                if self._near_exit(x, z) and (self.man != "bank_ride" or bank_turned):
                    finished = True
            vel = (hv[0], vy if state == "air" else 0.0, hv[1]) if state in ("air",) else \
                ((math.sin(heading) * speed, 0.0, math.cos(heading) * speed) if state != "grind" else
                 tuple(c * speed for c in grind["dir"]))
            if state == "ride":
                # velocity follows the surface tangent
                s3 = self.w.support(x, z, y + 0.01)
                nn = s3.normal
                fx, fz = math.sin(heading), math.cos(heading)
                vyt = -(nn[0] * fx + nn[2] * fz) / max(nn[1], 1e-6) * speed
                vel = (fx * speed, vyt, fz * speed)
            speeds.append(math.sqrt(vel[0] ** 2 + vel[2] ** 2))
            if state == "ride":
                self._ride_ticks = getattr(self, "_ride_ticks", 0) + 1
                if sup.surface == "grass":
                    self._grass_ticks = getattr(self, "_grass_ticks", 0) + 1
            if self.record:
                yaw_rate = _wrap(heading - prev_heading) / DT
                self.ticks.append(self._tick_record(tick, (x, y, z), vel, heading, yaw_rate, state, ev, inp_move, jump, manual,
                                                    grind, air_t, flip_window, crouch_t, popped, land_t, land_fall_v, takeoff_y,
                                                    push_t, bail_t))
            for e_ in ev:
                self.events_all.append((tick, e_))
            prev_heading = heading
            tick += 1
            if finished:
                break
            if tick * DT - best_t > 3.0 and state == "ride":
                self.events_all.append((tick, "stuck"))
                self.stuck_surface = sup.surface
                break
        self.result = {"ticks": tick, "duration": r6(tick * DT), "finished": finished, "entry_speed": r6(entry_speed or speeds[0] if speeds else 0.0),
                       "exit_speed": r6(speeds[-1] if speeds else 0.0), "min_speed": r6(min(speeds) if speeds else 0.0),
                       "max_speed": r6(max(speeds) if speeds else 0.0), "apex_h": r6(apex_info["apex_h"]),
                       "air_time": r6(apex_info["air_time"]), "landing_margin": r6(landing_margin) if landing_margin is not None else None,
                       "wall_hits": wall_hits, "bail_cause": bail_cause, "grind_len": r6(grind["s"]) if grind else 0.0,
                       "events": [[t, e_] for t, e_ in self.events_all], "run_up": r6(self.run_up), "v_target": r6(self.v_target),
                       "jitter": {k: r6(v) for k, v in self.jitter.items()}, "stuck_surface": getattr(self, "stuck_surface", None),
                       "coping_speed": r6(getattr(self, "coping_speed", 0.0)),
                       "grass_frac": r6(getattr(self, "_grass_ticks", 0) / max(1, getattr(self, "_ride_ticks", 0)))}
        return self.result

    # ----------------------------------------------------------------------------------------- helpers
    def _lookahead(self, x, z, seg):
        while seg < len(self.path) - 1:
            a, b = self.path[seg - 1], self.path[seg]
            abx, abz = b[0] - a[0], b[2] - a[2]
            L2 = abx * abx + abz * abz
            t = ((x - a[0]) * abx + (z - a[2]) * abz) / L2 if L2 > 1e-9 else 1.0
            if t >= 1.0 or math.hypot(b[0] - x, b[2] - z) < 0.6:
                seg += 1
            else:
                break
        b = self.path[min(seg, len(self.path) - 1)]
        a = self.path[seg - 1]
        abx, abz = b[0] - a[0], b[2] - a[2]
        L = math.hypot(abx, abz)
        if L < 1e-6:
            return (b[0], b[2]), seg
        t = max(0.0, ((x - a[0]) * abx + (z - a[2]) * abz) / (L * L))
        look = 2.5
        tl = min(1.0, t + look / L)
        if t + look / L > 1.0 and seg + 1 < len(self.path):
            c = self.path[seg + 1]
            rem = (t + look / L - 1.0) * L
            l2 = math.hypot(c[0] - b[0], c[2] - b[2]) or 1.0
            f = min(1.0, rem / l2)
            return (b[0] + (c[0] - b[0]) * f, b[2] + (c[2] - b[2]) * f), seg
        return (a[0] + abx * tl, a[2] + abz * tl), seg

    def _dist_to_trigger(self, x, z):
        return (self.trigger[0] - x) * self.app_dir[0] + (self.trigger[2] - z) * self.app_dir[1]

    def _ahead(self, x, z):
        return self._dist_to_trigger(x, z) > -0.5

    def _past_feature_end(self, x, z):
        fe = self.feat_end
        return (x - fe[0]) * self.app_dir[0] + (z - fe[2]) * self.app_dir[1] >= 0.0

    def _pop_lead(self, speed, vy0, y):
        k = self.kind
        if k == "grind":
            h = self.trigger_h - y
            disc = vy0 * vy0 - 2 * GRAVITY * (h + 0.30)
            if disc <= 0:
                return speed * vy0 / GRAVITY
            t_desc = (vy0 + math.sqrt(disc)) / GRAVITY
            return speed * t_desc - 0.6
        if k == "manual":
            # land ~0.8 m onto the pad: the player.gd ollie (vy 5.4 + 0.05 v) carries ~5 m, so pop well before the lip
            h = max(0.0, self.trigger_h)
            disc = vy0 * vy0 - 2 * GRAVITY * (h + 0.02)
            if disc > 0:
                t_desc = (vy0 + math.sqrt(disc)) / GRAVITY
                t_clear = (vy0 - math.sqrt(max(0.0, vy0 * vy0 - 2 * GRAVITY * (h + 0.08)))) / GRAVITY
                return max(speed * t_desc - 0.8, speed * t_clear + 0.25)
        if k in ("curb_hop", "manual"):
            h = max(0.0, self.trigger_h) + 0.08
            disc = max(0.0, vy0 * vy0 - 2 * GRAVITY * h)
            t_asc = (vy0 - math.sqrt(disc)) / GRAVITY
            return speed * t_asc + 0.25
        if k == "gap":
            return 0.35
        return 0.3

    def _try_grind(self, x, y, z, hv):
        e = self.spec.edge
        a, b = e["grind_a"], e["grind_b"]
        ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        flat2 = ab[0] ** 2 + ab[2] ** 2
        t = 0.0
        if flat2 > 1e-4:
            t = min(max(((x - a[0]) * ab[0] + (z - a[2]) * ab[2]) / flat2, 0.0), 1.0)
        p = (a[0] + ab[0] * t, a[1] + ab[1] * t, a[2] + ab[2] * t)
        dh = math.hypot(x - p[0], z - p[2])
        dy = p[1] - y
        if dh > GRIND_SNAP_H or dy < GRIND_DY_MIN or dy > GRIND_DY_MAX:
            return None
        L = math.sqrt(flat2 + ab[1] ** 2)
        d = (ab[0] / L, ab[1] / L, ab[2] / L)
        fl = math.hypot(d[0], d[2]) or 1.0
        h = math.hypot(*hv)
        if h < 1.0:
            return None
        align = (hv[0] * d[0] + hv[1] * d[2]) / (h * fl)
        if abs(align) < 0.5:
            return None
        sgn = 1.0 if align > 0 else -1.0
        start = a if sgn > 0 else b
        s0 = t * L if sgn > 0 else (1.0 - t) * L
        dd = tuple(c * sgn for c in d)
        return {"start": start, "dir": dd, "s": s0, "len": L, "pos": (p[0], p[1] + 0.02, p[2]), "s_start": s0}

    def _landing_margin(self, x, z):
        if self.feat_end is None or self.kind not in ("gap", "drop", "curb_hop", "manual", "grind"):
            return None
        fe = self.feat_end
        return (x - fe[0]) * self.app_dir[0] + (z - fe[2]) * self.app_dir[1]

    def _progress(self, x, z):
        if self.man == "bank_ride":
            return self._tick_count * 0.25   # always progressing; finishes on the kick-turn return
        return -math.hypot(self.exit[0] - x, self.exit[2] - z)

    def _near_exit(self, x, z):
        ex = self.exit
        if math.hypot(ex[0] - x, ex[2] - z) < 0.9:
            return True
        if self.man == "bank_ride":
            return False
        # passed the exit along the final path direction (lateral error under 3 m)
        a = self.path[-2]
        b = self.path[-1]
        d = (b[0] - a[0], b[2] - a[2])
        l = math.hypot(*d) or 1.0
        along = ((x - ex[0]) * d[0] + (z - ex[2]) * d[1]) / l
        lat = abs((x - ex[0]) * d[1] - (z - ex[2]) * d[0]) / l
        return along > 0 and lat < 3.0

    # ----------------------------------------------------------------------------------------- telemetry
    def _board_pose(self, pos, heading, state, grind, manual, air_t, flip_window, popped, land_t):
        x, y, z = pos
        pitch = roll = flip = 0.0
        rest_lift = 0.0
        yaw = heading
        wheel_ground = {}
        fx, fz = math.sin(heading), math.cos(heading)
        rx, rz = math.cos(heading), -math.sin(heading)
        if state in ("ride", "bail"):
            hs = {}
            any_slope = False
            for wid, (lx, lz) in WHEELS.items():
                wx, wz = x + rx * lx + fx * lz, z + rz * lx + fz * lz
                ws = self.w.support(wx, wz, y + 0.25)
                hs[wid] = ws.y
                any_slope = any_slope or ws.sloped or ws.tag == "terrain"
            yf = (hs["fl"] + hs["fr"]) / 2
            yr = (hs["rl"] + hs["rr"]) / 2
            if not any_slope and abs(yf - yr) > SEAM and abs(y - (yf + yr) / 2) > 0.05:
                # a step / lip under the wheelbase, not a slope: the rigid board stays on the surface under its
                # centre (it rolls off or bumps up the edge next tick) instead of pitching through the lip
                lo = min(yf, yr)
                if y > lo + SEAM:
                    yf = yr = y
                    for wid in hs:
                        hs[wid] = max(hs[wid], y) if hs[wid] < y - SEAM else hs[wid]
            rest_lift = max(0.0, (yf + yr) / 2 - y)   # a rigid board rests on its wheels across a concave crease
            pitch = -math.atan2(yf - yr, WHEELBASE)
            roll = math.atan2((hs["fr"] + hs["rr"]) / 2 - (hs["fl"] + hs["rl"]) / 2, TRACK)
            if manual:
                pitch = pitch - math.radians(12.0)   # 12 deg nose-up relative to the ground under the trucks
            self._yr = yr
            wheel_ground = hs
        elif state == "air":
            # ollie: tail snap (nose up) over 0.1 s, level by ~0.35 s, slight nose-down prep before landing
            if popped:
                t = air_t
                if t < 0.1:
                    pitch = -0.35 * (t / 0.1)
                elif t < 0.35:
                    pitch = -0.35 * (1 - (t - 0.1) / 0.25)
                else:
                    pitch = 0.04
            if flip_window:
                a, b = flip_window
                u = min(max((air_t - a) / (b - a), 0.0), 1.0)
                flip = 2 * math.pi * (u * u * (3 - 2 * u))
                roll = flip
        elif state == "grind" and grind is not None:
            d = grind["dir"]
            pitch = -math.atan2(d[1], math.hypot(d[0], d[2]))
            if self.man == "grind_board":
                yaw = heading + math.pi / 2
            ph = self.jitter["balance_phase"] + self.jitter["balance_rate"] * len(self.ticks) * DT
            roll = 0.08 * math.sin(ph)
        q = _quat_yxz(yaw, pitch, roll)
        lift = rest_lift if state in ("ride", "bail") else 0.0
        if manual and state == "ride":
            # pivot on the rear wheels: lift the board centre so the rear contact stays on the ground under it
            lift = (self._yr - y) - WHEEL_R * (math.cos(pitch) - 1.0) - (WHEELBASE / 2) * math.sin(pitch)
        elif state == "air" and pitch < 0.0:
            lift = (WHEELBASE / 2) * math.sin(abs(pitch))   # nose-up poses pivot on the rear wheels, not the deck centre
        self._lift = lift
        return yaw, pitch, roll, flip, q, wheel_ground

    def _tick_record(self, tick, pos, vel, heading, yaw_rate, state, ev, inp_move, jump, manual, grind, air_t, flip_window,
                     crouch_t, popped, land_t, land_fall_v, takeoff_y, push_t, bail_t):
        x, y, z = pos
        yaw, pitch, roll, flip, q, wg = self._board_pose(pos, heading, state, grind, manual, air_t, flip_window, popped, land_t)
        sup = self.w.support(x, z, y + 0.05)
        n = _unit(sup.normal)
        speed = math.sqrt(vel[0] ** 2 + vel[2] ** 2)
        origin = (x, y + self._lift, z)
        wheels = []
        cps = {}
        for wid, (lx, lz) in WHEELS.items():
            p = _rot(q, (lx, WHEEL_R, lz))
            wp = (origin[0] + p[0], origin[1] + p[1], origin[2] + p[2])
            gs = self.w.support(wp[0], wp[2], wp[1] + 0.1)
            grounded = state in ("ride",) and (wp[1] - WHEEL_R) - gs.y < 0.03 and not (manual and wid in ("fl", "fr"))
            wheels.append({"id": wid, "grounded": bool(grounded), "pos": [r6(c) for c in wp], "n": [r6(c) for c in _unit(gs.normal)],
                           "gap": r6((wp[1] - WHEEL_R) - gs.y)})
            cps["wheel_" + wid] = [r6(c) for c in wp]
        for name, lp in (("truck_front", (0.0, 0.06, 0.28)), ("truck_rear", (0.0, 0.06, -0.28)), ("deck", (0.0, DECK_Y, 0.0))):
            p = _rot(q, lp)
            cps[name] = [r6(origin[0] + p[0]), r6(origin[1] + p[1]), r6(origin[2] + p[2])]
        ik = 0.0 if state == "bail" else (0.3 if (flip_window and state == "air") else 1.0)
        lift = 0.0 if ik >= 1.0 else (0.12 if state == "air" else 0.0)
        feet = {}
        for side, lz in (("l", FOOT_FRONT_Z), ("r", FOOT_REAR_Z)):
            p = _rot(q, (0.0, GRIP_Y, lz))
            yrot = _quat_yxz(heading, 0, 0)
            up = (0.0, lift, 0.0)
            feet[side] = [r6(origin[0] + p[0] + up[0]), r6(origin[1] + p[1] + up[1]), r6(origin[2] + p[2] + up[2])]
        if state == "bail":
            feet = {"l": [r6(x - math.cos(heading) * 0.15), r6(y), r6(z + math.sin(heading) * 0.15)],
                    "r": [r6(x + math.cos(heading) * 0.15), r6(y), r6(z - math.sin(heading) * 0.15)]}
        cps["foot_l"], cps["foot_r"] = feet["l"], feet["r"]
        # rider: crouch / lean / pelvis (spec numbers: charge 0.12..0.18 m, land absorb 0.1..0.25 m, lean clamp 25 deg)
        crouch = 0.25 + (0.4 if state == "air" else 0.0) + (0.2 if speed > 7.0 else 0.0)
        pelvis_drop = 0.0
        if 0.0 <= crouch_t <= CROUCH_LEAD and not popped:
            pelvis_drop = 0.15 * crouch_t / CROUCH_LEAD
        if land_t < 0.35:
            absorb = min(0.25, max(0.1, land_fall_v / 7.0 * 0.25))
            pelvis_drop = max(pelvis_drop, absorb * (1 - land_t / 0.35))
        if state == "grind":
            crouch = 0.45
        lean = max(-math.radians(25), min(math.radians(25), math.atan(speed * yaw_rate / GRAVITY))) if state == "ride" else 0.0
        pelvis_y = PELVIS_STAND - crouch * 0.25 - pelvis_drop if state != "bail" else 0.5
        rider_q = _quat_yxz(heading + math.pi / 2, 0.0, lean)
        to_feat = self._dist_to_trigger(x, z)
        rec = {"t": r6(tick * DT), "tick": tick, "run": self.spec.run_id, "pos": [r6(x), r6(y), r6(z)], "board_lift": r6(self._lift),
               "location": [r6(x), r6(y), r6(z)], "vel": [r6(c) for c in vel], "velocity": [r6(c) for c in vel],
               "speed": r6(speed), "heading": r6(heading), "yaw_rate": r6(yaw_rate),
               "state": state, "phase": self._phase(state, popped, grind, manual, crouch_t, land_t),
               "maneuver": self.man, "wheels": wheels, "floor_n": [r6(c) for c in n], "surface_normal": [r6(c) for c in n],
               "grade": r6(math.sqrt(max(0.0, 1 - n[1] ** 2)) / max(n[1], 1e-6)), "surface": sup.surface, "surface_tag": sup.tag,
               "contact_points": cps, "feet": feet, "pelvis_y": r6(pelvis_y),
               "board": {"yaw": r6(yaw), "pitch": r6(pitch), "roll": r6(roll), "flip": r6(flip), "quat": [r6(c) for c in q],
                         "up": [r6(c) for c in _rot(q, (0.0, 1.0, 0.0))]},
               "rider": {"yaw": r6(heading + math.pi / 2), "lean": r6(lean), "crouch": r6(crouch), "pelvis_drop": r6(pelvis_drop),
                         "quat": [r6(c) for c in rider_q]},
               "ik_weight": ik, "input": {"move": [r6(inp_move[0]), r6(inp_move[1])], "jump": jump, "manual": manual},
               "events": list(ev), "clearance": {"to_feature": r6(to_feat), "landing_margin": None}}
        rec["obs_hash"] = hashlib.sha1(json.dumps([rec["pos"], rec["vel"], state, rec["board"]["quat"]], separators=(",", ":")).encode()).hexdigest()[:12]
        return rec

    def _phase(self, state, popped, grind, manual, crouch_t, land_t):
        if state == "bail":
            return "bail"
        if state == "grind":
            return "grind"
        if state == "air":
            return "air"
        if manual:
            return "manual"
        if land_t < 0.35:
            return "land"
        if 0.0 <= crouch_t and not popped:
            return "crouch"
        if popped or grind:
            return "roll_out"
        return "push" if self.ticks and "push" in self.ticks[-1]["events"] else "cruise"


# --------------------------------------------------------------------------------------------- outcomes

def classify(result: dict, ticks: List[dict], spec: RunSpec) -> Tuple[str, Optional[str]]:
    ev = [e for _, e in result["events"]]
    bails = [e for e in ev if e.startswith("bail:")]
    if bails:
        return "BAIL", bails[0].split(":", 1)[1]
    if "stuck" in ev or not result["finished"]:
        if result.get("stuck_surface") == "grass" or result.get("grass_frac", 0) > 0.3:
            return "STUCK", "grass"
        return "STUCK", "wall" if result.get("wall_hits") else ("no_progress" if "stuck" in ev else "timeout")
    if spec.maneuver in ("grind_50", "grind_board") and "grind_start" not in ev:
        return "MISS", "no_grind_lock"
    if spec.maneuver == "manual" and "manual_start" not in ev:
        return "MISS", "no_manual"
    if spec.maneuver in ("stair_gap", "kickflip") and "land_on_stairs" in ev:
        return "SHORT", "landed_on_stairs"
    if ticks:
        fl = 0
        for tk in ticks:
            if tk["state"] == "ride" and any(w["grounded"] for w in tk["wheels"]):
                if any(w["gap"] < -0.02 for w in tk["wheels"]):
                    return "CLIP", "wheel_below_surface"
                if all(w["gap"] > 0.03 for w in tk["wheels"]):
                    fl += 1
                    if fl * DT > 0.3:
                        return "FLOAT", None
                else:
                    fl = 0
        sp = [tk["speed"] for tk in ticks]
        win = int(0.5 * TICK_HZ)
        for i in range(len(sp) - win):
            if sp[i] > 1.5 and sp[i + win] < 0.2 * sp[i] and ticks[i + win]["state"] == "ride" and "wall_hit" in sum((t["events"] for t in ticks[i:i + win + 1]), []):
                return "SNAG", "wall"
    es = result["entry_speed"] or 0.0
    if es > 0.5 and result["exit_speed"] < 0.6 * es and spec.maneuver not in ("bank_ride",):
        return "SLOW", None
    return "PASS", None


def run_one(world, nodes, spec: RunSpec, th, record=True) -> dict:
    sim = Sim(world, nodes, spec, th, record=record)
    res = sim.run()
    outcome, cause = classify(res, sim.ticks if record else [], spec)
    res.update({"run": spec.run_id, "edge": spec.edge["id"], "kind": spec.edge["kind"], "feature": spec.edge.get("feature"),
                "maneuver": spec.maneuver, "band": spec.band, "k": spec.k, "seed": str(spec.seed), "outcome": outcome, "cause": cause})
    if record:
        h = hashlib.sha256()
        for tk in sim.ticks:
            h.update(tk["obs_hash"].encode())
        res["telemetry_hash"] = h.hexdigest()[:16]
    return res, sim.ticks


def plan_suite(graph_dom: dict, scan_dom: dict, domain: str, world_version: str, k_seeds: int, bands=("slow", "med", "fast"),
               kinds=None, limit=None, only_reachable=True) -> List[RunSpec]:
    feats = {f["id"]: f for f in scan_dom["features"]}
    reach = set(graph_dom["reachability"]["coverage_universe"])
    specs = []
    for e in graph_dom["edges"]:
        k = e["kind"]
        if k not in MANEUVERS_BY_KIND or k == "roll":
            continue
        if kinds and k not in kinds:
            continue
        if only_reachable and e["id"] not in reach:
            continue
        if e.get("feasible") is False:
            continue
        mans = [m for m in MANEUVERS_BY_KIND[k]]
        if k == "grind" and e.get("rail_kind") == "ledge":
            mans = ["grind_50"]
        if k == "bank" and not str(e.get("feature", "")).startswith("qpipe:"):
            mans = ["carve"] if domain == "valley" else ["cruise"]
        for m in mans:
            for b in bands:
                for kk in range(k_seeds):
                    specs.append(RunSpec(domain, e, m, b, kk, seed_for(world_version, e["id"], m, b, kk), feats.get(e.get("feature"))))
    specs.sort(key=lambda s: s.run_id)
    if limit:
        specs = specs[:limit]
    return specs


def expected_outcome(r: dict) -> bool:
    """PASS, or the designed failure for bail_forced (a BAIL is the point of that maneuver)."""
    return r["outcome"] == "PASS" or (r["maneuver"] == "bail_forced" and r["outcome"] == "BAIL")


def suite_report(results: List[dict]) -> dict:
    groups: Dict[tuple, list] = {}
    for r in results:
        groups.setdefault((r["edge"], r["maneuver"], r["band"]), []).append(r)
    rows = []
    for (edge, man, band), rs in sorted(groups.items()):
        passes = [r for r in rs if expected_outcome(r)]
        loss = sorted(max(0.0, (r["entry_speed"] - r["exit_speed"]) / r["entry_speed"]) if r["entry_speed"] else 0.0 for r in rs)
        oc = {}
        for r in rs:
            key = r["outcome"] + (":" + r["cause"] if r["cause"] else "")
            oc[key] = oc.get(key, 0) + 1
        rows.append({"edge": edge, "feature": rs[0]["feature"], "kind": rs[0]["kind"], "maneuver": man, "band": band, "runs": len(rs),
                     "pass_rate": r6(len(passes) / len(rs)), "outcomes": oc,
                     "speed_loss_median": r6(loss[len(loss) // 2]), "speed_loss_p95": r6(loss[min(len(loss) - 1, int(0.95 * len(loss)))]),
                     "apex_median": r6(sorted(r["apex_h"] for r in rs)[len(rs) // 2]),
                     "air_time_median": r6(sorted(r["air_time"] for r in rs)[len(rs) // 2]),
                     "landing_margin_min": r6(min((r["landing_margin"] for r in rs if r["landing_margin"] is not None), default=0.0)),
                     "entry_speed_median": r6(sorted(r["entry_speed"] for r in rs)[len(rs) // 2])})
    tot = {}
    for r in results:
        tot[r["outcome"]] = tot.get(r["outcome"], 0) + 1
    return {"schema": SCHEMA_REPORT, "tool": "skatepipe %s" % __version__, "runs": len(results), "outcomes": tot,
            "pass_rate": r6(sum(1 for r in results if expected_outcome(r)) / len(results)) if results else 0.0,
            "pass_rate_note": "PASS, plus BAIL on bail_forced (expected outcome)", "rows": rows}


FIXES = {"wall": "move the obstacle, add a run-out, or lower the entry-speed band", "drop": "add a ramp or lower the drop below 4.5 m",
         "sideways": "expected for bail_forced; otherwise widen the landing", "flip_late": "flip needs >= 0.31 s of air: add height or skip flips here",
         "no_grind_lock": "rail end too close to an obstacle or entry too slow: lengthen the run-up / add a 3 cm chamfer",
         "landed_on_stairs": "gap is longer than the ollie at this speed: raise the speed band or shorten the set",
         "stuck": "path blocked or uphill too steep: insert ramp", "grass": "grass friction is 5.0 in player.gd: pave a skate line across the terrace or make the drop land on paving", "wheel_below_surface": "collider seam: add 3 cm chamfer"}


def snags(results: List[dict], positions: Dict[str, list]) -> List[dict]:
    out = []
    for r in results:
        if r["outcome"] in ("PASS",) or (r["maneuver"] == "bail_forced" and r["outcome"] == "BAIL"):
            continue
        cause = r["cause"] or r["outcome"].lower()
        out.append({"run": r["run"], "edge": r["edge"], "feature": r["feature"], "outcome": r["outcome"], "cause": cause,
                    "pos": positions.get(r["run"]), "suggested_fix": FIXES.get(cause, "inspect replay")})
    return out
