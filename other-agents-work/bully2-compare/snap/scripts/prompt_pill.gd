class_name PromptPill
extends PanelContainer
## Dec 9 controls (priority 2): the interact prompt as Graphy 2's pill (UI_CONTROLS_SPEC section 4): device glyph, a small
## action icon, the verb line, plate + accent per action type. Fed from the same text the old hint label showed
## ("[E] talk to Mara"; on a pad "[X] ..." after InputConfig.prompt()), so game code, the agent bridge and tests that read
## main.hud_hint.text are unchanged. If the glyph or the "[key]" prefix is not found, update() returns false and the plain
## label stays visible (graceful text fallback). Sizes are the spec's 1080 reference x 0.667 (stretch base is 1280x720).
## Not done yet: world-space anchoring, far diamonds, hold ring, locked state, fade/rise motion (see docs/controls_status.md).

const PLATE := Color("#2B2A33")
const DIVE_PLATE := Color("#0B2E36")
const PAPER := Color("#F4EFE6")
const INK := Color("#1C1B1A")
const ACCENT := {"talk": Color("#FFCC40"), "use": Color("#5CC4B4"), "pickup": Color("#C4844A"), "sit": Color("#7FA8C9"),
	"door": Color("#FFA45A"), "dive": Color("#3EE0C4")}
const ICON := {"talk": "icon_bubble", "use": "icon_cog", "pickup": "icon_grab", "sit": "icon_chair", "door": "icon_door", "dive": "icon_diamond"}
const GLYPH_H := 30.0       # spec 44 px @1080
const ICON_H := 19.0        # spec 28 px @1080
const PRESS_S := 0.08       # spec: pressed state lasts 80 ms
const WORDS := {"dive": ["log out", "dive", "lie back in rig"], "talk": ["talk", "order from", "hang out"],
	"sit": ["sit ", "get up", "take your seat", "couch"], "pickup": ["pick up", "grab", "put ", "give ", "sell ", "drop the"],
	"door": ["go into", "leave the", "hop on", "get off", "ride the", "go in", "go out", "request the next stop"]}

var kind := ""                  # current action type (talk/use/...)
var shown_text := ""
var shown_glyph := ""
var _glyph: TextureRect
var _icon: TextureRect
var _label: Label
var _press_t := 0.0
var _key := ""
static var _tint_shader: Shader     # the icon PNGs are ink-coloured (single colour): this shader paints them in the accent

func _init() -> void:
	name = "PromptPill"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	anchor_left = 0.5
	anchor_right = 0.5
	anchor_top = 1.0
	anchor_bottom = 1.0
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	offset_bottom = -30
	visible = false
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	_glyph = _tex(row)
	_icon = _tex(row)
	if _tint_shader == null:
		_tint_shader = Shader.new()
		_tint_shader.code = "shader_type canvas_item;\nuniform vec4 tint : source_color = vec4(1.0);\nvoid fragment() { COLOR = vec4(tint.rgb, texture(TEXTURE, UV).a * tint.a); }"
	var mat := ShaderMaterial.new()
	mat.shader = _tint_shader
	_icon.material = mat
	_label = Label.new()
	_label.add_theme_font_size_override("font_size", 19)
	_label.add_theme_color_override("font_color", PAPER)
	_label.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.05, 0.6))
	_label.add_theme_constant_override("outline_size", 2)
	_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(_label)

func _tex(parent: Node) -> TextureRect:
	var t := TextureRect.new()
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(t)
	return t

## Spec section 4.1 type from the verb text.
static func kind_of(text: String) -> String:
	var t := text.to_lower()
	for k in ["dive", "talk", "sit", "pickup", "door"]:
		for w in WORDS[k]:
			if t.contains(w):
				return k
	return "use"

## "[E] talk to Mara" -> ["E", "talk to Mara"]; ["", text] when there is no leading [key].
static func split_hint(text: String) -> Array:
	if text.begins_with("["):
		var e := text.find("]")
		if e > 1 and e <= 8:
			return [text.substr(1, e - 1), text.substr(e + 1).strip_edges()]
	return ["", text]

func _style(k: String, pressed: bool) -> StyleBoxFlat:
	var acc: Color = ACCENT[k]
	var sb := StyleBoxFlat.new()
	var plate: Color = DIVE_PLATE if k == "dive" else PLATE
	sb.bg_color = acc if pressed else Color(plate, 0.94)
	sb.set_corner_radius_all(20)
	sb.set_border_width_all(2)
	sb.border_color = Color(acc, 150.0 / 255.0)
	sb.content_margin_left = 6
	sb.content_margin_right = 16
	sb.content_margin_top = 4
	sb.content_margin_bottom = 4
	sb.shadow_color = Color(0, 0, 0, 130.0 / 255.0)
	sb.shadow_size = 6
	sb.shadow_offset = Vector2(0, 3)
	return sb

func _set_glyph(rect: TextureRect, tex: Texture2D, h: float) -> void:
	rect.texture = tex
	rect.custom_minimum_size = Vector2(tex.get_width() * h / maxf(tex.get_height(), 1.0), h) if tex else Vector2.ZERO
	rect.visible = tex != null

## Show/refresh the pill for `hint` (the hud_hint text) on `device` ("kbm"/"pad"). Returns false = use the plain label.
func update(hint: String, device: String, delta: float) -> bool:
	_press_t = maxf(0.0, _press_t - delta)
	var parts := split_hint(hint)
	var tex: Texture2D = GlyphDB.for_label(str(parts[0]), device) if str(parts[0]) != "" else null
	if tex == null or str(parts[1]) == "":
		visible = false
		return false
	if Input.is_action_just_pressed("interact"):
		_press_t = PRESS_S
	var key := "%s|%s|%s|%s" % [hint, device, GlyphDB.style(), _press_t > 0.0]
	if key != _key:
		_key = key
		shown_text = str(parts[1])
		shown_glyph = GlyphDB.name_for_label(str(parts[0]), device)
		kind = kind_of(shown_text)
		var pressed := _press_t > 0.0
		add_theme_stylebox_override("panel", _style(kind, pressed))
		_set_glyph(_glyph, tex, GLYPH_H)
		_set_glyph(_icon, GlyphDB.texture(ICON[kind]), ICON_H)
		(_icon.material as ShaderMaterial).set_shader_parameter("tint", INK if pressed else ACCENT[kind])
		_label.text = shown_text
		_label.add_theme_color_override("font_color", INK if pressed else PAPER)
	visible = true
	return true
