class_name CurvedLogCourse
extends Node3D

## Curved cedar-log skate structures for Course 3 (Blender 5.3 GLBs) + the counter-push
## bend-taper trajectory that runs over the log roller (up ramp -> flat log deck -> down ramp)
## and along the banked log wall (tight bank -> tapered runout).
##
## The layout (centrelines, curvature raw vs counter-push-tapered, bank) is exported by
## blender/build_curved_logs.py into res://assets/curved_log_layout.json (Godot coords).

const RAMP_X := 13.4
const RAMP_A_Z := 7.6          # entry of the up-ramp
const WALL_ORIGIN := Vector3(12.6, 0.0, -9.6)
const RIDE_COURSE := 2.0      # ride line on the banked wall (log courses up from the foot)
## Lift the roller so the deck-log equators sit above the asphalt at both entries: otherwise the
## round logs are half buried and read as separated spikes with gaps between them.
const RAMP_LIFT := 0.17
const WEDGE_LEN := 1.35

var layout: Dictionary = {}
var ramp_prof: Array = []     # [{s, y, z, pitch, k_raw, k_tap}]
var wall_plan: Array = []
var ramp_len: float = 6.4
var deck_len: float = 1.3
var ramp_b_z: float = 0.0     # entry z of the mirrored down-ramp
var lip_h: float = 1.27
var wall_spacing: float = 0.279
var wall_r: float = 0.15

var path_pts: PackedVector3Array = PackedVector3Array()
var path_nrms: Array = []
var path_kraw: PackedFloat32Array = PackedFloat32Array()
var path_ktap: PackedFloat32Array = PackedFloat32Array()
var path_pitch: PackedFloat32Array = PackedFloat32Array()
var path_kgeom: PackedFloat32Array = PackedFloat32Array()
var path_zone: PackedFloat32Array = PackedFloat32Array()   # 0 flat, 1 ramp, 2 wall
var path_cum: PackedFloat32Array = PackedFloat32Array()
var path_total: float = 0.0

func build() -> void:
	var txt := FileAccess.get_file_as_string("res://assets/curved_log_layout.json")
	layout = JSON.parse_string(txt)
	var ramp: Dictionary = layout["ramp"]
	ramp_len = float(ramp["length"])
	deck_len = float(ramp["deck_len"])
	lip_h = float(ramp["lip_height"])
	for q in ramp["profile"]:
		var p: Array = q["p"]
		ramp_prof.append({"s": float(q["s"]), "y": float(p[1]), "z": float(p[2]),
			"pitch": deg_to_rad(float(q["pitch_deg"])), "k_raw": float(q["k_raw"]), "k_tap": float(q["k_tapered"])})
	var wall: Dictionary = layout["wall"]
	wall_spacing = float(wall["spacing"])
	wall_r = float(wall["log_d"]) * 0.5
	wall_plan = wall["plan"]
	var deck_end_local: float = float(ramp_prof[-1]["z"]) - deck_len
	ramp_b_z = RAMP_A_Z + 2.0 * deck_end_local

	var ramp_scn: PackedScene = load("res://assets/curved_log_ramp.glb")
	var wall_scn: PackedScene = load("res://assets/curved_log_wall.glb")
	_place(ramp_scn, "CurvedLogRamp_Up", Transform3D(Basis.IDENTITY, Vector3(RAMP_X, RAMP_LIFT, RAMP_A_Z)))
	_place(ramp_scn, "CurvedLogRamp_Down", Transform3D(Basis(Vector3.UP, PI), Vector3(RAMP_X, RAMP_LIFT, ramp_b_z)))
	_add_entry_wedge("LogRampEntryWedge", RAMP_A_Z, 1.0)
	_add_entry_wedge("LogRampExitWedge", ramp_b_z, -1.0)
	_place(wall_scn, "CurvedLogBankedWall", Transform3D(Basis.IDENTITY, WALL_ORIGIN))
	_build_trajectory()

