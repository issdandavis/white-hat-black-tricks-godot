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
	var pr: Dictionary = PRESETS.get(hero, PRESETS["jules"])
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
				mi.set_surface_override_material(s, skin_material(m, pr, pores, micro, sss if String(m.resource_name).contains("Face") else null, has_col, quality))
			elif nm.contains("HairCards"):
				_hair_cards(m)
			elif nm == P + "_Hair":
				# pass 2: no rim, low dielectric spec and higher roughness so black hair stops mirroring the blue
				# sky ("blue cast"); anisotropic highlight along the strands reads as hair, not plastic
				m.roughness = 0.66
				m.metallic_specular = 0.16
				m.rim_enabled = false
				m.anisotropy_enabled = true
				m.anisotropy = 0.55
			elif nm.contains("Brow") or nm.contains("Lashes") or nm.contains("Mustache"):
				_soft_cards(m, nm)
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
