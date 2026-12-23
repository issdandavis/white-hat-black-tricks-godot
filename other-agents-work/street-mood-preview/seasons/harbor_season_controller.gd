@tool
class_name HarborSeasonController
extends Node3D
## Harbor End 4-season controller (Graphy 2 · White Hat, Black Tricks · Dec 2026, original code).
## One call re-dresses the whole street + crowd:
##     season_controller.apply_season(HarborSeasonController.Season.WINTER)
## Five layers:
##   1. sky shader / WorldEnvironment / sun / streetlamps / shop-window glow
##   2. wet_asphalt + wet_sidewalk seasonal uniforms (wetness, puddles, snow, frost, leaf litter)
##   3. cherry canopy, rhododendron shrubs, fallen petals, snow caps (next_pass), rain / snow particles
##   4. crowd wardrobe + umbrellas / beanies / scarves / caps (HarborCrowdSeasons)
##   5. this node, dropped into harbor_end_street_seasons.tscn
## Works at runtime and in the editor (@tool). Everything it changes is a runtime duplicate, and it puts
## the scene back to the saved state right before an editor save, so .tscn / .tres files never pick up
## seasonal overrides.

enum Season { SPRING, SUMMER, FALL, WINTER }
const SEASON_NAMES := ["SPRING", "SUMMER", "FALL", "WINTER"]

signal season_changed(season: int)

@export var season: Season = Season.SPRING:
	set(v):
		season = v
		if _bound and not _applying:
			apply_season(v)
## The StreetPreview instance (harbor_end_street_preview.tscn root with the street dresser).
@export var street_path: NodePath = ^"../Populated/StreetPreview"
## Optional HarborCrowdSeasons node (wardrobe + props). Leave empty for an empty street.
@export var crowd_seasons_path: NodePath = ^"../HarborCrowdSeasons"
@export_group("Weather")
## Light drizzle in spring (rain streak particles + umbrellas up + awning shelter boost).
@export var spring_rain := true
@export var winter_snowfall := true
## Particle budget multiplier (1.0 = 3400 rain streaks / 3200 snowflakes around the camera).
@export_range(0.0, 2.0) var particle_scale := 1.0
## Keep the rain / snow volume centred in front of the active camera.
@export var weather_follows_camera := true

const SNOW_TARGETS := ["Rock_Basalt", "Rock_Moss", "Curb_ConcreteCap", "Curb_TerracottaBrick", "Roof_Shingles", "Porch_RoofRedMetal", "Awning_Corrugated", "Ground_MossSoil", "Trim_PaintedWhite", "Bark_MossyCherry", "Shrub_LeafCore", "Chimney_Brick", "Wood_DarkStain"]

