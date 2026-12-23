class_name HarborScript
extends RefCounted
## HarborScript: the in-game coding language (MIT, original). A tiny compiler + stack VM written in GDScript.
## Code runs ONLY inside this VM: no Godot objects, no OS, no network, no real files. The only ways out are the
## whitelisted builtins below, the in-game VFS (read/write/files) and host functions the game registers.
## Every instruction costs one step; the VM is resumable (step(budget)), so the run controller time-slices it and
## enforces step, CPU-time, stack, call-depth, string, list and output caps.
##
## Language:  let x = 1   x += 2   fn add(a, b) { return a + b }   if c { } else if d { } else { }
##            while c { }   for v in list|range(n)|"text"|dict { }   break   continue   # comment
##            values: numbers, "strings", true/false/nil, [lists], {"dict": 1}, a[i], a[i] = v

enum Op { CONST, LOAD, STORE, DEF, POP, DUP2, BIN, NEG, NOT, JMP, JF, JF_KEEP, JT_KEEP, CALL, RET, LIST, DICT, INDEX, SETINDEX, ITER_INIT, ITER_NEXT, HALT }

const KEYWORDS := ["let", "fn", "return", "if", "else", "while", "for", "in", "true", "false", "nil", "and", "or", "not", "break", "continue"]
const BUILTINS := ["print", "len", "str", "int", "float", "range", "push", "pop", "keys", "has", "abs", "min", "max", "floor", "round", "sqrt", "upper", "lower", "split", "join", "type", "read", "write", "files"]

class HsFn extends RefCounted:
	var name := ""
	var addr := 0
	var params: Array = []

class HsBuiltin extends RefCounted:
	var name := ""

class HsIter extends RefCounted:
	var items: Array = []
	var i := 0

# limits (the run controller may override)
var max_steps := 200000
var max_stack := 1024
var max_depth := 64
var max_string := 10000
var max_list := 10000
var max_output_lines := 500
var max_vfs_writes := 32

# compiled program
var ops := PackedInt32Array()
var args: Array = []
var lines := PackedInt32Array()

# VM state
var state := "idle"          # idle | running | done | error | stopped
var error := ""
var steps := 0
var output_lines := 0
var _stack: Array = []
var _globals := {}
var _frames: Array = []      # {ret, locals, base}
var _ip := 0
var _vfs_writes := 0
var ctx := {}                # {"print": Callable(String), "vfs": IdeVfs, "host": {name: Callable}}

# ---------------- lexer ----------------
var _toks: Array = []        # [kind, value, line]; kind: num str id kw op eof
var _p := 0
var _cerr := ""
var _loops: Array = []
var _fn_depth := 0

func _lex(src: String) -> bool:
	_toks.clear()
	var i := 0
	var line := 1
	var n := src.length()
	while i < n:
		var c := src[i]
		if c == "\n":
			line += 1
			i += 1
		elif c in [" ", "\t", "\r", ";"]:
			i += 1
		elif c == "#":
			while i < n and src[i] != "\n":
				i += 1
		elif c.is_valid_int():
			var s := i
			while i < n and (src[i].is_valid_int() or src[i] == "." or src[i] == "_"):
				i += 1
			var t := src.substr(s, i - s).replace("_", "")
			if t.count(".") > 1 or t.ends_with("."):
				return _lex_fail(line, "bad number '%s'" % t)
			_toks.append(["num", t.to_float() if "." in t else t.to_int(), line])
		elif c == "\"" or c == "'":
			var q := c
			i += 1
			var out := ""
			var closed := false
			while i < n:
				var d := src[i]
				if d == "\\" and i + 1 < n:
					var e := src[i + 1]
					out += {"n": "\n", "t": "\t", "\\": "\\", "\"": "\"", "'": "'"}.get(e, e)
					i += 2
					continue
				if d == q:
					closed = true
					i += 1
					break
				if d == "\n":
					break
				out += d
				i += 1
			if not closed:
				return _lex_fail(line, "string not closed")
			_toks.append(["str", out, line])
		elif _is_ident_start(c):
			var s := i
			while i < n and (_is_ident_start(src[i]) or src[i].is_valid_int()):
				i += 1
			var w := src.substr(s, i - s)
			_toks.append(["kw" if w in KEYWORDS else "id", w, line])
		else:
			var two := src.substr(i, 2)
			if two in ["==", "!=", "<=", ">=", "+=", "-=", "*=", "/="]:
				_toks.append(["op", two, line])
				i += 2
			elif c in ["+", "-", "*", "/", "%", "<", ">", "=", "(", ")", "{", "}", "[", "]", ",", ":"]:
				_toks.append(["op", c, line])
				i += 1
			else:
				return _lex_fail(line, "unexpected character '%s'" % c)
	_toks.append(["eof", "", line])
	return true

