"""Export the region as a world_build (wb) world: zones (merged rectangles), roads and rivers as paths
(clipped at region borders so ports line up), buildings/trees as builtin placeholders, NPC spawns,
and world.json pointing at the region heightmap. Then `wb validate`, `wb preview` and `wb export`.
Reuses world_build's own API and CLI; nothing is re-implemented."""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys

from . import profiles as P
from .errors import BadInput, EnvError
from .render import WB_DIR
from .roads import KIND_NAME, WIDTH_M
from .branch import BRANCH_WIDTH_M

WB_BRANCH_KIND = {"logging_spur": "track", "trailhead_road": "track", "driveway": "driveway"}

AGENT = "region_sim"
ASSET = {"residential": ("builtin:house", "builtin:building"), "commercial": ("builtin:shop", "builtin:shop"),
         "downtown": ("builtin:building", "builtin:building"), "industrial": ("builtin:building", "builtin:building"),
         "harbor": ("builtin:container", "builtin:container"), "campus": ("builtin:building", "builtin:building"),
         "roadside": ("builtin:shop", "builtin:shop"), "civic": ("builtin:building", "builtin:building"),
         "logging": ("builtin:crate", "builtin:crate"), "rodeo": ("builtin:bench", "builtin:bench"),
         "park": ("builtin:tree", "builtin:tree")}
NPC = {"campus": "student", "commercial": "barista", "residential": "neighbor", "park": "jogger",
       "downtown": "shopkeeper", "roadside": "shopkeeper", "harbor": "neighbor", "civic": "librarian"}


def _wb():
    if WB_DIR not in sys.path:
        sys.path.insert(0, WB_DIR)
    try:
        import world_build  # noqa: F401
        from world_build import init_world, World
    except Exception as e:  # noqa: BLE001
        raise EnvError(f"world_build not importable from {WB_DIR}: {type(e).__name__}") from None
    return init_world, World


