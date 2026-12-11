class_name StreetDensity
extends RefCounted
## Looks pass §5: denser streets with things the town lacked: wooden utility poles with sagging wires
## on the back streets, parking meters on Front St, bollards and stop signs at the crossings.
## Visual only (no colliders), chunked MultiMeshes with tiered visibility ranges, fixed seed.

const VIS := {"low": 40.0, "medium": 60.0, "high": 90.0}
const BACK := ["Ridge Rd", "Yard Rd", "Shore Dr", "Larkspur Ave", "Mill St", "Upper St", "Dock Rd"]
static var mmis: Array = []

static func _mesh_box(size: Vector3, off: Vector3) -> Array:
	return [size, off]

static func _kit_pole() -> ArrayMesh:
	var k := ArtKit.new()
	k.cyl(Vector3.ZERO, 0.13, 9.0, Color("#6B5440"), 7, 0.11)           # 9 m wooden pole
	k.box(Vector3(0, 8.3, 0), Vector3(1.6, 0.1, 0.1), Color("#5A4636"))  # cross arm
	for x in [-0.7, 0.0, 0.7]:
		k.box(Vector3(x, 8.4, 0), Vector3(0.05, 0.1, 0.05), Color("#D8D2C8"))   # insulators
	return k.mesh()

static func _kit_meter() -> ArrayMesh:
	var k := ArtKit.new()
	k.cyl(Vector3.ZERO, 0.035, 1.1, Color("#3A3F46"), 6)
	k.box(Vector3(0, 1.22, 0), Vector3(0.16, 0.26, 0.12), Color("#5E6A73"))
	k.box(Vector3(0, 1.27, 0.062), Vector3(0.1, 0.08, 0.01), Color("#C9D3D6"))
	return k.mesh()

static func _kit_bollard() -> ArrayMesh:
	var k := ArtKit.new()
	k.cyl(Vector3.ZERO, 0.11, 0.9, Color("#3B3E44"), 8)
	k.cyl(Vector3(0, 0.72, 0), 0.115, 0.06, Color("#E8C547"), 8)
	return k.mesh()

static func _kit_stop() -> ArrayMesh:
	var k := ArtKit.new()
	k.cyl(Vector3.ZERO, 0.035, 2.4, Color("#8A8F96"), 6)
	k.box(Vector3(0, 2.1, 0.04), Vector3(0.7, 0.7, 0.03), Color("#B3261E"))      # 0.7 m stop plate at 2.1 m
	return k.mesh()

static func _wire_mesh() -> ArrayMesh:
	# one sagging span along +X from 0 to 1 (scaled per span), 3 wires, r 0.012
	var k := ArtKit.new()
	for z in [-0.7, 0.0, 0.7]:
		for s in 6:
			var t0 := s / 6.0
			var t1 := (s + 1) / 6.0
			var y0 := -0.03 * 4.0 * t0 * (1.0 - t0)
			var y1 := -0.03 * 4.0 * t1 * (1.0 - t1)
			k.tube(Vector3(t0, y0, z), Vector3(t1, y1, z), 0.012, Color("#1E1E22"), 4)
	return k.mesh()

