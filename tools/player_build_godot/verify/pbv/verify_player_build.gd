## Automated, self-contained verification of the live player builder (tools/player_build_godot) in Godot 4.7.
## Mounted by run_verify.py in a scratch project: res://player_build = the addon, res://world_kit = Graphy 2's kit.
## Args after `--`: --out=<absolute path for the saved live build JSON>
## Prints `PBV_RESULT {json}` and quits 0 (all checks pass) or 1. Never touches godot_slice/. MIT, original.
extends Node3D

var checks := 0
var failures: Array[String] = []
var ctl: PlayerBuildController
var player: CharacterBody3D
var cam: Camera3D
var walk := Vector3.ZERO
var marker_presses := 0
var punch_presses := 0
var ticks := 0
var placed_signals := 0
var removed_signals := 0
var mode_signals := 0
var saved_signal := ""
var out_path := "user://live_builds/verify_out.json"
var info := {}

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_path = a.substr(6)
	PBVCommon.install_game_input()
	PBVCommon.make_stage(self)
	var pc := PBVCommon.make_player(self, Vector3(2, 0.05, 2))
	player = pc[0]
	cam = pc[1]
	_run.call_deferred()

func check(cond: bool, what: String) -> void:
	checks += 1
	if cond:
		print("PBV ok   ", what)
	else:
		failures.append(what)
		print("PBV FAIL ", what)

func _physics_process(delta: float) -> void:
	if player == null:
		return
	var iv := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var v := walk
	if iv.length() > 0.01:
		v = Vector3(iv.x, 0, iv.y) * 4.0
	player.velocity.x = v.x
	player.velocity.z = v.z
	if player.is_on_floor():
		player.velocity.y = 0.0
	else:
		player.velocity.y -= 9.81 * delta
	player.move_and_slide()

func _process(_delta: float) -> void:
	if Input.is_action_just_pressed("marker"):
		marker_presses += 1
	if Input.is_action_just_pressed("punch"):
		punch_presses += 1

func frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func physics(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func tap(code: Key, ctrl := false) -> void:
	Input.parse_input_event(PBVCommon.key_event(code, true, ctrl))
	await frames(2)
	Input.parse_input_event(PBVCommon.key_event(code, false, ctrl))
	await frames(2)

func wheel(down: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_WHEEL_DOWN if down else MOUSE_BUTTON_WHEEL_UP
	e.pressed = true
	e.position = Vector2(640, 360)
	Input.parse_input_event(e)
	await frames(2)

func teleport(p: Vector3) -> void:
	player.global_position = p
	player.velocity = Vector3.ZERO
	await physics(6)

func approx(a: float, b: float, eps := 0.02) -> bool:
	return absf(a - b) <= eps

func _run() -> void:
	await frames(3)
	ctl = PlayerBuildController.new().setup(self, player, cam, {"kit_path": "res://world_kit", "slot": "verify"})
	ctl.menu_tick.connect(func(_k: String) -> void: ticks += 1)
	ctl.piece_placed.connect(func(_id: String, _r: Dictionary) -> void: placed_signals += 1)
	ctl.piece_removed.connect(func(_id: String, _r: Dictionary) -> void: removed_signals += 1)
	ctl.mode_toggled.connect(func(_on: bool) -> void: mode_signals += 1)
	ctl.build_saved.connect(func(p: String, _n: int) -> void: saved_signal = p)
	await frames(2)
	var kit := FileAccess.file_exists("res://world_kit/prop_catalog.json")
	info["kit_mounted"] = kit
	check(ctl.pieces.structures.size() == 6, "6 structure pieces (wall floor ramp roof platform doorway)")
	check(ctl.pieces.props.size() >= 6, "prop palette has >= 6 entries (%d)" % ctl.pieces.props.size())
	check(ctl.pieces.kit_loaded == kit, "world_kit props loaded when mounted (kit=%s loaded=%s)" % [kit, ctl.pieces.kit_loaded])
	if kit:
		check(not ctl.pieces.find("props/sodium_streetlamp").is_empty() and ctl.pieces.find("props/sodium_streetlamp").get("source") == "kit", "kit sodium streetlamp in the palette")
	info["props"] = ctl.pieces.props.map(func(d: Dictionary) -> String: return "%s(%s)" % [d["id"], d.get("source", "")])
	info["key_b_users"] = PBInputGuard.actions_using_key(KEY_B)
	check(not ctl.active and InputMap.action_get_events("marker").size() == 1, "starts outside Build Mode, game InputMap intact")
	check(PBInputGuard.actions_using_key(KEY_B).is_empty() and "marker" in PBInputGuard.actions_using_key(KEY_N) \
		and ctl.status().get("toggle_rebinds", {}).get("marker", "") == "N", "B freed for Build Mode: soft marker moved to N")

	# --- B toggles Build Mode; colliding actions are suspended, movement/camera are not
	await tap(KEY_B)
	check(ctl.active, "B enters Build Mode")
	check(mode_signals == 1, "mode_toggled signal fired")
	check(InputMap.action_get_events("marker").is_empty() and InputMap.action_get_events("interact").is_empty() \
		and InputMap.action_get_events("punch").is_empty() and InputMap.action_get_events("board").is_empty(), "marker/interact/punch/board suspended in Build Mode")
	check(InputMap.action_get_events("move_forward").size() == 1 and InputMap.action_get_events("jump").size() == 1 \
		and InputMap.action_get_events("cam_left").size() == 1 and InputMap.action_get_events("run").size() == 1, "move/jump/run/camera kept")
	check(marker_presses == 0, "the B press did not also toggle the soft marker")
	check(ctl.hud != null and ctl.hud.visible, "SAO HUD visible")
	var z0 := player.global_position.z
	Input.action_press("move_forward")
	await physics(24)
	Input.action_release("move_forward")
	check(player.global_position.z < z0 - 0.8, "WASD still walks in Build Mode (moved %.2f m)" % (z0 - player.global_position.z))
	await teleport(Vector3(2, 0.05, 2))
	await frames(3)
	await tap(KEY_F)   # punch key = place in Build Mode; must not reach the game's punch action
	check(punch_presses == 0 and ctl.build_log.count() == 1, "F places (wall) instead of punching")
	await tap(KEY_Z)
	check(ctl.build_log.count() == 0, "Z undoes it")
	await get_tree().create_timer(1.1).timeout

	# --- ghost + snap ring
	await frames(3)
	var g := ctl.ghost_node()
	check(g != null and g.is_inside_tree(), "holographic ghost shown")
	var gm: ShaderMaterial = null
	if g:
		gm = (PBFx.geometry(g)[0] as GeometryInstance3D).material_override as ShaderMaterial
	check(gm != null and gm.shader.resource_path.ends_with("sao_holo_ghost.gdshader"), "ghost uses sao_holo_ghost shader")
	check(ctl.get_node_or_null("SnapRing") != null and (ctl.get_node("SnapRing") as Node3D).visible, "snap ring / hex reticle under the ghost")
	check(bool(ctl.candidate.get("valid", false)), "ghost valid (cyan) on open ground: %s" % ctl.candidate.get("reason", ""))
	check(not ctl.ghost_blocked(), "ghost not blocked")
	var cp: Vector3 = ctl.candidate.get("pos", Vector3.ZERO)
	var dist := Vector2(cp.x - player.global_position.x, cp.z - player.global_position.z).length()
	check(dist >= 1.4 and dist <= 18.5, "aim clamped to build reach (%.2f m)" % dist)

	# --- key controls
	var t0 := ticks
	await tap(KEY_R)
	check(approx(ctl.user_rot, 90.0), "R rotates 90°")
	await tap(KEY_G)
	check(ctl.fine, "G -> fine snap")
	await tap(KEY_R)
	check(approx(ctl.user_rot, 105.0), "R rotates 15° in fine snap")
	await tap(KEY_G)
	check(not ctl.fine, "G -> grid snap")
	await tap(KEY_E)
	check(int(ctl.selected["structures"]) == 1, "E cycles to next piece")
	await tap(KEY_Q)
	check(int(ctl.selected["structures"]) == 0, "Q cycles back")
	await tap(KEY_BRACKETRIGHT)
	check(int(ctl.selected["structures"]) == 1, "] cycles")
	await tap(KEY_3)
	check(ctl.current_def()["id"] == "ramp", "hotbar 3 = ramp")
	await wheel(true)
	check(ctl.current_def()["id"] == "roof", "wheel down = next")
	await wheel(false)
	check(ctl.current_def()["id"] == "ramp", "wheel up = previous")
	await tap(KEY_TAB)
	check(ctl.category == "props", "Tab -> PROPS")
	await tap(KEY_TAB)
	check(ctl.category == "structures", "Tab -> STRUCTURES")
	check(ticks - t0 >= 10, "menu_tick audio hook fired for every menu action (%d)" % (ticks - t0))

	# --- aimed placement with F, undo with Z
	await tap(KEY_2)
	await frames(2)
	var n0 := ctl.build_log.count()
	var ps0 := placed_signals
	var rs0 := removed_signals
	Engine.time_scale = 0.02   # software rendering frames are slow; stretch the 0.35 s materialize so it can be sampled
	await tap(KEY_F)
	check(ctl.build_log.count() == n0 + 1 and placed_signals == ps0 + 1, "F places the aimed floor (piece_placed fired)")
	var fid: String = ctl.build_log.order[-1] if not ctl.build_log.order.is_empty() else ""
	var rec: Dictionary = ctl.build_log.pieces.get(fid, {})
	var rp := PBBuildLog.rec_pos(rec) if not rec.is_empty() else Vector3.INF
	check(approx(fposmod(rp.x - 2.0, 4.0), 0.0, 0.001) and approx(fposmod(rp.z - 2.0, 4.0), 0.0, 0.001), "floor snapped to the 4 m grid (%s)" % rp)
	await frames(1)
	var mi: GeometryInstance3D = null
	if ctl.nodes.has(fid):
		mi = ctl.nodes[fid].get_node("Mesh") as GeometryInstance3D
	check(mi != null and (mi.material_override as ShaderMaterial).shader.resource_path.ends_with("sao_materialize.gdshader"), "placed piece uses sao_materialize")
	var p_early := float(mi.get_instance_shader_parameter("progress")) if mi else 1.0
	Engine.time_scale = 1.0
	await get_tree().create_timer(0.5).timeout
	var p_late := float(mi.get_instance_shader_parameter("progress")) if mi else 0.0
	check(p_early < 0.95 and approx(p_late, 1.0, 0.001), "materialize runs wireframe -> solid (%.2f -> %.2f)" % [p_early, p_late])
	await tap(KEY_Z)
	check(ctl.build_log.count() == n0 and removed_signals == rs0 + 1, "Z undoes the placement (piece_removed fired)")
	await frames(2)
	var sh := live_child(fid + "_shatter")
	check(sh != null and sh.get_node_or_null("Shards") != null, "removal shatters into cyan shards")
	await get_tree().create_timer(1.1).timeout
	check(live_child(fid + "_shatter") == null, "shattered piece freed")

	# --- the structure: floor + ramp + tower (walls, doorway, deck, roof) + bridge + streetlamp + fir
	var ids := {}
	var plan := [["floor", Vector3(2, 0, -6), 0.0, false], ["ramp", Vector3(2, 0, -6), 0.0, false],
		["floor", Vector3(2, 4, -10), 0.0, true], ["wall", Vector3(0.5, 0, -10), 0.0, false],
		["wall", Vector3(3.5, 0, -10), 0.0, false], ["doorway", Vector3(2, 0, -11.5), 0.0, false],
		["wall", Vector3(0.5, 4, -10), 0.0, true], ["doorway", Vector3(3.5, 4, -10), 0.0, true],
		["roof", Vector3(2, 8, -10), 0.0, true], ["platform", Vector3(6, 4, -10), 270.0, true],
		["sodium_streetlamp", Vector3(-1, 0, -3), 0.0, false], ["fir_a", Vector3(-4, 0, -10), 0.0, false]]
	for step in plan:
		var r := ctl.place_at(step[0], step[1], step[2], {"on_piece": step[3], "by": "verify"})
		check(bool(r.get("ok", false)), "place %s at %s: %s" % [step[0], step[1], r.get("reason", "ok")])
		if r.get("ok", false):
			ids[String(step[0]) + str(ids.size())] = r["id"]
	check(ctl.build_log.count() == 12, "12-piece structure built (%d)" % ctl.build_log.count())
	var wall_w := find_piece("wall")
	check(not wall_w.is_empty() and approx(float(wall_w["rot_y"]), 90.0, 0.01) and approx(PBBuildLog.rec_pos(wall_w).x, 0.1, 0.001), "wall snapped to the aimed (west) cell edge, inner side")
	var plat := find_piece("platform")
	check(not plat.is_empty() and approx(PBBuildLog.rec_pos(plat).x, 8.0, 0.001) and approx(PBBuildLog.rec_pos(plat).y, 3.75, 0.001), "bridge spans two cells at level 1 (deck top y=4)")

	# --- validation: overlaps and self-trap are blocked
	var dup := ctl.place_at("wall", Vector3(0.5, 0, -10), 0.0)
	check(not dup.get("ok", true) and String(dup.get("reason", "")).begins_with("overlaps"), "overlapping wall blocked: %s" % dup.get("reason", ""))
	var trap := ctl.place_at("ramp", player.global_position, 0.0)
	check(not trap.get("ok", true) and String(trap.get("reason", "")).contains("trap"), "ramp on the player blocked: %s" % trap.get("reason", ""))
	await tap(KEY_3)        # ramp, aimed at the existing ramp cell -> ghost must go red
	await teleport(Vector3(2, 0.05, 1))
	await frames(3)
	info["blocked_candidate"] = ctl.status()["candidate"]
	check(ctl.ghost_blocked() and not bool(ctl.candidate.get("valid", true)), "ghost turns crimson/amber when blocked (%s)" % ctl.candidate.get("reason", ""))
	await teleport(Vector3(2, 0.05, 2))
	await frames(40)

	# --- collision: walk up the ramp onto the level-1 deck; ray hits the bridge deck
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(Vector3(8, 20, -10), Vector3(8, -5, -10))
	var hit := space.intersect_ray(q)
	check(not hit.is_empty() and approx(float(hit["position"].y), 4.0, 0.03) and ctl.piece_id_of(hit["collider"]) != "", "bridge deck collision at y=4 (%s)" % (hit.get("position", "none")))
	var bodies := 0
	for n in ctl.live_root.get_children():
		if n.get_node_or_null("Body") is StaticBody3D:
			bodies += 1
	check(bodies == 10, "10 structure StaticBody3D colliders (%d)" % bodies)
	await teleport(Vector3(2, 0.05, -2.5))
	walk = Vector3(0, 0, -4.0)
	var top := 0.0
	for i in 240:
		await get_tree().physics_frame
		top = maxf(top, player.global_position.y)
		if player.global_position.z < -9.0:
			break
	walk = Vector3.ZERO
	await physics(10)
	info["ramp_walk"] = {"top": top, "end": [player.global_position.x, player.global_position.y, player.global_position.z]}
	check(top > 3.6 and approx(player.global_position.y, 4.0, 0.12) and player.is_on_floor(), "walked up the ramp onto the level-1 floor (y %.2f)" % player.global_position.y)
	await teleport(Vector3(2, 0.05, 2))

	# --- remove + undo restores the same piece
	var fir_id := String(find_piece("fir_a").get("id", ""))
	var rr := ctl.remove_piece(fir_id, "verify")
	check(rr.get("ok", false) and ctl.build_log.count() == 11, "remove piece %s" % fir_id)
	var ur := ctl.undo()
	check(ur.get("ok", false) and ur.get("undid", "") == "remove" and ctl.build_log.pieces.has(fir_id) and ctl.build_log.count() == 12, "undo restores the removed piece with its id")
	await get_tree().create_timer(0.9).timeout

	# --- save: Ctrl+S -> user://live_builds/verify.json + Cardinal toast
	await tap(KEY_S, true)
	var vpath := ProjectSettings.globalize_path("user://live_builds/verify.json")
	check(FileAccess.file_exists("user://live_builds/verify.json") and saved_signal == "user://live_builds/verify.json", "Ctrl+S saved %s" % vpath)
	check(ctl.hud.toast_text == "[SYSTEM] Structure materialized — 12 pieces saved", "Cardinal toast: %s" % ctl.hud.toast_text)
	var saved: Variant = JSON.parse_string(FileAccess.get_file_as_string("user://live_builds/verify.json"))
	check(typeof(saved) == TYPE_DICTIONARY and saved.get("schema") == "player_build/live/1" and saved["pieces"].size() == 12, "saved JSON is player_build/live/1 with 12 pieces")
	await frames(10)
	await get_tree().create_timer(0.3).timeout
	info["shot_hud_state"] = ctl.status()

	# --- B leaves Build Mode and restores the InputMap exactly
	await tap(KEY_B)
	check(not ctl.active and not ctl.hud.visible and ctl.ghost_node() == null, "B leaves Build Mode (HUD + ghost gone)")
	check(InputMap.action_get_events("marker").size() == 1 and InputMap.action_get_events("interact").size() == 1 \
		and InputMap.action_get_events("dive_attack").size() == 2, "suspended actions restored (marker, interact, dive_attack mouse+F)")
	check(marker_presses == 0, "leaving Build Mode did not toggle the marker either")

	# --- AgentBridge adapter (AI playtesters co-build)
	var ad := PlayerBuildBridgeAdapter.new(ctl)
	var st := ad.handle("build_status", {})
	check(st["ok"] and int(st["result"]["pieces"]) == 12, "build_status")
	var lp := ad.handle("build_list_pieces", {})
	check(lp["ok"] and lp["result"]["structures"].size() == 6 and lp["result"]["props"].size() >= 6, "build_list_pieces")
	var bm := ad.handle("build_mode", {"on": true})
	check(bm["ok"] and ctl.active, "build_mode on")
	var bp := ad.handle("build_place", {"piece": "wall", "cell": [-2, -2], "level": 0, "edge": "S", "by": "grok"})
	check(bp["ok"] and bp["result"]["record"]["by"] == "agent:grok", "build_place wall by cell/edge: %s" % bp.get("error", ""))
	var bp2 := ad.handle("build_place", {"piece": "wall", "cell": [-2, -2], "level": 0, "edge": "S"})
	check(not bp2["ok"] and bp2["error"]["code"] == "blocked", "build_place onto an existing wall -> blocked")
	var bad := ad.handle("build_place", {"piece": "dragon", "pos": [0, 0, 0]})
	check(not bad["ok"] and bad["error"]["code"] == "unknown_piece", "unknown piece rejected")
	var wid := String(bp["result"]["id"]) if bp["ok"] else ""
	check(ad.handle("build_remove", {"id": wid})["ok"], "build_remove")
	check(ad.handle("build_undo", {})["ok"] and ctl.build_log.pieces.has(wid), "build_undo")
	check(ad.handle("build_remove", {"id": wid})["ok"] and ctl.build_log.count() == 12, "build_remove again (12 pieces)")
	await get_tree().create_timer(1.0).timeout
	var bs := ad.handle("build_save", {"path": out_path})
	check(bs["ok"] and int(bs["result"]["count"]) == 12, "build_save -> %s" % out_path)
	check(ad.handle("build_mode", {"on": false})["ok"] and not ctl.active, "build_mode off")
	check(ad.handle("build_fly", {})["error"]["code"] == "unknown_action", "unknown build action rejected")

	# --- reload the saved file into a fresh controller
	var holder := Node3D.new()
	holder.name = "ReloadTest"
	add_child(holder)
	var ctl2 := PlayerBuildController.new().setup(holder, player, cam, {"kit_path": "res://world_kit", "slot": "reload", "hud": false})
	var lr := ctl2.load_build(out_path)
	var same: bool = bool(lr.get("ok", false)) and ctl2.build_log.count() == 12
	for id in ctl.build_log.order:
		var a: Dictionary = ctl.build_log.pieces[id]
		var b: Dictionary = ctl2.build_log.pieces.get(id, {})
		same = same and not b.is_empty() and PBBuildLog.rec_pos(a).is_equal_approx(PBBuildLog.rec_pos(b)) and approx(float(a["rot_y"]), float(b["rot_y"]), 0.001)
	check(same, "saved build reloads with identical ids and poses")
	ctl2.live_root.queue_free()
	ctl2.queue_free()
	await frames(3)

	var res := {"checks": checks, "fail_count": failures.size(), "failures": failures, "saved": ProjectSettings.globalize_path(out_path),
		"slot_file": vpath, "info": info}
	print("PBV_RESULT ", JSON.stringify(res))
	get_tree().quit(0 if failures.is_empty() else 1)

func live_child(n: String) -> Node:
	return ctl.live_root.get_node_or_null(n)

func find_piece(piece: String) -> Dictionary:
	for id in ctl.build_log.order:
		if String(ctl.build_log.pieces[id].get("piece", "")) == piece:
			return ctl.build_log.pieces[id]
	return {}
