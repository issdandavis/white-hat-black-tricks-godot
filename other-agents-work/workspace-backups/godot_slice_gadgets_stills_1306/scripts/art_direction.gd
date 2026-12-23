class_name ArtDirection
extends RefCounted
## v6 art direction (see docs/art_direction.md). One place for the look:
## the palette, the time-of-day lighting moods, the storybook colour grade,
## and the real-world scale + physics spec the town is checked against.
## Original code; nothing here is copied from another game.
##
## Target: "storybook realism" - real-world proportions, real light and real
## materials, but warmer, cleaner, slightly exaggerated shapes and colour, the
## way a Fable-style fairytale town reads (warm sun, cool shade, lush greens,
## big soft clouds), mixed with our Bully / Mirror's Edge / Skate street rules.

# ------------------------------------------------------------------ palette
# Bases stay quiet, accents stay loud. Hex in sRGB.
const PAL := {
	"route_coral": Color("#FF3D6B"),     # rideable / climbable edges only
	"route_gold": Color("#FFCC40"),      # ends, hero trim
	"neon_pink": Color("#FF40BF"),
	"neon_cyan": Color("#33F2FF"),
	"concrete": Color("#EFEDE8"),        # warm white trim (was a cooler #F2F2F7)
	"concrete_2": Color("#D9D6CF"),
	"roof": Color("#C9C6C2"),
	"asphalt": Color("#47474D"),
	"sidewalk": Color("#C9C5BE"),
	"grass": Color("#668F55"),           # lush storybook green, a touch warmer than #6B9A6E
	"grass_dry": Color("#9AA867"),
	"leaf_a": Color("#3F7A3A"),
	"leaf_b": Color("#5E9443"),
	"leaf_c": Color("#2F5E3F"),
	"bark": Color("#5A4636"),
	"brick": Color("#A65A46"),
	"siding": Color("#E8DFCF"),
	"plaster": Color("#E6D9C3"),
	"metal": Color("#8E979F"),
	"glass": Color("#4C70AD"),
	"window_glow": Color("#FFA45A"),   # Dec 5: amber (Graphy 2 #21)
	"trim_dark": Color("#3A3048"),
}

## Wall material tints per surface kind (multiplied over the generated texture).
const WALL_TINT := {
	"brick": Color(1.0, 0.78, 0.68),     # warm red-brown, not candy red
	"siding": Color(1.0, 0.97, 0.9),     # painted wood, creamy
	"metal": Color(0.9, 0.94, 0.98),     # cool ribbed metal (Yards)
	"concrete": Color(0.97, 0.95, 0.92),
	"plaster": Color(1.0, 0.95, 0.88),   # sun-warmed render
}
const WALL_ROUGH := {"brick": 1.05, "siding": 0.85, "metal": 0.65, "concrete": 0.95, "plaster": 0.95}

