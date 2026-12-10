"""Read-only tests for tools/campusos_drift.py. Never writes into the live campus_os or tools/campusos trees."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import campusos_drift as cd  # noqa: E402

LIVE_LEFT = Path("/workspace/college-hacker-game/campus_os")
LIVE_RIGHT = Path("/workspace/college-hacker-game/tools/campusos")


def pair(tmp_path, left, right):
    L, R = tmp_path / "campus_os", tmp_path / "tools" / "campusos"
    L.mkdir(parents=True)
    R.mkdir(parents=True)
    for rel, body in left.items():
        p = L / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body if isinstance(body, bytes) else body.encode())
    for rel, body in right.items():
        p = R / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body if isinstance(body, bytes) else body.encode())
    return L, R


def test_identical_and_only_sides(tmp_path):
    L, R = pair(tmp_path, {"vfs.py": "same\n", "only_l.py": "l\n"},
                {"vfs.py": "same\n", "only_r.py": "r\n"})
    rep = cd.compare_trees(L, R)
    assert not any(d.path == "vfs.py" for d in rep.diffs)
    assert rep.identical == ["vfs.py"]
    assert rep.only_left == ["only_l.py"]
    assert rep.only_right == ["only_r.py"]
    assert rep.has_drift and "only_l.py" in cd.format_report(rep)


def test_line_counts_and_optional_unified(tmp_path):
    L, R = pair(tmp_path, {"sandbox.py": "a\nb\nc\n"}, {"sandbox.py": "a\nB\nc\nD\n"})
    rep = cd.compare_trees(L, R, unified=True)
    d = rep.diffs[0]
    assert d.path == "sandbox.py" and not d.identical and not d.binary
    assert d.left_lines == 3 and d.right_lines == 4
    assert d.removed == 1 and d.added == 2
    assert d.unified and "-b" in d.unified and "+B" in d.unified and "+D" in d.unified
    text = cd.format_report(rep, unified=True)
    assert "3 → 4 lines  +2 -1" in text and "+B" in text


def test_skips_pycache_and_pyc(tmp_path):
    L, R = pair(tmp_path, {"vfs.py": "x\n"}, {"vfs.py": "x\n"})
    (L / "__pycache__").mkdir()
    (L / "__pycache__" / "vfs.cpython-313.pyc").write_bytes(b"\x00")
    (R / "vfs.pyc").write_bytes(b"\x00")
    (R / "keep.py").write_text("y\n")
    rep = cd.compare_trees(L, R)
    assert "__pycache__" not in " ".join(rep.only_left + rep.only_right + rep.overlap)
    assert all(not p.endswith(".pyc") for p in rep.only_right + rep.overlap)
    assert "keep.py" in rep.only_right


def test_includes_audit_hidden_dir(tmp_path):
    L, R = pair(tmp_path, {"vfs.py": "x\n"}, {"vfs.py": "x\n"})
    (R / ".audit").mkdir()
    (R / ".audit" / "report.md").write_text("r\n")
    rep = cd.compare_trees(L, R)
    assert ".audit/report.md" in rep.only_right


def test_binary_diff(tmp_path):
    L, R = pair(tmp_path, {"a.bin": b"a\x00b"}, {"a.bin": b"a\x00c"})
    d = cd.compare_trees(L, R).diffs[0]
    assert d.binary and not d.identical and d.added is None


def test_missing_root_is_error(tmp_path):
    rep = cd.compare_trees(tmp_path / "nope", tmp_path / "also")
    assert rep.error and rep.has_drift
    assert cd.main(["--root", str(tmp_path / "missing")]) == 2


def test_cli_json_exit_codes(tmp_path, capsys):
    pair(tmp_path, {"vfs.py": "same\n"}, {"vfs.py": "same\n"})
    assert cd.main(["--left", str(tmp_path / "campus_os"), "--right", str(tmp_path / "tools" / "campusos")]) == 0
    capsys.readouterr()  # drop the human-readable first report
    pair(tmp_path / "b", {"s.py": "a\n"}, {"s.py": "b\n"})
    rc = cd.main(["--left", str(tmp_path / "b" / "campus_os"),
                  "--right", str(tmp_path / "b" / "tools" / "campusos"), "--json"])
    assert rc == 1
    data = json.loads(capsys.readouterr().out)
    assert data["has_drift"] and data["diffs"][0]["path"] == "s.py"


def test_compare_does_not_write(tmp_path):
    L, R = pair(tmp_path, {"vfs.py": "a\n"}, {"vfs.py": "b\n"})
    before = {p: p.stat().st_mtime_ns for p in list(L.rglob("*")) + list(R.rglob("*")) if p.is_file()}
    cd.compare_trees(L, R, unified=True)
    after = {p: p.stat().st_mtime_ns for p in list(L.rglob("*")) + list(R.rglob("*")) if p.is_file()}
    assert before == after


@pytest.mark.skipif(not (LIVE_LEFT.is_dir() and LIVE_RIGHT.is_dir()), reason="live trees not present")
def test_live_trees_readonly_and_structured():
    """Run against the real trees; do not assert zero drift (they have drifted)."""
    def fp(root):
        return {(p.relative_to(root).as_posix(), p.stat().st_mtime_ns, p.stat().st_size)
                for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    before_l, before_r = fp(LIVE_LEFT), fp(LIVE_RIGHT)
    rep = cd.compare_trees(LIVE_LEFT, LIVE_RIGHT)
    assert "sandbox.py" in rep.overlap and "vfs.py" in rep.overlap
    assert fp(LIVE_LEFT) == before_l and fp(LIVE_RIGHT) == before_r
    # defender.py lives only on the audited side
    assert "defender.py" in rep.only_right
