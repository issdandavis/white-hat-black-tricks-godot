"""S0 mesh / terrain scanner: classify skateable geometry from real Harbor End + world kit data.

Harbor End: town_data.gd platforms, ramps, stairs, ledges, rails, quarter pipes, containers, buildings and roads
(+ literal RouteNet edges in town_builder.gd and the laundromat stairs in world_builder.gd).
Valley: valley_heightmap.r16 per-cell grade / aspect / curvature / surface mask, trail + road roll profiles, the placed
footbridge (glb collider meshes), lamp poles, and a per-prop collider classification for every kit .glb.
"""
from __future__ import annotations

import math
import os
from typing import Dict, List

import numpy as np

from . import SCHEMA_SCAN, __version__, glb
from .thresholds import load as load_thresholds
from .world import GRAVITY, HarborWorld, ValleyWorld, r6

FRICTION = {"paved": 0.22, "grass": 5.0}  # player.gd: 0.22 unless surface == "grass" (5.0)


def terminal_speed(grade: float, surface_friction: float = 0.22) -> float:
    """v = sqrt((g sin(theta) - f) / 0.008) from player.gd's friction model; 0 if the slope cannot beat friction."""
    s = math.sin(math.atan(abs(grade)))
    x = (GRAVITY * s - surface_friction) / 0.008
    return math.sqrt(x) if x > 0 else 0.0


def classify_step(h: float, th: dict) -> str:
    h = abs(h)
    if h < th["curb_min"]:
        return "seam"
    if h <= th["curb_max"]:
        return "curb"
    if h <= th["ledge_max"]:
        return "ledge"
    if h <= th["drop_bail"]:
        return "drop"
    return "cliff"


def classify_grade(g: float, th: dict) -> str:
    g = abs(g)
    if g <= th["flat_max_grade"]:
        return "flat"
    if g <= th["gentle_max_grade"]:
        return "gentle"
    if g <= th["roll_max_grade"]:
        return "slope"
    return "steep"


def _v(p):
    return [r6(c) for c in p]


# --------------------------------------------------------------------------------------------- Harbor End

