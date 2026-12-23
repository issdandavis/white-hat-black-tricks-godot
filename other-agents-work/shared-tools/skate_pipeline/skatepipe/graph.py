"""S1 skate path graph: directed edges between rideable places, with costs, grades, clearance and reachability."""
from __future__ import annotations

import math
from collections import deque
from typing import Dict, List, Optional, Tuple

from . import SCHEMA_GRAPH, __version__
from .scanner import terminal_speed
from .world import GRAVITY, BaseWorld, HarborWorld, ValleyWorld, r6

OLLIE = 5.4            # player.gd
OLLIE_SPEED_GAIN = 0.05
CRUISE = 6.0           # m/s planning speed for costs


def ollie_apex(speed: float) -> float:
    vy = OLLIE + OLLIE_SPEED_GAIN * speed
    return vy * vy / (2 * GRAVITY)


def air_time(speed: float, drop: float) -> float:
    """Time from pop until the board is `drop` metres below the take-off height."""
    vy = OLLIE + OLLIE_SPEED_GAIN * speed
    return (vy + math.sqrt(vy * vy + 2 * GRAVITY * drop)) / GRAVITY


def gap_min_speed(gap: float, drop: float) -> Optional[float]:
    """Smallest entry speed whose ollie clears `gap` metres horizontally while falling `drop` metres."""
    for v10 in range(0, 251):
        v = v10 / 10.0
        if v * air_time(v, drop) >= gap:
            return v
    return None


class Graph:
    def __init__(self, domain: str):
        self.domain = domain
        self.nodes: Dict[str, dict] = {}
        self.edges: List[dict] = []
        self.unrollable: List[dict] = []
        self.blocked: List[dict] = []

    def node(self, nid, pos, kind, **kw):
        if nid not in self.nodes:
            self.nodes[nid] = {"id": nid, "pos": [r6(c) for c in pos], "kind": kind, **kw}
        return nid

    def edge(self, src, dst, kind, **kw):
        e = {"id": "%s|%s>%s|%s" % (kind, src, dst, kw.get("feature", "")), "from": src, "to": dst, "kind": kind, **kw}
        self.edges.append(e)
        return e

    def out_edges(self):
        m: Dict[str, List[dict]] = {}
        for e in self.edges:
            m.setdefault(e["from"], []).append(e)
        return m


def climb_tolerance(step_len: float) -> float:
    """Extra rise allowed per step on inclined slabs / terrain (a slope, not a wall): up to 70 % grade
    (the quarter-pipe slab is 64 %). Flat-topped boxes only get the seam allowance."""
    return 0.7 * abs(step_len)


def sample_path(world: BaseWorld, a, b, step=1.0, y0=None, th=None):
    """Walk a straight line on collision surfaces; returns (points, blocked_by, tags, surfaces)."""
    L = math.hypot(b[0] - a[0], b[2] - a[2])
    n = max(1, int(math.ceil(L / step)))
    seam = th["seam_step"] if th else 0.06
    y = world.support(a[0], a[2], (a[1] if y0 is None else y0) + 0.05).y
    pts = [(a[0], y, a[2])]
    tags = set()
    surfaces = {}
    tol = climb_tolerance(L / n)
    cur = world.support(a[0], a[2], y + 0.01)
    for i in range(1, n + 1):
        t = i / n
        x, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t
        # leaving an incline onto a flat top: the incline's own rise over this step is allowed too
        seam_here = seam + (tol if (cur.sloped or cur.tag == "terrain") else 0.0)
        blk = world.blocker(x, z, y, step=seam_here, slope_step=tol)
        if blk is not None:
            return pts, blk.id, tags, surfaces
        s = world.support(x, z, y, step=seam_here, slope_step=tol)
        cur = s
        y = s.y
        tags.add(s.tag)
        surfaces[s.surface] = surfaces.get(s.surface, 0) + 1
        pts.append((x, y, z))
    return pts, None, tags, surfaces


def _grades(pts):
    gs = []
    for i in range(1, len(pts)):
        run = math.hypot(pts[i][0] - pts[i - 1][0], pts[i][2] - pts[i - 1][2])
        if run > 1e-6:
            gs.append((pts[i][1] - pts[i - 1][1]) / run)
    return gs


