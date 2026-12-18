class_name PersonModel
extends Node3D
## Stylized low-poly character rig built in code (Bully-ish: big head, chunky
## shoes). Two-segment arms and legs (elbows, knees), hands, a face that blinks,
## hair styles and outfits. Call animate(delta, speed) every frame.

var body_color := Color(0.5, 0.3, 0.9)
var accent := Color(0.2, 0.95, 1.0)
var skin := Color(0.85, 0.62, 0.45)
var hair := Color(0.15, 0.1, 0.1)
var pants := Color(0.2, 0.22, 0.35)
var shoes := Color(1, 1, 1)
var display_name := ""
var hat := false
var hair_style := "short"     # short | bun | spiky | long | buzz
var outfit := "hoodie"        # hoodie | apron | tracksuit | jacket | tee
var accessory := ""           # headphones | glasses | ""
var height := 1.0

var sitting := false
var carry := false
var talking := false
var mood := 0.0               # -1 grumpy .. 1 grin
# v10 movement pass: the 3D HeroModel fills these; the low-poly model keeps the defaults
var loco := "idle_relaxed"     # current loop
var shot := ""                 # one-shot clip playing ("" = none)
var root_pos := Vector3.ZERO   # root motion this frame (model space, m)
var root_yaw := 0.0            # root-motion yaw this frame (radians)
var costume := ""              # Jules's event costume ("" | zeus | knight | scifi)
var gait_hint := ""            # the player's gait (walk | jog | sprint); "" = pick by speed (NPCs)

var _t := 0.0
var _blink := 2.0
var _torso: Node3D
var _hips: Node3D
var _head: Node3D
var _eyes: Array[Node3D] = []
var _mouth: MeshInstance3D
var _arm := {}   # "l"/"r" -> [shoulder, elbow]
var _leg := {}   # "l"/"r" -> [hip, knee]
var _name_label: Label3D

static var _mat_cache := {}

## v6: make a person from a look dict. A look with "hero": "jules"/"mara" gets the
## detailed 3D model when the quality setting allows it (HeroModel.allowed()).
static func create(look: Dictionary) -> PersonModel:
	var pm: PersonModel
	if look.has("hero") and HeroModel.allowed() and (look["hero"] != "theo" or HeroModel.theo_enabled()):
		var hm := HeroModel.new()
		hm.hero = look["hero"]
		pm = hm
	else:
		pm = PersonModel.new()
	for k in look:
		if k != "hero":
			pm.set(k, look[k])
	return pm

static func m(c: Color, emit := 0.0) -> StandardMaterial3D:
	var key := "%s|%s" % [c.to_html(), emit]
	if _mat_cache.has(key):
		return _mat_cache[key]
	var mm := StandardMaterial3D.new()
	mm.albedo_color = c
	# soft shading + a rim light so characters read against bright walls
	mm.roughness = 0.62
	mm.rim_enabled = true
	mm.rim = 0.35
	mm.rim_tint = 0.6
	if emit > 0.0:
		mm.emission_enabled = true
		mm.emission = c
		mm.emission_energy_multiplier = emit
	_mat_cache[key] = mm
	return mm

