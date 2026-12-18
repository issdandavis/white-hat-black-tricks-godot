class_name SkateparkNpcCast
extends Node3D

## Visual & gameplay bridge for Codet's 8-skater deterministic SkateparkNpcDirector.
## Places the 8 Harbor End skaters in perimeter hangout zones synced to the day phase
## (morning -> golden_hour -> dusk), with zero collision so physics/replay checks stay untouched.

const PHASE_MAP := {
	"morning": "morning",
	"golden": "golden_hour",
	"dusk": "dusk",
}

# Perimeter hangout anchors clear of all skatepark_check trajectories
const ZONE_SLOTS := {
	"flatground_warmup": [Vector3(-10.5, 0.0, 15.8), Vector3(-11.8, 0.0, 15.0)],
	"bowl_lip":          [Vector3(-18.2, 0.0, -7.8), Vector3(-18.0, 0.0, -10.8), Vector3(-10.2, 0.0, -14.2)],
	"rail_bench_overlook":[Vector3(12.2, 0.0, 14.5), Vector3(13.8, 0.0, 13.6)],
	"boombox_curb":      [Vector3(-17.2, 0.0, 15.4), Vector3(-15.5, 0.0, 15.8)],
	"ramp_deck":         [Vector3(4.5, 0.0, -14.5), Vector3(6.2, 0.0, -14.8)],
	"snack_shade":       [Vector3(-6.0, 0.0, -17.4), Vector3(6.8, 0.0, -17.4)],
}

const CAST_COLORS := {
	"marisol": Color(0.86, 0.28, 0.24),
	"theo":    Color(0.24, 0.56, 0.78),
	"priya":   Color(0.88, 0.68, 0.22),
	"gus":     Color(0.28, 0.66, 0.42),
	"june":    Color(0.78, 0.36, 0.72),
	"dev":     Color(0.32, 0.38, 0.54),
	"lena":    Color(0.90, 0.52, 0.26),
	"nico":    Color(0.22, 0.70, 0.68),
}

var director: SkateparkNpcDirector
var npc_nodes: Dictionary = {}   # npc_id -> Node3D
var last_bark: String = ""
var last_bark_t: float = 0.0
var reaction_count: int = 0
var _sim_t: float = 0.0

func setup(seed_val: int = 7, park_phase: String = "morning") -> bool:
	if director == null:
		director = SkateparkNpcDirector.new()
		director.name = "SkateparkNpcDirector"
		add_child(director)
		director.npc_reaction.connect(_on_npc_reaction)
		director.time_of_day_changed.connect(_on_tod_changed)
	var d_phase: String = str(PHASE_MAP.get(park_phase, "morning"))
	var ok: bool = director.setup(seed_val, d_phase, "res://data/skatepark/skatepark_roster_and_reactions.json")
	if ok:
		_ensure_avatars()
		_sync_placements()
	return ok

func set_park_phase(park_phase: String) -> void:
	if director == null:
		return
	var d_phase: String = str(PHASE_MAP.get(park_phase, "morning"))
	if director.phase != d_phase:
		_sim_t += 1.0
		director.set_time_of_day(d_phase, _sim_t)
	_sync_placements()

func advance_clock(dt: float) -> void:
	if director == null:
		return
	_sim_t += maxf(dt, 0.0)
	director.advance_to(_sim_t)
	if last_bark_t > 0.0:
		last_bark_t = maxf(0.0, last_bark_t - dt)
		if last_bark_t <= 0.0:
			last_bark = ""

func zone_for_pos(p: Vector3) -> String:
	if p.x < -2.0 and p.z < -2.0:
		return "bowl_lip"
	if p.x >= 5.0 and p.z >= 2.0:
		return "rail_bench_overlook"
	if p.z < -6.0:
		return "ramp_deck"
	if p.x < -12.0 and p.z > 10.0:
		return "boombox_curb"
	return "flatground_warmup"

func on_player_event(ev: Dictionary, player_pos: Vector3) -> void:
	if director == null:
		return
	_sim_t += 0.1
	var zone: String = zone_for_pos(player_pos)
	var kind: String = str(ev.get("kind", ""))
	if kind == "land":
		var spd: float = float(ev.get("speed", 4.0))
		var fall: float = float(ev.get("fall", 0.5))
		director.on_trick_landed(str(ev.get("from", "ollie")), 0, clampf(fall, 0.2, 2.5), clampf(spd / 8.0, 0.5, 1.0), zone, _sim_t)
	elif kind == "combo_bank":
		var mult: int = int(ev.get("mult", 1))
		if mult >= 3:
			director.on_combo_milestone(mult, zone, "combo", _sim_t)
	elif kind == "bail":
		var cause: String = str(ev.get("cause", "landing"))
		var sev: String = "hard" if (cause == "wall" or cause == "stairs") else "minor"
		director.on_bail(sev, sev == "hard", zone, _sim_t)

