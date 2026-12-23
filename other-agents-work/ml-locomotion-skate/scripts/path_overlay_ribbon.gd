class_name PathOverlayRibbon
extends Node3D

## Builds a glowing cyan-blue holographic path ribbon + directional chevrons
## hugging the terrain along a Path3D spline (matching the Harbor End path overlay look).

@export var ribbon_width: float = 0.78
@export var hover_offset: float = 0.042
@export var sample_step: float = 0.25
@export var chevron_spacing: float = 1.65

var _ribbon_mesh_inst: MeshInstance3D
var _chevron_mesh_inst: MeshInstance3D

func build_from_path(path3d: Path3D, height_fn: Callable) -> void:
	for c in get_children():
		c.queue_free()

	var curve: Curve3D = path3d.curve
	if curve == null or curve.get_baked_length() < 0.2:
		return

	var total_len: float = curve.get_baked_length()
	var n_steps: int = maxi(8, int(ceil(total_len / sample_step)))
	var path_xf: Transform3D = path3d.global_transform

	# 1. Main glowing cyan translucent ribbon + crisp glowing edge rails
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)

	var prev_l := Vector3.ZERO
	var prev_r := Vector3.ZERO
	var has_prev: bool = false

	for i in range(n_steps + 1):
		var d: float = (float(i) / float(n_steps)) * total_len
		var p_local: Vector3 = curve.sample_baked(d)
		var p_world: Vector3 = path_xf * p_local
		var d_next: float = minf(total_len, d + 0.15)
		var d_prev: float = maxf(0.0, d - 0.15)
		var tangent: Vector3 = ((path_xf * curve.sample_baked(d_next)) - (path_xf * curve.sample_baked(d_prev)))
		tangent.y = 0.0
		if tangent.length_squared() < 1e-6:
			tangent = Vector3.FORWARD
		tangent = tangent.normalized()
		var right: Vector3 = tangent.cross(Vector3.UP).normalized()

		var p_l: Vector3 = p_world - right * (ribbon_width * 0.5)
		var p_r: Vector3 = p_world + right * (ribbon_width * 0.5)
		p_l.y = float(height_fn.call(p_l.x, p_l.z)) + hover_offset
		p_r.y = float(height_fn.call(p_r.x, p_r.z)) + hover_offset

		if has_prev:
			var v0: float = float(i - 1) * 0.25
			var v1: float = float(i) * 0.25
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(0.0, v0)); st.add_vertex(to_local(prev_l))
			st.set_uv(Vector2(1.0, v0)); st.add_vertex(to_local(prev_r))
			st.set_uv(Vector2(1.0, v1)); st.add_vertex(to_local(p_r))

			st.set_uv(Vector2(0.0, v0)); st.add_vertex(to_local(prev_l))
			st.set_uv(Vector2(1.0, v1)); st.add_vertex(to_local(p_r))
			st.set_uv(Vector2(0.0, v1)); st.add_vertex(to_local(p_l))

		prev_l = p_l
		prev_r = p_r
		has_prev = true

	var ribbon_mat := StandardMaterial3D.new()
	ribbon_mat.albedo_color = Color(0.18, 0.85, 1.0, 0.44)
	ribbon_mat.emission_enabled = true
	ribbon_mat.emission = Color(0.12, 0.78, 1.0, 1.0)
	ribbon_mat.emission_energy_multiplier = 2.6
	ribbon_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ribbon_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ribbon_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	_ribbon_mesh_inst = MeshInstance3D.new()
	_ribbon_mesh_inst.mesh = st.commit()
	_ribbon_mesh_inst.material_override = ribbon_mat
	add_child(_ribbon_mesh_inst)

	# 2. Bright glowing directional chevrons & edge strips along the spline
	var cst := SurfaceTool.new()
	cst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var d_cur: float = 0.8
	while d_cur < total_len - 0.5:
		var pc: Vector3 = path_xf * curve.sample_baked(d_cur)
		var pn: Vector3 = path_xf * curve.sample_baked(minf(total_len, d_cur + 0.25))
		var fwd: Vector3 = (pn - pc)
		fwd.y = 0.0
		if fwd.length_squared() < 1e-6:
			fwd = Vector3.FORWARD
		fwd = fwd.normalized()
		var rgt: Vector3 = fwd.cross(Vector3.UP).normalized()

		# Chevron arrow vertices
		var hw: float = ribbon_width * 0.36
		var tip: Vector3 = pc + fwd * 0.32
		var back_c: Vector3 = pc + fwd * 0.14
		var lw_o: Vector3 = pc - rgt * hw - fwd * 0.06
		var lw_i: Vector3 = pc - rgt * (hw * 0.65) - fwd * 0.16
		var rw_o: Vector3 = pc + rgt * hw - fwd * 0.06
		var rw_i: Vector3 = pc + rgt * (hw * 0.65) - fwd * 0.16

		for v_ref in [tip, back_c, lw_o, lw_i, rw_o, rw_i]:
			pass
		tip.y = float(height_fn.call(tip.x, tip.z)) + hover_offset + 0.015
		back_c.y = float(height_fn.call(back_c.x, back_c.z)) + hover_offset + 0.015
		lw_o.y = float(height_fn.call(lw_o.x, lw_o.z)) + hover_offset + 0.015
		lw_i.y = float(height_fn.call(lw_i.x, lw_i.z)) + hover_offset + 0.015
		rw_o.y = float(height_fn.call(rw_o.x, rw_o.z)) + hover_offset + 0.015
		rw_i.y = float(height_fn.call(rw_i.x, rw_i.z)) + hover_offset + 0.015

		# Left wing
		cst.set_normal(Vector3.UP)
		cst.add_vertex(to_local(tip)); cst.add_vertex(to_local(lw_o)); cst.add_vertex(to_local(lw_i))
		cst.add_vertex(to_local(tip)); cst.add_vertex(to_local(lw_i)); cst.add_vertex(to_local(back_c))
		# Right wing
		cst.add_vertex(to_local(tip)); cst.add_vertex(to_local(back_c)); cst.add_vertex(to_local(rw_i))
		cst.add_vertex(to_local(tip)); cst.add_vertex(to_local(rw_i)); cst.add_vertex(to_local(rw_o))

		d_cur += chevron_spacing

	var chev_mat := StandardMaterial3D.new()
	chev_mat.albedo_color = Color(0.75, 0.96, 1.0, 0.92)
	chev_mat.emission_enabled = true
	chev_mat.emission = Color(0.55, 0.95, 1.0, 1.0)
	chev_mat.emission_energy_multiplier = 4.2
	chev_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	chev_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	chev_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	_chevron_mesh_inst = MeshInstance3D.new()
	_chevron_mesh_inst.mesh = cst.commit()
	_chevron_mesh_inst.material_override = chev_mat
	add_child(_chevron_mesh_inst)

