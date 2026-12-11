class_name PauseMenu
extends Control
## Shared keyboard, controller and touch pause screen. Only refresh on open or
## page change. The world and all practice clocks are frozen by TouchControls.
const PAGES := ["Today", "HarborNet", "Home", "Skills", "School", "Records", "Notices", "Settings"]
const INK := Color("#101C2B")
const PAPER := Color("#F4EFE6")
const MUTED := Color("#B2C7D8")
const GOLD := Color("#FFCD61")
const MINT := Color("#79E3D2")
const SLATE := Color("#213347")
const FILL := Control.SIZE_EXPAND_FILL

var web := preload("res://scripts/harbor_web.gd").new()
var host: TouchControls
var main: Node
var page := "Today"
var nav := {}
var title: Label
var clock_line: Label
var scroll: ScrollContainer
var body: VBoxContainer
var rows: VBoxContainer
var needs: HudNeeds
var needs_title: Label

func _style(color: Color, pad := 0) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	box.set_corner_radius_all(8)
	box.set_content_margin_all(pad)
	return box

func _label(parent: Control, value: String, px := 19, tint := PAPER, wrap := false) -> Label:
	var label := Label.new()
	label.text = value
	label.add_theme_font_size_override("font_size", px)
	label.add_theme_color_override("font_color", tint)
	if wrap:
		label.size_flags_horizontal = FILL
		label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	parent.add_child(label)
	return label

func _button(parent: Control, text: String, action: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 48)
	b.size_flags_horizontal = FILL
	b.add_theme_font_size_override("font_size", 21)
	b.add_theme_stylebox_override("normal", _style(SLATE))
	b.add_theme_stylebox_override("hover", _style(Color("#375069")))
	b.add_theme_stylebox_override("pressed", _style(Color("#355F63")))
	var focus := _style(Color.TRANSPARENT)
	focus.border_color = GOLD
	focus.set_border_width_all(2)
	b.add_theme_stylebox_override("focus", focus)
	b.add_theme_color_override("font_color", PAPER)
	b.pressed.connect(action)
	parent.add_child(b)
	return b

func setup(owner_layer: TouchControls) -> void:
	host = owner_layer
	main = host.main
	needs = main.needs_hud
	name = "Pause"
	hide()
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color("#060E1AAC")
	add_child(dim)
	dim.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var panel := PanelContainer.new()
	add_child(panel)
	panel.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	panel.offset_left = 64
	panel.offset_right = -64
	panel.offset_top = 40
	panel.offset_bottom = -40
	panel.add_theme_stylebox_override("panel", _style(INK, 28))
	var split := HBoxContainer.new()
	panel.add_child(split)
	split.add_theme_constant_override("separation", 32)
	var rail := VBoxContainer.new()
	rail.custom_minimum_size.x = 220
	rail.add_theme_constant_override("separation", 8)
	split.add_child(rail)
	_label(rail, "HARBOR STATE", 21, GOLD)
	_label(rail, "Jules   /   Year one", 17, MUTED)
	var spacer := Control.new()
	spacer.size_flags_vertical = FILL
	rail.add_child(spacer)
	for tab in PAGES:
		nav[tab] = _button(rail, tab, select.bind(tab))
	var resume := _button(rail, "Resume", host.close_menu)
	resume.add_theme_color_override("font_color", GOLD)
	var sheet := VBoxContainer.new()
	sheet.size_flags_horizontal = FILL
	sheet.add_theme_constant_override("separation", 16)
	split.add_child(sheet)
	var heading := HBoxContainer.new()
	sheet.add_child(heading)
	title = _label(heading, "", 34)
	title.size_flags_horizontal = FILL
	clock_line = _label(heading, "", 19, GOLD)
	sheet.add_child(HSeparator.new())
	scroll = ScrollContainer.new()
	scroll.size_flags_vertical = FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	sheet.add_child(scroll)
	body = VBoxContainer.new()
	body.size_flags_horizontal = FILL
	body.add_theme_constant_override("separation", 16)
	scroll.add_child(body)
	needs_title = _label(body, "HOW YOU’RE DOING", 16, MINT)
	body.add_child(needs)
	rows = VBoxContainer.new()
	rows.size_flags_horizontal = FILL
	rows.add_theme_constant_override("separation", 13)
	body.add_child(rows)

# Long journals can be read without a pointer. Keep the left rail reachable
# and let the settings buttons use ordinary focus traversal.
func _input(event: InputEvent) -> void:
	if not is_visible_in_tree() or page in ["Settings", "HarborNet"]:
		return
	if event.is_action_pressed("ui_right", true) or event.is_action_pressed("ui_left", true):
		var direction := 1 if event.is_action_pressed("ui_right", true) else -1
		scroll.scroll_vertical += direction * 155
		get_viewport().set_input_as_handled()