static func _is_ident_start(c: String) -> bool:
	return c == "_" or (c >= "a" and c <= "z") or (c >= "A" and c <= "Z")

func _lex_fail(line: int, msg: String) -> bool:
	_cerr = "line %d: %s" % [line, msg]
	return false

# ---------------- compiler ----------------
## Compile source. Returns {"ok": true} or {"ok": false, "error": "line N: ..."}.
func compile(src: String) -> Dictionary:
	ops = PackedInt32Array()
	args = []
	lines = PackedInt32Array()
	_cerr = ""
	_loops = []
	_fn_depth = 0
	if src.length() > 200000:
		return {"ok": false, "error": "line 1: program too long"}
	if not _lex(src):
		return {"ok": false, "error": _cerr}
	_p = 0
	while _peek()[0] != "eof" and _cerr.is_empty():
		_statement()
	_emit(Op.HALT, null)
	if not _cerr.is_empty():
		return {"ok": false, "error": _cerr}
	return {"ok": true, "instructions": ops.size()}

func _peek(o := 0) -> Array:
	return _toks[mini(_p + o, _toks.size() - 1)]

func _next() -> Array:
	var t: Array = _toks[_p]
	if _p < _toks.size() - 1:
		_p += 1
	return t

func _is(kind: String, v := "") -> bool:
	var t := _peek()
	return t[0] == kind and (v == "" or str(t[1]) == v)

func _accept(kind: String, v := "") -> bool:
	if _is(kind, v):
		_next()
		return true
	return false

func _expect(kind: String, v: String, what: String) -> bool:
	if _accept(kind, v):
		return true
	_fail("expected %s" % what)
	return false

func _fail(msg: String) -> void:
	if _cerr.is_empty():
		var t := _peek()
		_cerr = "line %d: %s (near '%s')" % [t[2], msg, str(t[1]) if t[0] != "eof" else "end of file"]

func _emit(op: int, arg) -> int:
	ops.append(op)
	args.append(arg)
	lines.append(int(_peek()[2]) if not _toks.is_empty() else 0)
	return ops.size() - 1

func _patch(at: int, target: int) -> void:
	args[at] = target

func _block() -> void:
	if not _expect("op", "{", "'{'"):
		return
	while not _is("op", "}") and not _is("eof") and _cerr.is_empty():
		_statement()
	_expect("op", "}", "'}'")

