class_name CostumeEvents
extends Node
## v9: Graphy 2's event outfits for Jules (assets/characters/jules/costumes, JulesCostume) only on
## special occasions. Jules's everyday look stays the grounded hoodie, jeans and cap.
##   Dive Lab: the sci-fi rig suit while he's in the lab (visor flipped up), off when he leaves.
##   Toga Day (every 7th day from day 5, 07:00-19:00): Zeus on a budget, bedsheet and cardboard bolt.
##   Foam Joust Fair (every 7th day from day 6, 10:00-20:00): foam knight; visor down while he walks,
##   up whenever someone's talking to him (so you can see his face).
## Needs the detailed 3D Jules (HeroModel); the low-poly/web Jules simply skips costumes.

const DIR := "res://assets/characters/jules/costumes/"
var main: Node
var current := ""
var _t := 0.0
var _visor_up := true
var log_events: Array = []
var pinned := false      # demos/tests: hold whatever costume was set by hand

func setup(m: Node) -> CostumeEvents:
	main = m
	return self

static func event_today(day: int, minute: float) -> String:
	if day % 7 == 5 and minute >= 7 * 60 and minute < 19 * 60:
		return "zeus"
	if day % 7 == 6 and minute >= 10 * 60 and minute < 20 * 60:
		return "knight"
	return ""

func wanted() -> String:
	if main.academy and main.academy.current == "dive":
		return "scifi"
	return event_today(main.clock.day, main.clock.minute)

func _jules_root() -> Node3D:
	var hm := main.player.model as HeroModel
	if hm == null or hm._glb == null:
		return null
	return hm._glb

func set_costume(k: String) -> void:
	var root := _jules_root()
	if root == null or k == current:
		return
	if k == "":
		JulesCostume.clear(root)
	else:
		var f := DIR + "jules_%s.glb" % k
		if not ResourceLoader.exists(f):
			return
		JulesCostume.apply(root, f)
		_visor_up = true
		if k == "knight":
			JulesCostume.set_visor_up(root, false)
			_visor_up = false
		if main.automation == "" and current == "" and k != "scifi":
			main.toast({"zeus": "TOGA DAY! Campus is a bedsheet sale. Jules came as Zeus (on a budget).",
				"knight": "FOAM JOUST FAIR! Jules is a knight today. The helmet is a bucket. It's a good bucket."}[k])
	log_events.append(["costume", k, main.clock.minute])
	current = k
	if main.player and main.player.model:
		main.player.model.set_costume_grips(k)   # v10: grip_r for the bolt / sword, grip_l for the shield

func _process(delta: float) -> void:
	_t -= delta
	if _t > 0.0:
		return
	_t = 0.5
	if not pinned:
		set_costume(wanted())
	if current == "knight":
		var up: bool = main.beats.busy()
		if up != _visor_up:
			var root := _jules_root()
			if root:
				JulesCostume.set_visor_up(root, up)
			_visor_up = up
