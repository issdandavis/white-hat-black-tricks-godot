class_name SmartProps
extends RefCounted
## Dec 9 characters brief: real smart objects on College Hill for NPC use (smart_objects.gd offers).
##   campus_vending : a snack machine on the Learning Commons south wall  -> SmartObjects "vending"
##   rec_lockers    : a locker bank on the Rec Center east wall           -> SmartObjects "locker"
## Each is a town spot ({pos, use: {face, act}}) so TownNPC._use_object() faces it and gestures,
## plus a collider so Jules can't walk through it. Original geometry (ArtKit boxes), no imports.
## SPOT_OBJECT maps spot name -> SmartObjects kind; TownNPC logs a smart use when it arrives.

## spot: [x, z, hidden, [face_x, face_z, act]]   (same shape as TownData.SPOTS)
const SPOTS := {
	"campus_vending": [52.0, -186.4, false, [52.0, -188.0, "gesture"]],
	"rec_lockers": [2.7, -180.0, false, [1.0, -180.0, "gesture"]],
}
const SPOT_OBJECT := {
	"campus_vending": "vending", "rec_lockers": "locker",
	"bench": "bench", "quad_bench": "bench", "plaza_bench": "bench", "boardwalk_bench": "bench",
}

static var _world_objs := {}
static var _world_loaded := false

## Smart-object kind at an engine spot: our own props/benches first, then the agentic world JSON's
## "objects" (engine_object or place -> kind) when that kind has offers in smart_objects.gd.
static func object_at(spot: String) -> String:
	if SPOT_OBJECT.has(spot):
		return str(SPOT_OBJECT[spot])
	if not _world_loaded:
		_world_loaded = true
		var f := FileAccess.open("res://data/npc_worlds/harbor_end_slice.json", FileAccess.READ)
		if f != null:
			var d = JSON.parse_string(f.get_as_text())
			if typeof(d) == TYPE_DICTIONARY:
				for o in d.get("objects", []):
					var kind := str(o.get("kind", ""))
					if SmartObjects.OFFERS.has(kind):
						for key in [str(o.get("engine_object", "")), str(o.get("place", ""))]:
							if key != "" and not _world_objs.has(key):
								_world_objs[key] = kind
	return str(_world_objs.get(spot, ""))

static func _flat(col: Color, rough := 0.55, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.albedo_color = col
	m.roughness = rough
	m.metallic = metal
	return m

static func _collider(parent: Node3D, center: Vector3, size: Vector3) -> void:
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.position = center
	sb.add_child(cs)
	parent.add_child(sb)

## Adds the two props and their spots to town.spots (call after town.build()).
static func build(main: Node) -> void:
	var root := Node3D.new()
	root.name = "SmartProps"
	main.add_child(root)
	var town = main.town
	for k in SPOTS:
		var s: Array = SPOTS[k]
		var pos := Vector3(s[0], TownData.ground_y(s[0], s[1]) + 0.02, s[1])
		var d := {"pos": pos, "exits": [], "hidden": s[2]}
		var u: Array = s[3]
		d["use"] = {"face": Vector3(u[0], pos.y, u[1]), "act": u[2]}
		town.spots[k] = d
	# --- vending machine: 1.0 w x 1.9 h x 0.85 d, back on the Commons wall (z = -188)
	var vx := 52.0
	var vz := -187.55
	var vy := TownData.ground_y(vx, vz)
	var k := ArtKit.new()
	k.box(Vector3(vx, vy + 0.95, vz), Vector3(1.0, 1.9, 0.85), Color("#B3261E"))        # red body
	k.box(Vector3(vx + 0.36, vy + 1.15, vz + 0.43), Vector3(0.22, 0.5, 0.02), Color("#2A2D31"))   # keypad
	k.box(Vector3(vx - 0.1, vy + 0.25, vz + 0.43), Vector3(0.7, 0.18, 0.03), Color("#1B1D20"))    # tray flap
	k.box(Vector3(vx, vy + 1.86, vz + 0.43), Vector3(1.0, 0.1, 0.02), Color("#F2EBDD"))           # top band
	k.commit(root, _flat(Color.WHITE, 0.45, 0.15))
	var glass := MeshInstance3D.new()
	var gm := BoxMesh.new()
	gm.size = Vector3(0.62, 1.15, 0.02)
	glass.mesh = gm
	var gmat := StandardMaterial3D.new()
	gmat.albedo_color = Color("#CFE6F2")
	gmat.emission_enabled = true
	gmat.emission = Color("#BFE3FF")
	gmat.emission_energy_multiplier = 0.9
	gmat.roughness = 0.1
	glass.material_override = gmat
	glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	glass.position = Vector3(vx - 0.12, vy + 1.12, vz + 0.44)
	root.add_child(glass)
	# snack rows behind the glass
	var sk := ArtKit.new()
	var snack := [Color("#F2C14E"), Color("#3E8EDE"), Color("#E86A33"), Color("#7BC67B")]
	for row in 4:
		for col in 4:
			sk.box(Vector3(vx - 0.36 + col * 0.16, vy + 0.68 + row * 0.27, vz + 0.4), Vector3(0.11, 0.14, 0.03), snack[(row + col) % 4])
	sk.commit(root, _flat(Color.WHITE, 0.6), false)
	var sign := Label3D.new()
	sign.text = "SNACKS"
	sign.font_size = 40
	sign.pixel_size = 0.004
	sign.modulate = Color("#B3261E")
	sign.outline_size = 0
	sign.position = Vector3(vx, vy + 1.86, vz + 0.445)
	root.add_child(sign)
	_collider(root, Vector3(vx, vy + 0.95, vz), Vector3(1.0, 1.9, 0.85))
	# --- locker bank: 6 lockers, 2.4 w x 1.85 h x 0.5 d, back on the Rec Center east wall (x = 1)
	var lx := 1.27
	var lz := -180.0
	var ly := TownData.ground_y(lx, lz)
	var lk := ArtKit.new()
	lk.box(Vector3(lx, ly + 0.925, lz), Vector3(0.5, 1.85, 2.4), Color("#5E7A8C"))    # steel blue
	for i in 6:
		var z := lz - 1.0 + i * 0.4
		lk.box(Vector3(lx + 0.255, ly + 0.95, z), Vector3(0.015, 1.7, 0.36), Color("#6F8DA1"))     # door
		lk.box(Vector3(lx + 0.265, ly + 1.0, z + 0.12), Vector3(0.02, 0.12, 0.03), Color("#C9D3D6"))   # handle
		for v in 3:
			lk.box(Vector3(lx + 0.265, ly + 1.62 + v * 0.05, z), Vector3(0.01, 0.015, 0.22), Color("#3B4A55"))   # vents
	lk.box(Vector3(lx + 0.12, ly + 0.08, lz), Vector3(0.26, 0.16, 2.4), Color("#2A2D31"))   # kick plate
	lk.commit(root, _flat(Color.WHITE, 0.4, 0.35))
	_collider(root, Vector3(lx, ly + 0.925, lz), Vector3(0.5, 1.85, 2.4))
