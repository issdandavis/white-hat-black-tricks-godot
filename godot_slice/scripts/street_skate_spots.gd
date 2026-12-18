class_name StreetSkateSpots
extends Node3D
## Milestone 1: Park-to-Cafe-Row street skate spots along Harbor End Skatepark <-> Front St <-> Cafe Row.
## Integrates Graphy 2's 6 verified CC0 PBR GLB street-skate assets with exact rail/lip splines
## from data/skatepark/cafe_row_street_skate_specs.json (rail_ledge_specs.json).
## Placed cleanly on north/south curb aprons and the south plaza edge so they NEVER obstruct:
##   - doors (z = -3.3..-4.0: Cafe Row Coffee x=15, Harbor Pawn x=30, Skatepark x=40)
##   - PedNet sidewalk lanes & continuous skate route (north z = -1.5, south z = 10.5)
##   - Front St traffic lanes (z = 0.0..9.0) or Dock Rd (x = 41.5..48.5)
##   - FreeLoop / loop_check walk routes

const MODEL_DIR := "res://assets/models/street_skate/"
const SPECS_PATH := "res://data/skatepark/cafe_row_street_skate_specs.json"

var spots: Array[Dictionary] = []
var loaded_assets: Dictionary = {} # asset_key -> instance count
var arch_lanterns: Array[OmniLight3D] = []
var _route: RouteNet
var _specs: Dictionary = {}

func setup(route_net: RouteNet) -> StreetSkateSpots:
	name = "StreetSkateSpots"
	_route = route_net
	spots.clear()
	loaded_assets.clear()
	arch_lanterns.clear()
	_load_specs()
	_build_skatepark_exit_arch()
	_build_wayfinding_signposts()
	_build_park_curb_apron()
	_build_front_st_ledge()
	_build_cafe_row_bench()
	_build_cafe_south_stairs()
	_build_south_corner_curb()
	_build_arcade_flatbar()
	_build_west_curb_drop()
	return self

func _load_specs() -> void:
	_specs.clear()
	if not FileAccess.file_exists(SPECS_PATH):
		return
	var txt := FileAccess.get_file_as_string(SPECS_PATH)
	var parsed = JSON.parse_string(txt)
	if typeof(parsed) == TYPE_DICTIONARY:
		_specs = parsed

func _asset_spec(key: String) -> Dictionary:
	var assets: Dictionary = _specs.get("assets", {})
	return assets.get(key, {})

func _mat(col: Color, rough := 0.82, metal := 0.05) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = rough
	m.metallic = metal
	return m

func _solid_box(parent: Node3D, pos: Vector3, sz: Vector3, mat: Material, surf := "paved", rot_deg := Vector3.ZERO, visible_mesh := true) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.position = pos
	sb.rotation_degrees = rot_deg
	sb.collision_layer = 1
	sb.collision_mask = 0
	sb.set_meta("surface", surf)
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = sz
	cs.shape = sh
	sb.add_child(cs)
	if visible_mesh:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = sz
		mi.mesh = bm
		mi.material_override = mat
		sb.add_child(mi)
	parent.add_child(sb)
	return sb

func _collider_aabb(parent: Node3D, mn: Vector3, mx: Vector3, surf := "paved") -> StaticBody3D:
	var sz := mx - mn
	var ctr := (mn + mx) * 0.5
	return _solid_box(parent, ctr, sz, null, surf, Vector3.ZERO, false)

func _place_glb(parent: Node3D, asset_key: String, glb_file: String, node_name: String, pos: Vector3, rot_y := 0.0) -> Node3D:
	var path := MODEL_DIR + glb_file
	var holder := Node3D.new()
	holder.name = node_name
	holder.position = pos
	holder.rotation.y = rot_y
	parent.add_child(holder)
	if ResourceLoader.exists(path):
		var res := load(path)
		if res is PackedScene:
			var inst: Node3D = (res as PackedScene).instantiate()
			inst.name = "Mesh"
			holder.add_child(inst)
			loaded_assets[asset_key] = int(loaded_assets.get(asset_key, 0)) + 1
	return holder

func _register(id: String, label: String, district: String, kind: String, a: Vector3, b: Vector3, draw_route := false) -> void:
	if _route != null:
		_route.add(a, b, kind, draw_route)
	spots.append({
		"id": id,
		"label": label,
		"district": district,
		"kind": kind,
		"a": a,
		"b": b,
		"pos": (a + b) * 0.5,
	})