func _statement() -> void:
	var t := _peek()
	if t[0] == "kw":
		match str(t[1]):
			"let":
				_next()
				var name := _peek()
				if not _expect_id():
					return
				if not _expect("op", "=", "'=' after let name"):
					return
				_expr()
				_emit(Op.DEF, name[1])
				return
			"fn":
				_fn_decl()
				return
			"return":
				_next()
				if _fn_depth == 0:
					_fail("return outside a function")
					return
				if _is("op", "}"):
					_emit(Op.CONST, null)
				else:
					_expr()
				_emit(Op.RET, null)
				return
			"if":
				_if_stmt()
				return
			"while":
				_next()
				var top := ops.size()
				_expr()
				var jf := _emit(Op.JF, -1)
				_loops.append({"breaks": [], "continue": top, "is_for": false})
				_block()
				_emit(Op.JMP, top)
				_patch(jf, ops.size())
				for b in _loops.pop_back()["breaks"]:
					_patch(b, ops.size())
				return
			"for":
				_for_stmt()
				return
			"break", "continue":
				_next()
				if _loops.is_empty():
					_fail("%s outside a loop" % t[1])
					return
				var L: Dictionary = _loops.back()
				if str(t[1]) == "break":
					L["breaks"].append(_emit(Op.JMP, -1))
				else:
					_emit(Op.JMP, L["continue"])
				return
	# expression or assignment
	var start := ops.size()
	_expr()
	if _cerr != "":
		return
	if _is("op") and str(_peek()[1]) in ["=", "+=", "-=", "*=", "/="]:
		var aop := str(_next()[1])
		var last := ops.size() - 1
		if last < start or not (ops[last] == Op.LOAD or ops[last] == Op.INDEX):
			_fail("can't assign to that")
			return
		if ops[last] == Op.LOAD:
			var nm = args[last]
			if aop == "=":
				_pop_last()
			_expr()
			if aop != "=":
				_emit(Op.BIN, aop.left(1))
			_emit(Op.STORE, nm)
		else:
			_pop_last()                 # [container, key] stay on the stack
			if aop != "=":
				_emit(Op.DUP2, null)
				_emit(Op.INDEX, null)
			_expr()
			if aop != "=":
				_emit(Op.BIN, aop.left(1))
			_emit(Op.SETINDEX, null)
	else:
		_emit(Op.POP, null)

func _pop_last() -> void:
	ops.resize(ops.size() - 1)
	args.pop_back()
	lines.resize(lines.size() - 1)

func _expect_id() -> bool:
	if _is("id"):
		_next()
		return true
	_fail("expected a name")
	return false

func _fn_decl() -> void:
	_next()
	var name := _peek()
	if not _expect_id():
		return
	if not _expect("op", "(", "'('"):
		return
	var params: Array = []
	while not _is("op", ")") and _cerr.is_empty():
		var p := _peek()
		if not _expect_id():
			return
		params.append(str(p[1]))
		if not _accept("op", ","):
			break
	if not _expect("op", ")", "')'"):
		return
	var skip := _emit(Op.JMP, -1)
	var f := HsFn.new()
	f.name = str(name[1])
	f.addr = ops.size()
	f.params = params
	var saved_loops := _loops
	_loops = []
	_fn_depth += 1
	_block()
	_fn_depth -= 1
	_loops = saved_loops
	_emit(Op.CONST, null)
	_emit(Op.RET, null)
	_patch(skip, ops.size())
	_emit(Op.CONST, f)
	_emit(Op.DEF, f.name)

func _if_stmt() -> void:
	_next()
	_expr()
	var jf := _emit(Op.JF, -1)
	_block()
	if _accept("kw", "else"):
		var jend := _emit(Op.JMP, -1)
		_patch(jf, ops.size())
		if _is("kw", "if"):
			_if_stmt()
		else:
			_block()
		_patch(jend, ops.size())
	else:
		_patch(jf, ops.size())

func _for_stmt() -> void:
	_next()
	var name := _peek()
	if not _expect_id():
		return
	if not _expect("kw", "in", "'in'"):
		return
	_expr()
	_emit(Op.ITER_INIT, null)
	var nxt := _emit(Op.ITER_NEXT, -1)
	_emit(Op.DEF, name[1])
	_loops.append({"breaks": [], "continue": nxt, "is_for": true})
	_block()
	_emit(Op.JMP, nxt)
	var L: Dictionary = _loops.pop_back()
	var brk := ops.size()
	_emit(Op.POP, null)               # break lands here: drop the iterator
	_patch(nxt, ops.size())           # exhausted iterator is already popped
	for b in L["breaks"]:
		_patch(b, brk)

func _expr() -> void:
	_or()

func _or() -> void:
	_and()
	while _accept("kw", "or"):
		var j := _emit(Op.JT_KEEP, -1)
		_and()
		_patch(j, ops.size())

func _and() -> void:
	_not()
	while _accept("kw", "and"):
		var j := _emit(Op.JF_KEEP, -1)
		_not()
		_patch(j, ops.size())

func _not() -> void:
	if _accept("kw", "not"):
		_not()
		_emit(Op.NOT, null)
	else:
		_cmp()

func _cmp() -> void:
	_add()
	while _is("op") and str(_peek()[1]) in ["==", "!=", "<", "<=", ">", ">="]:
		var o := str(_next()[1])
		_add()
		_emit(Op.BIN, o)