func _place(scn: PackedScene, nm: String, xf: Transform3D) -> void:
	var inst: Node3D = scn.instantiate()
	inst.name = nm
	inst.transform = xf
	add_child(inst)
	for mi in _mesh_instances(inst):
		mi.create_trimesh_collision()
		for c in mi.get_children():
			if c is StaticBody3D:
				(c as StaticBody3D).collision_layer = 1
				(c as StaticBody3D).collision_mask = 1

## Timber approach wedge: asphalt -> lifted log entry (dir +1 = wedge lies on +Z side).
## Built from a built-in PrismMesh (clean generated normals/tangents) rotated so the
## slope runs along Z; collision is a matching trimesh StaticBody3D.
func _add_entry_wedge(nm: String, z_edge: float, dir: float) -> void:
	var hw := 2.12
	var pm := PrismMesh.new()
	pm.size = Vector3(WEDGE_LEN, RAMP_LIFT, hw * 2.0)
	pm.left_to_right = 0.0   # ridge on the -X side in prism space
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = pm
	# Rotate prism X -> world Z. dir +1: ridge (high edge) faces -Z (verified by raycast) (the ramp entry).
	var yaw := -PI * 0.5 if dir > 0.0 else PI * 0.5
	mi.transform = Transform3D(Basis(Vector3.UP, yaw), Vector3(RAMP_X, RAMP_LIFT * 0.5, z_edge + dir * WEDGE_LEN * 0.5))
	var mat := StandardMaterial3D.new()
	var alb: Texture2D = load("res://assets/textures/log_bark_albedo.png")
	if alb != null:
		mat.albedo_texture = alb
	mat.albedo_color = Color(0.70, 0.52, 0.38)
	mat.roughness = 0.85
	mat.uv1_scale = Vector3(1.4, 1.4, 1.4)
	mi.material_override = mat
	add_child(mi)
	mi.create_trimesh_collision()
	for c in mi.get_children():
		if c is StaticBody3D:
			(c as StaticBody3D).collision_layer = 1

func _mesh_instances(n: Node) -> Array:
	var out: Array = []
	if n is MeshInstance3D:
		out.append(n)
	for c in n.get_children():
		out.append_array(_mesh_instances(c))
	return out

# ---------------- ramp profile lookups (local arc length s) ----------------
func _ramp_lookup(s: float) -> Dictionary:
	var n := ramp_prof.size()
	s = clampf(s, 0.0, ramp_len)
	var f: float = s / ramp_len * float(n - 1)
	var i: int = clampi(int(floor(f)), 0, n - 2)
	var t: float = f - float(i)
	var a: Dictionary = ramp_prof[i]
	var b: Dictionary = ramp_prof[i + 1]
	return {
		"y": lerpf(a["y"], b["y"], t), "z": lerpf(a["z"], b["z"], t),
		"pitch": lerpf(a["pitch"], b["pitch"], t),
		"k_raw": lerpf(a["k_raw"], b["k_raw"], t), "k_tap": lerpf(a["k_tap"], b["k_tap"], t),
	}

