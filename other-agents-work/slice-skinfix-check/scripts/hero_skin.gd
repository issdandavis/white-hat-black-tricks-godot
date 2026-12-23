class_name HeroSkin
extends RefCounted
## Dec 11 skin + cloth + hair pass for the 3D leads (Graphy 2). HeroModel._materials() calls upgrade() last;
## it swaps the body/face StandardMaterials for the shared realistic skin shader, the clothes for the
## weave-detail cloth shader, and fixes the alpha cards (brows, lashes, hair, moustache). Each character's
## own albedo (skin tone) is kept; only shading changes.
## Off switch: run with `-- --old-skin` or set HeroSkin.enabled = false (A/B and fallback).

static var enabled := true
const SHARED := "res://assets/characters/shared/"
const SKIN := preload("res://shaders/hero_skin.gdshader")
const SKIN_LITE := preload("res://shaders/hero_skin_lite.gdshader")
const CLOTH := preload("res://shaders/hero_cloth.gdshader")
## Pass 3 (Dec 16): procedural eyes, strand-highlight hair, brow/lash strands, painted face detail. Off: `-- --old-p3`
const EYE := preload("res://shaders/hero_eye.gdshader")
const HAIR := preload("res://shaders/hero_hair.gdshader")
const HAIR_SHELL := preload("res://shaders/hero_hair_shell.gdshader")
const STRAND := preload("res://shaders/hero_strand.gdshader")
## iris colour per lead (sRGB, measured mid-iris from each lead's own eye texture)
const EYES := {"jules": Color(0.371, 0.215, 0.102), "mara": Color(0.322, 0.361, 0.199), "theo": Color(0.331, 0.207, 0.112), "gus": Color(0.360, 0.319, 0.195)}
## per-character face paint (pass 3): lips, blush, eye socket, stubble, spots (freckles / moles / age spots), wrinkles
const FACE := {
	"jules": {"lip_tint": Color(0.84, 0.56, 0.55), "lip_amt": 0.45, "blush_amt": 0.26, "socket_amt": 0.26, "stubble_color": Color(0.10, 0.075, 0.065), "stubble_amt": 0.30, "spot_tint": Color(0.45, 0.30, 0.24), "spot_amt": 0.8, "wrinkle_strength": 1.0, "cavity_amt": 0.2},
	"mara": {"lip_tint": Color(0.88, 0.55, 0.58), "lip_amt": 0.55, "blush_amt": 0.34, "socket_amt": 0.22, "stubble_color": Color(0, 0, 0), "stubble_amt": 0.0, "spot_tint": Color(0.70, 0.48, 0.34), "spot_amt": 0.55, "wrinkle_strength": 0.8, "cavity_amt": 0.15},
	"theo": {"lip_tint": Color(0.82, 0.62, 0.64), "lip_amt": 0.35, "blush_amt": 0.16, "socket_amt": 0.24, "stubble_color": Color(0.05, 0.04, 0.04), "stubble_amt": 0.45, "spot_tint": Color(0.55, 0.42, 0.36), "spot_amt": 0.6, "wrinkle_strength": 1.0, "cavity_amt": 0.22},
	"gus": {"lip_tint": Color(0.86, 0.62, 0.60), "lip_amt": 0.32, "blush_amt": 0.32, "socket_amt": 0.34, "stubble_color": Color(0.46, 0.44, 0.42), "stubble_amt": 0.55, "spot_tint": Color(0.62, 0.46, 0.34), "spot_amt": 0.7, "wrinkle_strength": 1.3, "cavity_amt": 0.35},
}

