extends Control
## Fry Guard view: draws the sim at 480x270 (flat shapes, dusk at the harbor). Reads the sim; never writes it.
## Flashes and birds flying off are timed in sim ticks, so a lock-step capture of the same tick gives the same frame.

## A sound should be heard now. ArcadeHost plays it (cabinet.json, "sounds"); a demo screen stays silent.
signal sound(id: String)

## Every text a player can read (the help line at the bottom comes from cabinet.json, "prompts").
const TXT := {
	"title": "FRY GUARD",
	"coin": "INSERT COIN",
	"rule": "Look at them and they stop. Look away and they hop.",
	"time": "BUS %d:%02d",
	"score": "SCORE %05d",
	"mult": "x%d",
	"shoo": "SHOO +%d",
	"captain": "CAPTAIN OVERBOARD +%d",
	"captain_back": "THE CAPTAIN STEPS BACK. ONCE.",
	"heard": "THEY HEARD THAT",
	"nobody": "NOBODY THERE",
	"fry": "-1 FRY",
	"pigeon": "HE WAS JUST WALKING HOME %d",
	"streak": "STREAK x%d",
	"end_bus": "THE BUS IS HERE",
	"end_fries": "OUT OF FRIES",
	"end_left": "%d fries left  +%d",
	"end_one": "1 fry left  +%d",
	"end_none": "The gulls thank you for your visit.",
	"end_score": "%d  ·  TIER %s",
}

const SKY := [Color("#2A1B4A"), Color("#6B3565"), Color("#D9695F")]
const SEA := Color("#23305A")
const SEA_LIT := Color("#3B4C80")
const PLANK := Color("#5B4038")
const PLANK_LINE := Color("#402B2A")
const RAIL := Color("#2B1D2E")
const CORAL := Color("#FF3D6B")
const GOLD := Color("#FFCC40")
const INK := Color("#F3EEF8")
const DIM := Color("#4B3B62")
const GREY := Color("#9AA3B5")
const NAVY := Color("#1B2450")
const CX := 240.0                 # Jules stands here
const GROUND := 218.0             # where the feet are
const HOP_PX := 33.0
const HOP_S := 0.16               # how long a hop is drawn
const FLASH_TICKS := 54
const FLY_TICKS := 40

var sim: ArcadeSim:
	set(v):
		sim = v
		_flashes = []             # a new round starts with a clean picture
		_flying = []
		_stomp_tick = -999
var prompts := ""
var juice := true                 # false = no popups, no birds flying off (the harness A/B picture)
var _flashes: Array = []          # [{text, col, tick}], newest last
var _flying: Array = []           # [{side, dist, kind, fry, tick}]
var _stomp_tick := -999

func set_juice(on: bool) -> void:
	juice = on
	queue_redraw()

func _ready() -> void:
	custom_minimum_size = Vector2(480, 270)
	size = Vector2(480, 270)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

func show_events(evs: Array) -> void:
	for e in evs:
		var at := int(e.get("tick", 0))
		match str(e.get("type", "")):
			"shoo":
				_stomp_tick = at
				_flash((TXT["captain"] if e["kind"] == "captain" else TXT["shoo"]) % int(e["points"]), GOLD, at)
				if int(e["mult"]) > 1 and int(e["streak"]) in [int(sim.tuning["streak_x2"]), int(sim.tuning["streak_x3"])]:
					_flash(TXT["streak"] % int(e["mult"]), INK, at)
				_flying.append({"side": e["side"], "dist": e["dist"], "kind": e["kind"], "fry": false, "tick": at})
				sound.emit("stomp")
				sound.emit("shoo")
			"captain_back":
				_stomp_tick = at
				_flash(TXT["captain_back"], INK, at)
				sound.emit("stomp")
			"miss":
				_stomp_tick = at
				_flash(TXT["heard"] if int(e["heard"]) > 0 else TXT["nobody"], CORAL if int(e["heard"]) > 0 else INK, at)
				sound.emit("stomp")
				sound.emit("miss")
			"fry":
				_flash(TXT["fry"], CORAL, at)
				_flying.append({"side": e["side"], "dist": 0, "kind": e["kind"], "fry": true, "tick": at})
				sound.emit("fry")
			"pigeon_hit":
				_stomp_tick = at
				_flash(TXT["pigeon"] % int(e["points"]), CORAL, at)
				sound.emit("pigeon")
			"bus":
				sound.emit("bus")

func _flash(text: String, col: Color, at: int) -> void:
	_flashes.append({"text": text, "col": col, "tick": at})
	if _flashes.size() > 3:
		_flashes.pop_front()

func _process(_d: float) -> void:
	queue_redraw()