func open() -> void:
	show()
	var credits: int = main.academy.credits()
	clock_line.text = "%s     /     $%d     /     %d credit%s" % [HudClean.clock_line(main, ""), main.state.money, credits, "" if credits == 1 else "s"]
	web.site = 0
	select("Today")
	nav.Today.grab_focus()

func select(tab: String) -> void:
	if not tab in PAGES:
		return
	page = tab
	title.text = tab
	for key in nav:
		var b: Button = nav[key]
		b.add_theme_stylebox_override("normal", _style(Color("#225359") if key == tab else SLATE))
		b.add_theme_color_override("font_color", MINT if key == tab else PAPER)
	for child in rows.get_children():
		rows.remove_child(child)
		child.queue_free()
	needs.visible = tab == "Today"
	needs_title.visible = needs.visible
	var st: GameState = main.state
	match tab:
		"Today": _today(st)
		"HarborNet": web.render(self)
		"Home": _home(st)
		"Skills": _skills(st)
		"School": _school(st)
		"Records": _records(st)
		"Notices": _notices(st)
		"Settings": _settings()
	scroll.scroll_vertical = 0

func _section(text: String) -> void:
	_label(rows, text.to_upper(), 16, MINT)

func _line(key: String, value: String, tint := PAPER) -> void:
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 16)
	rows.add_child(line)
	_label(line, key, 19, tint).custom_minimum_size.x = 192
	_label(line, value, 19, MUTED, true)

func _today(st: GameState) -> void:
	needs.set_values(st)
	var brief := preload("res://scripts/campus_today.gd").snapshot(main)
	var task: Array = brief.task
	_section("CampusOS   /   " + task[0])
	_label(rows, task[1], 21, PAPER, true)
	if brief.tip != "":
		_label(rows, brief.tip, 19, GOLD, true)
	if task[2] != "":
		_label(rows, task[2], 18, MUTED, true)
	if brief.last != "":
		_section("Latest notice")
		_label(rows, brief.last, 18, MUTED, true)
	_section("Around town")
	_line("Skateboard", "Board up, push forward, then jump to ollie. Hold Manual to balance.")
	_line("Getting home", "Last bus at 23:45. Sleep in your room to save the day.")

func _home(st: GameState) -> void:
	_section("Your room above the laundry")
	for item in HomeBase.entries(st):
		_line(item.label, item.detail, GOLD if item.done else MUTED)
	_section("Kitchen table")
	_label(rows, "Put away two items. After meeting Theo, invite him in while he’s on the landing. Settle the latte bet to invite Mara on her 17:30 break.", 18, MUTED, true)
	_section("People you’ve met")
	var people := {}
	for id in st.flags.get("npc_memory", {}):
		var person: Dictionary = st.flags.npc_memory[id]
		if int(person.get("talks", 0)) > 0:
			people[id] = [str(person.name).replace("*", ""), "%d talks   /   Last seen on day %d" % [person.talks, person.last_day]]
	for who in st.rel:
		var rel: Dictionary = st.rel[who]
		if int(rel.get("visits", 0)) > 0:
			people[NpcMemory.id_of(who)] = [str(who).replace("*", ""), "%d visits   /   %d rapport" % [rel.visits, rel.rapport] + ("   /   Came over" if who in st.flags.get("home_visits", {}) else "")]
	if people.is_empty():
		_label(rows, "Stop for a conversation on the way to class.", 19, MUTED)
	for person in people.values():
		_line(person[0], person[1])

func _skills(st: GameState) -> void:
	_section("Practice across activities")
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 20)
	grid.add_theme_constant_override("v_separation", 14)
	rows.add_child(grid)
	for key in MacroSkills.SKILLS:
		var card := PanelContainer.new()
		card.size_flags_horizontal = FILL
		card.add_theme_stylebox_override("panel", _style(SLATE, 12))
		grid.add_child(card)
		var col := VBoxContainer.new()
		card.add_child(col)
		var rank := MacroSkills.rank_of(st, key)
		var top := HBoxContainer.new()
		col.add_child(top)
		_label(top, key.capitalize(), 21).size_flags_horizontal = FILL
		_label(top, "Rank %d" % rank, 19, GOLD)
		_label(col, MacroSkills.PRACTICE[key], 16, MUTED, true)
		var track := HBoxContainer.new()
		col.add_child(track)
		var filled := MacroSkills.points(st, key) % MacroSkills.STEP
		for i in MacroSkills.STEP:
			var bar := ColorRect.new()
			bar.color = MINT if rank >= MacroSkills.MAX_RANK or i < filled else Color("#3A5067")
			bar.custom_minimum_size.y = 5
			bar.size_flags_horizontal = FILL
			track.add_child(bar)
	_label(rows, "Familiar activities restore Fun. Coordination helps you hold a manual longer.", 17, MUTED, true)

