extends Node3D
## Harbor End street dresser (Graphy 2). Drop on the root of a street scene that instances the kit .glb files.
## At _ready it swaps imported kit materials by name prefix, so the .glb files stay plain glTF:
##   FOLIAGE_Blossom -> blossom_material (canopy centre/radius from the mesh AABB)
##   FOLIAGE_Shrub   -> shrub_material      FOLIAGE_Petals -> petal_material
##   WET_SIDEWALK_   -> slab_sidewalk_material
##   GLOW_           -> emission boosted (window_glow_energy / lamp_glow_energy)
##   MIST_           -> soft unshaded alpha mist cards
## Albedo textures are taken from the imported material, so no texture is duplicated on disk.

@export var blossom_material: ShaderMaterial
@export var shrub_material: ShaderMaterial
@export var petal_material: ShaderMaterial
@export var slab_sidewalk_material: ShaderMaterial
@export var window_glow_energy := 1.5
@export var lamp_glow_energy := 7.0
@export var mist_tint := Color(0.86, 0.89, 0.93, 0.8)
## Distant matte-painted ridges: sky-lit fill so snow reads bright even when the slope faces away from the sun.
@export var backdrop_skylight := 0.5

var _cache := {}

func _ready() -> void:
	dress(self)

func dress(n: Node) -> void:
	for c in n.get_children():
		dress(c)
	if n is MeshInstance3D:
		_dress_mesh(n as MeshInstance3D)

func _dress_mesh(mi: MeshInstance3D) -> void:
	var mesh := mi.mesh
	if mesh == null:
		return
	for s in mesh.get_surface_count():
		var m := mesh.surface_get_material(s)
		if m == null:
			continue
		var nm := m.resource_name
		var src := m as BaseMaterial3D
		var out: Material = null
		if nm.begins_with("FOLIAGE_Blossom") and blossom_material:
			var sm := blossom_material.duplicate() as ShaderMaterial
			if src: sm.set_shader_parameter("albedo_tex", src.albedo_texture)
			var aabb := mesh.get_aabb()
			sm.set_shader_parameter("canopy_center", aabb.get_center())
			sm.set_shader_parameter("canopy_radius", aabb.size.length() * 0.38)
			out = sm
		elif nm.begins_with("FOLIAGE_Shrub") and shrub_material:
			out = _shared(nm, shrub_material, src)
		elif nm.begins_with("FOLIAGE_Petals") and petal_material:
			out = _shared(nm, petal_material, src)
		elif nm.begins_with("WET_SIDEWALK") and slab_sidewalk_material:
			out = slab_sidewalk_material
		elif nm.begins_with("GLOW_") and src:
			if not _cache.has(nm):
				var g := src.duplicate() as BaseMaterial3D
				g.emission_enabled = true
				g.emission_energy_multiplier = lamp_glow_energy if nm.contains("Lamp") else window_glow_energy
				g.roughness = 0.08
				g.metallic_specular = 0.7
				_cache[nm] = g
			out = _cache[nm]
		elif nm.begins_with("BACKDROP_") and src:
			if not _cache.has(nm):
				var bm := src.duplicate() as BaseMaterial3D
				bm.emission_enabled = true
				bm.emission_texture = src.albedo_texture
				bm.emission = Color(0.82, 0.87, 0.95)
				bm.emission_energy_multiplier = backdrop_skylight * (1.0 if nm.contains("Olympic") else (0.35 if nm.contains("Mid") else 0.15))
				bm.roughness = 1.0
				bm.disable_receive_shadows = true
				_cache[nm] = bm
			out = _cache[nm]
		elif nm.begins_with("MIST_") and src:
			if not _cache.has(nm):
				var mm := StandardMaterial3D.new()
				mm.albedo_texture = src.albedo_texture
				mm.albedo_color = mist_tint
				mm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				mm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				mm.cull_mode = BaseMaterial3D.CULL_DISABLED
				mm.disable_receive_shadows = true
				_cache[nm] = mm
			out = _cache[nm]
		if out:
			mi.set_surface_override_material(s, out)
		if nm.begins_with("FOLIAGE_") or nm.begins_with("MIST_"):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

func _shared(key: String, base: ShaderMaterial, src: BaseMaterial3D) -> ShaderMaterial:
	if not _cache.has(key):
		var sm := base.duplicate() as ShaderMaterial
		if src: sm.set_shader_parameter("albedo_tex", src.albedo_texture)
		_cache[key] = sm
	return _cache[key]