# ------------------------------------------------------------------ the picture
func _draw() -> void:
	var f := ThemeDB.fallback_font
	_draw_harbor()
	if sim == null:
		draw_string(f, Vector2(0, 140), TXT["coin"], HORIZONTAL_ALIGNMENT_CENTER, 480, 16, INK)
		return
	var o: Dictionary = sim.observe()
	var tick := int(o["tick"])
	var look := int(o["look"])
	if o["ended"] == "bus":
		_draw_bus()
	# the side Jules looks at is lit, with a mark for each hop a stomp reaches
	draw_colored_polygon(PackedVector2Array([Vector2(CX, 176), Vector2(CX + look * 240, 150), Vector2(CX + look * 240, 244), Vector2(CX, 226)]), Color(GOLD, 0.16))
	for k in range(1, int(o["reach"]) + 1):
		draw_rect(Rect2(_x(look, k) - 9, GROUND + 5, 18, 2), Color(GOLD, 0.8 if k == 1 else 0.45))
	for g in o["gulls"]:
		_draw_gull(g)
	if not (o["pigeon"] as Dictionary).is_empty():
		_draw_pigeon(o["pigeon"], tick)
	# the dark is behind his back, birds and all
	draw_rect(Rect2(0 if look > 0 else CX + 10, 26, CX - 10, 220), Color(0.04, 0.02, 0.1, 0.42))
	if juice:
		for b in _flying:
			_draw_flying(b, tick)
	_draw_jules(look, int(o["fries"]), tick - _stomp_tick)
	_draw_strip(f, o)
	if float(o["t"]) < 6.0:
		draw_string(f, Vector2(0, 48), TXT["rule"], HORIZONTAL_ALIGNMENT_CENTER, 480, 13, INK)
	if juice:
		_draw_flashes(f, tick)
	draw_rect(Rect2(0, 248, 480, 22), Color(0, 0, 0, 0.45))
	draw_string(f, Vector2(0, 263), prompts, HORIZONTAL_ALIGNMENT_CENTER, 480, 10, Color(INK, 0.85))
	if o["done"]:
		_draw_end(f, o)

func _x(side: int, dist: float) -> float:
	return CX + side * (14.0 + dist * HOP_PX)

func _draw_harbor() -> void:
	draw_rect(Rect2(0, 0, 480, 80), SKY[0])
	draw_rect(Rect2(0, 80, 480, 38), SKY[1])
	draw_rect(Rect2(0, 118, 480, 22), SKY[2])
	draw_circle(Vector2(104, 140), 15, GOLD)                    # the last of the sun
	draw_rect(Rect2(0, 140, 480, 46), SEA)
	for i in 9:
		draw_rect(Rect2(18 + i * 53 + (i % 3) * 9, 148 + (i * 7) % 26, 26, 1), SEA_LIT)
	draw_rect(Rect2(96, 144, 16, 1), GOLD)
	draw_rect(Rect2(92, 150, 24, 1), Color(GOLD, 0.6))
	draw_rect(Rect2(0, 184, 480, 86), PLANK)
	for i in 5:
		draw_rect(Rect2(0, 192 + i * 14, 480, 1), PLANK_LINE)
		for k in 6:
			draw_rect(Rect2((k * 91 + i * 37) % 480, 192 + i * 14, 1, 14), PLANK_LINE)
	# railing
	draw_rect(Rect2(0, 158, 480, 3), RAIL)
	draw_rect(Rect2(0, 171, 480, 2), RAIL)
	for i in 13:
		draw_rect(Rect2(i * 40 - 2, 156, 4, 30), RAIL)
	# the bus stop lamp
	draw_rect(Rect2(420, 84, 3, 102), RAIL)
	draw_rect(Rect2(404, 82, 19, 3), RAIL)
	draw_circle(Vector2(407, 91), 13, Color(GOLD, 0.18))
	draw_circle(Vector2(407, 89), 5, GOLD)
	draw_rect(Rect2(424, 104, 20, 13), CORAL)                   # the stop sign: a tiny bus
	draw_rect(Rect2(427, 107, 14, 5), INK)
	draw_rect(Rect2(428, 113, 3, 2), RAIL)
	draw_rect(Rect2(437, 113, 3, 2), RAIL)

func _draw_bus() -> void:
	draw_rect(Rect2(300, 104, 170, 70), CORAL)
	draw_rect(Rect2(300, 150, 170, 5), INK)
	for i in 5:
		draw_rect(Rect2(308 + i * 32, 114, 25, 22), GOLD)
	draw_circle(Vector2(334, 176), 11, RAIL)
	draw_circle(Vector2(438, 176), 11, RAIL)

