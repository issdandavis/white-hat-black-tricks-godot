"""Tests for shot_diff. Synthetic fixtures only, plus an optional real-art test."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

import shot_diff as sd

ART = Path("/workspace/college-hacker-game/screenshots-art")


def _solid(path: Path, color, size=(32, 24)) -> Path:
    Image.new("RGB", size, color).save(path)
    return path


def _paint(path: Path, color, size=(32, 24), box=None, box_color=None) -> Path:
    im = Image.new("RGB", size, color)
    if box is not None:
        draw_color = box_color if box_color is not None else (255, 0, 0)
        x0, y0, x1, y1 = box
        for y in range(y0, y1):
            for x in range(x0, x1):
                im.putpixel((x, y), draw_color)
    im.save(path)
    return path


def _folders(tmp_path: Path, base_files, cand_files):
    b = tmp_path / "base"
    c = tmp_path / "cand"
    b.mkdir()
    c.mkdir()
    for name, fn in base_files.items():
        fn(b / name)
    for name, fn in cand_files.items():
        fn(c / name)
    return b, c


def test_identical_images_are_clean(tmp_path):
    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (40, 80, 120))},
        {"a.png": lambda p: _solid(p, (40, 80, 120))},
    )
    out = tmp_path / "out"
    rc = sd.main([str(b), str(c), "--out", str(out), "--percent", "1", "--ssim", "0.95"])
    assert rc == 0
    report = json.loads((out / "shot-diff.json").read_text())
    assert report["summary"]["failed"] is False
    assert report["summary"]["compared"] == 1
    assert report["summary"]["regressions"] == 0
    pair = report["comparisons"][0]
    assert pair["diff_pct"] == 0.0
    assert pair["ssim"] == pytest.approx(1.0, abs=1e-6)
    assert (out / "contact_sheet.png").is_file()
    assert (out / pair["heatmap"]).is_file()
    assert (out / pair["sidebyside"]).is_file()
    Image.open(out / "contact_sheet.png").verify()


def test_small_change_below_threshold_is_ok(tmp_path):
    # One pixel in 32x24 = 0.130%, under a 1% gate. Tolerance 0 so it counts.
    def make_base(p):
        return _solid(p, (10, 10, 10), (32, 24))

    def make_cand(p):
        im = Image.new("RGB", (32, 24), (10, 10, 10))
        im.putpixel((0, 0), (255, 255, 255))
        im.save(p)

    b, c = _folders(tmp_path, {"a.png": make_base}, {"a.png": make_cand})
    out = tmp_path / "out"
    rc = sd.main([str(b), str(c), "--out", str(out), "--percent", "1", "--ssim", "0",
                  "--tolerance", "0"])
    assert rc == 0
    pair = json.loads((out / "shot-diff.json").read_text())["comparisons"][0]
    assert pair["changed_pixels"] == 1
    assert pair["diff_pct"] == pytest.approx(100.0 / (32 * 24), rel=1e-6)
    assert pair["status"] == "ok"


def test_change_above_percent_threshold_is_regression(tmp_path, capsys):
    def make_cand(p):
        return _paint(p, (0, 0, 0), (32, 24), box=(0, 0, 16, 24), box_color=(255, 0, 0))

    b, c = _folders(
        tmp_path,
        {"scene.png": lambda p: _solid(p, (0, 0, 0), (32, 24))},
        {"scene.png": make_cand},
    )
    out = tmp_path / "out"
    rc = sd.main([str(b), str(c), "--out", str(out), "--percent", "1", "--ssim", "0",
                  "--tolerance", "0"])
    assert rc == 1
    md = capsys.readouterr().out
    assert md.startswith("# Screenshot visual diff")
    assert "**FAIL**" in md
    assert "scene.png" in md
    pair = json.loads((out / "shot-diff.json").read_text())["comparisons"][0]
    assert pair["status"] == "regression"
    assert pair["pixel_flag"] is True
    assert pair["diff_pct"] == pytest.approx(50.0, abs=0.01)


def test_tolerance_ignores_small_channel_deltas(tmp_path):
    def make_cand(p):
        # Every pixel is +5 in red — under tolerance 8, so 0% changed.
        Image.new("RGB", (16, 16), (15, 10, 10)).save(p)

    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (10, 10, 10), (16, 16))},
        {"a.png": make_cand},
    )
    out = tmp_path / "out"
    rc = sd.main([str(b), str(c), "--out", str(out), "--percent", "0.01", "--ssim", "0",
                  "--tolerance", "8"])
    assert rc == 0
    pair = json.loads((out / "shot-diff.json").read_text())["comparisons"][0]
    assert pair["changed_pixels"] == 0
    assert pair["diff_pct"] == 0.0
    assert pair["mean_abs"] == pytest.approx(5.0 / 3.0, rel=1e-6)


def test_ssim_drops_as_difference_grows():
    a = np.zeros((48, 48, 3), dtype=np.uint8)
    a[:] = 40
    b = a.copy()
    assert sd.ssim_luma(a, b) == pytest.approx(1.0, abs=1e-6)
    mid = a.copy()
    mid[10:20, 10:20] = 200
    big = a.copy()
    big[:] = 200
    s_mid = sd.ssim_luma(a, mid)
    s_big = sd.ssim_luma(a, big)
    assert 0.0 <= s_big < s_mid < 1.0


def test_ssim_threshold_flags_even_when_percent_does_not(tmp_path):
    # A soft global shift can keep changed-pixel % at 0 with a high tolerance
    # while SSIM still drops.
    def make_cand(p):
        Image.new("RGB", (48, 48), (80, 80, 80)).save(p)

    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (20, 20, 20), (48, 48))},
        {"a.png": make_cand},
    )
    out = tmp_path / "out"
    # tolerance 255 => 0% pixels "changed"; SSIM will be well below 0.99
    rc = sd.main([str(b), str(c), "--out", str(out), "--percent", "100", "--ssim", "0.99",
                  "--tolerance", "255", "--combine", "any"])
    assert rc == 1
    pair = json.loads((out / "shot-diff.json").read_text())["comparisons"][0]
    assert pair["pixel_flag"] is False
    assert pair["ssim_flag"] is True
    assert pair["status"] == "regression"


def test_combine_all_requires_both_thresholds(tmp_path):
    def make_cand(p):
        return _paint(p, (0, 0, 0), (32, 32), box=(0, 0, 16, 32), box_color=(255, 0, 0))

    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (0, 0, 0), (32, 32))},
        {"a.png": make_cand},
    )
    out1 = tmp_path / "out1"
    # percent trips, but SSIM min is 0.0 (disabled? we need a very low min so ssim_flag is false)
    # SSIM of a 50% paint will be < 1 but likely > 0.2. Use ssim min 0.01 so it does not flag.
    rc_all = sd.main([str(b), str(c), "--out", str(out1), "--percent", "1", "--ssim", "0.01",
                      "--tolerance", "0", "--combine", "all"])
    assert rc_all == 0
    out2 = tmp_path / "out2"
    rc_any = sd.main([str(b), str(c), "--out", str(out2), "--percent", "1", "--ssim", "0.01",
                      "--tolerance", "0", "--combine", "any"])
    assert rc_any == 1


def test_size_mismatch_resized_metrics_and_flag(tmp_path):
    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (0, 128, 0), (32, 24))},
        {"a.png": lambda p: _solid(p, (0, 128, 0), (16, 12))},
    )
    out = tmp_path / "out"
    # Same color, resized — should be near-identical after resize, not a pixel regression.
    rc = sd.main([str(b), str(c), "--out", str(out), "--percent", "5", "--ssim", "0.5"])
    assert rc == 0
    pair = json.loads((out / "shot-diff.json").read_text())["comparisons"][0]
    assert pair["size_mismatch"] is True
    assert pair["compared_size"] == [32, 24]
    assert pair["status"] == "ok"

    out2 = tmp_path / "out2"
    rc2 = sd.main([str(b), str(c), "--out", str(out2), "--percent", "5", "--ssim", "0.5",
                   "--fail-on-size-mismatch"])
    assert rc2 == 1
    pair2 = json.loads((out2 / "shot-diff.json").read_text())["comparisons"][0]
    assert pair2["status"] == "regression"


def test_no_resize_skips_metrics(tmp_path):
    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (0, 0, 0), (32, 24))},
        {"a.png": lambda p: _solid(p, (255, 0, 0), (16, 12))},
    )
    out = tmp_path / "out"
    rc = sd.main([str(b), str(c), "--out", str(out), "--percent", "1", "--ssim", "0.95",
                  "--no-resize"])
    # Without fail-on-size-mismatch, a skipped pair is not a regression.
    assert rc == 0
    pair = json.loads((out / "shot-diff.json").read_text())["comparisons"][0]
    assert pair["status"] == "size_mismatch"
    assert pair["diff_pct"] is None
    assert pair["ssim"] is None


def test_missing_images_listed_but_pass_by_default(tmp_path, capsys):
    b, c = _folders(
        tmp_path,
        {
            "keep.png": lambda p: _solid(p, (1, 2, 3)),
            "only_base.png": lambda p: _solid(p, (4, 5, 6)),
        },
        {
            "keep.png": lambda p: _solid(p, (1, 2, 3)),
            "only_cand.png": lambda p: _solid(p, (7, 8, 9)),
        },
    )
    out = tmp_path / "out"
    rc = sd.main([str(b), str(c), "--out", str(out)])
    md = capsys.readouterr().out
    assert rc == 0
    assert "only_base.png" in md
    assert "only_cand.png" in md
    assert "Missing from candidate" in md
    assert "Missing from baseline" in md
    data = json.loads((out / "shot-diff.json").read_text())
    assert data["summary"]["missing_from_candidate"] == 1
    assert data["summary"]["missing_from_baseline"] == 1

    capsys.readouterr()
    rc2 = sd.main([str(b), str(c), "--out", str(tmp_path / "out2"), "--fail-on-missing"])
    assert rc2 == 1


def test_non_image_files_are_ignored(tmp_path, capsys):
    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (1, 1, 1))},
        {"a.png": lambda p: _solid(p, (1, 1, 1))},
    )
    (b / "notes.txt").write_text("hello")
    (c / "clip.mp4").write_bytes(b"not-a-video")
    out = tmp_path / "out"
    rc = sd.main([str(b), str(c), "--out", str(out)])
    md = capsys.readouterr().out
    assert rc == 0
    assert "notes.txt" in md
    assert "clip.mp4" in md
    assert "Ignored non-image files" in md


def test_name_regex_strip_and_replace(tmp_path):
    b, c = _folders(
        tmp_path,
        {"01_before_cafe.png": lambda p: _solid(p, (10, 10, 10))},
        {"01_after_cafe.png": lambda p: _solid(p, (10, 10, 10))},
    )
    out = tmp_path / "out"
    rc = sd.main([
        str(b), str(c), "--out", str(out),
        "--name-regex", "_(?:before|after)_", "--name-replace", "_",
    ])
    assert rc == 0
    data = json.loads((out / "shot-diff.json").read_text())
    assert data["summary"]["compared"] == 1
    assert data["comparisons"][0]["key"] == "01_cafe.png"


def test_name_regex_capture_groups(tmp_path):
    b, c = _folders(
        tmp_path,
        {"v1_town_gate.png": lambda p: _solid(p, (1, 1, 1))},
        {"v2_town_gate.png": lambda p: _solid(p, (1, 1, 1))},
    )
    out = tmp_path / "out"
    rc = sd.main([
        str(b), str(c), "--out", str(out),
        "--name-regex", r"^v\d+_(.+)$",
    ])
    assert rc == 0
    data = json.loads((out / "shot-diff.json").read_text())
    assert data["comparisons"][0]["key"] == "town_gate.png"


def test_duplicate_keys_after_normalize_are_bad_input(tmp_path, capsys):
    b = tmp_path / "base"
    b.mkdir()
    _solid(b / "01_before_cafe.png", (1, 1, 1))
    _solid(b / "01_after_cafe.png", (2, 2, 2))
    c = tmp_path / "cand"
    c.mkdir()
    _solid(c / "01_cafe.png", (1, 1, 1))
    rc = sd.main([
        str(b), str(c), "--out", str(tmp_path / "out"),
        "--name-regex", "_(?:before|after)_", "--name-replace", "_",
    ])
    assert rc == 2
    err = capsys.readouterr().err
    assert err.startswith("shot_diff: error:")
    assert "same key" in err


def test_cli_bad_input(tmp_path, capsys):
    missing = tmp_path / "nope"
    rc = sd.main([str(missing), str(missing), "--out", str(tmp_path / "out")])
    assert rc == 2
    err = capsys.readouterr().err
    assert err.startswith("shot_diff: error:")
    assert "not found" in err

    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (1, 1, 1))},
        {"a.png": lambda p: _solid(p, (1, 1, 1))},
    )
    assert sd.main([str(b), str(c), "--out", str(tmp_path / "o1"), "--percent", "-1"]) == 2
    assert "percent" in capsys.readouterr().err
    assert sd.main([str(b), str(c), "--out", str(tmp_path / "o2"), "--percent", "0", "--ssim", "0"]) == 2
    assert "at least one" in capsys.readouterr().err
    assert sd.main([str(b), str(c), "--out", str(tmp_path / "o3"), "--ssim", "1.5"]) == 2
    assert "ssim" in capsys.readouterr().err
    assert sd.main([str(b), str(c), "--out", str(tmp_path / "o4"), "--name-replace", "_"]) == 2
    assert "name-replace" in capsys.readouterr().err

    empty_b, empty_c = tmp_path / "eb", tmp_path / "ec"
    empty_b.mkdir()
    empty_c.mkdir()
    (empty_b / "readme.txt").write_text("no images")
    assert sd.main([str(empty_b), str(empty_c), "--out", str(tmp_path / "o5")]) == 2
    assert "no images" in capsys.readouterr().err


def test_cli_json_and_md_out(tmp_path, capsys):
    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (0, 0, 0))},
        {"a.png": lambda p: _paint(p, (0, 0, 0), box=(0, 0, 16, 24), box_color=(255, 0, 0))},
    )
    js_path = tmp_path / "custom" / "r.json"
    md_path = tmp_path / "custom" / "r.md"
    out = tmp_path / "out"
    rc = sd.main([
        str(b), str(c), "--out", str(out), "--percent", "1", "--ssim", "0",
        "--tolerance", "0", "--json",
        "--json-out", str(js_path), "--md-out", str(md_path),
    ])
    assert rc == 1
    stdout = capsys.readouterr().out
    data = json.loads(stdout)
    assert data["summary"]["regressions"] == 1
    assert js_path.read_text() == stdout
    assert md_path.read_text().startswith("# Screenshot visual diff")
    assert (out / "shot-diff.md").read_text().startswith("# Screenshot visual diff")


def test_fail_if_no_overlap(tmp_path):
    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (1, 1, 1))},
        {"b.png": lambda p: _solid(p, (1, 1, 1))},
    )
    assert sd.main([str(b), str(c), "--out", str(tmp_path / "o1")]) == 0
    assert sd.main([str(b), str(c), "--out", str(tmp_path / "o2"), "--fail-if-no-overlap"]) == 1


def test_recursive_keys_include_subpaths(tmp_path):
    b = tmp_path / "base"
    c = tmp_path / "cand"
    (b / "town").mkdir(parents=True)
    (c / "town").mkdir(parents=True)
    _solid(b / "town" / "gate.png", (1, 2, 3))
    _solid(c / "town" / "gate.png", (1, 2, 3))
    _solid(b / "root.png", (4, 5, 6))  # only at top level of base
    out = tmp_path / "out"
    # Without recursive, only root-level files (none matching except we only put root in base)
    rc = sd.main([str(b), str(c), "--out", str(out)])
    data = json.loads((out / "shot-diff.json").read_text())
    assert data["summary"]["compared"] == 0
    out2 = tmp_path / "out2"
    rc2 = sd.main([str(b), str(c), "--out", str(out2), "--recursive"])
    assert rc2 == 0
    data2 = json.loads((out2 / "shot-diff.json").read_text())
    assert data2["summary"]["compared"] == 1
    assert data2["comparisons"][0]["key"] == "town/gate.png"


def test_heatmap_highlights_changed_region(tmp_path):
    def make_cand(p):
        return _paint(p, (0, 0, 0), (40, 30), box=(20, 0, 40, 30), box_color=(255, 255, 255))

    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (0, 0, 0), (40, 30))},
        {"a.png": make_cand},
    )
    out = tmp_path / "out"
    assert sd.main([str(b), str(c), "--out", str(out), "--percent", "1", "--tolerance", "0",
                    "--ssim", "0"]) == 1
    heat = Image.open(out / "diffs" / "a_heatmap.png")
    arr = np.asarray(heat)
    # Left half should stay dark; right half should be hot (high red).
    left = arr[:, :20]
    right = arr[:, 20:]
    assert left[:, :, 0].mean() < 20
    assert right[:, :, 0].mean() > 200


def test_normalize_key_rejects_bad_regex():
    with pytest.raises(sd.InputError, match="invalid --name-regex"):
        sd.normalize_key("a.png", pattern="(")


def test_normalize_key_empty_result():
    with pytest.raises(sd.InputError, match="empty key"):
        sd.normalize_key("foo.png", pattern="foo", replace="")


def test_labels_appear_in_markdown(tmp_path, capsys):
    b, c = _folders(
        tmp_path,
        {"a.png": lambda p: _solid(p, (1, 1, 1))},
        {"a.png": lambda p: _solid(p, (1, 1, 1))},
    )
    sd.main([
        str(b), str(c), "--out", str(tmp_path / "out"),
        "--baseline-label", "v8 shots", "--candidate-label", "v9 shots",
    ])
    md = capsys.readouterr().out
    assert "v8 shots" in md
    assert "v9 shots" in md


def test_rgba_composites_onto_white(tmp_path):
    b = tmp_path / "base"
    c = tmp_path / "cand"
    b.mkdir()
    c.mkdir()
    Image.new("RGBA", (16, 16), (255, 0, 0, 0)).save(b / "a.png")  # fully transparent
    Image.new("RGB", (16, 16), (255, 255, 255)).save(c / "a.png")  # opaque white
    out = tmp_path / "out"
    rc = sd.main([str(b), str(c), "--out", str(out), "--percent", "1", "--ssim", "0",
                  "--tolerance", "0"])
    # Transparent red composited on white == white, so this should be clean.
    assert rc == 0
    pair = json.loads((out / "shot-diff.json").read_text())["comparisons"][0]
    assert pair["diff_pct"] == 0.0


@pytest.mark.skipif(not ART.is_dir(), reason="screenshots-art not present")
def test_real_art_folder_before_after_pairs(tmp_path, capsys):
    """Split screenshots-art into before/after folders and compare a real set."""
    befores = sorted(ART.glob("*_before_*.png"))
    afters = {p.name.replace("_before_", "_after_"): p for p in befores}
    # Build two folders with normalized names (01_cafe_row_morning.png, ...).
    base = tmp_path / "art_before"
    cand = tmp_path / "art_after"
    base.mkdir()
    cand.mkdir()
    matched = 0
    for before in befores:
        after_name = before.name.replace("_before_", "_after_")
        after = ART / after_name
        if not after.is_file():
            continue
        key = before.name.replace("_before_", "_")
        # Symlink so we don't copy multi-MB PNGs.
        (base / key).symlink_to(before)
        (cand / key).symlink_to(after)
        matched += 1
    assert matched >= 8
    # Leave the two after-only golden-hour shots out of cand? They're after-only
    # (no before). Add them to candidate under normalized names to exercise missing.
    for extra in ART.glob("09_after_*.png"):
        (cand / extra.name.replace("_after_", "_")).symlink_to(extra)
    for extra in ART.glob("10_after_*.png"):
        (cand / extra.name.replace("_after_", "_")).symlink_to(extra)

    out = tmp_path / "out"
    rc = sd.main([
        str(base), str(cand), "--out", str(out),
        "--baseline-label", "art before", "--candidate-label", "art after",
        "--percent", "1", "--ssim", "0.95", "--tolerance", "8",
        "--contact-limit", "8", "--thumb-width", "240",
    ])
    # These are real art revisions — they should differ and fail the default gate.
    assert rc == 1
    md = capsys.readouterr().out
    assert "**FAIL**" in md
    data = json.loads((out / "shot-diff.json").read_text())
    assert data["summary"]["compared"] == matched
    assert data["summary"]["regressions"] >= 1
    assert data["summary"]["missing_from_baseline"] == 2
    assert (out / "contact_sheet.png").is_file()
    im = Image.open(out / "contact_sheet.png")
    assert im.size[0] >= 240 * 3
    assert im.size[1] >= 200
