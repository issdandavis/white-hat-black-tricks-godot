class_name StreetSkateSpots
extends Node3D
## Milestone 1: Park-to-Cafe-Row street skate spots along Harbor End Skatepark <-> Front St <-> Cafe Row.
## Placed cleanly on north/south curb aprons and the south plaza edge so they NEVER obstruct:
##   - doors (z = -3.4..-4.0: Cafe Row Coffee x=15, Harbor Pawn x=30, Skatepark x=40)
##   - PedNet sidewalk lanes (north z = -1.5, south z = 10.5)
##   - Front St traffic lanes (z = 0.0..9.0)
##   - FreeLoop / loop_check walk routes

var spots: Array[Dictionary] = []
var _route: RouteNet

func setup(route_net: RouteNet) -> StreetSkateSpots:
	name = "StreetSkateSpots"
	_route = route_net
	spots.clear()
	_build_park_curb_apron()
	_build_front_st_ledge()
	_build_cafe_row_bench()
	_build_cafe_south_stairs()
	_build_arcade_flatbar()
	_build_west_curb_drop()
	return self

func _mat(col: Color, rough := 0.82, metal := 0.05) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = rough
	m.metallic = metal
	return m

func _solid_box(parent: Node3D, pos: Vector3, sz: Vector3, mat: Material, surf := "paved", rot_deg := Vector3.ZERO) -> StaticBody3D:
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
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = sz
	mi.mesh = bm
	mi.material_override = mat
	sb.add_child(mi)
	parent.add_child(sb)
	return sb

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

func _build_park_curb_apron() -> void:
	var g := Node3D.new()
	g.name = "ParkCurbApron"
	add_child(g)
	var conc := _mat(Color(0.68, 0.67, 0.64), 0.86)
	var paint := _mat(Color(0.86, 0.64, 0.18), 0.58) # waxed yellow curb lip
	_solid_box(g, Vector3(36.75, 0.09, -0.38), Vector3(4.5, 0.18, 0.42), conc, "paved")
	_solid_box(g, Vector3(36.75, 0.185, -0.18), Vector3(4.5, 0.03, 0.06), paint, "paved")
	_register("park_curb_apron", "Skatepark Curb Drop", "Front St", "ledge",
		Vector3(34.5, 0.19, -0.19), Vector3(39.0, 0.19, -0.19), false)

func _build_front_st_ledge() -> void:
	var g := Node3D.new()
	g.name = "FrontStPlanterLedge"
	add_child(g)
	var conc := _mat(Color(0.62, 0.61, 0.59), 0.84)
	var steel := _mat(Color(0.74, 0.77, 0.80), 0.30, 0.82)
	var soil := _mat(Color(0.26, 0.21, 0.16), 0.96)
	var shrub := _mat(Color(0.24, 0.44, 0.25), 0.88)
	_solid_box(g, Vector3(23.5, 0.21, -0.45), Vector3(6.0, 0.42, 0.50), conc, "paved")
	# steel angle coping on the street-facing edge
	_solid_box(g, Vector3(23.5, 0.425, -0.21), Vector3(6.02, 0.04, 0.05), steel, "paved")
	# decorative cedar-box planter center (visual only)
	var mi_soil := MeshInstance3D.new()
	var bm_soil := BoxMesh.new()
	bm_soil.size = Vector3(2.2, 0.06, 0.26)
	mi_soil.mesh = bm_soil
	mi_soil.material_override = soil
	mi_soil.position = Vector3(23.5, 0.44, -0.52)
	g.add_child(mi_soil)
	for dx in [-0.7, 0.0, 0.7]:
		var bush := MeshInstance3D.new()
		var sp := SphereMesh.new()
		sp.radius = 0.22
		sp.height = 0.34
		bush.mesh = sp
		bush.material_override = shrub
		bush.position = Vector3(23.5 + dx, 0.56, -0.52)
		g.add_child(bush)
	_register("front_st_ledge", "Front St Planter Ledge", "Cafe Row", "ledge",
		Vector3(20.5, 0.44, -0.21), Vector3(26.5, 0.44, -0.21), false)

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
	var conc := _mat(Color(0.66, 0.65, 0.63), 0.85)
	var steel := _mat(Color(0.78, 0.80, 0.83), 0.26, 0.85)
	# 4-step concrete stair set descending east-to-west on the south plaza edge (z = 12.1..13.5, clear of z=10.5 ped line)
	# Upper landing at x = 3.2..6.5 (height 0.72 m), steps from x = 3.2 down to x = 1.6
	_solid_box(g, Vector3(4.85, 0.36, 12.8), Vector3(3.3, 0.72, 1.4), conc, "paved")
	for i in 4:
		var h: float = 0.72 - float(i + 1) * 0.16
		var x_c: float = 3.0 - float(i) * 0.42
		_solid_box(g, Vector3(x_c, h * 0.5, 12.8), Vector3(0.42, h, 1.4), conc, "paved")
	# Gentle approach roll-up ramp on the east side (x = 6.5..8.5)
	var ramp_ang := rad_to_deg(atan2(0.72, 2.2))
	var ramp_len := sqrt(0.72 * 0.72 + 2.2 * 2.2)
	_solid_box(g, Vector3(7.55, 0.34, 12.8), Vector3(ramp_len, 0.14, 1.4), conc, "paved", Vector3(0.0, 0.0, ramp_ang))
	# Sloped grindable street handrail along the north edge of the stairs (z = 12.18)
	var ra := Vector3(3.25, 1.18, 12.18)
	var rb := Vector3(1.15, 0.48, 12.18)
	var rdir := rb - ra
	var rlen := rdir.length()
	var rpitch := rad_to_deg(atan2(ra.y - rb.y, ra.x - rb.x))
	_solid_box(g, (ra + rb) * 0.5, Vector3(rlen, 0.06, 0.06), steel, "paved", Vector3(0.0, 0.0, rpitch))
	_solid_box(g, Vector3(3.25, 0.95, 12.18), Vector3(0.05, 0.46, 0.05), steel, "paved")
	_solid_box(g, Vector3(1.15, 0.24, 12.18), Vector3(0.05, 0.48, 0.05), steel, "paved")
	_register("cafe_south_stairs", "Cafe Row 4-Stair Handrail", "Cafe Row", "rail", ra, rb, false)
	# Hubba concrete ledge on the south edge (z = 13.42)
	_register("cafe_south_hubba", "Cafe Row South Hubba", "Cafe Row", "ledge",
		Vector3(3.25, 0.82, 13.42), Vector3(1.30, 0.30, 13.42), false)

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
	var conc := _mat(Color(0.64, 0.63, 0.61), 0.85)
	var wax := _mat(Color(0.82, 0.34, 0.28), 0.50)
	_solid_box(g, Vector3(-23.0, 0.11, -0.38), Vector3(6.0, 0.22, 0.44), conc, "paved")
	_solid_box(g, Vector3(-23.0, 0.225, -0.18), Vector3(6.0, 0.03, 0.06), wax, "paved")
	_register("west_curb_drop", "Front St West Slappy Curb", "Cafe Row", "ledge",
		Vector3(-26.0, 0.23, -0.19), Vector3(-20.0, 0.23, -0.19), false)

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
