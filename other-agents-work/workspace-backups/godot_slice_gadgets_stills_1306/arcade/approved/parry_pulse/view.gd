extends Control
## Parry Pulse view: draws the sim at 480x270 (crisp, flat shapes, our palette). Reads the sim; never writes it.
## Flashes are timed in sim ticks, so a lock-step capture of the same tick always gives the same frame.

const BG := Color("#120A1E")
const CORAL := Color("#FF3D6B")
const GOLD := Color("#FFCC40")
const INK := Color("#F3EEF8")
const DIM := Color("#4B3B62")
const CYAN := Color("#7FE3FF")
const C := Vector2(240, 146)
const SHIELD_R := 84.0

var sim: ArcadeSim
var prompts := "PARRY [C]   DODGE [Space]   ATTACK [F] tap / hold"
var _flash := ""
var _flash_col := INK
var _flash_tick := -999
## Juice toggle for the harness V3 A/B check (arcade_harness note, ask 1). Default true = today's look, pixel for pixel.
## false = "no juice": hides the score/result popup text, the core's soft glow, and the decorative background rings.
## Kept either way (the readable tells): incoming tell rings + diamonds, shield ring (gold = parry window, cyan = i-frames),
## core, HUD (score, counter, combo, hearts), stagger prompt + charge bar, cooldown pips, prompts, RUN OVER panel.
var juice := true

func set_juice(on: bool) -> void:
	juice = on
	queue_redraw()

func _ready() -> void:
	custom_minimum_size = Vector2(480, 270)
	size = Vector2(480, 270)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

func show_events(evs: Array) -> void:
	for e in evs:
		var tx := ""
		var col := INK
		match str(e.get("type", "")):
			"perfect":
				tx = "PERFECT"
				col = GOLD
			"parry":
				tx = "PARRY"
				col = GOLD
			"dodge":
				tx = "DODGE"
				col = CYAN
			"hit":
				tx = "HIT"
				col = CORAL
			"heavy":
				tx = "HEAVY +150"
				col = GOLD
			"light":
				tx = "+25"
			"run_end":
				tx = "RUN OVER"
		if tx != "":
			_flash = tx
			_flash_col = col
			_flash_tick = int(e.get("tick", 0))

func _process(_d: float) -> void:
	queue_redraw()

