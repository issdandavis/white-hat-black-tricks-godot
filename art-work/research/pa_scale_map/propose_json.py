"""Build PROPOSED district_map / town_layout variants for Codet (Graphy 2, Dec 11 2026). Proposals only: the live kit
files in art-work/world_kit/districts/ are NOT modified. Output: studio/handoff/codet/pa_scale_update/."""
import copy, json, math, os, numpy as np
import pa_layout as L
KIT = "../../world_kit"
OUT = "../../../studio/handoff/codet/pa_scale_update"
BASE_DM = json.load(open(f"{KIT}/districts/district_map.json"))
BASE_TL = json.load(open(f"{KIT}/districts/town_layout.json"))
meta = json.load(open(f"{KIT}/terrain/heightmap_meta.json"))
H = np.load(f"{KIT}/data/_height_f32.npy")
def hy(x, z):
    c = int(round((x-meta["min_x"])/2)); r = int(round((z-meta["min_z"])/2))
    return float(H[min(max(r,0),1024), min(max(c,0),1024)])

HARBOR_ATMO = {"fog_tint":"#D6E2EA","fog_tint_amount":0.4,"fog_density_mul":1.25,"fog_end_mul":0.9,"ambient_tint":"#DCE8F0",
  "ambient_tint_amount":0.18,"ambient_energy_mul":1.0,"saturation_mul":0.95,"contrast_mul":1.0,"grade_tint":"#EEF4F8",
  "grade_tint_amount":0.35,"glow_mul":1.1,"sun_tint":"#FFE9CF","sun_tint_amount":0.12,
  "_note":"salt haze: cooler, foggier than Front St; golden hour hits the water hard (glow_mul)"}
SPIT_ATMO = dict(HARBOR_ATMO, fog_density_mul=1.4, saturation_mul=0.9, _note="windy, washed-out; gravel + driftwood; long sightlines back to town")
RAVINE_ATMO = {"fog_tint":"#C9D8C4","fog_tint_amount":0.3,"fog_density_mul":1.2,"fog_end_mul":0.85,"ambient_tint":"#CFE0C8",
  "ambient_tint_amount":0.25,"ambient_energy_mul":0.85,"saturation_mul":1.05,"contrast_mul":1.02,"grade_tint":"#E8F2E2","grade_tint_amount":0.3,"glow_mul":0.9}

def district(id_, name, centre, radii, rot, blend, style, atmo, lamps, ground, chan, foliage_tags, foliage, col, landmarks=(), proposed_props=(), priority=1.0):
    return {"id":id_, "name":name, "shape":{"type":"ellipse","centre_xz":list(centre),"radii_xz":list(radii),"rot_deg":rot},
            "blend_m":blend, "priority":priority, "style":style, "atmosphere":atmo, "lamps":lamps, "ground_tags":ground,
            "ground_channel":chan, "foliage_tags":foliage_tags, "foliage":foliage, "landmarks":list(landmarks),
            "thresholds":[], "climbables":[], "buildings":[], "props":[],
            "proposed_props":list(proposed_props), "_status":"PROPOSED Dec 11 (pa_scale_update)", "_col":col}

def spit_shape(pts):
    (ax, az), (bx, bz) = pts[0], pts[-1]
    return ((ax+bx)/2, (az+bz)/2), (math.hypot(bx-ax, bz-az)/2, 60), round(math.degrees(math.atan2(bz-az, bx-ax)), 1)

