extends SceneTree
# Graphy 2 scratch: tonemap/grade chart. Unshaded emissive patches with known linear radiance, rendered through variants of the game's Environment.
var cam: Camera3D; var env: Environment; var patches := []; var frames := 0; var vi := 0
func grade(c: Color, mild: float) -> Color:
	var l := c.get_luminance(); var sh := pow(1.0 - l, 2.2); var hi := pow(l, 2.0)
	var o := Color(c.r, c.g, c.b)
	o.r += (-0.018 * sh + 0.035 * hi) * mild; o.g += (0.006 * sh + 0.018 * hi) * mild; o.b += (0.03 * sh - 0.02 * hi) * mild
	var mx := maxf(o.r, maxf(o.g, o.b)); var mn := minf(o.r, minf(o.g, o.b))
	var boost := 0.16 * (1.0 - (mx - mn)) * mild; var g := o.get_luminance()
	o = Color(g, g, g).lerp(o, 1.0 + boost)
	o.r = o.r + 0.02 * (1.0 - o.r) * sh * mild; o.g = o.g + 0.02 * (1.0 - o.g) * sh * mild; o.b = o.b + 0.028 * (1.0 - o.b) * sh * mild
	return Color(clampf(o.r, 0, 1), clampf(o.g, 0, 1), clampf(o.b, 0, 1))
func lut(mild: float) -> ImageTexture3D:
	var n := 17; var imgs: Array[Image] = []
	for zb in n:
		var img := Image.create(n, n, false, Image.FORMAT_RGB8)
		for yg in n:
			for xr in n: img.set_pixel(xr, yg, grade(Color(float(xr)/(n-1), float(yg)/(n-1), float(zb)/(n-1)), mild))
		imgs.append(img)
	var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGB8, n, n, n, false, imgs); return t
const ALB := {"skinJ": Color(0.62,0.42,0.30), "skinL": Color(0.85,0.65,0.52), "grass": Color("#668F55"), "wall": Color("#EFEDE8"), "coral": Color("#FF3D6B"), "gold": Color("#FFCC40"), "asph": Color("#47474D"), "brick": Color("#A65A46")}
# light = linear RGB multiplier on albedo (direct+ambient), from ArtDirection.MOODS at 13:00 and 19:30 and shade
func L(c: Color) -> Color: return c.srgb_to_linear()
func lights() -> Dictionary:
	# direct = sun colour (srgb->linear) * energy * N.L ; ambient = ambient colour (srgb->linear) * energy. Game values from ArtDirection.MOODS.
	var d := {}
	d["daysun"] = L(Color(1.0,0.97,0.9)) * 1.6 * 0.8 + L(Color(0.8,0.87,1.0)) * 0.5
	d["dayshade"] = L(Color(0.8,0.87,1.0)) * 0.5
	d["goldsun"] = L(Color(1.0,0.76,0.48)) * 1.45 * 0.85 + L(Color(0.64,0.64,0.92)) * 0.58
	d["goldshade"] = L(Color(0.64,0.64,0.92)) * 0.58
	d["sunset"] = L(Color(1.0,0.6,0.4)) * 0.9 * 0.7 + L(Color(0.56,0.54,0.86)) * 0.62
	d["night_na"] = L(Color(0.30,0.33,0.52)) * 0.78 + L(Color(0.62,0.68,1.0)) * 0.16 * 0.5
	d["night_na_amb5"] = L(Color(0.30,0.33,0.52)) * 0.5
	d["sodium"] = L(Color("#FF9A3C")) * 1.1 + L(Color(0.30,0.33,0.52)) * 0.6
	d["sodiumold"] = L(Color(1.0,0.75,0.55)) * 0.9 + L(Color(0.30,0.33,0.52)) * 0.6
	return d
var VARS := []
func _initialize() -> void:
	var root := Node3D.new(); get_root().add_child(root)
	var we := WorldEnvironment.new(); env = Environment.new(); we.environment = env; root.add_child(we)
	env.background_mode = Environment.BG_COLOR; env.background_color = Color(0, 0, 0); env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	cam = Camera3D.new(); root.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 16.0; cam.position = Vector3(6.0, 1.4, 10); cam.current = true
	var LL := lights(); var x := 0; var row := 0
	var grey := [0.003, 0.01, 0.03, 0.09, 0.18, 0.36, 0.72, 1.4, 3.0, 8.0]
	var i := 0
	for g in grey: patches.append(["grey%.3f" % g, Color(g, g, g)])
	for lk in LL:
		for a in ALB: patches.append(["%s_%s" % [lk, a], Color(ALB[a].srgb_to_linear().r * LL[lk].r, ALB[a].srgb_to_linear().g * LL[lk].g, ALB[a].srgb_to_linear().b * LL[lk].b)])
	# layout: 10 columns
	for k in patches.size():
		var cx := (k % 10) * 1.2; var cy := -(k / 10) * 1.2 + 7.0
		var mi := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(1.0, 1.0); mi.mesh = q
		var m := StandardMaterial3D.new(); m.albedo_color = Color(0,0,0)
		var c: Color = patches[k][1]; var mx := maxf(c.r, maxf(c.g, maxf(c.b, 1.0)))
		var e := Color(c.r/mx, c.g/mx, c.b/mx).linear_to_srgb()
		m.emission_enabled = true; m.emission = e; m.emission_energy_multiplier = mx
		mi.material_override = m; mi.position = Vector3(cx, cy, 0); root.add_child(mi)
		patches[k].append(Vector2(cx, cy))
	var lg := lut(1.0); var lm := lut(0.5)
	# name, tonemap, exposure, agx_white, agx_contrast, adj_contrast, sat, lut
	VARS = [
		["game_now", Environment.TONE_MAPPER_AGX, 1.0, 16.29, 1.25, 1.08, 1.04, lg],
		["prop_B", Environment.TONE_MAPPER_AGX, 1.0, 8.0, 1.15, 1.0, 1.10, lm],
		["prop_B_night", Environment.TONE_MAPPER_AGX, 1.12, 8.0, 1.25, 1.0, 1.10, lm],
		["game_night", Environment.TONE_MAPPER_AGX, 1.12, 16.29, 1.25, 1.03, 1.12, lg],
	]
	set_meta("luts", [lg, lm])
func apply(v: Array) -> void:
	env.tonemap_mode = v[1]; env.tonemap_exposure = v[2]; env.tonemap_agx_white = v[3]; env.tonemap_agx_contrast = v[4]
	env.adjustment_enabled = true; env.adjustment_contrast = v[5]; env.adjustment_saturation = v[6]
	env.adjustment_color_correction = v[7]
func _process(_d: float) -> bool:
	frames += 1
	var step := frames % 6
	if vi >= VARS.size(): return true
	if step == 1: apply(VARS[vi])
	if step == 5:
		var img := get_root().get_texture().get_image(); img.save_png("/workspace/looks-pass-work/chart_%s.png" % VARS[vi][0])
		var sz := img.get_size(); var s := sz.y / cam.size
		var out := []
		for p in patches:
			var pos: Vector2 = p[2]
			var px := int(sz.x * 0.5 + (pos.x - cam.position.x) * s); var py := int(sz.y * 0.5 - (pos.y - cam.position.y) * s)
			var c := img.get_pixel(px, py); out.append("%s=%d,%d,%d" % [p[0], c.r8, c.g8, c.b8])
		print("CHART ", VARS[vi][0], " ", " ".join(out)); vi += 1
	return false
