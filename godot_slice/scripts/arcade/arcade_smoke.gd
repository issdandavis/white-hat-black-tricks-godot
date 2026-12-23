class_name ArcadeSmoke
extends RefCounted
## Arcade checks inside main --smoke: the human modal at the Cafe Row machine. Opens Parry Pulse from the approved
## folder, lets it run on physics ticks, leaves with Esc (ui_cancel), and checks the player is frozen / unfrozen and
## flags.arcade counts the play. Restores flags.arcade and frees the host afterwards.

static func run(main: Node, e: Array[String]) -> void:
	var chk := func(ok: bool, what: String) -> void:
		if not ok:
			e.append("arcade: " + what)
	var snap = (main.state.flags.get("arcade", {}) as Dictionary).duplicate(true)
	var froze0: bool = main.player.frozen
	var h: ArcadeHost = main.arcade()
	chk.call(h.session.ids() == ["parry_pulse", "fry_guard"], "approved ids %s" % [h.session.ids()])
	chk.call(h.open_modal("parry_pulse", 5), "open_modal")
	chk.call(h.is_open and main.player.frozen and h.view != null and h.vp.render_target_update_mode == SubViewport.UPDATE_ALWAYS and h.vp.size == Vector2i(480, 270), "modal open, player frozen, view attached, viewport 480x270 (%s)" % [h.vp.size])
	for i in 30:
		await main.get_tree().physics_frame
	chk.call(h.session.sim.tick >= 25 and h.session.active, "cabinet ticks on physics frames (%d)" % h.session.sim.tick)
	var plays0 := int(ArcadeHost.save_block(main.state)["plays"])
	Input.action_press("ui_cancel")
	await main.get_tree().physics_frame
	await main.get_tree().physics_frame
	Input.action_release("ui_cancel")
	await main.get_tree().physics_frame
	chk.call(not h.is_open and main.player.frozen == false, "Esc leaves the cabinet and unfreezes Jules")
	chk.call(int(ArcadeHost.save_block(main.state)["plays"]) == plays0 + 1 and ArcadeHost.save_block(main.state)["hi"].has("parry_pulse"), "flags.arcade counted the play %s" % [ArcadeHost.save_block(main.state)])
	main.state.flags["arcade"] = snap
	main.player.frozen = froze0
	h.queue_free()
	main.arcade_host = null
	print("ARCADE_SMOKE ", "OK" if e.filter(func(x): return str(x).begins_with("arcade")).is_empty() else "FAIL")
