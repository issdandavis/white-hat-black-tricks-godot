extends SceneTree
## Headless parity check: replay demo_day_timeline_seed7.json through the adapter
## and compare every reaction with the Python reference.
##   godot --headless --path <project> --script res://skatepark_npcs/replay_timeline.gd

func _init() -> void:
	var base := "res://skatepark_npcs/"
	var tl = JSON.parse_string(FileAccess.get_file_as_string(base + "demo_day_timeline_seed7.json"))
	var d := SkateparkNpcDirector.new()
	if not d.setup(int(tl["seed"]), str(tl["start_phase"]), base + "skatepark_roster_and_reactions.json"):
		print("SETUP FAILED: ", d.last_error)
		quit(1)
		return
	var checked := 0
	var mismatches := 0
	for rec in tl["timeline"]:
		if rec["kind"] == "session_start":
			continue
		var got: Dictionary
		if rec["kind"] == "time_of_day":
			got = d.set_time_of_day(str(rec["phase"]), float(rec["t"]))
		else:
			got = d.handle_event(rec["event"])
		var exp_r: Array = rec["reactions"]
		var got_r: Array = got.get("reactions", [])
		if exp_r.size() != got_r.size():
			mismatches += 1
			print("count mismatch at t=", rec["t"], " expected ", exp_r.size(), " got ", got_r.size())
		for i in range(mini(exp_r.size(), got_r.size())):
			for k in ["npc_id", "target_zone", "facing_target", "reaction_type", "bark_text", "animation_clip_id", "emotion_tag", "audio_cue"]:
				checked += 1
				if str(exp_r[i][k]) != str(got_r[i][k]):
					mismatches += 1
					print("mismatch t=", rec["t"], " i=", i, " key=", k, " expected=", exp_r[i][k], " got=", got_r[i][k])
			for k in ["intensity", "duration_s"]:
				checked += 1
				if absf(float(exp_r[i][k]) - float(got_r[i][k])) > 0.0011:
					mismatches += 1
					print("mismatch t=", rec["t"], " i=", i, " key=", k, " expected=", exp_r[i][k], " got=", got_r[i][k])
	print("REPLAY checked=", checked, " mismatches=", mismatches)
	quit(0 if mismatches == 0 else 1)