## Per-season look. Colours are linear-ish sRGB picks tuned under AgX.
const PRESETS := {
	Season.SPRING: {
		"sky": {"zenith_color": Color(0.3, 0.43, 0.62), "horizon_color": Color(0.8, 0.83, 0.86), "cloud_lit": Color(0.94, 0.95, 0.97), "cloud_shade": Color(0.36, 0.4, 0.48), "ground_color": Color(0.25, 0.27, 0.28), "sun_tint": Color(1, 0.93, 0.82), "cloud_coverage": 0.52, "cloud_scale": 1.4, "break_strength": 0.55, "sun_glow": 0.9, "sky_energy": 1.0, "cloud_softness": 1.0, "cloud_brightness": 1.0, "haze_amount": 0.0, "haze_color": Color(0.8, 0.83, 0.86), "sun_disk": 6.0},
		"sun": {"orig": true, "color": Color(1, 0.9137, 0.8), "energy": 2.1},
		"env": {"ambient_light_energy": 1.0, "fog_light_color": Color(0.72, 0.77, 0.84), "fog_density": 6e-05, "fog_sun_scatter": 0.12, "volumetric_fog_density": 0.0016, "volumetric_fog_albedo": Color(0.88, 0.9, 0.93), "adjustment_saturation": 1.12, "adjustment_contrast": 1.04, "tonemap_exposure": 1.0, "glow_intensity": 0.45},
		"mist": Color(0.86, 0.89, 0.93, 0.8), "lamp_energy": 3.0, "lamp_color": Color(1, 0.76, 0.48), "lamp_lens": 7.0, "window": 1.5, "window_tint": Color(1, 1, 1), "backdrop": 1.0,
		"road": {"wetness": 0.9, "puddle_coverage": 0.36, "rough_dry": 0.88, "asphalt_dry": Color(0.3, 0.3, 0.31), "asphalt_patch": Color(0.21, 0.21, 0.22), "clearcoat_amount": 0.65, "snow_amount": 0.0, "frost_amount": 0.0, "leaf_litter": 0.0},
		"walk": {"wetness": 0.85, "puddle_coverage": 0.24, "rough_dry": 0.82, "concrete_color": Color(0.58, 0.57, 0.54), "snow_amount": 0.0, "frost_amount": 0.0, "leaf_litter": 0.0},
		"canopy": true, "canopy_recolor": 0.0, "petals": true, "petal_recolor": 0.0, "shrub_recolor": 0.0,
		"snow": 0.0, "rain": true, "snowfall": false,
	},
	Season.SUMMER: {
		"sky": {"zenith_color": Color(0.13, 0.33, 0.68), "horizon_color": Color(0.72, 0.82, 0.92), "cloud_lit": Color(1.0, 1.0, 0.99), "cloud_shade": Color(0.62, 0.68, 0.78), "ground_color": Color(0.3, 0.3, 0.28), "sun_tint": Color(1.0, 0.95, 0.85), "cloud_coverage": 0.3, "cloud_scale": 1.1, "break_strength": 0.3, "sun_glow": 0.6, "sky_energy": 1.25, "cloud_softness": 0.55, "cloud_brightness": 1.15, "haze_amount": 0.35, "haze_color": Color(0.86, 0.88, 0.9), "sun_disk": 8.0},
		"sun": {"elev": 54.0, "azim": 38.0, "color": Color(1.0, 0.94, 0.84), "energy": 3.1},
		"env": {"ambient_light_energy": 1.0, "fog_light_color": Color(0.78, 0.84, 0.92), "fog_density": 4e-05, "fog_sun_scatter": 0.05, "volumetric_fog_density": 0.0004, "volumetric_fog_albedo": Color(0.9, 0.92, 0.95), "adjustment_saturation": 1.12, "adjustment_contrast": 1.06, "tonemap_exposure": 0.92, "glow_intensity": 0.3},
		"mist": Color(0.88, 0.91, 0.96, 0.22), "lamp_energy": 0.0, "lamp_color": Color(1, 0.76, 0.48), "lamp_lens": 0.0, "window": 0.35, "window_tint": Color(1, 1, 1), "backdrop": 1.1,
		"road": {"wetness": 0.0, "puddle_coverage": 0.0, "rough_dry": 0.93, "asphalt_dry": Color(0.36, 0.35, 0.34), "asphalt_patch": Color(0.27, 0.265, 0.26), "clearcoat_amount": 0.0, "snow_amount": 0.0, "frost_amount": 0.0, "leaf_litter": 0.0},
		"walk": {"wetness": 0.0, "puddle_coverage": 0.0, "rough_dry": 0.9, "concrete_color": Color(0.66, 0.64, 0.6), "snow_amount": 0.0, "frost_amount": 0.0, "leaf_litter": 0.0},
		"canopy": true, "canopy_recolor": 1.0, "petals": false, "petal_recolor": 0.0, "shrub_recolor": 1.0,
		"leaf": [Color(0.15, 0.33, 0.08), Color(0.24, 0.43, 0.11), Color(0.1, 0.25, 0.07)],
		"shrub": [Color(0.12, 0.27, 0.08), Color(0.2, 0.36, 0.1), Color(0.09, 0.21, 0.07)],
		"backlight": Color(0.55, 0.8, 0.3),
		"snow": 0.0, "rain": false, "snowfall": false,
	},
	Season.FALL: {
		"sky": {"zenith_color": Color(0.16, 0.24, 0.5), "horizon_color": Color(1.0, 0.74, 0.44), "cloud_lit": Color(1.0, 0.8, 0.55), "cloud_shade": Color(0.36, 0.3, 0.46), "ground_color": Color(0.25, 0.22, 0.2), "sun_tint": Color(1.0, 0.74, 0.4), "cloud_coverage": 0.4, "cloud_scale": 1.25, "break_strength": 0.8, "sun_glow": 2.0, "sky_energy": 1.0, "cloud_softness": 0.85, "cloud_brightness": 1.0, "haze_amount": 0.5, "haze_color": Color(0.98, 0.72, 0.46), "sun_disk": 7.0},
		"sun": {"elev": 10.5, "azim": 198.0, "color": Color(1.0, 0.7, 0.4), "energy": 2.6},
		"env": {"ambient_light_energy": 0.85, "fog_light_color": Color(0.9, 0.72, 0.56), "fog_density": 7e-05, "fog_sun_scatter": 0.35, "volumetric_fog_density": 0.0022, "volumetric_fog_albedo": Color(0.95, 0.85, 0.74), "adjustment_saturation": 1.14, "adjustment_contrast": 1.06, "tonemap_exposure": 0.9, "glow_intensity": 0.55},
		"mist": Color(0.98, 0.84, 0.7, 0.45), "lamp_energy": 2.5, "lamp_color": Color(1, 0.72, 0.42), "lamp_lens": 6.0, "window": 2.6, "window_tint": Color(1.0, 0.86, 0.68), "backdrop": 0.85,
		"road": {"wetness": 0.55, "puddle_coverage": 0.14, "rough_dry": 0.88, "asphalt_dry": Color(0.3, 0.295, 0.3), "asphalt_patch": Color(0.21, 0.21, 0.22), "clearcoat_amount": 0.5, "snow_amount": 0.0, "frost_amount": 0.0, "leaf_litter": 0.55},
		"walk": {"wetness": 0.5, "puddle_coverage": 0.08, "rough_dry": 0.84, "concrete_color": Color(0.58, 0.56, 0.52), "snow_amount": 0.0, "frost_amount": 0.0, "leaf_litter": 0.6},
		"canopy": true, "canopy_recolor": 1.0, "petals": true, "petal_recolor": 1.0, "shrub_recolor": 1.0,
		"leaf": [Color(0.95, 0.66, 0.14), Color(0.72, 0.26, 0.07), Color(0.9, 0.45, 0.09)],
		"shrub": [Color(0.62, 0.24, 0.08), Color(0.78, 0.52, 0.14), Color(0.5, 0.3, 0.1)],
		"backlight": Color(1.0, 0.6, 0.25),
		"leaves_ground": [Color(0.9, 0.62, 0.14), Color(0.68, 0.2, 0.08), Color(0.86, 0.42, 0.1)],
		"snow": 0.0, "rain": false, "snowfall": false,
	},
	Season.WINTER: {
		"sky": {"zenith_color": Color(0.2, 0.28, 0.42), "horizon_color": Color(0.62, 0.66, 0.74), "cloud_lit": Color(0.72, 0.74, 0.8), "cloud_shade": Color(0.27, 0.3, 0.38), "ground_color": Color(0.22, 0.24, 0.27), "sun_tint": Color(1.0, 0.74, 0.6), "cloud_coverage": 0.66, "cloud_scale": 1.3, "break_strength": 0.5, "sun_glow": 0.7, "sky_energy": 0.62, "cloud_softness": 1.3, "cloud_brightness": 1.0, "haze_amount": 0.45, "haze_color": Color(0.86, 0.74, 0.7), "sun_disk": 2.0},
		"sun": {"elev": 5.0, "azim": 205.0, "color": Color(0.98, 0.8, 0.7), "energy": 0.75},
		"env": {"ambient_light_energy": 0.9, "fog_light_color": Color(0.6, 0.66, 0.76), "fog_density": 9e-05, "fog_sun_scatter": 0.08, "volumetric_fog_density": 0.0026, "volumetric_fog_albedo": Color(0.85, 0.88, 0.93), "adjustment_saturation": 1.08, "adjustment_contrast": 1.06, "tonemap_exposure": 1.25, "glow_intensity": 0.7},
		"mist": Color(0.72, 0.77, 0.86, 0.7), "lamp_energy": 9.0, "lamp_color": Color(1.0, 0.66, 0.32), "lamp_lens": 14.0, "window": 4.2, "window_tint": Color(1.0, 0.78, 0.5), "backdrop": 1.45,
		"road": {"wetness": 0.72, "puddle_coverage": 0.12, "rough_dry": 0.86, "asphalt_dry": Color(0.29, 0.29, 0.31), "asphalt_patch": Color(0.2, 0.2, 0.22), "clearcoat_amount": 0.55, "snow_amount": 0.72, "frost_amount": 0.6, "leaf_litter": 0.0},
		"walk": {"wetness": 0.55, "puddle_coverage": 0.05, "rough_dry": 0.82, "concrete_color": Color(0.56, 0.57, 0.58), "snow_amount": 0.75, "frost_amount": 0.7, "leaf_litter": 0.0},
		"canopy": false, "canopy_recolor": 0.0, "petals": false, "petal_recolor": 0.0, "shrub_recolor": 1.0,
		"shrub": [Color(0.09, 0.17, 0.08), Color(0.13, 0.22, 0.1), Color(0.07, 0.13, 0.07)],
		"snow": 0.72, "rain": false, "snowfall": true,
	},
}

