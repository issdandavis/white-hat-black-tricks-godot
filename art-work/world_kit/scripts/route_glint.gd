## RouteGlint: one MultiMeshInstance3D of small spinning gem glints (Graphy 2 World Graphics Kit, ours).
## Gold #FFCC40 = "this is the route" (trail every `spacing_m`), coral #FF3D6B = "you can climb/ride this"
## (climbables from districts/district_map.json: cairn top, water-tower ladder, heron-blind ladder, ...).
## Sly-style readable affordance: same colour language in every district. One draw call; ~1 KB of instance data.
## Codet: add_glint(pos, true) for new climbables at runtime; clear() to rebuild.
extends MultiMeshInstance3D

const KIT := "res://world_kit"
const GOLD := Color("#FFCC40")
const CORAL := Color("#FF3D6B")
@export var spacing_m := 30.0
@export var height_m := 1.25
@export var size_m := 0.26
@export var side_offset_m := 1.4
@export var include_trail := true
@export var include_climbables := true

var _pts: Array = []   # [Vector3, bool climb]

func _ready() -> void:
	if get_parent() and get_parent().get("use_districts") == false:   # root opted out: behave like the pre-district kit
		queue_free(); return
	var root := get_parent()
	var hm: WKHeightmap = root.get("heightmap") if root and root.get("heightmap") else WKHeightmap.load_default()
	var feats: Dictionary = root.get("features") if root and root.get("features") else JSON.parse_string(FileAccess.get_file_as_string(KIT + "/data/features.json"))
	if include_trail:
		var pts: Array = feats.get("trail", {}).get("points_xyz", [])
		var acc := spacing_m * 0.5
		for i in range(1, pts.size()):
			var a := Vector3(pts[i - 1][0], 0, pts[i - 1][2]); var b := Vector3(pts[i][0], 0, pts[i][2])
			var seg := a.distance_to(b)
			acc += seg
			if acc >= spacing_m:
				acc = 0.0
				var dir := (b - a).normalized(); var side := Vector3(dir.z, 0, -dir.x) * side_offset_m
				var q := b + side
				_pts.append([Vector3(q.x, hm.height_at(q.x, q.z) + height_m, q.z), false])
	if include_climbables:
		var dm := WKDistrictMap.load_default()
		for d in dm.districts:
			for c in d.get("climbables", []):
				var x: float = c.xz[0]; var z: float = c.xz[1]
				for yo in c.get("y_offsets", [1.5]):
					_pts.append([Vector3(x, hm.height_at(x, z) + float(yo), z), true])
	rebuild()

func add_glint(pos: Vector3, climb := false) -> void:
	_pts.append([pos, climb]); rebuild()

func clear() -> void:
	_pts.clear(); rebuild()

func rebuild() -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true; mm.use_custom_data = true
	mm.mesh = _gem_mesh()
	mm.instance_count = _pts.size()
	for i in _pts.size():
		var p: Vector3 = _pts[i][0]; var climb: bool = _pts[i][1]
		var s := size_m * (1.25 if climb else 1.0)
		mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3(s, s * 1.5, s)), p))
		mm.set_instance_color(i, CORAL if climb else GOLD)
		mm.set_instance_custom_data(i, Color(fmod(i * 0.618, 1.0), 1.0 if climb else 0.0, 0, 0))
	multimesh = mm
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ShaderMaterial.new(); m.shader = load(KIT + "/shaders/glint.gdshader")
	material_override = m
	custom_aabb = AABB(Vector3(-4000, -500, -4000), Vector3(8000, 1500, 8000))   # spin/bob in the shader

func count() -> Dictionary:
	var g := 0; var c := 0
	for p in _pts:
		if p[1]: c += 1
		else: g += 1
	return {"gold_route": g, "coral_climb": c}

static func _gem_mesh() -> ArrayMesh:
	# octahedron, 8 tris, flat normals; unit half-size
	var v := [Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(-1, 0, 0), Vector3(0, 0, -1), Vector3(0, -1, 0)]
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 4:
		var a: Vector3 = v[1 + k]; var b: Vector3 = v[1 + (k + 1) % 4]
		for tri in [[v[0], b, a], [v[5], a, b]]:
			var n: Vector3 = (tri[1] - tri[0]).cross(tri[2] - tri[0]).normalized()
			for p in tri: st.set_normal(n); st.add_vertex(p)
	return st.commit()
