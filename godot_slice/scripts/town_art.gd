class_name TownArt
extends RefCounted
## Harbor End art pass (v4): modular procedural buildings and street dressing.
## Clean white "concrete" trims and plinths, the town's own bright palette on
## the walls, coral/gold accents on things you can ride or climb, warm windows
## that light up at night. 100% original, generated in code (no outside assets).

const CONCRETE := Color(0.94, 0.93, 0.91)       # v6: warm white (storybook stone), was cool 0.95/0.95/0.97
const CONCRETE_2 := Color(0.85, 0.84, 0.81)
const ROOF := Color(0.79, 0.78, 0.77)
const GLASS := Color(0.30, 0.44, 0.68)
const DOOR := Color(0.22, 0.18, 0.32)
const ROUTE := Color(1.0, 0.24, 0.42)       # coral: rails / copings (matches the HarborNet view)
const ROUTE_GOLD := Color(1.0, 0.8, 0.25)
const ROOF_COLS := [Color(0.95, 0.45, 0.42), Color(0.25, 0.62, 0.72), Color(0.52, 0.38, 0.66), Color(0.38, 0.42, 0.58), Color(0.96, 0.62, 0.3)]
const FH := 3.2                              # floor height

var tb: TownBuilder
var win_mat: StandardMaterial3D               # lit windows (night boost via DayNight neon list)
var glow_mat: StandardMaterial3D              # vertex-coloured emissive (lightboxes, fascia glow)
var gk: ArtKit                                # v5: glass kit (reflective dark panes)
var glass_mat: StandardMaterial3D
var spill_decals: Array[Decal] = []            # v5: warm light pools on the sidewalk at night
var bk: ArtKit                                # v5: wall body kit (gets a real brick/siding/metal texture)
var _roof_cols: Array = []                    # v5: [local pos, size] of solid roof props -> colliders
const VIS_FAR := 460.0                        # v5: beyond the fog, don't draw at all

func _init(builder: TownBuilder) -> void:
	tb = builder
	win_mat = StandardMaterial3D.new()
	win_mat.albedo_color = Color(0.92, 0.9, 0.84)
	win_mat.roughness = 0.25
	win_mat.emission_enabled = true
	win_mat.emission = Color("#FFA040")   # looks pass §1C: x0.42 by day, ~1.2 at night (1.0-1.3 band)
	win_mat.emission_energy_multiplier = 0.42
	tb.world.neon_mats.append(win_mat)
	glass_mat = StandardMaterial3D.new()
	glass_mat.vertex_color_use_as_albedo = true
	glass_mat.roughness = 0.12
	glass_mat.metallic = 0.45
	glass_mat.metallic_specular = 0.8
	glow_mat = StandardMaterial3D.new()     # lightboxes: always bright, no lighting needed
	glow_mat.vertex_color_use_as_albedo = true
	glow_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

## v5: pull the bright greybox colours toward a grounded, slightly dusty tone
## (accents/neon are left alone so the palette still pops).
static func mute(c: Color, amount := 0.38) -> Color:
	var g := c.get_luminance()
	return c.lerp(Color(g, g, g * 1.02), amount).darkened(0.06)

static func wall_kind(style: String, seed: int) -> String:
	match style:
		"house": return "siding"
		"campus": return "brick"
		"industrial": return "metal"
		"dc": return "concrete"
	return ["brick", "plaster", "brick", "concrete"][seed % 4]

## v5: each district surface gets its own tint + roughness, not just a texture
static var _wall_mats := {}
static func wall_mat(kind: String) -> Material:
	if _wall_mats.has(kind):
		return _wall_mats[kind]
	# v6: tints + roughness come from the art-direction palette
	var tint: Color = ArtDirection.WALL_TINT.get(kind, Color.WHITE)
	var rough: float = ArtDirection.WALL_ROUGH.get(kind, 1.0)
	var m := TexGen.make(kind, tint, true, 3.0 if kind != "siding" else 2.4)
	m.set_shader_parameter("roughness_mul", rough)
	m.set_shader_parameter("normal_strength", 1.0 if kind in ["brick", "metal", "siding"] else 0.6)
	# looks pass §2: real CC0 sets on building walls (vertex colour still sets each building's colour)
	match kind:
		"brick": PbrLib.apply_to_shader(m, "red_brick_03", tint, 1.0)
		"plaster": PbrLib.apply_to_shader(m, "white_stucco_02", tint, 1.5, 0.7)
		"concrete": PbrLib.apply_to_shader(m, "concrete_floor_worn_001", tint, 3.0, 0.6)
		"metal": PbrLib.apply_to_shader(m, "worn_corrugated_iron", tint, 1.8)
	_wall_mats[kind] = m
	return m

static func yaw_for(face: String) -> float:
	return {"s": 0.0, "n": PI, "e": PI / 2, "w": -PI / 2}[face]

# ------------------------------------------------------------------ buildings
## Builds one building. base = ground centre, W = width along its front,
## D = depth, H = height (to the roof deck = the collision box top).
## Returns {"sign": Vector3 world pos, "rot": degrees} for the caller's label.
func building(parent: Node3D, base: Vector3, W: float, D: float, H: float, wall: Color, face: String, style: String, accent: Color, seed: int, label := "", opts := {}) -> Dictionary:
	var holder := Node3D.new()
	holder.position = base
	holder.rotation.y = yaw_for(face)
	parent.add_child(holder)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed * 7919 + 17
	var k := ArtKit.new()
	var wk := ArtKit.new()
	bk = ArtKit.new()
	gk = ArtKit.new()
	_roof_cols.clear()
	wall = mute(wall)
	var info := {}
	if opts.has("interior") and not PropKit.allowed():
		opts = opts.duplicate()
		opts.erase("interior")
	if (style == "shop" or label != "") and style != "campus" and PropKit.allowed():
		var ck := str(opts.get("interior", "")) if opts.has("interior") else InteriorCards.key_for(label)
		if ck != "":
			opts = opts.duplicate()
			opts["interior"] = ck
	match style:
		"house": info = _house(k, wk, W, D, H, wall, accent, rng)
		"campus": info = _campus(k, wk, W, D, H, wall, accent, rng, label)
		"industrial": info = _industrial(k, wk, W, D, H, wall, accent, rng)
		"dc": info = _urban(k, wk, W, D, H, wall, accent, rng, false, opts)
		_: info = _urban(k, wk, W, D, H, wall, accent, rng, style == "shop" or label != "", opts)
	if style != "house" and style != "dc":
		_roof_props(k, W, D, H, rng, style)
	var wk_kind := wall_kind(style, seed)
	var body := bk.commit(holder, wall_mat(wk_kind))
	if not gk.is_empty():
		var gmi := gk.commit(holder, glass_mat, false)
		gmi.visibility_range_end = 320.0
	body.visibility_range_end = VIS_FAR
	var trim := k.commit(holder, TexGen.mat("concrete", Color.WHITE, true, 4.0))
	trim.visibility_range_end = 300.0          # small trims vanish into the fog first
	if not wk.is_empty():
		var wmi := wk.commit(holder, win_mat, false)
		wmi.visibility_range_end = 360.0
	for rc in _roof_cols:                      # v5: roof props are solid now
		tb.collider(holder, rc[1], rc[0], "paved")
	# v5: occluder so buildings hide what is behind them (Forward+ occlusion culling)
	var occ := OccluderInstance3D.new()
	var bo := BoxOccluder3D.new()
	bo.size = Vector3(W * 0.92, H * 0.94, D * 0.92)
	occ.occluder = bo
	occ.position = Vector3(0, H * 0.47, 0)
	holder.add_child(occ)
	if info.has("pane"):
		InteriorCards.hang(holder, info["pane"][3], info["pane"])
	var sign_local: Vector3 = info.get("sign", Vector3(0, minf(H - 0.6, 3.4), D * 0.5 + 0.2))
	if label != "" and style != "campus":
		var sp := Decal.new()
		sp.texture_albedo = TexGen.decal_tex("spill")
		sp.texture_emission = TexGen.decal_tex("spill")
		sp.emission_energy = 0.0
		sp.albedo_mix = 0.0
		sp.modulate = Color(1.0, 0.8, 0.52)
		sp.size = Vector3(minf(W, 9.0), 3.0, 4.0)
		sp.position = Vector3(0, 0.6, D * 0.5 + 1.8)
		sp.distance_fade_enabled = true
		sp.distance_fade_begin = 60.0
		sp.distance_fade_length = 20.0
		holder.add_child(sp)
		spill_decals.append(sp)
	if label != "":
		var lines := label.count("\n") + 1
		var px := 60 if W > 14 else 44
		var lb := tb.tsign(holder, label, sign_local + Vector3(0, 0, 0.02), accent, px, 0.0)
		lb.visibility_range_end = 140.0
		var strip_w := minf(W - 1.0, 8.0)
		var strip := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(strip_w, 0.07, 0.07)
		strip.mesh = bm
		strip.material_override = tb.mat(accent, 1.8)
		strip.position = sign_local + Vector3(0, -0.42 - 0.2 * (lines - 1), 0.03)
		strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		strip.visibility_range_end = 200.0
		holder.add_child(strip)
	return {"holder": holder, "sign": holder.to_global(sign_local)}

