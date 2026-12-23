import json
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
CLI = HERE / "pass_sheet.py"


def shot(path: Path, size=(160, 90), bg=(90, 70, 60), box=None, color=(220, 200, 120)):
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", size, bg)
    if box:
        ImageDraw.Draw(im).rectangle(box, fill=color)
    im.save(path)


@pytest.fixture
def passes(tmp_path):
    a, b, c = tmp_path / "p3", tmp_path / "p4", tmp_path / "p5"
    for d, box in ((a, None), (b, (20, 20, 80, 60)), (c, (20, 20, 120, 70))):
        for name in ("jules_golden_face3.png", "mara_golden_face3.png", "theo_lineup.png"):
            shot(d / name, box=box)
    return a, b, c


def run(*args):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)], capture_output=True, text=True)


def test_sheet_and_reports(passes, tmp_path):
    a, b, c = passes
    sheet = tmp_path / "sheet.png"
    r = run("--pass", "pass 3=%s" % a, "--pass", "pass 4=%s" % b, "--pass", "pass 5=%s" % c,
            "--sheet", sheet, "--json-out", tmp_path / "r.json", "--md-out", tmp_path / "r.md", "--quiet")
    assert r.returncode == 0, r.stderr
    assert sheet.exists() and Image.open(sheet).size[0] > 300
    rep = json.loads((tmp_path / "r.json").read_text())
    assert rep["summary"]["passes"] == 3 and rep["summary"]["shots"] == 3
    cells = {(x["shot"], x["pass"]): x for x in rep["cells"]}
    assert cells[("jules_golden_face3.png", "pass 4")]["vs_prev"]["diff_pct"] > 1
    assert cells[("jules_golden_face3.png", "pass 5")]["vs_baseline"]["against"] == "pass 3"
    assert "pass 3" in (tmp_path / "r.md").read_text()


def test_deterministic_outputs(passes, tmp_path):
    a, b, c = passes
    for tag in ("x", "y"):
        r = run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--pass", "c=%s" % c, "--sheet", tmp_path / (tag + ".png"),
                "--json-out", tmp_path / (tag + ".json"), "--quiet")
        assert r.returncode == 0
    assert (tmp_path / "x.png").read_bytes() == (tmp_path / "y.png").read_bytes()
    assert (tmp_path / "x.json").read_bytes() == (tmp_path / "y.json").read_bytes()


def test_guard_detects_regression(passes, tmp_path):
    a, b, _ = passes
    r = run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--guard", "theo_*", "--quiet")
    assert r.returncode == 1
    r = run("--pass", "a=%s" % a, "--pass", "a2=%s" % a, "--guard", "*", "--quiet")
    assert r.returncode == 0


def test_expect_change_flags_unapplied_pass(passes, tmp_path):
    a, b, _ = passes
    assert run("--pass", "a=%s" % a, "--pass", "same=%s" % a, "--expect-change", "same", "--quiet").returncode == 1
    assert run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--expect-change", "b", "--quiet").returncode == 0
    assert run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--expect-change", "a", "--quiet").returncode == 2


def test_missing_shots(passes, tmp_path):
    a, b, _ = passes
    (b / "mara_golden_face3.png").unlink()
    r = run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--json-out", tmp_path / "r.json",
            "--sheet", tmp_path / "s.png", "--quiet")
    assert r.returncode == 0
    rep = json.loads((tmp_path / "r.json").read_text())
    assert rep["summary"]["missing"] == 1
    r = run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--fail-on-missing", "--quiet")
    assert r.returncode == 1
    r = run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--keys", "common", "--json-out", tmp_path / "c.json", "--quiet")
    assert json.loads((tmp_path / "c.json").read_text())["summary"]["shots"] == 2


def test_include_exclude_and_rows(passes, tmp_path):
    a, b, _ = passes
    r = run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--include", "face3", "--exclude", "mara",
            "--rows", "shots", "--json-out", tmp_path / "r.json", "--sheet", tmp_path / "s.jpg", "--quiet")
    assert r.returncode == 0
    rep = json.loads((tmp_path / "r.json").read_text())
    assert rep["shots"] == ["jules_golden_face3.png"] and rep["rows"] == "shots"


def test_size_mismatch_reported(passes, tmp_path):
    a, b, _ = passes
    shot(b / "theo_lineup.png", size=(200, 90), box=(1, 1, 10, 10))
    run("--pass", "a=%s" % a, "--pass", "b=%s" % b, "--json-out", tmp_path / "r.json", "--quiet")
    rep = json.loads((tmp_path / "r.json").read_text())
    assert rep["summary"]["size_mismatch"] >= 1


def test_bad_input_exit_2(passes, tmp_path):
    a, b, _ = passes
    assert run().returncode == 2
    assert run("--pass", "nope").returncode == 2
    assert run("--pass", "a=%s" % (tmp_path / "missing")).returncode == 2
    assert run("--pass", "a=%s" % a, "--baseline", "zz", "--quiet").returncode == 2
    assert run("--pass", "a=%s" % a, "--pass", "a=%s" % b, "--quiet").returncode == 2
    assert run("--pass", "a=%s" % a, "--include", "(", "--quiet").returncode == 2
    assert run("--pass", "a=%s" % a, "--cell-width", "5", "--quiet").returncode == 2
    empty = tmp_path / "empty"
    empty.mkdir()
    assert run("--pass", "e=%s" % empty, "--quiet").returncode == 2
