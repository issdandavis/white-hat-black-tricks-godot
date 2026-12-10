"""Sandbox child process. Reads JSON {code, entry, args} on stdin, writes JSON on stdout.

Defence in depth: AST allowlist, restricted builtins/import, rlimits, parent timeout.
Also importable by the parent for the static check only (check_code).
"""
import ast
import json
import sys

ALLOWED_MODULES = {"math", "statistics", "collections", "itertools", "csv"}
SAFE_BUILTINS = ("abs all any bool dict divmod enumerate filter float frozenset int isinstance "
                 "len list map max min pow print range repr reversed round set sorted str sum "
                 "tuple zip chr ord bin hex bytes True False None Exception ValueError "
                 "KeyError TypeError ZeroDivisionError IndexError").split()
BANNED_NAMES = {"open", "exec", "eval", "compile", "globals", "locals", "vars", "getattr",
                "setattr", "delattr", "input", "breakpoint", "__import__", "type", "object",
                "super", "memoryview", "help", "dir", "exit", "quit"}
BANNED_ATTRS = {"format", "format_map"}
ALLOWED_NODES = (
    ast.Module, ast.FunctionDef, ast.Return, ast.Assign, ast.AugAssign, ast.AnnAssign, ast.For,
    ast.While, ast.If, ast.Expr, ast.Pass, ast.Break, ast.Continue, ast.Import, ast.ImportFrom,
    ast.alias, ast.Try, ast.ExceptHandler, ast.Raise, ast.Assert, ast.With, ast.withitem,
    ast.BoolOp, ast.BinOp, ast.UnaryOp, ast.Lambda, ast.IfExp, ast.Dict, ast.Set, ast.ListComp,
    ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.comprehension, ast.Compare, ast.Call,
    ast.keyword, ast.Constant, ast.Attribute, ast.Subscript, ast.Slice, ast.Name, ast.List,
    ast.Tuple, ast.Load, ast.Store, ast.Del, ast.Delete, ast.arguments, ast.arg, ast.JoinedStr,
    ast.FormattedValue, ast.Starred, ast.NamedExpr, ast.Yield, ast.YieldFrom,
    ast.operator, ast.boolop, ast.unaryop, ast.cmpop,
)


class PolicyError(Exception):
    pass


def check_code(code):
    """Raise PolicyError if code violates the allowlist."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        raise PolicyError(f"syntax error: {e.msg} (line {e.lineno})")
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_NODES):
            raise PolicyError(f"forbidden syntax: {type(node).__name__}")
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] not in ALLOWED_MODULES or "." in a.name:
                    raise PolicyError(f"forbidden import: {a.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.level or (node.module or "") not in ALLOWED_MODULES:
                raise PolicyError(f"forbidden import: {node.module}")
        elif isinstance(node, ast.Name):
            if node.id in BANNED_NAMES or node.id.startswith("_"):
                raise PolicyError(f"forbidden name: {node.id}")
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("_") or node.attr in BANNED_ATTRS:
                raise PolicyError(f"forbidden attribute: {node.attr}")
        elif isinstance(node, ast.FunctionDef) and node.name.startswith("_"):
            raise PolicyError("forbidden function name")
    return tree


def _make_module(name):
    import importlib
    import types
    real = importlib.import_module(name)
    ns = types.SimpleNamespace()
    for k in dir(real):
        v = getattr(real, k)
        if not k.startswith("_") and not isinstance(v, types.ModuleType):
            setattr(ns, k, v)
    return ns


def _run(req):
    import builtins
    import io
    tree = check_code(req["code"])
    mods = {}

    def safe_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name not in ALLOWED_MODULES or level:
            raise ImportError(f"import blocked: {name}")
        if name not in mods:
            mods[name] = _make_module(name)
        return mods[name]

    b = {k: getattr(builtins, k) for k in SAFE_BUILTINS if hasattr(builtins, k)}
    b["__import__"] = safe_import
    out = io.StringIO()
    b["print"] = lambda *a, **k: out.write(" ".join(str(x) for x in a) + "\n")
    g = {"__builtins__": b}
    exec(compile(tree, "<lab>", "exec"), g)
    result = None
    if req.get("entry"):
        fn = g.get(req["entry"])
        if not callable(fn):
            raise PolicyError(f"missing function: {req['entry']}")
        result = fn(*req.get("args", []))
    json.dumps(result)
    return {"ok": True, "result": result, "stdout": out.getvalue()[:4000]}


def main():
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (768 * 2**20, 768 * 2**20))
        resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    except Exception:
        pass
    req = json.loads(sys.stdin.read())
    try:
        resp = _run(req)
    except PolicyError as e:
        resp = {"ok": False, "error": "policy", "detail": str(e)}
    except BaseException as e:  # noqa: BLE001 - report any player-code failure
        resp = {"ok": False, "error": "runtime", "detail": f"{type(e).__name__}: {e}"[:500]}
    sys.stdout.write("\n@@RESULT@@" + json.dumps(resp))


if __name__ == "__main__":
    main()
