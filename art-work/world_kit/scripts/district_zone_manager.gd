## DistrictZoneManager: one continuous landscape, six districts (Graphy 2 World Graphics Kit, ours).
## Reads districts/district_map.json (via WKDistrictMap) and, as the camera (or any target Node3D) moves, smoothly blends
## the active WorldLighting mood toward each district's look: fog colour/density/distance, ambient colour/energy,
## colour-grade tint (Environment colour correction), saturation, contrast, glow, a little sun tint.
## Everything is RELATIVE to the current mood (tints keep the mood's luminance, numbers are multipliers), so it works
## with PNW_OVERCAST / GOLDEN_HOUR / SODIUM_NIGHT and re-bases instantly when the mood changes (no snap).
## Also: colours district lamps (meta "lamp_color"), gives the terrain shader its district ground-weight texture.
## Hooks for Codet:  district_changed(id, name) signal, current_district(), weights(), WKDistrictMap for raw queries.
extends Node3D

signal district_changed(id: String, display_name: String)

@export var lighting_path: NodePath = ^"../WorldLighting"
## follow this node; empty = the viewport's current Camera3D
@export var target_path: NodePath
## 1/seconds: how fast weights chase the target (1.2 -> ~63 % in 0.8 s, fully settled in ~3 s)
@export var blend_speed := 1.2
@export var enabled := true:
	set(v):
		enabled = v
		if is_inside_tree() and _has_base: _apply(_cur if v else {})
@export var colour_lamps := true
@export var terrain_ground := true
@export var ground_texture_size := 256
@export var debug_print := false

var map: WKDistrictMap
var lighting: Node
var _base := {}
var _has_base := false
var _cur := {}            # smoothed weights {id: w}
var _dominant := ""
var _first := true
var _grade_grad: Gradient
var _grade_tex: GradientTexture1D
var _ground_done := false
var _mood_name := "PNW_OVERCAST"

func _ready() -> void:
	if get_parent() and get_parent().get("use_districts") == false:   # root opted out: behave like the pre-district kit
		queue_free(); return
	map = WKDistrictMap.load_default()
	lighting = get_node_or_null(lighting_path)
	_grade_grad = Gradient.new()
	_grade_grad.offsets = PackedFloat32Array([0.0, 1.0])
	_grade_grad.colors = PackedColorArray([Color.BLACK, Color.WHITE])
	_grade_tex = GradientTexture1D.new(); _grade_tex.gradient = _grade_grad; _grade_tex.width = 256; _grade_tex.use_hdr = true
	if lighting and lighting.has_signal("mood_applied"):
		lighting.mood_applied.connect(_on_mood_applied)
		if lighting.get("env_node") and lighting.env_node.environment: _on_mood_applied(lighting.get("mood"))

## ---------- public API ----------
func current_district() -> String: return _dominant
func weights() -> Dictionary: return _cur.duplicate()
func district_info(id := "") -> Dictionary: return map.get_district(id if id != "" else _dominant)
## force the blend to the target's spot right now (after a teleport / cutscene cut)
func snap_to_target() -> void:
	var p := _target_pos(); _cur = map.weights_at(p.x, p.z); _apply(_cur)

## ---------- mood baseline ----------
func _on_mood_applied(mood: int) -> void:
	var e: Environment = lighting.env_node.environment
	var sun: DirectionalLight3D = lighting.sun
	_mood_name = ["PNW_OVERCAST", "GOLDEN_HOUR", "SODIUM_NIGHT"][clampi(mood, 0, 2)]
	_base = {
		"fog_color": e.fog_light_color, "fog_density": e.fog_density, "fog_end": e.fog_depth_end,
		"amb_color": e.ambient_light_color, "amb_energy": e.ambient_light_energy, "amb_sky": e.ambient_light_sky_contribution,
		"sat": e.adjustment_saturation, "contrast": e.adjustment_contrast, "glow": e.glow_intensity,
		"sun_color": sun.light_color if sun else Color.WHITE}
	_has_base = true
	e.adjustment_color_correction = _grade_tex
	if not _ground_done: _setup_ground()
	if colour_lamps: _colour_lamps()
	if _first and map:   # start already blended for wherever the camera is (no fade-in at load)
		var p := _target_pos(); _cur = map.weights_at(p.x, p.z); _first = false
	_apply(_cur)   # same frame as the mood change -> no flash of the un-tinted mood

func _setup_ground() -> void:
	if not terrain_ground or lighting == null: return
	var tm: ShaderMaterial = lighting.get("terrain_material")
	if tm == null: return
	var hm := WKHeightmap.load_default()
	var im := map.make_ground_image(hm.min_x, hm.min_z, hm.max_x, hm.max_z, ground_texture_size)
	tm.set_shader_parameter("district_ground", ImageTexture.create_from_image(im))
	tm.set_shader_parameter("use_district_ground", true)
	_ground_done = true

func _colour_lamps() -> void:
	for n in get_tree().get_nodes_in_group("wk_sodium_light"):
		var l := n as Light3D
		if l == null or l.has_meta("lamp_color_fixed"): continue
		var q := map.query(l.global_position.x, l.global_position.z)
		var lamps = q.district.get("lamps")
		if not (lamps is Dictionary) or q.weight < 0.5: lamps = map.fallback.get("lamps", {})
		l.set_meta("lamp_color", Color(lamps.get("color", "#FF9A3C")))
	if lighting.has_method("_apply_lamps"): lighting._apply_lamps()

