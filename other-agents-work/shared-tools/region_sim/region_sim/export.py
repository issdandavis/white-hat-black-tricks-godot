"""Writers: region.json, heightmap (.r16 + meta in world_build's format), growth log (JSONL + Markdown),
checks, and the run report (Markdown + JSON)."""
import array
import hashlib
import json
import math
import os
import sys

from . import SCHEMA, __version__
from . import city as C
from . import profiles as P
from .roads import KIND_NAME, WIDTH_M, HIGHWAY
from .branch import BRANCH_WIDTH_M as BRANCH_WIDTH


def _r(v, n=1):
    return round(float(v), n)


def heightmap(R, out_dir, name="region"):
    os.makedirs(out_dir, exist_ok=True)
    lo, hi = min(R.h), max(R.h)
    if hi - lo < 1e-6:
        hi = lo + 1.0
    arr = array.array("H", (int(round((h - lo) / (hi - lo) * 65535)) for h in R.h))
    if sys.byteorder != "little":
        arr.byteswap()
    r16 = os.path.join(out_dir, f"{name}.r16")
    with open(r16, "wb") as f:
        f.write(arr.tobytes())
    meta = {"format": "r16, unsigned 16-bit little-endian, row-major; row 0 = min_z (north), col 0 = min_x (west)",
            "width": R.W, "height": R.H,
            "min_x": R.ox + 0.5 * R.cell, "max_x": R.ox + (R.W - 0.5) * R.cell,
            "min_z": R.oz + 0.5 * R.cell, "max_z": R.oz + (R.H - 0.5) * R.cell,
            "spacing_m": R.cell, "min_elevation_m": lo, "max_elevation_m": hi,
            "decode": "y = min_elevation_m + v / 65535 * (max_elevation_m - min_elevation_m); "
                      "x = min_x + col * spacing_m; z = min_z + row * spacing_m",
            "axes": "metres, +x east, +z south, +y up", "sea_level_m": 0.0,
            "source": f"region_sim {__version__} seed {R.seed} (original, procedurally generated; CC0-compatible)"}
    mp = os.path.join(out_dir, "heightmap_meta.json")
    with open(mp, "w") as f:
        json.dump(meta, f, indent=1)
    return r16, mp


