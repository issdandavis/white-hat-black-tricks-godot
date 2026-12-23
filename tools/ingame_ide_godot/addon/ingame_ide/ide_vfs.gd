class_name IdeVfs
extends RefCounted
## In-game virtual filesystem (MIT, original). Paths look like "/home/jules/hello.harbor".
## It never maps onto the real OS: "..", "~", "res://", "user://", drive letters, backslashes and NUL are rejected,
## and the only thing written to disk is one JSON file under user://.

signal changed(path: String, kind: String)   # kind: "write" | "delete"

const MAX_FILES := 512
const MAX_FILE_BYTES := 256 * 1024
const MAX_PATH := 160
const MAX_SEGMENT := 64

var files := {}          # normalized path -> String
var read_only := {}      # normalized path -> true
var save_path := "user://ingame_ide/vfs.json"


## Returns the normalized absolute path, or "" when the path is not allowed.
static func normalize(path: String) -> String:
	if path.is_empty() or path.length() > MAX_PATH:
		return ""
	if path.find("\\") >= 0 or path.find(":") >= 0:
		return ""
	var parts: Array[String] = []
	for seg in path.split("/", false):
		if seg == ".":
			continue
		if not _segment_ok(seg):
			return ""
		parts.append(seg)
	if parts.is_empty():
		return ""
	return "/" + "/".join(parts)


static func _segment_ok(seg: String) -> bool:
	if seg.is_empty() or seg.length() > MAX_SEGMENT or seg.begins_with(".") or seg.begins_with("~"):
		return false
	for i in seg.length():
		var c := seg.unicode_at(i)
		var ok := (c >= 48 and c <= 57) or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c == 45 or c == 46 or c == 95
		if not ok:
			return false
	return true


static func _err(code: String, detail := "") -> Dictionary:
	return {"ok": false, "error": code, "detail": detail}


func exists(path: String) -> bool:
	return files.has(normalize(path))


func read(path: String) -> Dictionary:
	var p := normalize(path)
	if p.is_empty():
		return _err("bad_path", "path not allowed: %s" % path.left(80))
	if not files.has(p):
		return _err("not_found", p)
	return {"ok": true, "path": p, "text": files[p]}


func write(path: String, text: String, force := false) -> Dictionary:
	var p := normalize(path)
	if p.is_empty():
		return _err("bad_path", "path not allowed: %s" % path.left(80))
	if read_only.has(p) and not force:
		return _err("read_only", p)
	if text.to_utf8_buffer().size() > MAX_FILE_BYTES:
		return _err("too_big", "max %d bytes" % MAX_FILE_BYTES)
	if not files.has(p):
		if files.size() >= MAX_FILES:
			return _err("too_many_files", "max %d files" % MAX_FILES)
		for other in files:          # a file can't also be a folder
			if str(other).begins_with(p + "/") or p.begins_with(str(other) + "/"):
				return _err("bad_path", "file/folder clash: %s" % p)
	files[p] = text
	changed.emit(p, "write")
	return {"ok": true, "path": p, "bytes": text.to_utf8_buffer().size()}


func delete(path: String) -> Dictionary:
	var p := normalize(path)
	if p.is_empty() or not files.has(p):
		return _err("not_found", path.left(80))
	if read_only.has(p):
		return _err("read_only", p)
	files.erase(p)
	changed.emit(p, "delete")
	return {"ok": true, "path": p}


func list(prefix := "/") -> Array:
	var pre := "/" if prefix in ["", "/"] else normalize(prefix)
	var out: Array = []
	if pre.is_empty():
		return out
	var keys := files.keys()
	keys.sort()
	for k in keys:
		var s := str(k)
		if pre == "/" or s == pre or s.begins_with(pre + "/"):
			out.append({"path": s, "size": str(files[k]).to_utf8_buffer().size(), "read_only": read_only.has(s)})
	return out


func save_to_disk() -> Dictionary:
	if not save_path.begins_with("user://"):
		return _err("bad_save_path", "the VFS only saves under user://")
	DirAccess.make_dir_recursive_absolute(save_path.get_base_dir())
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f == null:
		return _err("io", str(FileAccess.get_open_error()))
	f.store_string(JSON.stringify({"format": "ingame-ide-vfs/1", "files": files, "read_only": read_only.keys()}))
	f.close()
	return {"ok": true, "files": files.size()}


func load_from_disk() -> Dictionary:
	if not save_path.begins_with("user://") or not FileAccess.file_exists(save_path):
		return _err("no_save")
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path))
	if typeof(d) != TYPE_DICTIONARY or typeof(d.get("files")) != TYPE_DICTIONARY:
		return _err("corrupt")
	var loaded := 0
	for k in d["files"]:
		var p := normalize(str(k))
		var t = d["files"][k]
		if p.is_empty() or typeof(t) != TYPE_STRING or str(t).to_utf8_buffer().size() > MAX_FILE_BYTES or loaded >= MAX_FILES:
			continue
		files[p] = t
		loaded += 1
	for k in d.get("read_only", []):
		var p := normalize(str(k))
		if files.has(p):
			read_only[p] = true
	return {"ok": true, "files": loaded}