var _bound := false
var _applying := false
var _street: Node3D
var _crowd_seasons: Node
var _wenv: WorldEnvironment
var _env_orig: Environment
var _env: Environment
var _sky: ShaderMaterial
var _sun: DirectionalLight3D
var _sun_orig := Transform3D.IDENTITY
var _sun_orig_color := Color.WHITE
var _sun_orig_energy := 1.0
var _lamps: Array[SpotLight3D] = []
var _lamp_orig := []
## [MeshInstance3D, surface or -1 for material_override, original override material]
var _restore := []
var _road_mats: Array[ShaderMaterial] = []
var _walk_mats: Array[ShaderMaterial] = []
var _canopy_mats: Array[ShaderMaterial] = []
var _shrub_mats: Array[ShaderMaterial] = []
var _petal_mats: Array[ShaderMaterial] = []
var _canopy_meshes: Array[MeshInstance3D] = []
var _petal_meshes: Array[MeshInstance3D] = []
var _window_mats := []   # [material, original emission colour, original energy]
var _lens_mats := []
var _mist_mats := []
var _backdrop_mats := []   # [material, base energy, base albedo]
var _snow_hosts: Array[Material] = []
var _snow_mat: ShaderMaterial
var _weather: Node3D
var _rain: GPUParticles3D
var _snowfall: GPUParticles3D
var _dup_cache := {}

