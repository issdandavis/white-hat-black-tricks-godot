extends Node3D
## Builds a region-sim region in Godot: terrain mesh from region.r16 (+ heightmap_meta.json) with zone / forest /
## height vertex colours, a sea plane, lake planes, river and road ribbons, and a label per settlement.
## Data: res://data/region.json, res://data/region.r16, res://data/heightmap_meta.json
## (copy them from any `region-sim run --out DIR`: DIR/region.json, DIR/heightmap/*).
## Axes match region_sim / world_build: metres, +x east, +z south, +y up.

@export var data_dir := "res://data"
@export var vertical_scale := 1.0
@export var show_labels := true

const ZONE_COLORS := {
	"residential": Color("#c9b6ff"), "commercial": Color("#f6a37a"), "downtown": Color("#ffd36b"),
	"industrial": Color("#a39b8f"), "harbor": Color("#7fe7e0"), "campus": Color("#8fd3ff"),
	"park": Color("#5fa84a"), "farm": Color("#d9d27a"), "logging": Color("#8a6a3c"),
	"roadside": Color("#ff7a59"), "rodeo": Color("#e0a060"), "civic": Color("#ff9ecb"),
}
const ROAD_COLORS := {"highway": Color("#e8553a"), "arterial": Color("#f2c94c"), "street": Color("#e6e6e6")}
const RIVER_COLOR := Color("#3f7fd0")

var meta: Dictionary = {}
var region: Dictionary = {}
var heights := PackedFloat32Array()
var W := 0
var H := 0


func _ready() -> void:
	if not _load():
		return
	_build_terrain()
	_build_water()
	_build_ribbons()
	if show_labels:
		_build_labels()
	_maybe_shoot()
	print("region_sim demo: seed %s, %dx%d cells, %d settlements, %d roads, %d rivers" % [
		str(region.get("seed", "?")), W, H, region.get("settlements", []).size(),
		region.get("roads", []).size(), region.get("rivers", []).size()])


func _load() -> bool:
	var mtxt := FileAccess.get_file_as_string(data_dir + "/heightmap_meta.json")
	var rtxt := FileAccess.get_file_as_string(data_dir + "/region.json")
	if mtxt == "" or rtxt == "":
		push_error("region_sim demo: missing data in %s (see README)" % data_dir)
		return false
	meta = JSON.parse_string(mtxt)
	region = JSON.parse_string(rtxt)
	W = int(meta["width"])
	H = int(meta["height"])
	var f := FileAccess.open(data_dir + "/region.r16", FileAccess.READ)
	if f == null:
		push_error("region_sim demo: cannot open region.r16")
		return false
	f.big_endian = false
	var lo := float(meta["min_elevation_m"])
	var span := float(meta["max_elevation_m"]) - lo
	heights.resize(W * H)
	for i in W * H:
		heights[i] = (lo + f.get_16() / 65535.0 * span) * vertical_scale
	return true


func cell_xz(c: int, r: int) -> Vector2:
	return Vector2(float(meta["min_x"]) + c * float(meta["spacing_m"]), float(meta["min_z"]) + r * float(meta["spacing_m"]))


func height_at(x: float, z: float) -> float:
	var s := float(meta["spacing_m"])
	var fc := clampf((x - float(meta["min_x"])) / s, 0.0, W - 1.001)
	var fr := clampf((z - float(meta["min_z"])) / s, 0.0, H - 1.001)
	var c := int(fc)
	var r := int(fr)
	var tx := fc - c
	var tz := fr - r
	var a := lerpf(heights[r * W + c], heights[r * W + c + 1], tx)
	var b := lerpf(heights[(r + 1) * W + c], heights[(r + 1) * W + c + 1], tx)
	return lerpf(a, b, tz)


func _ground_color(h: float) -> Color:
	if h < 0.0:
		return Color("#c9b98a")
	if h < 4.0:
		return Color("#d8c99a")
	if h < 250.0:
		return Color("#5e8f45").lerp(Color("#3f6e35"), h / 250.0)
	if h < 600.0:
		return Color("#3f6e35").lerp(Color("#8a8373"), (h - 250.0) / 350.0)
	return Color("#8a8373").lerp(Color("#f2f2f2"), clampf((h - 600.0) / 200.0, 0.0, 1.0))


