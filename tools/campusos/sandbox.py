"""Sandboxed runners for player Python.

SECURITY MODEL
  * Player source is parsed with ast.parse(mode="exec") but is NEVER compiled,
    exec()'d or eval()'d. A tiny tree-walking interpreter evaluates a strict
    whitelist of AST node types over plain Python data (int/float/str/bool/
    None/list/tuple/dict). There are no imports, no attribute access other than
    a whitelist of methods on str/list/dict, no dunder names, no classes, no
    open()/input(), no globals()/getattr(). The player has no object that
    reaches the host.
  * Resource caps: AST nodes, steps, call depth, collection/string size, total
    allocation, output size and wall-clock.

RunnerBackend is the stable protocol. ASTRunner is the default backend;
WasmRunner is the drop-in slot for Wasmtime + CPython-WASI.
"""
from __future__ import annotations

import ast
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence


# --------------------------------------------------------------------------
# Protocol types
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Limits:
    max_source_chars: int = 20_000
    max_ast_nodes: int = 5_000
    max_steps: int = 200_000
    max_depth: int = 30
    max_collection: int = 10_000
    max_str: int = 100_000
    max_total_alloc: int = 400_000
    max_output: int = 10_000
    max_seconds: float = 3.0
    max_int_bits: int = 20_000          # bit_length() cap for player integers
    max_exponent: int = 1_000           # abs(exponent) cap for **


@dataclass
class CallSpec:
    fn: str
    args: list = field(default_factory=list)


@dataclass
class RunResult:
    ok: bool
    stdout: str = ""
    error: Optional[dict] = None          # {"kind", "message", "line"}
    steps: int = 0
    calls: List[dict] = field(default_factory=list)   # [{fn, ok, value|error}]
    backend: str = ""

    def to_dict(self) -> dict:
        return {"ok": self.ok, "stdout": self.stdout, "error": self.error,
                "steps": self.steps, "calls": self.calls, "backend": self.backend}


class BackendUnavailable(RuntimeError):
    pass


class RunnerBackend(ABC):
    """Executes player source plus optional function calls (for grading).

    Contract: run() never raises for player mistakes (they come back in
    RunResult.error); it never touches the host filesystem or network.
    """
    name = "abstract"

    @abstractmethod
    def run(self, source: str, calls: Sequence[CallSpec] = (),
            limits: Optional[Limits] = None) -> RunResult: ...


class WasmRunner(RunnerBackend):
    """Stub for Wasmtime + CPython-WASI. Same protocol as ASTRunner.

    To enable: install `wasmtime`, point CAMPUSOS_PYTHON_WASM at a CPython-WASI
    build, and implement run() to instantiate it with NO preopened dirs, NO
    network, fuel + memory limits, feeding `source`/`calls` on stdin as JSON and
    reading a RunResult-shaped JSON from stdout.
    """
    name = "wasm"

    @classmethod
    def available(cls) -> bool:
        import importlib.util, os
        return (importlib.util.find_spec("wasmtime") is not None
                and bool(os.environ.get("CAMPUSOS_PYTHON_WASM")))

    def run(self, source, calls=(), limits=None) -> RunResult:
        raise BackendUnavailable(
            "WasmRunner is a stub: Wasmtime+CPython-WASI is not installed/configured")


# --------------------------------------------------------------------------
# Interpreter
# --------------------------------------------------------------------------
class SandboxError(Exception):
    def __init__(self, kind: str, message: str, line: Optional[int] = None):
        super().__init__(message)
        self.kind, self.message, self.line = kind, message, line


class _Return(Exception):
    def __init__(self, value): self.value = value
class _Break(Exception): pass
class _Continue(Exception): pass


_ALLOWED_NODES = (
    ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Return, ast.Assign,
    ast.AugAssign, ast.Expr, ast.If, ast.While, ast.For, ast.Break, ast.Continue,
    ast.Pass, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.Call,
    ast.keyword, ast.Name, ast.Constant, ast.List, ast.Tuple, ast.Dict,
    ast.Subscript, ast.Slice, ast.JoinedStr, ast.FormattedValue, ast.IfExp,
    ast.ListComp, ast.comprehension, ast.Attribute, ast.Load, ast.Store,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow,
    ast.USub, ast.UAdd, ast.Not, ast.And, ast.Or, ast.Eq, ast.NotEq, ast.Lt,
    ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn, ast.Is, ast.IsNot,
)