func _ready() -> void:
	_bind()
	apply_season(season)

func _notification(what: int) -> void:
	if what == NOTIFICATION_EDITOR_PRE_SAVE:
		restore_saved_state()
	elif what == NOTIFICATION_EDITOR_POST_SAVE:
		_bound = false
		_bind()
		apply_season(season)

func _process(_dt: float) -> void:
	if not weather_follows_camera or _weather == null:
		return
	var vp := get_viewport()
	var cam: Camera3D = vp.get_camera_3d() if vp else null
	if Engine.is_editor_hint() and cam == null:
		return
	if cam:
		var fwd := -cam.global_basis.z
		fwd.y = 0.0
		fwd = fwd.normalized() if fwd.length() > 0.01 else Vector3.FORWARD
		_weather.global_position = cam.global_position + fwd * 14.0

## --- public API ---------------------------------------------------------------------------

func apply_season(s: Season) -> void:
	if not is_inside_tree():
		return
	if not _bound:
		_bind()
	if _street == null:
		return
	_applying = true
	season = s
	_applying = false
	var P: Dictionary = PRESETS[s]
	_apply_sky_and_light(P)
	_apply_surfaces(P)
	_apply_foliage(P)
	_apply_weather(P)
	if _crowd_seasons != null and _crowd_seasons.has_method("apply_season"):
		var raining: bool = bool(P.rain) and spring_rain
		_crowd_seasons.apply_season(int(s), raining)
	season_changed.emit(s)

func next_season() -> void:
	apply_season(((int(season) + 1) % 4) as Season)

func season_name() -> String:
	return SEASON_NAMES[int(season)]

## Undo every runtime override (called before editor saves; also handy before freeing the street).
func restore_saved_state() -> void:
	if not _bound:
		return
	if _wenv and _env_orig:
		_wenv.environment = _env_orig
	if _sun:
		_sun.global_transform = _sun_orig
		_sun.light_color = _sun_orig_color
		_sun.light_energy = _sun_orig_energy
	for i in _lamps.size():
		_lamps[i].light_energy = _lamp_orig[i][0]
		_lamps[i].light_color = _lamp_orig[i][1]
	for r in _restore:
		var mi: MeshInstance3D = r[0]
		if not is_instance_valid(mi):
			continue
		if r[1] < 0:
			mi.material_override = r[2]
		else:
			mi.set_surface_override_material(r[1], r[2])
	for m in _canopy_meshes + _petal_meshes:
		m.visible = true
	if _weather:
		_weather.queue_free()
		_weather = null
	_restore.clear()
	_bound = false