def scan_harbor(world: HarborWorld, th: dict) -> Dict:
    feats: List[dict] = []

    def ground_under(x, z, y_top):
        return world.support(x, z, y_top - 0.07, step=0.0).y

    # flat surfaces + banks
    for s in world.solids:
        if s.kind == "platform":
            feats.append({"id": s.id, "type": "flat", "surface": s.surface, "y": r6(s.y_a), "polygon_xz": [_v(c) for c in s.corners()],
                          "area_m2": r6(4 * s.hx * s.hz), "normal": [0.0, 1.0, 0.0], "grade": 0.0, "collide": True,
                          "rollable": s.surface != "grass", "source": "town_data.gd PLATFORMS"})
        elif s.kind in ("ramp", "qpipe"):
            g = s.grade()
            feats.append({"id": s.id, "type": "bank", "subtype": "quarter_pipe" if s.kind == "qpipe" else "ramp",
                          "grade": r6(g), "grade_class": classify_grade(g, th), "length": r6(2 * math.hypot(s.hz, (s.y_b - s.y_a) / 2)),
                          "width": r6(2 * s.hx), "rise": r6(s.y_b - s.y_a), "normal": _v(s.normal()),
                          "polygon_xz": [_v(c) for c in s.corners()], "rollable": g <= th["roll_max_grade"],
                          "terminal_speed": r6(terminal_speed(g)), "collide": True,
                          "source": "town_data.gd %s" % ("QPIPES" if s.kind == "qpipe" else "RAMPS")})
    # stair sets
    for st in world.stairs_info:
        drop = st["y_top"] - st["y_bottom"]
        run = abs(st["z_bottom"] - st["z_top"])
        n = st["steps"]
        riser, tread = drop / n, run / n
        down = 1.0 if st["z_bottom"] > st["z_top"] else -1.0
        cx = (st["x1"] + st["x2"]) / 2
        landing = 0.0
        while landing < 30.0:
            z = st["z_bottom"] + down * (landing + 0.5)
            if world.blocker(cx, z, st["y_bottom"]) is not None or abs(world.support(cx, z, st["y_bottom"] + 0.1).y - st["y_bottom"]) > th["seam_step"]:
                break
            landing += 0.5
        feats.append({"id": "stairset:%s" % st["name"], "type": "stair_set", "name": st["name"], "steps": n,
                      "riser": r6(riser), "tread": r6(tread), "total_drop": r6(drop), "run": r6(run),
                      "width": r6(st["x2"] - st["x1"]), "grade": r6(drop / run), "landing_clearance": r6(landing),
                      "top": _v((cx, st["y_top"], st["z_top"])), "bottom": _v((cx, st["y_bottom"], st["z_bottom"])),
                      "collision_profile": st["collision_profile"],
                      "visual_vs_collision_max_gap": r6(riser),
                      "note": "visible steps are collide=false; the collider is one smooth slab, so a rolling board sits up to one riser below the drawn treads",
                      "collide": True, "source": st["source"]})
    # grind edges: rails + ledges
    for e in world.grind_edges:
        mid = [(e.a[k] + e.b[k]) / 2 for k in range(3)]
        hs = [p[1] - ground_under(p[0], p[2], p[1]) for p in (e.a, mid, e.b)]
        h = float(np.median(hs))
        run = math.hypot(e.b[0] - e.a[0], e.b[2] - e.a[2])
        slope = (e.b[1] - e.a[1]) / run if run > 1e-6 else 0.0
        clear = []
        for end, other in ((e.a, e.b), (e.b, e.a)):
            dx, dz = end[0] - other[0], end[2] - other[2]
            l = math.hypot(dx, dz) or 1.0
            ok = 0.0
            while ok < 4.0:
                x, z = end[0] + dx / l * (ok + 0.25), end[2] + dz / l * (ok + 0.25)
                if world.blocker(x, z, ground_under(x, z, end[1])) is not None:
                    break
                ok += 0.25
            clear.append(r6(ok))
        if e.kind == "rail":
            sub = "rail" if th["rail_height_min"] <= h <= th["rail_height_max"] else ("low_rail" if h < th["rail_height_min"] else "high_rail")
            ftype = "rail"
        else:
            cls = classify_step(h, th)
            ftype = {"curb": "curb", "ledge": "ledge"}.get(cls, "ledge")
            sub = {"curb": "low_ledge", "ledge": "ledge", "drop": "block", "cliff": "roof_edge", "seam": "flush"}[cls]
        feats.append({"id": e.id, "type": ftype, "subtype": sub, "a": _v(e.a), "b": _v(e.b), "length": r6(e.length),
                      "height": r6(h), "heights_a_mid_b": [r6(x) for x in hs], "slope": r6(slope),
                      "end_clearance": clear, "grindable": True, "collide": True, "source": e.source, **({"meta": e.meta} if e.meta else {})})
    # manual pads: raised flat tops long enough for a manual
    for s in world.solids:
        if s.kind == "ledge":
            h = s.thickness
            L = 2 * max(s.hx, s.hz)
            if h <= th["ledge_max"] and L >= th["manual_pad_min_length"] and 2 * min(s.hx, s.hz) >= 1.0:
                feats.append({"id": "manualpad:%s" % s.id, "type": "manual_pad", "length": r6(L), "width": r6(2 * min(s.hx, s.hz)),
                              "height": r6(h), "y": r6(s.y_a), "polygon_xz": [_v(c) for c in s.corners()], "collide": True,
                              "source": "town_data.gd LEDGES"})
    # platform edges -> curbs / ledges / drops / cliffs (steps in a walkable surface)
    for s in world.solids:
        if s.kind != "platform":
            continue
        cs = s.corners()
        for k in range(4):
            p, q = cs[k], cs[(k + 1) % 4]
            L = math.dist(p, q)
            n = max(1, int(L))
            ex, ez = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            ox, oz = ez, -ex  # outward for counter-clockwise? test both sides below
            cx, cz = s.cx, s.cz
            if (p[0] + ox - cx) ** 2 + (p[1] + oz - cz) ** 2 < (p[0] - ox - cx) ** 2 + (p[1] - oz - cz) ** 2:
                ox, oz = -ox, -oz
            runs = []
            for i in range(n):
                t = (i + 0.5) / n
                x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                top = s.top(x, z)
                inner = world.support(x - ox * 0.3, z - oz * 0.3, top + 0.01).y
                if abs(inner - top) > 0.01:
                    continue  # this stretch of edge is buried under something taller
                outer = world.support(x + ox * 0.3, z + oz * 0.3, top + 0.01)
                drop = top - outer.y
                cls = classify_step(drop, th) if drop > 0 else "seam"
                if cls == "seam":
                    if runs and runs[-1]["open"]:
                        runs[-1]["open"] = False
                    continue
                if runs and runs[-1]["open"] and runs[-1]["cls"] == cls and abs(runs[-1]["drop"] - drop) < 0.05:
                    runs[-1]["b"] = (x, top, z)
                    runs[-1]["n"] += 1
                else:
                    runs.append({"cls": cls, "drop": drop, "a": (x, top, z), "b": (x, top, z), "n": 1, "open": True, "below": outer.tag})
            for j, r in enumerate(runs):
                if r["n"] < 1:
                    continue
                feats.append({"id": "%s:edge%d:%d" % (s.id, k, j), "type": r["cls"], "subtype": "platform_edge",
                              "a": _v(r["a"]), "b": _v(r["b"]), "length": r6(max(1.0, math.dist(r["a"], r["b"]) + 1.0)),
                              "height": r6(r["drop"]), "outward_xz": [r6(ox), r6(oz)], "lower_surface": r["below"],
                              "rollable_off": r["drop"] <= th["drop_bail"], "snaps_without_air": r["drop"] <= th["floor_snap"],
                              "collide": True, "source": "town_data.gd PLATFORMS edge scan"})
    # road curbs (visual only in town_builder.gd: "curbs (visual only: skating over them stays smooth)")
    for r in world.td["ROADS"]:
        x1, z1, x2, z2, w, name = r
        horiz = abs(z1 - z2) < 0.01
        for side in (-1, 1):
            off = (w * 0.5 + 1.5 - 1.42) * side
            a = (x1, 0.14, z1 + off) if horiz else (x1 + off, 0.14, z1)
            b = (x2, 0.14, z2 + off) if horiz else (x2 + off, 0.14, z2)
            feats.append({"id": "curb:%s:%+d" % (name, side), "type": "curb", "subtype": "road_curb_visual", "a": _v(a), "b": _v(b),
                          "length": r6(math.dist(a, b)), "height": 0.11, "collide": False,
                          "note": "visual-only MultiMesh curb (0.16 m box at y+0.06 over a 0.03 m road top): physics rolls straight over it",
                          "source": "town_builder.gd _roads() curb_xf"})
    # hazards
    for s in world.solids:
        if s.kind in ("building", "container", "wall"):
            feats.append({"id": "hazard:%s" % s.id, "type": "hazard", "subtype": "wall", "polygon_xz": [_v(c) for c in s.corners()],
                          "top": r6(s.y_a), "bottom": r6(s.y_a - s.thickness), "collide": True, "source": "town_data.gd %s" % s.kind.upper()})
        elif s.kind == "platform" and s.surface == "grass":
            feats.append({"id": "hazard:grass:%s" % s.id, "type": "hazard", "subtype": "grass", "polygon_xz": [_v(c) for c in s.corners()],
                          "friction": FRICTION["grass"], "collide": True, "source": "town_builder.gd surface rule (Heights terraces)"})
    spots = []
    grind_pts = [(f["a"], f["b"]) for f in feats if f.get("grindable")]
    for name, v in world.td.get("SPOTS", {}).items():
        x, z = float(v[0]), float(v[1])
        near = min((min(math.hypot(x - a[0], z - a[2]), math.hypot(x - b[0], z - b[2])) for a, b in grind_pts), default=1e9)
        spots.append({"name": name, "pos": _v((x, world.td_ground_y(x, z), z)), "hidden": bool(v[2]), "skate_spot": near <= 12.0,
                      "nearest_grind_m": r6(near)})
    return {"frame": "Harbor End (town_data.gd): metres, +x east, +z south, +y up", "features": feats, "spots": spots,
            "spawn": [2.0, 0.1, -1.5], "solids": len(world.solids), "warnings": list(world.warnings)}