PROMENADE_LAMPS = {"color":"#FFE2B8","kelvin":3200,"type":"warm-white LED promenade post","energy":2.8,"range_m":16}
def new_districts(vid):
    v = L.A if vid == "A" else L.B
    lm = {x["name"].split(" (")[0]: x for x in v["landmarks"]}
    pier = next(x for x in v["landmarks"] if x["kind"] == "pier")["xz"]
    ferry = next(x for x in v["landmarks"] if x["kind"] == "ferry")["xz"]
    hc = (60, -160) if vid == "A" else (60, -660)
    sc, sr, srot = spit_shape(v["carve"]["spit"])
    out = [
     district("harbor_front", "Harbor End Waterfront (pier, ferry, promenade)", hc, (330, 110) if vid=="A" else (380,110), 0, 80,
        "Seawall promenade, Lantern Pier on pilings with the Gull Tower, ferry ramp, salt-stained timber + galvanised rail. Borrowed from PA's City Pier/Coho waterfront, ours.",
        HARBOR_ATMO, PROMENADE_LAMPS, ["wet_concrete","timber_decking","beach_gravel"], "G", ["street_trees_autumn","dune_grass"],
        {"tree_density_mul":0.15,"fern_density_mul":0.1,"alder_bias":0.3}, "#2f6fb5",
        landmarks=[{"id":"gull_tower","kind":"proposed_prop:pier_observation_tower","xz":list(pier),"height_m":16,"role":"skyline marker: seen from Front St, climbable to a view platform"},
                   {"id":"ferry_ramp","kind":"proposed_prop:ferry_ramp_and_terminal","xz":list(ferry),"height_m":9,"role":"daily ferry arrives/leaves (news, outsiders: 007-style stakes come in from here)"}],
        proposed_props=["pier_deck_segment_12m","pier_piling_pair","pier_observation_tower","ferry_ramp_and_terminal","seawall_rail_segment","promenade_bench","crab_pot_stack","driftwood_log_a"]),
     district("strait_spit", "Hookline Spit (gravel spit + light)", sc, sr, srot, 60,
        "Long gravel spit: driftwood, wind-bent grass, a single road, light station at the tip. Ediz Hook-inspired, ours.",
        SPIT_ATMO, {"color":"#FFF4E0","kelvin":4000,"type":"sparse road lamp + light-station beam","energy":2.0,"range_m":22},
        ["beach_gravel","driftwood","dune_grass"], "R", ["dune_grass","wind_bent_shrubs"], {"tree_density_mul":0.0,"fern_density_mul":0.0,"alder_bias":0.0}, "#c9a227",
        landmarks=[{"id":"hookline_light","kind":"proposed_prop:light_station","xz":list(v["carve"]["spit"][-1]),"height_m":12,"role":"rotating beam at night; sunset spot"}],
        proposed_props=["light_station","driftwood_log_a","driftwood_log_b","spit_road_segment","beach_access_steps"], priority=1.15 if vid == "A" else 1.0),
     district("pebble_ravine", "Pebble Creek Ravine (green strip through town)", (265, 400), (45, 250), 0, 40,
        "Narrow forested ravine that cuts between the downtown grid and the bluff, with log steps and a footbridge. Peabody Creek-inspired, ours.",
        RAVINE_ATMO, None, ["forest_duff","mossy_rock"], "A", ["douglas_fir","alder_groves","sword_fern"], {"tree_density_mul":1.4,"fern_density_mul":1.6,"alder_bias":0.4}, "#2e8b57",
        proposed_props=["footbridge","timber_path_steps","trailhead_sign"]),
    ]
    return out

def renames(d, vid):
    nm = {"main_st":"Harbor End Front Street (downtown)" if vid=="A" else "Harbor End Main St (upper town)",
          "wooded_gully":"Hollow Creek Ravine (wet-side trails)",
          "wetland_basin":"River-Mouth Marsh (outside the spit)" if vid=="A" else "Spit-Root Lagoon Marsh",
          "industrial_flats":"Hookbase Mill & Port Flats",
          "high_ridge":"Gale Ridge / Aethermoor Threshold"}
    if d["id"] in nm: d["_old_name"] = d["name"]; d["name"] = nm[d["id"]]