func _register_spec_splines(holder: Node3D, asset_key: String, base_id: String, label: String, district: String, prefer_kind := "") -> int:
	var spec := _asset_spec(asset_key)
	var xf := holder.transform
	var count := 0
	var rails: Array = spec.get("rails_local", [])
	for i in rails.size():
		var r: Dictionary = rails[i]
		var a_arr: Array = r.get("a", [0, 0, 0])
		var b_arr: Array = r.get("b", [0, 0, 0])
		var wa := xf * Vector3(float(a_arr[0]), float(a_arr[1]), float(a_arr[2]))
		var wb := xf * Vector3(float(b_arr[0]), float(b_arr[1]), float(b_arr[2]))
		var sid := base_id if i == 0 else "%s_seg%d" % [base_id, i]
		_register(sid, label, district, prefer_kind if prefer_kind != "" else "rail", wa, wb, false)
		count += 1
	var lips: Array = spec.get("lips_local", [])
	for i in lips.size():
		var l: Dictionary = lips[i]
		var a_arr: Array = l.get("a", [0, 0, 0])
		var b_arr: Array = l.get("b", [0, 0, 0])
		var wa := xf * Vector3(float(a_arr[0]), float(a_arr[1]), float(a_arr[2]))
		var wb := xf * Vector3(float(b_arr[0]), float(b_arr[1]), float(b_arr[2]))
		var sid := base_id if count == 0 else "%s_lip%d" % [base_id, i]
		_register(sid, label, district, prefer_kind if prefer_kind != "" else "ledge", wa, wb, false)
		count += 1
	return count

func _build_skatepark_exit_arch() -> void:
	var g := Node3D.new()
	g.name = "SkateparkExitArch"
	add_child(g)
	# Straddles the Harbor End Skatepark exit door (x=40, z=-3.4).
	# Clear opening is 4.4 m (x=37.8..42.2) x 3.3 m tall; +Z lanterns face Front St.
	# Sits at z=-2.65 so z=-1.5 sidewalk ride line & exit spawn (40, -2.3) are 100% clear.
	var h := _place_glb(g, "skatepark_exit_arch_sign", "skatepark_exit_arch_sign.glb", "ArchMesh", Vector3(40.0, 0.0, -2.65), 0.0)
	# 3-box portal collider from rail_ledge_specs.json (leaving 4.4 m x 3.3 m opening clear)
	_collider_aabb(h, Vector3(-2.575, 0.0, -0.225), Vector3(-2.125, 3.7, 0.225), "wood")
	_collider_aabb(h, Vector3(2.125, 0.0, -0.225), Vector3(2.575, 3.7, 0.225), "wood")
	_collider_aabb(h, Vector3(-2.71, 3.3, -0.225), Vector3(2.71, 4.162, 0.225), "wood")
	# Warm 2650K lantern sconces at local (+/-2.35, 2.55, 0.30)
	for lx in [-2.35, 2.35]:
		var light := OmniLight3D.new()
		light.name = "ArchLantern_%s" % ("L" if lx < 0.0 else "R")
		light.position = Vector3(lx, 2.55, 0.30)
		light.light_color = Color(1.0, 0.78, 0.48) # ~2650K warm coastal lantern
		light.light_energy = 1.6
		light.omni_range = 7.5
		light.omni_attenuation = 1.4
		light.shadow_enabled = false
		h.add_child(light)
		arch_lanterns.append(light)

func _build_wayfinding_signposts() -> void:
	var g := Node3D.new()
	g.name = "HarborWayfindingSignposts"
	add_child(g)
	# Back edge of north sidewalk (z=-2.85, 0.28 m footprint -> leaves >2.4 m sidewalk clear).
	# Front +Z plaques face Front St / approach.
	var placements := [
		{"name": "SignpostParkGate", "pos": Vector3(35.8, 0.0, -2.85), "rot_y": 0.0},
		{"name": "SignpostCafeRow", "pos": Vector3(19.2, 0.0, -2.85), "rot_y": 0.0},
	]
	for p in placements:
		var h := _place_glb(g, "harbor_wayfinding_signpost", "harbor_wayfinding_signpost.glb", str(p["name"]), p["pos"], float(p["rot_y"]))
		_collider_aabb(h, Vector3(-0.14, 0.0, -0.14), Vector3(0.14, 2.65, 0.14), "wood")