## Build the ribbon + chevrons directly on a 3D sample polyline with surface normals
## (used for the curved-log roller ramp and banked log wall, where the path leaves the ground).
func build_from_samples(pts: PackedVector3Array, nrms: Array) -> void:
	for c in get_children():
		c.queue_free()
	var n := pts.size()
	if n < 3:
		return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cst := SurfaceTool.new()
	cst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var prev_l := Vector3.ZERO
	var prev_r := Vector3.ZERO
	var dist := 0.0
	var next_chev := 0.8
	var total := 0.0
	for i in range(1, n):
		total += pts[i].distance_to(pts[i - 1])
	for i in range(n):
		var nrm: Vector3 = (nrms[i] as Vector3).normalized()
		var ia: int = maxi(0, i - 1)
		var ib: int = mini(n - 1, i + 1)
		var tang: Vector3 = pts[ib] - pts[ia]
		tang = (tang - nrm * tang.dot(nrm))
		if tang.length_squared() < 1e-8:
			tang = Vector3.FORWARD
		tang = tang.normalized()
		var side: Vector3 = tang.cross(nrm).normalized()
		var c0: Vector3 = pts[i] + nrm * hover_offset
		var pl: Vector3 = c0 - side * ribbon_width * 0.5
		var pr: Vector3 = c0 + side * ribbon_width * 0.5
		if i > 0:
			dist += pts[i].distance_to(pts[i - 1])
			st.set_normal(nrm)
			st.add_vertex(to_local(prev_l)); st.add_vertex(to_local(prev_r)); st.add_vertex(to_local(pr))
			st.add_vertex(to_local(prev_l)); st.add_vertex(to_local(pr)); st.add_vertex(to_local(pl))
		prev_l = pl
		prev_r = pr
		if dist >= next_chev and dist < total - 0.5:
			next_chev += chevron_spacing
			var hw: float = ribbon_width * 0.36
			var lift: Vector3 = nrm * 0.015
			var tip: Vector3 = c0 + tang * 0.32 + lift
			var back_c: Vector3 = c0 + tang * 0.14 + lift
			var lw_o: Vector3 = c0 - side * hw - tang * 0.06 + lift
			var lw_i: Vector3 = c0 - side * (hw * 0.65) - tang * 0.16 + lift
			var rw_o: Vector3 = c0 + side * hw - tang * 0.06 + lift
			var rw_i: Vector3 = c0 + side * (hw * 0.65) - tang * 0.16 + lift
			cst.set_normal(nrm)
			cst.add_vertex(to_local(tip)); cst.add_vertex(to_local(lw_o)); cst.add_vertex(to_local(lw_i))
			cst.add_vertex(to_local(tip)); cst.add_vertex(to_local(lw_i)); cst.add_vertex(to_local(back_c))
			cst.add_vertex(to_local(tip)); cst.add_vertex(to_local(back_c)); cst.add_vertex(to_local(rw_i))
			cst.add_vertex(to_local(tip)); cst.add_vertex(to_local(rw_i)); cst.add_vertex(to_local(rw_o))

	var ribbon_mat := StandardMaterial3D.new()
	ribbon_mat.albedo_color = Color(0.18, 0.85, 1.0, 0.5)
	ribbon_mat.emission_enabled = true
	ribbon_mat.emission = Color(0.12, 0.78, 1.0, 1.0)
	ribbon_mat.emission_energy_multiplier = 2.6
	ribbon_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ribbon_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ribbon_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_ribbon_mesh_inst = MeshInstance3D.new()
	_ribbon_mesh_inst.mesh = st.commit()
	_ribbon_mesh_inst.material_override = ribbon_mat
	add_child(_ribbon_mesh_inst)

	var chev_mat := StandardMaterial3D.new()
	chev_mat.albedo_color = Color(0.75, 0.96, 1.0, 0.92)
	chev_mat.emission_enabled = true
	chev_mat.emission = Color(0.55, 0.95, 1.0, 1.0)
	chev_mat.emission_energy_multiplier = 4.2
	chev_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	chev_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	chev_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_chevron_mesh_inst = MeshInstance3D.new()
	_chevron_mesh_inst.mesh = cst.commit()
	_chevron_mesh_inst.material_override = chev_mat
	add_child(_chevron_mesh_inst)
