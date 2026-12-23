class_name DiveEnemy
extends Node3D
## v11 Step E: one Lampwell enemy (Graphy 2's glbs in assets/dive/enemies/). One shared telegraph
## state machine for every kind, so timing is data (data/dive_enemies.json):
##   spawn -> chase -> tell (the tell clip plays THROUGH: its markers start at 1/100 scale)
##   -> strike (the hit lands on the first strike frame; a parry opened in the last 0.22 s of the
##   tell catches it) -> recover -> chase ... ; hit / stagger interrupt; defeat -> de-res sparks.
## Enemies never leave the Dive and nothing here touches town NPCs.

const DATA := "res://data/dive_enemies.json"
static var _data := {}

var kind := ""
var uid := ""
var d := {}
var hp := 1
var hp_max := 1
var state := "spawn"
var t := 0.0              # time in the current state
var cool := 0.0
var tell_id := ""
var tell_len := 0.0
var strike_len := 0.0
var attacks := 0
var calls := 0
var stun := 0.0
var vel := Vector3.ZERO
var yaw := 0.0
var model: Node3D
var ap: AnimationPlayer
var clip := ""
var melee: Node           # DiveMelee
var dash_dir := Vector3.ZERO
var hover := 0.0
var log_hits := 0

static func data() -> Dictionary:
	if _data.is_empty():
		var j = JSON.parse_string(FileAccess.get_file_as_string(DATA))
		_data = j if typeof(j) == TYPE_DICTIONARY else {}
	return _data

static func spec(k: String) -> Dictionary:
	return data().get("enemies", {}).get(k, {})

func setup(m: Node, k: String, id: String, p: Vector3) -> DiveEnemy:
	melee = m
	kind = k
	uid = id
	d = spec(k)
	hp = int(d.get("hp", 1))
	hp_max = hp
	name = id
	position = p
	hover = float(d.get("hover_m", 0.0))
	model = (load("res://assets/dive/enemies/%s.glb" % d["glb"]) as PackedScene).instantiate()
	add_child(model)
	DiveEnvLampwell.share_materials(model)
	var aps := model.find_children("*", "AnimationPlayer", true, false)
	if not aps.is_empty():
		ap = aps[0]
		for a in ap.get_animation_list():
			var an := ap.get_animation(a)
			# loop on for every *_idle and *_move clip; everything else plays once
			an.loop_mode = Animation.LOOP_LINEAR if (String(a).ends_with("_idle") or String(a).ends_with("_move")) else Animation.LOOP_NONE
	model.position.y = hover
	_play(kind + "_idle", 0.0)
	cool = 0.6 + float(hash(id) % 100) / 100.0
	return self

func _play(c: String, blend := 0.15) -> void:
	if ap == null or not ap.has_animation(c):
		return
	if c == clip and ap.is_playing() and ap.get_animation(c).loop_mode != Animation.LOOP_NONE:
		return
	clip = c
	ap.play(c, blend)

func _restart(c: String) -> void:
	if ap == null or not ap.has_animation(c):
		return
	clip = c
	ap.play(c, 0.0)          # tells and strikes: from frame 0, no blend, so the markers grow from 1/100
	ap.seek(0.0, true)

func alive() -> bool:
	return state != "defeat" and state != "gone"

func tell_left() -> float:
	return maxf(0.0, tell_len - t) if state == "tell" else -1.0

func obs(from: Vector3) -> Dictionary:
	return {"id": uid, "kind": kind, "hp": hp, "hp_max": hp_max, "state": state, "tell": tell_id if state == "tell" else "",
		"tell_left": snappedf(tell_left(), 0.001), "pos": [snappedf(position.x, 0.01), snappedf(position.y, 0.01), snappedf(position.z, 0.01)],
		"dist": snappedf(Vector2(position.x - from.x, position.z - from.z).length(), 0.01), "parryable": state == "tell"}

func _face(to: Vector3, delta: float, rate := 8.0) -> void:
	var dv := Vector2(to.x - position.x, to.z - position.z)
	if dv.length() < 0.01:
		return
	var want := atan2(dv.x, dv.y)
	yaw = lerp_angle(yaw, want, clampf(rate * delta, 0.0, 1.0))
	rotation.y = yaw

