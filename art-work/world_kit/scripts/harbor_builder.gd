## HarborBuilder — Harbor End waterfront layer for the Graphy 2 World Graphics Kit (Dec 11 2026, ours).
## Reads districts/harbor_layout.json (made by tools/harbor_build.py from OUR heightmap with the "how roads work" rules) and builds:
##   - the harbour / strait water plane (shaders/harbor_water.gdshader) at the sea level;
##   - road ribbons (asphalt / gravel / trail / alley) with trimesh colliders, raised sidewalks + curbs on the flat grid
##     (they simply end where the grid ends), bridge decks + rails wherever a road crosses a dip (creek / inlet);
##   - Lantern Pier (deck segments, lamps, Gull Tower), the pier plaza (skate ledges, benches), promenade rail along the seawall;
##   - Strait Ferry slip + terminal with the docked M/V Salt Kestrel; a distant ferry + wake and island-city lights (skyline only);
##   - Snug Harbor marina floats + boats; Hookline Spit: gravel road (skateable collider), driftwood beach, Hookline Light;
##   - the two first jobs (Gull & Grind cafe, Hookline Auto) as walk-in buildings: interior lights (bake static), a
##     Marker3D work station per job in group "wk_job_station" (meta job_id) for the job loop, porch/shop lights;
##   - street lamps mixed by bulb (sodium 2100 K, LED 3000 / 4000 K, porch 2700 K) in group "wk_sodium_light" (on at night).
## The moon is yellow-white (WorldLighting). Set the toggles below to switch parts off; set use_harbor_kit=false on the root for pre-harbor.
extends Node3D

const KIT := "res://world_kit"
@export var build_water := true
@export var build_roads := true
@export var build_waterfront := true
@export var build_spit := true
@export var build_jobs := true
@export var build_skyline := true
@export var lamp_lights := true
@export var light_fade_begin := 160.0
@export var lightmap_gi := true          # adds a LightmapGI node (unbaked) so Codet can bake the job interiors

var heightmap: WKHeightmap
var L := {}
var catalog := {}
var sea := -3.0
var stats := {"roads": 0, "road_tris": 0, "lamps": 0, "lights": 0, "pier_segments": 0, "props": 0, "jobs": 0, "bridges": 0}
var _mats := {}
var _lens := {}
var lighting: Node

static func load_layout() -> Dictionary:
	var p := KIT + "/districts/harbor_layout.json"
	if not FileAccess.file_exists(p): return {}
	return JSON.parse_string(FileAccess.get_file_as_string(p))

## foliage keep-outs: pier root, plaza, jobs, ferry, marina root, lots ([[Vector2, r], ...])
static func clearings_from(l: Dictionary) -> Array:
	var out := []
	if l.is_empty(): return out
	for lot in l.get("lots", []): out.append([Vector2(lot.xz[0], lot.xz[1]), float(lot.r) + 3.0])
	var wf: Dictionary = l.get("waterfront", {})
	if wf.has("plaza"): out.append([Vector2(wf.plaza.centre[0], wf.plaza.centre[1]), 28.0])
	if wf.has("ferry"): out.append([Vector2(wf.ferry.root[0], wf.ferry.root[1]), 30.0])
	var sp: Dictionary = l.get("spit", {})
	if sp.has("light"): out.append([Vector2(sp.light.xz[0], sp.light.xz[1]), 12.0])
	return out

func _ready() -> void:
	var root := get_parent()
	heightmap = root.get("heightmap") if root and root.get("heightmap") else WKHeightmap.load_default()
	lighting = root.get_node_or_null("WorldLighting") if root else null
	L = load_layout()
	if L.is_empty():
		push_warning("HarborBuilder: no districts/harbor_layout.json"); return
	sea = float(L.get("sea_y", -3.0))
	var cat = JSON.parse_string(FileAccess.get_file_as_string(KIT + "/prop_catalog.json"))
	for p in cat.get("props", []): catalog[p.id] = p
	if build_water: _water()
	if build_roads: _roads()
	if build_waterfront: _waterfront()
	if build_spit: _spit()
	if build_jobs: _jobs()
	if build_roads: _lamps()
	if build_skyline: _skyline()
	if lightmap_gi:
		var lm := LightmapGI.new(); lm.name = "HarborLightmapGI"; lm.quality = LightmapGI.BAKE_QUALITY_MEDIUM; lm.bounces = 2
		lm.directional = true; lm.texel_scale = 1.0; add_child(lm)
	print("HarborBuilder: ", stats)