## Window grid on one face. f: "front" (+z), "back", "left" (-x), "right" (+x).
func _windows(k: ArtKit, wk: ArtKit, W: float, D: float, H: float, f: String, floor0: int, rng: RandomNumberGenerator, tall := 1.3, lit := 0.55, skip := Vector2(-1, -1), shutters := Color(0, 0, 0, 0)) -> void:
	var span := W if f in ["front", "back"] else D
	var cols := maxi(1, int((span - 1.2) / 2.9))
	var floors := int((H - 0.4) / FH)
	for fl in range(floor0, floors):
		var cy := fl * FH + 0.9 + tall * 0.5
		if cy + tall * 0.5 > H - 0.25:
			continue
		if skip.x >= 0.0 and cy + tall * 0.5 > skip.x and cy - tall * 0.5 < skip.y:
			continue
		for ci in cols:
			var u := -span * 0.5 + (ci + 0.5) * span / cols
			var on := rng.randf() < lit
			_one_window(k, wk, W, D, f, u, cy, 1.15, tall, on, shutters)

func _face_point(W: float, D: float, f: String, u: float, y: float, out: float) -> Vector3:
	match f:
		"front": return Vector3(u, y, D * 0.5 + out)
		"back": return Vector3(-u, y, -D * 0.5 - out)
		"left": return Vector3(-W * 0.5 - out, y, u)
	return Vector3(W * 0.5 + out, y, -u)

func _fsize(f: String, along: float, up: float, thick: float) -> Vector3:
	return Vector3(along, up, thick) if f in ["front", "back"] else Vector3(thick, up, along)

func _one_window(k: ArtKit, wk: ArtKit, W: float, D: float, f: String, u: float, cy: float, ww: float, wh: float, on: bool, shutters := Color(0, 0, 0, 0)) -> void:
	k.box(_face_point(W, D, f, u, cy, 0.03), _fsize(f, ww + 0.26, wh + 0.26, 0.08), CONCRETE)
	k.box(_face_point(W, D, f, u, cy - wh * 0.5 - 0.17, 0.08), _fsize(f, ww + 0.45, 0.1, 0.22), CONCRETE)
	if on:
		wk.box(_face_point(W, D, f, u, cy, 0.075), _fsize(f, ww, wh, 0.02), Color.WHITE)
	else:
		gk.box(_face_point(W, D, f, u, cy, 0.075), _fsize(f, ww, wh, 0.02), GLASS.darkened(0.35))   # v5: darker empty panes
	k.box(_face_point(W, D, f, u, cy, 0.09), _fsize(f, 0.06, wh, 0.02), CONCRETE)     # mullion
	if shutters.a > 0.0:
		for s in [-1.0, 1.0]:
			k.box(_face_point(W, D, f, u + s * (ww * 0.5 + 0.38), cy, 0.05), _fsize(f, 0.42, wh + 0.1, 0.05), shutters)

func _shell(k: ArtKit, W: float, D: float, H: float, wall: Color, pilaster := true, cornice := true) -> void:
	bk.box(Vector3(0, H * 0.5, 0), Vector3(W, H, D), wall)
	k.box(Vector3(0, 0.25, 0), Vector3(W + 0.16, 0.5, D + 0.16), CONCRETE_2)          # plinth
	if pilaster:
		for sx in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				k.box(Vector3(sx * W * 0.5, H * 0.5, sz * D * 0.5), Vector3(0.55, H, 0.55), CONCRETE)
	var floors := int(H / FH)
	for fl in range(1, floors):
		if fl * FH < H - 0.8:
			k.box(Vector3(0, fl * FH + 0.05, 0), Vector3(W + 0.14, 0.18, D + 0.14), CONCRETE)
	if cornice:
		k.box(Vector3(0, H - 0.12, 0), Vector3(W + 0.5, 0.3, D + 0.5), CONCRETE)
		var pc := wall.darkened(0.08)
		k.box(Vector3(0, H + 0.2, D * 0.5 + 0.1), Vector3(W + 0.5, 0.4, 0.3), pc)
		k.box(Vector3(0, H + 0.2, -D * 0.5 - 0.1), Vector3(W + 0.5, 0.4, 0.3), pc)
		k.box(Vector3(W * 0.5 + 0.1, H + 0.2, 0), Vector3(0.3, 0.4, D), pc)
		k.box(Vector3(-W * 0.5 - 0.1, H + 0.2, 0), Vector3(0.3, 0.4, D), pc)
		k.box(Vector3(0, H + 0.03, 0), Vector3(W - 0.2, 0.04, D - 0.2), ROOF)