# --------------------------------------------------------------------------------------------- valley

def _profile(world: ValleyWorld, pts, step=2.0):
    """Densify a polyline (x, y?, z) to ~step metres and resample heights from the heightfield."""
    out = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = math.hypot(b[0] - a[0], b[-1] - a[-1])
        n = max(1, int(round(L / step)))
        for k in range(n):
            t = k / n
            out.append((a[0] + (b[0] - a[0]) * t, a[-1] + (b[-1] - a[-1]) * t))
    out.append((pts[-1][0], pts[-1][-1]))
    return [(x, world.support(x, z).y if False else world.hf.height_at(x, z), z) for x, z in out]


def _segments(world: ValleyWorld, prof, seg_len, th, kind, surface_hint):
    feats = []
    s_acc = [0.0]
    for i in range(1, len(prof)):
        s_acc.append(s_acc[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][2] - prof[i - 1][2]))
    total = s_acc[-1]
    nseg = max(1, int(round(total / seg_len)))
    bounds = [total * k / nseg for k in range(nseg + 1)]
    j = 0
    for k in range(nseg):
        idx = [i for i in range(len(prof)) if bounds[k] - 1e-6 <= s_acc[i] <= bounds[k + 1] + 1e-6]
        if len(idx) < 2:
            continue
        pts = [prof[i] for i in idx]
        grades, cross = [], []
        for i in range(1, len(pts)):
            run = math.hypot(pts[i][0] - pts[i - 1][0], pts[i][2] - pts[i - 1][2])
            if run > 1e-6:
                grades.append((pts[i][1] - pts[i - 1][1]) / run)
                dx, dz = (pts[i][0] - pts[i - 1][0]) / run, (pts[i][2] - pts[i - 1][2]) / run
                mx, mz = (pts[i][0] + pts[i - 1][0]) / 2, (pts[i][2] + pts[i - 1][2]) / 2
                cross.append((world.hf.height_at(mx + dz * 2, mz - dx * 2) - world.hf.height_at(mx - dz * 2, mz + dx * 2)) / 4.0)
        L = bounds[k + 1] - bounds[k]
        net = (pts[-1][1] - pts[0][1]) / L if L > 0 else 0.0
        mean_abs = float(np.mean(np.abs(grades))) if grades else 0.0
        mx_g2 = float(np.max(np.abs(grades))) if grades else 0.0
        win = [sum(grades[i:i + 3]) / 3.0 for i in range(max(1, len(grades) - 2))] if len(grades) >= 3 else grades
        mx_g = float(np.max(np.abs(win))) if win else 0.0  # 6 m window (3 cells)
        # 30 m window over the whole profile around this segment (the kit's own grade statistic)
        i0, i1 = idx[0], idx[-1]
        g30 = []
        for i in range(i0, i1 + 1):
            j0 = i
            while j0 > 0 and s_acc[i] - s_acc[j0] < 15.0:
                j0 -= 1
            j1 = i
            while j1 < len(prof) - 1 and s_acc[j1] - s_acc[i] < 15.0:
                j1 += 1
            if s_acc[j1] - s_acc[j0] > 1e-6:
                g30.append(abs(prof[j1][1] - prof[j0][1]) / (s_acc[j1] - s_acc[j0]))
        mx_g30 = max(g30) if g30 else mx_g
        mc = float(np.median(np.abs(cross))) if cross else 0.0
        surfs = {}
        for p in pts:
            sc = world.surface_class(p[0], p[2])
            surfs[sc] = surfs.get(sc, 0) + 1
        surf = max(surfs, key=surfs.get) if surfs else surface_hint
        mid = pts[len(pts) // 2]
        f = {"id": "%s:seg%02d" % (kind, j), "type": "bank" if th["bank_cross_min"] <= mc <= th["bank_cross_max"] else "slope" if abs(net) > th["flat_max_grade"] else "flat",
             "path": kind, "a": _v(pts[0]), "b": _v(pts[-1]), "mid": _v(mid), "length": r6(L), "net_grade": r6(net),
             "mean_abs_grade": r6(mean_abs), "max_grade": r6(mx_g), "max_grade_2m": r6(mx_g2), "max_grade_30m": r6(mx_g30), "grade_class": classify_grade(mx_g, th),
             "cross_slope": r6(mc), "surface": surf, "surface_counts": surfs, "normal": _v(world.hf.normal_at(mid[0], mid[2])),
             "rollable": mx_g30 <= th["roll_max_grade"], "terminal_speed_downhill": r6(terminal_speed(net)),
             "polyline": [_v(p) for p in pts[:: max(1, len(pts) // 8)]] + [_v(pts[-1])],
             "collide": True, "source": "features.json %s + valley_heightmap.r16" % kind}
        feats.append(f)
        j += 1
    return feats


def classify_prop_collider(node: dict) -> dict:
    (mnx, mny, mnz), (mxx, mxy, mxz) = node["aabb"]
    sx, sy, sz = mxx - mnx, mxy - mny, mxz - mnz
    up_area = tot = 0.0
    for t in node["tris"]:
        n, area = glb.face_normal(node["points"][t[0]], node["points"][t[1]], node["points"][t[2]])
        tot += area
        if n[1] > 0.95:
            up_area += area
    thin = min(sx, sz)
    long_ = max(sx, sz)
    if thin <= 0.2 and long_ >= 1.5 and mxy >= 0.6:
        cls = "rail"
    elif sy <= 1.0 and up_area >= 0.5 * sx * sz * 0.8 and long_ >= 1.5:
        cls = "deck"
    elif thin <= 0.6 and sy >= 2.0:
        cls = "pole"
    else:
        cls = "obstacle"
    return {"node": node["name"], "class": cls, "size": [r6(sx), r6(sy), r6(sz)], "top_y": r6(mxy), "tris": len(node["tris"]),
            "up_facing_area_m2": r6(up_area), "total_area_m2": r6(tot)}


def scan_valley(world: ValleyWorld, th: dict) -> Dict:
    hf = world.hf
    grade, aspect = hf.grade_grid()
    curv = hf.curvature_grid()
    total = grade.size
    hist = {"flat": int((grade <= th["flat_max_grade"]).sum()),
            "gentle": int(((grade > th["flat_max_grade"]) & (grade <= th["gentle_max_grade"])).sum()),
            "slope": int(((grade > th["gentle_max_grade"]) & (grade <= th["roll_max_grade"])).sum()),
            "steep": int((grade > th["roll_max_grade"]).sum())}
    surf_counts = {}
    if world.masks is not None:
        m = world.masks
        R, G, B, A = (m[..., i].astype(int) for i in range(4))
        cls = np.full(R.shape, "forest_duff", dtype=object)
        cls[A > 127] = "wetland_mud"
        cls[B * 16.0 / 255.0 < 1.25] = "trail_dirt"
        cls[G > 127] = "town_gravel"
        cls[R > 127] = "asphalt"
        u, c = np.unique(cls, return_counts=True)
        surf_counts = {str(k): int(v) for k, v in zip(u, c)}
        rollable_paved = int(((grade <= th["roll_max_grade"]) & ((R > 127) | (G > 127))).sum())
    else:
        rollable_paved = None
    summary = {"cells": int(total), "spacing_m": hf.dx, "size_m": [r6((hf.cols - 1) * hf.dx), r6((hf.rows - 1) * hf.dx)],
               "elevation_m": [r6(hf.h.min()), r6(hf.h.max())], "grade_hist": hist,
               "rollable_fraction": r6((grade <= th["roll_max_grade"]).mean()), "cliff_cells": int((grade > th["cliff_grade"]).sum()),
               "grade_p50": r6(np.percentile(grade, 50)), "grade_p90": r6(np.percentile(grade, 90)), "grade_max": r6(grade.max()),
               "curvature_p01_p99": [r6(np.percentile(curv, 1)), r6(np.percentile(curv, 99))],
               "surface_cells": surf_counts, "rollable_paved_cells": rollable_paved,
               "note": "HeightMapShape3D collision is 2 m: this finds rolls, banks and drops, not curbs"}
    feats: List[dict] = []
    trail = world.features.get("trail", {}).get("points_xyz", [])
    trail_check = None
    if trail:
        diffs = [abs(p[1] - hf.height_at(p[0], p[2])) for p in trail]
        trail_check = {"points": len(trail), "max_abs_dy_vs_r16": r6(max(diffs)), "mean_abs_dy": r6(float(np.mean(diffs))),
                       "kit_stats": {k: v for k, v in world.features["trail"].items() if k != "points_xyz"}}
        feats += _segments(world, _profile(world, trail, 2.0), th["segment_len_valley"], th, "trail", "trail_dirt")
    road = world.features.get("road", {}).get("points_xyz", [])
    if road:
        feats += _segments(world, _profile(world, road, 2.0), th["segment_len_valley"] * 2, th, "road", "asphalt")
    for s in world.solids:
        if s.kind == "deck":
            yaw = s.yaw
            fx, fz = math.sin(yaw), math.cos(yaw)
            lips = []
            for sign in (-1, 1):
                ex, ez = s.cx + fx * sign * (s.hz + 0.3), s.cz + fz * sign * (s.hz + 0.3)
                lips.append(r6(s.y_a - hf.height_at(ex, ez)))
            under = hf.height_at(s.cx, s.cz)
            feats.append({"id": "deck:%s" % s.id, "type": "manual_pad", "subtype": "footbridge_deck", "length": r6(2 * s.hz),
                          "width": r6(2 * s.hx), "y": r6(s.y_a), "height_above_creek": r6(s.y_a - under),
                          "end_lips": lips, "end_lip_classes": [classify_step(l, th) for l in lips],
                          "axis_xz": [r6(fx), r6(fz)], "polygon_xz": [_v(c) for c in s.corners()], "collide": True,
                          "source": s.meta.get("glb_node", "footbridge.glb")})
        elif s.kind == "pole":
            feats.append({"id": "hazard:%s" % s.id, "type": "hazard", "subtype": "pole", "center": _v((s.cx, s.y_a - s.thickness, s.cz)),
                          "radius": r6(s.hx), "height": r6(s.thickness), "collide": True, "source": "features.json lamps + sodium_streetlamp.glb collider"})
    for e in world.grind_edges:
        feats.append({"id": e.id, "type": "rail", "subtype": "handrail", "a": _v(e.a), "b": _v(e.b), "length": r6(e.length),
                      "height": e.meta.get("height_above_deck"), "slope": 0.0, "grindable": True, "collide": True, "source": e.source})
    props = []
    for p in world.catalog.get("props", []):
        path = os.path.join(world.kit_dir, p.get("glb_path", ""))
        if not os.path.isfile(path):
            continue
        cols = [n for n in glb.mesh_nodes(path) if "_col" in n["name"]]
        props.append({"id": p["id"], "glb": p["glb_path"], "license": p.get("license"), "collider_nodes": [classify_prop_collider(n) for n in cols]})
    nodes = []
    for key in ("trailhead", "overlook"):
        f = world.features.get(key)
        if isinstance(f, dict):
            nodes.append({"name": key, "pos": _v((f["x"], hf.height_at(f["x"], f["z"]), f["z"]))})
    return {"frame": "world kit valley (heightmap_meta.json): metres, +x east, +z south, +y up", "heightfield": summary,
            "trail_check": trail_check, "features": feats, "prop_library": props, "spots": nodes,
            "spawn": nodes[0]["pos"] if nodes else [0.0, 0.0, 0.0], "warnings": list(world.warnings)}


def scan(slice_dir: str = None, kit_dir: str = None, thresholds_path: str = None) -> Dict:
    th = load_thresholds(thresholds_path)
    out = {"schema": SCHEMA_SCAN, "tool": "skatepipe %s" % __version__, "thresholds": th, "domains": {}, "sources": []}
    if slice_dir:
        hw = HarborWorld(slice_dir)
        out["domains"]["harbor_end"] = scan_harbor(hw, th)
        out["sources"] += hw.sources
    if kit_dir:
        vw = ValleyWorld(kit_dir)
        out["domains"]["valley"] = scan_valley(vw, th)
        out["sources"] += vw.sources
    counts = {}
    for d, dom in out["domains"].items():
        for f in dom["features"]:
            counts.setdefault(d, {}).setdefault(f["type"], 0)
            counts[d][f["type"]] += 1
    out["counts"] = counts
    return out