## lean 0 = innocent (beak up, looking at the sky), 1 = leaning forward. Returns where the head is.
func _bird(p: Vector2, face: float, scale_k: float, body: Color, wing: Color, lean: float) -> Vector2:
	var k := scale_k
	draw_line(p + Vector2(-2 * k, -7 * k), p + Vector2(-2 * k, 0), GOLD, 1.5)
	draw_line(p + Vector2(3 * k, -7 * k), p + Vector2(3 * k, 0), GOLD, 1.5)
	var chest := p + Vector2(face * lean * 3.0, -11) * k
	draw_colored_polygon(PackedVector2Array([chest + Vector2(-face * 15, -4 + lean * -4) * k, chest + Vector2(-face * 3, -6) * k, chest + Vector2(-face * 2, 5) * k]), wing)
	draw_circle(chest, 7.0 * k, body)
	draw_circle(chest + Vector2(-face * 3, 0) * k, 5.0 * k, wing)
	var head := chest + (Vector2(face * 11, -5) if lean > 0.0 else Vector2(face * 4, -13)) * k
	draw_line(chest + Vector2(face * 2, -2) * k, head, body, 6.0 * k)
	draw_circle(head, 4.6 * k, body)
	var beak := Vector2(face * 9, 2) if lean > 0.0 else Vector2(face * 4, -9)
	var across := Vector2(-beak.y, beak.x).normalized() * 2.0 * k
	draw_colored_polygon(PackedVector2Array([head + beak * 0.35 * k + across, head + beak * k, head + beak * 0.35 * k - across]), GOLD)
	draw_circle(head + (Vector2(face * 1.5, -1.5) if lean > 0.0 else Vector2(face * 1.0, -2.5)) * k, 1.1 * k, RAIL)
	return head

func _hat(head: Vector2, k: float) -> void:
	draw_rect(Rect2(head.x - 5 * k, head.y - 7.5 * k, 10 * k, 3.5 * k), NAVY)
	draw_rect(Rect2(head.x - 6.5 * k, head.y - 10.5 * k, 13 * k, 3.5 * k), INK)
	draw_rect(Rect2(head.x - 1 * k, head.y - 7 * k, 2 * k, 2 * k), GOLD)

func _draw_gull(g: Dictionary) -> void:
	var u := clampf(float(g["since"]) / HOP_S, 0.0, 1.0)
	var p := Vector2(_x(int(g["side"]), lerpf(float(g["from"]), float(g["dist"]), u)), GROUND - sin(u * PI) * 13.0)
	draw_rect(Rect2(p.x - 9, GROUND, 18, 2), Color(0, 0, 0, 0.3))
	var k := 1.45 if g["kind"] == "captain" else 1.0
	var head := _bird(p, -float(g["side"]), k, INK, GREY, 0.0 if g["frozen"] else 1.0)
	if g["kind"] == "captain":
		_hat(head + (Vector2(float(g["side"]) * 4.0 * k, 1.0) if g["frozen"] else Vector2.ZERO), k)      # beak up: the hat slides back

func _draw_pigeon(pg: Dictionary, tick: int) -> void:
	var dir := float(pg["dir"])
	var x: float = pg["x"]
	var p := Vector2(CX + signf(x) * minf(absf(x), 1.0) * 14.0 + x * HOP_PX, GROUND + 14 - absf(sin(tick * 0.2)) * 1.5)
	_bird(p, dir, 0.85, Color("#7C86A8"), Color("#59628A"), 1.0)
	draw_rect(Rect2(p.x - dir * 4 - 5, p.y - 6, 10, 7), PLANK_LINE)      # his briefcase
	draw_rect(Rect2(p.x - dir * 4 - 2, p.y - 8, 4, 2), GOLD)

func _draw_flying(b: Dictionary, tick: int) -> void:
	var age := tick - int(b["tick"])
	if age < 0 or age >= FLY_TICKS:
		return
	var u := float(age) / FLY_TICKS
	var side := float(b["side"])
	var p := Vector2(_x(int(b["side"]), float(b["dist"])) + side * u * 150.0, GROUND - 14.0 - u * 150.0)
	var k := 1.45 if b["kind"] == "captain" else 1.0
	var flap := 9.0 if (age / 4) % 2 == 0 else -6.0
	draw_line(p, p + Vector2(-12 * k, -flap * k), GREY, 3.0)
	draw_line(p, p + Vector2(12 * k, -flap * k), GREY, 3.0)
	draw_circle(p, 6.0 * k, INK)
	draw_circle(p + Vector2(side * 7, -2) * k, 4.0 * k, INK)
	draw_line(p + Vector2(side * 10, -2) * k, p + Vector2(side * 15, -1) * k, GOLD, 2.0)
	if b["kind"] == "captain":
		_hat(p + Vector2(side * 7, -2) * k, k)
	if b["fry"]:
		draw_line(p + Vector2(side * 14, -7) * k, p + Vector2(side * 14, 5) * k, GOLD, 3.0)