_METHODS = {
    str: {"upper", "lower", "strip", "lstrip", "rstrip", "split", "join",
          "startswith", "endswith", "replace", "find", "count", "isdigit",
          "isalpha", "title", "capitalize"},
    list: {"append", "extend", "pop", "sort", "reverse", "index", "count", "insert"},
    dict: {"get", "keys", "values", "items", "pop"},
}
_ALL_METHOD_NAMES = set().union(*_METHODS.values())


class UserFunction:
    def __init__(self, node: ast.FunctionDef, defaults: list):
        self.node, self.defaults = node, defaults
        self.name = node.name
        self.params = [a.arg for a in node.args.args]
    def __repr__(self): return f"<function {self.name}>"


class Builtin:
    def __init__(self, name: str, fn: Callable): self.name, self.fn = name, fn
    def __repr__(self): return f"<built-in {self.name}>"


_BIN = {
    ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
    ast.FloorDiv: lambda a, b: a // b, ast.Mod: lambda a, b: a % b,
}
_CMP = {
    ast.Eq: lambda a, b: a == b, ast.NotEq: lambda a, b: a != b,
    ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b,
    ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b,
    ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b,
    ast.Is: lambda a, b: a is b, ast.IsNot: lambda a, b: a is not b,
}
_PLAIN = (int, float, str, bool, type(None), list, tuple, dict)


def validate_source(source: str, limits: Limits) -> ast.Module:
    if not isinstance(source, str):
        raise SandboxError("syntax", "source must be text")
    if len(source) > limits.max_source_chars:
        raise SandboxError("limit", "source too large")
    try:
        tree = ast.parse(source, mode="exec")
    except SyntaxError as e:
        raise SandboxError("syntax", f"SyntaxError: {e.msg}", e.lineno)
    except (ValueError, RecursionError, MemoryError):
        raise SandboxError("syntax", "unparseable source")
    count = 0
    for node in ast.walk(tree):
        count += 1
        if count > limits.max_ast_nodes:
            raise SandboxError("limit", "program too large")
        line = getattr(node, "lineno", None)
        if not isinstance(node, _ALLOWED_NODES):
            raise SandboxError("forbidden", f"{type(node).__name__} is not allowed in CampusOS", line)
        if isinstance(node, ast.Name) and node.id.startswith("_"):
            raise SandboxError("forbidden", "names starting with '_' are not allowed", line)
        if isinstance(node, ast.arg) and node.arg.startswith("_"):
            raise SandboxError("forbidden", "names starting with '_' are not allowed", line)
        if isinstance(node, ast.FunctionDef):
            a = node.args
            if (node.decorator_list or a.vararg or a.kwarg or a.kwonlyargs
                    or a.posonlyargs or node.returns or node.name.startswith("_")):
                raise SandboxError("forbidden", "unsupported function definition", line)
        if isinstance(node, ast.Attribute):
            if node.attr.startswith("_") or node.attr not in _ALL_METHOD_NAMES:
                raise SandboxError("forbidden", f"attribute '{node.attr}' is not allowed", line)
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, float, str, bool, type(None))):
            raise SandboxError("forbidden", "unsupported literal", line)
        if isinstance(node, ast.Call):
            if not isinstance(node.func, (ast.Name, ast.Attribute)):
                raise SandboxError("forbidden", "unsupported call target", line)
            if any(isinstance(a, ast.Starred) for a in node.args) or any(k.arg is None for k in node.keywords):
                raise SandboxError("forbidden", "argument unpacking is not allowed", line)
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.For, ast.comprehension)):
            targets = (node.targets if isinstance(node, ast.Assign) else [node.target])
            for t in targets:
                ok = isinstance(t, (ast.Name, ast.Subscript)) or (
                    isinstance(t, ast.Tuple) and all(isinstance(e, ast.Name) for e in t.elts))
                if not ok:
                    raise SandboxError("forbidden", "unsupported assignment target", line)
        if isinstance(node, ast.Pow) is False and False:
            pass
    return tree