func _urban(k: ArtKit, wk: ArtKit, W: float, D: float, H: float, wall: Color, accent: Color, rng: RandomNumberGenerator, shop: bool, opts: Dictionary) -> Dictionary:
	_shell(k, W, D, H, wall)
	var sign_y: float = opts.get("sign_y", minf(H - 0.55, 3.35) if H < 5.5 else 3.35)
	var info := {}
	if shop:
		# storefront: big lit glass, mullions, door, deep-coloured fascia board, striped awning
		var fz := D * 0.5
		var door_u := 0.0 if W < 9.0 else -W * 0.25
		var gw := W - 1.6
		if str(opts.get("interior", "")) != "":
			info["pane"] = [Vector3(0, 1.45, fz + 0.05), gw, 1.9, str(opts["interior"])]
		else:
			wk.box(Vector3(0, 1.45, fz + 0.04), Vector3(gw, 1.9, 0.03), Color.WHITE)
		var m := int(gw / 1.7)
		for i in m + 1:
			k.box(Vector3(-gw * 0.5 + i * gw / maxf(m, 1), 1.45, fz + 0.08), Vector3(0.1, 1.95, 0.08), CONCRETE)
		k.box(Vector3(0, 0.45, fz + 0.06), Vector3(gw + 0.1, 0.12, 0.12), CONCRETE)
		k.box(Vector3(0, 2.45, fz + 0.06), Vector3(gw + 0.1, 0.14, 0.12), CONCRETE)
		k.box(Vector3(door_u, 1.2, fz + 0.1), Vector3(1.25, 2.3, 0.06), DOOR)
		k.box(Vector3(door_u, 2.42, fz + 0.12), Vector3(1.5, 0.14, 0.1), accent.darkened(0.2))
		k.box(Vector3(door_u + 0.42, 1.15, fz + 0.15), Vector3(0.06, 0.06, 0.1), ROUTE_GOLD)
		k.box(Vector3(door_u, 0.04, fz + 0.55), Vector3(1.8, 0.08, 1.0), CONCRETE_2)
		# fascia board for the sign
		k.box(Vector3(0, sign_y, fz + 0.1), Vector3(W - 0.5, 0.95, 0.12), accent.darkened(0.62))
		k.box(Vector3(0, sign_y + 0.5, fz + 0.12), Vector3(W - 0.4, 0.07, 0.16), CONCRETE)
		info["sign"] = Vector3(0, sign_y + 0.05, fz + 0.18)
		# striped awning (cosmetic), tilted down toward the street
		if W >= 6.0 and sign_y > 3.0:
			var aw := W - 1.4
			var n := int(aw / 0.8)
			var bas := Basis(Vector3.RIGHT, deg_to_rad(18))
			for i in n:
				var col := accent.lerp(Color.WHITE, 0.15) if i % 2 == 0 else Color(0.98, 0.98, 1.0)
				k.box_basis(Vector3(-aw * 0.5 + (i + 0.5) * aw / n, 2.72, fz + 0.65), Vector3(aw / n, 0.05, 1.3), col, bas)
			k.box(Vector3(0, 2.5, fz + 1.27), Vector3(aw, 0.18, 0.04), accent)
		_windows(k, wk, W, D, H, "front", 1, rng, 1.3, 0.6, Vector2(sign_y - 0.55, sign_y + 0.55))
	else:
		_windows(k, wk, W, D, H, "front", 0, rng, 1.3, 0.5, Vector2(0.0, 2.6))
		k.box(Vector3(0, 1.2, D * 0.5 + 0.06), Vector3(1.3, 2.3, 0.06), DOOR)
		k.box(Vector3(0, 2.6, D * 0.5 + 0.6), Vector3(2.2, 0.12, 1.2), accent.lerp(Color.WHITE, 0.3))
		# little balconies on residential blocks
		if H >= 7.5:
			for fl in range(1, int(H / FH)):
				if fl * FH + 1.2 < H - 0.5:
					k.box(Vector3(W * 0.25, fl * FH + 0.12, D * 0.5 + 0.55), Vector3(2.4, 0.14, 1.1), CONCRETE)
					k.box(Vector3(W * 0.25, fl * FH + 0.6, D * 0.5 + 1.08), Vector3(2.4, 0.9, 0.05), accent.lerp(Color.WHITE, 0.5))
		info["sign"] = Vector3(0, minf(H - 0.6, 3.4), D * 0.5 + 0.2)
	_windows(k, wk, W, D, H, "back", 1 if shop else 0, rng, 1.3, 0.45)
	if D > 6.0:
		_windows(k, wk, W, D, H, "left", 1, rng, 1.3, 0.45)
		_windows(k, wk, W, D, H, "right", 1, rng, 1.3, 0.45)
	return info

func _house(k: ArtKit, wk: ArtKit, W: float, D: float, H: float, wall: Color, accent: Color, rng: RandomNumberGenerator) -> Dictionary:
	bk.box(Vector3(0, H * 0.5, 0), Vector3(W, H, D), wall)
	k.box(Vector3(0, 0.18, 0), Vector3(W + 0.12, 0.36, D + 0.12), CONCRETE_2)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			k.box(Vector3(sx * W * 0.5, H * 0.5, sz * D * 0.5), Vector3(0.22, H, 0.22), CONCRETE)
	k.box(Vector3(0, H - 0.08, 0), Vector3(W + 0.3, 0.16, D + 0.3), CONCRETE)
	var roof: Color = ROOF_COLS[rng.randi() % ROOF_COLS.size()]
	var rh := minf(W, D) * 0.38
	var ridge_x := W >= D
	k.gable(Vector3(0, H, 0), Vector3(W + 0.9, rh, D + 0.9), roof, ridge_x, wall.lightened(0.1))
	# chimney + porch + door
	k.box(Vector3(W * 0.28, H + rh * 0.6, -D * 0.15), Vector3(0.8, rh * 1.3, 0.8), Color(0.9, 0.55, 0.45))
	k.box(Vector3(W * 0.28, H + rh * 1.27, -D * 0.15), Vector3(0.95, 0.14, 0.95), CONCRETE)
	var pz := D * 0.5 + 0.9
	k.box(Vector3(-W * 0.18, 0.2, pz), Vector3(3.2, 0.4, 1.8), CONCRETE)
	for sx in [-1.45, 1.45]:
		k.box(Vector3(-W * 0.18 + sx, 1.45, pz + 0.7), Vector3(0.16, 2.5, 0.16), CONCRETE)
	k.box_basis(Vector3(-W * 0.18, 2.8, pz + 0.05), Vector3(3.6, 0.12, 2.1), roof.lightened(0.1), Basis(Vector3.RIGHT, deg_to_rad(14)))
	k.box(Vector3(-W * 0.18, 1.3, D * 0.5 + 0.04), Vector3(1.1, 2.2, 0.08), accent.darkened(0.3))
	k.box(Vector3(-W * 0.18 + 0.38, 1.2, D * 0.5 + 0.1), Vector3(0.07, 0.07, 0.08), ROUTE_GOLD)
	var sh := accent.lerp(Color.WHITE, 0.15)
	_one_window(k, wk, W, D, "front", W * 0.24, 1.6, 1.2, 1.2, rng.randf() < 0.6, sh)
	if H > 4.5:
		for u in [-W * 0.22, W * 0.24]:
			_one_window(k, wk, W, D, "front", u, FH + 1.5, 1.1, 1.1, rng.randf() < 0.5, sh)
	_windows(k, wk, W, D, H, "back", 0, rng, 1.1, 0.4)
	_windows(k, wk, W, D, H, "left", 0, rng, 1.1, 0.4)
	_windows(k, wk, W, D, H, "right", 0, rng, 1.1, 0.4)
	# low front-yard hedge
	for sx in [-1.0, 1.0]:
		k.box(Vector3(sx * (W * 0.5 - 1.0), 0.4, D * 0.5 + 2.6), Vector3(W * 0.5 - 2.4, 0.8, 0.7), Color(0.32, 0.72, 0.45))
	return {"sign": Vector3(0, H - 0.6, D * 0.5 + 0.2)}

