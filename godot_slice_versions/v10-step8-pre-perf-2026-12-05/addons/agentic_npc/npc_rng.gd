extends RefCounted
## Portable xorshift32 + FNV-1a, bit-for-bit identical to agentic_npc/rng.py
## (so the in-engine brain and the Python dev brain make the same choices).

const MASK := 0xFFFFFFFF
var state: int = 0x9E3779B9

static func fnv1a32(text: String) -> int:
	var h: int = 0x811C9DC5
	for b in text.to_utf8_buffer():
		h = h ^ b
		h = (h * 0x01000193) & MASK
	return h

## Same stream naming as Python XorShift32.for_stream(seed, *parts): "seed:part1:part2".
func seed_stream(seed: int, parts: Array) -> void:
	var s := str(seed)
	for p in parts:
		s += ":" + str(p)
	set_seed(fnv1a32(s))

func set_seed(s: int) -> void:
	state = s & MASK
	if state == 0:
		state = 0x9E3779B9

func next_u32() -> int:
	var x := state
	x = x ^ ((x << 13) & MASK)
	x = x ^ (x >> 17)
	x = x ^ ((x << 5) & MASK)
	state = x & MASK
	return state

func next_float() -> float:
	return float(next_u32()) / 4294967296.0

func choice_index(n: int) -> int:
	return next_u32() % n