func y_at(x: float, z: float) -> float: return heightmap.height_at(x, z)
func _tex(n: String) -> Texture2D: return load(KIT + "/props/textures/%s.png" % n)
func _inst(id: String) -> Node3D:
	var ps: PackedScene = load(KIT + "/props/%s.glb" % id)
	if ps == null:
		push_error("HarborBuilder: missing prop %s" % id); return null
	stats.props += 1
	return ps.instantiate()
func _place(parent: Node3D, id: String, p: Vector3, rot_y: float, s := 1.0) -> Node3D:
	var n := _inst(id)
	if n == null: return null
	parent.add_child(n); n.position = p; n.rotation.y = rot_y
	if s != 1.0: n.scale = Vector3.ONE * s
	return n

# ---------------- materials ----------------
func _mat(kind: String) -> StandardMaterial3D:
	if _mats.has(kind): return _mats[kind]
	var m := StandardMaterial3D.new(); m.resource_name = "harbor_" + kind
	m.uv1_triplanar = true; m.uv1_world_triplanar = true
	match kind:
		"asphalt":
			m.albedo_texture = _tex("asphalt_patched"); m.normal_enabled = true; m.normal_texture = _tex("asphalt_patched_nrm")
			m.uv1_scale = Vector3.ONE / 6.0; m.roughness = 0.88
		"alley":
			m.albedo_texture = _tex("asphalt_patched"); m.normal_enabled = true; m.normal_texture = _tex("asphalt_patched_nrm")
			m.uv1_scale = Vector3.ONE / 4.0; m.roughness = 0.92; m.albedo_color = Color(0.86, 0.84, 0.8)
		"gravel":
			m.albedo_texture = _tex("gravel_shoulder"); m.normal_enabled = true; m.normal_texture = _tex("gravel_shoulder_nrm")
			m.uv1_scale = Vector3.ONE / 3.0; m.roughness = 0.95; m.albedo_color = Color(1.0, 0.97, 0.9)
		"trail":
			m.albedo_texture = _tex("asphalt_patched"); m.uv1_scale = Vector3.ONE / 5.0; m.roughness = 0.9; m.albedo_color = Color(0.86, 0.62, 0.5)
		"sidewalk":
			m.albedo_texture = _tex("sidewalk_concrete"); m.normal_enabled = true; m.normal_texture = _tex("sidewalk_concrete_nrm")
			m.uv1_scale = Vector3.ONE / 1.5; m.roughness = 0.85
		"curb":
			m.uv1_triplanar = false; m.albedo_color = Color(0.58, 0.57, 0.54); m.roughness = 0.8
		"paint":
			m.uv1_triplanar = false; m.albedo_color = Color(0.88, 0.85, 0.74); m.roughness = 0.6
		"plaza":
			m.albedo_texture = _tex("sidewalk_concrete"); m.normal_enabled = true; m.normal_texture = _tex("sidewalk_concrete_nrm")
			m.uv1_scale = Vector3.ONE / 3.0; m.roughness = 0.82; m.albedo_color = Color(0.95, 0.92, 0.86)
		"bridge":
			m.albedo_texture = _tex("concrete_cast"); m.uv1_scale = Vector3.ONE / 3.0; m.roughness = 0.85
	_mats[kind] = m
	return m

func _lens_mat(kind: String) -> StandardMaterial3D:
	if _lens.has(kind): return _lens[kind]
	var k: Dictionary = L.lamp_kinds[kind]
	var m := StandardMaterial3D.new(); m.resource_name = "lens_harbor_" + kind
	var c := Color(k.color)
	m.albedo_color = c; m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = 6.0; m.roughness = 0.3
	m.set_meta("lamp_color", c); m.set_meta("lens_energy", 6.0)
	if lighting and lighting.has_method("register_lens"): lighting.register_lens(m)
	_lens[kind] = m
	return m

# ---------------- water ----------------
func _noise_normal(seed_: int, freq: float) -> NoiseTexture2D:
	var n := FastNoiseLite.new(); n.seed = seed_; n.frequency = freq; n.fractal_octaves = 3; n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	var t := NoiseTexture2D.new(); t.width = 512; t.height = 512; t.seamless = true; t.as_normal_map = true; t.bump_strength = 6.0; t.noise = n
	t.generate_mipmaps = true
	return t

func _water() -> void:
	var mi := MeshInstance3D.new(); mi.name = "HarborWater"
	var pm := PlaneMesh.new(); pm.size = Vector2(9000, 9000); pm.subdivide_width = 120; pm.subdivide_depth = 120; mi.mesh = pm
	var sm := ShaderMaterial.new(); sm.shader = load(KIT + "/shaders/harbor_water.gdshader")
	sm.set_shader_parameter("normal_a", _noise_normal(11, 0.012)); sm.set_shader_parameter("normal_b", _noise_normal(23, 0.02))
	mi.material_override = sm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.position = Vector3(60, sea, -900)
	add_child(mi)