## per-character skin tuning: SSS tint (darker skin scatters a deeper, less pink red), freckles, oiliness
const PRESETS := {
	# pass 2: calmer, less red SSS tints (each tone still reads); "sat" = albedo saturation
	"jules": {"sss_tint": Color(0.90, 0.52, 0.42), "sss": 0.24, "freckles": 0.0, "tzone": 0.16, "pore": 0.30, "sat": 0.86},
	"mara": {"sss_tint": Color(0.92, 0.55, 0.46), "sss": 0.26, "freckles": 0.25, "tzone": 0.12, "pore": 0.24, "sat": 0.88},
	"theo": {"sss_tint": Color(0.80, 0.44, 0.34), "sss": 0.20, "freckles": 0.0, "tzone": 0.18, "pore": 0.30, "sat": 0.90},
	"gus": {"sss_tint": Color(0.88, 0.50, 0.42), "sss": 0.22, "freckles": 0.0, "tzone": 0.20, "pore": 0.42, "sat": 0.84},
}
## fabric by mesh-name keyword: [weave texture, weave_scale, weave_strength, roughness, sheen, specular]
const FABRICS := [
	["Hoodie", "jersey", 46.0, 0.40, 0.90, 0.35, 0.25],
	["HoodRoll", "jersey", 46.0, 0.40, 0.90, 0.35, 0.25],
	["Jeans", "denim", 52.0, 0.55, 0.82, 0.22, 0.3],
	["Pants", "canvas", 48.0, 0.40, 0.84, 0.22, 0.3],
	["Top", "jersey", 46.0, 0.35, 0.88, 0.32, 0.28],
	["TeeCollar", "jersey", 46.0, 0.35, 0.88, 0.32, 0.28],
	["Apron", "canvas", 44.0, 0.50, 0.80, 0.25, 0.3],
	["Vest", "knit", 30.0, 0.60, 0.92, 0.40, 0.22],
	["Backpack", "canvas", 40.0, 0.45, 0.70, 0.15, 0.35],
	["Strap", "canvas", 40.0, 0.45, 0.70, 0.15, 0.35],
]

static func _p3() -> bool:
	return not ("--old-p3" in OS.get_cmdline_user_args())

## Pass 4 (Dec 16): stylized Jules/Mara heads - clean skin paint, crisper brows, brighter catchlights, strand-shaded
## sculpted hair. Off: `-- --old-p4` (falls back to the pass-3 values; the glbs themselves are pass 4)
static func _p4() -> bool:
	return _p3() and not ("--old-p4" in OS.get_cmdline_user_args())
const P4_LEADS := ["jules", "mara"]
## pass 4 overrides on top of FACE / PRESETS: calmer paint (no muddy sockets, softer cavities), cleaner pores, warm SSS
const FACE_P4 := {
	"jules": {"socket_amt": 0.06, "cavity_amt": 0.08, "wrinkle_strength": 0.45, "stubble_amt": 0.16, "blush_amt": 0.30, "lip_amt": 0.42, "spot_amt": 0.35},
	"mara": {"socket_amt": 0.06, "cavity_amt": 0.06, "wrinkle_strength": 0.4, "blush_amt": 0.38, "lip_amt": 0.62, "spot_amt": 0.35},
}
const SKIN_P4 := {"jules": {"pore": 0.16, "sss": 0.30}, "mara": {"pore": 0.12, "sss": 0.32}}

## Pass 5 (Dec 16): new CC0 MakeHuman/MPFB heads for Jules and Mara, painted feathered hairline + scalp hair shell,
## soft hair-by-hair brows, recessed eyes (upper-lid shadow, natural iris size), clean even skin. Off: `-- --old-p5`
## (falls back to the pass-4 values; the glbs themselves are pass 5)
static func _p5() -> bool:
	return _p4() and not ("--old-p5" in OS.get_cmdline_user_args())
const HAIR_P5 := preload("res://shaders/hero_hair_p5.gdshader")
const FACE_P5 := {
	"jules": {"socket_amt": 0.0, "cavity_amt": 0.06, "wrinkle_strength": 0.25, "stubble_amt": 0.12, "blush_amt": 0.22, "lip_amt": 0.40, "spot_amt": 0.15},
	"mara": {"socket_amt": 0.0, "cavity_amt": 0.05, "wrinkle_strength": 0.2, "blush_amt": 0.26, "lip_amt": 0.55, "spot_amt": 0.18},
}
const SKIN_P5 := {"jules": {"pore": 0.12, "sss": 0.34}, "mara": {"pore": 0.09, "sss": 0.36}}
const HAIR_TINT_P5 := {"jules": Color(1.0, 1.0, 1.0), "mara": Color(1.0, 1.0, 1.0)}

