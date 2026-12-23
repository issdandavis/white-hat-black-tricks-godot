"""Read `const NAME := <literal>` values out of a GDScript file (read-only).

Only literal data is supported: numbers, strings, true/false/null, arrays and
dictionaries with literal keys. That is exactly what tools/town_map.py writes
into godot_slice/scripts/town_data.gd.
"""
from __future__ import annotations

import ast
import re
from typing import Any, Dict

_CONST_RE = re.compile(r"^const\s+([A-Z_][A-Z0-9_]*)\s*(?::=|=|:\s*\w+\s*=)\s*(.+)$")


class GDParseError(ValueError):
    pass


def _to_python(src: str) -> str:
    out = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c == '"' or c == "'":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1])
            i = j + 1
            continue
        m = re.match(r"[A-Za-z_][A-Za-z0-9_]*", src[i:])
        if m:
            word = m.group(0)
            out.append({"true": "True", "false": "False", "null": "None"}.get(word, word))
            i += len(word)
            continue
        out.append(c)
        i += 1
    return "".join(out)


def parse_literal(src: str) -> Any:
    try:
        return ast.literal_eval(_to_python(src.strip()))
    except (ValueError, SyntaxError) as e:
        raise GDParseError("not a GDScript literal: %s... (%s)" % (src[:60], e))


def parse_consts(text: str) -> Dict[str, Any]:
    """Return {NAME: value} for every single-line literal const in `text`."""
    out: Dict[str, Any] = {}
    for line in text.splitlines():
        m = _CONST_RE.match(line.strip())
        if not m:
            continue
        try:
            out[m.group(1)] = parse_literal(m.group(2))
        except GDParseError:
            continue  # expressions (Color(...), preload(...)) are skipped on purpose
    return out


def parse_file(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return parse_consts(f.read())


_VEC = r"Vector3\(\s*([^()]*?)\s*\)"
_ROUTE_ADD = re.compile(r"route\.add\(\s*" + _VEC + r"\s*,\s*" + _VEC + r"\s*,\s*\"(\w+)\"")
_ROUTE_BOX = re.compile(r"route\.add_box_top\(\s*" + _VEC + r"\s*,\s*" + _VEC + r"\s*,\s*\"(\w+)\"")


def _eval_num(expr: str, symbols: Dict[str, float]) -> float:
    e = expr.strip()
    for k, v in symbols.items():
        e = e.replace(k, repr(float(v)))
    if not re.fullmatch(r"[0-9eE+\-*/(). ]+", e):
        raise GDParseError("non-literal expression: " + expr)
    node = ast.parse(e, mode="eval")
    for sub in ast.walk(node):
        if not isinstance(sub, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
                                ast.Mult, ast.Div, ast.USub, ast.UAdd)):
            raise GDParseError("unsafe expression: " + expr)
    return float(eval(compile(node, "<gd>", "eval"), {"__builtins__": {}}, {}))


def _vec(s: str, symbols: Dict[str, float]):
    parts = [p for p in s.split(",")]
    if len(parts) != 3:
        raise GDParseError("bad Vector3: " + s)
    return [_eval_num(p, symbols) for p in parts]


def literal_route_edges(text: str, symbols: Dict[str, float]) -> list:
    """Find `route.add(Vector3(..), Vector3(..), "kind")` and `route.add_box_top(...)` calls whose
    arguments are numeric literals (optionally using known symbols such as WorldBuilder.FLOOR_Y).
    Returns [{a, b, kind, line, source:"add"|"box_top"}]."""
    edges = []
    for ln, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("#"):
            continue
        for m in _ROUTE_ADD.finditer(line):
            try:
                a, b = _vec(m.group(1), symbols), _vec(m.group(2), symbols)
            except GDParseError:
                continue
            edges.append({"a": a, "b": b, "kind": m.group(3), "line": ln, "source": "add"})
        for m in _ROUTE_BOX.finditer(line):
            try:
                c, s = _vec(m.group(1), symbols), _vec(m.group(2), symbols)
            except GDParseError:
                continue
            y = c[1] + s[1] * 0.5
            hx, hz = s[0] * 0.5, s[2] * 0.5
            pts = [[c[0] - hx, y, c[2] - hz], [c[0] + hx, y, c[2] - hz], [c[0] + hx, y, c[2] + hz], [c[0] - hx, y, c[2] + hz]]
            for i in range(4):
                edges.append({"a": pts[i], "b": pts[(i + 1) % 4], "kind": m.group(3), "line": ln, "source": "box_top",
                              "box": {"center": c, "size": s}})
    return edges
