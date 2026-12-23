class_name PlayerBuildController
extends Node3D
## Live player environment builder for White Hat, Black Tricks: Fortnite-style building during playtests with a
## Sword Art Online (Cardinal System) look. Drop-in: one node, no autoloads, no edits to existing scripts needed.
##
##   var pb := PlayerBuildController.new()
##   pb.setup(main, player, player.camera)          # parent for the LiveBuild root, the player body, its camera
##   pb.piece_placed.connect(func(id, rec): ...)     # audio hooks: piece_placed / piece_removed / mode_toggled / menu_tick
##
## Controls (Build Mode): B toggle · R rotate (90°, 15° in fine snap) · G grid/fine snap · Q/E or [/] or wheel cycle ·
## 1-6 hotbar · Tab structures/props · LMB or F place · RMB (mouse captured) or X remove aimed piece · Z undo ·
## Ctrl+S save to user://live_builds/<slot>.json. WASD / Shift / Space / camera keep working (PBInputGuard).
## Placement rules match shared-tools/world_build (PBGrid), so every saved build imports with `wb import-live`.
## MIT License - original code for White Hat, Black Tricks.

signal mode_toggled(on: bool)
signal piece_placed(id: String, record: Dictionary)
signal piece_removed(id: String, record: Dictionary)
signal menu_tick(kind: String)              # select / category / snap / rotate / undo / save / blocked / error
signal build_saved(path: String, count: int)
signal placement_blocked(reason: String)

const BUILD_LAYER := PBPieces.BUILD_LAYER
const MAX_PIECES := 2000
const PLAYER_RADIUS := 0.35
const PLAYER_HEIGHT := 1.8

@export var toggle_key: Key = KEY_B
@export var save_slot := "playtest"
@export var kit_path := "res://world_kit"
@export var input_enabled := true          # keyboard / mouse handling (the bridge adapter works either way)
@export var suspend_actions: PackedStringArray = PackedStringArray(PBInputGuard.DEFAULT_SUSPEND)
@export var animate := true                # materialize / shatter effects (off = instant, e.g. for loading)

var player: Node3D
var camera: Camera3D
var pieces: PBPieces
var build_log: PBBuildLog
var hud: SaoBuildHud
var guard := PBInputGuard.new()
var toggle_rebinds := {}   # game actions moved off the toggle key at setup: {"marker": "N"}
var live_root: Node3D
var heightmap: Object = null               # anything with height_at(x, z) (WKHeightmap), optional

var active := false
var category := "structures"
var selected := {"structures": 0, "props": 0}
var fine := false
var user_rot := 0.0
var candidate := {}                        # pos, rot_y, valid, reason, def, aim
var last_error := ""
var last_save_path := ""
var nodes := {}                            # piece id -> Node3D

var _ghost: Node3D
var _ghost_key := ""
var _ring: MeshInstance3D
var _ghost_mat: ShaderMaterial
var _ghost_prop_mat: ShaderMaterial
var _ring_mat: ShaderMaterial

## Wire the builder into a scene. Returns self. opts: kit_path, slot, heightmap (Object with height_at), hud (bool),
## toggle_key (Key, default B), toggle_rebind (Key the game's actions on the toggle key move to, default N;
## KEY_NONE = just drop them), free_toggle (bool, default true; false = leave them, both fire on the same press).
## Call it AFTER the game has built its InputMap (Main.setup_input / DayOne.setup).
func setup(parent: Node, player_node: Node3D, cam: Camera3D, opts := {}) -> PlayerBuildController:
	name = "PlayerBuild"
	player = player_node
	camera = cam
	kit_path = String(opts.get("kit_path", kit_path))
	save_slot = String(opts.get("slot", save_slot))
	heightmap = opts.get("heightmap", null)
	toggle_key = int(opts.get("toggle_key", toggle_key)) as Key
	if bool(opts.get("free_toggle", true)):
		toggle_rebinds = guard.free_key(toggle_key, int(opts.get("toggle_rebind", KEY_N)) as Key)
	pieces = PBPieces.new(kit_path)
	build_log = PBBuildLog.new(save_slot, String(opts.get("author", "player")))
	live_root = Node3D.new()
	live_root.name = "LiveBuild"
	live_root.top_level = true   # pieces are placed in world coordinates whatever the parent's transform
	top_level = true
	parent.add_child(live_root)
	parent.add_child(self)
	if bool(opts.get("hud", true)):
		hud = SaoBuildHud.new()
		hud.name = "SaoBuildHud"
		add_child(hud)
		hud.visible = false
	_make_ghost_materials()
	_refresh_hud()
	return self