static func _on() -> bool:
	return enabled and not ("--old-skin" in OS.get_cmdline_user_args())

static func upgrade(glb: Node, hero: String, quality := "high") -> void:
	var P := hero.capitalize()
	if not _on():
		# fallback path: the Dec 11 glbs carry skin-region masks in COLOR_0; never show them as albedo
		for node in glb.find_children(P + "_Body", "MeshInstance3D", true, false):
			var bmi := node as MeshInstance3D
			for s in bmi.mesh.get_surface_count():
				var bm := bmi.get_surface_override_material(s) as StandardMaterial3D
				if bm:
					bm.vertex_color_use_as_albedo = false
		return
	var pr: Dictionary = (PRESETS.get(hero, PRESETS["jules"]) as Dictionary).duplicate()
	var p4 := _p4() and hero in P4_LEADS
	if p4:
		pr.merge(SKIN_P4[hero], true)
	var p5 := _p5() and hero in P4_LEADS
	if p5:
		pr.merge(SKIN_P5[hero], true)
	var pores: Texture2D = load(SHARED + "skin_pores_n.png")
	var micro: Texture2D = load(SHARED + "skin_micro_r.png")
	var dir := "res://assets/characters/%s/" % hero
	var sss: Texture2D = load(dir + "%s_face_sss.png" % hero) if ResourceLoader.exists(dir + "%s_face_sss.png" % hero) else null
	for node in glb.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var nm := String(mi.name)
		if mi.mesh == null:
			continue
		for s in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(s) as StandardMaterial3D
			if m == null:
				m = mi.mesh.surface_get_material(s) as StandardMaterial3D
			if m == null:
				continue
			if nm == P + "_Body":
				var has_col: bool = (mi.mesh.surface_get_format(s) & Mesh.ARRAY_FORMAT_COLOR) != 0
				var sk := skin_material(m, pr, pores, micro, sss if String(m.resource_name).contains("Face") else null, has_col, quality)
				if _p3() and String(m.resource_name).contains("Face"):
					_face_detail(sk, hero, dir)
					if p4:
						for k in FACE_P4[hero]:
							sk.set_shader_parameter(k, FACE_P4[hero][k])
					if p5:
						for k in FACE_P5[hero]:
							sk.set_shader_parameter(k, FACE_P5[hero][k])
						sk.set_shader_parameter("normal_strength", 0.55)   # smooth planes; pores come from the detail map
						sk.set_shader_parameter("specular_level", 0.26)    # less wax
				mi.set_surface_override_material(s, sk)
			elif p5 and nm.contains("HairCards") and String(m.resource_name).contains("HairP5"):
				var h5 := ShaderMaterial.new()
				h5.shader = HAIR_P5
				h5.resource_name = m.resource_name
				h5.set_shader_parameter("albedo_tex", m.albedo_texture)
				h5.set_shader_parameter("tint", HAIR_TINT_P5[hero])
				mi.set_surface_override_material(s, h5)
			elif nm.contains("HairCards"):
				_hair_cards(m)
				if _p3():
					# pass 3: cards stay on the StandardMaterial anisotropic flow path (a per-card custom highlight
					# exposed the card planes as flakes); a touch less spec keeps the strands from going grey
					m.metallic_specular = 0.12
					m.roughness = 0.62
			elif _p3() and nm == P + "_HairBun":   # the new coiled bun (its UVs run along the coil)
				mi.set_surface_override_material(s, hair_material(m, false))
			elif p4 and nm == P + "_Hair":   # pass 4: shell + sculpted strips/tufts share the strand-highlight shader
				var hm4 := hair_material(m, false)
				hm4.set_shader_parameter("strand_freq", 60.0)
				hm4.set_shader_parameter("spec1_amt", 0.08)
				mi.set_surface_override_material(s, hm4)
			elif nm == P + "_Hair":
				# pass 2: no rim, low dielectric spec and higher roughness so black hair stops mirroring the blue
				# sky ("blue cast"); anisotropic highlight along the strands reads as hair, not plastic
				m.roughness = 0.66
				m.metallic_specular = 0.16
				m.rim_enabled = false
				m.anisotropy_enabled = true
				m.anisotropy = 0.55
			elif _p3() and (nm.contains("Brow") or nm.contains("Lashes")):
				var stm := strand_material(m, nm)
				if p5:   # soft, hair-by-hair brows (new card texture), a dark upper lash line
					if nm.contains("Lashes"):
						stm.set_shader_parameter("darken", 0.30)
						stm.set_shader_parameter("alpha_lo", 0.30)
						stm.set_shader_parameter("alpha_hi", 0.75)
					else:   # the brows are painted hair by hair into the face albedo (pass 5); the floating cards drew a hard line
						mi.visible = false
				elif p4:   # crisper, cleaner brow shape and a darker lash line
					if nm.contains("Lashes"):
						stm.set_shader_parameter("darken", 0.3)
						stm.set_shader_parameter("alpha_lo", 0.08)
						stm.set_shader_parameter("alpha_hi", 0.4)
					elif nm.contains("BrowStrands"):
						stm.set_shader_parameter("alpha_lo", 0.22)
						stm.set_shader_parameter("alpha_hi", 0.48)
						stm.set_shader_parameter("darken", 0.68)
						stm.set_shader_parameter("opacity", 0.35 if hero == "jules" else 0.9)   # Jules's bushy strand texture read as speckle
					else:
						stm.set_shader_parameter("alpha_lo", 0.08)
						stm.set_shader_parameter("alpha_hi", 0.42)
						stm.set_shader_parameter("opacity", 1.0)
						stm.set_shader_parameter("darken", 0.62)
				mi.set_surface_override_material(s, stm)
			elif nm.contains("Brow") or nm.contains("Lashes") or nm.contains("Mustache"):
				_soft_cards(m, nm)
			elif _p3() and nm.begins_with(P + "_Eye") and m.albedo_texture:
				var em := ShaderMaterial.new()
				em.shader = EYE
				em.resource_name = m.resource_name
				em.set_shader_parameter("eye_tex", m.albedo_texture)
				em.set_shader_parameter("iris_color", EYES.get(hero, EYES["jules"]))
				if p5:   # natural iris size, a smaller catchlight, the upper lid shades the top of the eye
					em.set_shader_parameter("catch_strength", 1.25)
					em.set_shader_parameter("catch_size", 0.9952)
					em.set_shader_parameter("sclera_bright", 0.74)
					em.set_shader_parameter("iris_r", 0.166)
					em.set_shader_parameter("pupil_r", 0.050)
					em.set_shader_parameter("lid_shadow", 0.55)
				elif p4:   # readable sparkle at dialogue distance
					em.set_shader_parameter("catch_strength", 1.8)
					em.set_shader_parameter("catch_size", 0.9935)
					em.set_shader_parameter("sclera_bright", 0.78)
					em.set_shader_parameter("iris_r", 0.178)
					em.set_shader_parameter("pupil_r", 0.054)
				for kv in OS.get_environment("HEYE_DBG").split(",", false):
					var p := kv.split("=")
					em.set_shader_parameter(p[0], int(p[1]) if p[0] == "dbg_mode" else float(p[1]))
				mi.set_surface_override_material(s, em)
			elif nm.begins_with(P + "_Eye"):
				m.roughness = 0.05
				m.metallic_specular = 0.55
				m.clearcoat_enabled = true
				m.clearcoat = 1.0
				m.clearcoat_roughness = 0.0
				m.rim_enabled = false
			elif nm.contains("Mouth"):
				m.roughness = 0.38          # wet teeth/gums, not chalk
				m.metallic_specular = 0.45
				m.albedo_color = Color(0.92, 0.9, 0.88)   # keeps teeth from glowing white in the dark mouth
			else:
				for f in FABRICS:
					if nm.contains(f[0]):
						mi.set_surface_override_material(s, cloth_material(m, f))
						break