# ---------------- ribbons ----------------
func _profile(pts: Array, bridge_span: int) -> Dictionary:
	## centreline heights with dips bridged: y = max(ground, min(max ahead, max behind)) within bridge_span points
	var g := PackedFloat32Array(); var n := pts.size()
	for p in pts: g.append(y_at(p.x, p.y))
	var y := g.duplicate(); var br := []
	for i in n:
		var a := -1e9; var b := -1e9
		for k in range(maxi(0, i - bridge_span), i + 1): a = maxf(a, g[k])
		for k in range(i, mini(n, i + bridge_span + 1)): b = maxf(b, g[k])
		y[i] = maxf(g[i], minf(a, b))
		br.append(y[i] - g[i] > 0.9)
	# light smoothing so decks are straight-ish
	var y2 := y.duplicate()
	for i in range(1, n - 1): y2[i] = maxf(g[i], (y[i - 1] + y[i] * 2.0 + y[i + 1]) * 0.25)
	return {"y": y2, "bridge": br, "ground": g}

func _ribbon(name_: String, pts: Array, ys: PackedFloat32Array, half: float, y_off: float, mat: Material, collide: bool, offset := 0.0, skirt := 0.0) -> MeshInstance3D:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := pts.size(); var vacc := 0.0
	var Ls := []; var Rs := []
	for i in n:
		var a: Vector2 = pts[maxi(i - 1, 0)]; var b: Vector2 = pts[mini(i + 1, n - 1)]
		var t := (b - a).normalized(); var nr := Vector2(-t.y, t.x)
		var c: Vector2 = pts[i] + nr * offset
		var l := c + nr * half; var r := c - nr * half
		var yl := maxf(ys[i], y_at(l.x, l.y)) if offset == 0.0 else ys[i]
		var yr := maxf(ys[i], y_at(r.x, r.y)) if offset == 0.0 else ys[i]
		var yc := ys[i] + y_off
		Ls.append(Vector3(l.x, minf(yl, ys[i] + 0.25) + y_off if offset == 0.0 else yc, l.y)); Rs.append(Vector3(r.x, minf(yr, ys[i] + 0.25) + y_off if offset == 0.0 else yc, r.y))
	var faces := PackedVector3Array()
	for i in n - 1:
		var seg := (Ls[i + 1] as Vector3).distance_to(Ls[i])
		var v0 := vacc; var v1 := vacc + seg; vacc = v1
		var quad := [Ls[i], Rs[i], Rs[i + 1], Ls[i + 1]]
		for idx in [0, 2, 1, 0, 3, 2]:
			var p: Vector3 = quad[idx]
			st.set_uv(Vector2(0.0 if idx in [0, 3] else 1.0, (v0 if idx < 2 else v1) / (half * 2.0)))
			st.set_normal(Vector3.UP); st.add_vertex(p); faces.append(p)
		if skirt > 0.0:
			for side in [[Ls[i], Ls[i + 1]], [Rs[i + 1], Rs[i]]]:
				var p0: Vector3 = side[0]; var p1: Vector3 = side[1]
				var q := [p0, p1, p1 - Vector3(0, skirt, 0), p0 - Vector3(0, skirt, 0)]
				var nn := (p1 - p0).cross(Vector3.DOWN).normalized()
				for idx in [0, 1, 2, 0, 2, 3]:
					st.set_uv(Vector2(0, 0)); st.set_normal(nn); st.add_vertex(q[idx]); faces.append(q[idx])
	st.generate_tangents()
	var mi := MeshInstance3D.new(); mi.name = name_; mi.mesh = st.commit(); mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if skirt == 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(mi); stats.road_tris += faces.size() / 3
	if collide:
		var sb := StaticBody3D.new(); sb.name = name_ + "_body"; var cs := CollisionShape3D.new(); var sh := ConcavePolygonShape3D.new()
		# collider faces wound for upward normals (Godot: counter-clockwise front faces)
		sh.set_faces(faces); sh.backface_collision = true; cs.shape = sh; sb.add_child(cs); add_child(sb)
	return mi

func _pts(arr: Array) -> Array:
	var out := []
	for p in arr: out.append(Vector2(p[0], p[1]))
	return out