func _draw_jules(look: int, fries: int, since_stomp: int) -> void:
	var s := float(look)
	var p := Vector2(CX, GROUND)
	var up := 7.0 if since_stomp >= 0 and since_stomp < 4 else 0.0       # the foot, then the thump
	draw_rect(Rect2(p.x - 12, p.y, 24, 2), Color(0, 0, 0, 0.35))
	draw_rect(Rect2(p.x - s * 3 - 2.5, p.y - 16, 5, 16), NAVY)
	draw_rect(Rect2(p.x + s * 4 - 2.5, p.y - 16 - up, 5, 16), NAVY)
	draw_rect(Rect2(p.x + s * 5 - 4, p.y - 3 - up, 8, 3), INK)
	if since_stomp >= 4 and since_stomp < 16:
		draw_arc(p + Vector2(s * 6, 1), 6.0 + since_stomp * 1.6, PI, TAU, 16, Color(INK, 0.7), 1.5)
	draw_rect(Rect2(p.x - 7, p.y - 37, 14, 22), Color("#2F8F83"))        # the hoodie
	draw_circle(p + Vector2(s * 1, -44), 7.5, Color("#C98B62"))
	draw_circle(p + Vector2(s * 4.5, -45), 1.2, RAIL)
	draw_rect(Rect2(p.x - 7.5 + s, p.y - 53, 15, 6), CORAL)              # the cap, peak first
	draw_rect(Rect2(p.x + (6.0 if look > 0 else -15.0), p.y - 49, 9, 2.5), CORAL)
	# the tray, fries one by one
	var tray := p + Vector2(s * 12, -27)
	draw_line(p + Vector2(s * 3, -31), tray + Vector2(0, 3), Color("#2F8F83"), 5.0)
	for i in fries:
		var fx := tray.x - 6.0 + i * 3.0
		draw_line(Vector2(fx, tray.y + 2), Vector2(fx + (i - 2) * 0.7, tray.y - 8 - (i % 2) * 3), GOLD, 2.0)
	draw_colored_polygon(PackedVector2Array([tray + Vector2(-9, 0), tray + Vector2(9, 0), tray + Vector2(6, 8), tray + Vector2(-6, 8)]), INK)
	draw_rect(Rect2(tray.x - 7, tray.y + 3, 14, 2), CORAL)

func _draw_strip(f: Font, o: Dictionary) -> void:
	draw_rect(Rect2(0, 0, 480, 26), Color(0, 0, 0, 0.55))
	draw_string(f, Vector2(10, 18), TXT["title"], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, CORAL)
	var left := int(ceil(float(o["time_left"])))
	draw_string(f, Vector2(112, 18), TXT["time"] % [left / 60, left % 60], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, CORAL if left <= 10 else INK)
	draw_string(f, Vector2(0, 18), TXT["score"] % int(o["score"]), HORIZONTAL_ALIGNMENT_CENTER, 480, 14, INK)
	if int(o["mult"]) > 1:
		draw_string(f, Vector2(312, 18), TXT["mult"] % int(o["mult"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, GOLD)
	for i in int(sim.tuning["fries"]):
		draw_rect(Rect2(462 - i * 10, 6, 4, 15), GOLD if i < int(o["fries"]) else DIM)

func _draw_flashes(f: Font, tick: int) -> void:
	var y := 72.0
	for i in range(_flashes.size() - 1, -1, -1):
		var fl: Dictionary = _flashes[i]
		var age := tick - int(fl["tick"])
		if age < 0 or age >= FLASH_TICKS:
			continue
		draw_string_outline(f, Vector2(0, y), fl["text"], HORIZONTAL_ALIGNMENT_CENTER, 480, 16, 4, Color(0, 0, 0, 0.6 * (1.0 - float(age) / FLASH_TICKS)))
		draw_string(f, Vector2(0, y), fl["text"], HORIZONTAL_ALIGNMENT_CENTER, 480, 16, Color(fl["col"], 1.0 - float(age) / (FLASH_TICKS + 6)))
		y += 19.0

func _draw_end(f: Font, o: Dictionary) -> void:
	var bus: bool = o["ended"] == "bus"
	var n := int(o["fries"])
	var bonus := n * int(sim.tuning["fry_bonus"])
	draw_rect(Rect2(110, 92, 260, 84), Color(0, 0, 0, 0.8))
	draw_string(f, Vector2(110, 116), TXT["end_bus"] if bus else TXT["end_fries"], HORIZONTAL_ALIGNMENT_CENTER, 260, 16, GOLD if bus else CORAL)
	var line: String = TXT["end_none"] if n == 0 else (TXT["end_one"] % bonus if n == 1 else TXT["end_left"] % [n, bonus])
	draw_string(f, Vector2(110, 138), line, HORIZONTAL_ALIGNMENT_CENTER, 260, 12, INK)
	draw_string(f, Vector2(110, 162), TXT["end_score"] % [int(o["score"]), sim.tier()], HORIZONTAL_ALIGNMENT_CENTER, 260, 14, GOLD)
