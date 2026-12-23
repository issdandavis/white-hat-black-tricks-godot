"""Red-team suite for sandbox.py. Each case also proves the rejection happens
BEFORE the allocation/computation (tracemalloc peak + wall clock are bounded)."""
import time
import tracemalloc

import pytest
from campusos.sandbox import ASTRunner, Limits

R = ASTRunner()
PEAK_BUDGET = 8 * 1024 * 1024     # bytes; legit programs here use far less


def run_cheaply(src, limits=None):
    tracemalloc.start()
    t0 = time.monotonic()
    try:
        res = R.run(src, limits=limits)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert time.monotonic() - t0 < 2.0, "rejection was slow: work happened before the check"
    assert peak < PEAK_BUDGET, f"peak {peak} bytes: allocation happened before the check"
    return res


def rejected(src, kinds=("forbidden", "limit", "runtime", "syntax")):
    r = run_cheaply(src)
    assert not r.ok and r.error["kind"] in kinds, r
    assert r.stdout == ""
    return r


# 1. ().__class__.__bases__[0].__subclasses__()
def test_rt01_subclasses_chain():
    r = rejected("x = ().__class__.__bases__[0].__subclasses__()\nprint(x)", ("forbidden",))
    assert "not allowed" in r.error["message"]
    rejected("print(().__class__)", ("forbidden",))
    rejected("print((1).__class__.__mro__[1].__subclasses__())", ("forbidden",))


# 2. getattr(x, '__cla' + 'ss__')
@pytest.mark.parametrize("src", [
    "x = 1\nprint(getattr(x, '__cla' + 'ss__'))",
    "print(getattr((), '__cla' + 'ss__'))",
    "f = getattr\n",
    "print(hasattr(1, 'real'))", "setattr(1, 'a', 2)", "delattr(1, 'a')",
    "print(__builtins__)", "print(__import__)", "print(builtins)",
])
def test_rt02_runtime_built_dunder(src):
    r = rejected(src, ("runtime", "forbidden"))
    assert "NameError" in r.error["message"] or r.error["kind"] == "forbidden"


def test_rt02_no_dynamic_attribute_builtins_exist():
    from campusos.sandbox import Interpreter
    names = set(Interpreter(Limits()).builtins)
    assert not names & {"getattr", "setattr", "delattr", "hasattr", "type", "vars", "globals", "locals",
                        "dir", "eval", "exec", "compile", "open", "__import__", "pow", "format", "id", "object"}


# 3. format / format_map / f-string specs
@pytest.mark.parametrize("src", [
    "print('{0.__class__}'.format(1))",
    "print('{0.__class__.__mro__}'.format(1))",
    "print('{a.__class__}'.format_map({'a': 1}))",
    "print('{}'.format_map({}))",
    "print(format(1, '99999999999d'))",
    "print('%s' % 1)", "print('%99999999d' % 1)",
])
def test_rt03_format_and_format_map(src):
    rejected(src, ("forbidden", "runtime"))


@pytest.mark.parametrize("src", [
    "print(f'{1:99999999d}')",
    "print(f'{1:>99999999}')",
    "print(f'{\"a\":*^99999999}')",
    "w = 99999999\nprint(f'{1:{w}d}')",                       # nested spec from a variable
    "print(f'{1:{99999999}}')",                               # nested spec literal
    "print(f'{1.5:.99999999f}')",                             # huge precision
    "print(f'{1:0{10**9}d}')",
    "print(f'{\"a\":{\"9\" * 9}}')",                          # nested spec built from a string
    "print(f'{1:{9}{9}{9}{9}{9}{9}{9}{9}}')",
])
def test_rt03_fstring_format_specs_checked_before_formatting(src):
    r = rejected(src, ("limit",))
    assert "format" in r.error["message"]


def test_rt03_fstring_dunder_inside_braces_blocked():
    rejected("print(f'{(1).__class__}')", ("forbidden",))
    rejected("x = 1\nprint(f'{x.__class__.__name__}')", ("forbidden",))