## --- binding: find + duplicate everything once ---------------------------------------------

func _bind() -> void:
	if _bound or not is_inside_tree():
		return
	_street = get_node_or_null(street_path) as Node3D
	if _street == null:
		push_warning("HarborSeasonController: street_path does not point at the street")
		return
	_crowd_seasons = get_node_or_null(crowd_seasons_path) if crowd_seasons_path != NodePath("") else null
	_road_mats.clear(); _walk_mats.clear(); _canopy_mats.clear(); _shrub_mats.clear(); _petal_mats.clear()
	_canopy_meshes.clear(); _petal_meshes.clear(); _window_mats.clear(); _lens_mats.clear(); _backdrop_mats.clear(); _mist_mats.clear()
	_snow_hosts.clear(); _lamps.clear(); _lamp_orig.clear(); _restore.clear(); _dup_cache.clear()
	_wenv = _street.find_children("*", "WorldEnvironment", true, false).front() if not _street.find_children("*", "WorldEnvironment", true, false).is_empty() else null
	if _wenv and _wenv.environment:
		_env_orig = _wenv.environment
		_env = _env_orig.duplicate(true) as Environment
		if _env.sky and _env.sky.sky_material is ShaderMaterial:
			_env.sky = _env.sky.duplicate(true) as Sky
			_env.sky.sky_material = (_env.sky.sky_material as ShaderMaterial).duplicate(true)
			_sky = _env.sky.sky_material as ShaderMaterial
		_wenv.environment = _env
	var suns := _street.find_children("*", "DirectionalLight3D", true, false)
	if not suns.is_empty():
		_sun = suns[0]
		_sun_orig = _sun.global_transform
		_sun_orig_color = _sun.light_color
		_sun_orig_energy = _sun.light_energy
	for l in _street.find_children("*", "SpotLight3D", true, false):
		_lamps.append(l)
		_lamp_orig.append([l.light_energy, l.light_color])
	_snow_mat = ShaderMaterial.new()
	_snow_mat.shader = preload("snow_cap_overlay.gdshader")
	for n in _street.find_children("*", "GeometryInstance3D", true, false):
		if n is MeshInstance3D:
			_bind_mesh(n)
		elif n is MultiMeshInstance3D:
			var mmi := n as MultiMeshInstance3D
			if mmi.material_override and mmi.name.contains("Roof"):
				_restore.append([mmi, -1, mmi.material_override])
				var d := _dup(mmi.material_override)
				mmi.material_override = d
				_snow_hosts.append(d)
	_bound = true

func _dup(m: Material) -> Material:
	if not _dup_cache.has(m):
		_dup_cache[m] = m.duplicate()
	return _dup_cache[m]

func _street_mat(prop: String) -> ShaderMaterial:
	var v = _street.get(prop)
	return v as ShaderMaterial