func _campus(k: ArtKit, wk: ArtKit, W: float, D: float, H: float, wall: Color, accent: Color, rng: RandomNumberGenerator, label: String) -> Dictionary:
	bk.box(Vector3(0, H * 0.5, 0), Vector3(W, H, D), wall)
	k.box(Vector3(0, 0.45, 0), Vector3(W + 0.4, 0.9, D + 0.4), CONCRETE_2)
	k.box(Vector3(0, H - 0.2, 0), Vector3(W + 0.7, 0.4, D + 0.7), CONCRETE)
	k.box(Vector3(0, H + 0.25, 0), Vector3(W + 0.3, 0.5, D + 0.3), wall.darkened(0.06))
	k.box(Vector3(0, H + 0.51, 0), Vector3(W - 0.2, 0.04, D - 0.2), ROOF)
	# pilasters on every face + tall windows between them
	var bays := maxi(2, int(W / 4.0))
	for i in bays + 1:
		var u := -W * 0.5 + i * W / bays
		k.box(Vector3(u, H * 0.5, D * 0.5 + 0.1), Vector3(0.6, H - 0.4, 0.3), CONCRETE)
		k.box(Vector3(-u, H * 0.5, -D * 0.5 - 0.1), Vector3(0.6, H - 0.4, 0.3), CONCRETE)
	var floors := int((H - 0.8) / FH)
	var mid := W * 0.5 / bays
	for fl in floors:
		var cy := 1.0 + fl * FH + 1.1
		if cy + 1.0 > H - 0.4:
			continue
		for i in bays:
			var u := -W * 0.5 + (i + 0.5) * W / bays
			if fl == 0 and absf(u) < 4.0:
				continue
			_one_window(k, wk, W, D, "front", u, cy, minf(2.4, W / bays - 1.2), 1.9, rng.randf() < 0.55)
			_one_window(k, wk, W, D, "back", u, cy, minf(2.4, W / bays - 1.2), 1.9, rng.randf() < 0.4)
	_windows(k, wk, W, D, H, "left", 0, rng, 1.6, 0.45)
	_windows(k, wk, W, D, H, "right", 0, rng, 1.6, 0.45)
	# entrance portico: steps, columns, entablature, pediment
	var pz := D * 0.5
	for s in 3:
		k.box(Vector3(0, 0.15 + s * 0.3, pz + 2.2 - s * 0.45), Vector3(9.0 - s * 0.4, 0.3, 1.0 + s * 0.9), CONCRETE)
	for i in 4:
		var u := -3.3 + i * 2.2
		k.cyl(Vector3(u, 0.9, pz + 1.9), 0.32, 4.0, Color.WHITE, 10)
		k.box(Vector3(u, 0.95, pz + 1.9), Vector3(0.8, 0.12, 0.8), CONCRETE)
	k.box(Vector3(0, 5.15, pz + 1.3), Vector3(8.6, 0.7, 2.6), CONCRETE)
	k.box(Vector3(0, 5.15, pz + 2.62), Vector3(8.0, 0.5, 0.06), accent.darkened(0.55))
	k.gable(Vector3(0, 5.5, pz + 1.3), Vector3(8.8, 1.5, 2.8), CONCRETE, true)
	k.box(Vector3(0, 1.0 + 1.25, pz + 0.05), Vector3(2.4, 2.5, 0.08), DOOR)
	wk.box(Vector3(0, 3.0, pz + 0.07), Vector3(2.0, 0.35, 0.02), Color.WHITE)
	if label.begins_with("CEDAR") or label.begins_with("LEARNING"):
		# little clock cupola on the roof
		k.box(Vector3(0, H + 1.6, -D * 0.1), Vector3(3.2, 2.4, 3.2), CONCRETE)
		k.box(Vector3(0, H + 2.9, -D * 0.1), Vector3(3.6, 0.25, 3.6), accent)
		k.gable(Vector3(0, H + 3.0, -D * 0.1), Vector3(3.6, 1.8, 3.6), Color(0.25, 0.62, 0.72), false)
		k.cyl(Vector3(0, H + 1.7, -D * 0.1 + 1.62), 0.8, 0.06, Color.WHITE, 12)
	return {"sign": Vector3(0, 5.18, pz + 2.68)}

func _industrial(k: ArtKit, wk: ArtKit, W: float, D: float, H: float, wall: Color, accent: Color, rng: RandomNumberGenerator) -> Dictionary:
	bk.box(Vector3(0, H * 0.5, 0), Vector3(W, H, D), wall)
	k.box(Vector3(0, 0.3, 0), Vector3(W + 0.12, 0.6, D + 0.12), CONCRETE_2)
	var rib := wall.darkened(0.12)
	var nx := int(W / 1.4)
	for i in nx + 1:
		var u := -W * 0.5 + i * W / maxf(nx, 1)
		k.box(Vector3(u, H * 0.5, D * 0.5 + 0.04), Vector3(0.12, H, 0.1), rib)
		k.box(Vector3(u, H * 0.5, -D * 0.5 - 0.04), Vector3(0.12, H, 0.1), rib)
	var nz := int(D / 1.4)
	for i in nz + 1:
		var u := -D * 0.5 + i * D / maxf(nz, 1)
		k.box(Vector3(W * 0.5 + 0.04, H * 0.5, u), Vector3(0.1, H, 0.12), rib)
		k.box(Vector3(-W * 0.5 - 0.04, H * 0.5, u), Vector3(0.1, H, 0.12), rib)
	k.box(Vector3(0, H - 0.1, 0), Vector3(W + 0.3, 0.2, D + 0.3), CONCRETE)
	# sawtooth roof (ridges along x) with lit clerestory glass
	var teeth := maxi(1, int(D / 6.0))
	for t in teeth:
		var z0 := -D * 0.5 + (t + 0.5) * D / teeth
		k.gable(Vector3(0, H, z0), Vector3(W, 1.6, D / teeth), ROOF, true)
		wk.box(Vector3(0, H + 0.55, z0 + D / teeth * 0.5 - 0.02), Vector3(W - 1.0, 0.6, 0.02), Color.WHITE)
	# roll-up door with stripes + high window strip
	var dw := minf(5.0, W * 0.4)
	k.box(Vector3(-W * 0.18, 1.9, D * 0.5 + 0.08), Vector3(dw, 3.6, 0.06), CONCRETE_2)
	for s in 9:
		k.box(Vector3(-W * 0.18, 0.3 + s * 0.4, D * 0.5 + 0.12), Vector3(dw, 0.05, 0.03), CONCRETE_2.darkened(0.15))
	k.box(Vector3(-W * 0.18, 3.85, D * 0.5 + 0.14), Vector3(dw + 0.4, 0.3, 0.12), accent)
	if H > 5.0:
		wk.box(Vector3(W * 0.2, H - 1.3, D * 0.5 + 0.08), Vector3(W * 0.45, 0.8, 0.02), Color.WHITE)
	k.box(Vector3(W * 0.3, 1.2, D * 0.5 + 0.08), Vector3(1.1, 2.3, 0.06), DOOR)
	return {"sign": Vector3(W * 0.2, minf(H - 2.4, 4.6), D * 0.5 + 0.2)}

func _roof_props(k: ArtKit, W: float, D: float, H: float, rng: RandomNumberGenerator, style: String) -> void:
	var top := H + (0.55 if style == "campus" else 0.05)
	if style == "industrial":
		top = H
	var n := 1 + int(W * D / 120.0)
	for i in mini(n, 4):
		var p := Vector3(rng.randf_range(-W * 0.32, W * 0.32), top, rng.randf_range(-D * 0.32, D * 0.32))
		match rng.randi() % 3:
			0:   # AC unit
				k.box(p + Vector3(0, 0.45, 0), Vector3(1.6, 0.9, 1.2), Color(0.88, 0.9, 0.95))
				_roof_cols.append([p + Vector3(0, 0.45, 0), Vector3(1.6, 0.9, 1.2)])
				k.cyl(p + Vector3(0, 0.9, 0), 0.42, 0.04, Color(0.25, 0.27, 0.36), 10)
			1:   # vent stack
				k.cyl(p, 0.18, 0.9, Color(0.75, 0.77, 0.84), 8)
				_roof_cols.append([p + Vector3(0, 0.55, 0), Vector3(0.6, 1.1, 0.6)])
				k.cyl(p + Vector3(0, 0.9, 0), 0.3, 0.18, Color(0.75, 0.77, 0.84), 8)
				k.cyl(p + Vector3(0.7, 0, 0.3), 0.14, 0.6, Color(0.75, 0.77, 0.84), 8)
			2:   # stair bulkhead
				k.box(p + Vector3(0, 1.1, 0), Vector3(2.4, 2.2, 2.2), CONCRETE)
				_roof_cols.append([p + Vector3(0, 1.1, 0), Vector3(2.4, 2.2, 2.2)])
				k.box(p + Vector3(0, 0.95, 1.11), Vector3(0.9, 1.9, 0.04), DOOR)
	if H >= 8.0 and rng.randf() < 0.7 and style != "industrial":
		var t := Vector3(rng.randf_range(-W * 0.25, W * 0.25), top, -D * 0.25)
		for sx in [-0.9, 0.9]:
			for sz in [-0.9, 0.9]:
				k.tube(t + Vector3(sx, 0, sz), t + Vector3(sx * 0.8, 2.0, sz * 0.8), 0.07, Color(0.4, 0.35, 0.45), 5)
		k.cyl(t + Vector3(0, 2.0, 0), 1.25, 2.1, Color(0.72, 0.5, 0.38), 12)
		_roof_cols.append([t + Vector3(0, 3.0, 0), Vector3(2.5, 2.4, 2.5)])
		for sx in [-0.85, 0.85]:
			for sz in [-0.85, 0.85]:
				_roof_cols.append([t + Vector3(sx, 1.0, sz), Vector3(0.2, 2.0, 0.2)])
		for b in 3:
			k.cyl(t + Vector3(0, 2.3 + b * 0.65, 0), 1.27, 0.06, Color(0.35, 0.3, 0.4), 12, -1.0, false)
		k.cyl(t + Vector3(0, 4.1, 0), 1.35, 0.9, Color(0.42, 0.38, 0.5), 12, 0.05)
	if rng.randf() < 0.45:
		var a := Vector3(rng.randf_range(-W * 0.35, W * 0.35), top, rng.randf_range(-D * 0.35, D * 0.35))
		k.tube(a, a + Vector3(0, 3.4, 0), 0.04, Color(0.85, 0.85, 0.92), 5)
		for c in 3:
			k.tube(a + Vector3(-0.45 + c * 0.1, 2.2 + c * 0.45, 0), a + Vector3(0.45 - c * 0.1, 2.2 + c * 0.45, 0), 0.025, Color(0.85, 0.85, 0.92), 4)

