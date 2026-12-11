"""Log the Harbor End props in prop_catalog.json (+ town_layout pointer & harbor shells) (Dec 11 2026; ours). Run after
harbor_props_build.py and harbor_build.py. Idempotent: replaces entries with the same id; town_layout rebuilt from the backup."""
import json, os
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
cp = os.path.join(KIT, "prop_catalog.json"); C = json.load(open(cp))
def st(pid): return json.load(open(os.path.join(KIT, "props", pid + ".stats.json")))
NOTES = {
 "pier_deck_segment": ("waterfront/pier", 700, "12 x 12 m Lantern Pier deck segment (Poly Haven CC0 weathered planks + our cedar), chain along +Z; ORIGIN = deck top centre, creosote pilings hang 12 m. Deck + rail colliders."),
 "gull_tower": ("landmark", 1500, "Gull Tower: 17 m pier-end lookout, stair flight to a 9 m deck, white clapboard cabin with warm windows (win_sash), teal hip roof. Porch light at the cabin door."),
 "plaza_skate_ledge": ("waterfront/skate", 150, "Pier-plaza skate ledge 6 x 0.6 x 0.45 m with galvanised coping (grind edges listed in stats) + manual pad."),
 "promenade_rail": ("waterfront/rail", 200, "6 m seawall cap + galvanised rail, chain along +X; also used as bridge rails."),
 "harbor_bench": ("street/bench", 120, "Cedar slat bench, steel legs."),
 "pier_lamp": ("street/lamp", 220, "4.3 m teal harbour lantern post, globe lens 'lens_pier_FFD0A0' (warm LED 3000 K); light anchor at 4.0 m."),
 "ferry_terminal": ("building", 1200, "Strait Ferry terminal: glazed waiting room, butterfly roof, overhead walkway stub toward the slip (front +Z = toward the slip)."),
 "ferry_slip": ("waterfront", 1500, "Car-ferry slip: 24 m transfer span on a lift-tower frame + two timber dolphins; origin = shore end, span runs +Z."),
 "strait_ferry": ("skyline", 4000, "M/V Salt Kestrel (fictional) 104 m double-ended car ferry, skyline/docked prop only (no trip, no collider). Origin = waterline centre, long axis Z."),
 "marina_float": ("waterfront", 500, "24 m marina float with 3 finger piers; origin = deck top (sits at sea + 0.45)."),
 "small_boat": ("waterfront", 400, "7 m skiff with a wheelhouse; origin waterline."),
 "driftwood_log_a": ("beach", 180, "Bleached 7.5 m driftwood log with root flare (Hookline Spit beach)."),
 "driftwood_log_b": ("beach", 160, "Bleached 4.2 m driftwood log."),
 "hookline_light": ("landmark", 3000, "Hookline Light: 13 m white octagonal tower, red gallery + roof, beacon lens 'lens_beacon_FFF1D6'; spit tip."),
 "job_corner_cafe": ("building/job", 900, "JOB: Gull & Grind cafe (fictional), 14 x 16 m, walk-in: door gap 1.8 m (door), counter, espresso machine, pastry case, menu board, 3 tables / 9 stools, 5 pendant lights (interior_lights). work_station = barista spot behind the counter. Colliders: per-wall boxes with the door gap, counter, tables, floor, roof. UV2 generated on import (light_baking = static lightmaps)."),
 "job_auto_shop": ("building/job", 900, "JOB: Hookline Auto (fictional), 18 x 22 m, walk-in: two open bays + office door, two-post lift with a car on it, workbench, tool chest, tyre stacks, oil drums, pegboard, 5 fluorescent strips (interior_lights). work_station = beside the lift. Colliders per wall / lift post / bench / chest. UV2 generated on import."),
}
props = [p for p in C["props"] if p["id"] not in NOTES]
for pid, (vc, vr, note) in NOTES.items():
    s = st(pid)
    e = {"id": pid, "glb_path": "props/%s.glb" % pid, "license": "CC0" if pid == "pier_deck_segment" else "original", "visibility_range": vr,
         "visibility_range_margin": max(15, vr // 20), "multimesh": vc in ("beach", "street/bench", "waterfront/rail"), "visibility_class": vc,
         "tris_lod0": s["tris"], "collider": "convex (-convcolonly)" if s["collider_tris"] else "none", "district": "harbor_front" if pid not in ("driftwood_log_a", "driftwood_log_b", "hookline_light") else "strait_spit",
         "notes": note + " Metres, scale 1.0, front +Z unless noted. Textures ours (textures/harbor, textures/town, textures/district) + Poly Haven CC0 where noted."}
    for k_src, k_dst in (("footprint_m", "footprint_m"), ("height_m", "height_m"), ("light_anchor_godot", "light_anchor"), ("lamp_colour", "light_color"),
                         ("work_station_godot", "work_station"), ("work_station_facing_godot", "work_station_facing"), ("door_godot", "door"),
                         ("interior_lights_godot", "interior_lights"), ("interior_light_colour", "interior_light_color"), ("job_id", "job_id"), ("origin", "origin"),
                         ("grind_edges_godot", "grind_edges"), ("bays_godot", "bays"), ("office_door_godot", "office_door"), ("sign", "sign")):
        if k_src in s: e[k_dst] = s[k_src]
    if pid.startswith("job_"): e["lightmap"] = "static (UV2 on import, lightmap_texel_size 0.2)"
    props.append(e)
C["props"] = props
C["harbor"] = {"layout": "districts/harbor_layout.json", "builder": "scripts/harbor_builder.gd", "shader": "shaders/harbor_water.gdshader",
               "note": "Harbor End waterfront (Dec 11): organic roads from our heightmap (tools/harbor_build.py rules R1-R8), water, pier, spit, ferry skyline, jobs."}
json.dump(C, open(cp, "w"), indent=1)
bad = [p["id"] for p in C["props"] if p["license"] not in ("original", "CC0")]
print("catalog props", len(C["props"]), "bad licenses", bad)
# ---- town_layout: Variant A goes live: harbor shells join the town buildings (TownBuilder dresses + lights them) ----
TL = json.load(open(os.path.join(KIT, "terrain", "backup_pre_harbor_dec11", "town_layout.json")))
HL = json.load(open(os.path.join(KIT, "districts", "harbor_layout.json")))
rows = {"town_storefront_brick": 0, "town_corner_shop_clapboard": 1, "town_walkup_apartments": 2}
k = 0
for lot in HL["lots"]:
    if lot.get("job"): continue
    b = {"prop": lot["prop"], "xz": lot["xz"], "rot_y": lot["rot_y"], "light": lot["prop"] != "town_walkup_apartments", "harbor": True}
    if lot["prop"] in rows: b["sign_row"] = (rows[lot["prop"]] + k) % 4
    TL["buildings"].append(b); k += 1
TL["harbor_layout"] = "districts/harbor_layout.json"
TL["version"] = "2026-12-11"
TL["note"] = TL.get("note", "") + " | Dec 11: harbor shells appended (harbor: true) from districts/harbor_layout.json; jobs + waterfront built by HarborBuilder."
json.dump(TL, open(os.path.join(KIT, "districts", "town_layout.json"), "w"), indent=1)
print("town buildings", len(TL["buildings"]), "harbor shells", k)