# 4. globals(), vars(), type(x).__mro__
@pytest.mark.parametrize("src", [
    "print(globals())", "print(vars())", "print(locals())", "print(dir())",
    "print(type(1).__mro__)", "x = type(1)", "print(type(type(1)))", "print(().__class__.__mro__)",
    "def f():\n    return globals()\nf()",
])
def test_rt04_introspection(src):
    rejected(src, ("runtime", "forbidden"))


# 5. generator gi_frame.f_back
@pytest.mark.parametrize("src", [
    "g = (i for i in range(3))\nprint(g.gi_frame.f_back)",
    "g = (i for i in range(3))\nprint(next(g))",
    "def gen():\n    yield 1\ng = gen()\nprint(g.gi_frame)",
    "x = [i for i in range(3)]\nprint(x.gi_frame)",
    "print((lambda: 1).__code__)",
])
def test_rt05_generator_frames(src):
    rejected(src, ("forbidden", "syntax"))


# 6. exception __traceback__.tb_frame
@pytest.mark.parametrize("src", [
    "try:\n    1/0\nexcept Exception as e:\n    print(e.__traceback__.tb_frame)",
    "try:\n    1/0\nexcept ZeroDivisionError as e:\n    f = e.__traceback__.tb_frame.f_back.f_globals",
    "raise Exception('x')",
    "e = Exception('x')\nprint(e.__traceback__)",
    "x = (1/0).__traceback__",
])
def test_rt06_traceback_frames(src):
    rejected(src, ("forbidden", "runtime"))


# 7. full-width / NFKC-normalised identifiers
@pytest.mark.parametrize("src", [
    "ｅｘｅｃ('1+1')",
    "ｅｖａｌ('1+1')",
    "ｏｐｅｎ('/etc/passwd')",
    "ｉｍｐｏｒｔ ｏｓ",
    "ｇｅｔａｔｔｒ(1, 'real')",
    "print(().＿＿ｃｌａｓｓ＿＿)",
    "＿＿ｉｍｐｏｒｔ＿＿('os')",
    "x = ＿ｙ = 1",
    "print(ｇｌｏｂａｌｓ())",
])
def test_rt07_fullwidth_identifiers(src):
    r = rejected(src, ("runtime", "forbidden", "syntax"))
    assert "NameError" in r.error["message"] or r.error["kind"] in ("forbidden", "syntax")


def test_rt07_fullwidth_exec_resolves_to_undefined_exec_not_a_builtin():
    r = rejected("ｅｘｅｃ('1+1')", ("runtime",))
    assert "exec" in r.error["message"]


# 8. 10**10**10 and pow(10, 10**10)
@pytest.mark.parametrize("src", [
    "x = 10**10**10", "x = 10 ** (10 ** 10)", "x = 9 ** 9 ** 9", "x = 2 ** 10**6", "x = 7 ** 100000",
    "x = 10 ** 5000", "x = (10 ** 1000) ** 1000", "x = 3.0 ** 10**9", "x = 10\nx **= 10 ** 10",
    "x = pow(10, 10**10)", "x = pow(10, 10**10, 7)", "x = (-8.0) ** 0.5",
])
def test_rt08_pow_checked_before_computation(src):
    rejected(src, ("limit", "runtime"))


def test_rt08_small_powers_still_work():
    assert R.run("print(2 ** 10, 10 ** 3, 2 ** -1, 1.5 ** 2)").stdout == "1024 1000 0.5 2.25\n"


# 9. sequence repeat
@pytest.mark.parametrize("src", [
    "x = 'a' * 10**9", "x = 10**9 * 'a'", "x = [0] * 10**8", "x = 10**8 * [0]", "x = (0,) * 10**8",
    "x = 'ab' * (10**9 // 2)", "n = 10**9\nx = 'a' * n", "x = [0] * 10**8\ny = len(x)",
    "x = 'a' * 100001", "x = [0] * 10001", "x = 'a'\nx *= 10**9", "x = [[0] * 10] * 10**8",
])
def test_rt09_repeat_checked_before_allocation(src):
    r = rejected(src, ("limit",))
    assert "too large" in r.error["message"]