func _build_park_curb_apron() -> void:
	var g := Node3D.new()
	g.name = "ParkCurbApron"
	add_child(g)
	# 4.0 x 0.18 x 0.30 m waxed curb along north kerb line (z=0.0, eats 0.30 m into sidewalk).
	# +Z local faces the road (z=0.0..9.0).
	var h := _place_glb(g, "cafe_row_curb_straight", "cafe_row_curb_straight.glb", "CurbParkGate", Vector3(36.75, 0.0, -0.15), 0.0)
	_collider_aabb(h, Vector3(-2.0, 0.0, -0.15), Vector3(2.0, 0.181, 0.15), "paved")
	if _register_spec_splines(h, "cafe_row_curb_straight", "park_curb_apron", "Skatepark Curb Drop", "Front St", "ledge") == 0:
		_register("park_curb_apron", "Skatepark Curb Drop", "Front St", "ledge",
			Vector3(34.75, 0.18, -0.032), Vector3(38.75, 0.18, -0.032), false)

func _build_front_st_ledge() -> void:
	var g := Node3D.new()
	g.name = "FrontStPlanterLedge"
	add_child(g)
	# 3.6 x 0.48 x 0.855 m mossy stacked-stone waxed planter ledge against facade (z=-2.55 -> z=-2.98..-2.12).
	# Leaves >= 1.85 m of north sidewalk (including the z=-1.5 walk/skate line) wide open!
	var h := _place_glb(g, "cafe_row_waxed_ledge", "cafe_row_waxed_ledge.glb", "WaxedLedgeCafeRow", Vector3(23.5, 0.0, -2.55), 0.0)
	_collider_aabb(h, Vector3(-1.8, 0.0, -0.427), Vector3(1.8, 0.48, 0.427), "paved")
	if _register_spec_splines(h, "cafe_row_waxed_ledge", "front_st_ledge", "Front St Waxed Planter Ledge", "Cafe Row", "ledge") == 0:
		_register("front_st_ledge", "Front St Waxed Planter Ledge", "Cafe Row", "ledge",
			Vector3(21.7, 0.48, -2.125), Vector3(25.3, 0.48, -2.125), false)

func _build_cafe_row_bench() -> void:
	var g := Node3D.new()
	g.name = "CafeRowSkateBench"
	add_child(g)
	var cedar := _mat(Color(0.54, 0.35, 0.20), 0.76)
	var iron := _mat(Color(0.18, 0.20, 0.23), 0.42, 0.75)
	_solid_box(g, Vector3(11.25, 0.42, -0.42), Vector3(3.5, 0.08, 0.44), cedar, "wood")
	for lx in [9.85, 11.25, 12.65]:
		_solid_box(g, Vector3(lx, 0.20, -0.42), Vector3(0.10, 0.40, 0.38), iron, "paved")
	_register("cafe_row_bench", "Cafe Row Cedar Bench", "Cafe Row", "ledge",
		Vector3(9.5, 0.46, -0.22), Vector3(13.0, 0.46, -0.22), false)

func _build_cafe_south_stairs() -> void:
	var g := Node3D.new()
	g.name = "CafeSouthStairSet"
	add_child(g)
	# 5-step coastal concrete stair set + centre galvanized handrail on south plaza edge.
	# Rotated 180 deg Y at z=13.5 -> bottom of stairs opens at z=11.87 (1.37 m clear of z=10.5 ped line),
	# ascending south into plaza to z=14.80.
	var h := _place_glb(g, "cafe_row_stair_rail_set", "cafe_row_stair_rail_set.glb", "StairRailSet", Vector3(3.2, 0.0, 13.5), PI)
	# Cheek walls + top landing + invisible ramp proxy collider along nosing line from rail_ledge_specs.json
	_collider_aabb(h, Vector3(-1.54, 0.0, -1.3), Vector3(-1.2, 1.15, 1.3), "paved")
	_collider_aabb(h, Vector3(1.2, 0.0, -1.3), Vector3(1.54, 1.15, 1.3), "paved")
	_collider_aabb(h, Vector3(-1.2, 0.0, -1.3), Vector3(1.2, 0.85, -0.45), "paved")
	var ramp_len := Vector2(1.75, 0.85).length()
	var ramp_pitch := rad_to_deg(atan2(0.85, 1.75))
	_solid_box(h, Vector3(0.0, 0.38, 0.425), Vector3(2.4, 0.14, ramp_len), null, "paved", Vector3(ramp_pitch, 0.0, 0.0), false)
	if _register_spec_splines(h, "cafe_row_stair_rail_set", "cafe_south_stairs", "Cafe Row 5-Stair Handrail", "Cafe Row", "rail") == 0:
		_register("cafe_south_stairs", "Cafe Row 5-Stair Handrail", "Cafe Row", "rail",
			Vector3(3.2, 1.03, 12.2), Vector3(3.2, 1.71, 13.6), false)