static func skin_material(src: StandardMaterial3D, pr: Dictionary, pores: Texture2D, micro: Texture2D, sss: Texture2D, has_col: bool, quality: String) -> ShaderMaterial:
	var sm := ShaderMaterial.new()
	sm.shader = SKIN if quality == "high" else SKIN_LITE
	sm.resource_name = src.resource_name
	sm.set_shader_parameter("albedo_tex", src.albedo_texture)
	sm.set_shader_parameter("skin_tint", src.albedo_color)
	sm.set_shader_parameter("normal_tex", src.normal_texture)
	sm.set_shader_parameter("normal_strength", 1.0)
	sm.set_shader_parameter("rough_tex", src.roughness_texture)
	sm.set_shader_parameter("rough_mul", 1.0 if src.roughness_texture else 0.55)
	sm.set_shader_parameter("pore_tex", pores)
	sm.set_shader_parameter("micro_rough_tex", micro)
	sm.set_shader_parameter("pore_strength", pr["pore"])
	sm.set_shader_parameter("sss_strength", pr["sss"])
	sm.set_shader_parameter("sss_tint", pr["sss_tint"])
	sm.set_shader_parameter("tzone_oil", pr["tzone"])
	sm.set_shader_parameter("skin_sat", pr.get("sat", 0.86))
	sm.set_shader_parameter("freckles", pr["freckles"])
	sm.set_shader_parameter("use_regions", has_col)
	sm.set_shader_parameter("has_sss_tex", sss != null)
	if sss:
		sm.set_shader_parameter("sss_tex", sss)
	for kv in OS.get_environment("HSKIN_DBG").split(",", false):   # look-dev overrides, e.g. HSKIN_DBG=sss_strength=0,self_fill=0.1
		var p := kv.split("=")
		sm.set_shader_parameter(p[0], float(p[1]))
	return sm

