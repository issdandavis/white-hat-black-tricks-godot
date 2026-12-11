## PROPOSAL ONLY (art lane, Dec 5 2026). Not wired into godot_slice; Gamer Grok owns the engine code.
## Speed-matched clip picker for HeroModel.animate(): picks the loop for the body's ground speed and sets
## speed_scale = speed / clip_speed[char][clip], so the planted foot stays planted (tested headless in
## /workspace/jules-godot-check/loco_test.gd: median planted-foot slide <= 0.05 m/s in every band, vs 0.27 m/s for
## Jules / 0.56 m/s for Mara on today's walk at 2.4 m/s).
## Clip speeds come from clip_speeds.json (measured per character; Mara's clips are ~13% slower because she is shorter).
class_name LocoPick
extends RefCounted

## The loop whose own speed is closest (in ratio) to the body speed wins, so speed_scale stays near 1 and the planted
## foot moves at exactly the body speed (no sliding). Band edges therefore sit at the geometric mean of neighbouring
## clip speeds, per character (Jules: walk|brisk 1.12, brisk|jog 2.22, jog|sprint 3.71 m/s).
const LOOPS := ["walk", "walk_brisk", "jog", "sprint"]
const IDLE_BELOW := 0.15
const HYST := 0.08          # ratio hysteresis (8 %) so the clip doesn't flicker at a band edge

var speeds := {}      # clip -> m/s for this character
var current := "idle_relaxed"

func _init(char_name: String, json_path := "res://art/characters/clip_speeds.json") -> void:
	var d = JSON.parse_string(FileAccess.get_file_as_string(json_path))
	for clip in d[char_name]["loops"]:
		speeds[clip] = float(d[char_name]["loops"][clip]["speed_mps"])

## returns [clip_name_without_prefix, speed_scale]
func pick(speed: float) -> Array:
	if speed < IDLE_BELOW:
		current = "idle_relaxed"; return [current, 1.0]
	var best := ""; var best_err := 1e9
	for c in LOOPS:
		var err := absf(log(speed / float(speeds[c])))
		if c == current: err -= HYST
		if err < best_err: best_err = err; best = c
	current = best
	return [current, speed / float(speeds[current])]
