"""A small, dependency-free JSON Schema validator (the subset our schema files use).

Supported keywords: allOf, not, type, enum, const, properties, required, additionalProperties (bool or schema),
patternProperties, minProperties, items, minItems, maxItems, uniqueItems, minimum, maximum,
minLength, maxLength, pattern, $ref (local "#/$defs/..."). Unknown keywords (description, title, $id ...)
are ignored. If the real ``jsonschema`` package is installed, tests cross-check against it.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

from .errors import Issue

_TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "null": lambda v: v is None,
}

_RE_CACHE: Dict[str, "re.Pattern[str]"] = {}


def _re(p: str) -> "re.Pattern[str]":
    if p not in _RE_CACHE:
        _RE_CACHE[p] = re.compile(p)
    return _RE_CACHE[p]


def _resolve(root: Dict[str, Any], ref: str) -> Dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"only local $ref supported, got {ref!r}")
    node: Any = root
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def _short(v: Any) -> str:
    s = repr(v)
    return s if len(s) <= 60 else s[:57] + "..."


def validate(instance: Any, schema: Dict[str, Any], root: Dict[str, Any] = None, path: str = "$") -> List[Issue]:
    """Return a list of Issues (empty means valid)."""
    root = schema if root is None else root
    out: List[Issue] = []
    if "$ref" in schema:
        out.extend(validate(instance, _resolve(root, schema["$ref"]), root, path))
    for sub in schema.get("allOf", []):
        out.extend(validate(instance, sub, root, path))
    if "not" in schema and not validate(instance, schema["not"], root, path):
        reason = schema["not"].get("enum")
        if reason and "player" in reason:
            out.append(Issue(path, f"{_short(instance)} targets the player; HARD RULE: NPCs never follow Jules (the player)"))
        else:
            out.append(Issue(path, f"{_short(instance)} is not allowed here" + (f" (forbidden: {reason})" if reason else "")))
    if out:
        return out
    if "const" in schema and instance != schema["const"]:
        why = schema.get("description", "")
        out.append(Issue(path, f"must be {schema['const']!r}, got {_short(instance)}" + (f"; {why}" if "HARD RULE" in why else "")))
        return out
    if "enum" in schema and instance not in schema["enum"]:
        out.append(Issue(path, f"must be one of {schema['enum']}, got {_short(instance)}"))
        return out
    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(_TYPES[x](instance) for x in types):
            out.append(Issue(path, f"expected {' or '.join(types)}, got {type(instance).__name__} {_short(instance)}"))
            return out
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            out.append(Issue(path, f"must be >= {schema['minimum']}, got {instance}"))
        if "maximum" in schema and instance > schema["maximum"]:
            out.append(Issue(path, f"must be <= {schema['maximum']}, got {instance}"))
    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            out.append(Issue(path, f"must have at least {schema['minLength']} character(s)"))
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            out.append(Issue(path, f"must have at most {schema['maxLength']} characters (has {len(instance)})"))
        if "pattern" in schema and not _re(schema["pattern"]).search(instance):
            out.append(Issue(path, f"{_short(instance)} does not match pattern {schema['pattern']}"))
    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            out.append(Issue(path, f"needs at least {schema['minItems']} item(s)"))
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            out.append(Issue(path, f"allows at most {schema['maxItems']} items (has {len(instance)})"))
        if schema.get("uniqueItems"):
            seen = []
            for i, v in enumerate(instance):
                if v in seen:
                    out.append(Issue(f"{path}[{i}]", f"duplicate item {_short(v)}"))
                seen.append(v)
        if "items" in schema:
            for i, v in enumerate(instance):
                out.extend(validate(v, schema["items"], root, f"{path}[{i}]"))
    if isinstance(instance, dict):
        if "minProperties" in schema and len(instance) < schema["minProperties"]:
            out.append(Issue(path, f"needs at least {schema['minProperties']} entr(y/ies)"))
        for k in schema.get("required", []):
            if k not in instance:
                out.append(Issue(path, f"missing required field '{k}'"))
        props = schema.get("properties", {})
        pprops = schema.get("patternProperties", {})
        addl = schema.get("additionalProperties", True)
        for k, v in instance.items():
            sub = f"{path}.{k}"
            matched = False
            if k in props:
                matched = True
                out.extend(validate(v, props[k], root, sub))
            for pat, ps in pprops.items():
                if _re(pat).search(k):
                    matched = True
                    out.extend(validate(v, ps, root, sub))
            if not matched:
                if addl is False:
                    allowed = sorted(props) + [f"/{p}/" for p in pprops]
                    out.append(Issue(sub, f"unknown field '{k}' (allowed: {', '.join(allowed)})"))
                elif isinstance(addl, dict):
                    out.extend(validate(v, addl, root, sub))
    return out
