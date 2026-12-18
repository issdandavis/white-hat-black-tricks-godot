class_name SkateparkNpcCast
extends Node3D

## Visual & gameplay bridge for Codet's 8-skater deterministic SkateparkNpcDirector.
## Places the 8 Harbor End skaters in perimeter hangout zones synced to the day phase
## (morning -> golden_hour -> dusk), using Graphy 2's 23-bone PBR skater & spectator rigs
## with zero collision so physics/replay checks stay untouched.

const PHASE_MAP := {
	"morning": "morning",
	"golden": "golden_hour",
	"dusk": "dusk",
}

const ZONE_SLOTS := {
	"flatground_warmup":   [Vector3(-10.5, 0.0, 15.8), Vector3(-11.8, 0.0, 15.0)],
	"bowl_lip":            [Vector3(-18.2, 0.0, -7.8), Vector3(-18.0, 0.0, -10.8), Vector3(-10.2, 0.0, -14.2)],
	"rail_bench_overlook": [Vector3(12.2, 0.0, 14.5), Vector3(13.8, 0.0, 13.6)],
	"boombox_curb":        [Vector3(-17.2, 0.0, 15.4), Vector3(-15.5, 0.0, 15.8)],
	"ramp_deck":           [Vector3(4.5, 0.0, -14.5), Vector3(6.2, 0.0, -14.8)],
	"snack_shade":         [Vector3(-6.0, 0.0, -17.4), Vector3(6.8, 0.0, -17.4)],
}

const CAST_GLBS := {
	"marisol": "res://assets/skatepark/harbor_skater_hero.glb",
	"theo":    "res://assets/skatepark/npcs/npc_skater_flannel.glb",
	"priya":   "res://assets/skatepark/npcs/npc_spectator_rainjacket.glb",
	"gus":     "res://assets/skatepark/npcs/npc_skater_hoodie.glb",
	"june":    "res://assets/skatepark/npcs/npc_spectator_beanie.glb",
	"dev":     "res://assets/skatepark/npcs/npc_skater_flannel.glb",
	"lena":    "res://assets/skatepark/npcs/npc_spectator_rainjacket.glb",
	"nico":    "res://assets/skatepark/npcs/npc_skater_hoodie.glb",
}

const FALLBACK_GLBS := [
	"res://assets/skatepark/npcs/npc_skater_flannel.glb",
	"res://assets/skatepark/npcs/npc_skater_hoodie.glb",
	"res://assets/skatepark/npcs/npc_spectator_rainjacket.glb",
	"res://assets/skatepark/npcs/npc_spectator_beanie.glb",
]

var director: SkateparkNpcDirector
var npc_nodes: Dictionary = {}   # npc_id -> Node3D
var articulated_npc_count: int = 0
var capsule_fallback_count: int = 0
var last_bark: String = ""
var last_bark_t: float = 0.0
var last_ambient_reactions: Array = []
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
	if director != null and director.has_method("tick_ambient"):
		var amb: Dictionary = director.tick_ambient(_sim_t)
		var rx: Array = amb.get("reactions", [])
		if not rx.is_empty():
			last_ambient_reactions = rx
			if last_bark_t <= 0.0:
				var first: Dictionary = rx[0]
				var bk: String = str(first.get("bark", ""))
				if bk != "":
					var who: String = str(first.get("npc_id", "crew")).capitalize()
					last_bark = '%s: "%s"' % [who, bk]
					last_bark_t = 3.0

func session_reputation() -> Dictionary:
	if director != null and director.has_method("session_reputation"):
		return director.session_reputation()
	return {}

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

func _find_anim_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n as AnimationPlayer
	for c in n.get_children():
		var ap := _find_anim_player(c)
		if ap != null:
			return ap
	return null

func _start_idle_anim(inst: Node, phase_offset: float) -> void:
	var ap := _find_anim_player(inst)
	if ap == null:
		return
	var anim_name := ""
	for candidate in ["Idle_Hangout", "skate_cruise_carve", "walk_cycle"]:
		if ap.has_animation(candidate):
			anim_name = candidate
			break
	if anim_name == "":
		var list := ap.get_animation_list()
		if list.size() > 0:
			anim_name = str(list[0])
	if anim_name != "":
		var anim := ap.get_animation(anim_name)
		if anim != null:
			anim.loop_mode = Animation.LOOP_LINEAR
		ap.play(anim_name)
		if anim != null and anim.length > 0.05:
			ap.seek(fmod(phase_offset, anim.length), true)

func _ensure_avatars() -> void:
	if not npc_nodes.is_empty():
		return
	articulated_npc_count = 0
	capsule_fallback_count = 0
	var scene_cache: Dictionary = {}
	var board_scene: PackedScene = null
	if ResourceLoader.exists("res://assets/skatepark/props/harbor_skateboard.glb"):
		board_scene = load("res://assets/skatepark/props/harbor_skateboard.glb") as PackedScene
	for i in range(director.cast_order.size()):
		var nid: String = str(director.cast_order[i])
		var root := Node3D.new()
		root.name = "SkaterNPC_%s" % nid
		var glb_path: String = str(CAST_GLBS.get(nid, FALLBACK_GLBS[i % FALLBACK_GLBS.size()]))
		var ps: PackedScene = null
		if scene_cache.has(glb_path):
			ps = scene_cache[glb_path]
		elif ResourceLoader.exists(glb_path):
			ps = load(glb_path) as PackedScene
			scene_cache[glb_path] = ps
		if ps != null:
			var inst := ps.instantiate() as Node3D
			inst.name = "Rig_%s" % nid
			# Subtle natural height variation across the 8-person crew
			var sc := 0.96 + float((i * 3) % 5) * 0.02
			inst.scale = Vector3(sc, sc, sc)
			root.add_child(inst)
			_start_idle_anim(inst, float(i) * 0.73)
			articulated_npc_count += 1
		else:
			capsule_fallback_count += 1
		# Skaters keep a board resting beside them; spectators hang out board-free
		var is_spectator := glb_path.contains("spectator")
		if board_scene != null and not is_spectator:
			var b := board_scene.instantiate() as Node3D
			b.position = Vector3(0.42, 0.04, 0.12)
			b.rotation_degrees = Vector3(0.0, 24.0 + float(i) * 9.0, 0.0)
			root.add_child(b)
		add_child(root)
		npc_nodes[nid] = root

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
		var look_target := Vector3(0.0, node.position.y, -2.0)
		if node.position.distance_squared_to(look_target) > 0.25:
			node.look_at(look_target, Vector3.UP)
		node.visible = true