def region_doc(R):
    roads = []
    for pl in R.roads.polylines():
        cells = pl["cells"]
        roads.append({"kind": KIND_NAME[pl["kind"]], "width_m": WIDTH_M[pl["kind"]],
                      "points": [[_r(x), _r(z)] for x, z in (R.xz(i) for i in cells)],
                      "bridge_points": [k for k, i in enumerate(cells) if R.water[i]]})
    days = R.day_log[-7:] if len(R.day_log) > 1 else R.day_log
    towns = []
    for s in R.settlements:
        x, z = R.xz(s["cell"])
        last = R.day_log[-1]["towns"][s["id"]]
        net = {}
        for d in days:
            t = d["towns"][s["id"]]
            for k, v in t["produced"].items():
                net[k] = net.get(k, 0.0) + v / len(days)
            for k, v in t["consumed"].items():
                net[k] = net.get(k, 0.0) - v / len(days)
        links = [l for l in R.links if s["id"] in (l["from"], l["to"])]
        personas = {}
        for r in R.residents:
            if r.town == s["idx"]:
                personas[r.persona] = personas.get(r.persona, 0) + 1
        towns.append({
            "id": s["id"], "name": s["name"], "kind": s["kind"], "tier": s["tier"], "role": s["role"],
            "centre": [_r(x), _r(z)], "elevation_m": _r(R.h[s["cell"]]), "radius_m": _r(s["radius"] * R.cell),
            "street_layout": s.get("layout_style"), "economy": s["economy"], "faction": s["faction"], "mood": s["mood"],
            "districts": s["districts"], "population": last["population"], "popularity": last["popularity"],
            "built_levels": last["built_levels"], "demand": last["demand"], "shortages": last["shortages"],
            "net_resources_per_day": {k: _r(v, 2) for k, v in sorted(net.items())},
            "exports": sorted(k for k, v in net.items() if v > 0.5),
            "imports": sorted(k for k, v in net.items() if v < -0.5),
            "personas": dict(sorted(personas.items())),
            "links": [{"to": l["to"] if l["from"] == s["id"] else l["from"], "name": l["name"], "kind": l["kind"]}
                      for l in links],
        })
    links = []
    for l in R.links:
        length = sum(math.dist(R.xz(a), R.xz(b)) for a, b in zip(l["cells"], l["cells"][1:]))
        links.append({"name": l["name"], "from": l["from"], "to": l["to"], "kind": l["kind"],
                      "length_m": _r(length), "drive_minutes_at_70kmh": _r(length / 1000.0 / 70.0 * 60.0, 1),
                      "points": [[_r(x), _r(z)] for x, z in (R.xz(i) for i in l["cells"])]})
    zones = []
    for i in range(R.W * R.H):
        if R.zone[i] is not None:
            x, z = R.xz(i)
            zones.append([_r(x), _r(z), R.zone[i], R.level[i], R.settlements[R.owner[i]]["id"], R.zoned_day[i]])
    lakes = []
    for lk in R.lakes:
        xs = [R.xz(i) for i in lk["cells"]]
        lakes.append({"level_m": lk["level"], "depth_m": lk["depth"], "cells": len(lk["cells"]),
                      "centre": [_r(sum(p[0] for p in xs) / len(xs)), _r(sum(p[1] for p in xs) / len(xs))],
                      "bbox": [_r(min(p[0] for p in xs) - R.cell / 2), _r(min(p[1] for p in xs) - R.cell / 2),
                               _r(max(p[0] for p in xs) + R.cell / 2), _r(max(p[1] for p in xs) + R.cell / 2)]})
    src = {}
    for d in R.decisions:
        src[d["source"]] = src.get(d["source"], 0) + 1
    doc = {
        "schema": SCHEMA, "generator": f"region_sim {__version__}", "seed": R.seed,
        "grid": {"width": R.W, "height": R.H, "cell_m": R.cell, "origin_xz": [R.ox, R.oz],
                 "bounds_xz": [R.ox, R.oz, R.ox + R.W * R.cell, R.oz + R.H * R.cell],
                 "axes": "metres, +x east, +z south, +y up (Godot / world_build convention)"},
        "days": R.days, "terrain": dict(R.terrain_choices, **R.meta_terrain, peak_m=_r(max(R.h)),
                                         lowest_m=_r(min(R.h)), stream_threshold_cells=_r(R.t_stream),
                                         river_threshold_cells=_r(R.t_river)),
        "settlements": towns, "links": links, "roads": roads,
        "rivers": [{k: v for k, v in rv.items() if k != "cells"} for rv in R.rivers],
        "lakes": lakes,
        **_branch_doc(R),
        "zones": {"columns": ["x", "z", "kind", "level", "town", "zoned_day"], "rows": zones,
                  "colors": P.ZONE_COLORS},
        "stockpile": R.day_log[-1]["stockpile"], "population": len(R.residents),
        "residents_sample": [r.to_json(R) for r in sorted(R.residents, key=lambda r: r.id)[:40]],
        "decisions": {"total": len(R.decisions), "by_source": dict(sorted(src.items())),
                      "policy": R.policy.describe()},
        "license": "Generated content: original, CC0-compatible. No third-party assets.",
    }
    doc["digest"] = digest(doc)
    return doc


def _branch_doc(R):
    if not getattr(R, "cprofile", None):
        return {}
    br = []
    for b in R.branches:
        pts = [[_r(x), _r(z)] for x, z in (R.xz(i) for i in b["cells"])]
        rec = {"id": b["id"], "kind": b["kind"], "link": b["link"], "station_m": b["station_m"], "length_m": b["length_m"],
               "width_m": BRANCH_WIDTH.get(b["kind"], 5.0), "dead_end": bool(b.get("dead_end")), "loop": bool(b.get("loop")),
               "parent": b.get("parent"), "points": pts}
        if b.get("feature"):
            rec["feature"] = b["feature"]
        br.append(rec)
    return {"branches": br, "corridor_profile": {"id": R.cprofile.id, "name": R.cprofile.name,
                                                 "summary": R.branch_summary,
                                                 "license": R.cprofile.doc.get("license", "")}}