func _bind_mesh(mi: MeshInstance3D) -> void:
	var mesh := mi.mesh
	if mesh == null:
		return
	if mi.material_override != null:
		var mo := mi.material_override
		var sm := mo as ShaderMaterial
		var path := sm.shader.resource_path if sm and sm.shader else ""
		if path.ends_with("wet_asphalt.gdshader") or path.ends_with("wet_sidewalk.gdshader") or (mo.resource_path.ends_with("ground_grass.tres")) or mo.resource_path.ends_with("far_terrain.tres"):
			_restore.append([mi, -1, mo])
			var d := _dup(mo)
			mi.material_override = d
			if path.ends_with("wet_asphalt.gdshader"):
				_road_mats.append(d)
			elif path.ends_with("wet_sidewalk.gdshader"):
				_walk_mats.append(d)
			else:
				_snow_hosts.append(d)
		return
	for s in mesh.get_surface_count():
		var src := mesh.surface_get_material(s)
		if src == null:
			continue
		var nm := src.resource_name
		var cur := mi.get_surface_override_material(s)
		var srcb := src as BaseMaterial3D
		if nm.begins_with("FOLIAGE_Blossom"):
			var m := cur as ShaderMaterial
			if m == null and _street_mat("blossom_material"):     # editor: the dresser has not run
				_restore.append([mi, s, cur])
				m = _street_mat("blossom_material").duplicate() as ShaderMaterial
				if srcb: m.set_shader_parameter("albedo_tex", srcb.albedo_texture)
				var aabb := mesh.get_aabb()
				m.set_shader_parameter("canopy_center", aabb.get_center())
				m.set_shader_parameter("canopy_radius", aabb.size.length() * 0.38)
				mi.set_surface_override_material(s, m)
			if m and not _canopy_mats.has(m):
				_canopy_mats.append(m)
			if not _canopy_meshes.has(mi):
				_canopy_meshes.append(mi)
		elif nm.begins_with("FOLIAGE_Shrub") or nm.begins_with("FOLIAGE_Petals"):
			var petal := nm.begins_with("FOLIAGE_Petals")
			var m := cur as ShaderMaterial
			if m == null:
				var base := _street_mat("petal_material" if petal else "shrub_material")
				if base:
					_restore.append([mi, s, cur])
					if not _dup_cache.has(nm):
						var d := base.duplicate() as ShaderMaterial
						if srcb: d.set_shader_parameter("albedo_tex", srcb.albedo_texture)
						_dup_cache[nm] = d
					m = _dup_cache[nm]
					mi.set_surface_override_material(s, m)
			if m:
				var arr: Array[ShaderMaterial] = _petal_mats if petal else _shrub_mats
				if not arr.has(m):
					arr.append(m)
			if petal and not _petal_meshes.has(mi):
				_petal_meshes.append(mi)
		elif nm.begins_with("WET_SIDEWALK"):
			var base := (cur if cur != null else _street_mat("slab_sidewalk_material")) as Material
			if base:
				_restore.append([mi, s, cur])
				var d := _dup(base) as ShaderMaterial
				mi.set_surface_override_material(s, d)
				if not _walk_mats.has(d):
					_walk_mats.append(d)
		elif nm.begins_with("GLOW_"):
			var g := cur as BaseMaterial3D
			if g == null and srcb:
				_restore.append([mi, s, cur])
				g = _dup(srcb) as BaseMaterial3D
				g.emission_enabled = true
				g.roughness = 0.08
				mi.set_surface_override_material(s, g)
			if g:
				var arr2: Array = _lens_mats if nm.contains("Lamp") else _window_mats
				var seen := false
				for e in arr2:
					if e[0] == g: seen = true
				if not seen:
					arr2.append([g, g.emission, g.emission_energy_multiplier])
		elif nm.begins_with("MIST_"):
			var mm := cur as BaseMaterial3D
			if mm == null and srcb:
				_restore.append([mi, s, cur])
				mm = _dup(srcb) as BaseMaterial3D
				mm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				mm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				mm.cull_mode = BaseMaterial3D.CULL_DISABLED
				mi.set_surface_override_material(s, mm)
			if mm and not _mist_mats.has(mm):
				_mist_mats.append(mm)
		elif nm.begins_with("BACKDROP_"):
			var b := cur as BaseMaterial3D
			if b == null and srcb:
				_restore.append([mi, s, cur])
				b = _dup(srcb) as BaseMaterial3D
				b.emission_enabled = true
				b.emission_texture = srcb.albedo_texture
				b.emission = Color(0.82, 0.87, 0.95)
				b.emission_energy_multiplier = 0.5 * (1.0 if nm.contains("Olympic") else (0.35 if nm.contains("Mid") else 0.15))
				mi.set_surface_override_material(s, b)
			if b:
				var known := false
				for e in _backdrop_mats:
					if e[0] == b: known = true
				if not known:
					_backdrop_mats.append([b, b.emission_energy_multiplier, b.albedo_color, nm.contains("Olympic")])
		elif cur == null:
			for t in SNOW_TARGETS:
				if nm.begins_with(t):
					_restore.append([mi, s, null])
					var d := _dup(src)
					mi.set_surface_override_material(s, d)
					if not _snow_hosts.has(d):
						_snow_hosts.append(d)
					break

## --- layer 1: sky, sun, fog, lamps, windows ---------------------------------------------------