func _pick_tell() -> String:
	var tells: Dictionary = d["tells"]
	if tells.has("call") and hp <= int(hp_max * 2 / 3) and calls < 2 and attacks % 3 == 2:
		return "call"
	return tells.keys()[0] if not tells.has("sweep") else "sweep"

func tick(delta: float, target: Vector3, target_ok: bool) -> void:
	t += delta
	var dist := Vector2(target.x - position.x, target.z - position.z).length()
	match state:
		"spawn":
			model.scale = Vector3.ONE * clampf(t / 0.4, 0.05, 1.0)
			if t >= 0.4:
				model.scale = Vector3.ONE
				_go("chase")
		"chase":
			cool -= delta
			_face(target, delta)
			var reach := float(d["reach"])
			if dist > reach * 0.85 and target_ok:
				var dir := Vector3(target.x - position.x, 0, target.z - position.z).normalized()
				vel = dir * float(d["speed"])
				_play(kind + "_move")
			else:
				vel = Vector3.ZERO
				_play(kind + "_idle")
			if d.get("flies", false):
				# kites circle a little while they wait
				vel += Vector3(-sin(yaw), 0, cos(yaw)).rotated(Vector3.UP, PI * 0.5) * 0.8
			position += vel * delta
			if cool <= 0.0 and dist <= reach and target_ok:
				tell_id = _pick_tell()
				var tl: Dictionary = d["tells"][tell_id]
				tell_len = float(tl["tell_s"])
				strike_len = float(tl["strike_s"])
				_restart(str(tl["clip"]))
				_go("tell")
		"tell":
			_face(target, delta, 3.0)
			if t >= tell_len:
				var tl: Dictionary = d["tells"][tell_id]
				dash_dir = Vector3(sin(yaw), 0, cos(yaw))
				_restart(str(tl["strike"]))
				_go("strike")
				attacks += 1
				melee.on_strike(self, tell_id)     # the hit (or the parry) is decided on this frame
		"strike":
			var tl: Dictionary = d["tells"][tell_id]
			var dash := float(tl.get("dash_m", 0.0))
			if dash > 0.0 and t < strike_len * 0.5:
				position += dash_dir * (dash / (strike_len * 0.5)) * delta
			if d.get("flies", false):
				model.position.y = lerpf(hover, 0.9, sin(clampf(t / strike_len, 0.0, 1.0) * PI))
			if t >= strike_len:
				model.position.y = hover
				_go("recover")
		"recover":
			_play(kind + "_idle")
			if t >= float(d["recover_s"]):
				cool = float(d["cooldown_s"])
				_go("chase")
		"hit":
			if t >= 0.3:
				_go("chase")
		"stagger":
			if t >= stun:
				cool = 0.4
				_go("chase")
		"defeat":
			if t >= _defeat_len():
				melee.deres(self)
				_go("gone")
				visible = false

func _defeat_len() -> float:
	if ap and ap.has_animation(str(d["defeat"])):
		return ap.get_animation(str(d["defeat"])).length
	return 1.0

func _go(s: String) -> void:
	state = s
	t = 0.0

## Jules's sword. Returns "hit" | "blocked" | "defeated" | "".
func take_hit(dmg: int, from: Vector3) -> String:
	if not alive() or state == "spawn":
		return ""
	if d.get("shield", false) and state != "stagger":
		var fwd := Vector2(sin(yaw), cos(yaw))
		var to := Vector2(from.x - position.x, from.z - position.z).normalized()
		if fwd.dot(to) > 0.2:
			return "blocked"     # Plinth Guards take hits on the shield until a parry staggers them
	hp -= dmg
	log_hits += 1
	if hp <= 0:
		hp = 0
		_restart(str(d["defeat"]))
		model.position.y = 0.0 if d.get("flies", false) else model.position.y
		_go("defeat")
		return "defeated"
	if not d.get("poise", false) or state == "stagger":
		if state != "stagger":
			_restart(str(d["hit"]))
			_go("hit")
	return "hit"

func parried(perfect: bool) -> void:
	var dd := data()
	stun = float(d.get("stagger_s", dd.get("perfect_stun_s", 0.8))) if perfect else float(dd.get("parry_stun_s", 0.45))
	if tell_id == "sweep" and not perfect:
		stun = float(dd.get("parry_stun_s", 0.45))
	_restart(str(d["stagger"]))
	model.position.y = hover
	_go("stagger")
