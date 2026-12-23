class_name IdeTheme
extends RefCounted
## Dark editor theme with warm gold + teal holographic accents (MIT, original; colours only, no art assets).
## Font: IBM Plex Mono (SIL OFL 1.1, fonts/OFL.txt) when present, else Godot's default font.

const BG := Color(0.035, 0.045, 0.06, 1.0)
const PANEL := Color(0.055, 0.07, 0.09, 1.0)
const HOLO_BG := Color(0.02, 0.09, 0.10, 0.78)
const GOLD := Color(0.95, 0.72, 0.29)
const TEAL := Color(0.25, 0.82, 0.79)
const TEXT := Color(0.85, 0.88, 0.92)
const DIM := Color(0.45, 0.52, 0.58)
const KEYWORD := Color(0.95, 0.72, 0.29)
const BUILTIN := Color(0.36, 0.86, 0.84)
const STRING := Color(0.56, 0.84, 0.6)
const NUMBER := Color(0.97, 0.55, 0.42)
const COMMENT := Color(0.42, 0.5, 0.56)
const ERROR := Color(1.0, 0.42, 0.42)
const FONT_PATH := "res://addons/ingame_ide/fonts/IBMPlexMono-Regular.ttf"

static var _font: Font = null


static func font() -> Font:
	if _font == null:
		if ResourceLoader.exists(FONT_PATH):
			_font = load(FONT_PATH)
		else:
			_font = ThemeDB.fallback_font
	return _font


static func box(bg: Color, border: Color, width := 1, radius := 6, margin := 8) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(width)
	sb.set_corner_radius_all(radius)
	sb.set_content_margin_all(margin)
	return sb


static func make_theme(holo := false, font_size := 18) -> Theme:
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = font_size
	var bg := HOLO_BG if holo else PANEL
	t.set_stylebox("panel", "PanelContainer", box(bg, TEAL if holo else Color(GOLD, 0.35), 2 if holo else 1, 10, 8))
	t.set_stylebox("panel", "Panel", box(bg, Color(TEAL, 0.5), 1, 8, 4))
	for state in ["normal", "hover", "pressed", "focus", "disabled"]:
		var c := Color(0.08, 0.11, 0.13)
		var b := Color(TEAL, 0.6)
		match state:
			"hover": c = Color(0.1, 0.18, 0.19); b = TEAL
			"pressed": c = Color(GOLD, 0.35); b = GOLD
			"focus": c = Color(0, 0, 0, 0); b = GOLD
			"disabled": c = Color(0.06, 0.07, 0.08); b = Color(DIM, 0.4)
		t.set_stylebox(state, "Button", box(c, b, 1, 6, 6))
	t.set_color("font_color", "Button", TEXT)
	t.set_color("font_hover_color", "Button", GOLD)
	t.set_color("font_pressed_color", "Button", Color.WHITE)
	t.set_color("font_color", "Label", TEXT)
	t.set_stylebox("normal", "CodeEdit", box(BG, Color(0, 0, 0, 0), 0, 4, 6))
	t.set_stylebox("focus", "CodeEdit", box(BG, Color(GOLD, 0.5), 1, 4, 6))
	t.set_stylebox("read_only", "CodeEdit", box(BG, Color(0, 0, 0, 0), 0, 4, 6))
	t.set_color("font_color", "CodeEdit", TEXT)
	t.set_color("background_color", "CodeEdit", BG)
	t.set_color("caret_color", "CodeEdit", GOLD)
	t.set_color("selection_color", "CodeEdit", Color(TEAL, 0.28))
	t.set_color("current_line_color", "CodeEdit", Color(1, 1, 1, 0.04))
	t.set_color("line_number_color", "CodeEdit", Color(DIM, 0.8))
	t.set_constant("caret_width", "CodeEdit", 2)
	t.set_stylebox("panel", "Tree", box(Color(BG, 0.9) if not holo else Color(0, 0, 0, 0), Color(0, 0, 0, 0), 0, 4, 4))
	t.set_color("font_color", "Tree", TEXT)
	t.set_color("font_selected_color", "Tree", GOLD)
	t.set_stylebox("selected", "Tree", box(Color(TEAL, 0.2), Color(0, 0, 0, 0), 0, 4, 2))
	t.set_stylebox("selected_focus", "Tree", box(Color(TEAL, 0.3), Color(GOLD, 0.5), 1, 4, 2))
	t.set_stylebox("normal", "RichTextLabel", box(Color(0.02, 0.03, 0.04, 0.95) if not holo else Color(0, 0, 0, 0), Color(0, 0, 0, 0), 0, 4, 6))
	t.set_color("default_color", "RichTextLabel", TEXT)
	return t


static func highlighter() -> CodeHighlighter:
	var h := CodeHighlighter.new()
	h.number_color = NUMBER
	h.symbol_color = Color(0.7, 0.76, 0.82)
	h.function_color = BUILTIN
	h.member_variable_color = TEXT
	for k in HarborScript.KEYWORDS:
		h.add_keyword_color(k, KEYWORD)
	for k in ["def", "import", "from", "class", "elif", "None", "True", "False", "pass", "lambda", "try", "except"]:
		h.add_keyword_color(k, KEYWORD)
	for k in HarborScript.BUILTINS:
		h.add_keyword_color(k, BUILTIN)
	h.add_color_region("#", "", COMMENT, true)
	h.add_color_region("\"", "\"", STRING)
	h.add_color_region("'", "'", STRING)
	return h