func _mi(parent: Node3D, mesh: Mesh, pos: Vector3, c: Color, emit := 0.0, scl := Vector3.ONE, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m(c, emit)
	mi.position = pos
	mi.scale = scl
	mi.rotation_degrees = rot
	parent.add_child(mi)
	return mi

static var _mesh_cache := {}

## v4 art pass: faceted low-poly limbs/torso instead of smooth capsules
## (same sizes, so the rig and animations are unchanged).
static func cap(r: float, h: float) -> Mesh:
	var hh := maxf(h, r * 2.0)
	var key := "c%.3f|%.3f" % [r, hh]
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var k := ArtKit.new()
	var y0 := -hh * 0.5
	var e := minf(r * 0.7, hh * 0.3)
	k.cyl(Vector3(0, y0, 0), r * 0.45, e, Color.WHITE, 7, r, false)
	k.cyl(Vector3(0, y0 + e, 0), r, hh - e * 2.0, Color.WHITE, 7, r * 0.94, false)
	k.cyl(Vector3(0, hh * 0.5 - e, 0), r * 0.94, e, Color.WHITE, 7, r * 0.45)
	var mesh := k.mesh()
	_mesh_cache[key] = mesh
	return mesh

static func sph(r: float) -> Mesh:
	var key := "s%.3f" % r
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var k := ArtKit.new()
	k.blob(Vector3.ZERO, Vector3.ONE * r, Color.WHITE, 9, 6, 0.0, 1)
	var mesh := k.mesh()
	_mesh_cache[key] = mesh
	return mesh

static func bx(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = s
	return b

## v5: grounded, stylized-realistic build (≈1.75 m, real head-to-body ratio
## with a slightly larger manhwa-style head and eyes). Each bone's pieces are
## merged into ONE vertex-coloured mesh (≈14 draws per person instead of ~45),
## so a street full of people stays cheap. Rig node names/positions that the
## animations use (_hips 0.92, _torso, _head, arms, legs) are unchanged.

static func vcm() -> Material:
	var key := "__vc_person"
	if _mat_cache.has(key):
		return _mat_cache[key]
	var mm := TexGen.make("plaster", Color.WHITE, true, 0.6, true)
	mm.set_shader_parameter("normal_strength", 0.35)
	mm.set_shader_parameter("roughness_mul", 0.8)
	mm.set_shader_parameter("rim_amount", 0.25)
	_mat_cache[key] = mm
	return mm

func _commit(k: ArtKit, parent: Node3D) -> MeshInstance3D:
	if k.is_empty():
		return null
	var mi := k.commit(parent, vcm(), true)
	return mi

func _limb(parent: Node3D, pos: Vector3, upper: float, lower: float, r: float, c_up: Color, c_low: Color, tip_kind: String, tip_c: Color, split_low := -1.0, c_low2 := Color.BLACK, split_up := -1.0, c_up2 := Color.BLACK) -> Array:
	var a := Node3D.new()
	a.position = pos
	parent.add_child(a)
	var ka := ArtKit.new()
	if split_up > 0.0:      # e.g. short sleeve: cloth on top, skin below
		ka.tube(Vector3(0, r * 0.3, 0), Vector3(0, -upper * split_up, 0), r * 1.18, c_up, 7)
		ka.tube(Vector3(0, -upper * split_up, 0), Vector3(0, -upper, 0), r * 0.92, c_up2, 7)
	else:
		ka.tube(Vector3(0, r * 0.3, 0), Vector3(0, -upper, 0), r, c_up, 7)
	ka.blob(Vector3(0, 0, 0), Vector3.ONE * r * 1.05, c_up, 7, 4)
	_commit(ka, a)
	var b := Node3D.new()
	b.position = Vector3(0, -upper, 0)
	a.add_child(b)
	var kb := ArtKit.new()
	var r2 := r * 0.86
	kb.blob(Vector3.ZERO, Vector3.ONE * r * 0.95, c_up2 if split_up > 0.0 else c_up, 7, 4)
	if split_low > 0.0:     # e.g. knee socks / rolled cuff
		kb.tube(Vector3.ZERO, Vector3(0, -lower * split_low, 0), r2, c_low, 7)
		kb.tube(Vector3(0, -lower * split_low, 0), Vector3(0, -lower, 0), r2 * 0.95, c_low2, 7)
	else:
		kb.tube(Vector3.ZERO, Vector3(0, -lower, 0), r2, c_low, 7)
	match tip_kind:
		"hand":
			kb.blob(Vector3(0, -lower - 0.045, 0.005), Vector3(0.038, 0.05, 0.022), tip_c, 7, 4)
			kb.blob(Vector3(0.0, -lower - 0.03, 0.03), Vector3(0.014, 0.03, 0.014), tip_c, 5, 3)   # thumb
		"shoe":
			var sole := Color(0.95, 0.94, 0.9)
			kb.box(Vector3(0, -lower - 0.055, 0.045), Vector3(0.105, 0.035, 0.27), sole)
			kb.blob(Vector3(0, -lower - 0.015, 0.06), Vector3(0.055, 0.045, 0.125), tip_c, 8, 4)
			kb.blob(Vector3(0, -lower - 0.005, -0.005), Vector3(0.05, 0.05, 0.06), tip_c, 7, 3)
			kb.box(Vector3(0, -lower + 0.005, 0.1), Vector3(0.05, 0.012, 0.08), accent.lerp(Color.WHITE, 0.4))  # laces
	_commit(kb, b)
	return [a, b]

var shirt := Color(0.93, 0.93, 0.95)   # collar / shirt under blazers & vests
var bottom := "pants"                  # pants | skirt | shorts
var backpack := false
var eye_color := Color(0.25, 0.18, 0.12)
var brow := "flat"                     # flat | arched | angry
var socks := Color(0.15, 0.15, 0.2)

func build() -> PersonModel:
	scale = Vector3.ONE * height
	# v5: a little less candy-bright so people sit in the grounded town (accents keep popping)
	body_color = TownArt.mute(body_color, 0.22)
	pants = TownArt.mute(pants, 0.15)
	var top_c := body_color
	var long_sleeve := outfit in ["hoodie", "jacket", "tracksuit", "blazer", "coat"]
	# ---- hips: pelvis + belt + skirt / shorts / coat hem / apron
	_hips = Node3D.new()
	_hips.position.y = 0.92
	add_child(_hips)
	var kh := ArtKit.new()
	kh.blob(Vector3(0, 0.0, 0), Vector3(0.17, 0.12, 0.115), pants, 8, 4)
	if bottom != "skirt" and outfit != "coat":
		kh.box(Vector3(0, 0.08, 0), Vector3(0.33, 0.045, 0.22), Color(0.12, 0.1, 0.12))       # belt
		kh.box(Vector3(0, 0.08, 0.112), Vector3(0.05, 0.035, 0.01), Color(0.75, 0.72, 0.6))  # buckle
	if bottom == "skirt":
		kh.cyl(Vector3(0, -0.3, 0), 0.25, 0.4, pants, 10, 0.17, true)
		kh.cyl(Vector3(0, -0.3, 0), 0.252, 0.025, accent.darkened(0.2), 10, 0.25, false)   # hem stripe
	if outfit == "coat":
		kh.cyl(Vector3(0, -0.5, 0), 0.24, 0.6, top_c, 10, 0.19, false)
	if outfit == "apron":
		kh.box(Vector3(0, -0.2, 0.125), Vector3(0.34, 0.42, 0.015), accent)
	_commit(kh, _hips)
	# ---- torso: tapered chest, shoulders, neck + outfit details
	_torso = Node3D.new()
	_torso.position.y = 0.1
	_hips.add_child(_torso)
	var kt := ArtKit.new()
	kt.xf = Transform3D(Basis.from_scale(Vector3(1.08, 1, 0.64)), Vector3.ZERO)
	kt.cyl(Vector3(0, -0.02, 0), 0.155, 0.44, top_c, 9, 0.2, false)
	kt.xf = Transform3D.IDENTITY
	kt.blob(Vector3(0, 0.42, 0), Vector3(0.235, 0.075, 0.125), top_c, 9, 4)                # shoulders
	kt.tube(Vector3(0, 0.42, 0), Vector3(0, 0.57, 0.005), 0.048, skin, 7)                  # neck
	var front := 0.122
	match outfit:
		"hoodie":
			kt.blob(Vector3(0, 0.47, -0.07), Vector3(0.16, 0.075, 0.09), top_c.darkened(0.12), 8, 4)   # hood
			kt.box(Vector3(0, 0.1, front), Vector3(0.21, 0.1, 0.02), top_c.darkened(0.15))            # pocket
			for sx in [-0.035, 0.035]:
				kt.tube(Vector3(sx, 0.42, front + 0.01), Vector3(sx, 0.3, front + 0.012), 0.006, accent, 4)  # strings
			kt.box(Vector3(0, 0.3, front - 0.005), Vector3(0.36, 0.022, 0.02), accent)               # chest stripe
		"jacket":
			kt.box(Vector3(0, 0.2, front + 0.004), Vector3(0.012, 0.42, 0.012), Color(0.8, 0.8, 0.85))   # zip
			kt.blob(Vector3(0, 0.45, 0.0), Vector3(0.13, 0.05, 0.12), accent, 8, 3)                      # collar
			kt.box(Vector3(0, -0.01, 0), Vector3(0.36, 0.05, 0.25), top_c.darkened(0.2))               # waistband
			kt.box(Vector3(-0.1, 0.32, front), Vector3(0.07, 0.04, 0.012), accent)                      # patch
		"tracksuit":
			for sx in [-0.17, 0.17]:
				kt.box(Vector3(sx, 0.22, 0), Vector3(0.025, 0.44, 0.24), accent)
			kt.box(Vector3(0, 0.25, front + 0.004), Vector3(0.012, 0.36, 0.012), accent)
			kt.blob(Vector3(0, 0.45, 0.0), Vector3(0.12, 0.05, 0.11), top_c, 8, 3)
		"blazer":
			kt.box(Vector3(0, 0.3, front - 0.01), Vector3(0.1, 0.24, 0.02), shirt)                     # shirt V
			kt.box(Vector3(0, 0.25, front + 0.004), Vector3(0.035, 0.2, 0.01), accent)                 # tie
			kt.box_basis(Vector3(-0.06, 0.33, front + 0.006), Vector3(0.05, 0.22, 0.012), top_c.darkened(0.18), Basis(Vector3.BACK, 0.35))   # lapels
			kt.box_basis(Vector3(0.06, 0.33, front + 0.006), Vector3(0.05, 0.22, 0.012), top_c.darkened(0.18), Basis(Vector3.BACK, -0.35))
			kt.box(Vector3(-0.1, 0.3, front + 0.003), Vector3(0.06, 0.06, 0.01), accent.lerp(Color(1, 0.85, 0.4), 0.5))  # crest
			for by in [0.06, 0.14]:
				kt.box(Vector3(0.0, by, front + 0.004), Vector3(0.018, 0.018, 0.01), Color(0.85, 0.75, 0.5))
		"vest":
			kt.blob(Vector3(0, 0.45, 0.02), Vector3(0.12, 0.04, 0.11), shirt, 8, 3)                    # collar
			kt.box(Vector3(0, 0.32, front - 0.004), Vector3(0.08, 0.16, 0.02), shirt)
			kt.box(Vector3(0, 0.0, 0), Vector3(0.35, 0.05, 0.25), top_c.darkened(0.15))               # ribbing
			kt.box(Vector3(0, 0.24, front + 0.002), Vector3(0.3, 0.02, 0.01), accent)                  # argyle-ish band
		"tee":
			kt.box(Vector3(0, 0.25, front + 0.002), Vector3(0.14, 0.12, 0.01), accent)                # print
			kt.box(Vector3(0, 0.27, front + 0.006), Vector3(0.07, 0.05, 0.01), accent.lerp(Color.WHITE, 0.6))
		"apron":
			kt.box(Vector3(0, 0.15, front + 0.004), Vector3(0.3, 0.34, 0.012), accent)
			for sx in [-0.11, 0.11]:
				kt.tube(Vector3(sx, 0.31, front), Vector3(sx * 0.6, 0.46, 0.0), 0.012, accent, 4)
			kt.box(Vector3(0.07, 0.25, front + 0.012), Vector3(0.08, 0.035, 0.005), Color(1, 1, 1))  # name tag
		"coat":
			kt.box(Vector3(0, 0.2, front + 0.004), Vector3(0.02, 0.44, 0.012), top_c.darkened(0.25))
			kt.blob(Vector3(0, 0.46, 0.0), Vector3(0.16, 0.06, 0.13), top_c.darkened(0.1), 8, 3)
			kt.box(Vector3(0, 0.02, 0), Vector3(0.36, 0.045, 0.26), top_c.darkened(0.3))              # belt
	if backpack:
		var bc := accent.darkened(0.35).lerp(Color(0.2, 0.22, 0.28), 0.4)
		kt.box(Vector3(0, 0.22, -0.16), Vector3(0.27, 0.33, 0.12), bc)
		kt.box(Vector3(0, 0.12, -0.225), Vector3(0.2, 0.12, 0.03), bc.darkened(0.2))        # front pocket
		kt.box(Vector3(0, 0.38, -0.2), Vector3(0.2, 0.02, 0.02), accent)                     # zip pull strip
		for sx in [-0.09, 0.09]:
			kt.tube(Vector3(sx, 0.43, -0.1), Vector3(sx, 0.43, 0.08), 0.016, bc.darkened(0.3), 4)
			kt.tube(Vector3(sx, 0.43, 0.09), Vector3(sx * 1.1, 0.12, front + 0.005), 0.014, bc.darkened(0.3), 4)
	_commit(kt, _torso)
	# ---- head (skull node in the old 0.3-radius units, scaled down to a real head)
	_head = Node3D.new()
	_head.position = Vector3(0, 0.56, 0)
	_torso.add_child(_head)
	var sk := Node3D.new()
	sk.position = Vector3(0, 0.12, 0.01)
	sk.scale = Vector3.ONE * 0.44
	_head.add_child(sk)
	var kk := ArtKit.new()
	kk.blob(Vector3(0, 0.02, 0), Vector3(0.27, 0.31, 0.285), skin, 10, 6)
	kk.blob(Vector3(0, -0.13, 0.04), Vector3(0.19, 0.16, 0.21), skin, 9, 5)                # jaw / chin
	kk.blob(Vector3(0, -0.03, 0.27), Vector3(0.038, 0.06, 0.05), skin.darkened(0.07), 6, 3) # nose
	for sx in [-1.0, 1.0]:
		kk.blob(Vector3(sx * 0.27, -0.01, 0.0), Vector3(0.04, 0.075, 0.055), skin.darkened(0.04), 6, 3)  # ears
		var tilt := {"flat": 0.0, "arched": 0.18, "angry": -0.3}.get(brow, 0.0) as float
		kk.box_basis(Vector3(sx * 0.105, 0.135, 0.255), Vector3(0.13, 0.026, 0.03), hair.darkened(0.25), Basis(Vector3.BACK, -sx * tilt))
		kk.blob(Vector3(sx * 0.15, -0.07, 0.22), Vector3(0.05, 0.03, 0.02), skin.lerp(Color(0.95, 0.45, 0.45), 0.25), 6, 3)  # cheeks
	_hair(kk)
	if hat:
		kk.blob(Vector3(0, 0.15, -0.02), Vector3(0.3, 0.19, 0.31), accent.darkened(0.15), 10, 5)
		kk.box(Vector3(0, 0.13, 0.3), Vector3(0.38, 0.03, 0.26), accent.darkened(0.35))
		kk.box(Vector3(0, 0.3, -0.05), Vector3(0.06, 0.03, 0.06), accent.darkened(0.35))
	match accessory:
		"headphones":
			kk.box(Vector3(0, 0.33, 0), Vector3(0.62, 0.04, 0.07), Color(0.15, 0.15, 0.2))
			for sx in [-0.29, 0.29]:
				kk.blob(Vector3(sx, 0.0, 0), Vector3(0.06, 0.1, 0.1), accent.darkened(0.2), 8, 4)
		"glasses":
			for ex in [-0.11, 0.11]:
				kk.box(Vector3(ex, 0.085, 0.29), Vector3(0.16, 0.018, 0.015), Color(0.1, 0.1, 0.12))
				kk.box(Vector3(ex, -0.01, 0.29), Vector3(0.16, 0.014, 0.015), Color(0.1, 0.1, 0.12))
				kk.box(Vector3(ex + signf(ex) * 0.075, 0.035, 0.29), Vector3(0.014, 0.1, 0.015), Color(0.1, 0.1, 0.12))
			kk.box(Vector3(0, 0.06, 0.295), Vector3(0.05, 0.014, 0.015), Color(0.1, 0.1, 0.12))
	_commit(kk, sk)
	_eyes.clear()
	for ex in [-0.105, 0.105]:
		var e := Node3D.new()
		e.position = Vector3(ex, 0.035, 0.245)
		sk.add_child(e)
		var ke := ArtKit.new()
		ke.blob(Vector3.ZERO, Vector3(0.068, 0.052, 0.03), Color(0.97, 0.96, 0.95), 8, 4)
		ke.blob(Vector3(0, -0.004, 0.02), Vector3(0.036, 0.042, 0.014), eye_color, 8, 4)
		ke.blob(Vector3(0, -0.004, 0.03), Vector3(0.018, 0.022, 0.008), Color(0.03, 0.03, 0.05), 6, 3)
		ke.blob(Vector3(0.014 * signf(ex), 0.014, 0.036), Vector3(0.009, 0.009, 0.004), Color(1, 1, 1), 5, 3)
		ke.box(Vector3(0, 0.05, 0.02), Vector3(0.15, 0.016, 0.02), Color(0.06, 0.05, 0.07))    # upper lash line
		_commit(ke, e)
		_eyes.append(e)
	var km := ArtKit.new()
	km.box(Vector3.ZERO, Vector3(0.1, 0.02, 0.02), Color(0.5, 0.22, 0.22))
	_mouth = _commit(km, sk)
	_mouth.position = Vector3(0, -0.155, 0.255)
	# ---- limbs
	var sleeve_low := top_c if long_sleeve else (shirt if outfit == "vest" else skin)
	var sleeve_up := top_c if outfit != "vest" else shirt
	var short := outfit in ["tee", "apron"]
	for side in [["l", -1.0], ["r", 1.0]]:
		var sx: float = side[1]
		if short:
			_arm[side[0]] = _limb(_torso, Vector3(sx * 0.215, 0.42, 0), 0.28, 0.25, 0.042, sleeve_up, skin, "hand", skin, -1.0, Color.BLACK, 0.55, skin)
		else:
			_arm[side[0]] = _limb(_torso, Vector3(sx * 0.215, 0.42, 0), 0.28, 0.25, 0.042, sleeve_up, sleeve_low, "hand", skin, 0.86, sleeve_low.darkened(0.15))
		match bottom:
			"skirt":
				_leg[side[0]] = _limb(_hips, Vector3(sx * 0.085, -0.02, 0), 0.43, 0.41, 0.062, skin, skin, "shoe", shoes, 0.25, socks)
			"shorts":
				_leg[side[0]] = _limb(_hips, Vector3(sx * 0.085, -0.02, 0), 0.43, 0.41, 0.062, pants, skin, "shoe", shoes, 0.7, socks, 0.55, skin)
			_:
				_leg[side[0]] = _limb(_hips, Vector3(sx * 0.085, -0.02, 0), 0.43, 0.41, 0.064, pants, pants, "shoe", shoes, 0.9, pants.darkened(0.12))
	if display_name != "":
		_name_label = Label3D.new()
		_name_label.text = display_name
		_name_label.font_size = 40
		_name_label.pixel_size = 0.0055
		_name_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_name_label.position = Vector3(0, 2.05, 0)
		_name_label.modulate = accent
		_name_label.outline_size = 10
		_name_label.outline_modulate = Color(0.1, 0.05, 0.2)
		_name_label.visibility_range_end = 45.0
		_name_label.add_to_group("float_label")     # looks pass: HudClean shows it only when looked at
		add_child(_name_label)
	return self

## Hair shapes, in skull units (head radius ≈ 0.3).
func _hair(k: ArtKit) -> void:
	var hc := hair
	var cap := func(lift := 0.0) -> void:
		k.blob(Vector3(0, 0.1 + lift, -0.03), Vector3(0.3, 0.25, 0.315), hc, 10, 5)
	match hair_style:
		"buzz":
			k.blob(Vector3(0, 0.07, -0.02), Vector3(0.285, 0.26, 0.3), hc, 10, 5)
		"short":
			cap.call()
			k.blob(Vector3(0.02, 0.22, 0.17), Vector3(0.24, 0.08, 0.11), hc, 8, 4, 0.02, 3)   # fringe
		"bun":
			cap.call()
			k.blob(Vector3(0, 0.36, -0.14), Vector3.ONE * 0.12, hc, 8, 5)
			k.blob(Vector3(0, 0.28, -0.12), Vector3(0.07, 0.03, 0.07), accent, 6, 3)          # scrunchie
		"long":
			cap.call(0.01)
			k.box(Vector3(0, -0.18, -0.2), Vector3(0.56, 0.55, 0.13), hc)
			for sx in [-0.26, 0.26]:
				k.box(Vector3(sx, -0.12, 0.02), Vector3(0.07, 0.45, 0.22), hc)
		"bob":
			cap.call(0.01)
			for sx in [-0.26, 0.26]:
				k.blob(Vector3(sx, -0.06, -0.02), Vector3(0.08, 0.22, 0.22), hc, 8, 4)
			k.blob(Vector3(0, -0.04, -0.17), Vector3(0.28, 0.24, 0.16), hc, 8, 4)
			k.blob(Vector3(0, 0.2, 0.19), Vector3(0.25, 0.08, 0.09), hc, 8, 4)                  # bangs
		"ponytail":
			cap.call()
			k.tube(Vector3(0, 0.16, -0.28), Vector3(0, -0.28, -0.4), 0.07, hc, 7)
			k.blob(Vector3(0, 0.16, -0.29), Vector3(0.06, 0.06, 0.05), accent, 6, 3)
		"twin":
			cap.call()
			for sx in [-0.27, 0.27]:
				k.tube(Vector3(sx, 0.12, -0.12), Vector3(sx * 1.3, -0.35, -0.12), 0.065, hc, 7)
				k.blob(Vector3(sx, 0.12, -0.12), Vector3.ONE * 0.05, accent, 6, 3)
		"curly":
			for i in 11:
				var a := float(i) / 11.0 * TAU
				k.blob(Vector3(cos(a) * 0.22, 0.17 + sin(a * 2.0) * 0.04, sin(a) * 0.2 - 0.05), Vector3.ONE * 0.13, hc, 7, 4, 0.02, i)
			k.blob(Vector3(0, 0.3, -0.04), Vector3(0.22, 0.12, 0.22), hc, 8, 4, 0.02, 5)
		"undercut":
			k.blob(Vector3(0, 0.05, -0.02), Vector3(0.285, 0.24, 0.3), hc.darkened(0.25), 10, 5)
			k.blob(Vector3(0.04, 0.27, 0.02), Vector3(0.24, 0.1, 0.3), hc, 8, 4)
			k.blob(Vector3(0.14, 0.24, 0.22), Vector3(0.14, 0.07, 0.1), hc, 6, 3)
		"swept":
			cap.call(0.01)
			k.box_basis(Vector3(0.05, 0.25, 0.18), Vector3(0.5, 0.08, 0.14), hc, Basis(Vector3.BACK, -0.25))
		"spiky":
			cap.call()
			for i in 7:
				var a := -0.6 + i * 0.2
				var base := Vector3(a * 0.4, 0.28, -0.02 + absf(a) * -0.05)
				k.xf = Transform3D(Basis(Vector3.BACK, -a * 0.9) * Basis(Vector3.RIGHT, -0.35), base)
				k.cyl(Vector3.ZERO, 0.07, 0.2, hc, 5, 0.0, false)
				k.xf = Transform3D.IDENTITY
		_:
			cap.call()

func set_label(text: String) -> void:
	if _name_label:
		_name_label.text = text

func _pose_leg(side: String, hip: float, knee: float) -> void:
	_leg[side][0].rotation.x = lerp_angle(_leg[side][0].rotation.x, hip, 0.35)
	_leg[side][1].rotation.x = lerp_angle(_leg[side][1].rotation.x, knee, 0.35)

func _pose_arm(side: String, sh: float, el: float, out := 0.0) -> void:
	_arm[side][0].rotation.x = lerp_angle(_arm[side][0].rotation.x, sh, 0.35)
	_arm[side][0].rotation.z = lerp_angle(_arm[side][0].rotation.z, out, 0.35)
	_arm[side][1].rotation.x = lerp_angle(_arm[side][1].rotation.x, el, 0.35)

## v6 step 5: named gestures from the gesture wheel (Thumbs Up, Point & Laugh, ...).
const GESTURE_TIME := 1.8
var gesture_name := ""
var gesture_t := 0.0

func play_gesture(n: String) -> void:
	gesture_name = n
	gesture_t = 0.0

## 0 -> 1 -> 0 over GESTURE_TIME (quick rise, hold, ease out)
func gesture_env() -> float:
	if gesture_name == "":
		return 0.0
	return smoothstep(0.0, 0.25, gesture_t) * (1.0 - smoothstep(GESTURE_TIME - 0.45, GESTURE_TIME, gesture_t))

func _gesture_tick(delta: float) -> void:
	if gesture_name == "":
		return
	gesture_t += delta
	var e := gesture_env()
	match gesture_name:
		"Thumbs Up":
			_pose_arm("r", -1.2 * e, -1.3 * e)
		"Point & Laugh":
			_pose_arm("r", -1.5 * e, -0.05)
			_torso.rotation.x = -0.12 * e + sin(gesture_t * 22.0) * 0.04 * e
			mood = 1.0
		"Victory Pose":
			_pose_arm("l", -2.8 * e, -0.3 * e, 0.3 * e)
			_pose_arm("r", -2.8 * e, -0.3 * e, -0.3 * e)
			mood = 1.0
		"Heroic Salute":
			_pose_arm("r", -1.4 * e, -2.2 * e, -0.5 * e)
			_torso.rotation.x = -0.08 * e
		"Dramatic Bow":
			_torso.rotation.x = 0.75 * e
			_pose_arm("r", -0.9 * e, -0.6 * e)
			_pose_arm("l", 0.6 * e, -0.1)
		"Shrug":
			_pose_arm("l", -0.3 * e, -1.3 * e, 0.5 * e)
			_pose_arm("r", -0.3 * e, -1.3 * e, -0.5 * e)
		"Fart":
			_torso.rotation.x = 0.25 * e
			_hips.position.y -= 0.05 * e
	if gesture_t >= GESTURE_TIME:
		gesture_name = ""
		mood = 0.0

func animate(delta: float, speed: float) -> void:
	_animate_body(delta, speed)
	_gesture_tick(delta)

func _animate_body(delta: float, speed: float) -> void:
	# blink + mouth
	_blink -= delta
	var eye_y := 1.0
	if _blink < 0.12:
		eye_y = 0.15
	if _blink < 0.0:
		_blink = randf_range(2.0, 4.5)
	for e in _eyes:
		e.scale.y = eye_y
	_mouth.scale = Vector3(1.0 + 0.3 * mood, 1.0 + (absf(sin(_t * 9.0)) * 3.0 if talking else 0.0), 1)
	if sitting:
		_hips.position.y = lerpf(_hips.position.y, 0.52, 0.3)
		for s in ["l", "r"]:
			_pose_leg(s, -1.5, 1.45)
		_pose_arm("l", -0.5, -0.6, 0.15)
		_pose_arm("r", -0.5, -0.6, -0.15)
		_torso.rotation.x = lerpf(_torso.rotation.x, -0.08, 0.2)
		_t += delta * 2.0
		_head.rotation.y = sin(_t * 0.4) * 0.25
		return
	_hips.position.y = lerpf(_hips.position.y, 0.92, 0.3)
	if speed > 0.1:
		var run := clampf((speed - 3.5) / 3.0, 0.0, 1.0)
		_t += delta * (6.0 + speed * 1.3)
		var A := lerpf(0.55, 0.9, run)
		var s := sin(_t)
		_pose_leg("l", -A * s, 0.25 + maxf(0.0, cos(_t)) * (0.9 + run * 0.6))
		_pose_leg("r", A * s, 0.25 + maxf(0.0, -cos(_t)) * (0.9 + run * 0.6))
		if carry:
			_pose_arm("l", -1.3, -0.4)
			_pose_arm("r", -1.3, -0.4)
		else:
			_pose_arm("l", A * 0.8 * s, -0.4 - run * 0.9)
			_pose_arm("r", -A * 0.8 * s, -0.4 - run * 0.9)
		_hips.position.y = 0.92 - 0.04 + absf(cos(_t)) * (0.06 + run * 0.06)
		_torso.rotation.x = lerpf(_torso.rotation.x, 0.08 + run * 0.15, 0.2)
		_torso.rotation.y = sin(_t) * 0.12
		_head.rotation.y = lerpf(_head.rotation.y, 0.0, 0.2)
	else:
		_t += delta * 1.6
		var breathe := sin(_t * 1.3)
		for s2 in ["l", "r"]:
			_pose_leg(s2, 0.0, 0.05)
		if carry:
			_pose_arm("l", -1.3, -0.4)
			_pose_arm("r", -1.3, -0.4)
		else:
			_pose_arm("l", 0.05 + breathe * 0.03, -0.25, 0.08)
			_pose_arm("r", 0.05 + breathe * 0.03, -0.25, -0.08)
		_torso.rotation.x = lerpf(_torso.rotation.x, breathe * 0.02, 0.2)
		_torso.rotation.y = lerpf(_torso.rotation.y, 0.0, 0.2)
		_head.rotation.y = sin(_t * 0.35) * 0.3
		_head.rotation.x = sin(_t * 5.0) * 0.08 if talking else 0.0

## Skateboard stance (sideways on the board). crouch 0..1, lean -1..1,
## push 0..1 = back-foot kick phase (0 = not pushing).
func skate_pose(delta: float, crouch: float, lean: float, push: float, husky_pose: Dictionary = {}) -> void:
	_t += delta * 2.0
	var eff_crouch := float(husky_pose.get("crouch", crouch)) if not husky_pose.is_empty() else crouch
	var hip_drop := float(husky_pose.get("hip_drop", 0.28 * eff_crouch)) if not husky_pose.is_empty() else 0.28 * crouch
	var arm_spread := float(husky_pose.get("arm_spread", 0.9)) if not husky_pose.is_empty() else 0.9
	var torso_yaw := float(husky_pose.get("torso_yaw", -0.45)) if not husky_pose.is_empty() else -0.45
	var torso_roll := float(husky_pose.get("torso_roll", lean * 0.25)) if not husky_pose.is_empty() else lean * 0.25
	var torso_pitch := float(husky_pose.get("torso_pitch", 0.15 * eff_crouch)) if not husky_pose.is_empty() else 0.15 * crouch
	_hips.position.y = lerpf(_hips.position.y, 0.92 - hip_drop - 0.14 * eff_crouch, 0.3)
	_pose_leg("l", -0.3 - 0.5 * eff_crouch, 0.35 + 1.0 * eff_crouch)
	if push > 0.0:
		_pose_leg("r", sin(push * TAU) * 0.9, 0.3 + maxf(0.0, -cos(push * TAU)) * 0.6)
	else:
		_pose_leg("r", 0.3 - 0.5 * eff_crouch, 0.35 + 1.0 * eff_crouch)
	_pose_arm("l", -0.2, -0.3, arm_spread + lean * 0.4)
	_pose_arm("r", -0.2, -0.3, -arm_spread + lean * 0.4)
	_torso.rotation.x = lerpf(_torso.rotation.x, torso_pitch, 0.25)
	_torso.rotation.y = lerpf(_torso.rotation.y, torso_yaw, 0.25)
	_torso.rotation.z = lerpf(_torso.rotation.z, torso_roll, 0.25)
	_head.rotation.y = lerpf(_head.rotation.y, -0.9, 0.2)

func clear_skate_pose() -> void:
	_torso.rotation.z = 0.0
	_head.rotation.y = 0.0

## Raise the right arm (wave / offer soda / swing), 0..1
func gesture(amount: float) -> void:
	_arm["r"][0].rotation.x = -2.6 * amount
	_arm["r"][1].rotation.x = -0.3 * amount

## Punch: right arm jabs forward, 0..1
func punch(amount: float) -> void:
	_arm["r"][0].rotation.x = -1.55 * amount
	_arm["r"][1].rotation.x = -0.1
	_torso.rotation.y = -0.4 * amount

# v10: one-shot clips only exist on the 3D heroes; the low-poly model says no and keeps its code poses.
func one_shot(_base: String, _scale := 1.0, _from := 0.0, _to := -1.0, _root := false, _yaw_to_deg := 0.0, _blend := 0.12) -> bool:
	return false

func stop_shot() -> void:
	shot = ""

func hold_shot() -> void:
	pass

func set_costume_grips(k: String) -> void:
	costume = k