func _roads() -> void:
	var holder := Node3D.new(); holder.name = "Roads"; add_child(holder)
	for r in L.roads:
		var pts := _pts(r.xz)
		if pts.size() < 2: continue
		var kind := "asphalt"
		match String(r.type):
			"spit": continue          # built by _spit()
			"trail": kind = "trail"
			"alley": kind = "alley"
		if String(r.get("surface", "")) == "gravel_packed": kind = "gravel"
		var pr := _profile(pts, 9)
		var half := float(r.width) * 0.5
		var rb := _ribbon("road_" + r.id, pts, pr.y, half, 0.06, _mat(kind), true)
		stats.roads += 1
		# raised sidewalks + curbs on the grid (R8: they exist only where the grid exists, and just stop at its ends)
		if r.get("sidewalk", false):
			for sg in [1.0, -1.0]:
				_ribbon("walk_%s_%d" % [r.id, int(sg)], pts, pr.y, 1.25, 0.2, _mat("sidewalk"), true, sg * (half + 1.25), 0.22)
		# bridges: deck edge rails where the profile lifts off the ground
		var br: Array = pr.bridge; var i := 0
		while i < br.size():
			if br[i]:
				var j := i
				while j < br.size() and br[j]: j += 1
				_bridge(holder, pts, pr.y, i, mini(j, pts.size() - 1), half)
				i = j
			i += 1

func _bridge(parent: Node3D, pts: Array, ys: PackedFloat32Array, i0: int, i1: int, half: float) -> void:
	i0 = maxi(0, i0 - 1); i1 = mini(pts.size() - 1, i1 + 1)
	if i1 - i0 < 2: return
	stats.bridges += 1
	var sub := pts.slice(i0, i1 + 1); var sy := ys.slice(i0, i1 + 1)
	_ribbon("bridge_deck_%d" % stats.bridges, sub, sy, half + 0.6, -0.05, _mat("bridge"), false, 0.0, 0.9)
	# rails every ~6 m on both edges
	var acc := 0.0
	for k in range(1, sub.size()):
		var a: Vector2 = sub[k - 1]; var b: Vector2 = sub[k]; acc += a.distance_to(b)
		if acc < 6.0: continue
		acc = 0.0
		var t := (b - a).normalized(); var nr := Vector2(-t.y, t.x)
		for sg in [1.0, -1.0]:
			var c: Vector2 = b + nr * sg * (half + 0.3)
			_place(parent, "promenade_rail", Vector3(c.x, sy[k] + 0.06 + 0.25 - 0.25, c.y), atan2(t.x, t.y) + PI * 0.5 + (PI if sg < 0 else 0.0))

# ---------------- lamps (mixed bulbs) ----------------
func _lamps() -> void:
	var holder := Node3D.new(); holder.name = "HarborLamps"; add_child(holder)
	for lp in L.lamps:
		var kind := String(lp.kind); var kd: Dictionary = L.lamp_kinds[kind]
		var x: float = lp.xz[0]; var z: float = lp.xz[1]
		var on_spit := String(lp.get("road", "")) == "spit_road"
		var id := "pier_lamp" if on_spit else "sodium_streetlamp"
		var n := _place(holder, id, Vector3(x, y_at(x, z), z), deg_to_rad(float(lp.rot_y)))
		if n == null: continue
		stats.lamps += 1
		var lm := _lens_mat(kind)
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			for si in m.mesh.get_surface_count():
				var sm := m.mesh.surface_get_material(si)
				if sm and (sm.resource_name.begins_with("sodium_lens") or sm.resource_name.begins_with("lens_")): m.set_surface_override_material(si, lm)
		if not lamp_lights: continue
		var col := Color(kd.color)
		var l: Light3D
		if on_spit:
			var om := OmniLight3D.new(); om.position = Vector3(0, 4.0, 0); om.omni_range = float(kd.range) * 0.6; om.omni_attenuation = 1.1; l = om
		else:
			var sp := SpotLight3D.new(); sp.position = Vector3(0, 8.1, 2.75); sp.rotation_degrees = Vector3(-90, 0, 0)
			sp.spot_angle = 68.0; sp.spot_attenuation = 0.9; sp.spot_range = float(kd.range); l = sp
		l.name = "Lamp_" + kind; l.light_color = col; l.light_energy = float(kd.energy); l.set_meta("base_energy", float(kd.energy))
		l.set_meta("lamp_color", col); l.set_meta("kelvin", kd.kelvin); l.shadow_enabled = false; l.light_volumetric_fog_energy = 1.2
		l.distance_fade_enabled = true; l.distance_fade_begin = light_fade_begin; l.distance_fade_length = 40.0
		l.add_to_group("wk_sodium_light"); l.visible = false
		n.add_child(l); stats.lights += 1