def safe_str(v, limit: int, repr_strings: bool = False, _depth: int = 0) -> str:
    """str()/repr() with a size budget enforced WHILE building (shared references
    can otherwise expand [[0]*10000]*10000 into 10^8 characters)."""
    parts: List[str] = []
    used = [0]

    def add(t: str):
        used[0] += len(t)
        if used[0] > limit:
            raise SandboxError("limit", "string too large")
        parts.append(t)

    def rec(x, d, top):
        if d > 40:
            raise SandboxError("limit", "structure nested too deeply")
        if isinstance(x, str):
            if len(x) > limit:
                raise SandboxError("limit", "string too large")
            add(x if (top and not repr_strings) else repr(x))
        elif isinstance(x, (list, tuple)):
            add("[" if isinstance(x, list) else "(")
            for i, it in enumerate(x):
                if i:
                    add(", ")
                rec(it, d + 1, False)
            add("]" if isinstance(x, list) else (",)" if len(x) == 1 else ")"))
        elif isinstance(x, dict):
            add("{")
            for i, (k, it) in enumerate(x.items()):
                if i:
                    add(", ")
                rec(k, d + 1, False); add(": "); rec(it, d + 1, False)
            add("}")
        elif isinstance(x, (bool, int, float)) or x is None:
            add(repr(x))
        else:
            add(repr(x))   # UserFunction / Builtin / range: own safe __repr__
    rec(v, _depth, True)
    return "".join(parts)