static func build(town: TownBuilder, q: String) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5150
	var lists := {"pole": [], "meter": [], "bollard": [], "stop": [], "wire": []}
	for r in TownData.ROADS:
		var a := Vector2(r[0], r[1])
		var b := Vector2(r[2], r[3])
		var w: float = r[4]
		var nm: String = r[5]
		var dir := (b - a).normalized()
		var side := Vector2(-dir.y, dir.x)
		var len := a.distance_to(b)
		if nm in BACK:
			var prev := Vector3.INF
			var k := 14.0
			while k < len - 10.0:
				var p := a + dir * k + side * (w * 0.5 + 2.6)
				var gp := Vector3(p.x, TownData.ground_y(p.x, p.y), p.y)
				var yaw := atan2(-dir.y, dir.x)
				lists["pole"].append(Transform3D(Basis(Vector3.UP, yaw + PI / 2), gp))
				if prev != Vector3.INF:
					var span := gp - prev
					var hl := Vector2(span.x, span.z).length()
					var bs := Basis(Vector3.UP, atan2(-span.z, span.x))
					bs = bs * Basis(Vector3.BACK, atan2(span.y, hl))
					lists["wire"].append(Transform3D(bs.scaled_local(Vector3(span.length(), span.length(), 1.0)), prev + Vector3(0, 8.4, 0)))
				prev = gp
				k += 32.0
		if nm == "Front St":
			var k2 := 8.0
			while k2 < len - 8.0:
				var x := a.x + dir.x * k2
				if not (x > -30.0 and x < 12.0):     # keep Cafe Row's stop, cafe tables and shelter clear
					for sgn in [-1.0, 1.0]:
						var p2: Vector2 = a + dir * k2 + side * float(sgn) * (w * 0.5 + 0.45)
						lists["meter"].append(Transform3D(Basis(Vector3.UP, 0.0 if sgn > 0 else PI), Vector3(p2.x, TownData.ground_y(p2.x, p2.y), p2.y)))
				k2 += 10.0 + rng.randf_range(-1.0, 1.0)
	# crossings: bollards at each corner, a stop sign on one corner per crossing
	for hr in TownData.ROADS:
		if absf(float(hr[1]) - float(hr[3])) > 0.01:
			continue
		for vr in TownData.ROADS:
			if absf(float(vr[0]) - float(vr[2])) > 0.01:
				continue
			var x: float = vr[0]
			var z: float = hr[1]
			if x < minf(hr[0], hr[2]) - 0.1 or x > maxf(hr[0], hr[2]) + 0.1 or z < minf(vr[1], vr[3]) - 0.1 or z > maxf(vr[1], vr[3]) + 0.1:
				continue
			var hw := float(vr[4]) * 0.5 + 0.6
			var hd := float(hr[4]) * 0.5 + 0.6
			for c in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
				for j in 3:
					var p := Vector2(x + float(c.x) * (hw + 0.2 + j * 1.2), z + float(c.y) * hd)
					lists["bollard"].append(Transform3D(Basis(), Vector3(p.x, TownData.ground_y(p.x, p.y), p.y)))
			var sp := Vector2(x + hw + 0.3, z + hd + 0.3)
			if TrafficNet.signal_points().any(func(q): return (q as Vector2).distance_to(Vector2(x, z)) < 1.0):
				continue      # Dec 11: this crossing has traffic lights (scripts/traffic/traffic.gd)
			lists["stop"].append(Transform3D(Basis(Vector3.UP, PI * 0.25), Vector3(sp.x, TownData.ground_y(sp.x, sp.y), sp.y)))
	var meshes := {"pole": _kit_pole(), "meter": _kit_meter(), "bollard": _kit_bollard(), "stop": _kit_stop(), "wire": _wire_mesh()}
	var vc := ArtKit.vc_mat()
	for key in lists:
		var by_chunk := {}
		for t in lists[key]:
			var ch := town.chunk_at(t.origin.x, t.origin.z)
			if not by_chunk.has(ch):
				by_chunk[ch] = []
			by_chunk[ch].append(t)
		for ch in by_chunk:
			var arr: Array = by_chunk[ch]
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = meshes[key]
			mm.instance_count = arr.size()
			for i in arr.size():
				mm.set_instance_transform(i, arr[i])
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = vc
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if key == "pole" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end_margin = 8.0
			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			mi.set_meta("far", key in ["pole", "wire"])
			(ch as Node3D).add_child(mi)
			mmis.append(mi)
		print("DENSITY ", key, " ", lists[key].size())
	apply_quality(q)

static func apply_quality(q: String) -> void:
	for mi in mmis:
		if is_instance_valid(mi):
			mi.visibility_range_end = VIS.get(q, 60.0) * (2.0 if mi.get_meta("far") else 1.0)