func _porch(parent: Node3D, pos: Vector3) -> void:
	var kd: Dictionary = L.lamp_kinds.porch
	var om := OmniLight3D.new(); om.name = "PorchLight"; om.position = pos; om.omni_range = float(kd.range); om.omni_attenuation = 1.3
	om.light_color = Color(kd.color); om.light_energy = float(kd.energy); om.set_meta("base_energy", float(kd.energy)); om.set_meta("lamp_color", Color(kd.color))
	om.shadow_enabled = false; om.add_to_group("wk_sodium_light"); om.visible = false
	om.distance_fade_enabled = true; om.distance_fade_begin = light_fade_begin * 0.6; om.distance_fade_length = 30.0
	parent.add_child(om); stats.lights += 1

# ---------------- waterfront ----------------
func _waterfront() -> void:
	var wf: Dictionary = L.waterfront
	var holder := Node3D.new(); holder.name = "Waterfront"; add_child(holder)
	# Lantern Pier: deck segments out from the seawall, lamps every other segment, Gull Tower near the end
	var pr: Dictionary = wf.pier
	var root := Vector2(pr.root[0], pr.root[1]); var dir := Vector2(pr.dir[0], pr.dir[1]).normalized()
	var deck_y := maxf(float(pr.deck_y), y_at(root.x - dir.x * 2.0, root.y - dir.y * 2.0) + 0.05)
	var rot := atan2(dir.x, dir.y)
	var nseg := int(float(pr.length) / 12.0)
	for k in nseg:
		var c := root + dir * (6.0 + k * 12.0)
		_place(holder, "pier_deck_segment", Vector3(c.x, deck_y, c.y), rot); stats.pier_segments += 1
		if k % 2 == 1:
			var side := Vector2(dir.y, -dir.x)
			for sg in [1.0, -1.0]:
				var q: Vector2 = c + side * sg * 5.2
				var lamp := _place(holder, "pier_lamp", Vector3(q.x, deck_y, q.y), rot)
				if lamp: _lamp_on(lamp, "led_warm", Vector3(0, 4.0, 0), 12.0, 2.5)
	var tw := root + dir * (float(pr.length) * float(pr.tower_at))
	var tower := _place(holder, "gull_tower", Vector3(tw.x, deck_y, tw.y), rot)
	if tower: _porch(tower, Vector3(0, 11.0, 3.2))
	# pier plaza: a paved apron between the arterial and the seawall + skate ledges, benches
	var pz: Dictionary = wf.plaza
	var pc := Vector2(pz.centre[0], pz.centre[1]); var psz := Vector2(pz.size[0], pz.size[1])
	var py := y_at(pc.x, pc.y)
	var slab := MeshInstance3D.new(); slab.name = "PierPlaza"; var bm := BoxMesh.new(); bm.size = Vector3(psz.x, 0.6, psz.y + 4.0); slab.mesh = bm
	slab.material_override = _mat("plaza"); slab.position = Vector3(pc.x, py - 0.25, pc.y + 1.0); holder.add_child(slab)
	var sb := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = bm.size; cs.shape = bs; sb.add_child(cs); slab.add_child(sb)
	var top := py + 0.05
	deck_y = maxf(deck_y, top)
	for k in 3:
		var lx := pc.x - 14.0 + k * 14.0
		_place(holder, "plaza_skate_ledge", Vector3(lx, top, pc.y + (k % 2) * 3.0 - 1.5), (PI * 0.5 if k == 1 else 0.0))
	for sgn in [-1.0, 1.0]:
		_place(holder, "harbor_bench", Vector3(pc.x + sgn * 19.0, top, pc.y - psz.y * 0.35), PI)
	# promenade rail along the seawall (both sides of the pier root, following the shoreline within the plaza width + 120 m)
	var trail := []
	for r in L.roads:
		if r.id == "shore_trail": trail = _pts(r.xz)
	var acc := 0.0
	for k in range(1, trail.size()):
		var a: Vector2 = trail[k - 1]; var b: Vector2 = trail[k]; acc += a.distance_to(b)
		if acc < 6.0: continue
		acc = 0.0
		if absf(b.x - root.x) < psz.x * 0.5 + 2.0 or absf(b.x - root.x) > 260.0: continue
		var t := (b - a).normalized(); var nr := Vector2(-t.y, t.x)
		var land := y_at(b.x + nr.x * 6, b.y + nr.y * 6) > y_at(b.x - nr.x * 6, b.y - nr.y * 6)
		var q: Vector2 = b - nr * (3.2 if land else -3.2)
		_place(holder, "promenade_rail", Vector3(q.x, y_at(q.x, q.y), q.y), atan2(t.x, t.y) - PI * 0.5)
	# Strait Ferry: slip + terminal + the docked ferry (skyline prop, no trip)
	var fr: Dictionary = wf.ferry
	var froot := Vector2(fr.root[0], fr.root[1]); var fdir := Vector2(fr.dir[0], fr.dir[1]).normalized()
	var frot := atan2(fdir.x, fdir.y)
	var fy := y_at(froot.x - fdir.x * 4.0, froot.y - fdir.y * 4.0)
	_place(holder, "ferry_slip", Vector3(froot.x, fy - 2.1 + 0.06, froot.y), frot)
	var term := froot - fdir * 22.0 + Vector2(fdir.y, -fdir.x) * 4.0
	var tn := _place(holder, "ferry_terminal", Vector3(term.x, y_at(term.x, term.y), term.y), frot)
	if tn: _porch(tn, Vector3(0, 4.0, 6.0))
	var fc := froot + fdir * (24.0 + 52.0 + 4.0)
	var ferry := _place(holder, "strait_ferry", Vector3(fc.x, sea, fc.y), frot)
	if ferry:
		for mi in ferry.find_children("*", "MeshInstance3D", true, false): (mi as MeshInstance3D).set_meta("skyline", true)
		var fl := OmniLight3D.new(); fl.position = Vector3(0, 14.0, 0); fl.omni_range = 40.0; fl.light_energy = 2.0; fl.light_color = Color("#FFE6CC")
		fl.set_meta("base_energy", 2.0); fl.set_meta("lamp_color", Color("#FFE6CC")); fl.add_to_group("wk_sodium_light"); fl.visible = false; ferry.add_child(fl); stats.lights += 1
	# Snug Harbor marina: floats parallel to the bluff road, boats in the slips
	var mr: Dictionary = wf.marina
	var mroot := Vector2(mr.root[0], mr.root[1])
	var bl := []
	for r in L.roads:
		if r.id == "bluff_road": bl = _pts(r.xz)
	var best := Vector2.ZERO; var bd := 1e9; var bi := 0
	for k in bl.size():
		var d: float = (bl[k] as Vector2).distance_to(mroot)
		if d < bd: bd = d; best = bl[k]; bi = k
	var along: Vector2 = ((bl[mini(bi + 3, bl.size() - 1)] as Vector2) - (bl[maxi(bi - 3, 0)] as Vector2)).normalized() if bl.size() > 4 else Vector2(0, 1)
	var out := (mroot - best).normalized() if bd > 0.5 else Vector2(along.y, -along.x)
	if y_at(best.x + out.x * 30, best.y + out.y * 30) > sea: out = -out
	var mrot := atan2(along.x, along.y)
	for k in int(mr.get("floats", 4)):
		var c: Vector2 = best + out * (22.0 + k * 0.0) + along * (k - 1.5) * 26.0
		if y_at(c.x, c.y) > sea - 0.8: continue
		var fl2 := _place(holder, "marina_float", Vector3(c.x, sea + 0.45, c.y), mrot + (PI if out.dot(Vector2(cos(mrot), -sin(mrot))) < 0 else 0.0))
		for j in 2:
			var bp: Vector2 = c + out * (4.5 + j * 0.3) + along * (j * 8.0 - 4.0)
			if y_at(bp.x, bp.y) < sea - 0.8: _place(holder, "small_boat", Vector3(bp.x, sea, bp.y), mrot + 0.1 * j)
	# a gangway ribbon from the bluff road down to the first float
	var gw := [best + out * 6.0, best + out * 20.0]
	var gy := PackedFloat32Array([y_at(gw[0].x, gw[0].y), sea + 0.5])
	_ribbon("marina_gangway", gw, gy, 0.9, 0.05, _mat("bridge"), true, 0.0, 0.25)