func _apply_sky_and_light(P: Dictionary) -> void:
	if _sky:
		for k in P.sky:
			_sky.set_shader_parameter(k, P.sky[k])
	if _env:
		for k in P.env:
			_env.set(k, P.env[k])
	if _sun:
		var sd: Dictionary = P.sun
		if sd.get("orig", false):
			_sun.global_transform = _sun_orig
		else:
			var el := deg_to_rad(float(sd.elev))
			var az := deg_to_rad(float(sd.azim))
			var to_sun := Vector3(sin(az) * cos(el), sin(el), cos(az) * cos(el))
			_sun.global_basis = Basis.looking_at(-to_sun, Vector3.UP)
		_sun.light_color = sd.color
		_sun.light_energy = sd.energy
	for l in _lamps:
		l.light_energy = P.lamp_energy
		l.light_color = P.lamp_color
		l.visible = float(P.lamp_energy) > 0.0
	for e in _lens_mats:
		var g: BaseMaterial3D = e[0]
		g.emission_energy_multiplier = P.lamp_lens
		g.emission = (e[1] as Color) if float(P.lamp_lens) > 0.0 else Color(0, 0, 0)
	for e in _window_mats:
		var g: BaseMaterial3D = e[0]
		g.emission_energy_multiplier = P.window
		g.emission = (e[1] as Color) * (P.window_tint as Color)
	for mm in _mist_mats:
		(mm as BaseMaterial3D).albedo_color = P.mist
	for e in _backdrop_mats:
		var b: BaseMaterial3D = e[0]
		b.emission_energy_multiplier = float(e[1]) * float(P.backdrop) * (1.0 if e[3] else 0.85)
		var tint: Color = e[2]
		if season == Season.WINTER and not e[3]:
			tint = (e[2] as Color).lerp(Color(0.78, 0.82, 0.88), 0.25)     # frosted foothills
		b.albedo_color = tint

## --- layer 2: road + sidewalks ------------------------------------------------------------

func _apply_surfaces(P: Dictionary) -> void:
	for m in _road_mats:
		for k in P.road:
			m.set_shader_parameter(k, P.road[k])
		_set_leaf_colors(m, P)
	for m in _walk_mats:
		for k in P.walk:
			m.set_shader_parameter(k, P.walk[k])
		_set_leaf_colors(m, P)

func _set_leaf_colors(m: ShaderMaterial, P: Dictionary) -> void:
	if P.has("leaves_ground"):
		m.set_shader_parameter("leaf_a", P.leaves_ground[0])
		m.set_shader_parameter("leaf_b", P.leaves_ground[1])
		m.set_shader_parameter("leaf_c", P.leaves_ground[2])

## --- layer 3: foliage, ground scatter, snow caps ----------------------------------------------

func _apply_foliage(P: Dictionary) -> void:
	for mi in _canopy_meshes:
		mi.visible = P.canopy
	for mi in _petal_meshes:
		mi.visible = P.petals
	for m in _canopy_mats:
		m.set_shader_parameter("recolor_amount", P.canopy_recolor)
		if P.has("leaf"):
			m.set_shader_parameter("leaf_a", P.leaf[0]); m.set_shader_parameter("leaf_b", P.leaf[1]); m.set_shader_parameter("leaf_c", P.leaf[2])
		m.set_shader_parameter("backlight_color", P.get("backlight", Color(1, 0.8, 0.86)))
		m.set_shader_parameter("atlas_mean_lum", 0.55)
	for m in _shrub_mats:
		m.set_shader_parameter("recolor_amount", P.shrub_recolor)
		if P.has("shrub"):
			m.set_shader_parameter("leaf_a", P.shrub[0]); m.set_shader_parameter("leaf_b", P.shrub[1]); m.set_shader_parameter("leaf_c", P.shrub[2])
		m.set_shader_parameter("backlight_color", P.get("backlight", Color(0.8, 0.5, 0.8)) if P.has("backlight") else Color(0.8, 0.5, 0.8))
		m.set_shader_parameter("atlas_mean_lum", 0.45)
		m.set_shader_parameter("palette_scale", 1.4)
	for m in _petal_mats:
		m.set_shader_parameter("recolor_amount", P.petal_recolor)
		if P.has("leaves_ground"):
			m.set_shader_parameter("leaf_a", P.leaves_ground[0]); m.set_shader_parameter("leaf_b", P.leaves_ground[1]); m.set_shader_parameter("leaf_c", P.leaves_ground[2])
		m.set_shader_parameter("palette_scale", 3.0)
	var sn: float = P.snow
	_snow_mat.set_shader_parameter("snow_amount", sn)
	for h in _snow_hosts:
		h.next_pass = _snow_mat if sn > 0.0 else null

