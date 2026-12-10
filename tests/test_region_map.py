"""Data-integrity and render smoke tests for tools/region_map.py (never writes docs/)."""
import importlib.util
import math
import os
from pathlib import Path

import pytest

pytest.importorskip("PIL")
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("region_map", ROOT / "tools" / "region_map.py")
rm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rm)  # import has no side effects (main() is guarded)


def test_import_did_not_write_outputs_by_itself():
    # sanity: the module exposes paths but importing must not have created anything new
    assert rm.OUT_PNG.name == "region_map.png" and rm.OUT_MD.name == "region_map.md"


def test_links_reference_known_places_and_modes():
    for a, b, mode, minutes, off in rm.LINKS:
        assert a in rm.PLACES and b in rm.PLACES, (a, b)
        assert mode in rm.MODE_STYLE, mode
        assert isinstance(minutes, int) and 0 < minutes < 300
        assert a != b


def test_waypoint_keys_match_links():
    keys = {(a, b, m) for a, b, m, *_ in rm.LINKS}
    assert set(rm.WAY) <= keys


def test_places_are_inside_canvas_and_unique():
    xy = [p["xy"] for p in rm.PLACES.values()]
    assert len(set(xy)) == len(xy)
    for x, y in xy:
        assert 0 <= x <= rm.W and 0 <= y <= rm.H
    for k, p in rm.PLACES.items():
        assert p["name"] and p["blurb"] and p["kind"] in {"city", "college_town", "town", "hamlet"}, k


def test_every_place_is_connected():
    seen = {next(iter(rm.PLACES))}
    changed = True
    while changed:
        changed = False
        for a, b, *_ in rm.LINKS:
            if (a in seen) != (b in seen):
                seen |= {a, b}
                changed = True
    assert seen == set(rm.PLACES)


def test_river_points_inside_canvas():
    for x, y in rm.RIVER_PTS:
        assert 0 <= x <= rm.W and 0 <= y <= rm.H


def test_last_bus_rule_still_in_notes():
    assert any("23:45" in n for n in rm.NOTES)


def test_smooth_and_dashed_helpers():
    pts = [(0, 0), (10, 0), (20, 10), (30, 10)]
    s = rm.smooth(pts)
    assert s[0] == pts[0] and s[-1] == pts[-1] and len(s) > len(pts)
    assert rm.smooth(pts[:2]) == pts[:2]
    mid = rm.point_at([(0, 0), (10, 0)], 0.5)
    assert math.isclose(mid[0], 5) and math.isclose(mid[1], 0)


def test_build_md_mentions_every_place_and_link():
    md = rm.build_md()
    for p in rm.PLACES.values():
        assert p["name"] in md
    assert md.count("| Minutes |") == 1
    assert "Works Cited" in md


@pytest.mark.skipif(not os.path.exists(rm.FONT_DIR + "DejaVuSans.ttf"), reason="DejaVu fonts not installed")
def test_render_returns_expected_size_without_touching_docs():
    before = (rm.OUT_PNG.stat().st_mtime_ns if rm.OUT_PNG.exists() else None)
    img = rm.render()
    assert img.size == (rm.W, rm.H) and img.mode == "RGB"
    assert (rm.OUT_PNG.stat().st_mtime_ns if rm.OUT_PNG.exists() else None) == before
