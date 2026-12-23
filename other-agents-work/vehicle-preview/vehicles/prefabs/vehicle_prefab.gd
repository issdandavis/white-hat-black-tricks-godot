extends Node3D
## Harbor End vehicle prefab helper (Graphy 2). Finds meshes by material name, so it survives re-imports.
## - set_variant(i) / variant: swaps the "paint" (or bus "paint_cream") body material for a colour preset.
## - set_night(true): headlights on (warm/LED white), tail lights on (red), bus destination sign lit.
## - set_braking(true): tail lights brighter.
## Wheels are separate nodes named Wheel_FL / Wheel_FR / Wheel_RL / Wheel_RR, origins at wheel centres.
## Car wheels spin about local X; bus wheels spin about local Z (bus faces +X).

@export var variant := 0:
	set(v):
		variant = v
		if is_inside_tree():
			_apply_variant()
@export var night := false:
	set(v):
		night = v
		if is_inside_tree():
			_apply_lights()

## colour presets: [albedo, metallic, roughness]
var palette: Array = []
const PALETTES := {
	"bus_harbor_loop": [[Color(0.91, 0.87, 0.76), 0.2, 0.38], [Color(0.93, 0.94, 0.94), 0.2, 0.3], [Color(0.1, 0.17, 0.34), 0.35, 0.32]],
	"car_compact_sedan": [[Color(0.7, 0.72, 0.73), 0.45, 0.34], [Color(0.5, 0.1, 0.09), 0.25, 0.5], [Color(0.12, 0.24, 0.48), 0.35, 0.38]],
	"car_harbor_pickup": [[Color(0.88, 0.88, 0.86), 0.2, 0.4], [Color(0.62, 0.27, 0.1), 0.2, 0.52], [Color(0.08, 0.3, 0.33), 0.35, 0.36]],
	"car_pnw_wagon": [[Color(0.7, 0.72, 0.73), 0.45, 0.3], [Color(0.12, 0.26, 0.18), 0.4, 0.32], [Color(0.45, 0.36, 0.24), 0.4, 0.36]],
	"car_trade_van": [[Color(0.9, 0.9, 0.89), 0.15, 0.38], [Color(0.42, 0.44, 0.46), 0.3, 0.42], [Color(0.14, 0.28, 0.52), 0.3, 0.36]],
}

var _braking := false

func _ready() -> void:
	if palette.is_empty():
		palette = PALETTES.get(String(name).split("_variant")[0], [])
	_apply_variant()
	_apply_lights()

func set_variant(i: int) -> void:
	variant = i

func set_night(on: bool) -> void:
	night = on

func set_braking(on: bool) -> void:
	_braking = on
	_apply_lights()

func body_mesh() -> MeshInstance3D:
	return find_child("Body", true, false) as MeshInstance3D

func wheels() -> Array:
	var out := []
	for n in ["Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"]:
		var w := find_child(n, true, false)
		if w:
			out.append(w)
	return out

func _surfaces_named(mi: MeshInstance3D, prefix: String) -> Array:
	var out := []
	if mi == null or mi.mesh == null:
		return out
	for i in mi.mesh.get_surface_count():
		var m := mi.mesh.surface_get_material(i)
		if m and m.resource_name.begins_with(prefix):
			out.append(i)
	return out

func _apply_variant() -> void:
	if palette.is_empty():
		return
	var mi := body_mesh()
	if mi == null:
		return
	var p: Array = palette[clampi(variant, 0, palette.size() - 1)]
	var m := StandardMaterial3D.new()
	m.albedo_color = p[0]
	m.metallic = p[1]
	m.roughness = p[2]
	m.clearcoat_enabled = true
	m.clearcoat = 0.6
	m.clearcoat_roughness = 0.1
	for i in _surfaces_named(mi, "paint"):
		var src := mi.mesh.surface_get_material(i)
		# only the main body paint; keep livery stripes (paint_accent) and bus cream unless palette says bus
		if src.resource_name == "paint" or (src.resource_name == "paint_cream" and has_meta("bus")):
			mi.set_surface_override_material(i, m)

func _set_emis(mi: MeshInstance3D, mat_name: String, energy: float, col: Color) -> void:
	if mi == null or mi.mesh == null:
		return
	for i in mi.mesh.get_surface_count():
		var src := mi.mesh.surface_get_material(i)
		if src and src.resource_name == mat_name:
			var m: StandardMaterial3D = (src as StandardMaterial3D).duplicate()
			m.emission_enabled = true
			m.emission = col
			m.emission_energy_multiplier = energy
			if m.emission_texture == null and src is StandardMaterial3D and (src as StandardMaterial3D).albedo_texture and mat_name.begins_with("dest"):
				m.emission_texture = (src as StandardMaterial3D).albedo_texture
			mi.set_surface_override_material(i, m)

func _apply_lights() -> void:
	var mi := body_mesh()
	# night lighting rule: headlights warm-white / LED, tail lights red
	_set_emis(mi, "headlight", 4.0 if night else 0.15, Color(1.0, 0.95, 0.86))
	_set_emis(mi, "taillight", (5.0 if _braking else 2.6) if night else (1.2 if _braking else 0.25), Color(1.0, 0.06, 0.04))
	_set_emis(mi, "dest_sign", 2.2 if night else 1.2, Color(1.0, 1.0, 1.0))