## Surface of the log roller at world z (x near RAMP_X). Returns {hit, y, pitch, k_raw, k_tap}
func roller_at_z(z: float) -> Dictionary:
	var deck_start_z: float = RAMP_A_Z + float(ramp_prof[-1]["z"])
	var deck_end_z: float = deck_start_z - deck_len
	if z <= RAMP_A_Z and z >= deck_start_z:
		var q := _ramp_lookup(RAMP_A_Z - z)
		return {"hit": true, "y": float(q["y"]) + RAMP_LIFT, "pitch": q["pitch"], "k_raw": q["k_raw"], "k_tap": q["k_tap"]}
	if z < deck_start_z and z > deck_end_z:
		return {"hit": true, "y": lip_h + RAMP_LIFT, "pitch": 0.0, "k_raw": 0.0, "k_tap": 0.0}
	if z <= deck_end_z and z >= ramp_b_z:
		var q2 := _ramp_lookup(z - ramp_b_z)
		return {"hit": true, "y": float(q2["y"]) + RAMP_LIFT, "pitch": -float(q2["pitch"]), "k_raw": q2["k_raw"], "k_tap": q2["k_tap"]}
	if z > RAMP_A_Z and z <= RAMP_A_Z + WEDGE_LEN:
		return {"hit": true, "y": RAMP_LIFT * (1.0 - (z - RAMP_A_Z) / WEDGE_LEN), "pitch": atan2(RAMP_LIFT, WEDGE_LEN), "k_raw": 0.0, "k_tap": 0.0}
	if z < ramp_b_z and z >= ramp_b_z - WEDGE_LEN:
		return {"hit": true, "y": RAMP_LIFT * (1.0 - (ramp_b_z - z) / WEDGE_LEN), "pitch": -atan2(RAMP_LIFT, WEDGE_LEN), "k_raw": 0.0, "k_tap": 0.0}
	return {"hit": false, "y": 0.0, "pitch": 0.0, "k_raw": 0.0, "k_tap": 0.0}

# ---------------- wall lookups ----------------
func _wall_lookup_s(s_w: float) -> Dictionary:
	var n := wall_plan.size()
	var L: float = float(layout["wall"]["length"])
	s_w = clampf(s_w, 0.0, L)
	var f: float = s_w / L * float(n - 1)
	var i: int = clampi(int(floor(f)), 0, n - 2)
	var t: float = f - float(i)
	var a: Dictionary = wall_plan[i]
	var b: Dictionary = wall_plan[i + 1]
	var fa: Array = a["foot"]
	var fb: Array = b["foot"]
	var ia: Array = a["inward"]
	var ib: Array = b["inward"]
	var inward := Vector3(lerpf(ia[0], ib[0], t), 0.0, lerpf(ia[2], ib[2], t)).normalized()
	return {
		"foot": Vector3(lerpf(fa[0], fb[0], t), 0.0, lerpf(fa[2], fb[2], t)),
		"inward": inward,
		"bank": deg_to_rad(lerpf(float(a["bank_deg"]), float(b["bank_deg"]), t)),
		"k_raw": lerpf(float(a["k_raw"]), float(b["k_raw"]), t),
		"k_tap": lerpf(float(a["k_tapered"]), float(b["k_tapered"]), t),
	}

func wall_ride_point(s_w: float, course: float = RIDE_COURSE) -> Dictionary:
	var w := _wall_lookup_s(s_w)
	var bank: float = w["bank"]
	var outward: Vector3 = -(w["inward"] as Vector3)
	var d: float = course * wall_spacing
	var nrm: Vector3 = ((w["inward"] as Vector3) * sin(bank) + Vector3.UP * cos(bank)).normalized()
	var c: Vector3 = (w["foot"] as Vector3) + outward * (d * cos(bank)) + Vector3.UP * (wall_r + d * sin(bank))
	var p: Vector3 = c + nrm * (wall_r * 1.03)
	return {"p": p + WALL_ORIGIN, "n": nrm, "k_raw": w["k_raw"], "k_tap": w["k_tap"], "bank": bank}

## Nearest wall station for a world xz (coarse scan over plan samples).
func wall_nearest(x: float, z: float) -> Dictionary:
	var best_s: float = 0.0
	var best_d: float = 1e9
	var L: float = float(layout["wall"]["length"])
	var steps := 60
	for i in range(steps + 1):
		var s_w: float = L * float(i) / float(steps)
		var rp := wall_ride_point(s_w)
		var p: Vector3 = rp["p"]
		var dd: float = Vector2(p.x - x, p.z - z).length()
		if dd < best_d:
			best_d = dd
			best_s = s_w
	var res := wall_ride_point(best_s)
	res["dist"] = best_d
	res["s"] = best_s
	return res