# ------------------------------------------------------------------ moods
## Lighting keyframes by game-clock hour. DayNight blends between them.
## sun/ambient/fog colours, sun + ambient energy, sky top/horizon,
## exposure, saturation, contrast, height-fog density, cloud warmth (0..1).
const MOODS := [
	# hour, sun, sun_e, top, horizon, ambient, amb_e, fog, fog_h, exposure, sat, contrast, warm
	[0.0, Color(0.62, 0.68, 1.0), 0.16, Color(0.035, 0.045, 0.13), Color(0.17, 0.16, 0.31), Color(0.30, 0.33, 0.52), 0.78, Color(0.17, 0.19, 0.31), 0.008, 1.12, 1.12, 1.03, 0.0],
	[4.6, Color(0.62, 0.68, 1.0), 0.16, Color(0.04, 0.05, 0.15), Color(0.2, 0.18, 0.34), Color(0.30, 0.33, 0.52), 0.78, Color(0.18, 0.2, 0.33), 0.009, 1.12, 1.12, 1.03, 0.0],
	[6.0, Color(1.0, 0.6, 0.48), 0.55, Color(0.30, 0.40, 0.70), Color(1.0, 0.68, 0.58), Color(0.56, 0.55, 0.72), 0.62, Color(0.96, 0.74, 0.68), 0.012, 1.05, 1.03, 1.05, 1.0],
	[7.3, Color(1.0, 0.84, 0.66), 1.25, Color(0.24, 0.48, 0.92), Color(0.86, 0.84, 0.86), Color(0.68, 0.74, 0.92), 0.56, Color(0.86, 0.86, 0.92), 0.006, 1.0, 1.04, 1.07, 0.65],
	[9.5, Color(1.0, 0.93, 0.82), 1.5, Color(0.2, 0.5, 0.98), Color(0.68, 0.86, 1.0), Color(0.76, 0.84, 1.0), 0.52, Color(0.8, 0.88, 0.99), 0.004, 1.0, 1.04, 1.08, 0.3],
	[13.0, Color(1.0, 0.97, 0.9), 1.6, Color(0.19, 0.5, 1.0), Color(0.66, 0.87, 1.0), Color(0.8, 0.87, 1.0), 0.5, Color(0.78, 0.87, 0.99), 0.003, 1.0, 1.03, 1.08, 0.15],
	[16.5, Color(1.0, 0.93, 0.8), 1.55, Color(0.2, 0.48, 0.96), Color(0.74, 0.87, 0.98), Color(0.78, 0.84, 0.96), 0.52, Color(0.82, 0.87, 0.96), 0.004, 1.0, 1.05, 1.08, 0.35],
	[19.4, Color("#FFB366"), 1.9, Color(0.28, 0.5, 0.9), Color(1.0, 0.84, 0.62), Color(0.64, 0.64, 0.92), 0.58, Color(1.0, 0.84, 0.66), 0.005, 0.95, 1.10, 1.1, 0.85],   # looks pass §1B
	[20.6, Color("#FF8F5C"), 0.8, Color("#384C99"), Color("#FF9E75"), Color("#8F8ADB"), 0.62, Color("#F5AD8A"), 0.007, 1.03, 1.10, 1.06, 1.0],   # looks pass §1B
	[21.7, Color(0.56, 0.6, 1.0), 0.22, Color(0.07, 0.09, 0.26), Color(0.32, 0.25, 0.5), Color(0.38, 0.4, 0.62), 0.72, Color(0.3, 0.28, 0.48), 0.01, 1.08, 1.1, 1.04, 0.2],
	[23.0, Color(0.62, 0.68, 1.0), 0.16, Color(0.04, 0.05, 0.14), Color(0.18, 0.16, 0.32), Color(0.30, 0.33, 0.52), 0.78, Color(0.17, 0.19, 0.31), 0.008, 1.12, 1.12, 1.03, 0.0],
]

static func mood(hour: float) -> Dictionary:
	# MOODS starts at 0:00; after the last key we blend back to it at 24:00
	var h := fposmod(hour, 24.0)
	var i := MOODS.size() - 1
	while i > 0 and float(MOODS[i][0]) > h:
		i -= 1
	var a: Array = MOODS[i]
	var b: Array = MOODS[(i + 1) % MOODS.size()]
	var ha: float = a[0]
	var hb: float = b[0] if i + 1 < MOODS.size() else 24.0
	var t := clampf((h - ha) / maxf(hb - ha, 0.001), 0.0, 1.0)
	t = t * t * (3.0 - 2.0 * t)     # smooth, no visible "steps" between moods
	return {
		"sun": (a[1] as Color).lerp(b[1], t), "sun_e": lerpf(a[2], b[2], t),
		"top": (a[3] as Color).lerp(b[3], t), "horizon": (a[4] as Color).lerp(b[4], t),
		"ambient": (a[5] as Color).lerp(b[5], t), "amb_e": lerpf(a[6], b[6], t),
		"fog": (a[7] as Color).lerp(b[7], t), "fog_h": lerpf(a[8], b[8], t),
		"exposure": lerpf(a[9], b[9], t), "sat": lerpf(a[10], b[10], t),
		"contrast": lerpf(a[11], b[11], t), "warm": lerpf(a[12], b[12], t),
	}