static func _face_detail(sk: ShaderMaterial, hero: String, dir: String) -> void:
	var dp := dir + "%s_face_detail.png" % hero
	var pp := dir + "%s_face_paint.png" % hero
	if not (ResourceLoader.exists(dp) and ResourceLoader.exists(pp)):
		return
	sk.set_shader_parameter("has_face_detail", true)
	sk.set_shader_parameter("face_detail_tex", load(dp))
	sk.set_shader_parameter("face_paint_tex", load(pp))
	sk.set_shader_parameter("freckles", 0.0)   # the painted spots replace the old hashed freckles
	var f: Dictionary = FACE.get(hero, FACE["jules"])
	for k in f:
		sk.set_shader_parameter(k, f[k])
	for kv in OS.get_environment("HFACE_DBG").split(",", false):   # look-dev overrides, e.g. HFACE_DBG=lip_amt=1
		var p := kv.split("=")
		sk.set_shader_parameter(p[0], float(p[1]))

## Hair (pass 3): strand-highlight shader. Cards keep the scissor + A2C core; the shell/bun are solid.
static func hair_material(src: StandardMaterial3D, cards: bool) -> ShaderMaterial:
	var hm := ShaderMaterial.new()
	hm.shader = HAIR if cards else HAIR_SHELL
	hm.resource_name = src.resource_name
	if src.albedo_texture:
		hm.set_shader_parameter("albedo_tex", src.albedo_texture)
	hm.set_shader_parameter("albedo_color", src.albedo_color)
	if src.normal_enabled and src.normal_texture:
		hm.set_shader_parameter("normal_tex", src.normal_texture)
		hm.set_shader_parameter("has_normal", true)
	if src.anisotropy_flowmap:
		hm.set_shader_parameter("flow_tex", src.anisotropy_flowmap)
		hm.set_shader_parameter("has_flow", true)
	hm.set_shader_parameter("use_alpha", cards)
	hm.set_shader_parameter("alpha_cut", src.alpha_scissor_threshold if cards else 0.5)
	hm.set_shader_parameter("root_dark", 0.0)
	if not src.albedo_texture:   # the solid bun: darker base, fine strand stripes along its coil
		hm.set_shader_parameter("albedo_color", src.albedo_color.darkened(0.25))
		hm.set_shader_parameter("strand_var", 0.12)
		hm.set_shader_parameter("strand_freq", 90.0)
	return hm

