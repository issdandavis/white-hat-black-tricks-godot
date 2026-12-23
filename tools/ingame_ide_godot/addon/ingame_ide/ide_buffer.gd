class_name IdeBuffer
extends RefCounted
## One open file: text, cursor, selection and undo/redo (MIT, original). Offsets are character indices.
## Typing and backspacing coalesce into one undo step until a newline, a pause in kind, or 40 characters.

const MAX_UNDO := 500
const COALESCE_MAX := 40

var path := ""
var text := ""
var cursor := 0
var anchor := -1          # selection anchor; -1 = no selection
var dirty := false
var version := 0
var _goal_col := -1
var _undo: Array = []
var _redo: Array = []


func _init(p := "", t := "") -> void:
	path = p
	text = t


# ---------- positions ----------
func line_count() -> int:
	return text.count("\n") + 1


func line_start(line: int) -> int:
	if line <= 0:
		return 0
	var pos := 0
	for _i in line:
		var n := text.find("\n", pos)
		if n < 0:
			return text.length()
		pos = n + 1
	return pos


func line_end(line: int) -> int:
	var s := line_start(line)
	var n := text.find("\n", s)
	return text.length() if n < 0 else n


func offset_to_lc(off: int) -> Vector2i:
	off = clampi(off, 0, text.length())
	var line := text.left(off).count("\n")
	var ls := text.rfind("\n", off - 1) + 1 if off > 0 else 0
	return Vector2i(line, off - ls)


func lc_to_offset(line: int, col: int) -> int:
	line = clampi(line, 0, line_count() - 1)
	var s := line_start(line)
	return s + clampi(col, 0, line_end(line) - s)


func get_cursor_lc() -> Vector2i:
	return offset_to_lc(cursor)


func has_selection() -> bool:
	return anchor >= 0 and anchor != cursor


func selection_range() -> Vector2i:
	if not has_selection():
		return Vector2i(cursor, cursor)
	return Vector2i(mini(anchor, cursor), maxi(anchor, cursor))


func selected_text() -> String:
	var r := selection_range()
	return text.substr(r.x, r.y - r.x)


# ---------- editing ----------
func replace(start: int, end: int, new_text: String, kind := "edit") -> void:
	start = clampi(start, 0, text.length())
	end = clampi(end, start, text.length())
	var removed := text.substr(start, end - start)
	if removed.is_empty() and new_text.is_empty():
		return
	var before := cursor
	text = text.left(start) + new_text + text.substr(end)
	cursor = start + new_text.length()
	anchor = -1
	_goal_col = -1
	dirty = true
	version += 1
	_redo.clear()
	var last: Dictionary = _undo.back() if not _undo.is_empty() else {}
	var can_merge: bool = not last.is_empty() and last["kind"] == kind and kind in ["type", "backspace"] \
		and new_text.find("\n") < 0 and str(last["inserted"]).length() + str(last["removed"]).length() < COALESCE_MAX
	if can_merge and kind == "type" and last["pos"] + str(last["inserted"]).length() == start and removed.is_empty():
		last["inserted"] = str(last["inserted"]) + new_text
		last["cur_after"] = cursor
		return
	if can_merge and kind == "backspace" and new_text.is_empty() and end == last["pos"]:
		last["removed"] = removed + str(last["removed"])
		last["pos"] = start
		last["cur_after"] = cursor
		return
	_undo.append({"pos": start, "removed": removed, "inserted": new_text, "cur_before": before, "cur_after": cursor, "kind": kind})
	if _undo.size() > MAX_UNDO:
		_undo.pop_front()


func break_coalescing() -> void:
	if not _undo.is_empty():
		_undo.back()["kind"] = "sealed"


func insert(s: String, kind := "type") -> void:
	var r := selection_range()
	replace(r.x, r.y, s, kind if r.x == r.y else "edit")


func backspace() -> void:
	if has_selection():
		var r := selection_range()
		replace(r.x, r.y, "", "edit")
	elif cursor > 0:
		replace(cursor - 1, cursor, "", "backspace")