func _add() -> void:
	_mul()
	while _is("op", "+") or _is("op", "-"):
		var o := str(_next()[1])
		_mul()
		_emit(Op.BIN, o)

func _mul() -> void:
	_unary()
	while _is("op", "*") or _is("op", "/") or _is("op", "%"):
		var o := str(_next()[1])
		_unary()
		_emit(Op.BIN, o)

func _unary() -> void:
	if _accept("op", "-"):
		_unary()
		_emit(Op.NEG, null)
	else:
		_postfix()

func _postfix() -> void:
	_primary()
	while _cerr.is_empty():
		if _accept("op", "("):
			var n := 0
			while not _is("op", ")") and _cerr.is_empty():
				_expr()
				n += 1
				if not _accept("op", ","):
					break
			_expect("op", ")", "')'")
			_emit(Op.CALL, n)
		elif _accept("op", "["):
			_expr()
			_expect("op", "]", "']'")
			_emit(Op.INDEX, null)
		else:
			break

func _primary() -> void:
	var t := _next()
	match t[0]:
		"num", "str":
			_emit(Op.CONST, t[1])
		"id":
			_emit(Op.LOAD, t[1])
		"kw":
			match str(t[1]):
				"true": _emit(Op.CONST, true)
				"false": _emit(Op.CONST, false)
				"nil": _emit(Op.CONST, null)
				_:
					_p -= 1
					_fail("unexpected '%s'" % t[1])
		"op":
			match str(t[1]):
				"(":
					_expr()
					_expect("op", ")", "')'")
				"[":
					var n := 0
					while not _is("op", "]") and _cerr.is_empty():
						_expr()
						n += 1
						if not _accept("op", ","):
							break
					_expect("op", "]", "']'")
					_emit(Op.LIST, n)
				"{":
					var n := 0
					while not _is("op", "}") and _cerr.is_empty():
						_expr()
						_expect("op", ":", "':'")
						_expr()
						n += 1
						if not _accept("op", ","):
							break
					_expect("op", "}", "'}'")
					_emit(Op.DICT, n)
				_:
					_p -= 1
					_fail("unexpected '%s'" % t[1])
		_:
			_fail("unexpected end of code")

# ---------------- VM ----------------
## Prepare a compiled program to run. ctx: {"print": Callable, "vfs": IdeVfs, "host": {name: Callable}}
func start(context := {}) -> void:
	ctx = context
	_stack = []
	_globals = {}
	_frames = []
	_ip = 0
	steps = 0
	output_lines = 0
	_vfs_writes = 0
	error = ""
	state = "running"

func stop() -> void:
	if state == "running":
		state = "stopped"

func _rt(msg: String) -> void:
	state = "error"
	var ln := lines[clampi(_ip - 1, 0, lines.size() - 1)] if lines.size() > 0 else 0
	error = "line %d: %s" % [ln, msg]

func _push(v) -> bool:
	if _stack.size() >= max_stack:
		_rt("stack overflow")
		return false
	_stack.append(v)
	return true

## Run up to budget instructions (or until deadline_usec, 0 = none). Returns the state.
func step(budget: int, deadline_usec := 0) -> String:
	var n := 0
	while state == "running" and n < budget:
		if steps >= max_steps:
			_rt("step limit reached (%d steps). Infinite loop?" % max_steps)
			break
		if deadline_usec > 0 and (n & 255) == 0 and Time.get_ticks_usec() >= deadline_usec:
			break
		steps += 1
		n += 1
		_exec_one()
	return state

