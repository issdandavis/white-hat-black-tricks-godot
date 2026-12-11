## AcademySetpiece: 007-First-Light-style "the world is outside" screens, a Godfather-style backroom nook and the three
## seeded-origin footlockers (Graphy 2 World Graphics Kit, ours; Dec 10). Child of HarborValleyWorld.
## Builds (all outside Codet's world_build test-town box 0..120 x 0..80):
##   - CafeCornerTV: tv_news_monitor on the alley flank of the Main St corner café (65.5, 129.5), facing Marquee Alley;
##     only when TownBuilder built the shells (use_town_kit + placeholder_town), otherwise skipped (no floating TV).
##   - BackroomNook: a small brick backroom off Marquee Alley (x 46..54.5, z 139..147.5): backroom_booth_lamp under its
##     warm top-light pendant, arcade_cabinet_spy, a second news TV, an Arcade Runner origin trunk, venetian-blind window
##     on the alley wall (cool exterior fill throws slat shadows), doorway to the alley, and a GodfatherCutsceneRig with
##     SpeakerA/SpeakerB markers on the two booth seats.
##   - OriginTrunks: the Flats Local and Campus Scholar trunks at their origin spawns from districts/origin_seeds.json.
## Root toggle: use_academy_kit = false removes this node before it builds (exact Dec 10 town behaviour).
## Static helpers for Codet / Gamer Grok (work on any instanced kit .glb):
##   WKAcademySetpiece.dress_screens(node)          screen_news / screen_arcade surfaces -> shaders/news_screen.gdshader
##   WKAcademySetpiece.set_origin_variant(node, v)   v = 0/1/2 or "harbor_flats_local" / "campus_hill_scholar" / "arcade_backroom_runner"
##   WKAcademySetpiece.add_booth_light(node)         warm amber top light + shade spill at the catalog light_anchor
class_name WKAcademySetpiece
extends Node3D

const KIT := "res://world_kit"
const ORIGIN_IDS := ["harbor_flats_local", "campus_hill_scholar", "arcade_backroom_runner"]
const BOOTH_ANCHOR := Vector3(0, 1.38, 0)          # prop_catalog backroom_booth_lamp.light_anchor
const AMBER := Color("#FFB25E")
const COOL_FILL := Color("#8FB0FF")
const NOOK := {"x0": 46.0, "x1": 54.5, "z0": 139.0, "z1": 147.5, "wall": 0.25, "ceil": 2.7}

@export var build_cafe_tv := true
@export var build_nook := true
@export var build_origin_trunks := true
@export var slab_visibility := 160.0     # nook walls / roof / shelf fade out past this (m); props use their catalog range

var heightmap: WKHeightmap
var seeds := {}
var rig: Node3D
var stats := {"props": 0, "lights": 0, "screens": 0, "trunks": 0}
var _catalog_range := {}
static var _screen_mats := {}
static var _trim_mats := {}

func _ready() -> void:
	var root := get_parent()
	if root and root.get("use_academy_kit") == false:
		queue_free(); return
	heightmap = root.get("heightmap") if root and root.get("heightmap") else WKHeightmap.load_default()
	seeds = load_seeds()
	var cat = JSON.parse_string(FileAccess.get_file_as_string(KIT + "/prop_catalog.json"))
	if cat is Dictionary:
		for p in cat.get("props", []): _catalog_range[p.id] = p.get("visibility_range", 0.0)
	var town_shells: bool = root != null and root.get("use_town_kit") != false and root.get("placeholder_town") != false and root.get_node_or_null("TownBuilder") != null
	if build_cafe_tv and town_shells: _cafe_tv()
	if build_nook: _nook()
	if build_origin_trunks: _origin_trunks()

static func load_seeds() -> Dictionary:
	var p := KIT + "/districts/origin_seeds.json"
	if not FileAccess.file_exists(p): return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(p))
	return d if d is Dictionary else {}

## foliage keep-out circles around the origin spawns ([[Vector2, r], ...]); the root adds them before Foliage builds
static func clearings_from(s: Dictionary) -> Array:
	var out := []
	for o in s.get("origins", []):
		var sp: Dictionary = o.get("spawn", {})
		if sp.has("xyz"): out.append([Vector2(sp.xyz[0], sp.xyz[2]), 6.0])
	return out

func y_at(x: float, z: float) -> float: return heightmap.height_at(x, z)

func _inst(id: String) -> Node3D:
	var n: Node3D = (load(KIT + "/props/%s.glb" % id) as PackedScene).instantiate()
	n.name = id; stats.props += 1
	var vr := float(_catalog_range.get(id, 0.0))
	if vr > 0.0:
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).visibility_range_end = vr; (mi as MeshInstance3D).visibility_range_end_margin = 10.0
	return n

