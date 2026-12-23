class_name PropKit
extends RefCounted
## v7: loads Graphy 2's small props (assets/props/*.glb, art-work/props/README.md).
## Real size in metres, origin = bottom centre, front = +Z. When the models are not
## allowed (web build, --quality=low, --no-props) or a file is missing, make()
## returns a plain box of the real size instead, so gameplay never depends on a glb.

static var _cache := {}

static func allowed() -> bool:
	if OS.has_feature("web"):
		return false
	var args := OS.get_cmdline_user_args()
	if "--no-props" in args or "--quality=low" in args:
		return false
	for a in args:
		if a.begins_with("--quality="):
			return true
	var cf := ConfigFile.new()
	if cf.load("user://settings.cfg") == OK and cf.get_value("graphics", "quality", "high") == "low":
		return false
	return true

static func path_for(id: String) -> String:
	for dir in ["cafe", "dorm", "hobby", "quiet"]:
		var p := "res://assets/props/%s/%s.glb" % [dir, id]
		if ResourceLoader.exists(p):
			return p
	return ""

## id: file stem (e.g. "cafe_tip_jar"). size: real size in metres (x, y, z) for the fallback box.
static func make(id: String, size := Vector3(0.1, 0.1, 0.1), color := Color(0.8, 0.8, 0.85), view_range := 0.0) -> Node3D:
	var root := Node3D.new()
	root.name = id
	var p := path_for(id) if allowed() else ""
	if p != "":
		var ps := load(p) as PackedScene
		if ps:
			var inst := ps.instantiate() as Node3D
			root.add_child(inst)
			if view_range > 0.0:
				for mi in inst.find_children("*", "MeshInstance3D", true, false):
					(mi as MeshInstance3D).visibility_range_end = view_range
					(mi as MeshInstance3D).visibility_range_end_margin = 2.0
					(mi as MeshInstance3D).visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			root.set_meta("real", true)
			return root
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = Vector3(0, size.y * 0.5, 0)
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.8
	mi.material_override = m
	if view_range > 0.0:
		mi.visibility_range_end = view_range
	root.add_child(mi)
	root.set_meta("real", false)
	return root

## Gold "planned" outline look on every surface of a prop (art-work/props/ghost_outline.gdshader).
static func ghostify(n: Node) -> void:
	var sh := load("res://shaders/ghost_outline.gdshader") as Shader
	var gm := ShaderMaterial.new()
	gm.shader = sh
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		m.material_override = gm
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