func _build_terrain() -> void:
	var cols := PackedColorArray()
	cols.resize(W * H)
	for i in W * H:
		cols[i] = _ground_color(heights[i])
	var s := float(meta["spacing_m"])
	var zones: Dictionary = region.get("zones", {})
	var ci: Array = zones.get("columns", [])
	var ix := ci.find("x")
	var iz := ci.find("z")
	var ik := ci.find("kind")
	for row in zones.get("rows", []):
		var c := int(round((float(row[ix]) - float(meta["min_x"])) / s))
		var r := int(round((float(row[iz]) - float(meta["min_z"])) / s))
		if c >= 0 and c < W and r >= 0 and r < H:
			cols[r * W + c] = ZONE_COLORS.get(row[ik], Color.MAGENTA)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for r in H:
		for c in W:
			var p := cell_xz(c, r)
			st.set_color(cols[r * W + c])
			st.set_uv(Vector2(float(c) / (W - 1), float(r) / (H - 1)))
			st.add_vertex(Vector3(p.x, heights[r * W + c], p.y))
	for r in H - 1:
		for c in W - 1:
			var i := r * W + c
			st.add_index(i)
			st.add_index(i + 1)
			st.add_index(i + W)
			st.add_index(i + 1)
			st.add_index(i + W + 1)
			st.add_index(i + W)
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.name = "Terrain"
	mi.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 0.95
	mi.material_override = mat
	add_child(mi)


func _plane(name_: String, size: Vector2, centre: Vector3, color: Color) -> void:
	var pm := PlaneMesh.new()
	pm.size = size
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.mesh = pm
	mi.position = centre
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.roughness = 0.15
	mi.material_override = mat
	add_child(mi)


func _build_water() -> void:
	var sea := float(meta.get("sea_level_m", 0.0)) * vertical_scale
	var ext := Vector2(float(meta["max_x"]) - float(meta["min_x"]), float(meta["max_z"]) - float(meta["min_z"]))
	var mid := Vector3((float(meta["max_x"]) + float(meta["min_x"])) / 2.0, sea, (float(meta["max_z"]) + float(meta["min_z"])) / 2.0)
	_plane("Sea", ext * 1.4, mid, Color(0.16, 0.38, 0.62, 0.85))
	for lake in region.get("lakes", []):
		var bb: Array = lake["bbox"]
		var sz := Vector2(float(bb[2]) - float(bb[0]) + 32.0, float(bb[3]) - float(bb[1]) + 32.0)
		var y := float(lake["level_m"]) * vertical_scale + 0.3
		_plane("Lake", sz, Vector3((float(bb[0]) + float(bb[2])) / 2.0, y, (float(bb[1]) + float(bb[3])) / 2.0), Color(0.2, 0.45, 0.75, 0.85))


func _ribbon(points: Array, widths, color: Color, lift: float, name_: String) -> void:
	if points.size() < 2:
		return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for k in points.size():
		var p := Vector2(float(points[k][0]), float(points[k][1]))
		var q: Vector2 = Vector2(float(points[min(k + 1, points.size() - 1)][0]), float(points[min(k + 1, points.size() - 1)][1]))
		var o: Vector2 = Vector2(float(points[max(k - 1, 0)][0]), float(points[max(k - 1, 0)][1]))
		var dir := (q - o).normalized()
		var side := Vector2(-dir.y, dir.x)
		var w: float = float(widths[k]) if widths is Array else float(widths)
		var a := p + side * w * 0.5
		var b := p - side * w * 0.5
		st.set_color(color)
		st.add_vertex(Vector3(a.x, height_at(a.x, a.y) + lift, a.y))
		st.set_color(color)
		st.add_vertex(Vector3(b.x, height_at(b.x, b.y) + lift, b.y))
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mat
	add_child(mi)


func _build_ribbons() -> void:
	for rv in region.get("rivers", []):
		var ws: Array = []
		for w in rv.get("widths", []):
			ws.append(maxf(6.0, float(w) * 3.0))   # exaggerate so streams read from the air
		_ribbon(rv["points"], ws if ws.size() == rv["points"].size() else 8.0, RIVER_COLOR, 0.6, "River")
	for rd in region.get("roads", []):
		var kind: String = rd.get("kind", "street")
		_ribbon(rd["points"], float(rd.get("width_m", 7.0)) * 2.0, ROAD_COLORS.get(kind, Color.WHITE), 1.2, "Road_" + kind)


func _build_labels() -> void:
	for s in region.get("settlements", []):
		var c: Array = s["centre"]
		var l := Label3D.new()
		l.name = "Label_" + str(s["id"])
		l.text = "%s\n%s · %d people" % [s["name"], str(s["kind"]).replace("_", " "), int(s.get("population", 0))]
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.no_depth_test = true
		l.font_size = 160
		l.pixel_size = 0.6
		l.outline_size = 24
		l.position = Vector3(float(c[0]), height_at(float(c[0]), float(c[1])) + 120.0, float(c[1]))
		add_child(l)


## `-- --shot=/abs/path.png` saves one frame after the scene settles, then quits (used by render_preview.sh).
func _maybe_shoot() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			var path := a.substr(7)
			for i in 30:
				await get_tree().process_frame
			var img := get_viewport().get_texture().get_image()
			var err := img.save_png(path)
			print("region_sim demo: shot ", path, " err=", err)
			get_tree().quit(0 if err == OK else 1)
