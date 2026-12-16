import stat
from pathlib import Path

import pytest

import godot_headless as gh
import recipe_runner as rr


def test_expand_and_unknown_placeholder():
    assert rr.expand("{renders}/work/v9.avi", {"renders": "/r"}) == "/r/work/v9.avi"
    assert rr.expand(["--tag={tag}"], {"tag": "_v9"}) == ["--tag=_v9"]
    with pytest.raises(rr.RecipeError, match="unknown placeholder"):
        rr.expand("{nope}", {"renders": "/r"})


def test_combine_exit_priority():
    assert rr.combine_exit([0, 0]) == 0
    assert rr.combine_exit([1, 124, 5]) == 124
    assert rr.combine_exit([1, 5]) == 5
    assert rr.combine_exit([1, 3]) == 3


def test_build_ffmpeg_and_ffprobe_match_originals():
    cmd = rr.build_ffmpeg_command("/in.avi", "/out.mp4", 20)
    assert cmd[1:] == ["-y", "-loglevel", "error", "-i", "/in.avi",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-an", "/out.mp4"]
    with pytest.raises(rr.RecipeError):
        rr.build_ffmpeg_command("/in.avi", "/dir/", 20)
    with pytest.raises(rr.RecipeError):
        rr.build_ffmpeg_command("/in.avi", "/out.mp4", 99)
    assert rr.build_ffprobe_command("/out.mp4")[1:] == [
        "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "/out.mp4"
    ]


def test_filter_invalid_and_default_paths(tmp_path, monkeypatch):
    monkeypatch.setattr(rr, "DEFAULT_ROOTS", (str(tmp_path / "missing"),))
    with pytest.raises(rr.RecipeError, match="no --root"):
        rr.default_paths(None, env={})
    root = tmp_path / "game"
    root.mkdir()
    paths = rr.default_paths(str(root), env={})
    assert paths["project"].endswith("godot_slice")
    assert paths["renders"].endswith("renders")
    # log_dir falls back under the game when the well-known folder is absent... unless it exists on this box
    # Override via env:
    paths = rr.default_paths(str(root), env={"HBT_LOG_DIR": str(tmp_path / "L")})
    assert paths["log_dir"] == str(tmp_path / "L")


def test_cli_requires_recipe(capsys):
    assert rr.main([]) == 2
    assert "recipe_runner: error:" in capsys.readouterr().err
