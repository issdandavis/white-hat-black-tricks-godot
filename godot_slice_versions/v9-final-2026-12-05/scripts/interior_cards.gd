class_name InteriorCards
extends RefCounted
## v7 follow-up (c): Graphy 2's painted shop-window interiors (art-work/city/interiors) hang in
## shop windows instead of the flat lit pane. One ShaderMaterial per card, shared by every shop
## (interior_card.gdshader: unshaded, edge falloff, a small parallax shift as you walk past).
## Off with PropKit.allowed() == false (web, low quality, --no-props): those keep the old pane.

static var _mats := {}

## Which painted room fits which shop name. "" = no card (keep the pane).
static func key_for(label: String) -> String:
	var l := label.to_upper()
	if l == "":
		return ""
	if l.contains("LAUNDR"):
		return "laundromat"
	if l.contains("NOODLE") or l.contains("PHO"):
		return "noodle"
	if l.contains("ARCADE"):
		return "arcade"
	# v9: Old Mill Square cards (Graphy 2, Dec 5)
	if l.contains("LYRIC"):
		return "lyric"
	if l.contains("VAPE") or l.contains("VIDEO"):
		return "video"
	if l.contains("DINER"):
		return "diner"
	if l.contains("SPINS") or l.contains("RECORDS"):
		return "spins"
	if l.contains("LIBRARY"):
		return "library"
	if l.contains("BAKERY"):
		return "bakery"
	for w in ["TEA", "BAKERY", "DINER", "DELI", "ICE CREAM", "MUG", "CAFE", "COFFEE"]:
		if l.contains(w):
			return "cafe"
	return ""

static func material_for(key: String) -> ShaderMaterial:
	if _mats.has(key):
		return _mats[key]
	var tex_path := "res://assets/interiors/interior_%s_1024x512.png" % key
	var sh_path := "res://shaders/interior_card.gdshader"
	if not ResourceLoader.exists(tex_path) or not ResourceLoader.exists(sh_path):
		return null
	var m := ShaderMaterial.new()
	m.shader = load(sh_path)
	m.set_shader_parameter("card", load(tex_path))
	m.set_shader_parameter("parallax", 0.06)
	m.set_shader_parameter("edge_dark", 0.5)
	if key == "arcade":
		m.set_shader_parameter("flicker_amount", 0.06)
	elif key == "laundromat":
		m.set_shader_parameter("flicker_amount", 0.03)
	_mats[key] = m
	set_time(float(_minute))
	return m

static var _minute := 12 * 60

## Dim at midday (the room is lit from inside, the street is brighter), full at night.
static func set_time(minute: float) -> void:
	_minute = int(minute)
	var h := fmod(minute / 60.0, 24.0)
	var night := 1.0
	if h > 7.0 and h < 17.0:
		night = 0.0
	elif h >= 17.0 and h <= 19.5:
		night = (h - 17.0) / 2.5
	elif h >= 5.0 and h <= 7.0:
		night = 1.0 - (h - 5.0) / 2.0
	for k in _mats:
		(_mats[k] as ShaderMaterial).set_shader_parameter("brightness", lerpf(0.55, 1.15, night))

## Quads over the glass of a shop front, in the holder's local space. pane = [centre, width, height].
static func hang(holder: Node3D, key: String, pane: Array) -> void:
	var m := material_for(key)
	if m == null:
		return
	var c: Vector3 = pane[0]
	var w: float = pane[1]
	var h: float = pane[2]
	var n := maxi(1, int(round(w / (h * 2.0))))
	var seg := w / n
	for i in n:
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(seg - 0.04, h)
		mi.mesh = q
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.position = c + Vector3(-w * 0.5 + (i + 0.5) * seg, 0, 0)
		mi.visibility_range_end = 140.0
		mi.visibility_range_end_margin = 10.0
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		holder.add_child(mi)