# ---------------- tapered trajectory ----------------
func _add(p: Vector3, n: Vector3, k_raw: float, zone: float, k_tap: float = 0.0, pitch: float = 0.0) -> void:
	path_pts.append(p)
	path_nrms.append(n)
	path_kraw.append(k_raw)
	path_ktap.append(k_tap if zone > 0.0 else k_raw)
	path_pitch.append(pitch)
	path_zone.append(zone)

func _build_trajectory() -> void:
	var approach_z := 13.2
	var z := approach_z
	while z > RAMP_A_Z + WEDGE_LEN:
		_add(Vector3(RAMP_X, 0.0, z), Vector3.UP, 0.0, 0.0)
		z -= 0.3
	var pw := atan2(RAMP_LIFT, WEDGE_LEN)
	while z > RAMP_A_Z + 0.01:
		_add(Vector3(RAMP_X, RAMP_LIFT * (1.0 - (z - RAMP_A_Z) / WEDGE_LEN), z), Vector3(0.0, cos(pw), -sin(pw)), 0.0, 1.0, 0.0, pw)
		z -= 0.25
	# up ramp
	var s := 0.0
	while s <= ramp_len + 0.001:
		var q := _ramp_lookup(s)
		var pitch: float = q["pitch"]
		_add(Vector3(RAMP_X, float(q["y"]) + RAMP_LIFT, RAMP_A_Z + float(q["z"])), Vector3(0.0, cos(pitch), -sin(pitch)), q["k_raw"], 1.0, q["k_tap"], pitch)
		s += 0.2
	# deck
	var deck_start_z: float = RAMP_A_Z + float(ramp_prof[-1]["z"])
	z = deck_start_z - 0.2
	while z > deck_start_z - deck_len:
		_add(Vector3(RAMP_X, lip_h + RAMP_LIFT, z), Vector3.UP, 0.0, 1.0)
		z -= 0.2
	# down ramp (mirrored)
	s = ramp_len
	while s >= -0.001:
		var q2 := _ramp_lookup(s)
		var pitch2: float = -float(q2["pitch"])
		_add(Vector3(RAMP_X, float(q2["y"]) + RAMP_LIFT, ramp_b_z - float(q2["z"])), Vector3(0.0, cos(pitch2), -sin(pitch2)), q2["k_raw"], 1.0, q2["k_tap"], pitch2)
		s -= 0.2
	# flat connector from down-ramp exit to wall entry
	var w0 := wall_ride_point(0.0, 0.0)
	var w0p: Vector3 = w0["p"]
	var exit_z: float = ramp_b_z
	var pw2 := atan2(RAMP_LIFT, WEDGE_LEN)
	for j in range(1, 6):
		var zz: float = exit_z - WEDGE_LEN * float(j) / 5.0
		_add(Vector3(RAMP_X, RAMP_LIFT * (1.0 - float(j) / 5.0), zz), Vector3(0.0, cos(pw2), sin(pw2)), 0.0, 1.0, 0.0, -pw2)
	var conn_start := Vector3(RAMP_X, 0.0, exit_z - WEDGE_LEN - 0.2)
	var conn_end := Vector3(w0p.x, 0.0, w0p.z + 0.2)
	for i in range(1, 8):
		var t: float = float(i) / 8.0
		var p := conn_start.lerp(conn_end, t)
		# gentle lateral S into the wall foot
		p.x += 0.0
		_add(p, Vector3.UP, 0.0, 0.0)
	# banked wall ride line: climb onto the bank over the first 2.2 m, stay, ease down at runout
	var L: float = float(layout["wall"]["length"])
	var sw := 0.0
	while sw <= L + 0.001:
		var course: float = RIDE_COURSE * smoothstep(0.0, 2.4, sw) * (1.0 - 0.6 * smoothstep(L - 2.0, L, sw))
		var rp := wall_ride_point(sw, course)
		var blend: float = smoothstep(0.0, 2.4, sw)
		var nrm: Vector3 = (Vector3.UP).lerp(rp["n"], blend).normalized()
		_add(rp["p"], nrm, rp["k_raw"], 2.0 * blend, rp["k_tap"])
		sw += 0.25
	# runout straight
	var last: Vector3 = path_pts[path_pts.size() - 1]
	var prev: Vector3 = path_pts[path_pts.size() - 4]
	var dir: Vector3 = (last - prev)
	dir.y = 0.0
	dir = dir.normalized()
	for i in range(1, 8):
		_add(last + dir * 0.4 * float(i) + Vector3(0, 0, 0), Vector3.UP, 0.0, 0.0)

	# cumulative length + geometric signed plan curvature (+ = turning left)
	path_cum.resize(path_pts.size())
	path_cum[0] = 0.0
	for i in range(1, path_pts.size()):
		path_cum[i] = path_cum[i - 1] + path_pts[i].distance_to(path_pts[i - 1])
	path_total = path_cum[path_cum.size() - 1]
	path_kgeom.resize(path_pts.size())
	for i in range(path_pts.size()):
		var ia: int = maxi(0, i - 2)
		var ib: int = mini(path_pts.size() - 1, i + 2)
		if ib - ia < 2:
			path_kgeom[i] = 0.0
			continue
		var im: int = (ia + ib) / 2
		var t0: Vector3 = path_pts[im] - path_pts[ia]
		var t1: Vector3 = path_pts[ib] - path_pts[im]
		t0.y = 0.0
		t1.y = 0.0
		var ang: float = t0.signed_angle_to(t1, Vector3.UP)
		var ds: float = maxf(0.05, 0.5 * (t0.length() + t1.length()))
		path_kgeom[i] = ang / ds

