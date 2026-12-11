class_name SkateClipPlayer
extends RefCounted
## Dec 9 skate hooks (ARCADE_AI_AND_SKATE_PIPELINE_DEC9 §4.6, Option 1 "AnimationPlayer only, baked composites").
## Loads `skate_clips.json` + baked `Animation` resources (made offline by the clip builder from skate-suite
## telemetry) into the hero's own AnimationPlayer, under the library "skate", and plays them on request.
##
## Contract
##   setup(ap, hero, manifest_path = MANIFEST) -> int   clips loaded (0 = fallback: procedural skate_pose only)
##   play_trick(name, params = {}) -> bool             false when no valid clip of that name (caller keeps its pose)
##   tick(delta) -> bool                               advances the clip; true while a clip owns the pose
##   is_playing() / current() / stop() / names() / has_trick(name)
## HeroModel.skate_pose(delta, crouch, lean, push) stays the outer call (Graphy 2's rule): it ticks this player
## first and puts the crouch / lean / arm overlays on top of whichever pose won (baked clip or the push-coast frame).
##
## Manifest (res://assets/characters/skate/skate_clips.json; see skate_clips.example.json + README.md there):
##   {"version": 1, "clips": {"ollie": {"res": "res://.../jules_ollie.res", "heroes": ["jules"], "loop": false,
##     "blend": 0.08, "speed": 1.0, "scale_by": {"param": "vy", "ref": 3.5, "mode": "inverse", "min": 0.7, "max": 1.4}}}}
## A clip is rejected (and listed in `errors`) when its file is missing, is not an Animation, has no tracks, or none
## of its track paths resolve on this rig. The manifest being absent is the normal state today (no clips baked yet).

const MANIFEST := "res://assets/characters/skate/skate_clips.json"
const LIB := "skate"

var ap: AnimationPlayer
var hero := "jules"
var manifest_path := ""
var clips := {}               # name -> {anim, length, loop, blend, speed, scale_by}
var errors: Array = []        # human-readable reasons clips were skipped
var log_plays: Array = []     # tests: [name, speed_scale]
var _cur := ""
var _t := 0.0
var _scale := 1.0

func setup(player: AnimationPlayer, who: String, path := MANIFEST) -> int:
	ap = player
	hero = who
	manifest_path = path
	clips.clear()
	errors.clear()
	if ap == null:
		errors.append("no AnimationPlayer")
		return 0
	if not FileAccess.file_exists(path):
		return 0      # normal today: no baked clips -> HeroModel keeps the procedural skate pose
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (d is Dictionary) or not (d.get("clips") is Dictionary):
		errors.append("%s: not a {version, clips:{}} manifest" % path)
		return 0
	var lib: AnimationLibrary
	if ap.has_animation_library(LIB):
		lib = ap.get_animation_library(LIB)
	else:
		lib = AnimationLibrary.new()
		ap.add_animation_library(LIB, lib)
	var root_node: Node = ap.get_node_or_null(ap.root_node)
	for name in d["clips"]:
		var c: Dictionary = d["clips"][name] if d["clips"][name] is Dictionary else {}
		var heroes: Array = c.get("heroes", [hero])
		if not hero in heroes:
			continue
		var res_path := str(c.get("res", ""))
		if res_path == "" or not ResourceLoader.exists(res_path):
			errors.append("%s: missing %s" % [name, res_path])
			continue
		var an := load(res_path) as Animation
		if an == null or an.get_track_count() == 0:
			errors.append("%s: not an Animation with tracks" % name)
			continue
		if root_node and not _tracks_resolve(an, root_node):
			errors.append("%s: no track path resolves on the %s rig" % [name, hero])
			continue
		var loop := bool(c.get("loop", false))
		an.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
		if lib.has_animation(name):
			lib.remove_animation(name)
		lib.add_animation(name, an)
		clips[name] = {"anim": "%s/%s" % [LIB, name], "length": an.length, "loop": loop,
			"blend": float(c.get("blend", 0.08)), "speed": float(c.get("speed", 1.0)), "scale_by": c.get("scale_by", {})}
	return clips.size()

func _tracks_resolve(an: Animation, root_node: Node) -> bool:
	for i in an.get_track_count():
		var p := String(an.track_get_path(i))
		var node_part := p.get_slice(":", 0)
		var n := root_node.get_node_or_null(NodePath(node_part))
		if n == null:
			continue
		if n is Skeleton3D and p.contains(":"):
			if (n as Skeleton3D).find_bone(p.get_slice(":", 1)) >= 0:
				return true
		else:
			return true
	return false

func names() -> Array:
	return clips.keys()

func has_trick(name: String) -> bool:
	return clips.has(name)

func play_trick(name: String, params := {}) -> bool:
	if ap == null or not clips.has(name):
		return false
	var c: Dictionary = clips[name]
	_scale = float(params.get("speed_scale", c["speed"]))
	var sb: Dictionary = c["scale_by"]
	if not sb.is_empty() and params.has(sb.get("param", "")):
		var v := float(params[sb["param"]])
		var ref := float(sb.get("ref", 1.0))
		if v > 0.0001 and ref > 0.0001:
			var s := (v / ref) if str(sb.get("mode", "inverse")) == "direct" else (ref / v)
			_scale *= clampf(s, float(sb.get("min", 0.5)), float(sb.get("max", 2.0)))
	_cur = name
	_t = 0.0
	ap.play(c["anim"], c["blend"])
	ap.seek(0.0, true)
	log_plays.append([name, snappedf(_scale, 0.001)])
	return true

func is_playing() -> bool:
	return _cur != ""

func current() -> String:
	return _cur

func anim_name() -> String:
	return clips[_cur]["anim"] if _cur != "" else ""

## Advance the active clip (the hero's AnimationPlayer runs in manual process mode). Non-looping clips end
## on their last frame and hand the pose back to the caller.
func tick(delta: float) -> bool:
	if _cur == "":
		return false
	var c: Dictionary = clips[_cur]
	ap.speed_scale = _scale
	ap.advance(delta)
	_t += delta * _scale
	if not c["loop"] and _t >= float(c["length"]) - 0.0001:
		_cur = ""
		ap.speed_scale = 1.0
		return false
	return true

func stop() -> void:
	_cur = ""
	if ap:
		ap.speed_scale = 1.0