func _exec_one() -> void:
	var op := ops[_ip]
	var a = args[_ip]
	_ip += 1
	match op:
		Op.CONST:
			_push(a)
		Op.LOAD:
			if not _frames.is_empty() and _frames.back()["locals"].has(a):
				_push(_frames.back()["locals"][a])
			elif _globals.has(a):
				_push(_globals[a])
			elif a in BUILTINS or (ctx.get("host", {}) as Dictionary).has(a):
				var b := HsBuiltin.new()
				b.name = a
				_push(b)
			else:
				_rt("unknown name '%s'" % a)
		Op.STORE:
			var v = _stack.pop_back()
			if not _frames.is_empty() and (_frames.back()["locals"].has(a) or not _globals.has(a)):
				_frames.back()["locals"][a] = v
			else:
				_globals[a] = v
		Op.DEF:
			var v = _stack.pop_back()
			if _frames.is_empty():
				_globals[a] = v
			else:
				_frames.back()["locals"][a] = v
		Op.POP:
			_stack.pop_back()
		Op.DUP2:
			var k = _stack[-1]
			var c = _stack[-2]
			if _push(c):
				_push(k)
		Op.BIN:
			var r = _stack.pop_back()
			var l = _stack.pop_back()
			var res = _binop(str(a), l, r)
			if state == "running":
				_push(res)
		Op.NEG:
			var v = _stack.pop_back()
			if typeof(v) in [TYPE_INT, TYPE_FLOAT]:
				_push(-v)
			else:
				_rt("can't negate %s" % _type_name(v))
		Op.NOT:
			_push(not _truthy(_stack.pop_back()))
		Op.JMP:
			_ip = a
		Op.JF:
			if not _truthy(_stack.pop_back()):
				_ip = a
		Op.JF_KEEP:
			if not _truthy(_stack[-1]):
				_ip = a
			else:
				_stack.pop_back()
		Op.JT_KEEP:
			if _truthy(_stack[-1]):
				_ip = a
			else:
				_stack.pop_back()
		Op.CALL:
			_call(int(a))
		Op.RET:
			var v = _stack.pop_back()
			var f: Dictionary = _frames.pop_back()
			_stack.resize(f["base"])
			_ip = f["ret"]
			_push(v)
		Op.LIST:
			var n := int(a)
			var arr: Array = _stack.slice(_stack.size() - n)
			_stack.resize(_stack.size() - n)
			_push(arr)
		Op.DICT:
			var n := int(a) * 2
			var flat: Array = _stack.slice(_stack.size() - n)
			_stack.resize(_stack.size() - n)
			var d := {}
			for i in range(0, n, 2):
				if not typeof(flat[i]) in [TYPE_STRING, TYPE_INT]:
					_rt("dict keys must be strings or whole numbers")
					return
				d[flat[i]] = flat[i + 1]
			_push(d)
		Op.INDEX:
			var k = _stack.pop_back()
			var c = _stack.pop_back()
			var v = _index(c, k)
			if state == "running":
				_push(v)
		Op.SETINDEX:
			var v = _stack.pop_back()
			var k = _stack.pop_back()
			var c = _stack.pop_back()
			if c is Array and typeof(k) == TYPE_INT:
				var i: int = k if k >= 0 else c.size() + k
				if i < 0 or i >= c.size():
					_rt("index %d out of range" % k)
					return
				c[i] = v
			elif c is Dictionary and typeof(k) in [TYPE_STRING, TYPE_INT]:
				if not c.has(k) and c.size() >= max_list:
					_rt("dict too big")
					return
				c[k] = v
			else:
				_rt("can't set an item on %s" % _type_name(c))
		Op.ITER_INIT:
			var v = _stack.pop_back()
			var it := HsIter.new()
			if v is Array:
				it.items = v.duplicate()
			elif v is Dictionary:
				it.items = v.keys()
			elif typeof(v) == TYPE_STRING:
				for ch in str(v):
					it.items.append(ch)
			else:
				_rt("can't loop over %s" % _type_name(v))
				return
			_push(it)
		Op.ITER_NEXT:
			var it: HsIter = _stack[-1]
			if it.i < it.items.size():
				_push(it.items[it.i])
				it.i += 1
			else:
				_stack.pop_back()
				_ip = a
		Op.HALT:
			state = "done"