def build_dm(vid):
    dm = copy.deepcopy(BASE_DM); dm["version"] = f"pa_scale_proposal_{vid}_2026-12-11"
    v = L.A if vid == "A" else L.B
    dm["pa_scale_proposal"] = {
      "variant": vid, "title": v["title"], "status": "PROPOSAL ONLY - live kit unchanged",
      "sea_plane_y": L.SEA_Y, "codet_test_box_xz": {"x":[0,120],"z":[0,80],"rule":"nothing placed inside"},
      "terrain_edits": ([
        "Carve the bay where ground is under 22 m: from shore z=-100 (bending north to about z=-360 at x=-560) out to the spit; floor y -5..-13 with a 30 m soft edge. Hills over 22 m stay as natural bluffs (the east side becomes a bluff shore).",
        "Raise Hookline Spit (34 m wide, crown y +1.5) from the river-mouth marsh at (-260,-600) to the tip at (230,-690); harbour mouth opens NE between the tip and the east bluff (x 250..380).",
        "North of the spit, x -250..400: lower land under y 45 to y -10 (open strait). The existing wetland basin west of x -250 stays as the river-mouth marsh the spit grows from.",
        "Cut a mill terrace at y 3.0 around (-560,-340), r 90 m (ground there is about 30 m today: a quarry-like cut face behind the mill reads well)."] if vid == "A" else [
        "North flats: where z < -600 and terrain < 4 m, lower to y -6..-12 (bay).",
        "South of shore: fill creek channels below y 0 back to y -0.5 so the sea does not run up the creeks.",
        "Raise Hookline Spit (34 m wide, crown y +1.5) from (-900,-700) to (300,-1010); tip continues into the backdrop ring."]),
      "road_changes": (["Valley/Flats Rd now ends at the ferry ramp (x -95, z -100); north of it the old road bed becomes the ferry pier causeway.",
                        "New mill access road along the west shore: (-100,-100) -> (-420,-250) -> (-560,-300)."] if vid == "A" else
                       ["New Pier Rd: straight north from Main St at x 150 (east of Codet's test box) to the pier (z -700), passing the mill flats."]),
    }
    for d in dm["districts"]: renames(d, vid)
    if vid == "A":   # move industrial flats to the west shore (whole dressing translated)
        d = next(x for x in dm["districts"] if x["id"] == "industrial_flats")
        dx, dz = -560 - d["shape"]["centre_xz"][0], -340 - d["shape"]["centre_xz"][1]
        d["shape"]["centre_xz"] = [-560, -340]; d["shape"]["radii_xz"] = [190, 140]; d["_moved_by_xz"] = [dx, dz]
        for key in ("landmarks", "props", "buildings", "climbables", "thresholds"):
            for it in d.get(key, []) or []:
                if "xz" in it: it["xz"] = [round(it["xz"][0]+dx, 2), round(it["xz"][1]+dz, 2)]
    nd = new_districts(vid); i0 = max(x["index"] for x in dm["districts"])
    for k, d in enumerate(nd):
        d = {kk: vv for kk, vv in d.items() if kk != "_col"}; d["index"] = i0+1+k; dm["districts"].append(d)
    return dm