class Interpreter:
    def __init__(self, limits: Limits):
        self.lim = limits
        self.steps = 0
        self.alloc = 0
        self.depth = 0
        self.out: List[str] = []
        self.out_len = 0
        self.globals: Dict[str, Any] = {}
        self.deadline = time.monotonic() + limits.max_seconds
        self.builtins = self._make_builtins()

    # -- helpers -------------------------------------------------------
    def _tick(self, node=None):
        self.steps += 1
        if self.steps > self.lim.max_steps:
            raise SandboxError("limit", "step limit exceeded (infinite loop?)", getattr(node, "lineno", None))
        if (self.steps & 255) == 0 and time.monotonic() > self.deadline:
            raise SandboxError("limit", "time limit exceeded", getattr(node, "lineno", None))

    def _charge(self, v, node=None):
        if isinstance(v, str):
            n = len(v)
            if n > self.lim.max_str:
                raise SandboxError("limit", "string too large", getattr(node, "lineno", None))
        elif isinstance(v, (list, tuple, dict)):
            n = len(v)
            if n > self.lim.max_collection:
                raise SandboxError("limit", "collection too large", getattr(node, "lineno", None))
        else:
            if isinstance(v, int) and not isinstance(v, bool) and v.bit_length() > self.lim.max_int_bits:
                raise SandboxError("limit", "integer too large", getattr(node, "lineno", None))
            return v
        self.alloc += n
        if self.alloc > self.lim.max_total_alloc:
            raise SandboxError("limit", "memory limit exceeded", getattr(node, "lineno", None))
        return v

    def _write(self, text: str):
        self.out_len += len(text)
        if self.out_len > self.lim.max_output:
            raise SandboxError("limit", "output limit exceeded")
        self.out.append(text)

    def _callable(self, f):
        if isinstance(f, UserFunction):
            return lambda *a: self.call_user(f, list(a))
        if isinstance(f, Builtin):
            return f.fn
        if f is None:
            return None
        raise SandboxError("runtime", "TypeError: object is not callable")

    def _make_builtins(self):
        I = self
        def b_print(*a, sep=" ", end="\n"):
            lim = I.lim.max_str
            I._write(safe_str(sep, lim).join(safe_str(x, lim) for x in a) + safe_str(end, lim)); return None
        def b_range(*a):
            r = range(*a)
            if len(r) > I.lim.max_collection * 10:
                raise SandboxError("limit", "range too large")
            return r
        def b_sum(items, start=0):
            if isinstance(start, bool) or not isinstance(start, (int, float)):
                raise SandboxError("runtime", "TypeError: sum() works on numbers only")
            if not isinstance(items, (list, tuple, range, dict)):
                raise SandboxError("runtime", "TypeError: object is not iterable")
            for it in items:
                if isinstance(it, bool) or not isinstance(it, (int, float)):
                    raise SandboxError("runtime", "TypeError: sum() works on numbers only")
            return sum(items, start)
        def keyed(fn):
            def w(*a, key=None, **kw):
                k = I._callable(key)
                return fn(*a, key=k, **kw) if k else fn(*a, **kw)
            return w
        def lst(x=()): return I._charge(list(x))
        def b_sorted(x, key=None, reverse=False):
            return I._charge(sorted(x, key=I._callable(key), reverse=bool(reverse)))
        b = {
            "print": b_print, "len": len, "range": b_range, "int": int, "float": float,
            "str": lambda x="": safe_str(x, I.lim.max_str), "bool": bool, "abs": abs, "round": round, "sum": b_sum,
            "min": keyed(min), "max": keyed(max), "sorted": b_sorted, "list": lst,
            "tuple": lambda x=(): I._charge(tuple(x)), "dict": lambda: {},
            "enumerate": lambda x, start=0: I._charge([list(p) for p in enumerate(x, start)]) and [tuple(p) for p in enumerate(x, start)],
            "zip": lambda *xs: I._charge(list(zip(*xs))),
            "reversed": lambda x: I._charge(list(reversed(x))),
            "any": any, "all": all,
        }
        return {k: Builtin(k, v) for k, v in b.items()}

    # -- entry points --------------------------------------------------
    def run_module(self, tree: ast.Module):
        env = self.globals
        for stmt in tree.body:
            self._exec(stmt, env, None)

    def call_user(self, fn: UserFunction, args: list, kwargs: Optional[dict] = None):
        kwargs = kwargs or {}
        self.depth += 1
        if self.depth > self.lim.max_depth:
            self.depth -= 1
            raise SandboxError("limit", "recursion limit exceeded", fn.node.lineno)
        try:
            if len(args) > len(fn.params):
                raise SandboxError("runtime", f"TypeError: {fn.name}() takes {len(fn.params)} arguments", fn.node.lineno)
            local = {}
            for i, p in enumerate(fn.params):
                if i < len(args):
                    local[p] = args[i]
                elif p in kwargs:
                    local[p] = kwargs[p]
                else:
                    di = i - (len(fn.params) - len(fn.defaults))
                    if di < 0:
                        raise SandboxError("runtime", f"TypeError: missing argument '{p}'", fn.node.lineno)
                    local[p] = fn.defaults[di]
            for k in kwargs:
                if k not in fn.params:
                    raise SandboxError("runtime", f"TypeError: unexpected argument '{k}'", fn.node.lineno)
            try:
                for stmt in fn.node.body:
                    self._exec(stmt, local, local)
            except _Return as r:
                return r.value
            return None
        finally:
            self.depth -= 1

    # -- statements ----------------------------------------------------
    def _exec(self, node, env, local):
        self._tick(node)
        t = type(node)
        if t is ast.Expr:
            self._eval(node.value, env, local)
        elif t is ast.Assign:
            v = self._eval(node.value, env, local)
            for tgt in node.targets:
                self._assign(tgt, v, env, local)
        elif t is ast.AugAssign:
            cur = self._eval(ast.copy_location(self._as_load(node.target), node), env, local)
            v = self._binop(node.op, cur, self._eval(node.value, env, local), node)
            self._assign(node.target, v, env, local)
        elif t is ast.If:
            body = node.body if self._eval(node.test, env, local) else node.orelse
            for s in body: self._exec(s, env, local)
        elif t is ast.While:
            while self._eval(node.test, env, local):
                self._tick(node)
                try:
                    for s in node.body: self._exec(s, env, local)
                except _Break: break
                except _Continue: continue
            else:
                for s in node.orelse: self._exec(s, env, local)
        elif t is ast.For:
            it = self._eval(node.iter, env, local)
            self._iterable(it, node)
            broke = False
            for item in list(it) if not isinstance(it, range) else it:
                self._tick(node)
                self._assign(node.target, item, env, local)
                try:
                    for s in node.body: self._exec(s, env, local)
                except _Break: broke = True; break
                except _Continue: continue
            if not broke:
                for s in node.orelse: self._exec(s, env, local)
        elif t is ast.FunctionDef:
            defaults = [self._eval(d, env, local) for d in node.args.defaults]
            self._store(node.name, UserFunction(node, defaults), env, local)
        elif t is ast.Return:
            if local is None:
                raise SandboxError("runtime", "return outside function", node.lineno)
            raise _Return(self._eval(node.value, env, local) if node.value else None)
        elif t is ast.Break: raise _Break()
        elif t is ast.Continue: raise _Continue()
        elif t is ast.Pass: pass
        else:
            raise SandboxError("forbidden", f"{t.__name__} is not allowed", getattr(node, "lineno", None))

    @staticmethod
    def _as_load(target):
        if isinstance(target, ast.Name):
            return ast.Name(id=target.id, ctx=ast.Load())
        if isinstance(target, ast.Subscript):
            return ast.Subscript(value=target.value, slice=target.slice, ctx=ast.Load())
        raise SandboxError("forbidden", "unsupported augmented assignment target")

    def _iterable(self, it, node):
        if not isinstance(it, (list, tuple, str, dict, range)):
            raise SandboxError("runtime", "TypeError: object is not iterable", getattr(node, "lineno", None))

    def _store(self, name, value, env, local):
        if name in self.builtins and local is None and False:
            pass
        env[name] = value

    def _assign(self, tgt, value, env, local):
        if isinstance(tgt, ast.Name):
            self._charge(value, tgt)
            self._store(tgt.id, value, env, local)
        elif isinstance(tgt, ast.Tuple):
            try:
                vals = list(value)
            except TypeError:
                raise SandboxError("runtime", "TypeError: cannot unpack", tgt.lineno)
            if len(vals) != len(tgt.elts):
                raise SandboxError("runtime", "ValueError: unpack size mismatch", tgt.lineno)
            for e, v in zip(tgt.elts, vals):
                self._store(e.id, v, env, local)
        elif isinstance(tgt, ast.Subscript):
            obj = self._eval(tgt.value, env, local)
            key = self._eval(tgt.slice, env, local)
            if not isinstance(obj, (list, dict)):
                raise SandboxError("runtime", "TypeError: item assignment not supported", tgt.lineno)
            try:
                obj[key] = value
            except (IndexError, KeyError, TypeError) as e:
                raise SandboxError("runtime", f"{type(e).__name__}: {e}", tgt.lineno)
            self._charge(obj, tgt)

    # -- expressions ---------------------------------------------------
    def _binop(self, op, a, b, node):
        top = type(op)
        try:
            if top is ast.Pow:
                if not (isinstance(a, (int, float)) and isinstance(b, (int, float))) \
                        or isinstance(a, bool) or isinstance(b, bool):
                    raise SandboxError("runtime", "TypeError: bad operand for **", node.lineno)
                # Estimate result size BEFORE computing: abs(exp) * base.bit_length() bits.
                if isinstance(b, int):
                    if abs(b) > self.lim.max_exponent:
                        raise SandboxError("limit", "exponent too large", node.lineno)
                    if isinstance(a, int) and a.bit_length() * abs(b) > self.lim.max_int_bits:
                        raise SandboxError("limit", "exponent too large", node.lineno)
                if isinstance(a, float) and a < 0 and isinstance(b, float) and b != int(b):
                    raise SandboxError("runtime", "ValueError: complex results are not supported", node.lineno)
                return a ** b
            if top is ast.Mult and isinstance(a, int) and isinstance(b, int) \
                    and not isinstance(a, bool) and not isinstance(b, bool):
                # Estimate result size BEFORE computing: a.bit_length() + b.bit_length() bits.
                if a.bit_length() + b.bit_length() > self.lim.max_int_bits:
                    raise SandboxError("limit", "result too large", node.lineno)
            if top is ast.Mult and isinstance(a, (str, list, tuple)) and isinstance(b, int):
                if len(a) * max(b, 0) > (self.lim.max_str if isinstance(a, str) else self.lim.max_collection):
                    raise SandboxError("limit", "result too large", node.lineno)
            if top is ast.Mult and isinstance(b, (str, list, tuple)) and isinstance(a, int):
                if len(b) * max(a, 0) > (self.lim.max_str if isinstance(b, str) else self.lim.max_collection):
                    raise SandboxError("limit", "result too large", node.lineno)
            if top is ast.Add and isinstance(a, (str, list, tuple)) and isinstance(b, type(a)):
                if len(a) + len(b) > (self.lim.max_str if isinstance(a, str) else self.lim.max_collection):
                    raise SandboxError("limit", "result too large", node.lineno)
            fn = _BIN.get(top)
            if fn is None:
                raise SandboxError("forbidden", "operator not allowed", node.lineno)
            if top is ast.Mod and isinstance(a, str):
                raise SandboxError("forbidden", "string % formatting is not allowed", node.lineno)
            return self._charge(fn(a, b), node)
        except (TypeError, ValueError, ZeroDivisionError, OverflowError) as e:
            raise SandboxError("runtime", f"{type(e).__name__}: {e}", node.lineno)

    def _eval(self, node, env, local):
        self._tick(node)
        t = type(node)
        if t is ast.Constant:
            return node.value
        if t is ast.Name:
            n = node.id
            if local is not None and n in local: return local[n]
            if n in self.globals: return self.globals[n]
            if n in self.builtins: return self.builtins[n]
            raise SandboxError("runtime", f"NameError: name '{n}' is not defined", node.lineno)
        if t is ast.BinOp:
            return self._binop(node.op, self._eval(node.left, env, local), self._eval(node.right, env, local), node)
        if t is ast.UnaryOp:
            v = self._eval(node.operand, env, local)
            try:
                if isinstance(node.op, ast.Not): return not v
                if isinstance(node.op, ast.USub): return -v
                return +v
            except TypeError as e:
                raise SandboxError("runtime", f"TypeError: {e}", node.lineno)
        if t is ast.BoolOp:
            if isinstance(node.op, ast.And):
                v = True
                for x in node.values:
                    v = self._eval(x, env, local)
                    if not v: return v
                return v
            v = False
            for x in node.values:
                v = self._eval(x, env, local)
                if v: return v
            return v
        if t is ast.Compare:
            left = self._eval(node.left, env, local)
            for op, comp in zip(node.ops, node.comparators):
                right = self._eval(comp, env, local)
                try:
                    if not _CMP[type(op)](left, right): return False
                except TypeError as e:
                    raise SandboxError("runtime", f"TypeError: {e}", node.lineno)
                left = right
            return True
        if t is ast.IfExp:
            return self._eval(node.body if self._eval(node.test, env, local) else node.orelse, env, local)
        if t is ast.List:
            return self._charge([self._eval(e, env, local) for e in node.elts], node)
        if t is ast.Tuple:
            return self._charge(tuple(self._eval(e, env, local) for e in node.elts), node)
        if t is ast.Dict:
            d = {}
            for k, v in zip(node.keys, node.values):
                if k is None:
                    raise SandboxError("forbidden", "dict unpacking not allowed", node.lineno)
                try:
                    d[self._eval(k, env, local)] = self._eval(v, env, local)
                except TypeError as e:
                    raise SandboxError("runtime", f"TypeError: {e}", node.lineno)
            return self._charge(d, node)
        if t is ast.Subscript:
            obj = self._eval(node.value, env, local)
            if not isinstance(obj, (list, tuple, str, dict)):
                raise SandboxError("runtime", "TypeError: object is not subscriptable", node.lineno)
            if isinstance(node.slice, ast.Slice):
                sl = slice(*[None if p is None else self._eval(p, env, local)
                             for p in (node.slice.lower, node.slice.upper, node.slice.step)])
                key = sl
            else:
                key = self._eval(node.slice, env, local)
            try:
                return self._charge(obj[key], node)
            except (IndexError, KeyError, TypeError) as e:
                raise SandboxError("runtime", f"{type(e).__name__}: {e}", node.lineno)
        if t is ast.JoinedStr:
            parts = []
            for v in node.values:
                parts.append(v.value if isinstance(v, ast.Constant) else self._fmt(v, env, local))
            return self._charge("".join(parts), node)
        if t is ast.ListComp:
            return self._listcomp(node, env, local)
        if t is ast.Call:
            return self._call(node, env, local)
        raise SandboxError("forbidden", f"{t.__name__} is not allowed", getattr(node, "lineno", None))

    def _fmt(self, node, env, local):
        v = self._eval(node.value, env, local)
        if node.format_spec is not None:
            spec = self._eval(node.format_spec, env, local)
            import re
            if not isinstance(spec, str) or any(int(n) > 200 for n in re.findall(r"\d+", spec)):
                raise SandboxError("limit", "format width/precision too large", node.lineno)
            try:
                return format(v, spec) if isinstance(v, (int, float, str)) else safe_str(v, self.lim.max_str)
            except (TypeError, ValueError) as e:
                raise SandboxError("runtime", f"ValueError: {e}", node.lineno)
        conv = node.conversion
        return safe_str(v, self.lim.max_str, repr_strings=True) if conv == ord("r") else safe_str(v, self.lim.max_str)

    def _listcomp(self, node, env, local):
        scope = dict(local) if local is not None else {}
        # comprehension variables live in a private scope layered over locals/globals
        res = []
        def rec(i):
            if i == len(node.generators):
                res.append(self._eval(node.elt, scope, scope)); self._charge(res, node); return
            g = node.generators[i]
            it = self._eval(g.iter, scope, scope)
            self._iterable(it, node)
            for item in list(it) if not isinstance(it, range) else it:
                self._tick(node)
                self._assign(g.target, item, scope, scope)
                if all(self._eval(c, scope, scope) for c in g.ifs):
                    rec(i + 1)
        rec(0)
        return res

    def _precheck_method(self, obj, name, args, node):
        """Bound the result size BEFORE the C-level method allocates it."""
        cap = self.lim.max_str
        if isinstance(obj, str) and name == "join" and len(args) == 1 and isinstance(args[0], (list, tuple)):
            items = args[0]
            if not all(isinstance(x, str) for x in items):
                raise SandboxError("runtime", "TypeError: join needs strings", node.lineno)
            total = sum(len(x) for x in items) + len(obj) * max(len(items) - 1, 0)
            if total > cap:
                raise SandboxError("limit", "result too large", node.lineno)
        elif isinstance(obj, list) and name in ("append", "insert", "extend"):
            added = 1
            if name == "extend":
                if not isinstance(args[0] if args else None, (list, tuple, str, dict, range)):
                    raise SandboxError("runtime", "TypeError: extend needs an iterable", node.lineno)
                added = len(args[0])
            if len(obj) + added > self.lim.max_collection:
                raise SandboxError("limit", "collection too large", node.lineno)
        elif isinstance(obj, str) and name == "replace" and len(args) >= 2:
            old, new = args[0], args[1]
            if not isinstance(old, str) or not isinstance(new, str):
                raise SandboxError("runtime", "TypeError: replace needs strings", node.lineno)
            n = len(obj) + 1 if old == "" else obj.count(old)
            if len(obj) + n * max(len(new) - len(old), 0) > cap:
                raise SandboxError("limit", "result too large", node.lineno)

    def _call(self, node, env, local):
        args = [self._eval(a, env, local) for a in node.args]
        kwargs = {k.arg: self._eval(k.value, env, local) for k in node.keywords}
        f = node.func
        if isinstance(f, ast.Attribute):
            obj = self._eval(f.value, env, local)
            allowed = _METHODS.get(type(obj))
            if allowed is None or f.attr not in allowed:
                raise SandboxError("forbidden", f"method '{f.attr}' is not allowed here", node.lineno)
            if f.attr == "sort" and "key" in kwargs:
                kwargs["key"] = self._callable(kwargs["key"])
            for v in list(args) + list(kwargs.values()):
                if isinstance(v, (UserFunction, Builtin)) and not (f.attr == "sort"):
                    raise SandboxError("forbidden", "functions cannot be passed here", node.lineno)
            self._precheck_method(obj, f.attr, args, node)
            try:
                res = getattr(obj, f.attr)(*args, **kwargs)
            except (TypeError, ValueError, IndexError, KeyError) as e:
                raise SandboxError("runtime", f"{type(e).__name__}: {e}", node.lineno)
            self._charge(obj, node)
            if f.attr in ("keys", "values", "items"):
                res = [list(x) if isinstance(x, tuple) else x for x in res]
            return self._charge(res, node) if isinstance(res, (str, list, tuple, dict)) else res
        fn = self._eval(f, env, local)
        if isinstance(fn, UserFunction):
            return self.call_user(fn, args, kwargs)
        if isinstance(fn, Builtin):
            try:
                res = fn.fn(*args, **kwargs)
            except SandboxError:
                raise
            except (TypeError, ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError) as e:
                raise SandboxError("runtime", f"{type(e).__name__}: {e}", node.lineno)
            return self._charge(res, node)
        raise SandboxError("runtime", "TypeError: object is not callable", node.lineno)