func _school(st: GameState) -> void:
	_section("Harbor State   /   Latest marks")
	for course in Academy.CLASSES:
		var score: Dictionary = st.flags.get("class_scores", {}).get(course.id, {})
		var result := "No grade yet"
		if not score.is_empty():
			result = "%d / %d   ·   %s" % [score.right, score.total, "Passed" if score.passed else "Try again"]
		_line("%02d:%02d" % [course.start / 60, course.start % 60], str(course.title).split(":")[0] + "     /     " + result)
		_label(rows, Academy.DOORS[course.room].title, 17, MUTED)
	_section("Dive Lab")
	_line("License", main.academy.license_name())
	_line("Training", "Cadet at %d credits   /   Full Diver at %d" % [Academy.CADET_AT, Academy.FULL_AT])

func _records(st: GameState) -> void:
	_section("Skating   /   Personal bests")
	var best: Dictionary = MacroSkills.progress(st).bests
	for item in [["air", "Airtime", "s"], ["grind", "Grind", "m"], ["manual", "Manual", "s"]]:
		_line(item[1], "%.2f %s" % [best[item[0]], item[2]] if best.has(item[0]) else "No run yet")
	_section("Cafe Row arcade")
	var arcade: Dictionary = st.flags.get("arcade", {})
	_line("Rounds played", str(int(arcade.get("plays", 0))))
	for id in arcade.get("hi", {}):
		_line(str(id).capitalize(), "%d points" % int(arcade.hi[id]))
	_section("Reputation")
	_line("Kind / Cold", "%+d" % int(st.flags.get("kind_cold", 0)))
	_line("Rule / Rebel", "%+d" % int(st.flags.get("rule_rebel", 0)))
	var previous: Dictionary = st.flags.get("last_summary", {})
	if not previous.is_empty():
		_section("Day %d   /   %s" % [previous.story_day, previous.weekday])
		main.day_summary.add_report(rows, previous)

func _notices(st: GameState) -> void:
	var events: Array = st.flags.get("notice_log", [])
	_section("Most recent first    /    Left and right to scroll")
	if events.is_empty():
		_label(rows, "No notices yet.", 19, MUTED)
	for i in range(events.size() - 1, -1, -1):
		var entry: Dictionary = events[i]
		_line("Day %d   /   %s" % [entry.day, entry.time], entry.text, GOLD)

func _settings() -> void:
	var mode := _button(rows, "Touch controls   /   " + InputConfig.touch_mode.capitalize(), _cycle.bind("touch"))
	mode.name = "Touch"
	var quality := _button(rows, "Graphics   /   " + str(main.clock.quality).capitalize(), _cycle.bind("quality"))
	quality.name = "Quality"
	var traffic := _button(rows, "Traffic   /   " + str(main.traffic.density).capitalize(), _cycle.bind("traffic"))
	traffic.name = "Traffic"
	if OS.has_feature("web") or OS.has_feature("mobile"):
		_button(rows, "Toggle full screen", _fullscreen)
	_button(rows, "Town map", _map)
	_button(rows, "Help and debug lines", _help)
	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 12)
	rows.add_child(actions)
	_button(actions, "Save", _save)
	_button(actions, "Load", _load_game)

func _cycle(setting: String) -> void:
	match setting:
		"touch":
			host.cycle_mode()
			rows.get_node("Touch").text = "Touch controls   /   " + InputConfig.touch_mode.capitalize()
		"quality": rows.get_node("Quality").text = "Graphics   /   " + str(main.clock.cycle_quality()).capitalize()
		"traffic": rows.get_node("Traffic").text = "Traffic   /   " + str(main.traffic.cycle_density()).capitalize()

func _fullscreen() -> void:
	var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)

func _map() -> void:
	main.map_layer.visible = not main.map_layer.visible
	host.close_menu()

func _help() -> void:
	HudClean.toggle_debug(main)
	host.close_menu()

func _save() -> void:
	main.save_game()
	host.close_menu()

func _load_game() -> void:
	host.close_menu()
	main.load_game()
