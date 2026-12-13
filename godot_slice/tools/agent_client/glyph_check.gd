extends SceneTree
## Dec 9 ui_controls check: every action resolves to a Graphy 2 glyph on keyboard/mouse and (where it has a pad binding)
## on a gamepad in both styles; the prompt pill follows device switches and falls back to text for an unknown key.
## Run: godot --headless --path godot_slice -s res://tools/agent_client/glyph_check.gd
func _init() -> void:
	load("res://scripts/main.gd").setup_input()
	var bad := 0
	var n_kbm := 0
	var n_pad := 0
	var no_kbm := []
	var no_pad := []
	for a in InputConfig.DEFAULTS:
		if GlyphDB.for_action(a, "kbm") != null: n_kbm += 1
		else: no_kbm.append(a)
		var has_pad := false
		for spec in InputConfig.bindings(a):
			if spec.has("pad") or spec.has("axis"): has_pad = true
		if has_pad:
			for st in ["xbox", "ps"]:
				GlyphDB.pad_style = st
				if GlyphDB.for_action(a, "pad") == null:
					bad += 1; print("MISSING_PAD ", a, " ", st)
			n_pad += 1
		else:
			no_pad.append(a)
	GlyphDB.pad_style = "auto"
	# every file named in the tables exists
	for tbl in [GlyphDB.XBOX, GlyphDB.PS, GlyphDB.MOUSE]:
		for k in tbl:
			if GlyphDB.texture(tbl[k]) == null: bad += 1; print("MISSING_FILE ", tbl[k])
	for ic in PromptPill.ICON.values():
		if GlyphDB.texture(ic) == null: bad += 1; print("MISSING_ICON ", ic)
	print("GLYPH kbm ", n_kbm, "/", InputConfig.DEFAULTS.size(), " pad actions ", n_pad, " no_kbm_glyph=", no_kbm, " no_pad_binding=", no_pad)
	for a in no_kbm: bad += 1
	# spot checks: names
	var want := {"interact": ["kbd_e", "xbox_x"], "dive_attack": ["kbd_f", "xbox_x"], "dive_parry": ["kbd_c", "xbox_lb"],
		"pause_game": ["kbd_esc", "xbox_menu"], "run": ["kbd_shift", "xbox_rb"], "jump": ["kbd_space", "xbox_a"], "move_forward": ["kbd_w", "pad_ls_move"]}
	for a in want:
		var g1 := GlyphDB.name_for_action(a, "kbm"); var g2 := GlyphDB.name_for_action(a, "pad")
		if g1 != want[a][0] or g2 != want[a][1]: bad += 1; print("WRONG ", a, " ", g1, " ", g2, " want ", want[a])
	GlyphDB.pad_style = "ps"
	if GlyphDB.name_for_action("interact", "pad") != "ps_square" or GlyphDB.name_for_action("jump", "pad") != "ps_cross": bad += 1; print("WRONG ps style")
	GlyphDB.pad_style = "auto"
	# text fallback: a binding with no glyph name returns null, the label stays
	if GlyphDB.for_label("NOPE", "kbm") != null or GlyphDB.for_label("NOPE", "pad") != null: bad += 1; print("FALLBACK broken")
	# pill: keyboard -> pad -> keyboard on the same hint text, unknown key falls back (returns false)
	var pill := PromptPill.new()
	root.add_child(pill)
	var ok := pill.update("[E] talk to Mara", "kbm", 0.016)
	if not ok or pill.shown_glyph != "kbd_e" or pill.kind != "talk" or not pill.visible: bad += 1; print("PILL kbm ", ok, pill.shown_glyph, pill.kind)
	ok = pill.update(InputConfig.prompt("[E] talk to Mara") if false else "[X] talk to Mara", "pad", 0.016)
	if not ok or pill.shown_glyph != "xbox_x": bad += 1; print("PILL pad ", ok, pill.shown_glyph)
	ok = pill.update("[E] talk to Mara", "kbm", 0.016)
	if not ok or pill.shown_glyph != "kbd_e": bad += 1; print("PILL back to kbm ", pill.shown_glyph)
	if pill.update("[E] sit on the green couch", "kbm", 0.016) == false or pill.kind != "sit": bad += 1; print("PILL sit ", pill.kind)
	if pill.update("[Q] drop the board and skate", "kbm", 0.016) == false or pill.shown_glyph != "kbd_q": bad += 1; print("PILL q")
	if pill.update("[ZZZ] nothing", "kbm", 0.016) or pill.visible: bad += 1; print("PILL fallback should hide")
	if pill.update("no brackets here", "kbm", 0.016) or pill.visible: bad += 1; print("PILL fallback2 should hide")
	var kinds := {"[E] log out": "dive", "[E] go into the Rec Center": "door", "[E] pick up the student ID": "pickup", "[E] use your PC (CampusOS)": "use", "[E] get up": "sit"}
	for h in kinds:
		var sp := PromptPill.split_hint(h)
		if PromptPill.kind_of(str(sp[1])) != kinds[h]: bad += 1; print("KIND ", h, " -> ", PromptPill.kind_of(str(sp[1])))
	print("GLYPH_CHECK bad=", bad)
	quit(0 if bad == 0 else 1)
