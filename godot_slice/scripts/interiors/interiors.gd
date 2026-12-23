class_name Interiors
extends Node
## Dec 12: reusable interior transitions (roadmap Phase 3.1 seed). A door on the street is an entry in
## DOORS; [E] at it fades out, instances that door's interior scene far from town at BASE, stores where
## Jules stood (position, yaw, board), and fades in inside. [E] at the interior's exit door frees the
## scene and puts Jules back on the same street spot facing out. The outdoor sim never stops: the clock,
## needs, traffic, buses and pedestrians keep running while he's inside (so nothing needs restoring
## except Jules). Saving inside stores flags.interior; loading such a save puts him back at the door.
## Each interior scene's root script exposes spawn / exit_door (room-local) and setup(main). It may also have
## focus(room-local place) -> [key, hint] and interact(key) for the things in the room.

const BASE := Vector3(-5000, 0, 5000)
const DOORS := {
	"cafe_row_coffee": {"scene": "res://scenes/interiors/cafe_row_coffee.tscn", "title": "Cafe Row Coffee",
		"door": Vector3(15.0, 0.0, -3.3), "out": Vector3(15.0, 0.1, -2.3), "out_yaw": PI,
		"open": 360, "close": 1380, "panel": [Vector3(15.0, 1.5, -4.0), Vector3(4.0, 3.0, 0.25)]},
	"harbor_pawn": {"scene": "res://scenes/interiors/harbor_pawn.tscn", "title": "Harbor Pawn & Loan",
		"door": Vector3(30.0, 0.0, -3.4), "out": Vector3(30.0, 0.1, -2.4), "out_yaw": PI,
		"open": 600, "close": 1260, "panel": [Vector3(30.0, 1.2, -4.0), Vector3(1.4, 2.4, 0.25)],
		"sign": "HARBOR PAWN & LOAN", "facade": Vector3(6.0, 3.6, 0.2)},
	# Dec 12: the Cafe Row Skatepark, an always-open separately loaded area; you keep your board on
	"skatepark": {"scene": "res://scenes/skatepark/skatepark.tscn", "title": "Cafe Row Skatepark",
		"door": Vector3(40.0, 0.0, -3.4), "out": Vector3(40.0, 0.1, -2.3), "out_yaw": PI,
		"open": 0, "close": 1441, "panel": [Vector3(40.0, 1.2, -4.0), Vector3(3.2, 2.4, 0.25)],
		"sign": "SKATEPARK", "facade": Vector3(5.0, 3.2, 0.2), "always": true, "keep_board": true,
		"exit_hint": "[E] back out to Front St"},
	# Dec 22: the Pixel Arcade. Its door is part of the painted shop front, so there is no panel, only an OPEN sign
	"pixel_arcade": {"scene": "res://scenes/interiors/pixel_arcade.tscn", "title": "Pixel Arcade",
		"door": Vector3(-16.0, 0.0, 12.4), "out": Vector3(-16.0, 0.15, 11.6), "out_yaw": 0.0,
		"open": 540, "close": 1440, "open_sign": Vector3(-16.0, 1.75, 12.8), "station": "arcade",
		"exit_hint": "[E] step back out onto Front St", "closed_line": "(Locked. In the dark the machines are playing without me.)"},
}
const REACH := 1.7
const FADE_S := 0.35

signal entered(id: String)
signal exited(id: String)

var main: Node
var current := ""
var node: Node3D                     # the loaded interior scene
var ret := {}                        # {pos, yaw, board}
var gate: Callable                   # (door id) -> bool: is this door a loaded-interior door right now?
var log_events: Array = []
var _panels := {}                    # door id -> StaticBody3D closing the street opening while gated
var _open_signs := {}                # door id -> the OPEN sign of a door the town already has

func setup(m: Node) -> Interiors:
	main = m
	name = "Interiors"
	for id in DOORS:
		var d: Dictionary = DOORS[id]
		if d.has("open_sign"):
			var os := Label3D.new()
			os.text = "OPEN"
			os.font_size = 72
			os.pixel_size = 0.0034
			os.modulate = Color(1.0, 0.85, 0.95)
			os.outline_size = 16
			os.outline_modulate = Color(1.0, 0.25, 0.7)
			os.position = d["open_sign"]
			os.rotation.y = float(d["out_yaw"]) + PI
			os.visible = false
			main.add_child(os)
			_open_signs[id] = os
		if not d.has("panel"):
			continue
		var pnl := StaticBody3D.new()
		pnl.name = "Door_" + id
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = d["panel"][1]
		cs.shape = bs
		pnl.add_child(cs)
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = d["panel"][1]
		mi.mesh = bm
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.85, 0.75, 0.5)
		mat.emission_enabled = true
		mat.emission = Color(1.0, 0.85, 0.5)
		mat.emission_energy_multiplier = 0.25
		mi.material_override = mat
		pnl.add_child(mi)
		if d.has("facade"):
			# a greybox shopfront around the door (visual only), shown with the door
			var fm := MeshInstance3D.new()
			var fb := BoxMesh.new()
			fb.size = d["facade"]
			fm.mesh = fb
			var fmat := StandardMaterial3D.new()
			fmat.albedo_color = Color(0.36, 0.38, 0.44)
			fm.material_override = fmat
			fm.position = Vector3(0, float(d["facade"].y) * 0.5 - float(d["panel"][0].y), -0.15)
			pnl.add_child(fm)
		if d.has("sign"):
			var lb := Label3D.new()
			lb.text = str(d["sign"])
			lb.font_size = 56
			lb.pixel_size = 0.006
			lb.modulate = Color(1.0, 0.8, 0.25)
			lb.outline_modulate = Color(0.1, 0.05, 0.2)
			lb.position = Vector3(0, float(d["panel"][1].y) * 0.5 + 0.45, 0.2)
			pnl.add_child(lb)
		pnl.position = d["panel"][0]
		pnl.visible = false
		pnl.collision_layer = 0
		main.add_child(pnl)
		_panels[id] = pnl
	return self

