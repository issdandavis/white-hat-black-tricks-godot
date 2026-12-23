class_name RouteNet
extends Node3D
## HarborNet "route view": every edge you can grind, climb onto or vault over
## is registered here and drawn as a thin glowing strip (our coral-pink, not
## Mirror's Edge red). V / D-pad up turns the full route view on (brighter +
## pulsing + a light screen overlay). The skateboard grinds and the parkour
## mantle both ask this registry for the nearest edge.
##
## kinds: "rail"  grind only (thin)            "ledge" grind + climb onto its top
##        "climb" climb onto (roof / wall top)  "vault" hop over (railings)

const ROUTE := Color(1.0, 0.24, 0.42)
var edges: Array = []          # [{a, b, kind}]
var _mat: StandardMaterial3D
var _mat_climb: StandardMaterial3D
var view_on := false
var _t := 0.0

func _ready() -> void:
	_mat = _make(ROUTE)
	_mat_climb = _make(Color(1.0, 0.55, 0.35))

func _make(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = 0.9
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return m

func add(a: Vector3, b: Vector3, kind := "ledge", draw := true) -> void:
	edges.append({"a": a, "b": b, "kind": kind})
	if not draw or a.distance_to(b) < 0.05:
		return
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	var len := a.distance_to(b)
	var thick := 0.07 if kind == "rail" else 0.05
	bm.size = Vector3(thick, thick, len)
	mi.mesh = bm
	mi.material_override = _mat_climb if kind == "climb" else _mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var mid := (a + b) * 0.5 + Vector3(0, 0.03, 0)
	var up := Vector3.UP if absf((b - a).normalized().dot(Vector3.UP)) < 0.95 else Vector3.FORWARD
	mi.transform = Transform3D(Basis.looking_at(b - a, up), mid)

## Top edges of an axis-aligned box (all four sides).
func add_box_top(center: Vector3, size: Vector3, kind := "ledge") -> void:
	var y := center.y + size.y * 0.5
	var hx := size.x * 0.5
	var hz := size.z * 0.5
	var c := [Vector3(center.x - hx, y, center.z - hz), Vector3(center.x + hx, y, center.z - hz),
		Vector3(center.x + hx, y, center.z + hz), Vector3(center.x - hx, y, center.z + hz)]
	for i in 4:
		add(c[i], c[(i + 1) % 4], kind)

## Nearest point on any edge of the given kinds. Returns {} or
## {edge, point, t, dir, dist_h, dy} where dy = edge height - from.y.
func nearest(from: Vector3, kinds: Array, max_h := 1.0, dy_min := -1000.0, dy_max := 1000.0) -> Dictionary:
	var best := {}
	var bd := max_h
	for e in edges:
		if not kinds.has(e["kind"]):
			continue
		var a: Vector3 = e["a"]
		var b: Vector3 = e["b"]
		var ab := b - a
		var flat := Vector2(ab.x, ab.z)
		var t := 0.0
		if flat.length_squared() > 0.0001:
			t = clampf(Vector2(from.x - a.x, from.z - a.z).dot(flat) / flat.length_squared(), 0.0, 1.0)
		var p := a + ab * t
		var dh := Vector2(from.x - p.x, from.z - p.z).length()
		if p.y - from.y < dy_min or p.y - from.y > dy_max:
			continue
		if dh < bd:
			bd = dh
			best = {"edge": e, "point": p, "t": t, "dir": ab.normalized(), "dist_h": dh, "dy": p.y - from.y}
	return best

func set_view(on: bool) -> void:
	view_on = on

func _process(delta: float) -> void:
	_t += delta
	var e := 0.9
	if view_on:
		e = 2.6 + 1.2 * sin(_t * 5.0)
	_mat.emission_energy_multiplier = e
	_mat_climb.emission_energy_multiplier = e * 0.85
