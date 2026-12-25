extends RefCounted
## A local, fictional student intranet. No links leave the game.
const SITES := ["Wire", "Relay", "Motor Club", "Classes"]
const URLS := ["wire.hsu/feed", "lab.hsu/relay", "club.hsu/front-st", "my.hsu/classes"]
const CORAL := Color("#ff9078")
const LIME := Color("#c6f691")
var menu: PauseMenu
var site := 0
var pads := [0, 2, 1]
var run: Control
var switches: Array[Button] = []
var diagram: Control

func render(owner: PauseMenu) -> void:
	menu = owner
	var nav := HBoxContainer.new()
	nav.add_theme_constant_override("separation", 8)
	menu.rows.add_child(nav)
	for i in SITES.size():
		var b := menu._button(nav, SITES[i], _visit.bind(i))
		b.name = SITES[i]
		b.custom_minimum_size.y = 46
		if i == site:
			b.add_theme_stylebox_override("normal", menu._style(menu.MINT))
			b.add_theme_color_override("font_color", menu.INK)
			b.add_theme_color_override("font_focus_color", menu.INK)
			b.add_theme_color_override("font_hover_color", menu.PAPER)
	menu._label(menu.rows, "CAMPUS OS    /    " + URLS[site] + "                                    STUDENT NETWORK", 16, menu.MUTED)
	match site:
		0: _feed()
		1: _relay()
		2: _club()
		3: menu._school(menu.main.state)

func _visit(i: int) -> void:
	site = i
	menu.select("HarborNet")
	menu.rows.get_child(0).get_child(i).grab_focus()

func _banner(file: String, height: int) -> void:
	var art := TextureRect.new()
	art.texture = load("res://assets/posters/" + file + ".png")
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.custom_minimum_size.y = height
	menu.rows.add_child(art)

func _cleared() -> bool:
	return bool(menu.main.state.flags.get("club_relay", false))

func _feed() -> void:
	_banner("ad_harbor_transit_2048x512", 165)
	menu._label(menu.rows, "THE WIRE    /    THEO   ·   MOTOR CLUB", 17, menu.GOLD)
	if _cleared():
		menu._label(menu.rows, "Jules, the gates are back. Now beat my time.", 26)
		menu._button(menu.rows, "Open Motor Club", _visit.bind(2))
	else:
		menu._label(menu.rows, "Who broke the driving sim?", 28)
		menu._label(menu.rows, "Mara says I broke the gates. I was getting coffee. Can you patch the relay before tryouts?", 19, menu.PAPER, true)
		menu._button(menu.rows, "Open the relay lab", _visit.bind(1))
	menu._section("Mara   /   Cafe Row")
	menu._label(menu.rows, "He ordered a water.", 19, menu.MUTED)

func _relay() -> void:
	if _cleared():
		menu._label(menu.rows, "04 / 04    GATES ONLINE", 18, LIME)
		menu._label(menu.rows, "Signal restored", 36)
		menu._label(menu.rows, "Theo  ·  Front Street is live. I owe you a latte. Don’t tell Mara.", 21, menu.PAPER, true)
		menu._button(menu.rows, "Enter Motor Club", _visit.bind(2))
		menu._button(menu.rows, "Show skate routes in town", _routes)
		return
	menu._label(menu.rows, "Patch the gates", 30)
	menu._label(menu.rows, "Align all three pulses with the center line. Each pad also moves its right neighbor. Pulses wrap to the top.", 19, menu.MUTED, true)
	diagram = Control.new()
	diagram.custom_minimum_size.y = 136
	diagram.draw.connect(_draw_signal)
	menu.rows.add_child(diagram)
	var bar := HBoxContainer.new()
	menu.rows.add_child(bar)
	switches.clear()
	for i in 3:
		var b := menu._button(bar, ["A   +   B", "B   +   C", "C"][i], _tap.bind(i))
		b.name = "Pad%d" % i
		switches.append(b)
	_refresh()
	menu._button(menu.rows, "Reset relay", _reset)

func _routes() -> void:
	menu.main.route.set_view(true)
	menu.host.close_menu()

func _draw_signal() -> void:
	var w := diagram.size.x
	diagram.draw_rect(Rect2(Vector2.ZERO, diagram.size), Color("#091423"))
	diagram.draw_line(Vector2(0,68), Vector2(w,68), Color("#457c7f"), 3)
	var prev := Vector2(0,68)
	for i in 3:
		var x := w * (i + 0.5) / 3.0
		for j in 3:
			diagram.draw_circle(Vector2(x, 28 + 40*j), 6, menu.SLATE)
		var p := Vector2(x, 28 + 40*pads[i])
		var tint := LIME if pads[i] == 1 else CORAL
		diagram.draw_line(prev, p, tint, 3, true)
		diagram.draw_circle(p, 16, tint, false, 2, true)
		diagram.draw_circle(p, 9, tint, true, -1, true)
		prev = p
	diagram.draw_line(prev, Vector2(w,68), menu.MINT, 3, true)

func _refresh() -> void:
	for i in 3:
		switches[i].add_theme_color_override("font_color", LIME if pads[i] == 1 else CORAL)
	diagram.queue_redraw()

func _reset() -> void:
	pads = [0, 2, 1]
	_refresh()

func _tap(index: int) -> void:
	if _cleared():
		return
	for i in range(index, mini(3, index + 2)):
		pads[i] = (pads[i] + 1) % 3
	_refresh()
	if pads == [1, 1, 1]:
		menu.main.state.flags.club_relay = true
		menu.main.club_quad.refresh(menu.main.state)
		menu.main.toast("HarborNet   /   Motor Club gates online")
		menu.main._notice_chime.play()
		_reset()
		_visit(1)

func _club() -> void:
	menu._label(menu.rows, "HARBOR STATE    /    TIME TRIAL    01", 17, CORAL)
	menu._label(menu.rows, "Front Street Sprint", 36)
	menu._label(menu.rows, "Cafe Row   →   Dock Road     /     4 gates     /     Practice car", 20, menu.MINT)
	menu._line("Theo", "12.00 s   ·   Club target")
	var best := float(menu.main.state.flags.get("club_best", 0))
	menu._line("Your best", "%.2f s" % best if best > 0 else "No finish yet", menu.GOLD)
	if not _cleared():
		menu._button(menu.rows, "Gates offline    /    Open relay", _visit.bind(1))
		return
	menu._label(menu.rows, "Take a right after the second gate. Hitting a curb costs two seconds. Your class clock stays paused.", 19, menu.MUTED, true)
	menu._button(menu.rows, "Start practice run", _launch)
	menu._label(menu.rows, "W / S   Gas and reverse      A / D   Steer      Space   Handbrake      R   Retry", 17, menu.MUTED, true)

func _launch() -> void:
	if not _cleared() or is_instance_valid(run):
		return
	if menu.main.dive.active != "" or menu.main.lan != null:
		menu._label(menu.rows, "Return to solo town play to drive.", 18, CORAL)
		return
	run = preload("res://scripts/club_run.gd").new()
	menu.host.add_child(run)
	menu.hide()
	run.returned.connect(_back)
	run.start(menu.main)

func _back() -> void:
	run = null
	menu.show()
	_visit(2)