# ------------------------------------------------------------------ street kit meshes
static func lamp_pole_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	k.cyl(Vector3.ZERO, 0.22, 0.35, Color(0.3, 0.25, 0.48), 8)
	k.cyl(Vector3(0, 0.35, 0), 0.09, 4.4, Color(0.3, 0.25, 0.48), 8, 0.07)
	k.tube(Vector3(0, 4.55, 0), Vector3(1.25, 4.75, 0), 0.05, Color(0.3, 0.25, 0.48), 6)
	k.box(Vector3(1.3, 4.72, 0), Vector3(0.75, 0.12, 0.32), Color(0.3, 0.25, 0.48))
	k.box(Vector3(0, 3.1, 0.1), Vector3(0.05, 1.1, 0.5), ROUTE)          # little banner
	k.box(Vector3(0, 3.1, 0.12), Vector3(0.06, 0.3, 0.5), Color.WHITE)
	return k.mesh()

static func lamp_head_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	k.box(Vector3(1.3, 4.63, 0), Vector3(0.62, 0.06, 0.26), Color.WHITE, true)
	return k.mesh()

## v6 art direction: real street-tree scale (6.5-9 m tall, canopy starts
## ~3.2 m up so people walk under it, not through it) and a lusher, rounder
## storybook canopy built from overlapping blobs in three greens.
static func tree_mesh(variant: int) -> ArrayMesh:
	var k := ArtKit.new()
	var bark := Color("#5A4636")
	var greens := [[Color("#3F7A3A"), Color("#5E9443"), Color("#2F5E3F")],
		[Color("#2A5A40"), Color("#356B4A"), Color("#244D38")],
		[Color("#58823A"), Color("#76A04A"), Color("#466E34")]]
	var g: Array = greens[variant % 3]
	if variant == 1:
		# conifer: bare lower trunk, then four stacked tiers (about 9 m)
		k.cyl(Vector3.ZERO, 0.2, 3.0, bark, 6, 0.14)
		for i in 4:
			k.cyl(Vector3(0, 2.4 + i * 1.55, 0), 2.1 - i * 0.45, 2.2, g[i % 2], 8, 0.05)
	else:
		k.cyl(Vector3.ZERO, 0.21, 3.6, bark, 6, 0.13)
		# two short limbs into the crown so it doesn't float
		k.tube(Vector3(0, 2.9, 0), Vector3(0.9, 4.1, 0.3), 0.08, bark, 5)
		k.tube(Vector3(0, 3.1, 0), Vector3(-0.8, 4.3, -0.4), 0.07, bark, 5)
		k.blob(Vector3(0, 5.0, 0), Vector3(2.2, 1.7, 2.2), g[0], 8, 5, 0.14, variant * 13 + 1)
		k.blob(Vector3(0.95, 5.9, 0.4), Vector3(1.4, 1.2, 1.4), g[1], 7, 4, 0.12, variant * 13 + 2)
		k.blob(Vector3(-0.9, 5.7, -0.5), Vector3(1.3, 1.1, 1.3), g[1].darkened(0.06), 7, 4, 0.12, variant * 13 + 3)
		k.blob(Vector3(0.1, 6.6, -0.1), Vector3(1.1, 0.9, 1.1), g[1].lightened(0.08), 6, 4, 0.1, variant * 13 + 4)
		k.blob(Vector3(0.3, 4.3, -1.0), Vector3(1.0, 0.75, 1.0), g[2], 6, 3, 0.1, variant * 13 + 5)
	k.cyl(Vector3(0, 0, 0), 0.75, 0.12, Color(0.3, 0.3, 0.32), 8)    # tree grate
	return k.mesh()

static func bench_mesh() -> ArrayMesh:
	var k := ArtKit.new()
	for sx in [-0.85, 0.85]:
		k.box(Vector3(sx, 0.22, 0), Vector3(0.08, 0.44, 0.5), Color(0.3, 0.25, 0.48))
		k.box(Vector3(sx, 0.7, -0.22), Vector3(0.08, 0.6, 0.08), Color(0.3, 0.25, 0.48))
	for i in 3:
		k.box(Vector3(0, 0.46, -0.16 + i * 0.16), Vector3(2.0, 0.05, 0.12), Color(0.35, 0.85, 0.9))
	for i in 2:
		k.box(Vector3(0, 0.75 + i * 0.2, -0.25), Vector3(2.0, 0.12, 0.04), Color(0.35, 0.85, 0.9))
	return k.mesh()

static func planter_mesh(seed: int) -> ArrayMesh:
	var k := ArtKit.new()
	k.box(Vector3(0, 0.3, 0), Vector3(1.4, 0.6, 1.4), CONCRETE)
	k.box(Vector3(0, 0.61, 0), Vector3(1.5, 0.06, 1.5), CONCRETE_2)
	k.blob(Vector3(0, 0.85, 0), Vector3(0.6, 0.45, 0.6), Color(0.34, 0.78, 0.5), 6, 3, 0.15, seed)
	k.blob(Vector3(0.3, 1.0, 0.2), Vector3(0.18, 0.18, 0.18), Color(1.0, 0.45, 0.7), 5, 3, 0.0, seed + 1)
	k.blob(Vector3(-0.25, 0.98, -0.2), Vector3(0.16, 0.16, 0.16), Color(1.0, 0.85, 0.3), 5, 3, 0.0, seed + 2)
	return k.mesh()