func _exit_tree() -> void:
	guard.restore()   # never leave the game's InputMap edited
	guard.unfree_key()

# ------------------------------------------------------------------ mode / selection

func set_active(on: bool) -> void:
	if on == active:
		return
	active = on
	if on:
		guard.suspend(Array(suspend_actions))
	else:
		guard.restore()
		_free_ghost()
		candidate = {}
	if hud:
		hud.visible = on
	_refresh_hud()
	mode_toggled.emit(on)
	menu_tick.emit("mode")

func toggle() -> void:
	set_active(not active)

func current_def() -> Dictionary:
	var l := pieces.list(category)
	if l.is_empty():
		return {}
	return l[clampi(int(selected[category]), 0, l.size() - 1)]

func select_index(i: int) -> void:
	var l := pieces.list(category)
	if l.is_empty():
		return
	selected[category] = posmod(i, l.size())
	user_rot = 0.0
	menu_tick.emit("select")
	_refresh_hud()

func cycle(step: int) -> void:
	select_index(int(selected[category]) + step)

## 1-6 picks a row on the current page of 6.
func hotbar(n: int) -> void:
	var page := int(int(selected[category]) / 6.0)
	var i := page * 6 + n
	if i < pieces.list(category).size():
		select_index(i)

func set_category(c: String) -> void:
	if c in ["structures", "props"] and c != category:
		category = c
		user_rot = 0.0
		menu_tick.emit("category")
		_refresh_hud()

func toggle_category() -> void:
	set_category("props" if category == "structures" else "structures")

func toggle_fine() -> void:
	fine = not fine
	user_rot = snappedf(user_rot, 15.0 if fine else 90.0)
	menu_tick.emit("snap")
	_refresh_hud()

func rotate_piece(dir := 1) -> void:
	user_rot = PBGrid.wrap_deg(user_rot + dir * rot_step())
	menu_tick.emit("rotate")
	_refresh_hud()

func rot_step() -> float:
	return float(pieces.grid.get("fine_rot_deg", 15.0)) if fine else float(pieces.grid.get("rot_deg", 90.0))

# ------------------------------------------------------------------ input

func _input(event: InputEvent) -> void:
	if not input_enabled:
		return
	if event is InputEventKey:
		var k := event as InputEventKey
		if not k.pressed or k.echo:
			return
		var code := k.physical_keycode if k.physical_keycode != KEY_NONE else k.keycode
		if code == toggle_key and not k.ctrl_pressed:
			toggle()
			_eat()
			return
		if not active:
			return
		if _on_key(code, k.ctrl_pressed):
			_eat()
	elif event is InputEventMouseButton and active:
		var mb := event as InputEventMouseButton
		if not mb.pressed:
			return
		match mb.button_index:
			MOUSE_BUTTON_LEFT:
				place_aimed()
				if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
					Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
				_eat()
			MOUSE_BUTTON_RIGHT:
				if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:   # uncaptured right-drag = camera orbit
					remove_aimed()
					_eat()
			MOUSE_BUTTON_WHEEL_UP:
				cycle(-1)
				_eat()
			MOUSE_BUTTON_WHEEL_DOWN:
				cycle(1)
				_eat()

