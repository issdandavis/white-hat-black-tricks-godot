import builtins
import pytest
from campusos.sandbox import (ASTRunner, CallSpec, Limits, WasmRunner, BackendUnavailable,
                              RunnerBackend, default_runner)

R = ASTRunner()


def run(src, **kw):
    return R.run(src, **kw)


def test_basic_program():
    r = run("def f(x):\n    return [i*2 for i in range(x) if i % 2 == 0]\nprint(f(6))\nprint(f'{3.14159:.2f}', 'ab'.upper(), {'a': 1}.get('a'))")
    assert r.ok and r.stdout == "[0, 4, 8]\n3.14 AB 1\n"


def test_calls_and_dicts_and_sorting():
    src = "def top(d):\n    return sorted(d.keys(), key=lambda_free)\n"
    r = run("def lf(k):\n    return k\ndef top(xs):\n    return sorted(xs, key=lf, reverse=True)\n",
            calls=[CallSpec("top", [[1, 3, 2]]), CallSpec("nope", [])])
    assert r.calls[0]["value"] == [3, 2, 1]
    assert not r.calls[1]["ok"]


@pytest.mark.parametrize("src", [
    "import os", "from os import path", "__import__('os')", "import sys",
    "open('/etc/passwd')", "exec('1')", "eval('1')", "compile('1','','exec')",
    "print(().__class__.__bases__[0].__subclasses__())",
    "x = ''.__class__", "x = (lambda: 1)()", "class A: pass",
    "getattr(1, 'real')", "globals()", "locals()", "vars()", "dir()", "input()",
    "x = [].__len__()", "x = 'a'.format", "x = 'a'.encode()", "x = '{0.__class__}'.format(1)",
    "with open('x') as f: pass", "try:\n    pass\nexcept Exception:\n    pass",
    "def f():\n    global x\n", "del x", "assert True", "raise Exception('x')",
    "async def f(): pass", "x = yield", "@d\ndef f(): pass",
    "def __init__(): pass", "_x = 1", "def f(_a): pass", "print(*[1])", "print(**{})",
    "x = {**{}}", "x = {1, 2}", "x = 1 << 2", "x = b'abc'", "x = 5j", "x = (y := 3)",
    "x = [i for i in range(3)][0].real", "import builtins",
])
def test_escape_attempts_blocked(src):
    r = run(src)
    assert not r.ok
    assert r.error["kind"] in ("forbidden", "runtime", "syntax")
    assert r.stdout == ""


def test_host_never_uses_exec_eval_compile_open():
    """Static guard: no module in the package calls exec/eval/compile/open/__import__."""
    import ast, pathlib
    pkg = pathlib.Path(__file__).resolve().parents[1]
    banned = {"exec", "eval", "compile", "open", "__import__"}
    for f in pkg.glob("*.py"):
        if f.name == "cli.py":          # operator-side CLI may open a batch file
            continue
        for node in ast.walk(ast.parse(f.read_text())):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in banned, (f.name, node.lineno)
    for f in pkg.glob("*.py"):
        for node in ast.walk(ast.parse(f.read_text())):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] + [getattr(node, "module", "") or ""]
                assert not any(n.split(".")[0] in {"subprocess", "ctypes", "pickle", "socket"} for n in names), (f.name, names)


def test_infinite_loop_capped():
    r = run("while True:\n    pass")
    assert not r.ok and r.error["kind"] == "limit"
    r = run("x = 0\nwhile x >= 0:\n    x += 1")
    assert r.error["kind"] == "limit"


def test_recursion_capped():
    r = run("def f(n):\n    return f(n + 1)\nf(0)")
    assert r.error["kind"] == "limit" and "recursion" in r.error["message"]


@pytest.mark.parametrize("src", [
    "x = 'a' * 10**9", "x = [0] * 10**9", "x = 9 ** 9 ** 9", "x = 2 ** 100000",
    "s = 'x'\nfor i in range(40):\n    s = s + s", "x = list(range(10**8))",
    "l = []\nfor i in range(100000):\n    l.append(i)",
    "x = f'{1:99999999d}'", "print('a' * 99999)\nprint('a' * 99999)",
    "l = [1]\nwhile True:\n    l = l + l",
])
def test_memory_and_output_capped(src):
    r = run(src)
    assert not r.ok and r.error["kind"] == "limit", r


def test_time_limit():
    lim = Limits(max_steps=10**9, max_seconds=0.2, max_total_alloc=10**9)
    r = R.run("x = 0\nwhile True:\n    x += 1", limits=lim)
    assert not r.ok and "time" in r.error["message"]


def test_runtime_errors_are_contained():
    for src in ("1/0", "x = [][1]", "x = {}['k']", "x = undefined_name", "x = 1 + 'a'", "int('zz')", "f = 1\nf()"):
        r = run(src)
        assert not r.ok and r.error["kind"] == "runtime"


def test_syntax_error_and_oversize():
    assert run("def (").error["kind"] == "syntax"
    assert run("x = 1\n" * 10000).error["kind"] == "limit"


def test_no_state_leaks_between_runs():
    run("x = 5")
    assert run("print(x)").error["kind"] == "runtime"


def test_backend_protocol_and_wasm_stub():
    assert isinstance(default_runner(), RunnerBackend)
    w = WasmRunner()
    assert w.name == "wasm" and isinstance(WasmRunner.available(), bool)
    with pytest.raises(BackendUnavailable):
        w.run("print(1)")