func make_path3d() -> Path3D:
	var p := Path3D.new()
	p.name = "Path_Skate"
	var c := Curve3D.new()
	c.bake_interval = 0.1
	for pt in path_pts:
		c.add_point(pt)
	p.curve = c
	return p

func _index_at(d: float) -> int:
	var lo := 0
	var hi := path_cum.size() - 1
	while lo < hi:
		var mid := (lo + hi) / 2
		if path_cum[mid] < d:
			lo = mid + 1
		else:
			hi = mid
	return lo

## Sample the trajectory at baked distance d.
func sample(d: float) -> Dictionary:
	d = clampf(d, 0.0, path_total)
	var i := _index_at(d)
	var i0: int = maxi(0, i - 1)
	var t: float = 0.0
	if i > 0:
		var seg: float = path_cum[i] - path_cum[i0]
		t = 0.0 if seg < 1e-6 else (d - path_cum[i0]) / seg
	var p: Vector3 = path_pts[i0].lerp(path_pts[i], t)
	var n: Vector3 = (path_nrms[i0] as Vector3).lerp(path_nrms[i] as Vector3, t).normalized()
	return {
		"p": p, "n": n,
		"k_raw": lerpf(path_kraw[i0], path_kraw[i], t),
		"k_tap": lerpf(path_ktap[i0], path_ktap[i], t),
		"pitch": lerpf(path_pitch[i0], path_pitch[i], t),
		"k_geom": lerpf(path_kgeom[i0], path_kgeom[i], t),
		"zone": maxf(path_zone[i0], path_zone[i]) if t < 0.5 else maxf(path_zone[i], path_zone[i0]),
	}

## Ribbon height: highest surface under (x, z) from the analytic log layout / terrain.
func surface_height(x: float, z: float, terrain_h: float) -> float:
	var h := terrain_h
	if absf(x - RAMP_X) <= 2.1:
		var r := roller_at_z(z)
		if r["hit"]:
			h = maxf(h, float(r["y"]) + 0.012)
	var wn := wall_nearest(x, z)
	if float(wn["dist"]) < 0.55:
		h = maxf(h, (wn["p"] as Vector3).y)
	return h