func _lamp_on(n: Node3D, kind: String, pos: Vector3, rng: float, energy: float) -> void:
	var lm := _lens_mat(kind)
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		for si in m.mesh.get_surface_count():
			var sm := m.mesh.surface_get_material(si)
			if sm and sm.resource_name.begins_with("lens_"): m.set_surface_override_material(si, lm)
	if not lamp_lights: return
	var kd: Dictionary = L.lamp_kinds[kind]
	var om := OmniLight3D.new(); om.position = pos; om.omni_range = rng; om.light_energy = energy; om.light_color = Color(kd.color)
	om.set_meta("base_energy", energy); om.set_meta("lamp_color", Color(kd.color)); om.shadow_enabled = false; om.add_to_group("wk_sodium_light"); om.visible = false
	om.distance_fade_enabled = true; om.distance_fade_begin = light_fade_begin; om.distance_fade_length = 40.0
	n.add_child(om); stats.lights += 1; stats.lamps += 1

# ---------------- spit ----------------
func _spit() -> void:
	var holder := Node3D.new(); holder.name = "HooklineSpit"; add_child(holder)
	var sp: Dictionary = L.spit
	var pts := _pts(sp.line)
	var ys := PackedFloat32Array()
	for p in pts: ys.append(y_at(p.x, p.y))
	# smooth the profile hard: a skate road must not chatter (moving average over ~15 m), never below the crown
	var y2 := ys.duplicate()
	for i in pts.size():
		var s := 0.0; var c := 0
		for k in range(maxi(0, i - 5), mini(pts.size(), i + 6)): s += ys[k]; c += 1
		y2[i] = maxf(s / c, ys[i] - 0.05)
	_ribbon("spit_road", pts, y2, 3.0, 0.07, _mat("gravel"), true)
	stats.roads += 1
	for d in sp.driftwood:
		var x: float = d.xz[0]; var z: float = d.xz[1]
		_place(holder, String(d.prop), Vector3(x, y_at(x, z) - 0.15, z), deg_to_rad(float(d.rot_y)), float(d.get("scale", 1.0)))
	var lt: Dictionary = sp.light
	var lx: float = lt.xz[0]; var lz: float = lt.xz[1]
	var light := _place(holder, "hookline_light", Vector3(lx, maxf(y_at(lx, lz), sea + 1.2), lz), 0.0)
	if light:
		var bm := _lens_beacon()
		for mi in light.find_children("*", "MeshInstance3D", true, false):
			var m := mi as MeshInstance3D
			for si in m.mesh.get_surface_count():
				var sm := m.mesh.surface_get_material(si)
				if sm and sm.resource_name.begins_with("lens_"): m.set_surface_override_material(si, bm)
		var om := OmniLight3D.new(); om.position = Vector3(0, 11.0, 0); om.omni_range = 30.0; om.light_energy = 3.0; om.light_color = Color("#FFF1D6")
		om.set_meta("base_energy", 3.0); om.set_meta("lamp_color", Color("#FFF1D6")); om.add_to_group("wk_sodium_light"); om.visible = false; light.add_child(om); stats.lights += 1
		# pad around the light so it sits on gravel, not air
		var pad := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = 4.5; cm.bottom_radius = 5.5; cm.height = 2.0; pad.mesh = cm
		pad.material_override = _mat("gravel"); pad.position = Vector3(lx, light.position.y - 1.0, lz); holder.add_child(pad)