## --- weather particles ----------------------------------------------------------------------

func _apply_weather(P: Dictionary) -> void:
	var want_rain: bool = bool(P.rain) and spring_rain and particle_scale > 0.0
	var want_snow: bool = bool(P.snowfall) and winter_snowfall and particle_scale > 0.0
	if (want_rain or want_snow) and _weather == null:
		_build_weather()
	if _rain:
		_rain.emitting = want_rain
		_rain.visible = want_rain
		if want_rain: _rain.restart()
	if _snowfall:
		_snowfall.emitting = want_snow
		_snowfall.visible = want_snow
		if want_snow: _snowfall.restart()

func _build_weather() -> void:
	_weather = Node3D.new()
	_weather.name = "SeasonWeather"
	_weather.top_level = true
	add_child(_weather)     # no owner: never saved into the scene
	var vp := get_viewport()
	var cam: Camera3D = vp.get_camera_3d() if vp else null
	if cam:
		var fwd := -cam.global_basis.z
		fwd.y = 0.0
		_weather.global_position = cam.global_position + fwd.normalized() * 14.0
	_rain = _make_particles("Rain", int(3400 * particle_scale), 1.1, Vector3(18, 0.5, 22), 10.0, true)
	_snowfall = _make_particles("Snowfall", int(3200 * particle_scale), 8.0, Vector3(16, 5.0, 20), 3.5, false)

func _make_particles(nm: String, amount: int, life: float, ext: Vector3, height: float, rain: bool) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.name = nm
	p.amount = maxi(amount, 1)
	p.lifetime = life
	p.preprocess = minf(life, 2.5)
	p.fixed_fps = 30
	p.local_coords = false
	p.visibility_aabb = AABB(Vector3(-40, -30, -40), Vector3(80, 60, 80))
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.position = Vector3(0, height, 0)
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = ext
	pm.direction = Vector3(0.08, -1, 0.03)
	pm.spread = 3.0 if rain else 20.0
	if rain:
		pm.initial_velocity_min = 8.5
		pm.initial_velocity_max = 10.5
		pm.gravity = Vector3(0, -2.0, 0)
		pm.scale_min = 0.7
		pm.scale_max = 1.2
	else:
		pm.initial_velocity_min = 0.4
		pm.initial_velocity_max = 0.9
		pm.gravity = Vector3(0.12, -0.25, 0.04)
		pm.turbulence_enabled = true
		pm.turbulence_noise_strength = 0.6
		pm.turbulence_noise_scale = 3.0
		pm.turbulence_influence_min = 0.04
		pm.turbulence_influence_max = 0.12
		pm.scale_min = 0.55
		pm.scale_max = 1.25
	p.process_material = pm
	var q := QuadMesh.new()
	var mat := StandardMaterial3D.new()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.disable_receive_shadows = true
	var tex := GradientTexture2D.new()
	tex.width = 32
	tex.height = 32
	var gr := Gradient.new()
	if rain:
		q.size = Vector2(0.008, 0.38)
		mat.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
		mat.billboard_keep_scale = true
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = Color(0.82, 0.86, 0.92, 0.3)
		tex.fill = GradientTexture2D.FILL_LINEAR
		tex.fill_from = Vector2(0, 0.5)
		tex.fill_to = Vector2(1, 0.5)
		gr.set_color(0, Color(1, 1, 1, 0)); gr.set_color(1, Color(1, 1, 1, 0))
		gr.add_point(0.5, Color(1, 1, 1, 1))
	else:
		q.size = Vector2(0.07, 0.07)
		mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		mat.albedo_color = Color(0.95, 0.96, 0.98, 0.95)
		mat.emission_enabled = true
		mat.emission = Color(0.5, 0.52, 0.56)
		mat.emission_energy_multiplier = 0.9
		mat.roughness = 1.0
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1.0, 0.5)
		gr.set_color(0, Color(1, 1, 1, 1)); gr.set_color(1, Color(1, 1, 1, 0))
		gr.add_point(0.45, Color(1, 1, 1, 0.85))
	tex.gradient = gr
	mat.albedo_texture = tex
	q.material = mat
	p.draw_pass_1 = q
	p.emitting = false
	_weather.add_child(p)
	return p