## A whole bus shelter as one mesh (+ glass panel in the lit kit).
func shelter(parent: Node3D, pos: Vector3, rot: float, title: String) -> void:
	var h := Node3D.new()
	h.position = pos
	h.rotation.y = rot
	parent.add_child(h)
	var k := ArtKit.new()
	var g := ArtKit.new()
	for sx in [-1.8, 1.8]:
		for sz in [-1.0, 0.8]:
			k.box(Vector3(sx, 1.3, sz), Vector3(0.1, 2.6, 0.1), Color(0.3, 0.25, 0.48))
	k.box(Vector3(0, 2.66, -0.1), Vector3(4.0, 0.14, 2.3), CONCRETE)
	k.box(Vector3(0, 2.55, 1.0), Vector3(4.0, 0.12, 0.08), ROUTE)
	k.box(Vector3(0, 0.48, -0.6), Vector3(2.8, 0.08, 0.5), Color(0.98, 0.78, 0.3))
	for sx in [-1.2, 1.2]:
		k.box(Vector3(sx, 0.22, -0.6), Vector3(0.08, 0.44, 0.4), Color(0.3, 0.25, 0.48))
	g.box(Vector3(-0.6, 1.35, -1.0), Vector3(2.4, 2.1, 0.04), Color(0.55, 0.95, 1.0))
	g.box(Vector3(1.25, 1.45, -1.0), Vector3(0.95, 1.7, 0.08), Color(1.0, 0.55, 0.8))   # ad lightbox
	k.box(Vector3(0, 0.03, 0), Vector3(4.4, 0.06, 2.8), CONCRETE_2)
	k.commit(h)
	g.commit(h, glow_mat, false)
	PosterPass.shelter_ads(h)
	tb.world.make_sign(h, title, Vector3(0, 2.95, 1.05), WorldBuilder.NEON_CYAN, 30)
	tb.world.make_sign(h, "loop every 30 min · last bus from Cafe Row 23:45", Vector3(-0.6, 2.0, -0.97), Color(1, 1, 1), 16)
	tb.world.make_sign(h, "CampusOS\nfree for students*", Vector3(1.25, 1.5, -0.95), Color(0.15, 0.1, 0.3), 16, 0.0, Color(1, 1, 1))

