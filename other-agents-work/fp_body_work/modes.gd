
# ================================================================== self-model views (Dec 20, [t150u]/[t151u])
# Out-of-body (F4): a headless free-flying viewpoint for gameplay and editing; the body keeps its behaviour.
# Mirror (F6): a real-time mirror view framed on the face and upper body (makeup / living moments).
# VR player / full dive (I): first-person embodied play with the creative self-edit tools (F3).
const OOB_KEY := KEY_F4
const MIRROR_KEY := KEY_F6
var oob_on := false
var oob_cam: Camera3D
var oob_pos := Vector3.ZERO
var oob_yaw := 0.0
var oob_pitch := 0.0
var _oob_return_fp := false
var _oob_before_cam: Camera3D
var mirror_on := false
var mirror_vp: SubViewport
var mirror_cam: Camera3D
var mirror_panel: Control
var mirror_rect: TextureRect
var mirror_frame_rect: ColorRect
var mirror_updates := 0
var mirror_head_scale_at_update := 1.0
var _mirror_pending := false
var _makeup_mats := {}      # "lips"/"cheeks" -> duplicated StandardMaterial3D
var _makeup_base := {}      # original albedo colours

func mode_name() -> String:
	if oob_on:
		return "out_of_body"
	if fp_on:
		return "vr_player"
	return "third_person"

## Switch the self-model view: "third_person", "vr_player", "out_of_body". Mirror is an overlay toggle.
func set_mode(mode: String) -> void:
	if not _find_model():
		return
	match mode:
		"out_of_body":
			set_oob(true)
		"vr_player":
			if oob_on:
				set_oob(false)
				if not fp_on:
					set_fp(true)
			else:
				set_fp(true)
		"third_person":
			if oob_on:
				_oob_return_fp = false
				set_oob(false)
			set_fp(false)
		"mirror":
			set_mirror(true)

func set_oob(on: bool) -> void:
	if not _find_model() or on == oob_on:
		return
	if oob_cam == null:
		oob_cam = Camera3D.new()
		oob_cam.name = "OutOfBodyCamera"
		oob_cam.near = 0.05
		oob_cam.fov = 70.0
		oob_cam.top_level = true
		add_child(oob_cam)
	oob_on = on
	if on:
		_oob_return_fp = fp_on
		if fp_on:
			if edit_on:
				pass   # keep editing while floating outside
			fp_on = false
			fp_cam.current = false
			if xr_cam:
				xr_cam.current = false
			_set_head_layer(false)
			_post_draw()
			_oob_before_cam = _third_cam
		else:
			_oob_before_cam = get_viewport().get_camera_3d()
		# start behind and above the body, looking at it
		var fwd := _look_forward()
		var chest := _bone_pos("spine_03")
		oob_pos = chest - fwd * 2.6 + Vector3.UP * 0.9
		var d := (chest - oob_pos).normalized()
		oob_yaw = atan2(-d.x, -d.z)
		oob_pitch = asin(clampf(d.y, -1.0, 1.0))
		_place_oob()
		oob_cam.current = true
		if not model.visible:
			model.visible = true
		_say("Out of body: WASD fly · PgUp/PgDn up/down · mouse look · [F4] return")
	else:
		oob_cam.current = false
		if _oob_return_fp:
			_oob_return_fp = false
			fp_on = true
			_set_head_layer(true)
			fp_cam.current = true
			if xr_active and xr_cam:
				fp_cam.current = false
				xr_cam.current = true
		elif _oob_before_cam and is_instance_valid(_oob_before_cam):
			_oob_before_cam.current = true
		elif player.camera:
			player.camera.current = true
	if hud:
		hud.visible = fp_on or oob_on or mirror_on
	_refresh_hud()

func _look_forward() -> Vector3:
	# horizontal direction the player looks (third-person camera look / movement direction)
	var b := Basis.from_euler(Vector3(0.0, player.yaw, 0.0))
	return -b.z

func _place_oob() -> void:
	var basis := Basis.from_euler(Vector3(oob_pitch, oob_yaw, 0.0))
	oob_cam.global_transform = Transform3D(basis, oob_pos)