def _h(*parts):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def clip_polyline(pts, ox, oz, size):
    """Split a polyline at region borders; returns [(rid_col, rid_row, [points...])]. A diagonal step that would
    cross exactly through a region corner gets a 1 m detour so every border crossing is on an edge, not a corner."""
    def on_line(v, o):
        k = (v - o) / size
        return abs(k - round(k)) < 1e-9
    fixed = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        mx, mz = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
        if on_line(mx, ox) and on_line(mz, oz) and a[0] != b[0] and a[1] != b[1]:
            sx = 1.0 if b[0] > a[0] else -1.0
            sz = 1.0 if b[1] > a[1] else -1.0
            fixed.append((mx + sx, mz - sz))
        fixed.append(b)
    pieces = []
    cur, cur_reg = None, None
    for a, b in zip(fixed, fixed[1:]):
        ts = [0.0, 1.0]
        for axis, o in ((0, ox), (1, oz)):
            lo, hi = sorted((a[axis], b[axis]))
            k0, k1 = math.floor((lo - o) / size) + 1, math.ceil((hi - o) / size) - 1
            for k in range(int(k0), int(k1) + 1):
                line = o + k * size
                if b[axis] != a[axis] and lo < line < hi:
                    ts.append((line - a[axis]) / (b[axis] - a[axis]))
        ts = sorted(set(ts))
        for t0, t1 in zip(ts, ts[1:]):
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            if math.dist(p0, p1) < 1e-6:
                continue
            mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            reg = (int((mid[0] - ox) // size), int((mid[1] - oz) // size))
            if reg != cur_reg:
                if cur and len(cur) >= 2:
                    pieces.append((cur_reg[0], cur_reg[1], cur))
                cur, cur_reg = [p0], reg
            cur.append(p1)
    if cur and len(cur) >= 2:
        pieces.append((cur_reg[0], cur_reg[1], cur))
    out = []
    for c, r, pl in pieces:      # snap border points exactly onto the border line, cap point count
        snapped = []
        for x, z in pl:
            kx, kz = (x - ox) / size, (z - oz) / size
            if abs(kx - round(kx)) < 1e-7:
                x = ox + round(kx) * size
            if abs(kz - round(kz)) < 1e-7:
                z = oz + round(kz) * size
            if not snapped or math.dist(snapped[-1], (x, z)) > 1e-6:
                snapped.append((round(x, 4), round(z, 4)))
        for k in range(0, len(snapped) - 1, 500):
            seg = snapped[k:k + 501]
            if len(seg) >= 2:
                out.append((c, r, seg))
    return out


def merge_rects(cells_by_rc):
    """Greedy merge of a set of (col,row) cells into rectangles [(c0, r0, c1, r1)] inclusive."""
    left = set(cells_by_rc)
    rects = []
    for (c, r) in sorted(left, key=lambda t: (t[1], t[0])):
        if (c, r) not in left:
            continue
        c1 = c
        while (c1 + 1, r) in left:
            c1 += 1
        r1 = r
        while all((cc, r1 + 1) in left for cc in range(c, c1 + 1)):
            r1 += 1
        for rr in range(r, r1 + 1):
            for cc in range(c, c1 + 1):
                left.discard((cc, rr))
        rects.append((c, r, c1, r1))
    return rects


def build_ops(R, region_m, max_trees=1500):
    W = R.W
    per = int(round(region_m / R.cell))
    ops = {}

    def put(col, row, op):
        ops.setdefault((col, row), []).append(op)
    zone_cells = {}
    for i in range(W * R.H):
        c, r = i % W, i // W
        z = None
        if R.water[i] in (1, 2):
            z = "water"
        elif R.zone[i] is not None:
            z = R.zone[i]
        elif R.forest[i] > 0.55 and not R.roads.kind[i]:
            z = "forest"
        if z:
            zone_cells.setdefault((c // per, r // per, z), set()).add((c, r))
    for (rc, rr, z), cells in sorted(zone_cells.items()):
        for c0, r0, c1, r1 in merge_rects(cells):
            put(rc, rr, {"type": "paint_zone", "zone": z,
                         "rect": [R.ox + c0 * R.cell, R.oz + r0 * R.cell, R.ox + (c1 + 1) * R.cell, R.oz + (r1 + 1) * R.cell]})
    n_paths = 0
    for pl in R.roads.polylines():
        pts = [R.xz(i) for i in pl["cells"]]
        for c, r, seg in clip_polyline(pts, R.ox, R.oz, region_m):
            put(c, r, {"type": "add_path", "kind": KIND_NAME[pl["kind"]], "width": WIDTH_M[pl["kind"]],
                       "points": [list(p) for p in seg], "tags": ["region_sim", KIND_NAME[pl["kind"]]]})
            n_paths += 1
    for b in getattr(R, "branches", []):
        if b.get("street") or len(b["cells"]) < 2:
            continue
        kind = WB_BRANCH_KIND.get(b["kind"], "lane")
        pts = [R.xz(i) for i in b["cells"]]
        for c, r, seg in clip_polyline(pts, R.ox, R.oz, region_m):
            put(c, r, {"type": "add_path", "kind": kind, "width": BRANCH_WIDTH_M.get(b["kind"], 5.0),
                       "points": [list(p) for p in seg], "tags": ["region_sim", "branch", b["kind"]]})
            n_paths += 1
    for rv in R.rivers:
        w = max(1.5, min(24.0, sorted(rv["widths"])[len(rv["widths"]) // 2]))
        for c, r, seg in clip_polyline([tuple(p) for p in rv["points"]], R.ox, R.oz, region_m):
            put(c, r, {"type": "add_path", "kind": rv["kind"], "width": round(w, 1), "points": [list(p) for p in seg],
                       "tags": ["region_sim", "water", rv["id"]]})
            n_paths += 1
    n_build = n_trees = n_npc = 0
    for i in range(W * R.H):
        k = R.zone[i]
        if k is None or R.level[i] <= 0 or k not in ASSET:
            continue
        c, r = i % W, i // W
        x, z = R.xz(i)
        asset = ASSET[k][0 if R.level[i] < 2 else 1]
        rot = (_h(R.seed, i) % 4) * 90.0
        put(c // per, r // per, {"type": "place", "asset": asset, "pos": [round(x, 2), 0.0, round(z, 2)], "rot_y": rot,
                                 "tags": ["region_sim", k, f"level{R.level[i]}", R.settlements[R.owner[i]]["id"]]})
        n_build += 1
    cand = [i for i in range(W * R.H) if R.forest[i] > 0.6 and R.zone[i] is None and not R.roads.kind[i]
            and not R.water[i]]
    cand.sort(key=lambda i: (_h(R.seed, "tree", i), i))
    for i in sorted(cand[:max_trees]):
        c, r = i % W, i // W
        x, z = R.xz(i)
        jx = (_h(R.seed, "tx", i) % 2000) / 100.0 - 10.0
        jz = (_h(R.seed, "tz", i) % 2000) / 100.0 - 10.0
        put(c // per, r // per, {"type": "place", "asset": "builtin:tree", "pos": [round(x + jx, 2), 0.0, round(z + jz, 2)],
                                 "tags": ["region_sim", "tree", "nature"]})
        n_trees += 1
    access = R.roads.access_map()
    per_region_npc = {}
    for s in R.settlements:
        picked = 0
        for i in sorted(R.cells_of[s["idx"]], key=lambda i: (R.zoned_day[i], i)):
            if picked >= 4:
                break
            k = R.zone[i]
            a = access[i]
            if k not in NPC or R.level[i] <= 0 or a < 0:
                continue
            c, r = a % W, a // W
            key = (c // per, r // per)
            if per_region_npc.get(key, 0) >= 6:
                continue
            per_region_npc[key] = per_region_npc.get(key, 0) + 1
            x, z = R.xz(a)
            put(key[0], key[1], {"type": "spawn_npc", "archetype": NPC[k], "pos": [round(x, 2), 0.0, round(z, 2)],
                                 "count": 1, "tags": ["region_sim", s["id"]]})
            picked += 1
            n_npc += 1
    return ops, {"paths": n_paths, "buildings": n_build, "trees": n_trees, "npc_spawns": n_npc,
                 "zone_rects": sum(1 for v in ops.values() for o in v if o["type"] == "paint_zone")}


def export_world(R, out_dir, r16, meta, region_m=512.0, max_trees=1500, run_export=True):
    if region_m <= 0 or abs(region_m / R.cell - round(region_m / R.cell)) > 1e-9:
        raise BadInput(f"--wb-region-size ({region_m:g}) must be a positive multiple of the cell size ({R.cell:g})")
    init_world, World = _wb()
    wdir = os.path.join(out_dir, "wb_world")
    if os.path.exists(wdir):
        shutil.rmtree(wdir)
    cols = int(math.ceil(R.W * R.cell / region_m))
    rows = int(math.ceil(R.H * R.cell / region_m))
    tdir = os.path.join(wdir, "terrain")
    zone_types = {"water": "#3d8fd1", "forest": "#2f6b3a", "grass": "#7dbf5a", "road": "#55555f"}
    zone_types.update(P.ZONE_COLORS)
    kinds = ["highway", "arterial", "street", "lane", "track", "driveway", "river", "stream", "footpath", "rail", "bus", "skate_line", "road"]
    w = init_world(wdir, name=f"region_seed{R.seed}", cols=cols, rows=rows, region_size=float(region_m),
                   origin=(R.ox, R.oz), npc_per_region=8, npc_total=max(64, len(R.settlements) * 8),
                   zone_types=zone_types, path_kinds=kinds,
                   extra={"heightmap": {"r16": "terrain/region.r16", "meta": "terrain/heightmap_meta.json"},
                          "npc_registry": "auto",
                          "region_sim": {"seed": R.seed, "cell_m": R.cell, "note": "generated by region_sim"}})
    os.makedirs(tdir, exist_ok=True)
    shutil.copy(r16, os.path.join(tdir, "region.r16"))
    shutil.copy(meta, os.path.join(tdir, "heightmap_meta.json"))
    ops, counts = build_ops(R, region_m, max_trees)
    submitted = refused = 0
    problems = []
    for (c, r), lst in sorted(ops.items()):
        rid = f"r{c}_{r}"
        if c >= cols or r >= rows:
            continue
        w.claim(AGENT, rid, ttl=3600)
        for k in range(0, len(lst), 400):
            batch = lst[k:k + 400]
            try:
                w.submit(AGENT, batch, region=rid)
                submitted += len(batch)
            except Exception:  # noqa: BLE001 - fall back to one op at a time, skip the refused ones
                for op in batch:
                    try:
                        w.submit(AGENT, [op], region=rid)
                        submitted += 1
                    except Exception as e:  # noqa: BLE001
                        refused += 1
                        if len(problems) < 20:
                            problems.append(f"{rid} {op['type']}: {getattr(e, 'message', str(e))[:160]}")
        w.release(AGENT, rid)
    res = {"world": wdir, "regions": f"{cols}x{rows} of {region_m:g} m", "ops_submitted": submitted,
           "ops_refused": refused, "counts": counts, "refused_examples": problems}
    wb = os.path.join(WB_DIR, "wb")
    env = dict(os.environ, WB_WORLD=wdir, WB_AGENT=AGENT)
    v = subprocess.run([wb, "--json", "validate"], capture_output=True, text=True, env=env, timeout=1800)
    try:
        vj = json.loads(v.stdout)
        issues = vj.get("issues", [])
        by_rule = {}
        for it in issues:
            key = f"{it.get('severity')}:{it.get('rule')}"
            by_rule[key] = by_rule.get(key, 0) + 1
        res["validate"] = {"exit": v.returncode, "errors": vj.get("errors"), "warnings": vj.get("warnings"),
                           "by_rule": dict(sorted(by_rule.items())),
                           "error_examples": [it.get("message", "")[:160] for it in issues
                                              if it.get("severity") == "error"][:5]}
    except ValueError:
        res["validate"] = {"exit": v.returncode, "tail": (v.stdout + v.stderr)[-400:]}
    p = subprocess.run([wb, "preview", "--out", os.path.join(out_dir, "maps", "wb_preview.png")],
                       capture_output=True, text=True, env=env, timeout=1800)
    res["preview_exit"] = p.returncode
    if run_export:
        e = subprocess.run([wb, "export", "--out", os.path.join(out_dir, "wb_export"), "--format", "all"],
                           capture_output=True, text=True, env=env, timeout=3600)
        res["export_exit"] = e.returncode
        res["export_dir"] = os.path.join(out_dir, "wb_export", "world_build")
        if e.returncode:
            res["export_tail"] = (e.stdout + e.stderr)[-400:]
    res["ok"] = refused == 0 and res["validate"].get("exit") == 0 and (not run_export or res.get("export_exit") == 0)
    return res
