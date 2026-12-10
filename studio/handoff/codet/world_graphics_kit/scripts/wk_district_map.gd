## WKDistrictMap: loads districts/district_map.json and answers "which district is (x, z)?" (Graphy 2 World Graphics Kit, ours).
## Same maths as tools/district_query.py. Pure data, no nodes: safe to use from Codet's world_build, AI, audio, UI.
##   var dm := WKDistrictMap.load_default()
##   dm.district_at(x, z)            -> "main_st"
##   dm.query(x, z)                  -> {id, name, weight, weights: {id: w}, district: {...json entry...}}
##   dm.get_district("industrial_flats") -> json entry (lamps, atmosphere, ground_tags, foliage_tags, landmarks, ...)
class_name WKDistrictMap
extends RefCounted

const DEFAULT_PATH := "res://world_kit/districts/district_map.json"

var data: Dictionary = {}
var districts: Array = []
var fallback: Dictionary = {}
var _by_id: Dictionary = {}

static func load_default() -> WKDistrictMap:
	return load_from(DEFAULT_PATH)

static func load_from(path: String) -> WKDistrictMap:
	var dm := WKDistrictMap.new()
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed is Dictionary:
		dm.data = parsed
		dm.districts = parsed.get("districts", [])
		dm.fallback = parsed.get("fallback", {})
		for d in dm.districts: dm._by_id[d.id] = d
		dm._by_id[dm.fallback.get("id", "valley_floor")] = dm.fallback
	else:
		push_error("WKDistrictMap: could not parse " + path)
	return dm

func get_district(id: String) -> Dictionary:
	return _by_id.get(id, fallback)

func ids() -> Array:
	return _by_id.keys()

## signed distance (metres) from the district's ellipse edge; < 0 inside
static func edge_distance(d: Dictionary, x: float, z: float) -> float:
	var s: Dictionary = d.shape
	var c := Vector2(s.centre_xz[0], s.centre_xz[1])
	var r := Vector2(s.radii_xz[0], s.radii_xz[1])
	var local := (Vector2(x, z) - c).rotated(deg_to_rad(-float(s.get("rot_deg", 0.0))))
	var q := (local / r).length()
	if q < 0.000001: return -minf(r.x, r.y)
	return (q - 1.0) * local.length() / q

## normalised weights {id: w} (fallback included); sums to 1
func weights_at(x: float, z: float) -> Dictionary:
	var w := {}
	var tot := 0.0
	for d in districts:
		var e := edge_distance(d, x, z)
		var v := float(d.get("priority", 1.0)) * smoothstep(0.0, 1.0, clampf(0.5 - e / float(d.blend_m), 0.0, 1.0))
		if v > 0.0:
			w[d.id] = v; tot += v
	var w0 := maxf(0.0, 1.0 - tot)
	tot += w0
	w[fallback.get("id", "valley_floor")] = w0
	for k in w.keys():
		w[k] = w[k] / tot
		if w[k] <= 0.0: w.erase(k)
	return w

func query(x: float, z: float) -> Dictionary:
	var w := weights_at(x, z)
	var best := ""
	var bw := -1.0
	for k in w:
		if w[k] > bw: bw = w[k]; best = k
	var d := get_district(best)
	return {"id": best, "name": d.get("name", best), "weight": bw, "weights": w, "district": d}

func district_at(x: float, z: float) -> String:
	return query(x, z).id

## Small RGBA weight texture over the heightmap extent for the terrain shader:
## R = industrial gravel/asphalt wear, G = campus lawn, B = wetland mud boost, A = ridge granite/heather.
func make_ground_image(min_x: float, min_z: float, max_x: float, max_z: float, size := 256) -> Image:
	var im := Image.create(size, size, false, Image.FORMAT_RGBA8)
	var chan := {"R": 0, "G": 1, "B": 2, "A": 3}
	for py in size:
		for px in size:
			var x := lerpf(min_x, max_x, (px + 0.5) / size)
			var z := lerpf(min_z, max_z, (py + 0.5) / size)
			var c := [0.0, 0.0, 0.0, 0.0]
			var w := weights_at(x, z)
			for k in w:
				var ch = get_district(k).get("ground_channel")
				if ch is String and chan.has(ch): c[chan[ch]] += w[k]
			im.set_pixel(px, py, Color(c[0], c[1], c[2], c[3]))
	return im

## foliage clearings for district buildings / props / landmarks: [[Vector2 centre, radius_m], ...]
func clearings() -> Array:
	var out := []
	var prop_r := {"campus_banner_post": 7.0, "industrial_utility_shed": 6.0, "wetland_boardwalk_reeds": 2.5, "ridge_lantern_cairn": 2.0}
	for d in districts:
		for b in d.get("buildings", []):
			out.append([Vector2(b.xz[0], b.xz[1]), Vector2(b.size[0], b.size[2]).length() * 0.5 + 6.0])
		for p in d.get("props", []):
			out.append([Vector2(p.xz[0], p.xz[1]), prop_r.get(p.prop, 3.0)])
		for lm in d.get("landmarks", []):
			if String(lm.kind).begins_with("prop:"): continue
			out.append([Vector2(lm.xz[0], lm.xz[1]), 12.0])
		if d.has("rail_spur"):
			var r: Dictionary = d.rail_spur
			var z: float = r.z0
			while z <= float(r.z1):
				out.append([Vector2(r.x, z), 5.0]); z += 10.0
	return out