func _oob_tick(delta: float) -> void:
	if not oob_on:
		return
	if owned_elsewhere():
		set_oob(false)
		return
	if not model.visible and not bool(player.get("_model_hidden_by_other")):
		model.visible = true
	var basis := Basis.from_euler(Vector3(oob_pitch, oob_yaw, 0.0))
	var mv := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var v := basis.x * mv.x - basis.z * -mv.y
	if Input.is_physical_key_pressed(KEY_PAGEUP):
		v += Vector3.UP
	if Input.is_physical_key_pressed(KEY_PAGEDOWN):
		v -= Vector3.UP
	var pads := Input.get_connected_joypads()
	if not pads.is_empty():
		var rx := Input.get_joy_axis(pads[0], JOY_AXIS_RIGHT_X)
		var ry := Input.get_joy_axis(pads[0], JOY_AXIS_RIGHT_Y)
		if absf(rx) > 0.2:
			oob_yaw -= rx * 2.0 * delta
		if absf(ry) > 0.2:
			oob_pitch = clampf(oob_pitch - ry * 1.6 * delta, -1.5, 1.5)
	var speed := 4.0 if Input.is_physical_key_pressed(KEY_SHIFT) else 2.2
	var want := oob_pos + v.limit_length(1.0) * speed * delta
	if want != oob_pos:
		var hit := _sphere_cast(oob_pos, want, 0.2)
		oob_pos = oob_pos.lerp(want, float(hit["safe"]))
	_place_oob()

## While out of body the movement keys fly the camera, so the body is frozen in place (it keeps animating).
func _oob_freeze_body(on: bool) -> void:
	if player == null:
		return
	if on:
		if not _oob_froze:
			_oob_prev_frozen = player.frozen
			_oob_froze = true
		player.frozen = true
	elif _oob_froze:
		player.frozen = _oob_prev_frozen
		_oob_froze = false
var _oob_froze := false
var _oob_prev_frozen := false

# ------------------------------------------------------------------ mirror
func set_mirror(on: bool) -> void:
	if not _find_model() or on == mirror_on:
		return
	mirror_on = on
	if on and mirror_vp == null:
		_build_mirror()
	if mirror_panel:
		mirror_panel.visible = on
	if hud:
		hud.visible = fp_on or oob_on or mirror_on
	_refresh_hud()

func _build_mirror() -> void:
	mirror_vp = SubViewport.new()
	mirror_vp.name = "MirrorViewport"
	mirror_vp.size = Vector2i(480, 600)
	mirror_vp.own_world_3d = false
	mirror_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	mirror_vp.msaa_3d = Viewport.MSAA_DISABLED
	add_child(mirror_vp)
	mirror_vp.world_3d = get_viewport().world_3d
	mirror_cam = Camera3D.new()
	mirror_cam.name = "MirrorCamera"
	mirror_cam.near = 0.03
	mirror_cam.fov = 32.0
	mirror_vp.add_child(mirror_cam)
	mirror_cam.current = true
	var layer := CanvasLayer.new()
	layer.layer = 19
	add_child(layer)
	mirror_panel = Control.new()
	mirror_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror_panel.visible = false
	layer.add_child(mirror_panel)
	mirror_frame_rect = ColorRect.new()
	mirror_frame_rect.color = Color(0.55, 0.42, 0.25)
	mirror_frame_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror_panel.add_child(mirror_frame_rect)
	mirror_rect = TextureRect.new()
	mirror_rect.texture = mirror_vp.get_texture()
	mirror_rect.flip_h = true          # a mirror image is flipped left-right
	mirror_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mirror_rect.stretch_mode = TextureRect.STRETCH_SCALE
	mirror_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror_panel.add_child(mirror_rect)
	var lab := Label.new()
	lab.name = "MirrorLabel"
	lab.text = "MIRROR  ·  live  ·  [F6] close"
	lab.add_theme_font_size_override("font_size", 14)
	lab.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mirror_panel.add_child(lab)
	_layout_mirror()
	get_viewport().size_changed.connect(_layout_mirror)

