extends SceneTree
## TuningDB check (no bridge): with no data/tuning/dive_melee.json the values equal today's constants exactly;
## a pack in a temp folder overrides them; a broken file falls back to defaults. Prints TUNING_DB_CHECK PASS/FAIL.
##   godot --headless --path godot_slice --script res://tools/agent_client/tuning_db_check.gd

func _initialize() -> void:
	var fails: Array = []
	var chk := func(c: bool, what: String) -> void:
		print(("  ok   " if c else "  FAIL ") + what)
		if not c:
			fails.append(what)
	chk.call(not TuningDB.has_file("dive_melee"), "no data/tuning/dive_melee.json in the project (defaults in force)")
	chk.call(TuningDB.overrides("dive_melee").is_empty(), "no overrides")
	chk.call(Needs.dive_timings(30.0) == [0.18, 0.10], "Focus < 40: parry 0.18, dodge +0.10")
	chk.call(Needs.dive_timings(60.0) == [0.22, 0.0], "Focus 40-79: parry 0.22")
	chk.call(Needs.dive_timings(85.0) == [0.25, 0.0], "Focus >= 80: parry 0.25")
	chk.call(TuningDB.get_val("dive_melee.parry_window_mid", DiveMelee.PARRY_WIN) == DiveMelee.PARRY_WIN, "parry_window_mid == DiveMelee.PARRY_WIN (0.22)")
	chk.call(TuningDB.get_val("dive_melee.input_buffer", DiveMelee.BUFFER_S) == DiveMelee.BUFFER_S, "input_buffer == BUFFER_S (0.15)")
	chk.call(TuningDB.get_val("dive_melee.heavy_hold", DiveMelee.HEAVY_HOLD_S) == DiveMelee.HEAVY_HOLD_S, "heavy_hold == HEAVY_HOLD_S (0.40)")
	var dm := DiveMelee.new()
	chk.call(dm.parry_win == 0.22 and dm.buffer_s == 0.15 and dm.heavy_hold_s == 0.40, "DiveMelee live values default to 0.22 / 0.15 / 0.40")
	dm.free()
	# an override pack (the arcade_lab export format) in a temp folder
	var tmp := ProjectSettings.globalize_path("user://tuning_db_check")
	DirAccess.make_dir_recursive_absolute(tmp)
	var f := FileAccess.open(tmp + "/dive_melee.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"format": "tuning-pack/1", "mechanic": "dive_melee", "values": {"parry_window_mid": {"value": 0.2, "default": 0.22}, "heavy_hold": {"value": 0.35, "default": 0.4}, "input_buffer": 0.12}}))
	f.close()
	var f2 := FileAccess.open(tmp + "/broken.json", FileAccess.WRITE)
	f2.store_string("{not json")
	f2.close()
	TuningDB.use_dir(tmp)
	chk.call(is_equal_approx(Needs.dive_timings(60.0)[0], 0.2) and Needs.dive_timings(30.0) == [0.18, 0.10], "pack overrides parry_window_mid only (low tier untouched)")
	chk.call(is_equal_approx(TuningDB.get_val("dive_melee.heavy_hold", 0.4), 0.35) and is_equal_approx(TuningDB.get_val("dive_melee.input_buffer", 0.15), 0.12), "pack values {value} and bare numbers both read")
	chk.call(TuningDB.get_val("dive_melee.missing_key", 1.5) == 1.5 and TuningDB.get_val("broken.x", 2.0) == 2.0, "missing key / broken file -> default")
	TuningDB.use_dir(TuningDB.DIR)
	chk.call(Needs.dive_timings(60.0) == [0.22, 0.0], "back to defaults after reload")
	print("TUNING_DB_CHECK " + ("PASS" if fails.is_empty() else "FAIL %s" % [fails]))
	quit(0 if fails.is_empty() else 1)