func _on_npc_reaction(r: Dictionary) -> void:
	reaction_count += 1
	var bark: String = str(r.get("bark_text", ""))
	var nid: String = str(r.get("npc_id", ""))
	if bark != "":
		last_bark = '%s: "%s"' % [nid.capitalize(), bark]
		last_bark_t = 3.5

func _on_tod_changed(_phase: String, _record: Dictionary) -> void:
	_sync_placements()

func _ensure_avatars() -> void:
	if not npc_nodes.is_empty():
		return
	var hero_scene: PackedScene = null
	if ResourceLoader.exists("res://assets/skatepark/harbor_skater_hero.glb"):
		hero_scene = load("res://assets/skatepark/harbor_skater_hero.glb") as PackedScene
	var board_scene: PackedScene = null
	if ResourceLoader.exists("res://assets/skatepark/props/harbor_skateboard.glb"):
		board_scene = load("res://assets/skatepark/props/harbor_skateboard.glb") as PackedScene
	for i in range(director.cast_order.size()):
		var nid: String = str(director.cast_order[i])
		var root := Node3D.new()
		root.name = "SkaterNPC_%s" % nid
		var col: Color = CAST_COLORS.get(nid, Color(0.6, 0.6, 0.65))
		if i == 0 and hero_scene != null:
			# Lead skater (Marisol) uses Graphy 2's 23-bone harbor_skater_hero.glb
			var inst := hero_scene.instantiate() as Node3D
			inst.name = "HeroRig"
			root.add_child(inst)
		else:
			_build_stylized_skater(root, col)
		if board_scene != null:
			var b := board_scene.instantiate() as Node3D
			b.position = Vector3(0.42, 0.04, 0.12)
			b.rotation_degrees = Vector3(0.0, 24.0, 0.0)
			root.add_child(b)
		add_child(root)
		npc_nodes[nid] = root

func _build_stylized_skater(parent: Node3D, hoodie_col: Color) -> void:
	var hoodie := StandardMaterial3D.new()
	hoodie.albedo_color = hoodie_col
	hoodie.roughness = 0.82
	var pants := StandardMaterial3D.new()
	pants.albedo_color = Color(0.16, 0.18, 0.22)
	pants.roughness = 0.88
	var skin := StandardMaterial3D.new()
	skin.albedo_color = Color(0.76, 0.58, 0.45)
	skin.roughness = 0.65
	# Legs
	for sx in [-0.11, 0.11]:
		var leg := MeshInstance3D.new()
		var cm := CapsuleMesh.new()
		cm.radius = 0.085
		cm.height = 0.84
		leg.mesh = cm
		leg.material_override = pants
		leg.position = Vector3(sx, 0.44, 0.0)
		parent.add_child(leg)
	# Torso (hoodie)
	var torso := MeshInstance3D.new()
	var tm := CapsuleMesh.new()
	tm.radius = 0.19
	tm.height = 0.68
	torso.mesh = tm
	torso.material_override = hoodie
	torso.position = Vector3(0.0, 1.12, 0.0)
	parent.add_child(torso)
	# Head + beanie
	var head := MeshInstance3D.new()
	var hm := SphereMesh.new()
	hm.radius = 0.13
	hm.height = 0.26
	head.mesh = hm
	head.material_override = skin
	head.position = Vector3(0.0, 1.60, 0.0)
	parent.add_child(head)
	var beanie := MeshInstance3D.new()
	var bm := SphereMesh.new()
	bm.radius = 0.138
	bm.height = 0.16
	beanie.mesh = bm
	beanie.material_override = hoodie
	beanie.position = Vector3(0.0, 1.67, 0.0)
	parent.add_child(beanie)

func _sync_placements() -> void:
	if director == null:
		return
	var table: Dictionary = director.hangout_table()
	var slot_used: Dictionary = {}
	for nid in director.cast_order:
		var node: Node3D = npc_nodes.get(nid, null)
		if node == null:
			continue
		if not table.has(nid):
			node.visible = false
			continue
		var entry: Dictionary = table[nid]
		var zname: String = str(entry.get("zone", "flatground_warmup"))
		var slots: Array = ZONE_SLOTS.get(zname, ZONE_SLOTS["flatground_warmup"])
		var idx: int = int(slot_used.get(zname, 0))
		slot_used[zname] = idx + 1
		var base_pos: Vector3 = slots[idx % slots.size()]
		var extra_off := Vector3(float(idx / slots.size()) * 1.1, 0.0, 0.0)
		node.position = base_pos + extra_off
		# Face toward center of the skatepark
		var look_target := Vector3(0.0, node.position.y, -2.0)
		if node.position.distance_squared_to(look_target) > 0.25:
			node.look_at(look_target, Vector3.UP)
		node.visible = true
