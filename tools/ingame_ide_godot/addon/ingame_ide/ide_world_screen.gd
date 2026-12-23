class_name IdeWorldScreen
extends Node3D
## A Control shown on a 3D surface (MIT, original): SubViewport -> flat or curved mesh. Rays (mouse or VR laser)
## are mapped analytically to SubViewport pixels and pushed in as mouse events, so clicks, drags, selection and
## wheel scrolling work on the in-world screen exactly like on a 2D one.

var size := Vector2(1.2, 0.675)      # metres
var radius := 0.0                     # 0 = flat; >0 = curved toward the viewer (arc length = size.x)
var px := Vector2i(1600, 900)
var holo := false
var grabbable := true
var min_scale := 0.5
var max_scale := 2.5
var viewport: SubViewport
var content: Control
var mesh_instance: MeshInstance3D
var _last := Vector2(-1, -1)
var _mask := 0


func setup(ui: Control, opts := {}) -> IdeWorldScreen:
	size = opts.get("size", size)
	radius = float(opts.get("radius", radius))
	px = opts.get("px", px)
	holo = bool(opts.get("holo", false))
	grabbable = bool(opts.get("grabbable", true))
	name = str(opts.get("name", "IdeScreen"))
	viewport = SubViewport.new()
	viewport.name = "Viewport"
	viewport.size = px
	viewport.transparent_bg = holo
	viewport.handle_input_locally = true
	viewport.gui_embed_subwindows = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(viewport)
	content = ui
	viewport.add_child(ui)
	mesh_instance = MeshInstance3D.new()
	mesh_instance.name = "Surface"
	if radius > 0.0:
		mesh_instance.mesh = IdeScreenMath.curved_mesh(size, radius)
	else:
		var q := QuadMesh.new()
		q.size = size
		mesh_instance.mesh = q
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = viewport.get_texture()
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if holo:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mesh_instance.material_override = m
	add_child(mesh_instance)
	_add_frame(opts.get("frame_color", IdeTheme.TEAL if holo else IdeTheme.GOLD))
	return self


func _add_frame(col: Color) -> void:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = col
	m.emission_enabled = true
	m.emission = col
	var t := 0.006
	# top + bottom edges follow the curve; side edges are straight bars
	for v in [0.0, 1.0]:
		var segs := 16 if radius > 0.0 else 1
		for i in segs:
			var a := uv_to_local(Vector2(float(i) / segs, v))
			var b := uv_to_local(Vector2(float(i + 1) / segs, v))
			_bar(a, b, t, m)
	for u in [0.0, 1.0]:
		_bar(uv_to_local(Vector2(u, 0)), uv_to_local(Vector2(u, 1)), t, m)


func _bar(a: Vector3, b: Vector3, t: float, m: Material) -> void:
	var bm := BoxMesh.new()
	bm.size = Vector3(t, t, a.distance_to(b) + t)
	var mi := MeshInstance3D.new()
	mi.mesh = bm
	mi.material_override = m
	add_child(mi)
	var mid := (a + b) * 0.5 + Vector3(0, 0, 0.002)
	mi.position = mid
	if a.distance_to(b) > 1e-5:
		mi.basis = Basis.looking_at((b - a).normalized(), Vector3.UP if absf((b - a).normalized().y) < 0.99 else Vector3.FORWARD)


func uv_to_local(uv: Vector2) -> Vector3:
	return IdeScreenMath.uv_to_curved_local(uv, size, radius) if radius > 0.0 else IdeScreenMath.uv_to_flat_local(uv, size)


func uv_to_global(uv: Vector2) -> Vector3:
	return global_transform * uv_to_local(uv)


func local_to_uv(p: Vector3) -> Vector2:
	return IdeScreenMath.curved_local_to_uv(p, size, radius) if radius > 0.0 else IdeScreenMath.flat_local_to_uv(p, size)


## A world-space ray against this screen: {"hit", "uv", "pixels", "distance", "screen"}.
func ray_hit(origin: Vector3, dir: Vector3) -> Dictionary:
	var inv := global_transform.affine_inverse()
	var lo := inv * origin
	var ld := inv.basis * dir
	var h := IdeScreenMath.ray_hit_local(lo, ld, size, radius)
	if not h.get("hit", false):
		return {"hit": false}
	var gp: Vector3 = global_transform * (h["point"] as Vector3)
	return {"hit": true, "uv": h["uv"], "pixels": IdeScreenMath.uv_to_pixels(h["uv"], px), "distance": origin.distance_to(gp),
		"point": gp, "screen": self}


## Feed a pointer event at uv. kind: "move" | "button" | "wheel".
func pointer_event(uv: Vector2, kind := "move", button := MOUSE_BUTTON_LEFT, pressed := false, factor := 1.0) -> void:
	var pos := IdeScreenMath.uv_to_pixels(uv, px)
	if kind == "move" or _last.x < 0 or pos.distance_to(_last) > 0.01:
		var mm := InputEventMouseMotion.new()
		mm.position = pos
		mm.global_position = pos
		mm.relative = Vector2.ZERO if _last.x < 0 else pos - _last
		mm.button_mask = _mask
		viewport.push_input(mm, true)
		_last = pos
	if kind == "button" or kind == "wheel":
		var mb := InputEventMouseButton.new()
		mb.position = pos
		mb.global_position = pos
		mb.button_index = button
		mb.factor = factor
		if kind == "wheel":
			mb.pressed = true
			viewport.push_input(mb, true)
			var up: InputEventMouseButton = mb.duplicate()
			up.pressed = false
			viewport.push_input(up, true)
		else:
			mb.pressed = pressed
			if pressed:
				_mask |= (1 << (button - 1))
			else:
				_mask &= ~(1 << (button - 1))
			mb.button_mask = _mask
			viewport.push_input(mb, true)
	if content and content.has_method("set_pointer"):
		content.set_pointer(pos)


func pointer_exit() -> void:
	if _mask != 0 and _last.x >= 0:
		for b in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			if _mask & (1 << (b - 1)):
				pointer_event(_last / Vector2(px), "button", b, false)
	_last = Vector2(-1, -1)
	if content and content.has_method("set_pointer"):
		content.set_pointer(Vector2(-1, -1))


func push_key(ev: InputEvent) -> void:
	viewport.push_input(ev, true)


func scale_panel(factor: float) -> void:
	var s := clampf(scale.x * factor, min_scale, max_scale)
	scale = Vector3.ONE * s