## ---------- per frame ----------
func _target_pos() -> Vector3:
	var t: Node3D = null
	if target_path != NodePath(): t = get_node_or_null(target_path) as Node3D
	if t == null: t = get_viewport().get_camera_3d()
	return t.global_position if t else Vector3.ZERO

func _process(delta: float) -> void:
	if not enabled or not _has_base or map == null: return
	var p := _target_pos()
	var tw := map.weights_at(p.x, p.z)
	if _first:
		_cur = tw.duplicate(); _first = false
	else:
		var k := 1.0 - exp(-delta * blend_speed)
		for id in tw:
			if not _cur.has(id): _cur[id] = 0.0
		for id in _cur.keys():
			_cur[id] = lerpf(_cur[id], tw.get(id, 0.0), k)
			if _cur[id] < 0.0005 and not tw.has(id): _cur.erase(id)
	_apply(_cur)
	var best := ""; var bw := -1.0
	for id in tw:
		if tw[id] > bw: bw = tw[id]; best = id
	if best != _dominant:
		_dominant = best
		var d := map.get_district(best)
		district_changed.emit(best, d.get("name", best))
		if debug_print: print("DistrictZoneManager: entered ", best)

static func _lum(c: Color) -> float: return 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b
## tint t carrying base's luminance (hue/sat shift without brightening or darkening)
static func _carry(base: Color, t: Color) -> Color:
	var lt := maxf(_lum(t), 0.001)
	return Color(t.r * _lum(base) / lt, t.g * _lum(base) / lt, t.b * _lum(base) / lt)

func _blend(w: Dictionary) -> Dictionary:
	var o := {"fog_c": Color(0, 0, 0), "fog_amt": 0.0, "fog_den": 0.0, "fog_end": 0.0, "amb_c": Color(0, 0, 0), "amb_amt": 0.0,
		"amb_e": 0.0, "sat": 0.0, "con": 0.0, "glow": 0.0, "grade_c": Color(0, 0, 0), "grade_amt": 0.0, "sun_c": Color(0, 0, 0), "sun_amt": 0.0}
	var tot := 0.0
	for id in w:
		var wt: float = w[id]; tot += wt
		var d := map.get_district(id)
		var a: Dictionary = d.get("atmosphere", {}).duplicate()
		var mo = d.get("mood_overrides", {}).get(_mood_name)
		if mo is Dictionary: a.merge(mo, true)
		var fa: float = a.get("fog_tint_amount", 0.0) * wt
		o.fog_c += _carry(_base.fog_color, Color(a.get("fog_tint", "#FFFFFF"))) * fa; o.fog_amt += fa
		var aa: float = a.get("ambient_tint_amount", 0.0) * wt
		o.amb_c += _carry(_base.amb_color, Color(a.get("ambient_tint", "#FFFFFF"))) * aa; o.amb_amt += aa
		var ga: float = a.get("grade_tint_amount", 0.0) * wt
		var gt := Color(a.get("grade_tint", "#FFFFFF")); gt = gt / maxf(_lum(gt), 0.001)
		o.grade_c += Color(gt.r, gt.g, gt.b) * ga; o.grade_amt += ga
		var sa: float = a.get("sun_tint_amount", 0.0) * wt
		o.sun_c += _carry(_base.sun_color, Color(a.get("sun_tint", "#FFFFFF"))) * sa; o.sun_amt += sa
		o.fog_den += a.get("fog_density_mul", 1.0) * wt; o.fog_end += a.get("fog_end_mul", 1.0) * wt
		o.amb_e += a.get("ambient_energy_mul", 1.0) * wt; o.sat += a.get("saturation_mul", 1.0) * wt
		o.con += a.get("contrast_mul", 1.0) * wt; o.glow += a.get("glow_mul", 1.0) * wt
	var rest := maxf(0.0, 1.0 - tot)   # missing weight = identity
	for k in ["fog_den", "fog_end", "amb_e", "sat", "con", "glow"]: o[k] += rest
	return o

func _apply(w: Dictionary) -> void:
	if not _has_base or lighting == null: return
	var e: Environment = lighting.env_node.environment
	var o := _blend(w) if enabled else _blend({})
	var fog: Color = _base.fog_color
	e.fog_light_color = Color(fog.r * (1.0 - o.fog_amt), fog.g * (1.0 - o.fog_amt), fog.b * (1.0 - o.fog_amt)) + o.fog_c
	e.fog_density = clampf(_base.fog_density * o.fog_den, 0.0, 1.0)
	e.fog_depth_end = _base.fog_end * o.fog_end
	var ac: Color = _base.amb_color
	e.ambient_light_color = Color(ac.r * (1.0 - o.amb_amt), ac.g * (1.0 - o.amb_amt), ac.b * (1.0 - o.amb_amt)) + o.amb_c
	e.ambient_light_sky_contribution = _base.amb_sky * (1.0 - 0.6 * o.amb_amt)   # let the tinted constant part show
	e.ambient_light_energy = _base.amb_energy * o.amb_e
	e.adjustment_saturation = _base.sat * o.sat
	e.adjustment_contrast = _base.contrast * o.con
	e.glow_intensity = _base.glow * o.glow
	var g: Color = Color(1, 1, 1) * (1.0 - float(o.grade_amt)) + o.grade_c
	if not g.is_equal_approx(_grade_grad.get_color(1)): _grade_grad.set_color(1, g)
	var sun: DirectionalLight3D = lighting.sun
	if sun:
		var sc: Color = _base.sun_color
		sun.light_color = Color(sc.r * (1.0 - o.sun_amt), sc.g * (1.0 - o.sun_amt), sc.b * (1.0 - o.sun_amt)) + o.sun_c