func delete_forward() -> void:
	if has_selection():
		var r := selection_range()
		replace(r.x, r.y, "", "edit")
	elif cursor < text.length():
		replace(cursor, cursor + 1, "", "delete")


func set_text(t: String) -> void:
	replace(0, text.length(), t, "set")
	cursor = mini(cursor, text.length())


func can_undo() -> bool:
	return not _undo.is_empty()


func can_redo() -> bool:
	return not _redo.is_empty()


func undo() -> bool:
	if _undo.is_empty():
		return false
	var e: Dictionary = _undo.pop_back()
	var ins: String = e["inserted"]
	text = text.left(e["pos"]) + str(e["removed"]) + text.substr(int(e["pos"]) + ins.length())
	cursor = e["cur_before"]
	anchor = -1
	version += 1
	dirty = true
	e["kind"] = "sealed"
	_redo.append(e)
	return true


func redo() -> bool:
	if _redo.is_empty():
		return false
	var e: Dictionary = _redo.pop_back()
	var rem: String = e["removed"]
	text = text.left(e["pos"]) + str(e["inserted"]) + text.substr(int(e["pos"]) + rem.length())
	cursor = e["cur_after"]
	anchor = -1
	version += 1
	dirty = true
	_undo.append(e)
	return true


# ---------- movement ----------
func set_cursor_offset(off: int, select := false) -> void:
	off = clampi(off, 0, text.length())
	if select:
		if anchor < 0:
			anchor = cursor
	else:
		anchor = -1
	cursor = off
	break_coalescing()


func move(dir: String, select := false) -> void:
	var lc := get_cursor_lc()
	var target := cursor
	match dir:
		"left":
			target = cursor - 1
			if has_selection() and not select:
				target = selection_range().x
		"right":
			target = cursor + 1
			if has_selection() and not select:
				target = selection_range().y
		"up", "down", "page_up", "page_down":
			if _goal_col < 0:
				_goal_col = lc.y
			var step := {"up": -1, "down": 1, "page_up": -20, "page_down": 20}[dir] as int
			var goal := _goal_col
			var nl := lc.x + step
			if nl < 0:
				target = 0
			elif nl >= line_count():
				target = text.length()
			else:
				target = lc_to_offset(nl, goal)
			_set_keep_goal(target, select, goal)
			return
		"home":
			var ls := line_start(lc.x)
			var ind := ls
			while ind < text.length() and text[ind] in [" ", "\t"]:
				ind += 1
			target = ls if cursor == ind else ind      # smart home: indent first, then column 0
		"end":
			target = line_end(lc.x)
		"doc_start":
			target = 0
		"doc_end":
			target = text.length()
		"word_left":
			target = cursor
			while target > 0 and not _is_word(text.unicode_at(target - 1)):
				target -= 1
			while target > 0 and _is_word(text.unicode_at(target - 1)):
				target -= 1
		"word_right":
			target = cursor
			var n := text.length()
			while target < n and not _is_word(text.unicode_at(target)):
				target += 1
			while target < n and _is_word(text.unicode_at(target)):
				target += 1
	set_cursor_offset(target, select)


func _set_keep_goal(off: int, select: bool, goal: int) -> void:
	set_cursor_offset(off, select)
	_goal_col = goal


func select_all() -> void:
	anchor = 0
	cursor = text.length()


static func _is_word(c: int) -> bool:
	return (c >= 48 and c <= 57) or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c == 95


## The identifier fragment directly left of the cursor (for completion).
func word_before_cursor() -> String:
	var s := cursor
	while s > 0 and _is_word(text.unicode_at(s - 1)):
		s -= 1
	return text.substr(s, cursor - s)


func current_indent() -> String:
	var ls := line_start(get_cursor_lc().x)
	var e := ls
	while e < text.length() and text[e] in [" ", "\t"]:
		e += 1
	return text.substr(ls, e - ls)