func _build_south_corner_curb() -> void:
	var g := Node3D.new()
	g.name = "SouthCornerCurb"
	add_child(g)
	# 90-degree corner curb tucked on the south kerb edge (z=9.0..10.2, clear of road z=0..9 and ped line z=10.5).
	var h := _place_glb(g, "cafe_row_curb_corner", "cafe_row_curb_corner.glb", "CurbCornerSouth", Vector3(14.0, 0.0, 9.6), PI)
	_collider_aabb(h, Vector3(-0.6, 0.0, -0.6), Vector3(0.6, 0.181, 0.6), "paved")
	_register_spec_splines(h, "cafe_row_curb_corner", "south_corner_curb", "Cafe Row Corner Curb", "Cafe Row", "ledge")

func _build_arcade_flatbar() -> void:
	var g := Node3D.new()
	g.name = "ArcadeFlatbarRail"
	add_child(g)
	var steel := _mat(Color(0.22, 0.68, 0.72), 0.28, 0.78)
	var foot := _mat(Color(0.20, 0.22, 0.25), 0.50, 0.70)
	_solid_box(g, Vector3(-11.0, 0.38, 9.45), Vector3(5.0, 0.06, 0.06), steel, "paved")
	for lx in [-13.2, -11.0, -8.8]:
		_solid_box(g, Vector3(lx, 0.19, 9.45), Vector3(0.05, 0.38, 0.05), foot, "paved")
	_register("arcade_flatbar", "Pixel Arcade Flatbar", "Cafe Row", "rail",
		Vector3(-13.5, 0.41, 9.45), Vector3(-8.5, 0.41, 9.45), false)

func _build_west_curb_drop() -> void:
	var g := Node3D.new()
	g.name = "WestCurbDrop"
	add_child(g)
	# Two tiled 4.0 m waxed straight curbs along north kerb (x=-26..-18, z=-0.15).
	for idx in 2:
		var cx := -24.0 + float(idx) * 4.0
		var h := _place_glb(g, "cafe_row_curb_straight", "cafe_row_curb_straight.glb", "CurbWest_%d" % idx, Vector3(cx, 0.0, -0.15), 0.0)
		_collider_aabb(h, Vector3(-2.0, 0.0, -0.15), Vector3(2.0, 0.181, 0.15), "paved")
		var sid := "west_curb_drop" if idx == 0 else "west_curb_drop_e"
		_register_spec_splines(h, "cafe_row_curb_straight", sid, "Front St West Slappy Curb", "Cafe Row", "ledge")

func set_dusk_lanterns(enabled: bool) -> void:
	for l in arch_lanterns:
		if is_instance_valid(l):
			l.light_energy = 2.6 if enabled else 1.2

func nearest_spot(pos: Vector3, max_dist := 3.8) -> Dictionary:
	var best: Dictionary = {}
	var best_d := max_dist
	for s in spots:
		var a: Vector3 = s["a"]
		var b: Vector3 = s["b"]
		var ab := b - a
		var ab_len2 := ab.length_squared()
		var t := clampf((pos - a).dot(ab) / maxf(ab_len2, 0.001), 0.0, 1.0)
		var closest := a + ab * t
		var d := Vector2(pos.x - closest.x, pos.z - closest.z).length()
		if d < best_d:
			best_d = d
			best = s
	return best

func spot_by_id(id: String) -> Dictionary:
	for s in spots:
		if str(s.get("id", "")) == id:
			return s
	return {}
