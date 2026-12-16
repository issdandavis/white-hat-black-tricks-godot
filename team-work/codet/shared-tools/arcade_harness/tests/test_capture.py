import json

from arcadeh import FRAMES_SCHEMA
from arcadeh.capture import FRAME_BUDGET, capture
from arcadeh.ladder import SimSpec


def test_frames_index_schema(default_capture):
    idx = json.loads((default_capture / "frames.json").read_text())
    assert idx["schema"] == FRAMES_SCHEMA and idx["size"] == [480, 270]
    moments = {f["moment"] for f in idx["frames"]}
    assert {"start", "idle_hud", "peak_action", "hit", "end_score"} <= moments
    assert len(idx["tell_strips"]) == 10
    for s in idx["tell_strips"]:
        assert len(s["files"]) == 7 and s["truth_index"] == 3 and s["ticks"][3] == s["tell_tick"]
        assert len(s["tell_boxes"]) == 7
    assert {h["scale"] for h in idx["hud"]} == {1.0, 0.5}
    assert set(idx["impact"]) == {"A", "B"} and idx["impact"]["A"]["hitstop_frames"] == 4
    assert idx["frame_count"] <= FRAME_BUDGET
    for rel in [f["file"] for f in idx["frames"]] + [x for s in idx["tell_strips"] for x in s["files"]]:
        assert (default_capture / rel).is_file()
    assert (default_capture / "contact_sheet.png").is_file()


def test_capture_is_deterministic(tmp_path, spec):
    a, b = tmp_path / "a", tmp_path / "b"
    capture(spec, 5, a, strips=3)
    capture(spec, 5, b, strips=3)
    for f in sorted((a / "frames").iterdir()):
        assert f.read_bytes() == (b / "frames" / f.name).read_bytes()


def test_tell_strip_shows_tell_only_from_onset(default_capture):
    from PIL import Image, ImageChops
    idx = json.loads((default_capture / "frames.json").read_text())
    s = idx["tell_strips"][1]
    im = [Image.open(default_capture / f).convert("RGB").crop((0, 26, 480, 250)) for f in s["files"]]
    before = ImageChops.difference(im[2], im[1]).getbbox()
    at = ImageChops.difference(im[3], im[2]).getbbox()
    assert at is not None
    if before is not None:   # only ambient drift before the onset
        assert (before[2] - before[0]) * (before[3] - before[1]) < (at[2] - at[0]) * (at[3] - at[1])


def test_capture_via_stdio_matches_builtin(tmp_path, spec, stdio_spec):
    a, b = tmp_path / "a", tmp_path / "b"
    capture(spec, 2, a, strips=2)
    capture(stdio_spec, 2, b, strips=2)
    assert json.loads((a / "frames.json").read_text())["tell_strips"] == json.loads((b / "frames.json").read_text())["tell_strips"]
    assert (a / "frames" / "start.png").read_bytes() == (b / "frames" / "start.png").read_bytes()