func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 270), BG)
	var f := ThemeDB.fallback_font
	if sim == null:
		draw_string(f, Vector2(0, 140), "INSERT COIN", HORIZONTAL_ALIGNMENT_CENTER, 480, 16, DIM)
		return
	var o: Dictionary = sim.observe()
	var tick := int(o["tick"])
	# floor grid (static, low contrast) - decorative, off in the no-juice variant
	if juice:
		for i in range(1, 6):
			draw_arc(C, 40.0 * i + 24.0, 0, TAU, 64, Color(DIM, 0.35), 1.0)
	# shield ring: gold while the parry window is open, cyan during dodge i-frames
	draw_arc(C, SHIELD_R, 0, TAU, 96, DIM, 2.0)
	if o["parry_open"]:
		draw_arc(C, SHIELD_R, 0, TAU, 96, GOLD, 5.0)
	if float(o["iframe"]) > 0.0:
		draw_arc(C, SHIELD_R + 7.0, 0, TAU, 96, CYAN, 2.0)
	# the incoming attack
	var pr := float(o["tell_progress"])
	if o["phase"] == "tell":
		if o["kind"] == "pulse":
			var r := lerpf(230.0, SHIELD_R, pr)
			draw_arc(C, r, 0, TAU, 96, GOLD, 3.0)
			for k in 8:
				var a := TAU * k / 8.0 + pr * 0.6
				var p := C + Vector2(cos(a), sin(a)) * r
				draw_colored_polygon(PackedVector2Array([p + Vector2(0, -5), p + Vector2(5, 0), p + Vector2(0, 5), p + Vector2(-5, 0)]), GOLD)
		else:
			var r2 := lerpf(22.0, SHIELD_R, pr)
			draw_arc(C, r2, 0, TAU, 96, CORAL, 9.0)
			draw_string(f, C + Vector2(-40, -SHIELD_R - 14), "DODGE!", HORIZONTAL_ALIGNMENT_CENTER, 80, 12, CORAL)
	# the core: grows through the tell, white and open while staggered
	var stun := float(o["stun_left"])
	var core_col := GOLD if o["kind"] == "pulse" else (CORAL if o["kind"] == "ring" else Color(CORAL, 0.75))
	var core_r := 16.0 + 8.0 * pr
	if stun > 0.0:
		core_col = INK if (tick / 4) % 2 == 0 else GOLD
		core_r = 20.0
	if juice:
		draw_circle(C, core_r + 5.0, Color(core_col, 0.25))   # soft glow around the core (juice)
	draw_circle(C, core_r, core_col)
	# HUD
	draw_rect(Rect2(0, 0, 480, 26), Color(0, 0, 0, 0.35))
	draw_string(f, Vector2(10, 18), "PARRY PULSE", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, CORAL)
	draw_string(f, Vector2(130, 18), "%d / %d" % [mini(int(o["index"]) + 1, int(o["attacks"])), int(o["attacks"])], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, INK)
	draw_string(f, Vector2(0, 18), "SCORE %06d" % int(o["score"]), HORIZONTAL_ALIGNMENT_CENTER, 480, 14, INK)
	if int(o["combo"]) > 1:
		draw_string(f, Vector2(300, 18), "x%d" % int(o["combo"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, GOLD)
	for h in int(o["hearts"]):
		var hp := Vector2(462 - h * 16, 13)
		draw_colored_polygon(PackedVector2Array([hp + Vector2(0, -6), hp + Vector2(6, 0), hp + Vector2(0, 6), hp + Vector2(-6, 0)]), CORAL)
	# stagger: counter prompt + heavy charge bar
	if stun > 0.0:
		draw_string(f, Vector2(0, 62), "OPEN!  tap ATTACK, or hold for HEAVY", HORIZONTAL_ALIGNMENT_CENTER, 480, 12, INK)
		var held := maxf(0.0, float(o["atk_held"]))
		var need := float(sim.tuning.get("hold_heavy_s", 0.4))
		draw_rect(Rect2(190, 68, 100, 5), DIM)
		draw_rect(Rect2(190, 68, 100.0 * clampf(held / need, 0.0, 1.0), 5), GOLD if o["heavy_ready"] else INK)
	# cooldown pips
	draw_string(f, Vector2(10, 246), "PARRY", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, INK if float(o["parry_cd"]) <= 0.0 else DIM)
	draw_string(f, Vector2(54, 246), "DODGE", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, INK if float(o["dodge_cd"]) <= 0.0 else DIM)
	draw_string(f, Vector2(0, 262), prompts, HORIZONTAL_ALIGNMENT_CENTER, 480, 10, Color(INK, 0.8))
	# flash: score / result popup (PERFECT, PARRY, DODGE, HIT, +25, HEAVY +150, RUN OVER) - juice
	var age := tick - _flash_tick
	if juice and _flash != "" and age >= 0 and age < 36:
		draw_string(f, Vector2(0, 238), _flash, HORIZONTAL_ALIGNMENT_CENTER, 480, 18, Color(_flash_col, 1.0 - age / 40.0))
	if o["done"]:
		draw_rect(Rect2(120, 100, 240, 70), Color(0, 0, 0, 0.75))
		draw_string(f, Vector2(120, 126), "RUN OVER", HORIZONTAL_ALIGNMENT_CENTER, 240, 16, CORAL)
		draw_string(f, Vector2(120, 152), "%d  ·  TIER %s" % [int(o["score"]), sim.tier()], HORIZONTAL_ALIGNMENT_CENTER, 240, 14, GOLD)