func _on_key(code: Key, ctrl: bool) -> bool:
	if ctrl:
		match code:
			KEY_S:
				save()
				return true
			KEY_Z:
				undo()
				return true
		return false
	match code:
		KEY_R:
			rotate_piece(1)
		KEY_G:
			toggle_fine()
		KEY_Q, KEY_BRACKETLEFT:
			cycle(-1)
		KEY_E, KEY_BRACKETRIGHT:
			cycle(1)
		KEY_TAB:
			toggle_category()
		KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6:
			hotbar(code - KEY_1)
		KEY_F:
			place_aimed()
		KEY_X:
			remove_aimed()
		KEY_Z:
			undo()
		_:
			return false
	return true

func _eat() -> void:
	var vp := get_viewport()
	if vp:
		vp.set_input_as_handled()

# ------------------------------------------------------------------ aim + candidate

func _process(_delta: float) -> void:
	if not active or camera == null or player == null:
		return
	update_candidate()

## Ray from the screen centre (third-person camera), clamped to the build reach around the player.
func aim() -> Dictionary:
	var out := {"point": player.global_position + _flat_forward() * 6.0, "on_piece": false, "piece_id": "", "hit": false}
	if camera == null or not camera.is_inside_tree():
		return out
	var vs := camera.get_viewport().get_visible_rect().size
	var o := camera.project_ray_origin(vs / 2.0)
	var dir := camera.project_ray_normal(vs / 2.0)
	var pp := player.global_position
	var max_len := pieces.reach.y + o.distance_to(pp) + 4.0
	var q := PhysicsRayQueryParameters3D.create(o, o + dir * max_len, 1 | BUILD_LAYER)
	if player is CollisionObject3D:
		q.exclude = [(player as CollisionObject3D).get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	var p: Vector3 = o + dir * max_len
	if not hit.is_empty():
		p = hit["position"]
		out["hit"] = true
		var pid := piece_id_of(hit["collider"])
		if pid != "":
			out["on_piece"] = true
			out["piece_id"] = pid
	var flat := Vector2(p.x - pp.x, p.z - pp.z)
	var d := flat.length()
	var clamped := false
	if d < pieces.reach.x:
		var fw := _flat_forward()
		var f2 := flat.normalized() if d > 0.05 else Vector2(fw.x, fw.z)
		p = Vector3(pp.x + f2.x * pieces.reach.x, p.y, pp.z + f2.y * pieces.reach.x)
		clamped = true
	elif d > pieces.reach.y:
		p = Vector3(pp.x + flat.x / d * pieces.reach.y, p.y, pp.z + flat.y / d * pieces.reach.y)
		clamped = true
	if clamped or hit.is_empty():
		p.y = ground_y(p.x, p.z, pp.y)
		out["on_piece"] = false
	out["point"] = p
	return out

func _flat_forward() -> Vector3:
	var f := -camera.global_transform.basis.z if camera else Vector3.FORWARD
	f.y = 0.0
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD

func camera_yaw() -> float:
	return PBGrid.yaw_of(_flat_forward())

## Ground height: heightmap if given, else a physics ray straight down (world + build pieces).
func ground_y(x: float, z: float, near_y: float) -> float:
	if heightmap != null and heightmap.has_method("height_at"):
		return float(heightmap.call("height_at", x, z))
	if not is_inside_tree():
		return near_y
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, near_y + 40.0, z), Vector3(x, near_y - 120.0, z), 1 | BUILD_LAYER)
	if player is CollisionObject3D:
		q.exclude = [(player as CollisionObject3D).get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return float(hit["position"].y) if not hit.is_empty() else near_y

func piece_id_of(n: Variant) -> String:
	var node := n as Node
	while node != null and node != live_root:
		if node.has_meta("pb_id"):
			return String(node.get_meta("pb_id"))
		node = node.get_parent()
	return ""

## Where the selected piece would go for an aim point (grid / fine rules), without validating.
func solve(def: Dictionary, aim_point: Vector3, on_piece: bool, yaw := NAN) -> Dictionary:
	if is_nan(yaw):
		yaw = camera_yaw() if camera else 0.0
	var cell := float(pieces.grid["cell"])
	if def["category"] == "structures":
		var oy := build_log.origin_y if build_log.has_origin else aim_point.y
		if fine:
			var r := PBGrid.wrap_deg(PBGrid.quantize_deg(yaw, 90.0) + user_rot)
			return PBGrid.snap_free(def, aim_point, aim_point.y, r, float(pieces.grid.get("fine_step", 0.5)))
		var base := PBGrid.level_y(aim_point.y, oy, float(pieces.grid["level"]), on_piece)
		return PBGrid.snap_structure(def, aim_point, base, yaw, user_rot, cell)
	var rot := PBGrid.wrap_deg(PBGrid.quantize_deg(yaw + 180.0, 90.0) + user_rot)   # prop fronts (+Z) face you
	var step := 0.05 if fine else float(pieces.grid.get("prop_step", 0.5))
	return PBGrid.snap_free(def, aim_point, aim_point.y, rot, step)

## Validate a placement: world_build-identical overlap rules vs existing solid pieces, plus "don't trap the player".
func validate(def: Dictionary, pos: Vector3, rot_y: float, ignore_id := "") -> Dictionary:
	if build_log.count() >= MAX_PIECES:
		return {"valid": false, "reason": "build limit reached (%d pieces)" % MAX_PIECES}
	var box := {"pos": pos, "footprint": def["footprint"], "height": float(def["height"]), "rot_y": rot_y}
	if not bool(def.get("solid", true)):
		return {"valid": true, "reason": ""}
	if player:
		var pp := player.global_position
		var pbox := {"pos": pp, "footprint": Vector2(PLAYER_RADIUS * 2.0, PLAYER_RADIUS * 2.0), "height": PLAYER_HEIGHT, "rot_y": 0.0}
		if PBGrid.boxes_overlap(box, pbox):
			return {"valid": false, "reason": "would trap you - step back"}
	for id in build_log.order:
		if id == ignore_id:
			continue
		var rec: Dictionary = build_log.pieces[id]
		if not bool(rec.get("solid", true)):
			continue
		if PBGrid.boxes_overlap(box, PBBuildLog.rec_box(rec)):
			return {"valid": false, "reason": "overlaps %s %s" % [String(rec.get("piece", "piece")), id], "with": id}
	return {"valid": true, "reason": ""}

func update_candidate() -> Dictionary:
	var def := current_def()
	if def.is_empty():
		return {}
	var a := aim()
	var s := solve(def, a["point"], a["on_piece"])
	var v := validate(def, s["pos"], s["rot_y"])
	candidate = {"def": def, "pos": s["pos"], "rot_y": s["rot_y"], "valid": v["valid"], "reason": v["reason"], "aim": a}
	_show_ghost(def, s["pos"], s["rot_y"], v["valid"])
	_refresh_hud()
	return candidate

# ------------------------------------------------------------------ place / remove / undo

func place_aimed() -> Dictionary:
	if not active:
		return {"ok": false, "error": "not_in_build_mode"}
	var c := update_candidate()
	if c.is_empty():
		return {"ok": false, "error": "no_piece"}
	if not c["valid"]:
		last_error = String(c["reason"])
		placement_blocked.emit(last_error)
		menu_tick.emit("blocked")
		return {"ok": false, "error": "blocked", "reason": last_error}
	return _commit(c["def"], c["pos"], c["rot_y"], "player")

## Place by id at a world point (AI playtesters, tests). snap = true runs the same grid rules as aiming there.
func place_at(piece: String, at: Vector3, rot_y := 0.0, opts := {}) -> Dictionary:
	var def := pieces.find(piece)
	if def.is_empty():
		return {"ok": false, "error": "unknown_piece", "reason": "no piece '%s'" % piece}
	var pos := at
	var r := PBGrid.wrap_deg(rot_y)
	if bool(opts.get("snap", true)):
		var saved_rot := user_rot
		var saved_fine := fine
		user_rot = 0.0
		fine = bool(opts.get("fine", false))
		var yaw := rot_y if def["category"] == "structures" else PBGrid.wrap_deg(rot_y - 180.0)
		var s := solve(def, at, bool(opts.get("on_piece", false)), yaw)
		user_rot = saved_rot
		fine = saved_fine
		pos = s["pos"]
		r = s["rot_y"]
	var v := validate(def, pos, r)
	if not v["valid"]:
		last_error = String(v["reason"])
		placement_blocked.emit(last_error)
		return {"ok": false, "error": "blocked", "reason": last_error, "pos": [pos.x, pos.y, pos.z], "rot_y": r}
	return _commit(def, pos, r, String(opts.get("by", "agent")))

func _commit(def: Dictionary, pos: Vector3, rot_y: float, by: String, id := "", undoable := true) -> Dictionary:
	if not build_log.has_origin:
		build_log.set_origin(pos.y - float(def.get("y_offset", 0.0)) if def["category"] == "structures" else pos.y, pieces.grid)
	var rec := {"id": id if id != "" else build_log.new_id(), "category": def["category"], "piece": def["id"],
		"pos": [pos.x, pos.y, pos.z], "rot_y": rot_y, "footprint": [def["footprint"].x, def["footprint"].y],
		"height": float(def["height"]), "solid": bool(def.get("solid", true)), "by": by, "t_ms": Time.get_ticks_msec()}
	if def["category"] == "structures":
		rec["wb_asset"] = def["wb_asset"]
	else:
		rec["catalog_id"] = def["id"]
		rec["glb_path"] = def.get("glb_path", "")
		rec["wb_builtin"] = def.get("wb_builtin", "builtin:crate")
		rec["source"] = def.get("source", "primitive")
	build_log.add(rec, undoable)
	_spawn(rec, def, animate)
	last_error = ""
	piece_placed.emit(String(rec["id"]), rec)
	menu_tick.emit("place")
	_refresh_hud()
	return {"ok": true, "id": rec["id"], "record": rec}

func _spawn(rec: Dictionary, def: Dictionary, anim: bool) -> Node3D:
	var n := pieces.make_node(def, false)
	n.name = String(rec["id"])
	n.set_meta("pb_id", rec["id"])
	n.position = PBBuildLog.rec_pos(rec)
	n.rotation.y = deg_to_rad(float(rec["rot_y"]))
	live_root.add_child(n)
	if def["category"] == "structures":
		var mi := n.get_node("Mesh") as MeshInstance3D
		mi.material_override = PBFx.structure_material(def["color"])
		var body := n.get_node_or_null("Body")
		if body:
			body.set_meta("pb_id", rec["id"])
	else:
		PBFx.mark_prop(n)
	nodes[String(rec["id"])] = n
	var y0 := n.position.y
	var y1 := y0 + float(def["height"])
	if anim:
		PBFx.materialize(n, y0, y1)
	else:
		PBFx.set_progress(n, y0, y1, 1.0)
	return n

func remove_aimed() -> Dictionary:
	if not active:
		return {"ok": false, "error": "not_in_build_mode"}
	var a := aim()
	if String(a["piece_id"]) == "":
		menu_tick.emit("error")
		return {"ok": false, "error": "nothing_aimed", "reason": "aim at a built piece"}
	return remove_piece(String(a["piece_id"]), "player")

func remove_piece(id: String, by := "agent", undoable := true) -> Dictionary:
	if not build_log.pieces.has(id):
		return {"ok": false, "error": "unknown_id", "reason": "no piece '%s'" % id}
	var rec := build_log.remove(id, undoable)
	var n: Node3D = nodes.get(id)
	nodes.erase(id)
	if n and is_instance_valid(n):
		n.set_meta("pb_id", "")
		n.name = "%s_shatter" % id
		var h := float(rec.get("height", 2.0))
		var fp: Array = rec.get("footprint", [1, 1])
		if animate:
			PBFx.shatter(n, n.position.y, n.position.y + h, Vector3(float(fp[0]), h, float(fp[1])))
		else:
			n.queue_free()
	piece_removed.emit(id, rec)
	menu_tick.emit("remove")
	_refresh_hud()
	return {"ok": true, "id": id, "record": rec, "by": by}

func undo() -> Dictionary:
	var e := build_log.pop_undo()
	if e.is_empty():
		menu_tick.emit("error")
		return {"ok": false, "error": "nothing_to_undo"}
	menu_tick.emit("undo")
	if e["op"] == "place":
		var r := remove_piece(String(e["id"]), "undo", false)
		r["undid"] = "place"
		return r
	var rec: Dictionary = e["rec"]
	var def := pieces.find(String(rec["category"]) + "/" + String(rec["piece"]))
	if def.is_empty():
		return {"ok": false, "error": "unknown_piece"}
	var res := _commit(def, PBBuildLog.rec_pos(rec), float(rec["rot_y"]), String(rec.get("by", "player")), String(rec["id"]), false)
	res["undid"] = "remove"
	return res

# ------------------------------------------------------------------ save / load

func default_path(slot := "") -> String:
	return "user://live_builds/%s.json" % (slot if slot != "" else save_slot)

func save(path := "") -> Dictionary:
	var p := path if path != "" else default_path()
	var err := build_log.save(p)
	if err != OK:
		last_error = "save failed: %s" % error_string(err)
		menu_tick.emit("error")
		if hud:
			hud.toast("[SYSTEM] Save failed - %s" % error_string(err))
		return {"ok": false, "error": "save_failed", "reason": last_error}
	last_save_path = p
	var n := build_log.count()
	if hud:
		hud.toast("[SYSTEM] Structure materialized — %d pieces saved" % n)
	build_saved.emit(p, n)
	menu_tick.emit("save")
	return {"ok": true, "path": p, "abs_path": ProjectSettings.globalize_path(p), "count": n}

## Replace the live build with a saved file (no effects). Returns {ok, count}.
func load_build(path: String) -> Dictionary:
	var b := PBBuildLog.load_file(path)
	if b == null:
		return {"ok": false, "error": "bad_file", "reason": "%s is not a live build" % path}
	clear()
	build_log = b
	var missing: Array = []
	for rec in b.ordered():
		var def := pieces.find(String(rec["category"]) + "/" + String(rec.get("piece", "")))
		if def.is_empty():
			missing.append(rec["id"])
			continue
		_spawn(rec, def, false)
	_refresh_hud()
	return {"ok": true, "count": b.count(), "missing": missing}

func clear() -> void:
	for n in live_root.get_children():
		n.queue_free()
	nodes.clear()
	build_log = PBBuildLog.new(save_slot, build_log.author if build_log else "player")

func status() -> Dictionary:
	var def := current_def()
	var c := {}
	if not candidate.is_empty():
		c = {"pos": [candidate["pos"].x, candidate["pos"].y, candidate["pos"].z], "rot_y": candidate["rot_y"],
			"valid": candidate["valid"], "reason": candidate["reason"]}
	var origin: Variant = null
	if build_log.has_origin:
		origin = build_log.origin_y
	return {"active": active, "category": category, "selected": def.get("id", ""), "snap": "fine" if fine else "grid",
		"user_rot": user_rot, "pieces": build_log.count(), "undo_depth": build_log.undo_stack.size(),
		"last_error": last_error, "save_path": last_save_path, "candidate": c, "kit": pieces.kit_loaded,
		"grid_origin_y": origin, "build_id": build_log.build_id, "toggle_rebinds": toggle_rebinds}

# ------------------------------------------------------------------ ghost + HUD

func _make_ghost_materials() -> void:
	_ghost_mat = ShaderMaterial.new()
	_ghost_mat.shader = preload("shaders/sao_holo_ghost.gdshader")
	_ghost_prop_mat = ShaderMaterial.new()
	_ghost_prop_mat.shader = _ghost_mat.shader
	_ghost_prop_mat.set_shader_parameter("use_face_edges", false)
	_ghost_prop_mat.set_shader_parameter("fill_alpha", 0.2)
	_ring_mat = ShaderMaterial.new()
	_ring_mat.shader = preload("shaders/sao_snap_ring.gdshader")

func _free_ghost() -> void:
	if _ghost and is_instance_valid(_ghost):
		_ghost.queue_free()
	_ghost = null
	_ghost_key = ""
	if _ring:
		_ring.visible = false

func _show_ghost(def: Dictionary, pos: Vector3, rot_y: float, valid: bool) -> void:
	if _ghost_key != String(def["key"]):
		if _ghost and is_instance_valid(_ghost):
			_ghost.queue_free()
		_ghost = pieces.make_node(def, true)
		_ghost.name = "BuildGhost"
		var mat := _ghost_mat if def["category"] == "structures" else _ghost_prop_mat
		for g in PBFx.geometry(_ghost):
			g.material_override = mat
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_ghost)
		_ghost_key = String(def["key"])
	if _ring == null:
		_ring = MeshInstance3D.new()
		_ring.name = "SnapRing"
		var pm := PlaneMesh.new()
		pm.size = Vector2.ONE
		_ring.mesh = pm
		_ring.material_override = _ring_mat
		_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_ring)
	_ghost.global_position = pos
	_ghost.global_rotation = Vector3(0, deg_to_rad(rot_y), 0)
	var b := 0.0 if valid else 1.0
	_ghost_mat.set_shader_parameter("blocked", b)
	_ghost_prop_mat.set_shader_parameter("blocked", b)
	_ring_mat.set_shader_parameter("blocked", b)
	var fp: Vector2 = def["footprint"]
	var sz := Vector2(maxf(fp.x, 1.2) + 1.0, maxf(fp.y, 1.2) + 1.0)
	_ring.visible = true
	_ring.global_position = Vector3(pos.x, pos.y - float(def.get("y_offset", 0.0)) + 0.04, pos.z)
	_ring.global_rotation = Vector3(0, deg_to_rad(rot_y), 0)
	_ring.scale = Vector3(sz.x, 1.0, sz.y)
	_ring_mat.set_shader_parameter("size", sz)
	_ring_mat.set_shader_parameter("footprint", fp)