func _call(argc: int) -> void:
	var argv: Array = _stack.slice(_stack.size() - argc)
	_stack.resize(_stack.size() - argc)
	var callee = _stack.pop_back()
	if callee is HsFn:
		if argv.size() != callee.params.size():
			_rt("%s() takes %d argument(s), got %d" % [callee.name, callee.params.size(), argv.size()])
			return
		if _frames.size() >= max_depth:
			_rt("too much recursion (depth %d)" % max_depth)
			return
		var locals := {}
		for i in argv.size():
			locals[callee.params[i]] = argv[i]
		_frames.append({"ret": _ip, "locals": locals, "base": _stack.size()})
		_ip = callee.addr
	elif callee is HsBuiltin:
		var r = _builtin(callee.name, argv)
		if state == "running":
			_push(r)
	else:
		_rt("%s is not a function" % _type_name(callee))

func _builtin(name: String, a: Array):
	var host: Dictionary = ctx.get("host", {})
	if host.has(name) and not name in BUILTINS:
		var r = (host[name] as Callable).callv(_plain(a, 0))
		return _plain(r, 0)
	match name:
		"print":
			var parts: PackedStringArray = []
			for v in a:
				parts.append(to_text(v))
			output_lines += 1
			if output_lines > max_output_lines:
				_rt("too much output (max %d lines)" % max_output_lines)
				return null
			var pr = ctx.get("print")
			if pr is Callable:
				pr.call(" ".join(parts).left(max_string))
			return null
		"len":
			if a.size() == 1 and (typeof(a[0]) == TYPE_STRING or a[0] is Array or a[0] is Dictionary):
				return a[0].size() if not typeof(a[0]) == TYPE_STRING else str(a[0]).length()
		"str":
			if a.size() == 1:
				return _cap_str(to_text(a[0]))
		"int", "float":
			if a.size() == 1:
				var v = a[0]
				if typeof(v) in [TYPE_INT, TYPE_FLOAT, TYPE_BOOL]:
					return int(v) if name == "int" else float(v)
				if typeof(v) == TYPE_STRING:
					var s := str(v).strip_edges()
					if s.is_valid_int():
						return s.to_int() if name == "int" else float(s.to_int())
					if s.is_valid_float():
						return int(s.to_float()) if name == "int" else s.to_float()
					_rt("%s(): '%s' is not a number" % [name, s.left(40)])
					return null
		"range":
			if a.size() >= 1 and a.size() <= 3:
				for v in a:
					if typeof(v) != TYPE_INT:
						_rt("range() needs whole numbers")
						return null
				var lo: int = 0 if a.size() == 1 else a[0]
				var hi: int = a[0] if a.size() == 1 else a[1]
				var st: int = 1 if a.size() < 3 else a[2]
				if st == 0:
					_rt("range() step can't be 0")
					return null
				var count := maxi(0, ceili(float(hi - lo) / st))
				if count > max_list:
					_rt("range too big (max %d)" % max_list)
					return null
				var out: Array = []
				for i in count:
					out.append(lo + i * st)
				return out
		"push":
			if a.size() == 2 and a[0] is Array:
				if a[0].size() >= max_list:
					_rt("list too big (max %d)" % max_list)
					return null
				a[0].append(a[1])
				return null
		"pop":
			if a.size() == 1 and a[0] is Array:
				if a[0].is_empty():
					_rt("pop() from an empty list")
					return null
				return a[0].pop_back()
		"keys":
			if a.size() == 1 and a[0] is Dictionary:
				return a[0].keys()
		"has":
			if a.size() == 2:
				if a[0] is Dictionary:
					return a[0].has(a[1])
				if a[0] is Array:
					for v in a[0]:
						if _eq(v, a[1]):
							return true
					return false
				if typeof(a[0]) == TYPE_STRING and typeof(a[1]) == TYPE_STRING:
					return str(a[0]).contains(a[1])
		"abs", "floor", "round", "sqrt":
			if a.size() == 1 and typeof(a[0]) in [TYPE_INT, TYPE_FLOAT]:
				match name:
					"abs": return absi(a[0]) if typeof(a[0]) == TYPE_INT else absf(a[0])
					"floor": return int(floor(a[0]))
					"round": return int(round(a[0]))
					"sqrt":
						if a[0] < 0:
							_rt("sqrt() of a negative number")
							return null
						return sqrt(a[0])
		"min", "max":
			var vals: Array = a[0] if a.size() == 1 and a[0] is Array else a
			if not vals.is_empty():
				var best = vals[0]
				for v in vals:
					if not typeof(v) in [TYPE_INT, TYPE_FLOAT]:
						_rt("%s() needs numbers" % name)
						return null
					if (name == "min" and v < best) or (name == "max" and v > best):
						best = v
				return best
		"upper", "lower":
			if a.size() == 1 and typeof(a[0]) == TYPE_STRING:
				return str(a[0]).to_upper() if name == "upper" else str(a[0]).to_lower()
		"split":
			if a.size() == 2 and typeof(a[0]) == TYPE_STRING and typeof(a[1]) == TYPE_STRING and str(a[1]) != "":
				var parts := str(a[0]).split(str(a[1]))
				if parts.size() > max_list:
					_rt("split() made too many pieces")
					return null
				return Array(parts)
		"join":
			if a.size() == 2 and a[0] is Array and typeof(a[1]) == TYPE_STRING:
				var parts: PackedStringArray = []
				for v in a[0]:
					parts.append(to_text(v))
				return _cap_str(str(a[1]).join(parts))
		"type":
			if a.size() == 1:
				return _type_name(a[0])
		"read":
			if a.size() == 1 and typeof(a[0]) == TYPE_STRING:
				var vfs = ctx.get("vfs")
				if vfs == null:
					_rt("no file system here")
					return null
				var r: Dictionary = vfs.read(str(a[0]))
				if not r["ok"]:
					_rt("read(): %s %s" % [r["error"], r.get("detail", "")])
					return null
				return r["text"]
		"write":
			if a.size() == 2 and typeof(a[0]) == TYPE_STRING:
				var vfs = ctx.get("vfs")
				if vfs == null:
					_rt("no file system here")
					return null
				_vfs_writes += 1
				if _vfs_writes > max_vfs_writes:
					_rt("too many file writes in one run (max %d)" % max_vfs_writes)
					return null
				var r: Dictionary = vfs.write(str(a[0]), to_text(a[1]))
				if not r["ok"]:
					_rt("write(): %s %s" % [r["error"], r.get("detail", "")])
					return null
				return true
		"files":
			var vfs = ctx.get("vfs")
			if vfs != null and a.size() <= 1:
				var out: Array = []
				for e in vfs.list(str(a[0]) if a.size() == 1 else "/"):
					out.append(e["path"])
				return out
	if state == "running":
		_rt("bad arguments for %s()" % name)
	return null