func _layout_mirror() -> void:
	if mirror_panel == null:
		return
	var vs := get_viewport().get_visible_rect().size
	var h := vs.y * 0.78
	var w := h * 0.8
	var x := vs.x - w - 24.0
	var y := 24.0
	mirror_frame_rect.position = Vector2(x - 8, y - 8)
	mirror_frame_rect.size = Vector2(w + 16, h + 16)
	mirror_rect.position = Vector2(x, y)
	mirror_rect.size = Vector2(w, h)
	var lab := mirror_panel.get_node_or_null("MirrorLabel") as Label
	if lab:
		lab.position = Vector2(x + 8, y + h - 26)

## Put the mirror camera in front of the face, looking back at the head and upper body.
func _aim_mirror() -> void:
	if mirror_cam == null or skel == null:
		return
	var head := _bone_pos("head")
	var fwd := model.global_transform.basis.z.normalized()
	fwd.y = 0.0
	fwd = fwd.normalized()
	var target := head + Vector3.UP * -0.12
	var pos := target + fwd * 1.35 + Vector3.UP * 0.02
	# if a wall is between the mirror and the face, come closer
	var hit := _ray(target, pos)
	if not hit.is_empty():
		pos = target + (hit["position"] as Vector3 - target) * 0.85
	mirror_cam.global_transform = Transform3D(Basis.looking_at(target - pos, Vector3.UP), pos)

# ------------------------------------------------------------------ makeup (material tints only, no shape keys)
const LIP_COLORS := [Color(0.72, 0.16, 0.22), Color(0.55, 0.08, 0.12), Color(0.85, 0.38, 0.42), Color(0.42, 0.12, 0.28), Color(0.9, 0.45, 0.25)]
const CHEEK_COLORS := [Color(0.9, 0.45, 0.45), Color(0.95, 0.6, 0.5), Color(0.8, 0.4, 0.5), Color(0.7, 0.35, 0.3)]

func _makeup() -> Dictionary:
	if not (edits.get("makeup") is Dictionary):
		edits["makeup"] = {"lips": 0.0, "lips_color": 0, "cheeks": 0.0, "cheeks_color": 0}
	return edits["makeup"]

func _find_makeup_mats() -> void:
	if not _makeup_mats.is_empty() or skel == null:
		return
	var body := skel.find_child("Jules_Body", true, false) as MeshInstance3D
	if body == null:
		body = skel.find_child("*Body", true, false) as MeshInstance3D
	if body:
		for si in body.mesh.get_surface_count():
			var mat := body.get_active_material(si)
			if mat is StandardMaterial3D and String(mat.resource_name).contains("Face"):
				var dup: StandardMaterial3D = (mat as StandardMaterial3D).duplicate()
				body.set_surface_override_material(si, dup)
				_makeup_mats["cheeks"] = dup
				_makeup_base["cheeks"] = dup.albedo_color
	var mouth := skel.find_child("*Mouth", true, false) as MeshInstance3D
	if mouth and mouth.mesh:
		var mm := mouth.get_active_material(0)
		if mm is StandardMaterial3D:
			var d2: StandardMaterial3D = (mm as StandardMaterial3D).duplicate()
			mouth.set_surface_override_material(0, d2)
			_makeup_mats["lips"] = d2
			_makeup_base["lips"] = d2.albedo_color

func _apply_makeup() -> void:
	_find_makeup_mats()
	var mk := _makeup()
	if _makeup_mats.has("lips"):
		var a := clampf(float(mk.get("lips", 0.0)), 0.0, 1.0)
		var c: Color = LIP_COLORS[posmod(int(mk.get("lips_color", 0)), LIP_COLORS.size())]
		var base: Color = _makeup_base["lips"]
		(_makeup_mats["lips"] as StandardMaterial3D).albedo_color = base.lerp(Color(c.r, c.g, c.b, base.a), a * 0.85)
	if _makeup_mats.has("cheeks"):
		# the face material covers the whole face; a light tint reads as blush / foundation tone
		var a2 := clampf(float(mk.get("cheeks", 0.0)), 0.0, 1.0)
		var c2: Color = CHEEK_COLORS[posmod(int(mk.get("cheeks_color", 0)), CHEEK_COLORS.size())]
		var base2: Color = _makeup_base["cheeks"]
		(_makeup_mats["cheeks"] as StandardMaterial3D).albedo_color = base2.lerp(Color(c2.r, c2.g, c2.b, base2.a), a2 * 0.35)