def _to_plain(v, depth=0):
    """Convert interpreter values to JSON-safe plain data for the caller."""
    if depth > 20:
        return None
    if isinstance(v, (bool, int, float, str)) or v is None:
        return v
    if isinstance(v, (list, tuple, range)):
        return [_to_plain(x, depth + 1) for x in v]
    if isinstance(v, dict):
        return {str(k): _to_plain(x, depth + 1) for k, x in v.items()}
    return repr(v)


class ASTRunner(RunnerBackend):
    """Default backend: AST-whitelisted tree-walking interpreter (no exec/eval)."""
    name = "ast"

    def run(self, source, calls=(), limits=None) -> RunResult:
        lim = limits or Limits()
        interp = Interpreter(lim)
        res = RunResult(ok=True, backend=self.name)
        try:
            tree = validate_source(source, lim)
            interp.run_module(tree)
            for c in calls:
                spec = c if isinstance(c, CallSpec) else CallSpec(**c)
                fn = interp.globals.get(spec.fn)
                if not isinstance(fn, UserFunction):
                    res.calls.append({"fn": spec.fn, "ok": False,
                                      "error": {"kind": "runtime", "message": f"function '{spec.fn}' is not defined", "line": None}})
                    continue
                try:
                    interp.steps = 0  # per-call budget; alloc/time stay global
                    val = interp.call_user(fn, _clone(spec.args))
                    res.calls.append({"fn": spec.fn, "ok": True, "value": _to_plain(val)})
                except SandboxError as e:
                    res.calls.append({"fn": spec.fn, "ok": False,
                                      "error": {"kind": e.kind, "message": e.message, "line": e.line}})
                    if e.kind in ("limit", "forbidden"):
                        pass
                except _Return:
                    pass
        except SandboxError as e:
            res.ok = False
            res.error = {"kind": e.kind, "message": e.message, "line": e.line}
        except (_Break, _Continue):
            res.ok, res.error = False, {"kind": "runtime", "message": "break/continue outside loop", "line": None}
        except RecursionError:
            res.ok, res.error = False, {"kind": "limit", "message": "recursion limit exceeded", "line": None}
        except MemoryError:
            res.ok, res.error = False, {"kind": "limit", "message": "memory limit exceeded", "line": None}
        res.stdout = "".join(interp.out)
        res.steps = interp.steps
        return res


def _clone(v):
    if isinstance(v, (list, tuple)):
        return [_clone(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _clone(x) for k, x in v.items()}
    if isinstance(v, (int, float, str, bool)) or v is None:
        return v
    raise SandboxError("runtime", "unsupported argument type")


def default_runner() -> RunnerBackend:
    return ASTRunner()