# ------------------------------------------------------------------ hero spots
func _inst(parent: Node3D, m: Mesh, xf: Transform3D, mat_: Material = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.material_override = mat_ if mat_ else ArtKit.vc_mat()
	mi.transform = xf
	parent.add_child(mi)
	return mi

func _lantern_mast(parent: Node3D, pos: Vector3, h := 7.5) -> void:
	var k := ArtKit.new()
	k.cyl(pos, 0.3, 0.5, Color(0.3, 0.25, 0.48), 8)
	k.cyl(pos + Vector3(0, 0.5, 0), 0.12, h, Color(0.3, 0.25, 0.48), 8, 0.09)
	k.box(pos + Vector3(0, h + 0.3, 0), Vector3(2.4, 0.1, 0.12), Color(0.3, 0.25, 0.48))
	k.box(pos + Vector3(0, h * 0.55, 0.15), Vector3(0.06, 1.6, 0.7), ROUTE)
	k.box(pos + Vector3(0, h * 0.55 - 0.2, 0.17), Vector3(0.07, 0.35, 0.7), Color.WHITE)
	k.commit(parent)
	var g := ArtKit.new()
	for sx in [-1.1, 1.1]:
		g.box(pos + Vector3(sx, h + 0.15, 0), Vector3(0.55, 0.22, 0.4), Color.WHITE, true)
	g.commit(parent, tb.mat(Color(1.0, 0.88, 0.65), 2.2), false)

## Old Mill Square: paving grid, coral border, sign gateway, lantern masts,
## benches, planters with trees, a water trough under the mill wheel.
func hero_mill_square(p: Node3D) -> void:
	var k := ArtKit.new()
	var x0 := 52.0; var x1 := 90.0; var z0 := -50.0; var z1 := -6.0
	var y := 0.056
	var line := Color(0.7, 0.68, 0.78)
	var x := x0 + 4.0
	while x < x1 - 0.5:
		k.box(Vector3(x, y, (z0 + z1) * 0.5), Vector3(0.14, 0.008, z1 - z0 - 1.2), line)
		x += 4.0
	var z := z0 + 4.0
	while z < z1 - 0.5:
		k.box(Vector3((x0 + x1) * 0.5, y, z), Vector3(x1 - x0 - 1.2, 0.008, 0.14), line)
		z += 4.0
	# coral border band + gold inner pinstripe
	for zz in [z0 + 0.35, z1 - 0.35]:
		k.box(Vector3((x0 + x1) * 0.5, y + 0.002, zz), Vector3(x1 - x0, 0.01, 0.6), ROUTE)
	for xx in [x0 + 0.35, x1 - 0.35]:
		k.box(Vector3(xx, y + 0.002, (z0 + z1) * 0.5), Vector3(0.6, 0.01, z1 - z0), ROUTE)
	for zz in [z0 + 0.9, z1 - 0.9]:
		k.box(Vector3((x0 + x1) * 0.5, y + 0.002, zz), Vector3(x1 - x0 - 1.8, 0.01, 0.1), ROUTE_GOLD)
	for xx in [x0 + 0.9, x1 - 0.9]:
		k.box(Vector3(xx, y + 0.002, (z0 + z1) * 0.5), Vector3(0.1, 0.01, z1 - z0 - 1.8), ROUTE_GOLD)
	# sign gateway behind the "MILL SQUARE" label
	for sx in [-4.8, 4.8]:
		k.box(Vector3(71 + sx, 2.1, -8.75), Vector3(0.5, 4.2, 0.5), CONCRETE)
		k.box(Vector3(71 + sx, 4.3, -8.75), Vector3(0.7, 0.2, 0.7), ROUTE)
	k.box(Vector3(71, 3.25, -8.8), Vector3(9.2, 1.7, 0.2), Color(0.24, 0.17, 0.4))
	k.box(Vector3(71, 4.12, -8.8), Vector3(9.4, 0.08, 0.26), ROUTE_GOLD)
	# water trough under the mill wheel
	k.box(Vector3(84, 0.4, -47.5), Vector3(6.5, 0.8, 1.6), CONCRETE)
	k.box(Vector3(84, 0.79, -47.5), Vector3(6.1, 0.04, 1.2), Color(0.3, 0.75, 0.95))
	k.box(Vector3(84, 2.6, -46.55), Vector3(0.5, 0.5, 0.25), Color(0.45, 0.35, 0.5))
	k.commit(p, null, false)
	var trough := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(6.5, 0.8, 1.6)
	cs.shape = bs
	trough.add_child(cs)
	trough.position = Vector3(84, 0.4, -47.5)
	p.add_child(trough)
	for mp in [Vector3(54.5, 0, -9), Vector3(87.5, 0, -9), Vector3(54.5, 0, -47.5), Vector3(87.5, 0, -40)]:
		_lantern_mast(p, mp)
	var bench := bench_mesh()
	for bp in [Vector3(53.6, 0.05, -15), Vector3(53.6, 0.05, -24), Vector3(53.6, 0.05, -42)]:
		_inst(p, bench, Transform3D(Basis(Vector3.UP, -PI / 2), bp))
	for bp in [Vector3(88.4, 0.05, -15), Vector3(88.4, 0.05, -24)]:
		_inst(p, bench, Transform3D(Basis(Vector3.UP, PI / 2), bp))
	var pl := planter_mesh(11)
	var tr := tree_mesh(0)
	for tp in [Vector3(57, 0.05, -9), Vector3(85, 0.05, -9), Vector3(57, 0.05, -47), Vector3(64, 0.05, -26)]:
		_inst(p, pl, Transform3D(Basis().scaled(Vector3(1.6, 1, 1.6)), tp))
		_inst(p, tr, Transform3D(Basis().scaled(Vector3.ONE * 0.9), tp + Vector3(0, 0.6, 0)))
	tb.tsign(p, "SKATE SPOT · be cool, share the ledges", Vector3(71, 3.0, -8.62), Color(1, 1, 1), 22, 0.0)

## Mill wheel: add a rim + hub so the spinner reads as a real wheel.
func dress_wheel(wheel: Node3D) -> void:
	var k := ArtKit.new()
	for i in 16:
		var a := TAU * i / 16.0
		var p := Vector3(cos(a) * 2.35, sin(a) * 2.35, 0)
		k.box_basis(p, Vector3(0.95, 0.22, 0.5), Color(0.95, 0.55, 0.3), Basis(Vector3.BACK, a + PI / 2))
		k.box_basis(p * 1.08, Vector3(0.12, 0.5, 0.6), Color(0.85, 0.45, 0.25), Basis(Vector3.BACK, a + PI / 2))
	k.commit(wheel)
	# the hub cylinder is upright in kit space; tip it onto the axle
	var hub := ArtKit.new()
	hub.cyl(Vector3(0, -0.45, 0), 0.45, 0.9, Color(0.45, 0.35, 0.5), 10)
	var h := hub.commit(wheel)
	h.rotation.x = PI / 2

## Harbor State College: a gate at the top of the Hill Stairs, quad paths,
## a fountain, benches, trees and banner masts.
func hero_college(p: Node3D) -> void:
	var y := 6.0
	var k := ArtKit.new()
	# gate pillars + arch beam (the stairs and both handrails pass underneath)
	for sx in [49.4, 70.6]:
		k.box(Vector3(sx, y + 0.3, -153.6), Vector3(1.9, 0.6, 1.9), CONCRETE_2)
		k.box(Vector3(sx, y + 3.4, -153.6), Vector3(1.4, 6.2, 1.4), CONCRETE)
		k.box(Vector3(sx, y + 6.6, -153.6), Vector3(1.8, 0.3, 1.8), CONCRETE)
		k.box(Vector3(sx, y + 2.6, -152.85), Vector3(0.9, 2.6, 0.06), Color(0.2, 0.62, 0.95))  # banner
		k.box(Vector3(sx, y + 2.0, -152.82), Vector3(0.9, 0.3, 0.06), ROUTE_GOLD)
	k.box(Vector3(60, y + 6.0, -153.6), Vector3(20.0, 1.3, 0.9), Color(0.24, 0.17, 0.4))
	k.box(Vector3(60, y + 6.72, -153.6), Vector3(21.6, 0.18, 1.2), CONCRETE)
	k.box(Vector3(60, y + 5.32, -153.6), Vector3(20.0, 0.1, 1.0), ROUTE_GOLD)
	# quad paths
	var pc := Color(0.93, 0.92, 0.9)
	k.box(Vector3(64, y + 0.03, -197), Vector3(3.4, 0.04, 86), pc)
	k.box(Vector3(101, y + 0.03, -200), Vector3(74, 0.04, 3.4), pc)
	k.box(Vector3(64, y + 0.035, -197), Vector3(0.12, 0.04, 86), ROUTE)
	k.box(Vector3(60, y + 0.03, -156), Vector3(18, 0.04, 5), pc)
	# fountain on the cross paths
	var fc := Vector3(64, y, -200)
	k.cyl(fc, 3.4, 0.65, CONCRETE, 16)
	k.cyl(fc + Vector3(0, 0.64, 0), 3.0, 0.03, Color(0.35, 0.8, 1.0), 16)
	k.cyl(fc, 0.45, 2.3, CONCRETE, 10)
	k.cyl(fc + Vector3(0, 2.2, 0), 0.3, 0.45, CONCRETE, 10, 1.3)
	k.blob(fc + Vector3(0, 2.95, 0), Vector3(0.6, 0.45, 0.6), Color(0.75, 0.95, 1.0), 6, 3, 0.2, 5)
	k.commit(p)
	var fb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 3.4
	cyl.height = 0.65
	cs.shape = cyl
	fb.add_child(cs)
	fb.position = fc + Vector3(0, 0.325, 0)
	p.add_child(fb)
	tb.tsign(p, "HARBOR STATE COLLEGE", Vector3(60, y + 6.05, -153.1), WorldBuilder.NEON_GOLD, 80, 0.0)
	tb.tsign(p, "(university, technically) · est. this year", Vector3(60, y + 5.55, -153.12), Color(1, 1, 1), 26, 0.0)
	tb.tsign(p, "HARBOR STATE COLLEGE", Vector3(60, y + 6.05, -154.1), WorldBuilder.NEON_GOLD, 80, 180.0)
	var bench := bench_mesh()
	for i in 4:
		var a := PI / 4 + i * PI / 2
		var bp := fc + Vector3(cos(a) * 5.2, 0.02, sin(a) * 5.2)
		_inst(p, bench, Transform3D(Basis(Vector3.UP, atan2(fc.x - bp.x, fc.z - bp.z) + PI), bp))
	var trees: Array[Transform3D] = []
	for i in 8:
		trees.append(Transform3D(Basis(Vector3.UP, i * 1.3), Vector3(68.5, y, -165 - i * 9.0)))
		trees.append(Transform3D(Basis(Vector3.UP, i * 0.7), Vector3(72 + i * 9.0, y, -204.5)))
	tb._multi(p, trees, tree_mesh(2), ArtKit.vc_mat())
	for mp in [Vector3(66.5, y, -170), Vector3(66.5, y, -230), Vector3(90, y, -197.5), Vector3(125, y, -197.5)]:
		_lantern_mast(p, mp, 5.5)
	# hedges flanking the gate
	var hk := ArtKit.new()
	for sx in [44.0, 76.0]:
		hk.box(Vector3(sx, y + 0.5, -155.5), Vector3(8.0, 1.0, 1.2), Color(0.3, 0.72, 0.45))
		hk.box(Vector3(sx, y + 0.08, -155.5), Vector3(8.3, 0.16, 1.5), CONCRETE)
	hk.commit(p)

## Cafe Row (Mara's cafe + Jules's laundromat/apartment block): trims,
## pilasters, the striped laundromat awning, a water tank, cafe planters and
## chalkboard, low-poly trees, curbs, and full facades across the street.
func hero_cafe_row(blk: Node3D) -> void:
	var w := tb.world
	var fy := WorldBuilder.FLOOR_Y
	var top := fy + 2.8
	var k := ArtKit.new()
	# laundromat/apartment block: corner pilasters, floor band, wall-top coping (front stays open)
	for sx in [-6.15, 6.15]:
		for sz in [-3.95, -14.15]:
			k.box(Vector3(sx, top * 0.5, sz), Vector3(0.45, top, 0.45), CONCRETE)
	k.box(Vector3(0, fy - 0.05, -14.15), Vector3(12.7, 0.3, 0.3), CONCRETE)
	k.box(Vector3(-6.15, fy - 0.05, -9), Vector3(0.3, 0.3, 10.2), CONCRETE)
	k.box(Vector3(0, top + 0.08, -14.1), Vector3(12.7, 0.16, 0.45), CONCRETE)
	k.box(Vector3(-6.1, top + 0.08, -9), Vector3(0.45, 0.16, 10.3), CONCRETE)
	k.box(Vector3(6.1, top + 0.08, -7.3), Vector3(0.45, 0.16, 6.7), CONCRETE)
	k.box(Vector3(0, fy + 1.12, -4.0), Vector3(12.4, 0.08, 0.38), CONCRETE)
	k.box(Vector3(0, 0.18, -14.2), Vector3(12.6, 0.36, 0.3), CONCRETE_2)
	# striped laundromat awning (cosmetic skin over the collidable one)
	for i in 12:
		var col := WorldBuilder.C_LAUNDRY if i % 2 == 0 else Color(0.98, 0.98, 1.0)
		k.box(Vector3(-3.9 + (i + 0.5) * 0.65, 3.13, -3.35), Vector3(0.65, 0.012, 1.42), col)
	k.box(Vector3(0, 2.92, -2.64), Vector3(7.8, 0.28, 0.04), WorldBuilder.C_LAUNDRY)
	# water tank on a steel frame behind the block (reads above the dollhouse walls)
	var t := Vector3(-3.2, 0, -16.4)
	for sx in [-1.1, 1.1]:
		for sz in [-1.1, 1.1]:
			k.tube(t + Vector3(sx, 0, sz), t + Vector3(sx * 0.9, top + 0.6, sz * 0.9), 0.08, Color(0.4, 0.35, 0.5), 6)
	k.box(t + Vector3(0, top + 0.65, 0), Vector3(2.8, 0.12, 2.8), Color(0.4, 0.35, 0.5))
	k.cyl(t + Vector3(0, top + 0.7, 0), 1.25, 2.3, Color(0.72, 0.5, 0.38), 12)
	for b in 3:
		k.cyl(t + Vector3(0, top + 1.0 + b * 0.7, 0), 1.27, 0.06, Color(0.35, 0.3, 0.4), 12, -1.0, false)
	k.cyl(t + Vector3(0, top + 3.0, 0), 1.35, 0.9, Color(0.42, 0.38, 0.5), 12, 0.05)
	k.tube(t + Vector3(0.5, top + 3.6, 0), t + Vector3(0.5, top + 6.0, 0), 0.04, Color(0.85, 0.85, 0.92), 5)
	k.box(t + Vector3(0.5, top + 5.5, 0), Vector3(0.9, 0.04, 0.04), Color(0.85, 0.85, 0.92))
	# Cafe Row Coffee: pilasters, coping, rooftop kit
	for sx in [10.0, 20.0]:
		for sz in [-4.0, -12.0]:
			k.box(Vector3(sx, 1.9, sz), Vector3(0.45, 3.8, 0.45), CONCRETE)
	k.box(Vector3(15, 3.97, -8), Vector3(10.9, 0.12, 8.9), CONCRETE)
	k.box(Vector3(17.8, 4.4, -10.9), Vector3(1.6, 0.9, 1.2), Color(0.88, 0.9, 0.95))
	k.cyl(Vector3(17.8, 4.85, -10.9), 0.42, 0.04, Color(0.25, 0.27, 0.36), 10)
	k.cyl(Vector3(12.0, 4.0, -11.2), 0.18, 0.9, Color(0.75, 0.77, 0.84), 8)
	# chalkboard A-frame + planters by the cafe door
	var ab := Vector3(12.4, 0, -2.4)
	k.box_basis(ab + Vector3(0, 0.55, 0.18), Vector3(0.7, 1.1, 0.05), Color(0.2, 0.2, 0.25), Basis(Vector3.RIGHT, -0.25))
	k.box_basis(ab + Vector3(0, 0.55, -0.18), Vector3(0.7, 1.1, 0.05), Color(0.2, 0.2, 0.25), Basis(Vector3.RIGHT, 0.25))
	k.commit(blk)
	# v6: the painted chalkboard (PosterPass) replaces the "TODAY mystery muffin" text
	var pl := planter_mesh(21)
	for pp in [Vector3(10.6, 0, -3.25), Vector3(19.4, 0, -3.25), Vector3(-5.4, 0, -3.25)]:
		_inst(blk, pl, Transform3D(Basis().scaled(Vector3(0.7, 0.8, 0.7)), pp))
	# Graphy 2 real branching PNW trees along Front St / Cafe Row (trunk colliders stay)
	var i := 0
	for tp in w.refs.get("block_trees", []):
		_place_real_tree(blk, i % 3, Transform3D(Basis(Vector3.UP, i * 1.7).scaled(Vector3.ONE * 0.72), tp))
		i += 1
	# Scenic PNW framing trees along the Front St / Harbor End corridor (outside traffic & skate lanes)
	var corridor_trees := [
		[0, Vector3(45.5, 0.0, -9.2), 0.78, 0.6],
		[1, Vector3(31.2, 0.0, 12.6), 0.74, 2.1],
		[2, Vector3(14.5, 0.0, 13.2), 0.70, 3.7],
		[1, Vector3(41.8, 0.0, 11.8), 0.72, 1.4],
	]
	for ct in corridor_trees:
		var cs: float = ct[2]
		_place_real_tree(blk, int(ct[0]), Transform3D(Basis(Vector3.UP, float(ct[3])).scaled(Vector3(cs, cs, cs)), ct[1]))
	# curbs along both sidewalks
	var ck := ArtKit.new()
	ck.box(Vector3(0, 0.07, 0.95), Vector3(80, 0.14, 0.2), Color(0.97, 0.97, 1.0))
	ck.box(Vector3(0, 0.07, 9.05), Vector3(80, 0.14, 0.2), Color(0.97, 0.97, 1.0))
	ck.commit(blk, null, false)
	# a real town skyline behind the block (apartments + offices on the next street)
	var back := [[Vector3(-27, 0, -31), 14.0, 12.0, 12.0, Color(0.76, 0.7, 0.96)], [Vector3(-9, 0, -33), 12.0, 12.0, 15.6, Color(0.62, 0.9, 0.8)],
		[Vector3(9, 0, -31), 14.0, 12.0, 9.8, Color(1.0, 0.8, 0.62)], [Vector3(27, 0, -32), 14.0, 14.0, 13.0, Color(0.66, 0.82, 1.0)]]
	var bi := 0
	for bk in back:
		building(blk, bk[0], bk[1], bk[2], bk[3], bk[4], "s", "block", WorldBuilder.NEON_CYAN if bi % 2 == 0 else WorldBuilder.NEON_PINK, 950 + bi)
		tb.collider(blk, Vector3(bk[1], bk[3], bk[2]), bk[0] + Vector3(0, bk[3] * 0.5, 0))
		bi += 1
	# detailed facades across the street (old boxes keep their collision + signs)
	var n := 0
	for f in w.refs.get("across_fronts", []):
		var pos: Vector3 = f[0]
		var size: Vector3 = f[1]
		var face := "n" if pos.z > 0 else "s"
		var across_opts := {"sign_y": size.y - 0.8}
		if n == 0:
			across_opts["interior"] = "arcade"
		elif n == 1:
			across_opts["interior"] = "noodle"
		building(blk, pos, size.x, size.z, size.y, f[2], face, "shop", f[4], 900 + n, "", across_opts)
		n += 1

const REAL_TREE_GLBS := [
	"res://assets/skatepark/foliage/douglas_fir.glb",
	"res://assets/skatepark/foliage/blossom_alder.glb",
	"res://assets/skatepark/foliage/coastal_maple.glb",
]
static var _real_tree_cache: Dictionary = {}

func _place_real_tree(parent: Node3D, variant: int, xf: Transform3D) -> void:
	var gpath: String = REAL_TREE_GLBS[posmod(variant, REAL_TREE_GLBS.size())]
	if not _real_tree_cache.has(gpath) and ResourceLoader.exists(gpath):
		_real_tree_cache[gpath] = ResourceLoader.load(gpath)
	var ps := _real_tree_cache.get(gpath, null) as PackedScene
	if ps == null:
		_inst(parent, tree_mesh(variant % 3 if variant % 3 != 1 else 0), xf)
		return
	var n := ps.instantiate() as Node3D
	if n == null:
		return
	n.transform = xf
	var stack: Array[Node] = [n]
	while not stack.is_empty():
		var cur: Node = stack.pop_back()
		if cur is MeshInstance3D:
			var mi := cur as MeshInstance3D
			if mi.mesh != null:
				for s_idx in mi.mesh.get_surface_count():
					var smat := mi.mesh.surface_get_material(s_idx) as BaseMaterial3D
					if smat != null:
						var rn := smat.resource_name.to_lower()
						if rn.contains("needle") or rn.contains("leav") or rn.contains("foliage") or rn.contains("blossom"):
							smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
							smat.alpha_scissor_threshold = 0.45
							smat.cull_mode = BaseMaterial3D.CULL_DISABLED
		for ch in cur.get_children():
			stack.append(ch)
	parent.add_child(n)