static func strand_material(src: StandardMaterial3D, nm: String) -> ShaderMaterial:
	var sm := ShaderMaterial.new()
	sm.shader = STRAND
	sm.resource_name = src.resource_name
	sm.render_priority = 2
	if src.albedo_texture:
		sm.set_shader_parameter("albedo_tex", src.albedo_texture)
	sm.set_shader_parameter("albedo_color", src.albedo_color)
	if nm.contains("Lashes"):
		sm.set_shader_parameter("darken", 0.5)
		sm.set_shader_parameter("alpha_lo", 0.15)
		sm.set_shader_parameter("alpha_hi", 0.6)
	elif nm.contains("BrowStrands"):
		sm.set_shader_parameter("alpha_lo", 0.12)
		sm.set_shader_parameter("alpha_hi", 0.5)
		sm.set_shader_parameter("darken", 0.8)
	else:   # the soft brow base card under the strands
		sm.set_shader_parameter("alpha_lo", 0.05)
		sm.set_shader_parameter("alpha_hi", 0.7)
		sm.set_shader_parameter("opacity", 0.85)
		sm.set_shader_parameter("darken", 0.9)
	return sm

static func cloth_material(src: StandardMaterial3D, f: Array) -> ShaderMaterial:
	var cm := ShaderMaterial.new()
	cm.shader = CLOTH
	cm.resource_name = src.resource_name
	cm.set_shader_parameter("albedo_tex", src.albedo_texture)
	cm.set_shader_parameter("albedo_tint", src.albedo_color)
	cm.set_shader_parameter("normal_tex", src.normal_texture)
	cm.set_shader_parameter("normal_strength", 1.0 if src.normal_texture else 0.0)
	cm.set_shader_parameter("weave_tex", load(SHARED + "cloth_%s_n.png" % f[1]))
	cm.set_shader_parameter("weave_scale", f[2])
	cm.set_shader_parameter("weave_strength", f[3])
	cm.set_shader_parameter("roughness_val", f[4])
	cm.set_shader_parameter("sheen", f[5])
	cm.set_shader_parameter("specular_level", f[6])
	if _p3():
		cm.set_shader_parameter("grime_tex", load(SHARED + "skin_micro_r.png"))
		cm.set_shader_parameter("p3_detail", true)
	return cm

## Hair cards: a crisp opaque core (scissor + alpha-to-coverage under MSAA) and a soft alpha-blended edge pass,
## so card tips feather instead of stair-stepping into a "helmet".
static func _hair_cards(m: StandardMaterial3D) -> void:
	# pass 2: a higher cut (0.62) erodes the blocky card silhouettes into strand tips; alpha-to-coverage softens
	# the cut edge; the blended pass underneath fills the thin wisps back in softly (no stair-steps, no helmet)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.62
	m.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE_AND_TO_ONE
	m.alpha_antialiasing_edge = 0.5
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.roughness = 0.66
	m.metallic_specular = 0.16
	m.rim_enabled = false
	m.anisotropy_enabled = true
	m.anisotropy = 0.55
	var soft: StandardMaterial3D = m.duplicate()
	soft.anisotropy_enabled = false
	soft.albedo_color = Color(m.albedo_color.r, m.albedo_color.g, m.albedo_color.b, m.albedo_color.a * 0.9)
	soft.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	soft.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_OFF
	soft.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	soft.render_priority = 1
	soft.next_pass = null
	m.next_pass = soft

## Brows, brow strands, lashes, moustache: alpha-blended with a depth pre-pass. Alpha scissor on these thin
## strands mip-maps away into speckles ("dotted brows"); blending keeps them soft and continuous.
static func _soft_cards(m: StandardMaterial3D, nm: String) -> void:
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS if nm.contains("Mustache") else BaseMaterial3D.TRANSPARENCY_ALPHA
	m.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_OFF
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED if not nm.contains("Mustache") else BaseMaterial3D.DEPTH_DRAW_OPAQUE_ONLY
	m.render_priority = 2
	m.roughness = 0.75
	m.metallic_specular = 0.2
	if nm.contains("Lashes"):
		m.albedo_color = Color(m.albedo_color.r * 0.6, m.albedo_color.g * 0.6, m.albedo_color.b * 0.6, m.albedo_color.a)