func gated(id: String) -> bool:
	if DOORS[id].get("always", false):
		return true
	return gate.is_valid() and bool(gate.call(id))

func door_open(id: String, minute: float) -> bool:
	var d: Dictionary = DOORS[id]
	return minute >= float(d["open"]) and minute < float(d["close"])

## Called every frame by main: street door panels follow the gate.
func tick(_delta: float) -> void:
	for id in _panels:
		var on: bool = gated(id) and current != id
		var pnl: StaticBody3D = _panels[id]
		if pnl.visible != on:
			pnl.visible = on
			pnl.collision_layer = 1 if on else 0
	for id in _open_signs:
		_open_signs[id].visible = gated(id) and door_open(id, main.clock.minute)

func inside() -> bool:
	return current != ""

## Is the machine in the street (needs.gd station) replaced by a room Jules can walk into?
func replaces_station(key: String) -> bool:
	for id in DOORS:
		if str(DOORS[id].get("station", "")) == key and gated(id):
			return true
	return false

func local(p: Vector3) -> Vector3:
	return p - BASE

## [key, hint] for the door Jules is at, or [].
func focus(p: Vector3) -> Array:
	if current != "":
		if node and local(p).distance_to(node.exit_door) < REACH:
			return ["interior:exit", str(DOORS[current].get("exit_hint", "[E] step back out onto Cafe Row"))]
		if node and node.has_method("focus"):      # the room's own things
			var rf: Array = node.focus(local(p))
			if not rf.is_empty():
				return ["interior:room:" + str(rf[0]), rf[1]]
		return []
	for id in DOORS:
		if not gated(id):
			continue
		var d: Dictionary = DOORS[id]
		if Vector2(p.x - d["door"].x, p.z - d["door"].z).length() < REACH and absf(p.y - d["door"].y) < 1.5:
			if not door_open(id, main.clock.minute):
				return ["interior:closed:" + id, "%s · closed (opens %02d:00)" % [d["title"], int(d["open"]) / 60]]
			return ["interior:enter:" + id, "[E] go into %s" % d["title"]]
	return []

func interact(key: String) -> void:
	if key == "interior:exit":
		exit_interior()
	elif key.begins_with("interior:enter:"):
		enter(key.substr(15))
	elif key.begins_with("interior:room:"):
		if node and node.has_method("interact"):
			node.interact(key.substr(14))
	elif key.begins_with("interior:closed:"):
		main.say("JULES", str(DOORS[key.substr(16)].get("closed_line", "(Locked. Chairs up on the tables.)")))

func enter(id: String) -> bool:
	if current != "" or not DOORS.has(id):
		return false
	var d: Dictionary = DOORS[id]
	var pl = main.player
	ret = {"pos": pl.global_position, "yaw": pl.yaw, "board": pl.board_state}
	if pl.board_state == "ride" and not d.get("keep_board", false):
		pl.board_action()                 # step off: you carry the board inside
	var ps: PackedScene = load(d["scene"])
	node = ps.instantiate()
	node.position = BASE
	main.add_child(node)
	node.setup(main)
	current = id
	main.state.flags["interior"] = {"id": id, "ret": [ret["pos"].x, ret["pos"].y, ret["pos"].z, ret["yaw"]]}
	pl.stand_up(BASE + node.spawn)
	pl.yaw = 0.0
	pl.model.rotation.y = PI
	if pl.board_state == "ride":
		pl.heading = PI                   # kept the board on (skatepark): ride in facing into the room
		pl.speed = 0.0
	_fade()
	log_events.append(["enter", id, snappedf(main.clock.minute, 0.1)])
	main.amb.play("res://audio/ui_blip.wav")
	entered.emit(id)
	return true

func exit_interior() -> bool:
	if current == "":
		return false
	var id := current
	var d: Dictionary = DOORS[id]
	var pl = main.player
	if pl.seated:
		pl.seated = false
	pl.stand_up(d["out"])
	pl.yaw = float(d["out_yaw"])
	pl.model.rotation.y = float(d["out_yaw"]) + PI
	if pl.board_state == "ride":
		pl.heading = wrapf(float(d["out_yaw"]) + PI, -PI, PI)
		pl.speed = 0.0
	if node:
		node.queue_free()
	node = null
	current = ""
	main.state.flags.erase("interior")
	_fade()
	log_events.append(["exit", id, snappedf(main.clock.minute, 0.1)])
	exited.emit(id)
	return true

## Loading a save made inside: the interior isn't rebuilt; Jules is put back on the street at its door.
func sync_after_load() -> void:
	if current != "":
		if node:
			node.queue_free()
		node = null
		current = ""
	var f = main.state.flags.get("interior", null)
	if typeof(f) == TYPE_DICTIONARY and DOORS.has(str(f.get("id", ""))):
		var d: Dictionary = DOORS[str(f["id"])]
		main.player.stand_up(d["out"])
		main.player.yaw = float(d["out_yaw"])
	main.state.flags.erase("interior")

func _fade() -> void:
	var fd: ColorRect = main.fade
	if fd == null:
		return
	fd.color.a = 1.0
	var tw := create_tween()
	tw.tween_interval(FADE_S * 0.5)
	tw.tween_property(fd, "color:a", 0.0, FADE_S)