# ------------------------------------------------------------------ grade
## Storybook colour grade as a 3D lookup table (17^3), built in code:
## cool teal-blue in the shadows, warm cream in the highlights, gentle
## vibrance (dull colours gain more than already-bright ones), and a soft
## toe so shadows never go muddy-black. Applied after tonemapping.
static var _lut: ImageTexture3D
static func grade_lut() -> ImageTexture3D:
	if _lut:
		return _lut
	var n := 17
	var imgs: Array[Image] = []
	for zb in n:
		var img := Image.create(n, n, false, Image.FORMAT_RGB8)
		for yg in n:
			for xr in n:
				var c := Color(float(xr) / (n - 1), float(yg) / (n - 1), float(zb) / (n - 1))
				img.set_pixel(xr, yg, grade(c))
		imgs.append(img)
	_lut = ImageTexture3D.new()
	_lut.create(Image.FORMAT_RGB8, n, n, n, false, imgs)
	return _lut

static func grade(c: Color) -> Color:
	var l := c.get_luminance()
	var sh := pow(1.0 - l, 2.2)          # weight in the shadows
	var hi := pow(l, 2.0)                # weight in the highlights
	var o := Color(c.r, c.g, c.b)
	# split toning
	o.r += -0.018 * sh + 0.035 * hi
	o.g += 0.006 * sh + 0.018 * hi
	o.b += 0.03 * sh - 0.02 * hi
	# vibrance
	var mx := maxf(o.r, maxf(o.g, o.b))
	var mn := minf(o.r, minf(o.g, o.b))
	var sat := mx - mn
	var boost := 0.16 * (1.0 - sat)
	var g := o.get_luminance()
	o = Color(g, g, g).lerp(o, 1.0 + boost)
	# soft lifted toe (storybook shadows keep colour)
	o.r = o.r + 0.02 * (1.0 - o.r) * sh
	o.g = o.g + 0.02 * (1.0 - o.g) * sh
	o.b = o.b + 0.028 * (1.0 - o.b) * sh
	# looks pass §1D: the storybook grade at 50% strength (realism)
	o = c.lerp(o, 0.5)
	return Color(clampf(o.r, 0, 1), clampf(o.g, 0, 1), clampf(o.b, 0, 1))

# ------------------------------------------------------------------ scale + physics spec
## Real-world numbers (metres, kg, m/s). tools/scale_audit.py checks the town
## against these; player.gd uses the physics block.
const SCALE := {
	"player_height": 1.80, "npc_height_min": 1.55, "npc_height_max": 1.92,
	"door_height": [2.03, 2.45],         # house door 2.03, shop door with frame up to 2.45
	"door_width": [0.8, 1.3],
	"storey_residential": [2.8, 3.3], "storey_commercial": [3.5, 5.0],
	"lane_width": [3.0, 3.7], "street_width": [5.5, 12.0],   # 5.5-6 m = a residential court
	"sidewalk_width": [1.8, 4.0], "curb_height": [0.10, 0.18],
	"stair_riser": [0.15, 0.19], "stair_riser_target": 0.17, "stair_tread": [0.28, 0.6],
	"handrail_height": [0.86, 1.1], "skate_rail_height": [0.25, 0.75], "track_rail_height": [0.14, 0.22],
	"bench_seat": [0.42, 0.48], "street_lamp": [4.0, 9.0],
	"street_tree": [5.0, 12.0], "tree_clearance": 2.4,   # canopy bottom above the sidewalk
	"car_length": [3.8, 5.2], "car_height": [1.4, 1.9], "bike_wheel_radius": [0.3, 0.36],
	"road_grade_max": 0.2,
}
const PHYS := {
	"gravity": 9.81,
	"walk": 2.4,        # brisk student walk (real 1.3-1.5; games run ~1.5x so a 0.5 km town still feels quick)
	"run": 6.5,         # a real run / slow sprint
	"accel": 14.0,      # m/s^2 to reach speed on foot (was 30 = instant)
	"decel": 18.0,
	"fall_gravity_mul": 1.3,   # come down a bit faster than you go up = weight
	"board_mass": 3.4,  # a complete skateboard is about 3-4 kg
	"board_friction": 0.7, "board_bounce": 0.12,
	# prop masses for future physics props (kg)
	"masses": {"trash_can": 12.0, "traffic_cone": 3.0, "bin_bag": 6.0, "cafe_chair": 4.5, "bike": 13.0,
		"skateboard": 3.4, "basketball": 0.62, "pallet": 22.0, "dumpster": 300.0, "car": 1400.0},
}
