extends SceneTree
## Dec 21 charm pass check: critters placed and visible near Jules, speech bubbles, bells/chimes on the clock,
## bus-stop boards, and the protected day_one hint line.
## Run: godot --headless --fixed-fps 60 --path . -s res://tools/charm_check.gd -- --loop
const MAIN_SCENE := "res://scenes/main.tscn"
var m: Node
var passes := 0
var fails: Array = []
func _initialize() -> void:
	_run.call_deferred()
func ok(c: bool, label: String) -> void:
	if c:
		passes += 1
		print("  ok   ", label)
	else:
		fails.append(label)
		print("  FAIL ", label)
func _frames(n: int) -> void:
	for i in n:
		await process_frame
func _run() -> void:
	GameState.pending = {}
	change_scene_to_file(MAIN_SCENE)
	for i in 6000:
		await process_frame
		var cs := current_scene
		if cs and cs.scene_file_path == MAIN_SCENE and cs.get("player") != null and cs.get("gulls") != null:
			m = cs
			break
	if m == null:
		print("CHARM_CHECK FAIL no main")
		quit(1)
		return
	await _frames(120)
	var cr = m.critters
	var kinds := {}
	for c in cr.critters:
		kinds[c["kind"]] = int(kinds.get(c["kind"], 0)) + 1
	ok(int(kinds.get("seal", 0)) == 1, "one pier seal placed")
	ok(int(kinds.get("crow", 0)) >= 4, "rooftop crows placed (%d)" % int(kinds.get("crow", 0)))
	ok(int(kinds.get("flamingo", 0)) == 1, "lawn flamingo placed")
	# crows: dark material (vertex colours, not a debug override) and standing on the visible roof, not buried
	var space: PhysicsDirectSpaceState3D = m.get_viewport().world_3d.direct_space_state
	for c in cr.critters:
		var n: MeshInstance3D = c["node"]
		if c["kind"] != "crow":
			continue
		var mat_ok: bool = n.material_override == ArtKit.vc_mat()
		ok(mat_ok, "crow uses the dark vertex-colour material at %s" % n.position)
		# the eave: a ray just outside should hit ground, a ray just inside the deck
		var p := n.global_position
		var deck_hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 30, 0), p + Vector3(0, -10, 0)))
		var deck_y: float = float(deck_hit["position"].y) if not deck_hit.is_empty() else -99.0
		print("  crow ", p, " deck_below=", deck_y, " scale=", n.scale.x)
	# speech: put Jules near each kind and wait for a bubble
	for kind in ["seal", "crow", "flamingo"]:
		var target: Dictionary = {}
		for c in cr.critters:
			if c["kind"] == kind:
				target = c
				break
		var hp: Vector3 = target["home"]
		var stand := hp + Vector3(0, 0, 5.0)
		if kind == "crow":
			stand = Vector3(hp.x + (-5.0 if hp.x < -150.0 else 5.0), 0, hp.z)
		stand.y = TownData.ground_y(stand.x, stand.z) + 0.1
		m.player.global_position = stand
		target["cool"] = 0.0
		var said := false
		for i in 240:
			await process_frame
			if float(target["say_t"]) > 0.0 and (target["label"] as Label3D).visible:
				said = true
				break
		var home_now: Vector3 = (target["node"] as Node3D).global_position
		ok(said, "%s says a line when Jules is near: '%s'" % [kind, (target["label"] as Label3D).text.replace("\n", " / ")])
		ok((target["node"] as Node3D).is_visible_in_tree(), "%s visible near Jules" % kind)
		ok(Vector2(home_now.x - hp.x, home_now.z - hp.z).length() < 1.2, "%s stays at its spot (never follows)" % kind)
	# bells on the clock: step the clock one minute at a time through a day
	var tb = m.town_bells
	ok(tb.campus_bell.stream != null and tb.campus_hour.stream != null and tb.tide_bell.stream != null, "bell/chime sounds loaded")
	var pa_ok := true
	for k in tb.pa:
		if (tb.pa[k]["player"] as AudioStreamPlayer3D).stream == null:
			pa_ok = false
	ok(pa_ok and tb.pa.size() == 3, "bus stop PA dings loaded at %d stops" % tb.pa.size())
	tb.rung.clear()
	m.clock.minute = 6.0 * 60.0 + 30.0
	tb.last_minute = m.clock.minute
	await _frames(2)
	var t := 6.0 * 60.0 + 30.0
	while t < 23.0 * 60.0:
		t += 1.0
		m.clock.minute = t
		await _frames(2)
		if int(t) % 60 == 0 or int(t) in [510, 560]:
			print("  STEP t=", t, " clock=", m.clock.minute, " last=", tb.last_minute, " paused=", paused, " rung=", tb.rung.size())
	var counts := {}
	for e in tb.rung:
		var tag: String = e[0]
		if not counts.has(tag):
			counts[tag] = []
		var mm: int = e[1]
		counts[tag].append("%02d:%02d" % [mm / 60, mm % 60])
	print("  RUNGraw ", tb.rung)
	for tag in counts:
		print("  RUNG ", tag, " ", counts[tag])
	var edges := {}
	for c in Academy.CLASSES:
		edges["%02d:%02d" % [int(c["start"]) / 60, int(c["start"]) % 60]] = true
		edges["%02d:%02d" % [int(c["end"]) / 60, int(c["end"]) % 60]] = true
	var cb: Array = counts.get("campus_bell", [])
	var cb_ok := cb.size() > 0
	for s in cb:
		if not edges.has(s):
			cb_ok = false
	ok(cb_ok, "campus class bell rings at class start/end times (%d rings)" % cb.size())
	var ch: Array = counts.get("campus_hour", [])
	var ch_ok := ch.size() == 13
	for s in ch:
		if not str(s).ends_with(":00"):
			ch_ok = false
	ok(ch_ok, "campus hour chime rings on each hour 08:00-20:00 (%d)" % ch.size())
	var tbm: Array = counts.get("tide_bell", [])
	var tb_ok := tbm.size() == 16
	for s in tbm:
		if not str(s).ends_with(":00"):
			tb_ok = false
	ok(tb_ok, "Tide Clock bell rings on each hour 07:00-22:00 (%d)" % tbm.size())
	var pa_n := 0
	for tag in counts:
		if str(tag).begins_with("pa_"):
			pa_n += counts[tag].size()
	ok(pa_n > 0, "bus stop PA ding before arrivals (%d)" % pa_n)
	for k in tb.pa:
		var txt: String = (tb.pa[k]["label"] as Label3D).text
		print("  BOARD ", k, ": ", txt.replace("\n", " / "))
		ok(txt.begins_with("NEXT BUS") or txt.begins_with("NO MORE") or txt.begins_with("BUS ARRIVING"), "bus board at %s shows the next bus" % k)
	var f := FileAccess.open("res://scripts/day_one.gd", FileAccess.READ)
	var lines := f.get_as_text().split("\n")
	ok(lines[16].contains("[M] town map · [Q] skateboard · [T] skip an hour"), "protected day_one hint line unchanged")
	print("CHARM_CHECK %s %d/%d" % ["PASS" if fails.is_empty() else "FAIL", passes, passes + fails.size()])
	quit(0 if fails.is_empty() else 1)