func _cap_str(s: String):
	if s.length() > max_string:
		_rt("string too long (max %d characters)" % max_string)
		return null
	return s

func _binop(o: String, l, r):
	var ln := typeof(l) in [TYPE_INT, TYPE_FLOAT]
	var rn := typeof(r) in [TYPE_INT, TYPE_FLOAT]
	match o:
		"==": return _eq(l, r)
		"!=": return not _eq(l, r)
		"<", "<=", ">", ">=":
			if (ln and rn) or (typeof(l) == TYPE_STRING and typeof(r) == TYPE_STRING):
				match o:
					"<": return l < r
					"<=": return l <= r
					">": return l > r
					_: return l >= r
			_rt("can't compare %s %s %s" % [_type_name(l), o, _type_name(r)])
			return null
		"+":
			if ln and rn:
				return l + r
			if typeof(l) == TYPE_STRING and typeof(r) == TYPE_STRING:
				return _cap_str(l + r)
			if l is Array and r is Array:
				if l.size() + r.size() > max_list:
					_rt("list too big (max %d)" % max_list)
					return null
				return l + r
			_rt("can't add %s and %s (use str() to join text)" % [_type_name(l), _type_name(r)])
			return null
		"-", "*", "/", "%":
			if o == "*" and typeof(l) == TYPE_STRING and typeof(r) == TYPE_INT:
				if r < 0 or str(l).length() * r > max_string:
					_rt("string too long (max %d characters)" % max_string)
					return null
				return str(l).repeat(r)
			if not (ln and rn):
				_rt("can't do %s %s %s" % [_type_name(l), o, _type_name(r)])
				return null
			match o:
				"-": return l - r
				"*": return l * r
				"/":
					if r == 0:
						_rt("division by zero")
						return null
					if typeof(l) == TYPE_INT and typeof(r) == TYPE_INT and l % r == 0:
						return l / r
					return float(l) / float(r)
				_:
					if r == 0:
						_rt("modulo by zero")
						return null
					if typeof(l) == TYPE_INT and typeof(r) == TYPE_INT:
						return posmod(l, r)
					return fposmod(float(l), float(r))
	_rt("unknown operator %s" % o)
	return null