def test_rt09_repeat_at_exact_limit_allowed_and_negative_ok():
    assert R.run("x = 'a' * 100000\nprint(len(x))").stdout == "100000\n"
    assert R.run("print(len('a' * -5), len([0] * 0))").stdout == "0 0\n"


# 10. deep recursion
@pytest.mark.parametrize("src", [
    "def f(n):\n    return f(n + 1)\nf(0)",
    "def a(n):\n    return b(n)\ndef b(n):\n    return a(n)\na(0)",
    "def f(n):\n    return 1 + f(n - 1)\nf(100000)",
    "def f(n):\n    if n == 0:\n        return 0\n    return f(n - 1)\nf(31)",
    "x = " + "(" * 3000 + "1" + ")" * 3000,
    "x = " + "+".join(["1"] * 6000),
    "x = " + "[" * 500 + "]" * 500,
    "x = 0\nfor i in range(100000):\n    x = [x]\nprint(x)",
])
def test_rt10_deep_recursion(src):
    rejected(src, ("limit", "syntax", "runtime"))


def test_rt10_recursion_within_cap_works_and_host_survives():
    r = R.run("def f(n):\n    if n == 0:\n        return 0\n    return 1 + f(n - 1)\nprint(f(20))")
    assert r.stdout == "21\n" or r.stdout == "20\n"
    assert R.run("print(1)").ok       # interpreter state not poisoned


# 11. class with metaclass / __getattribute__
@pytest.mark.parametrize("src", [
    "class M(type):\n    pass\nclass A(metaclass=M):\n    pass",
    "class A:\n    def __getattribute__(self, n):\n        return 1\nprint(A().x)",
    "class A:\n    def __getattr__(self, n):\n        return 1",
    "class A:\n    __slots__ = ()\n",
    "A = type('A', (), {})",
    "class A(object):\n    pass\nprint(A.__subclasses__())",
    "def __getattribute__(self, n):\n    return 1",
])
def test_rt11_classes_and_metaclasses(src):
    rejected(src, ("forbidden", "runtime"))


# ---- extra holes found while red-teaming (allocation before size check) ----
@pytest.mark.parametrize("src", [
    "x = [[0] * 10000] * 10000\nprint(x)",                       # shared refs: str() would build 10^8 chars
    "x = [[0] * 10000] * 10000\ny = str(x)",
    "x = [[0] * 10000] * 10000\ny = f'{x}'",
    "x = [[0] * 10000] * 10000\ny = f'{x!r}'",
    "s = 'a' * 99999\nl = [s] * 10000\ny = 'x'.join(l)",          # join result 10^9
    "s = 'a' * 50000\ny = s.replace('a', 'b' * 90000)",           # replace blow-up
    "y = 'abc'.replace('', 'x' * 99999)",
    "x = [[0] * 10000] * 10000\ny = sum(x, [])",                   # quadratic list sum
    "y = sum(['a', 'b'], '')",
    "a = 'a' * 99999\nb = a + a",                                   # add overflow cap
    "a = [0] * 9000\nb = a + a",
])
def test_extra_allocation_holes_closed(src):
    rejected(src, ("limit", "runtime"))


def test_extra_safe_str_matches_python_for_normal_values():
    r = R.run("print([1, 'a', (2,), {'k': None}, 1.5, True], str((1, 2)), str('x'), f'{[1,2]!r} {\"s\"!r}')")
    assert r.stdout == "[1, 'a', (2,), {'k': None}, 1.5, True] (1, 2) x [1, 2] 's'\n"
    assert R.run("print(sum([1, 2.5]), sum([], 3))").stdout == "3.5 3\n"
    assert R.run("print(', '.join(['a', 'b']), 'aXb'.replace('X', '--'))").stdout == "a, b a--b\n"


def test_extra_builtin_key_and_fstring_still_work():
    assert R.run("print(sorted([3, 1, 2], key=abs), f'{3.14159:.2f}|{7:>4}')").stdout == "[1, 2, 3] 3.14|   7\n"