def add_roll(g: Graph, world: BaseWorld, src: str, dst: str, th: dict, both=True, feature="", kind="roll"):
    a, b = g.nodes[src]["pos"], g.nodes[dst]["pos"]
    for s, d, pa, pb in ((src, dst, a, b), (dst, src, b, a)) if both else ((src, dst, a, b),):
        pts, blk, tags, surfaces = sample_path(world, pa, pb, 1.0, th=th)
        if blk:
            g.blocked.append({"from": s, "to": d, "blocked_by": blk, "kind": kind})
            continue
        gs = _grades(pts)
        drops = [pts[i - 1][1] - pts[i][1] for i in range(1, len(pts))]
        big_drop = max(drops) if drops else 0.0
        L = sum(math.hypot(pts[i][0] - pts[i - 1][0], pts[i][2] - pts[i - 1][2]) for i in range(1, len(pts)))
        mean_g = (pts[-1][1] - pts[0][1]) / L if L > 0 else 0.0
        max_up = max([x for x in gs] + [0.0])
        max_down = -min([x for x in gs] + [0.0])
        surf = max(surfaces, key=surfaces.get) if surfaces else "paved"
        if max_up > th["roll_max_grade"] * 1.5 or big_drop > th["drop_bail"]:
            g.unrollable.append({"from": s, "to": d, "max_up": r6(max_up), "max_drop": r6(big_drop), "kind": kind})
            if big_drop <= th["drop_bail"]:
                L = sum(math.hypot(pts[i][0] - pts[i - 1][0], pts[i][2] - pts[i - 1][2]) for i in range(1, len(pts)))
                # board_off + walk up (player.gd carry): keeps the line reachable without calling it skateable
                g.edge(s, d, "carry", feature=feature, length=r6(L), grade_mean=r6((pts[-1][1] - pts[0][1]) / max(L, 1e-6)),
                       cost=r6(L / 1.5 + 4.0), maneuvers=["board_off", "walk", "board_drop_mount"])
            continue
        ek = kind
        if any(t.startswith("stairs:") for t in tags):
            ek = "stairs_roll" if mean_g < 0 else kind
        fr = 5.0 if surf == "grass" else 0.22
        vt = terminal_speed(max(0.0, -mean_g), fr)
        cost = L / max(1.0, min(CRUISE, max(vt, 2.5) if surf == "grass" else CRUISE)) + 8.0 * max(0.0, mean_g) * L / 10.0
        g.edge(s, d, ek, feature=feature, length=r6(L), grade_mean=r6(mean_g), grade_max_up=r6(max_up),
               grade_max_down=r6(max_down), surface=surf, max_drop=r6(big_drop), terminal_speed=r6(vt), cost=r6(cost),
               maneuvers=["push", "cruise", "carve"] if ek == "roll" else ["cruise"],
               polyline=[[r6(c) for c in p] for p in pts[:: max(1, len(pts) // 6)]] + [[r6(c) for c in pts[-1]]])


def _ground(world, x, z, y_hint=1000.0):
    return world.support(x, z, y_hint).y


def _feature_nodes(g, world, fid, a, b, run_up=3.0, run_out=3.0, side=0.0):
    dx, dz = b[0] - a[0], b[2] - a[2]
    L = math.hypot(dx, dz) or 1.0
    ux, uz = dx / L, dz / L
    px, pz = -uz * side, ux * side
    ex, ez = a[0] - ux * run_up + px, a[2] - uz * run_up + pz
    xx, xz = b[0] + ux * run_out + px, b[2] + uz * run_out + pz
    ey = world.support(ex, ez, a[1] - 0.07, step=0.0).y
    xy = world.support(xx, xz, b[1] - 0.07, step=0.0).y
    n1 = g.node("in:%s" % fid, (ex, ey, ez), "feature_entry", feature=fid)
    n2 = g.node("out:%s" % fid, (xx, xy, xz), "feature_exit", feature=fid)
    ok = world.blocker(ex, ez, ey) is None and world.blocker(xx, xz, xy) is None
    return n1, n2, ok


def build_harbor(world: HarborWorld, scan_dom: dict, th: dict) -> Graph:
    g = Graph("harbor_end")
    td = world.td
    wp = []
    for i, n in enumerate(td["GRAPH_NODES"]):
        x, z = float(n[0]), float(n[1])
        wp.append(g.node("wp:%d" % i, (x, world.td_ground_y(x, z), z), "waypoint"))
    g.doors = []
    for nid in wp:
        p = g.nodes[nid]["pos"]
        for s_ in world._solids_near(p[0], p[2]):
            if s_.kind == "building" and s_.contains(p[0], p[2], pad=0.3):
                g.nodes[nid]["inside"] = s_.id
                g.doors.append(nid)
                break
    for e in td["GRAPH_EDGES"]:
        a_, b_ = "wp:%d" % int(e[0]), "wp:%d" % int(e[1])
        if "inside" in g.nodes[a_] or "inside" in g.nodes[b_]:
            continue  # door / interior hops of the walker graph are not skate lines
        add_roll(g, world, a_, b_, th, both=True)
    sp = scan_dom.get("spawn", [2.0, 0.1, -1.5])
    g.node("spawn", (sp[0], world.support(sp[0], sp[2], sp[1] + 0.1).y, sp[2]), "spawn")
    for s in scan_dom.get("spots", []):
        if s["hidden"]:
            continue
        g.node("spot:%s" % s["name"], s["pos"], "spot", skate_spot=s["skate_spot"])
    feats = {f["id"]: f for f in scan_dom["features"]}
    fedges = []
    for f in scan_dom["features"]:
        t, sub = f["type"], f.get("subtype")
        if f.get("grindable") and sub not in ("flush", "roof_edge") and f["height"] <= 1.45 and f["length"] <= 150:
            a, b = f["a"], f["b"]
            slope = f.get("slope", 0.0)
            n1, n2, ok = _feature_nodes(g, world, f["id"], a, b)
            dirs = [(n1, n2, "fwd")]
            if abs(slope) <= 0.15:
                m1, m2, ok2 = _feature_nodes(g, world, f["id"] + "~rev", b, a)
                dirs.append((m1, m2, "rev"))
            elif slope > 0:  # uphill as authored: ride it from b down to a only
                m1, m2, ok2 = _feature_nodes(g, world, f["id"] + "~rev", b, a)
                dirs = [(m1, m2, "rev")]
            for s_, d_, direction in dirs:
                fa, fb = (a, b) if direction == "fwd" else (b, a)
                gnd = g.nodes[s_]["pos"][1]
                need = max(0.0, fa[1] - gnd)
                fedges.append(g.edge(s_, d_, "grind", feature=f["id"], direction=direction, length=r6(f["length"]),
                                     height=r6(f["height"]), rise_from_entry=r6(need), slope=r6((fb[1] - fa[1]) / max(1e-6, math.hypot(fb[0] - fa[0], fb[2] - fa[2]))),
                                     grind_a=[r6(c) for c in fa], grind_b=[r6(c) for c in fb], rail_kind=t,
                                     feasible=ollie_apex(4.0) >= need + 0.05, cost=r6(f["length"] / 5.0 + 2.0),
                                     maneuvers=["ollie", "grind_50", "grind_board"] if t == "rail" else ["ollie", "grind_50"]))
        elif t == "stair_set":
            top, bot = f["top"], f["bottom"]
            dz = 1.0 if bot[2] > top[2] else -1.0
            n_top = g.node("in:%s" % f["id"], (top[0], top[1], top[2] - dz * 3.0), "feature_entry", feature=f["id"])
            n_bot = g.node("out:%s" % f["id"], (bot[0], bot[1], bot[2] + dz * min(4.0, max(1.0, f["landing_clearance"] - 0.5))), "feature_exit", feature=f["id"])
            vmin = gap_min_speed(f["run"] + 0.3, f["total_drop"])
            fedges.append(g.edge(n_top, n_bot, "stairs", feature=f["id"], length=r6(f["run"] + 6.0), drop=r6(f["total_drop"]),
                                 steps=f["steps"], grade=r6(f["grade"]), collision_profile=f["collision_profile"],
                                 cost=r6(f["run"] / 5.0 + 1.0), maneuvers=["stair_roll"]))
            fedges.append(g.edge(n_top, n_bot, "gap", feature=f["id"], length=r6(f["run"]), drop=r6(f["total_drop"]),
                                 gap=r6(f["run"]), min_speed=r6(vmin) if vmin is not None else None,
                                 feasible=vmin is not None and vmin <= 10.5 and f["total_drop"] <= th["drop_bail"],
                                 landing_slope=0.0, cost=r6(3.0), maneuvers=["stair_gap", "ollie_gap"]))
        elif t in ("curb", "ledge", "drop") and sub == "platform_edge" and f["length"] >= 2.0:
            a, b = f["a"], f["b"]
            mx, mz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
            ox, oz = f["outward_xz"]
            hi = (mx - ox * 3.0, a[1], mz - oz * 3.0)
            lo_y = world.support(mx + ox * 3.0, mz + oz * 3.0, a[1] - f["height"] + 0.05).y
            lo = (mx + ox * 3.0, lo_y, mz + oz * 3.0)
            if world.blocker(hi[0], hi[2], hi[1]) or world.blocker(lo[0], lo[2], lo[1]):
                g.blocked.append({"feature": f["id"], "blocked_by": "approach", "kind": t})
                continue
            n_hi = g.node("hi:%s" % f["id"], hi, "feature_entry", feature=f["id"])
            n_lo = g.node("lo:%s" % f["id"], lo, "feature_exit", feature=f["id"])
            h = f["height"]
            if h <= th["drop_bail"]:
                fedges.append(g.edge(n_hi, n_lo, "drop", feature=f["id"], length=6.0, drop=r6(h),
                                     snaps=h <= th["floor_snap"], cost=r6(1.5 + h), maneuvers=["curb_drop", "ollie"]))
            if h <= ollie_apex(0.0) - 0.1:
                fedges.append(g.edge(n_lo, n_hi, "curb_hop", feature=f["id"], length=6.0, rise=r6(h),
                                     cost=r6(2.0 + h), maneuvers=["curb_hop"]))
        elif t == "manual_pad":
            poly = f["polygon_xz"]
            xs, zs = [p[0] for p in poly], [p[1] for p in poly]
            cx, cz = sum(xs) / 4, sum(zs) / 4
            if max(xs) - min(xs) >= max(zs) - min(zs):
                a, b = (min(xs), f["y"], cz), (max(xs), f["y"], cz)
            else:
                a, b = (cx, f["y"], min(zs)), (cx, f["y"], max(zs))
            n1, n2, ok = _feature_nodes(g, world, f["id"], a, b, 3.0, 3.0)
            if ok:
                fedges.append(g.edge(n1, n2, "manual", feature=f["id"], length=r6(f["length"]), height=r6(f["height"]),
                                     pad_a=[r6(c) for c in a], pad_b=[r6(c) for c in b], cost=r6(f["length"] / 4.0 + 2.0),
                                     maneuvers=["ollie", "manual"]))
        elif t == "bank":
            poly = f["polygon_xz"]
            for s in world.solids:
                if s.id == f["id"]:
                    fx, fz = math.sin(s.yaw), math.cos(s.yaw)
                    lo = (s.cx - fx * (s.hz + 2.5), 0.0, s.cz - fz * (s.hz + 2.5))
                    lo = (lo[0], world.support(lo[0], lo[2], s.y_a + 0.05).y, lo[2])
                    hi = (s.cx + fx * (s.hz + 2.5), 0.0, s.cz + fz * (s.hz + 2.5))
                    hi = (hi[0], world.support(hi[0], hi[2], s.y_b + 0.05).y, hi[2])
                    n_lo = g.node("lo:%s" % f["id"], lo, "feature_entry", feature=f["id"])
                    if f.get("subtype") == "quarter_pipe":
                        fedges.append(g.edge(n_lo, n_lo, "bank", feature=f["id"], length=r6(f["length"] * 2), grade=f["grade"],
                                             top_y=r6(s.y_b), bank_a=[r6(s.cx - fx * s.hz), r6(s.y_a), r6(s.cz - fz * s.hz)],
                                             bank_b=[r6(s.cx + fx * s.hz), r6(s.y_b), r6(s.cz + fz * s.hz)],
                                             cost=r6(3.0), maneuvers=["bank_ride"]))
                    else:
                        n_hi = g.node("hi:%s" % f["id"], hi, "feature_exit", feature=f["id"])
                        for src, dst in ((n_lo, n_hi), (n_hi, n_lo)):
                            before = len(g.edges)
                            add_roll(g, world, src, dst, th, both=False, feature=f["id"], kind="bank")
                            if len(g.edges) > before:
                                g.edges[-1]["maneuvers"] = ["bank_ride", "carve"]
                                fedges.append(g.edges[-1])
    # connect named nodes to the sidewalk waypoint graph
    wp_pos = [(nid, g.nodes[nid]["pos"]) for nid in wp if "inside" not in g.nodes[nid]]
    for nid, n in list(g.nodes.items()):
        if n["kind"] == "waypoint" or (n["kind"] == "spot" and any(s_.kind == "building" and s_.contains(n["pos"][0], n["pos"][2], 0.3) for s_ in world._solids_near(n["pos"][0], n["pos"][2]))):
            continue
        p = n["pos"]
        cands = sorted(wp_pos, key=lambda w: math.hypot(w[1][0] - p[0], w[1][2] - p[2]))[:4]
        for wid, wpp in cands:
            if math.hypot(wpp[0] - p[0], wpp[2] - p[2]) > 45.0:
                break
            before = len(g.edges)
            add_roll(g, world, wid, nid, th, both=True, kind="roll")
            if len(g.edges) > before:
                break
    _connect_feature_pairs(g, world, th)
    bridge_components(g, world, th)
    return g


def bridge_components(g: Graph, world, th, max_d=120.0, rounds=6):
    """Open plazas: the walker graph does not link every node on a big flat platform (e.g. the top of Hill
    Stairs to the rest of College Hill). Link unreachable nodes to their nearest reachable node by a clear roll."""
    for _ in range(rounds):
        seen = _reach_set(g, "spawn")
        cut = [n for n in g.nodes.values() if n["id"] not in seen and "inside" not in n]
        if not cut:
            return
        added = 0
        reach_nodes = [g.nodes[i] for i in sorted(seen)]   # sorted: set order depends on PYTHONHASHSEED
        done_targets = set()
        for n in sorted(cut, key=lambda n: n["id"]):
            p = n["pos"]
            cands = sorted(reach_nodes, key=lambda o: (round(math.hypot(o["pos"][0] - p[0], o["pos"][2] - p[2]), 6), o["id"]))[:5]
            for o in cands:
                if math.hypot(o["pos"][0] - p[0], o["pos"][2] - p[2]) > max_d or abs(o["pos"][1] - p[1]) > 1.0:
                    continue
                before = len(g.edges)
                add_roll(g, world, o["id"], n["id"], th, both=True, kind="roll")
                if len(g.edges) > before:
                    added += 1
                    break
        if not added:
            return


def _reach_set(g: Graph, start):
    out = g.out_edges()
    seen = {start}
    q = deque([start])
    while q:
        n = q.popleft()
        for e in out.get(n, []):
            if e.get("feasible", True) is False:
                continue
            if e["to"] not in seen:
                seen.add(e["to"])
                q.append(e["to"])
    return seen


def _connect_feature_pairs(g: Graph, world, th):
    """Feature exits that the waypoint pass could not reach get one more try to their nearest other node."""
    deg = {}
    for e in g.edges:
        deg[e["to"]] = deg.get(e["to"], 0) + 1
        deg.setdefault(e["from"], 0)
    for nid, n in list(g.nodes.items()):
        if n["kind"] not in ("feature_exit", "feature_entry"):
            continue
        has_out = any(e["from"] == nid and e["kind"] in ("roll", "bank") for e in g.edges)
        if has_out:
            continue
        p = n["pos"]
        others = sorted((o for o in g.nodes.values() if o["id"] != nid), key=lambda o: (round(math.hypot(o["pos"][0] - p[0], o["pos"][2] - p[2]), 6), o["id"]))[:6]
        for o in others:
            if math.hypot(o["pos"][0] - p[0], o["pos"][2] - p[2]) > 30.0:
                break
            before = len(g.edges)
            add_roll(g, world, nid, o["id"], th, both=True)
            if len(g.edges) > before:
                break


def build_valley(world: ValleyWorld, scan_dom: dict, th: dict) -> Graph:
    g = Graph("valley")
    for key in ("trail", "road"):
        segs = [f for f in scan_dom["features"] if f.get("path") == key]
        prev = None
        for i, f in enumerate(segs):
            na = g.node("%s:n%02d" % (key, i), f["a"], "waypoint", path=key)
            nb = g.node("%s:n%02d" % (key, i + 1), f["b"], "waypoint", path=key)
            for src, dst, sign in ((na, nb, 1), (nb, na, -1)):
                grade = f["net_grade"] * sign
                if f.get("max_grade_30m", f["max_grade"]) > th["roll_max_grade"] and grade > -th["gentle_max_grade"]:
                    g.unrollable.append({"from": src, "to": dst, "max_grade": f["max_grade"], "feature": f["id"], "kind": "roll"})
                    continue
                surf = f["surface"]
                fr = 0.22  # trail dirt is not "grass" in player.gd unless _surface_below() says so (open question)
                vt = terminal_speed(max(0.0, -grade), fr)
                g.edge(src, dst, "bank" if f["type"] == "bank" else "roll", feature=f["id"], length=f["length"], grade_mean=r6(grade),
                       grade_max_up=r6(f["max_grade"]), grade_max_down=r6(f["max_grade"]), surface=surf, cross_slope=f["cross_slope"],
                       terminal_speed=r6(vt), cost=r6(f["length"] / CRUISE + 8.0 * max(0.0, grade) * f["length"] / 10.0),
                       maneuvers=["push", "cruise", "carve"] + (["bank_ride"] if f["type"] == "bank" else []),
                       polyline=f.get("polyline", []))
    spawn = scan_dom.get("spawn")
    g.node("spawn", spawn, "spawn")
    for s in scan_dom.get("spots", []):
        g.node("spot:%s" % s["name"], s["pos"], "spot", skate_spot=True)
    for f in scan_dom["features"]:
        if f["type"] == "manual_pad" and f.get("subtype") == "footbridge_deck":
            ax, az = f["axis_xz"]
            poly = f["polygon_xz"]
            cx, cz = sum(p[0] for p in poly) / 4, sum(p[1] for p in poly) / 4
            hl = f["length"] / 2
            a = (cx - ax * hl, f["y"], cz - az * hl)
            b = (cx + ax * hl, f["y"], cz + az * hl)
            for tag, (p, q, lip_in, lip_out) in {"fwd": (a, b, f["end_lips"][0], f["end_lips"][1]),
                                                 "rev": (b, a, f["end_lips"][1], f["end_lips"][0])}.items():
                n1, n2, ok = _feature_nodes(g, world, f["id"] + "~" + tag, p, q, 3.0, 3.0)
                g.edge(n1, n2, "bridge", feature=f["id"], direction=tag, length=r6(f["length"]), deck_y=f["y"],
                       pad_a=[r6(c) for c in p], pad_b=[r6(c) for c in q], lip_in=lip_in, lip_out=lip_out,
                       hazards=[h for h, l in (("lip_in", lip_in), ("lip_out", lip_out)) if abs(l) >= th["curb_min"]],
                       cost=r6(f["length"] / 4.0 + 1.0), maneuvers=["cruise", "manual"])
        elif f["type"] == "rail" and f.get("grindable"):
            for tag, (p, q) in {"fwd": (f["a"], f["b"]), "rev": (f["b"], f["a"])}.items():
                n1, n2, ok = _feature_nodes(g, world, f["id"] + "~" + tag, p, q, 3.0, 3.0)
                gnd = g.nodes[n1]["pos"][1]
                need = p[1] - gnd
                g.edge(n1, n2, "grind", feature=f["id"], direction=tag, length=f["length"], height=f["height"],
                       rise_from_entry=r6(need), slope=0.0, grind_a=p, grind_b=q, rail_kind="rail",
                       feasible=ollie_apex(4.0) >= need + 0.05, cost=r6(f["length"] / 5.0 + 2.0), maneuvers=["ollie", "grind_50"])
    wp = [n for n in g.nodes.values() if n["kind"] == "waypoint"]
    for key in ("trail", "road"):
        pass
    for nid, n in list(g.nodes.items()):
        if n["kind"] == "waypoint":
            continue
        p = n["pos"]
        near = sorted(wp, key=lambda w: math.dist(w["pos"], p))[:3]
        for w in near:
            if math.hypot(w["pos"][0] - p[0], w["pos"][2] - p[2]) > 60.0:
                break
            before = len(g.edges)
            add_roll(g, world, w["id"], nid, th, both=True)
            if len(g.edges) > before:
                break
    bridge_components(g, world, th, max_d=80.0)
    return g


FEATURE_KINDS = ("grind", "stairs", "gap", "drop", "curb_hop", "manual", "bank", "bridge", "stairs_roll")


def reachability(g: Graph, start="spawn") -> dict:
    out = g.out_edges()
    seen = {start}
    q = deque([start])
    while q:
        n = q.popleft()
        for e in out.get(n, []):
            if e.get("feasible", True) is False:
                continue
            if e["to"] not in seen:
                seen.add(e["to"])
                q.append(e["to"])
    feat = [e for e in g.edges if e["kind"] in FEATURE_KINDS]
    reach = [e["id"] for e in feat if e["from"] in seen]
    unreach = [{"edge": e["id"], "feature": e.get("feature"), "kind": e["kind"]} for e in feat if e["from"] not in seen]
    return {"start": start, "reachable_nodes": len(seen), "total_nodes": len(g.nodes), "feature_edges": len(feat),
            "coverage_universe": reach, "unreachable_feature_edges": unreach}


SEAM_STEP = 0.06   # skate_scan_thresholds.yaml seam_step
CLEAR_STEPS = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0)


def lateral_clearance(world, p, d, cap=3.0):
    """Free distance (m) either side of path point p (heading d in xz) before a blocker taller than a seam.
    Ladder-probed at CLEAR_STEPS; returns cap when nothing is hit."""
    l = math.hypot(*d) or 1.0
    px, pz = -d[1] / l, d[0] / l
    out = []
    for side in (1, -1):
        free = cap
        for r in CLEAR_STEPS:
            if world.blocker(p[0] + px * r * side, p[2] + pz * r * side, p[1], step=SEAM_STEP, height=1.6, slope_step=0.4):
                free = r - 0.25
                break
        out.append(free)
    return out


def add_clearance(g: "Graph", world, scan_dom: dict, max_samples=10):
    """Per-edge clearance: min lateral free space along the polyline (left/right, m, capped at 3 m) plus the
    feature's own clearances (rail end clearance, stair landing run-out). Deterministic sampling."""
    feats = {f["id"]: f for f in scan_dom["features"]}
    for e in g.edges:
        poly = e.get("polyline")
        if not poly:
            a, b = g.nodes[e["from"]]["pos"], g.nodes[e["to"]]["pos"]
            poly = [a, b]
        n = len(poly)
        m = min(n, max_samples)
        idx = sorted(set(int(round(i * (n - 1) / max(1, m - 1))) for i in range(m)))
        left = right = 3.0
        for i in idx:
            j0, j1 = max(0, i - 1), min(n - 1, i + 1)
            d = (poly[j1][0] - poly[j0][0], poly[j1][2] - poly[j0][2])
            if math.hypot(*d) < 1e-6:
                continue
            l_, r_ = lateral_clearance(world, poly[i], d)
            left, right = min(left, l_), min(right, r_)
        c = {"lateral_left_m": r6(left), "lateral_right_m": r6(right), "lateral_min_m": r6(min(left, right)), "samples": len(idx)}
        f = feats.get(e.get("feature") or "")
        if f:
            if "end_clearance" in f:
                c["end_clearance_m"] = f["end_clearance"]
            if "landing_clearance" in f:
                c["landing_clearance_m"] = f["landing_clearance"]
        e["clearance"] = c


def build(scan: dict, slice_dir: str = None, kit_dir: str = None, worlds: dict = None) -> dict:
    th = scan["thresholds"]
    worlds = worlds or {}
    out = {"schema": SCHEMA_GRAPH, "tool": "skatepipe %s" % __version__, "domains": {}}
    for dom, data in scan["domains"].items():
        if dom == "harbor_end":
            w = worlds.get(dom) or HarborWorld(slice_dir)
            g = build_harbor(w, data, th)
        elif dom == "valley":
            w = worlds.get(dom) or ValleyWorld(kit_dir)
            g = build_valley(w, data, th)
        else:
            continue
        add_clearance(g, w, data)
        reach = reachability(g)
        kinds = {}
        for e in g.edges:
            kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
        out["domains"][dom] = {"nodes": list(g.nodes.values()), "edges": g.edges, "edge_kinds": kinds,
                               "door_nodes_skipped": getattr(g, "doors", []),
                               "unrollable": g.unrollable, "blocked": g.blocked, "reachability": reach}
    return out


EDGE_COLORS = {"roll": (150, 160, 190), "bank": (255, 204, 64), "grind": (255, 61, 107), "stairs": (140, 220, 255),
               "stairs_roll": (140, 220, 255), "gap": (92, 225, 230), "drop": (185, 140, 255), "curb_hop": (120, 255, 160),
               "manual": (255, 150, 60), "bridge": (255, 240, 200)}


def preview_png(graph: dict, domain: str, path: str, size=1400, bounds=None):
    from PIL import Image, ImageDraw
    d = graph["domains"][domain]
    nodes = {n["id"]: n for n in d["nodes"]}
    pts = [n["pos"] for n in d["nodes"]]
    if not pts:
        return None
    if bounds is None:
        xs, zs = [p[0] for p in pts], [p[2] for p in pts]
        bounds = (min(xs) - 10, min(zs) - 10, max(xs) + 10, max(zs) + 10)
    x0, z0, x1, z1 = bounds
    sc = (size - 40) / max(x1 - x0, z1 - z0)
    W, H = int((x1 - x0) * sc) + 40, int((z1 - z0) * sc) + 70
    im = Image.new("RGB", (W, H), (18, 18, 28))
    dr = ImageDraw.Draw(im)

    def P(p):
        return (20 + (p[0] - x0) * sc, 50 + (p[2] - z0) * sc)
    reach = set(d["reachability"]["coverage_universe"])
    for e in sorted(d["edges"], key=lambda e: e["kind"] != "roll"):
        a, b = nodes[e["from"]]["pos"], nodes[e["to"]]["pos"]
        col = EDGE_COLORS.get(e["kind"], (200, 200, 200))
        if e["kind"] != "roll" and e["id"] not in reach:
            col = (255, 40, 40)
        poly = e.get("polyline") or []
        line = [P(p) for p in poly] if len(poly) >= 2 else [P(a), P(b)]
        if e["kind"] == "grind" and e.get("grind_a"):
            line = [P(a), P(e["grind_a"]), P(e["grind_b"]), P(b)]
        dr.line(line, fill=col, width=3 if e["kind"] != "roll" else 1)
    for n in d["nodes"]:
        if n["kind"] in ("spawn", "spot"):
            x, y = P(n["pos"])
            r = 6 if n["kind"] == "spawn" else 3
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255) if n["kind"] == "spawn" else (255, 204, 64))
    kinds = d["edge_kinds"]
    dr.text((20, 10), "%s skate graph: %d nodes, %d edges  %s" % (domain, len(d["nodes"]), len(d["edges"]),
                                                                  " ".join("%s=%d" % kv for kv in sorted(kinds.items()))), fill=(255, 255, 255))
    lx = 20
    for k, c in EDGE_COLORS.items():
        dr.rectangle([lx, 28, lx + 10, 38], fill=c)
        dr.text((lx + 14, 27), k, fill=c)
        lx += 14 + 8 * len(k) + 12
    dr.text((lx, 27), "red = unreachable", fill=(255, 40, 40))
    im.save(path)
    return path