func _lens_beacon() -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.resource_name = "lens_hookline_beacon"; var c := Color("#FFF1D6")
	m.albedo_color = c; m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = 10.0
	m.set_meta("lamp_color", c); m.set_meta("lens_energy", 10.0)
	if lighting and lighting.has_method("register_lens"): lighting.register_lens(m)
	return m

# ---------------- jobs ----------------
func _jobs() -> void:
	var holder := Node3D.new(); holder.name = "Jobs"; add_child(holder)
	for job_id in L.jobs:
		var j: Dictionary = L.jobs[job_id]
		if j.is_empty(): continue
		var cat: Dictionary = catalog.get(j.prop, {})
		var fp: Array = cat.get("footprint_m", [14, 16])
		var x: float = j.xz[0]; var z: float = j.xz[1]; var ry := deg_to_rad(float(j.rot_y))
		var y := 1e9
		for s in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2.ZERO]:
			var o := Vector2(s.x * fp[0] * 0.5, s.y * fp[1] * 0.5).rotated(-ry)
			y = minf(y, y_at(x + o.x, z + o.y))
		var n := _place(holder, String(j.prop), Vector3(x, y, z), ry)
		if n == null: continue
		n.name = "Job_" + job_id; stats.jobs += 1
		n.set_meta("job_id", job_id)
		# work-station marker for Gamer Grok's job loop
		var ws: Array = cat.get("work_station", [0, 0.15, 0])
		var mk := Marker3D.new(); mk.name = "WorkStation"; mk.position = Vector3(ws[0], ws[1], ws[2])
		var f: Array = cat.get("work_station_facing", [0, 0, -1]); mk.rotation.y = atan2(-float(f[0]), -float(f[2]))
		mk.add_to_group("wk_job_station"); mk.set_meta("job_id", job_id); n.add_child(mk)
		var door: Array = cat.get("door", [0, 0.15, fp[1] * 0.5])
		var dm := Marker3D.new(); dm.name = "Door"; dm.position = Vector3(door[0], door[1], door[2] + 1.5); dm.add_to_group("wk_job_door"); dm.set_meta("job_id", job_id); n.add_child(dm)
		# interior lights (static bake for LightmapGI) + outdoor sign light
		var ic := Color(cat.get("interior_light_color", "#FFC48A"))
		for a in cat.get("interior_lights", []):
			var om := OmniLight3D.new(); om.name = "Interior"; om.position = Vector3(a[0], a[1], a[2]); om.omni_range = 6.5; om.omni_attenuation = 1.0
			om.light_energy = 1.3; om.light_color = ic; om.light_bake_mode = Light3D.BAKE_STATIC; om.shadow_enabled = false
			om.distance_fade_enabled = true; om.distance_fade_begin = 80.0; om.distance_fade_length = 20.0
			n.add_child(om); stats.lights += 1
		var la = cat.get("light_anchor", null)
		if la is Array: _porch(n, Vector3(la[0], la[1], la[2]))
		# a short paved apron + walk from the door to the street so the entrance reads
		var dz := Vector2(0, fp[1] * 0.5 + 2.5).rotated(-ry)
		var ap := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(fp[0] + 2.0, 0.4, 5.0); ap.mesh = bm; ap.material_override = _mat("sidewalk")
		ap.position = Vector3(x + dz.x, y - 0.05, z + dz.y); ap.rotation.y = ry; holder.add_child(ap)
		var sb := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = bm.size; cs.shape = bs; sb.add_child(cs); ap.add_child(sb)