func ghost_blocked() -> bool:
	return _ghost_mat != null and float(_ghost_mat.get_shader_parameter("blocked")) > 0.5

func ghost_node() -> Node3D:
	return _ghost

func _refresh_hud() -> void:
	if hud == null:
		return
	var items: Array = []
	for d in pieces.list(category):
		items.append({"label": d["label"], "icon": d["icon"]})
	var def := current_def()
	var lvl := ""
	if not candidate.is_empty() and build_log.has_origin and def.get("category", "") == "structures" and not fine:
		var L := roundi((float(candidate["pos"].y) - float(def.get("y_offset", 0.0)) - build_log.origin_y) / float(pieces.grid["level"]))
		lvl = "LEVEL %d  ·  ROT %d°" % [L, roundi(float(candidate["rot_y"]))]
	elif not candidate.is_empty():
		lvl = "ROT %d°" % roundi(float(candidate["rot_y"]))
	hud.refresh({"category": category, "items": items, "selected": int(selected[category]),
		"snap_text": ("SNAP: FINE %sm" % str(pieces.grid.get("fine_step", 0.5))) if fine else ("SNAP: GRID %dm" % int(pieces.grid["cell"])),
		"rot_text": "ROTATE %d°" % int(rot_step()), "count": build_log.count(), "undo": build_log.undo_stack.size(),
		"valid": bool(candidate.get("valid", true)), "reason": String(candidate.get("reason", "")),
		"piece_label": String(def.get("label", "")), "level_text": lvl, "kit": pieces.kit_loaded, "active": active})