## ---------- static helpers ----------
static func _screen_material(kind: String) -> ShaderMaterial:
	if _screen_mats.has(kind): return _screen_mats[kind]
	var m := ShaderMaterial.new(); m.resource_name = "wk_" + kind
	m.shader = load(KIT + "/shaders/news_screen.gdshader")
	if kind == "screen_arcade":
		m.set_shader_parameter("mode", 1); m.set_shader_parameter("panel", load(KIT + "/textures/academy/arcade_screen.png"))
		m.set_shader_parameter("energy", 1.8)
	else:
		m.set_shader_parameter("mode", 0); m.set_shader_parameter("panel", load(KIT + "/textures/academy/news_panel.png"))
		m.set_shader_parameter("ticker", load(KIT + "/textures/academy/news_ticker.png"))
	_screen_mats[kind] = m
	return m

static func dress_screens(n: Node) -> int:
	var k := 0
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		for si in m.mesh.get_surface_count():
			var sm := m.mesh.surface_get_material(si)
			if sm and (sm.resource_name == "screen_news" or sm.resource_name == "screen_arcade"):
				m.set_surface_override_material(si, _screen_material(sm.resource_name)); k += 1
	return k

static func set_origin_variant(n: Node, variant) -> void:
	var row: int = ORIGIN_IDS.find(variant) if variant is String else int(variant)
	row = clampi(row, 0, 2)
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		for si in m.mesh.get_surface_count():
			var sm := m.mesh.surface_get_material(si)
			if sm is StandardMaterial3D and sm.resource_name == "trim_origin":
				if row == 0: m.set_surface_override_material(si, null); continue
				var key := "%s_%d" % [sm.get_instance_id(), row]
				if not _trim_mats.has(key):
					var d := (sm as StandardMaterial3D).duplicate() as StandardMaterial3D
					d.uv1_offset = Vector3(0, row / 3.0, 0); _trim_mats[key] = d
				m.set_surface_override_material(si, _trim_mats[key])
	n.set_meta("origin_variant", ORIGIN_IDS[row])

static func add_booth_light(n: Node3D, energy := 7.0) -> Array:
	var key := SpotLight3D.new(); key.name = "BoothKeyTop"
	key.position = BOOTH_ANCHOR + Vector3(0, -0.04, 0); key.rotation_degrees = Vector3(-90, 0, 0)
	key.light_color = AMBER; key.light_energy = energy; key.spot_range = 3.4; key.spot_angle = 52.0; key.spot_attenuation = 0.8
	key.shadow_enabled = true; key.shadow_blur = 1.6; key.light_size = 0.12
	key.distance_fade_enabled = true; key.distance_fade_begin = 45.0; key.distance_fade_length = 10.0
	n.add_child(key)
	var spill := OmniLight3D.new(); spill.name = "BoothShadeSpill"
	spill.position = BOOTH_ANCHOR + Vector3(0, 0.12, 0); spill.light_color = Color("#E8C890"); spill.light_energy = 0.35
	spill.omni_range = 3.6; spill.shadow_enabled = false
	spill.distance_fade_enabled = true; spill.distance_fade_begin = 45.0; spill.distance_fade_length = 10.0
	n.add_child(spill)
	return [key, spill]

static func _glow(n: Node3D, pos: Vector3, c: Color, e: float, r: float) -> OmniLight3D:
	var l := OmniLight3D.new(); l.position = pos; l.light_color = c; l.light_energy = e; l.omni_range = r
	l.distance_fade_enabled = true; l.distance_fade_begin = 40.0; l.distance_fade_length = 10.0
	n.add_child(l); return l

## ---------- builders ----------
func _cafe_tv() -> void:
	# corner café (65.5, 129.5) rot 180: its +X flank sits at world x = 61.0 and faces Marquee Alley (-X).
	var tv := _inst("tv_news_monitor"); tv.name = "CafeCornerTV"; add_child(tv)
	var gy := y_at(60.9, 133.6)
	_slab(self, "CafeTVShelf", Vector3(0.34, 0.05, 1.4), Vector3(61.0 - 0.17, gy + 1.325, 133.6), _mat(Color("#23302A"), 0.5), false)
	tv.position = Vector3(61.0 - 0.13, gy + 1.35, 133.6); tv.rotation.y = -PI * 0.5
	stats.screens += dress_screens(tv)
	_glow(tv, Vector3(0, 0.55, 0.6), Color("#9FB8FF"), 0.5, 3.0); stats.lights += 1

func _mat(c: Color, rough: float, tex := "", tri := 0.5) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = rough
	if tex != "":
		m.albedo_texture = load(tex); m.uv1_triplanar = true; m.uv1_scale = Vector3.ONE * tri
	return m