def build_tl(vid):
    tl = copy.deepcopy(BASE_TL); tl["version"] = f"pa_scale_proposal_{vid}_2026-12-11"
    if vid == "A":
        wf = {"promenade": {"x0":-200,"x1":330,"z0":-115,"z1":-100}, "seawall_z": -100,
              "pier_deck": {"x0":144,"x1":156,"z0":-255,"z1":-100,"deck_y":2.4,"piling_spacing_m":6}, "gull_tower_xz":[150,-245],
              "ferry_dock": {"x0":-101,"x1":-89,"z0":-240,"z1":-100}, "ferry_terminal_box": {"xz":[-120,-80],"size":[26,8,14],"mat":"corrugated"},
              "cross_streets": [{"name":"Pier Street (street ends at the pier: sightline to the tower)","x0":144,"x1":156,"z0":-100,"z1":104},
                                 {"name":"Ferry Street","x0":-40,"x1":-28,"z0":-100,"z1":104}],
              "waterfront_row": [{"prop":"town_storefront_brick","xz":[x,-80],"rot_y":0.0,"sign_row":i%4,"awning":["red","green"][i%2],"light":True}
                                 for i, x in enumerate([-190,-178,-166,180,192,204,216,232,248])] +
                                [{"prop":"town_corner_shop_clapboard","xz":[-150,-79],"rot_y":0.0,"sign_row":2,"light":True},
                                 {"prop":"town_walkup_apartments","xz":[270,-80],"rot_y":0.0},
                                 {"prop":"town_walkup_apartments","xz":[290,-80],"rot_y":0.0}]}
    else:
        wf = {"promenade": {"x0":-260,"x1":420,"z0":-615,"z1":-600}, "seawall_z": -600,
              "pier_deck": {"x0":144,"x1":156,"z0":-760,"z1":-600,"deck_y":2.4,"piling_spacing_m":6}, "gull_tower_xz":[150,-745],
              "ferry_dock": {"x0":-166,"x1":-154,"z0":-700,"z1":-600}, "ferry_terminal_box": {"xz":[-185,-585],"size":[26,8,14],"mat":"corrugated"},
              "cross_streets": [{"name":"Pier Road (Main St -> pier, 700 m; runs east of the test box)","x0":144,"x1":156,"z0":-600,"z1":104}],
              "waterfront_row": [{"prop":"town_utility_shopfront","xz":[x,-580],"rot_y":0.0} for x in (-120,-90,180,210,240)] +
                                [{"prop":"town_corner_shop_clapboard","xz":[120,-582],"rot_y":0.0,"sign_row":1,"light":True}]}
    tl["pa_scale_proposal"] = {"variant": vid, "status": "PROPOSAL ONLY", "waterfront": wf,
        "new_props_needed": ["pier_deck_segment_12m","pier_piling_pair","pier_observation_tower","ferry_ramp_and_terminal","seawall_rail_segment","light_station"],
        "note": "Existing Main St, 40 building shells and 5 micropaths are untouched. Rects are metres, same frame. town_builder.gd ignores this key until Codet wires it."}
    return tl

def check_testbox(obj, path="root"):
    bad = []
    x0, x1, z0, z1 = L.TEST_BOX
    if isinstance(obj, dict):
        if "xz" in obj and isinstance(obj["xz"], list) and len(obj["xz"]) == 2:
            x, z = obj["xz"]
            if x0 <= x <= x1 and z0 <= z <= z1: bad.append((path, obj["xz"]))
        if all(k in obj for k in ("x0","x1","z0","z1")):
            if not (obj["x1"] < x0 or obj["x0"] > x1 or obj["z1"] < z0 or obj["z0"] > z1): bad.append((path, "rect"))
        for k, v in obj.items(): bad += check_testbox(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj): bad += check_testbox(v, f"{path}[{i}]")
    return bad

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for vid in ("A", "B"):
        dm, tl = build_dm(vid), build_tl(vid)
        for name, obj in ((f"district_map.variant_{vid}.json", dm), (f"town_layout.variant_{vid}.json", tl)):
            bad = [b for b in check_testbox(obj) if "pa_scale_proposal" in b[0] or "industrial" in str(b[0]) or True]
            # base files already respect the box; only report new violations
            newbad = [b for b in check_testbox(obj) if b not in check_testbox(BASE_DM if 'district' in name else BASE_TL)]
            json.dump(obj, open(f"{OUT}/{name}", "w"), indent=1)
            print(name, "test-box violations (new):", newbad)
    # ground heights at proposed points (raw, before terrain edits)
    for v in (L.A, L.B):
        for lm in v["landmarks"]:
            if lm["xz"] and lm["zone"] == "playable": print(v["id"], lm["name"][:40], lm["xz"], "h=%.1f" % hy(*lm["xz"]))
