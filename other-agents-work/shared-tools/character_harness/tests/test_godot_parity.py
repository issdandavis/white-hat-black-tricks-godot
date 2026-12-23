"""Headless Godot parity. Skipped when Godot is missing or another Godot process is running (never fights Gamer Grok's builds)."""
import pytest
from conftest import SAMPLE

from charharness import build_context, load_package
from charharness import godot as G


def _skip_reason():
    try:
        G.gh.resolve_godot(None)
    except Exception as e:      # noqa: BLE001
        return f"no godot: {e}"
    busy = G.godot_busy()
    return f"godot busy: {busy.splitlines()[0][:60]}" if busy else ""


def test_busy_detection_returns_string():
    assert isinstance(G.godot_busy(), str)


def test_godot_missing_is_a_skip_advisory_not_failure(ctx):
    out = G.check_godot(ctx, ctx.pkg.spec, 1, "D1 06:00", {}, godot_bin="/nonexistent/godot")
    assert len(out) == 1 and out[0].ok and out[0].warn


def test_godot_matches_python(ctx):
    why = _skip_reason()
    if why:
        pytest.skip(why)
    spec = dict(ctx.pkg.spec)
    spec["godot"] = {"seeds": [3]}
    out = G.check_godot(ctx, spec, 2, "D1 06:00", {})
    bad = [c.name + ": " + c.detail for c in out if not c.ok and not c.warn]
    assert out and not bad, bad
    assert any("parity_with_python" in c.name and c.ok for c in out)