def digest(doc):
    d = {k: v for k, v in doc.items() if k not in ("digest", "decisions")}
    return hashlib.sha256(json.dumps(d, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


def checks(R):
    out = []

    def add(name, ok, detail):
        out.append({"check": name, "ok": bool(ok), "detail": detail})
    bad = 0
    for rv in R.rivers:
        cells = [c for c in rv["cells"] if not R.ocean[c] and not R.lake[c]]
        for a, b in zip(cells, cells[1:]):
            if R.h[b] > R.h[a] + 0.05:
                bad += 1
    add("rivers_flow_downhill", bad == 0, f"{bad} uphill steps in {len(R.rivers)} waterways")
    dry = sum(1 for rv in R.rivers if rv["ends_in"] == "dry")
    add("rivers_reach_an_outlet", dry == 0, f"{dry} waterways end on dry land (ocean/lake/river/edge are fine)")
    sea = sum(1 for rv in R.rivers if rv["ends_in"] == "ocean")
    add("some_river_reaches_the_sea", sea > 0, f"{sea} waterways reach the ocean")
    he = R.settlements[0]["cell"]
    seen = {he}
    stack = [he]
    while stack:
        i = stack.pop()
        for j in R.roads.adj.get(i, {}):
            if j not in seen:
                seen.add(j)
                stack.append(j)
    unlinked = [s["name"] for s in R.settlements if s["cell"] not in seen]
    add("every_town_linked_by_road", not unlinked, "unlinked: " + (", ".join(unlinked) or "none"))
    wet = sum(1 for i in range(R.W * R.H) if R.zone[i] is not None and R.water[i])
    add("no_zones_on_water", wet == 0, f"{wet} zoned water cells")
    homestead = getattr(R, "homestead_cells", set())
    nofront = sum(1 for i in range(R.W * R.H) if R.zone[i] is not None and not C.frontage(R, i)
                  and not (i in homestead and any(R.roads.kind[j] for j, _d in R.neigh.n8[i])))
    add("zones_have_street_frontage", nofront == 0,
        f"{nofront} zoned cells without a street/arterial next to them ({len(homestead)} roadside homesteads allowed)")
    sats = [s for s in R.settlements if s["tier"] == "satellite"]
    kinds = {s["kind"] for s in sats}
    add("satellites_2_to_4_distinct", 2 <= len(sats) <= 4 and len(kinds) == len(sats),
        f"{len(sats)} satellites: {', '.join(s['name'] for s in sats)}")
    empty = [s["name"] for s in R.settlements if R.day_log[-1]["towns"][s["id"]]["population"] == 0]
    add("every_town_has_people", not empty, "empty: " + (", ".join(empty) or "none"))
    if getattr(R, "cprofile", None):
        wetb = [b["id"] for b in R.branches for i in b["cells"][1:] if R.water[i] or R.ocean[i]]
        add("branches_stay_dry", not wetb, f"{len(wetb)} branch cells in water")
        loose = [b["id"] for b in R.branches if not b.get("parent") and R.roads.kind[b["cells"][0]] != HIGHWAY and not b.get("street")
                 and R.roads.kind[b["cells"][0]] < 1]
        add("branches_attach_to_roads", not loose, f"unattached: {', '.join(loose[:5]) or 'none'}")
        add("branches_present", len(R.branches) > 0, f"{len(R.branches)} branch roads")
    hw = [l for l in R.links if l["kind"] in ("highway", "interstate")]
    add("highways_link_satellites", len(hw) >= len(sats), f"{len(hw)} highway links")
    return out


def growth_log(R, out_dir):
    jp = os.path.join(out_dir, "growth_log.jsonl")
    with open(jp, "w") as f:
        for d in R.day_log:
            f.write(json.dumps(d, sort_keys=True) + "\n")
    ids = [s["id"] for s in R.settlements]
    names = [s["name"] for s in R.settlements]
    lines = ["# Growth log", "", f"Seed {R.seed}, {R.W}x{R.H} cells of {R.cell:g} m, {R.days} days. "
             "Population counts resident agents. Happy = Stronghold-style popularity (0-100).", "",
             "| day | total | " + " | ".join(names) + " | wood | stone | food | fuel | road cells | actions |",
             "|---|---|" + "---|" * len(names) + "---|---|---|---|---|---|"]
    for d in R.day_log:
        t = d["towns"]
        cells = " | ".join(f"{t[i]['population']} ({t[i]['popularity']:.0f})" for i in ids)
        st = d["stockpile"]
        lines.append(f"| {d['day']} | {d['population']} | {cells} | {st.get('wood', 0):.0f} | {st.get('stone', 0):.0f} | "
                     f"{st.get('food', 0):.0f} | {st.get('fuel', 0):.0f} | {d['road_cells']} | {len(d['actions'])} |")
    lines += ["", "## Notable events (first 60)", ""]
    for e in [e for e in R.events if e["type"] != "arrived"][:60]:
        lines.append("- day {day}: {txt}".format(day=e["day"], txt=", ".join(f"{k} {v}" for k, v in e.items() if k != "day")))
    mp = os.path.join(out_dir, "growth_log.md")
    with open(mp, "w") as f:
        f.write("\n".join(lines) + "\n")
    return jp, mp


def report(R, out_dir, doc, chk, files, wb=None, usage=None):
    ok = all(c["ok"] for c in chk) and (wb is None or wb.get("ok", False) or wb.get("skipped"))
    rep = {"schema": "region-sim-report/1", "verdict": "PASS" if ok else "FAIL", "seed": R.seed,
           "digest": doc["digest"], "grid": doc["grid"], "days": R.days, "population": doc["population"],
           "terrain": doc["terrain"],
           "settlements": [{k: s[k] for k in ("id", "name", "kind", "population", "popularity", "exports", "imports",
                                              "street_layout")} for s in doc["settlements"]],
           "checks": chk, "files": files, "world_build": wb, "timing_s": R.timing,
           "policy": R.policy.describe(), "policy_stats": getattr(R.policy, "stats", {}),
           "llm_usage": usage}
    with open(os.path.join(out_dir, "report.json"), "w") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
    L = [f"# region_sim report: {rep['verdict']}", "",
         f"Seed **{R.seed}**, {R.W}x{R.H} cells of {R.cell:g} m ({R.W * R.cell / 1000:.1f} km square), "
         f"{R.days} days, digest `{doc['digest']}`. Policy: `{json.dumps(R.policy.describe(), sort_keys=True)}`.", "",
         "## Terrain", "",
         f"Ridges **{doc['terrain']['ridge']}**, erosion **{doc['terrain']['erosion']}**, lakes **{doc['terrain']['lakes']}**, "
         f"rivers **{doc['terrain']['rivers']}**, forest **{doc['terrain']['forest']}**. Peak {doc['terrain']['peak_m']} m. "
         f"{sum(1 for r in doc['rivers'] if r['kind'] == 'river')} river reaches, "
         f"{sum(1 for r in doc['rivers'] if r['kind'] == 'stream')} streams, {len(doc['lakes'])} lakes.", "",
         "## Settlements", "", "| town | kind | people | happy | layout | exports | imports |", "|---|---|---|---|---|---|---|"]
    for s in doc["settlements"]:
        L.append(f"| {s['name']} | {s['kind']} | {s['population']} | {s['popularity']:.0f} | {s['street_layout']} | "
                 f"{', '.join(s['exports']) or '-'} | {', '.join(s['imports']) or '-'} |")
    L += ["", "## Links", "", "| road | from | to | km | minutes at 70 km/h |", "|---|---|---|---|---|"]
    for l in doc["links"]:
        L.append(f"| {l['name']} | {l['from']} | {l['to']} | {l['length_m'] / 1000:.1f} | {l['drive_minutes_at_70kmh']} |")
    if doc.get("corridor_profile"):
        cp = doc["corridor_profile"]
        L += ["", f"## Branch roads (corridor profile `{cp['id']}`)", ""]
        sm = cp.get("summary") or {}
        L.append(f"{sm.get('branches', 0)} branch roads: " + ", ".join(f"{v} {k}" for k, v in sorted(sm.get("kinds", {}).items())))
        for lk, pl in sorted((sm.get("plans") or {}).items()):
            L.append(f"- {lk}: plan `{pl}`")
    L += ["", "## Checks", ""]
    for c in chk:
        L.append(f"- {'PASS' if c['ok'] else 'FAIL'} `{c['check']}`: {c['detail']}")
    if wb:
        L += ["", "## world_build export", ""]
        for k, v in wb.items():
            if k != "log_tail":
                L.append(f"- {k}: {v}")
    if usage:
        L += ["", "## LLM usage", "", f"- {json.dumps(usage, sort_keys=True)}",
              f"- decisions by source: {json.dumps(doc['decisions']['by_source'], sort_keys=True)}"]
    L += ["", "## Files", ""] + [f"- {k}: `{v}`" for k, v in sorted(files.items())]
    L += ["", f"Timing (s): {json.dumps(R.timing, sort_keys=True)}"]
    with open(os.path.join(out_dir, "report.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    return rep