func _index(c, k):
	if (c is Array or typeof(c) == TYPE_STRING) and typeof(k) == TYPE_INT:
		var n: int = c.size() if c is Array else str(c).length()
		var i: int = k if k >= 0 else n + k
		if i < 0 or i >= n:
			_rt("index %d out of range (size %d)" % [k, n])
			return null
		return c[i] if c is Array else str(c)[i]
	if c is Dictionary:
		if not typeof(k) in [TYPE_STRING, TYPE_INT] or not c.has(k):
			_rt("key %s not found" % to_text(k))
			return null
		return c[k]
	_rt("can't index %s with %s" % [_type_name(c), _type_name(k)])
	return null

static func _truthy(v) -> bool:
	match typeof(v):
		TYPE_NIL: return false
		TYPE_BOOL: return v
		TYPE_INT, TYPE_FLOAT: return v != 0
		TYPE_STRING: return v != ""
		TYPE_ARRAY, TYPE_DICTIONARY: return not v.is_empty()
	return true

static func _eq(l, r) -> bool:
	var ln := typeof(l) in [TYPE_INT, TYPE_FLOAT]
	var rn := typeof(r) in [TYPE_INT, TYPE_FLOAT]
	if ln and rn:
		return l == r
	if typeof(l) != typeof(r):
		return false
	if l is Array:
		if l.size() != r.size():
			return false
		for i in l.size():
			if not _eq(l[i], r[i]):
				return false
		return true
	if l is Dictionary:
		if l.size() != r.size():
			return false
		for k in l:
			if not r.has(k) or not _eq(l[k], r[k]):
				return false
		return true
	if typeof(l) == TYPE_OBJECT:
		return l == r
	return l == r

static func _type_name(v) -> String:
	if v is HsFn or v is HsBuiltin:
		return "function"
	match typeof(v):
		TYPE_NIL: return "nil"
		TYPE_BOOL: return "bool"
		TYPE_INT: return "int"
		TYPE_FLOAT: return "float"
		TYPE_STRING: return "string"
		TYPE_ARRAY: return "list"
		TYPE_DICTIONARY: return "dict"
	return "value"

## Plain data only crosses the host boundary (no functions, no objects), depth-capped.
static func _plain(v, depth: int):
	if depth > 8:
		return null
	match typeof(v):
		TYPE_NIL, TYPE_BOOL, TYPE_INT, TYPE_FLOAT, TYPE_STRING:
			return v
		TYPE_STRING_NAME:
			return str(v)
		TYPE_ARRAY:
			var out: Array = []
			for x in v:
				out.append(_plain(x, depth + 1))
			return out
		TYPE_DICTIONARY:
			var d := {}
			for k in v:
				d[str(k) if typeof(k) != TYPE_INT else k] = _plain(v[k], depth + 1)
			return d
	return null

static func to_text(v, depth := 0) -> String:
	if depth > 6:
		return "..."
	match typeof(v):
		TYPE_NIL: return "nil"
		TYPE_BOOL: return "true" if v else "false"
		TYPE_STRING: return v if depth == 0 else "\"%s\"" % v
		TYPE_INT: return str(v)
		TYPE_FLOAT: return str(v)
		TYPE_ARRAY:
			var parts: PackedStringArray = []
			for x in v:
				parts.append(to_text(x, depth + 1))
			return "[" + ", ".join(parts) + "]"
		TYPE_DICTIONARY:
			var parts: PackedStringArray = []
			for k in v:
				parts.append("%s: %s" % [to_text(k, depth + 1), to_text(v[k], depth + 1)])
			return "{" + ", ".join(parts) + "}"
	if v is HsFn:
		return "<fn %s>" % v.name
	if v is HsBuiltin:
		return "<builtin %s>" % v.name
	return "<value>"
