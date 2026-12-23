extends RefCounted
## Parry Pulse bot ladder (spec 3.5). Lab only: never copied into the game. Every bot is seeded.
## Bots read only observe() (what an action model gets) and return held-button inputs.
##   random    presses a random button ~3% of ticks
##   spammer   mashes PARRY at 10 Hz (exploit probe), taps ATTACK when the core is open
##   naive     reacts 400 ms after every tell starts, always PARRY, light counters only
##   humanish  reaction N(230, 40) ms, timing error N(0, 45) ms, 3% lapses, 4% wrong button, heavy counters
##   pro       reaction N(160, 25) ms, timing error N(0, 22) ms, 1% lapses
##   oracle    zero latency, perfect timing, heavy counter on every opening
## The reaction numbers are [O] assumptions until Issac's real play logs replace them.

const KINDS := ["random", "spammer", "naive", "humanish", "pro", "oracle"]
const DT := 1.0 / 60.0

var kind := "oracle"
var rng := RandomNumberGenerator.new()
var _seen_idx := -1
var _press_at := -1.0        # sim seconds to press
var _press_btn := ""
var _hold_until := -1.0      # keep the button down until this time
var _hold_btn := ""
var _atk_from := INF
var _atk_until := -1.0
var _stun_seen := false

func setup(k: String, s: int) -> RefCounted:
	kind = k
	rng.seed = hash("bot:%s:%d" % [k, s])
	return self

func _gauss(mu: float, sd: float) -> float:
	return rng.randfn(mu, sd)

func act(o: Dictionary) -> Dictionary:
	var t := float(o["t"])
	var inp := {"parry": false, "dodge": false, "attack": false}
	match kind:
		"random":
			if rng.randf() < 0.03:
				inp[["parry", "dodge", "attack"][rng.randi_range(0, 2)]] = true
			return inp
		"spammer":
			inp["parry"] = int(round(t * 60.0)) % 6 < 3
			inp["attack"] = float(o["stun_left"]) > 0.0 and int(round(t * 60.0)) % 6 >= 3
			return inp
	# --- reacting bots: plan one press per tell
	if o["phase"] == "tell" and int(o["index"]) != _seen_idx:
		_seen_idx = int(o["index"])
		var strike := t + float(o["time_to_strike"])
		var tell_start := t   # the tell is visible from its first tick
		var btn := "dodge" if o["kind"] == "ring" else "parry"
		var rt := 0.0
		var target := strike - 0.05
		match kind:
			"naive":
				btn = "parry"
				target = tell_start + 0.400
				rt = 0.0
			"humanish":
				rt = maxf(0.12, _gauss(0.230, 0.040))
				target = strike - 0.07 + _gauss(0.0, 0.045)
				if rng.randf() < 0.04:
					btn = "dodge" if btn == "parry" else "parry"
				if rng.randf() < 0.03:
					btn = ""
			"pro":
				rt = maxf(0.10, _gauss(0.160, 0.025))
				target = strike - 0.06 + _gauss(0.0, 0.022)
				if rng.randf() < 0.01:
					btn = ""
			"oracle":
				target = strike - (0.10 if btn == "dodge" else 0.05)
		_press_at = maxf(tell_start + rt, target)
		_press_btn = btn
	if _press_btn != "" and t >= _press_at - 1e-9:
		_hold_btn = _press_btn
		_hold_until = t + 0.08
		_press_btn = ""
	if _hold_btn != "" and t <= _hold_until:
		inp[_hold_btn] = true
	elif t > _hold_until:
		_hold_btn = ""
	# --- counters while the core is staggered: heavy (hold, release) if there is time, else a light tap
	var stun := float(o["stun_left"])
	if stun > 0.0 and not _stun_seen:
		_stun_seen = true
		var rt2 := 0.0 if kind == "oracle" else (0.15 if kind == "pro" else 0.22)
		var heavy := kind in ["oracle", "pro", "humanish"] and stun - rt2 > 0.45
		_atk_from = t + rt2
		_atk_until = _atk_from + (0.42 if heavy else 0.05)
	if stun <= 0.0:
		_stun_seen = false
	if t >= _atk_from - 1e-9 and t < _atk_until:
		inp["attack"] = true
	elif t >= _atk_until:
		_atk_from = INF
	return inp
