"""Re-seat the districts on the harbor terrain (Dec 11 2026; ours). Run after harbor_build.py.
Starts from terrain/backup_pre_harbor_dec11/district_map.json (idempotent) and:
  - industrial_flats -> 'East Wharf & Works' on the wharf fill under the east bluff (its old ground is bay now);
  - wetland_basin    -> 'Inlet Marsh' along the tidal creek mouth west of downtown, boardwalk regenerated on the bank;
  - adds harbor_front (seawall, pier, ferry dock, marina) and strait_spit (Hookline Spit) districts.
Placement is rule-based from the current heightmap (land checks), not from any real-world map."""
import json, os, math, numpy as np
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(os.path.join(HERE, ".."))
M = json.load(open(os.path.join(KIT, "terrain", "heightmap_meta.json"))); W, H, SP = M["width"], M["height"], M["spacing_m"]
Y = M["min_elevation_m"] + np.fromfile(os.path.join(KIT, "terrain", "valley_heightmap.r16"), "<u2").reshape(H, W) / 65535.0 * (M["max_elevation_m"] - M["min_elevation_m"])
HL = json.load(open(os.path.join(KIT, "districts", "harbor_layout.json"))); SEA = HL["sea_y"]
DM = json.load(open(os.path.join(KIT, "terrain", "backup_pre_harbor_dec11", "district_map.json")))
def y_at(x, z): return float(ndi.map_coordinates(Y, [[(z - M["min_z"]) / SP], [(x - M["min_x"]) / SP]], order=1)[0])
by = {d["id"]: d for d in DM["districts"]}
# ---- East Wharf & Works (industry sits on fill at the flats, served by the wharf road) ----
wx0, wx1, wz0, wz1 = HL["terrace"]["rect_x0x1z0z1"]
ind = by["industrial_flats"]
ind["name"] = "East Wharf & Works"
ind["shape"] = {"type": "ellipse", "centre_xz": [(wx0 + wx1) / 2 + 10, (wz0 + wz1) / 2], "radii_xz": [95, 150], "rot_deg": 0}
ind["blend_m"] = 70
ind["landmarks"] = [{"id": "water_tower", "kind": "water_tower", "xz": [488.0, -372.0], "height_m": 32, "role": "compass: marks the working wharf; red beacon at night"}]
ind["climbables"] = [{"xz": [492.6, -366.9], "y_offsets": [1.5, 11.0, 21.0], "note": "water tower ladder"}]
old_b = sorted(ind["buildings"], key=lambda b: -b["size"][0] * b["size"][2])
ind["buildings"] = []
zc = wz1 - 30.0
for b in old_b:                      # long sheds turned N-S along the east edge of the fill, stacked south->north
    L, Hh, D = b["size"]; L = min(L, 40.0); D = min(D, 24.0)
    if zc - L < wz0 + 40: break
    ind["buildings"].append({"xz": [round(wx1 - 6 - D / 2, 1), round(zc - L / 2, 1)], "size": [D, Hh, L], "mat": b["mat"]})
    zc -= L + 8
ind["props"] = [{"prop": "industrial_utility_shed", "xz": [wx0 + 9.0, round(z, 1)], "rot_y": 90} for z in np.arange(wz1 - 40, wz0 + 30, -34.0)]
ind["rail_spur"] = {"x": wx1 - 2.0, "z0": wz0 + 12, "z1": wz1 - 4}
ind["thresholds"] = [{"kind": "rail_spur_edge", "xz": [wx1 - 2.0, (wz0 + wz1) / 2], "note": "rail spur along the bluff toe (Lynch edge)"},
                     {"kind": "gate", "xz": [ (wx0 + wx1) / 2 - 4, wz1 + 2], "note": "wharf gate off the shore arterial"}]
ind["gantry"] = {"xz": [(wx0 + wx1) / 2 - 4, wz1 + 4], "span_x": [wx0 + 18, wx0 + 58], "height_m": 6.5, "text": "EAST  WHARF"}
# ---- Inlet Marsh: the tidal creek mouth keeps the wet vernacular ----
inl = (Y < SEA)
zs = np.arange(-120.0, 170.0, 4.0); cl = []
for z in zs:
    r = int(round((z - M["min_z"]) / SP)); cs = np.where(inl[r, int((-340 - M["min_x"]) / SP):int((-140 - M["min_x"]) / SP)])[0]
    if len(cs): cl.append((-340 + cs.mean() * SP, z, (cs.max() - cs.min()) * SP))
