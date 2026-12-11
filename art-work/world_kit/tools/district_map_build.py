"""Writes districts/district_map.json (Graphy 2 World Graphics Kit, ours). Edit the tables here, rerun, reimport."""
import json, math, os
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
feat = json.load(open(os.path.join(KIT, "data", "features.json")))

def atm(fog_tint, fog_amt, fog_density_mul, fog_end_mul, amb_tint, amb_amt, amb_energy_mul, sat_mul, contrast_mul,
        grade_tint, grade_amt, sun_tint=None, sun_amt=0.0, glow_mul=1.0):
    d = dict(fog_tint=fog_tint, fog_tint_amount=fog_amt, fog_density_mul=fog_density_mul, fog_end_mul=fog_end_mul,
             ambient_tint=amb_tint, ambient_tint_amount=amb_amt, ambient_energy_mul=amb_energy_mul,
             saturation_mul=sat_mul, contrast_mul=contrast_mul, grade_tint=grade_tint, grade_tint_amount=grade_amt, glow_mul=glow_mul)
    if sun_tint: d.update(sun_tint=sun_tint, sun_tint_amount=sun_amt)
    return d

ov = feat["overlook"]; wl = feat["wetland"]; br = feat["bridge"]; th = feat["trailhead"]
# boardwalk: industrial gravel edge -> wetland shore, 4 m segments
bw0, bw1 = (-226.0, -636.0), (-334.0, -744.0)
L = math.dist(bw0, bw1); nseg = int(L // 4.0); dirx, dirz = (bw1[0] - bw0[0]) / L, (bw1[1] - bw0[1]) / L
rot = math.degrees(math.atan2(dirx, dirz))
boardwalk = [{"prop": "wetland_boardwalk_reeds", "xz": [round(bw0[0] + dirx * (i * 4 + 2), 2), round(bw0[1] + dirz * (i * 4 + 2), 2)], "rot_y": round(rot, 2), "snap": "max_ground"} for i in range(nseg)]
# campus path banner posts: up the bench step from the Main St apron to the quad
banners = []
for k in range(9):
    x = 560 + k * 22
    for side in (-1, 1): banners.append({"prop": "campus_banner_post", "xz": [x, 110 + side * 6], "rot_y": 90.0 * -side})
sheds = [{"prop": "industrial_utility_shed", "xz": xz, "rot_y": r} for xz, r in
         [([-24, -360], 90), ([-22, -432], 90), ([92, -430], -90), ([22, -432], 90), ([110, -505], 180), ([-22, -515], 90)]]
# cairn: behind the overlook clearing, opposite the view to town
vx, vz = ov["view_to"][0] - ov["x"], ov["view_to"][2] - ov["z"]; vl = math.hypot(vx, vz); vx, vz = vx / vl, vz / vl
cairn_xz = [round(ov["x"] + vx * 6.0, 2), round(ov["z"] + vz * 6.0, 2)]   # on the lip, toward town: lantern readable from the valley
cairn_rot = round(math.degrees(math.atan2(-vx, -vz)), 2)                    # front (+Z) faces the arriving walker (from the clearing)

D = [
 {"id": "campus_hill", "index": 1, "name": "Harbor State Campus Hill",
  "shape": {"type": "ellipse", "centre_xz": [690, 120], "radii_xz": [250, 330], "rot_deg": 0}, "blend_m": 110, "priority": 1.0,
  "style": "Collegiate: warm brick + sandstone ashlar, crisp paths, crimson/gold banners (our 'neokitsch warmth', no wealth message)",
  "atmosphere": atm("#F2E2C6", 0.35, 0.75, 1.15, "#FFE3C0", 0.22, 1.05, 1.08, 1.03, "#FFF0DC", 0.5, "#FFE6C8", 0.15),
  "lamps": {"color": "#FFD9A8", "kelvin": 3000, "type": "warm-white LED banner lantern", "energy": 2.6, "range_m": 14},
  "ground_tags": ["mown_lawn", "sandstone_paths", "clean_gravel"], "ground_channel": "G",
  "foliage_tags": ["specimen_trees", "open_lawn", "alder_groves"], "foliage": {"tree_density_mul": 0.3, "fern_density_mul": 0.25, "alder_bias": 0.55},
  "landmarks": [{"id": "bell_tower", "kind": "bell_tower", "xz": [762, 110], "height_m": 34, "role": "weenie at the end of the banner-post path; compass east, visible from Main St"}],
  "thresholds": [{"kind": "elevation_step", "xz": [575, 110], "note": "the bench step (~40 m) up from the Main St apron; banner-post path climbs it"}],
  "buildings": [{"xz": [708, 153], "size": [34, 14, 22], "mat": "brick"}, {"xz": [708, 67], "size": [34, 14, 22], "mat": "brick"},
                {"xz": [806, 40], "size": [28, 13, 20], "mat": "sandstone"}, {"xz": [812, 182], "size": [24, 16, 30], "mat": "sandstone"},
                {"xz": [720, -20], "size": [40, 14, 18], "mat": "brick"}, {"xz": [730, 240], "size": [36, 12, 20], "mat": "brick"}],
  "climbables": [{"xz": [756.4, 110], "y_offsets": [1.4], "note": "bell tower door step (future climb route)"}],
  "props": banners},
 {"id": "main_st", "index": 2, "name": "Harbor End Main St",
  "shape": {"type": "ellipse", "centre_xz": [60, 40], "radii_xz": [240, 190], "rot_deg": 0}, "blend_m": 80, "priority": 1.0,
  "style": "Main Street (kitsch-lite): dense shopfronts, lit windows, signage, PNW college downtown",
  "atmosphere": atm("#E8D2B8", 0.15, 1.0, 1.0, "#FFD8B0", 0.12, 1.0, 1.04, 1.02, "#FFEBD6", 0.3),
  "lamps": {"color": "#FF9A3C", "kelvin": 2000, "type": "high-pressure sodium cobra-head", "energy": 5.0, "range_m": 26},
  "ground_tags": ["asphalt", "town_gravel", "curb_concrete"], "ground_channel": None,
  "foliage_tags": ["street_edge_firs", "dense_forest_edge_band"], "foliage": {"tree_density_mul": 0.7, "fern_density_mul": 0.6, "alder_bias": 0.0},
  "landmarks": [{"id": "marquee_blade", "kind": "marquee_blade", "xz": [55, 124], "height_m": 20, "role": "lit vertical kitsch sign between the south-row shopfronts, facing the road; town 'you are here'"}],
  "thresholds": [{"kind": "foliage_wall", "xz": [-150, 120], "note": "dense 10-15 m forest edge band to the woods"},
                 {"kind": "underpass", "xz": [-60, -175], "note": "road gantry over the road marks the step to the flats"}],
  "buildings": [], "props": []},
 {"id": "industrial_flats", "index": 3, "name": "Creek & Industrial Flats",
  "shape": {"type": "ellipse", "centre_xz": [40, -430], "radii_xz": [300, 200], "rot_deg": 0}, "blend_m": 110, "priority": 1.0,
  "style": "Utility (entropism): corrugated steel, patched paint, gravel yards, rail spur; function over style",
  "atmosphere": atm("#B8C8C0", 0.45, 1.35, 0.75, "#C8DDE0", 0.3, 0.95, 0.8, 1.06, "#E2F0EA", 0.55, "#E8F4F0", 0.12, 1.1),
  "lamps": {"color": "#D9F2E6", "kelvin": 4200, "type": "clear mercury-vapour / metal-halide work light (greenish white)", "energy": 7.0, "range_m": 24},
  "ground_tags": ["compacted_gravel", "worn_asphalt", "oil_stains", "rail_ballast"], "ground_channel": "R",
  "foliage_tags": ["sparse_scrub", "creekside_alders"], "foliage": {"tree_density_mul": 0.05, "fern_density_mul": 0.2, "alder_bias": 0.8},
  "landmarks": [{"id": "water_tower", "kind": "water_tower", "xz": [60, -430], "height_m": 32, "role": "compass north, red beacon at night"}],
  "thresholds": [{"kind": "rail_spur_edge", "xz": [-46, -430], "note": "rail spur along x=-46 z -660..-240 (Lynch edge)"},
                 {"kind": "underpass", "xz": [-60, -175], "note": "road gantry from Main St"}],
  "rail_spur": {"x": -46, "z0": -660, "z1": -240},
  "gantry": {"xz": [-60, -175], "span_x": [-80, -40], "height_m": 6.5, "text": "FLATS  /  WETLAND"},
  "climbables": [{"xz": [64.6, -424.9], "y_offsets": [1.5, 11.0, 21.0], "note": "water tower ladder"}],
  "buildings": [{"xz": [20, -393], "size": [44, 10, 20], "mat": "corrugated"}, {"xz": [78, -472], "size": [36, 9, 18], "mat": "corrugated"},
                {"xz": [-2, -472], "size": [26, 8, 16], "mat": "corrugated"}, {"xz": [100, -380], "size": [24, 7, 14], "mat": "concrete"},
                {"xz": [30, -540], "size": [46, 11, 22], "mat": "corrugated"}, {"xz": [130, -430], "size": [30, 8, 40], "mat": "corrugated"}],
  "props": sheds},
 {"id": "wooded_gully", "index": 4, "name": "Wet-Side Wooded Trails & Gully",
  "shape": {"type": "ellipse", "centre_xz": [-330, 330], "radii_xz": [230, 330], "rot_deg": -15}, "blend_m": 120, "priority": 1.0,
  "style": "Wild: no architecture; blue-green canopy, dappled sun, cool mist, packed dirt, mossy boulders",
  "atmosphere": atm("#9FC4BC", 0.4, 1.2, 0.85, "#B8E0D0", 0.3, 0.92, 1.02, 1.03, "#E0F4EA", 0.5, "#EEFFE4", 0.1),
  "lamps": None,
  "ground_tags": ["forest_duff", "packed_trail_dirt", "mossy_rock"], "ground_channel": None,
  "foliage_tags": ["douglas_fir", "sword_fern", "riparian_alder", "mossy_boulders"], "foliage": {"tree_density_mul": 1.2, "fern_density_mul": 1.25, "alder_bias": 0.0},
  "landmarks": [], "landmark_note": "deliberately none (Disney Adventureland rule): mystery; orientation comes from the ridge cairn glimpsed uphill",
  "thresholds": [{"kind": "bridge", "xz": [round(br["x"], 2), round(br["z"], 2)], "note": "creek footbridge from town"},
                 {"kind": "trailhead", "xz": [round(th["x"], 2), round(th["z"], 2)], "note": "trailhead sign"}],
  "buildings": [], "props": []},
 {"id": "wetland_basin", "index": 5, "name": "Wetland / Swamp Basin",
  "shape": {"type": "ellipse", "centre_xz": [-430, -800], "radii_xz": [320, 235], "rot_deg": 0}, "blend_m": 130, "priority": 1.0,
  "style": "Wet vernacular: weathered cedar boardwalk, reeds and cattails, alder snags",
  "atmosphere": atm("#8FC9C2", 0.6, 1.6, 0.55, "#A8E6DC", 0.35, 0.95, 0.92, 1.0, "#DCF6F0", 0.6, "#E4FFF6", 0.12),
  "mood_overrides": {"SODIUM_NIGHT": {"fog_density_mul": 1.3, "fog_end_mul": 0.7}},
  "lamps": None,
  "ground_tags": ["wetland_mud", "standing_water", "reed_beds"], "ground_channel": "B",
  "foliage_tags": ["riparian_alder", "reeds", "skunk_cabbage_ferns"], "foliage": {"tree_density_mul": 0.5, "fern_density_mul": 1.0, "alder_bias": 0.9},
  "landmarks": [{"id": "heron_blind", "kind": "heron_blind", "xz": [-342, -753], "height_m": 6, "role": "end of the boardwalk"}],
  "thresholds": [{"kind": "boardwalk_start", "xz": list(bw0), "note": "gravel ends, boardwalk begins"}],
  "climbables": [{"xz": [-342, -750.9], "y_offsets": [1.2, 4.2], "note": "heron blind ladder"}],
  "buildings": [], "props": boardwalk},
 {"id": "high_ridge", "index": 6, "name": "High Ridge / Aethermoor Threshold",
  "shape": {"type": "ellipse", "centre_xz": [ov["x"], ov["z"]], "radii_xz": [190, 160], "rot_deg": 0}, "blend_m": 120, "priority": 1.2,
  "style": "Threshold: lichen granite + aged brass, teal rune inlay; violet/gold/teal shift (hint of Aethermoor)",
  "atmosphere": atm("#B9A6D6", 0.45, 0.7, 1.25, "#9FE0D6", 0.25, 1.05, 1.12, 1.05, "#FFE6C0", 0.45, "#FFD9A0", 0.25, 1.2),
  "lamps": {"color": "#FFC870", "kelvin": 2400, "type": "brass oil-style lantern (gold)", "energy": 3.5, "range_m": 16},
  "ground_tags": ["granite_scree", "heather", "mossy_rock"], "ground_channel": "A",
  "foliage_tags": ["wind_thinned_firs", "low_ferns"], "foliage": {"tree_density_mul": 0.75, "fern_density_mul": 0.7, "alder_bias": 0.0},
  "landmarks": [{"id": "lantern_cairn", "kind": "prop:ridge_lantern_cairn", "xz": cairn_xz, "height_m": 2.15, "role": "glows gold at night; seen from town as a point of light"}],
  "thresholds": [{"kind": "switchback_crest", "xz": [-380, 700], "note": "last switchbacks; fog thins, colour shifts"}],
  "climbables": [{"xz": cairn_xz, "y_offsets": [2.5], "note": "cairn top"}],
  "buildings": [], "props": [{"prop": "ridge_lantern_cairn", "xz": cairn_xz, "rot_y": cairn_rot, "scale": 1.0}]},
]
fallback = {"id": "valley_floor", "index": 0, "name": "Valley floor (between districts)",
            "atmosphere": atm("#FFFFFF", 0.0, 1.0, 1.0, "#FFFFFF", 0.0, 1.0, 1.0, 1.0, "#FFFFFF", 0.0),
            "lamps": {"color": "#FF9A3C", "kelvin": 2000, "type": "high-pressure sodium", "energy": 5.0, "range_m": 26},
            "ground_tags": ["forest_duff"], "foliage_tags": ["douglas_fir"], "foliage": {"tree_density_mul": 1.0, "fern_density_mul": 1.0, "alder_bias": 0.0}}
out = {
 "kit": "Graphy 2 World Graphics Kit", "version": 1, "license": "original",
 "units": "metres, +x east, +z south, +y up (same as heightmap_meta.json / features.json)",
 "query": {
  "algorithm": [
   "For each district: local = rotate((x,z) - centre_xz, -rot_deg); r = length(local / radii_xz).",
   "Signed edge distance in metres d = (r - 1) * |local| / r  (d = -min(radii) at the exact centre; <0 inside).",
   "Raw weight w = priority * smoothstep(0, 1, clamp(0.5 - d / blend_m, 0, 1))   (0.5 on the ellipse edge, 1 at blend_m/2 inside, 0 at blend_m/2 outside).",
   "Fallback weight w0 = max(0, 1 - sum(w)); normalise all weights by (w0 + sum(w)).",
   "Dominant district = argmax weight (fallback 'valley_floor' wins if nothing else is > its weight)."],
  "gdscript": "WKDistrictMap.load_default().query(x, z) -> {id, name, weight, weights{id:w}, district{...}}; .district_at(x, z) -> id",
  "python": "tools/district_query.py: query(x, z) -> (dominant_id, {id: weight})",
  "blend_atmosphere": "Overrides are relative to the active WorldLighting mood: colours are hue-shifted toward *_tint at *_amount (keeping the mood's luminance), numbers are multiplied (*_mul). Mixed by weight; the fallback contributes identity."},
 "fallback": fallback, "districts": D}
p = os.path.join(KIT, "districts", "district_map.json"); json.dump(out, open(p, "w"), indent=1); print("wrote", p, "props:", sum(len(d["props"]) for d in D))