# ---------------- skyline ----------------
func _skyline() -> void:
	var holder := Node3D.new(); holder.name = "Skyline"; add_child(holder)
	var sk: Dictionary = L.waterfront.get("ferry_skyline", {})
	for d in sk.get("distant", []):
		var f := _place(holder, "strait_ferry", Vector3(d[0], sea, d[1]), deg_to_rad(float(d[2])) + PI * 0.5)
		if f: f.scale = Vector3.ONE
		# wake: a long pale fan on the water behind it
		var wk := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(26, 220); wk.mesh = qm
		var wm := StandardMaterial3D.new(); wm.albedo_color = Color(0.85, 0.88, 0.86, 0.35); wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		wm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; wm.disable_fog = false; wk.material_override = wm
		wk.rotation = Vector3(-PI * 0.5, deg_to_rad(float(d[2])), 0); wk.position = Vector3(d[0], sea + 0.15, d[1]) + Vector3(sin(deg_to_rad(float(d[2]))), 0, cos(deg_to_rad(float(d[2])))) * 150.0
		holder.add_child(wk)
	var ic: Dictionary = sk.get("island_city", {})
	if ic.is_empty(): return
	# island city: a low dark silhouette band + a scatter of warm/cool window lights (emissive, fog-exempt so they read through haze)
	var rng := RandomNumberGenerator.new(); rng.seed = 2900
	var dark := StandardMaterial3D.new(); dark.albedo_color = Color(0.11, 0.12, 0.12); dark.roughness = 1.0
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true
	var qm2 := QuadMesh.new(); qm2.size = Vector2(3.0, 2.0); mm.mesh = qm2
	var n := 900; mm.instance_count = n
	var x0: float = ic.x0; var x1: float = ic.x1; var z: float = ic.z; var H: float = ic.height
	for k in 6:
		var b := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3((x1 - x0) / 6.0, H * rng.randf_range(0.4, 1.0), 120); b.mesh = bm; b.material_override = dark
		b.position = Vector3(x0 + (k + 0.5) * (x1 - x0) / 6.0, sea + bm.size.y * 0.5, z); holder.add_child(b)
	for k in n:
		var x := rng.randf_range(x0, x1); var y := sea + rng.randf_range(2.0, H * 0.95)
		var t := Transform3D(Basis(), Vector3(x, y, z + 61.0))
		mm.set_instance_transform(k, t)
		var warm := rng.randf() < 0.7
		mm.set_instance_color(k, Color("#FFC48A") if warm else Color("#FFE6CC"))
	var mmi := MultiMeshInstance3D.new(); mmi.name = "IslandCityLights"; mmi.multimesh = mm
	var lm := StandardMaterial3D.new(); lm.vertex_color_use_as_albedo = true; lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	lm.disable_fog = true; lm.albedo_color = Color(1, 1, 1); lm.emission_enabled = false; lm.cull_mode = BaseMaterial3D.CULL_DISABLED
	mmi.material_override = lm
	holder.add_child(mmi)
	mmi.set_meta("night_only", true); mmi.visible = false; mmi.add_to_group("wk_night_only")
	if lighting and lighting.has_signal("mood_applied"): lighting.mood_applied.connect(func(m): mmi.visible = (m == 2))