cl = np.array(cl)
wet = by["wetland_basin"]; wet["name"] = "Inlet Marsh"
mid = cl[len(cl) // 2]
wet["shape"] = {"type": "ellipse", "centre_xz": [round(float(cl[:, 0].mean()), 1), round(float(cl[:, 1].mean()), 1)], "radii_xz": [70, 160], "rot_deg": 0}
wet["blend_m"] = 60
bw = []; 
for x, z, wdt in cl[::1]:
    if z < -95: continue          # keep clear of the arterial bridge and the shore trail
    bx = x + wdt / 2 + 3.0        # east bank, just above the water
    for k in range(8):
        if y_at(bx, z) > SEA + 0.4: break
        bx += 1.5
    if y_at(bx, z) < SEA + 6: bw.append((bx, z))
bw = np.array(bw[: 44])
props = []
for i in range(len(bw) - 1):
    a, b = bw[i], bw[i + 1]; rot = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
    props.append({"prop": "wetland_boardwalk_reeds", "xz": [round(float((a[0] + b[0]) / 2), 2), round(float((a[1] + b[1]) / 2), 2)], "rot_y": round(rot, 1), "snap": "max_ground"})
wet["props"] = props
end = bw[-1]; wet["landmarks"] = [{"id": "heron_blind", "kind": "heron_blind", "xz": [round(float(end[0]) + 4, 1), round(float(end[1]) + 3, 1)], "height_m": 6, "role": "end of the inlet boardwalk"}]
wet["climbables"] = [{"xz": [round(float(end[0]) + 4, 1), round(float(end[1]) + 5.1, 1)], "y_offsets": [1.2, 4.2], "note": "heron blind ladder"}]
wet["thresholds"] = [{"kind": "boardwalk_start", "xz": [round(float(bw[0][0]), 1), round(float(bw[0][1]), 1)], "note": "trail ends, boardwalk begins"}]
# ---- new: harbor_front + strait_spit ----
pier = HL["waterfront"]["pier"]; spit = np.array(HL["spit"]["line"])
ang = math.degrees(math.atan2(spit[-1, 1] - spit[0, 1], spit[-1, 0] - spit[0, 0]))
harbor = {"id": "harbor_front", "index": 7, "name": "Harbor Front", "shape": {"type": "ellipse", "centre_xz": [40.0, -168.0], "radii_xz": [420, 62], "rot_deg": 0},
  "blend_m": 50, "priority": 1.15,
  "style": "Working waterfront: tarred pilings, galvanised rails, weathered cedar decking, salt-stained concrete seawall, gull-white trim; cute but used",
  "atmosphere": {"fog_tint": "#D4DCD6", "fog_tint_amount": 0.35, "fog_density_mul": 1.15, "fog_end_mul": 0.9, "ambient_tint": "#E6EEE8", "ambient_tint_amount": 0.15,
                 "ambient_energy_mul": 1.0, "saturation_mul": 0.96, "contrast_mul": 1.03, "grade_tint": "#F2F4EE", "grade_tint_amount": 0.35, "glow_mul": 1.05},
  "lamps": {"color": "#FFE6CC", "kelvin": 4000, "type": "mixed: LED cobra-heads on the arterial, sodium on the side streets, warm LED on the pier", "energy": 4.0, "range_m": 22},
  "ground_tags": ["seawall_concrete", "pier_decking", "wet_gravel"], "ground_channel": None, "foliage_tags": ["dune_grass"],
  "foliage": {"tree_density_mul": 0.1, "fern_density_mul": 0.2, "alder_bias": 0.0},
  "landmarks": [{"id": "gull_tower", "kind": "gull_tower", "xz": [round(pier["root"][0] + pier["dir"][0] * pier["length"] * pier["tower_at"], 1), round(pier["root"][1] + pier["dir"][1] * pier["length"] * pier["tower_at"], 1)], "height_m": 18, "role": "pier-end lookout; visible from Main St cross street"}],
  "thresholds": [{"kind": "seawall", "xz": [40.0, -152.0], "note": "the arterial runs the seawall; cross streets T into it"}], "buildings": [], "props": []}
strait = {"id": "strait_spit", "index": 8, "name": "Hookline Spit", "shape": {"type": "ellipse", "centre_xz": [round(float(spit[:, 0].mean()), 1), round(float(spit[:, 1].mean()), 1)], "radii_xz": [round(float(np.hypot(*(spit[-1] - spit[0])) / 2 + 30), 1), 46], "rot_deg": round(ang, 2)},
  "blend_m": 40, "priority": 1.2,
  "style": "Exposed gravel spit: bleached driftwood, packed-gravel road, salt-scrubbed light tower, wind-bent dune grass; big sky",
  "atmosphere": {"fog_tint": "#DDE4E2", "fog_tint_amount": 0.4, "fog_density_mul": 0.9, "fog_end_mul": 1.2, "ambient_tint": "#F0F2EE", "ambient_tint_amount": 0.15,
                 "ambient_energy_mul": 1.05, "saturation_mul": 0.95, "contrast_mul": 1.02, "grade_tint": "#FFF4E6", "grade_tint_amount": 0.3, "glow_mul": 1.1},
  "lamps": {"color": "#FFD0A0", "kelvin": 3000, "type": "warm LED bollard lights along the spit road", "energy": 2.5, "range_m": 14},
  "ground_tags": ["packed_gravel", "driftwood_beach", "dune_grass"], "ground_channel": None, "foliage_tags": ["dune_grass"],
  "foliage": {"tree_density_mul": 0.0, "fern_density_mul": 0.0, "alder_bias": 0.0},
  "landmarks": [{"id": "hookline_light", "kind": "light_tower", "xz": HL["spit"]["light"]["xz"], "height_m": 14, "role": "spit tip; turning beam at night"}],
  "thresholds": [{"kind": "spit_root", "xz": [round(float(spit[0, 0]), 1), round(float(spit[0, 1]), 1)], "note": "bluff road becomes the gravel spit road"}], "buildings": [], "props": []}
DM["districts"] = [d for d in DM["districts"] if d["id"] not in ("harbor_front", "strait_spit")] + [harbor, strait]
# sanity: every district item on land
bad = []
for d in DM["districts"]:
    for k in ("landmarks", "buildings", "props", "climbables"):
        for it in d.get(k) or []:
            if k == "props" and it.get("snap") == "max_ground": continue
            if k == "landmarks" and it["kind"] in ("gull_tower",): continue
            if y_at(*it["xz"]) < SEA + 0.3: bad.append((d["id"], k, it["xz"]))
DM["version"] = DM.get("version", 1) + 1 if isinstance(DM.get("version"), int) else "harbor-dec11"
json.dump(DM, open(os.path.join(KIT, "districts", "district_map.json"), "w"), indent=1)
print("districts", [d["id"] for d in DM["districts"]]); print("wharf buildings", len(ind["buildings"]), "sheds", len(ind["props"]), "boardwalk segs", len(props), "in-water items", bad)