func _slab(parent: Node3D, nm: String, size: Vector3, pos: Vector3, mat: Material, collide := true) -> void:
	var mi := MeshInstance3D.new(); mi.name = nm; var bm := BoxMesh.new(); bm.size = size; mi.mesh = bm
	mi.material_override = mat; mi.position = pos; parent.add_child(mi)
	mi.visibility_range_end = slab_visibility; mi.visibility_range_end_margin = 10.0
	if collide:
		var sb := StaticBody3D.new(); sb.name = nm + "_body"; sb.position = pos
		var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = size; cs.shape = bs; sb.add_child(cs); parent.add_child(sb)

func _nook() -> void:
	var N := NOOK; var y0 := y_at((N.x0 + N.x1) * 0.5, (N.z0 + N.z1) * 0.5)
	var nook := Node3D.new(); nook.name = "BackroomNook"; add_child(nook); nook.position = Vector3(0, y0, 0)
	var brick := _mat(Color(1, 1, 1), 0.88, KIT + "/props/textures/brick_weathered.png", 0.33)
	var plaster := _mat(Color("#4A4136"), 0.85)
	var panel := _mat(Color(1, 1, 1), 0.45, KIT + "/textures/academy/walnut_wood.png", 0.9)
	var floor_m := _mat(Color("#8A6A50"), 0.55, KIT + "/textures/academy/walnut_wood.png", 0.6)
	var ceil_m := _mat(Color("#2B2622"), 0.9)
	var roof := _mat(Color("#2B2B2C"), 0.85)
	var w: float = N.wall; var H: float = N.ceil + 0.35
	var cx: float = (N.x0 + N.x1) * 0.5; var cz: float = (N.z0 + N.z1) * 0.5
	var lx: float = N.x1 - N.x0; var lz: float = N.z1 - N.z0
	# floor, ceiling, roof
	_slab(nook, "Floor", Vector3(lx, 0.1, lz), Vector3(cx, 0.0, cz), floor_m)
	_slab(nook, "Ceiling", Vector3(lx - 2 * w, 0.08, lz - 2 * w), Vector3(cx, N.ceil + 0.04, cz), ceil_m, false)
	_slab(nook, "Roof", Vector3(lx + 0.2, 0.3, lz + 0.2), Vector3(cx, H, cz), roof)
	# outer walls (brick outside); interior skin = walnut wainscot to 1.1 m + dark plaster above
	_slab(nook, "WallN", Vector3(lx, H, w), Vector3(cx, H * 0.5, N.z0 + w * 0.5), brick)
	_slab(nook, "WallS", Vector3(lx, H, w), Vector3(cx, H * 0.5, N.z1 - w * 0.5), brick)
	_slab(nook, "WallW", Vector3(w, H, lz), Vector3(N.x0 + w * 0.5, H * 0.5, cz), brick)
	# east (alley) wall: window z 140.6..142.6 (sill 1.0 -> head 2.2), door z 144.4..145.6 (h 2.2)
	var ex: float = N.x1 - w * 0.5
	var pieces := [[N.z0, 140.6, 0.0, H], [142.6, 144.4, 0.0, H], [145.6, N.z1, 0.0, H], [140.6, 142.6, 0.0, 1.0], [140.6, 142.6, 2.2, H], [144.4, 145.6, 2.2, H]]
	for i in pieces.size():
		var p: Array = pieces[i]
		_slab(nook, "WallE_%d" % i, Vector3(w, p[3] - p[2], p[1] - p[0]), Vector3(ex, (p[2] + p[3]) * 0.5, (p[0] + p[1]) * 0.5), brick)
	var ix0: float = N.x0 + w; var ix1: float = N.x1 - w; var iz0: float = N.z0 + w; var iz1: float = N.z1 - w
	for s in [["N", Vector3((ix0 + ix1) * 0.5, 0, iz0 + 0.02), Vector3(ix1 - ix0, 0, 0.04)], ["S", Vector3((ix0 + ix1) * 0.5, 0, iz1 - 0.02), Vector3(ix1 - ix0, 0, 0.04)], ["W", Vector3(ix0 + 0.02, 0, (iz0 + iz1) * 0.5), Vector3(0.04, 0, iz1 - iz0)]]:
		var c: Vector3 = s[1]; var sz: Vector3 = s[2]
		_slab(nook, "Wainscot" + s[0], Vector3(sz.x, 1.1, sz.z), Vector3(c.x, 0.6, c.z), panel, false)
		_slab(nook, "Plaster" + s[0], Vector3(sz.x, N.ceil - 1.15, sz.z), Vector3(c.x, 1.15 + (N.ceil - 1.15) * 0.5, c.z) + (Vector3(0, 0, 0.005) if s[0] == "N" else (Vector3(0, 0, -0.005) if s[0] == "S" else Vector3(0.005, 0, 0))), plaster, false)
	# venetian blind in the window (slats tilted ~35 deg; they print stripes from the cool exterior fill)
	var slat_mesh := BoxMesh.new(); slat_mesh.size = Vector3(0.012, 0.055, 1.96); slat_mesh.material = _mat(Color("#D9D2C3"), 0.6)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = slat_mesh; mm.instance_count = 16
	for k in 16:
		mm.set_instance_transform(k, Transform3D(Basis.from_euler(Vector3(0, 0, deg_to_rad(35.0))), Vector3(ix1 - 0.06, 1.06 + k * 0.072, 141.6)))
	var blind := MultiMeshInstance3D.new(); blind.name = "VenetianBlind"; blind.multimesh = mm; nook.add_child(blind)
	# props: booth (open side +Z faces the camera wall), cabinet + TV on the north wall, runner trunk by the door
	var booth := _inst("backroom_booth_lamp"); nook.add_child(booth); booth.position = Vector3(50.2, 0.05, 142.4)
	for l in add_booth_light(booth): stats.lights += 1
	var cab := _inst("arcade_cabinet_spy"); nook.add_child(cab); cab.position = Vector3(53.0, 0.05, iz0 + 0.45); cab.rotation.y = 0.0
	stats.screens += dress_screens(cab)
	_glow(cab, Vector3(0, 1.3, 0.55), Color("#40E6C8"), 0.45, 2.2); stats.lights += 1
	_slab(nook, "Sideboard", Vector3(1.5, 0.8, 0.45), Vector3(47.9, 0.45, iz0 + 0.27), panel)
	var tv := _inst("tv_news_monitor"); tv.name = "BackroomTV"; nook.add_child(tv); tv.position = Vector3(47.9, 0.85, iz0 + 0.27)
	stats.screens += dress_screens(tv)
	_glow(tv, Vector3(0, 0.55, 0.5), Color("#9FB8FF"), 0.35, 2.5); stats.lights += 1
	var tr := _inst("origin_locker_trunk"); tr.name = "OriginTrunk_arcade_backroom_runner"; nook.add_child(tr)
	tr.position = Vector3(ix0 + 0.4, 0.05, 146.2); tr.rotation.y = PI * 0.5; set_origin_variant(tr, 2); stats.trunks += 1
	# cool exterior fill: through the blind from the alley side (moonlight / overcast daylight stand-in)
	var fill := SpotLight3D.new(); fill.name = "CoolWindowFill"; nook.add_child(fill)
	fill.transform = Transform3D(Basis(), Vector3(N.x1 + 1.5, 2.1, 141.4)).looking_at(Vector3(51.2, 1.25, 142.4), Vector3.UP)
	fill.light_color = COOL_FILL; fill.light_energy = 8.0; fill.spot_range = 10.0; fill.spot_angle = 30.0; fill.spot_attenuation = 0.6
	fill.shadow_enabled = true; fill.shadow_blur = 0.6
	fill.distance_fade_enabled = true; fill.distance_fade_begin = 45.0; fill.distance_fade_length = 10.0
	stats.lights += 1
	# cutscene rig + speaker markers on the booth seats (prop sit_points +-1.0 m on X, 0.46 m up)
	var a := Marker3D.new(); a.name = "SpeakerA"; nook.add_child(a); a.position = booth.position + Vector3(-1.0, 1.18, 0.0)
	var b := Marker3D.new(); b.name = "SpeakerB"; nook.add_child(b); b.position = booth.position + Vector3(1.0, 1.18, 0.0)
	var dc := Vector2(N.x1, 145.0); var bc := Vector2(booth.position.x, booth.position.z)
	var dd := (dc - bc).normalized() * 1.3 + dc
	var door := Marker3D.new(); door.name = "DoorwayCam"; nook.add_child(door); door.position = Vector3(dd.x, 1.62, dd.y)
	var rs: GDScript = load(KIT + "/scripts/godfather_cutscene_rig.gd")
	rig = rs.new(); rig.name = "GodfatherCutsceneRig"; nook.add_child(rig)
	rig.set("open_side", Vector3(0, 0, 1)); rig.set("exterior_dir", Vector3(1, 0, 0)); rig.set("doorway_marker", door)
	rig.set("practical_light", booth.get_node("BoothKeyTop"))

func _origin_trunks() -> void:
	for o in seeds.get("origins", []):
		if o.id == "arcade_backroom_runner": continue          # that one lives in the nook
		var pr: Dictionary = o.get("origin_prop", {})
		if not pr.has("xz"): continue
		var tr := _inst("origin_locker_trunk"); tr.name = "OriginTrunk_" + o.id; add_child(tr)
		tr.position = Vector3(pr.xz[0], y_at(pr.xz[0], pr.xz[1]), pr.xz[1]); tr.rotation.y = deg_to_rad(float(pr.get("rot_y", 0.0)))
		set_origin_variant(tr, int(pr.get("variant", 0))); stats.trunks += 1
