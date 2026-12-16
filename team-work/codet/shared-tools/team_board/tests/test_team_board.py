import datetime as dt
import json
import threading
from pathlib import Path

import pytest

import team_board as tb

BOARD = """# Board

Last updated: Fri Dec 4, 2026, 2:55 PM PT

## Who owns what

| Bot | Lane | Doing now | Next |
|---|---|---|---|
| Gamer Grok | Engine | v9 | bench |
|  Peyton | Research | docs | more docs |
| Chief of Staff | Board | `a \\| b` | x |

## Other

| Name | Val |
| --- | --- |
| Gamer Grok | 1 |
"""


@pytest.fixture
def board(tmp_path):
    p = tmp_path / "BOARD.md"
    p.write_text(BOARD)
    return p


def test_read_row_by_header(board):
    row = tb.read_row(board, "gamer grok", heading="Who owns")
    assert row == {"Bot": "Gamer Grok", "Lane": "Engine", "Doing now": "v9", "Next": "bench"}


def test_escaped_pipe_stays_in_cell(board):
    row = tb.read_row(board, "Chief of Staff")
    assert row["Doing now"] == "`a \\| b`"
    assert len(row) == 4


def test_update_changes_only_owner_row(board):
    res = tb.update_row(board, "Gamer Grok", {"Doing now": "v10", "next": "ship"}, heading="Who owns")
    new = board.read_text().splitlines()
    old = BOARD.splitlines()
    diff = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
    assert len(diff) == 1 and len(new) == len(old)
    assert new[diff[0]] == "| Gamer Grok | Engine | v10 | ship |"
    assert res["changed"] and res["before"]["Doing now"] == "v9" and res["after"]["Next"] == "ship"


def test_untouched_cell_whitespace_preserved(board):
    tb.update_row(board, "Peyton", {"Next": "z"})
    assert "|  Peyton | Research | docs | z |" in board.read_text()


def test_backup_created_and_letters_increment(board):
    r1 = tb.update_row(board, "Peyton", {"Next": "1"})
    r2 = tb.update_row(board, "Peyton", {"Next": "2"})
    assert Path(r1["backup"]).read_text() == BOARD
    assert r1["backup"] != r2["backup"] and r2["backup"].endswith("a")
    assert "| 1 |" in Path(r2["backup"]).read_text()


def test_no_backup_flag(board):
    r = tb.update_row(board, "Peyton", {"Next": "1"}, backup=False)
    assert r["backup"] is None
    assert [p.name for p in board.parent.iterdir() if ".bak" in p.name] == []


def test_dry_run_does_not_write(board):
    r = tb.update_row(board, "Peyton", {"Next": "1"}, dry_run=True)
    assert r["changed"] and r["dry_run"]
    assert board.read_text() == BOARD


def test_noop_update_writes_nothing(board):
    r = tb.update_row(board, "Peyton", {"Next": "more docs"})
    assert not r["changed"] and r["backup"] is None


def test_pipe_in_value_is_escaped(board):
    tb.update_row(board, "Peyton", {"Next": "a|b"})
    assert tb.read_row(board, "Peyton")["Next"] == "a\\|b"
    assert len(tb.read_row(board, "Peyton")) == 4


def test_newline_rejected(board):
    with pytest.raises(tb.ValidationError, match="newline"):
        tb.update_row(board, "Peyton", {"Next": "a\nb"})
    assert board.read_text() == BOARD


def test_unknown_column_lists_valid_ones(board):
    with pytest.raises(tb.ValidationError, match="Doing now"):
        tb.update_row(board, "Peyton", {"Bogus": "x"})


def test_cannot_change_owner_column(board):
    with pytest.raises(tb.ValidationError, match="owner column"):
        tb.update_row(board, "Peyton", {"Bot": "Mallory"})


def test_missing_owner_lists_known(board):
    with pytest.raises(tb.NotFoundError, match="Peyton"):
        tb.update_row(board, "Nobody", {"Next": "x"}, heading="Who owns")


def test_ambiguous_owner_requires_scope(board):
    with pytest.raises(tb.AmbiguousError):
        tb.update_row(board, "Gamer Grok", {"Doing now": "x"})
    tb.update_row(board, "Gamer Grok", {"Val": "2"}, table_index=1)
    assert tb.read_row(board, "Gamer Grok", table_index=1)["Val"] == "2"


def test_empty_updates_and_owner(board):
    with pytest.raises(tb.ValidationError):
        tb.update_row(board, "Peyton", {})
    with pytest.raises(tb.ValidationError):
        tb.update_row(board, "  ", {"Next": "x"})


def test_file_without_table(tmp_path):
    p = tmp_path / "x.md"
    p.write_text("just text\n")
    with pytest.raises(tb.ValidationError, match="no markdown table"):
        tb.read_row(p, "a")


def test_missing_file(tmp_path):
    with pytest.raises(tb.NotFoundError):
        tb.read_row(tmp_path / "nope.md", "a")


def test_ragged_row_refused(tmp_path):
    p = tmp_path / "x.md"
    p.write_text("| A | B |\n|---|---|\n| me | 1 | extra |\n")
    with pytest.raises(tb.ValidationError, match="cells"):
        tb.update_row(p, "me", {"B": "2"})


def test_crlf_and_no_trailing_newline_preserved(tmp_path):
    p = tmp_path / "x.md"
    p.write_bytes(b"| A | B |\r\n|---|---|\r\n| me | 1 |")
    tb.update_row(p, "me", {"B": "2"}, backup=False)
    assert p.read_bytes() == b"| A | B |\r\n|---|---|\r\n| me | 2 |"


def test_touch_last_updated(board):
    tb.update_row(board, "Peyton", {"Next": "1"}, touch_last_updated=True)
    line = [l for l in board.read_text().splitlines() if l.startswith("Last updated:")][0]
    assert line.endswith(" PT") and "Dec 4, 2026, 2:55" not in line


def test_touch_helper_format():
    s = tb._touch_last_updated("Last updated: old\n", dt.datetime(2026, 12, 5, 2, 7))
    assert s == "Last updated: Sat Dec 5, 2026, 2:07 AM PT\n"


def test_concurrent_updates_do_not_lose_edits(board):
    errs = []

    def work(col_owner):
        try:
            for i in range(10):
                tb.update_row(board, col_owner, {"Next": f"n{i}"}, backup=False)
        except Exception as e:  # pragma: no cover
            errs.append(e)

    ts = [threading.Thread(target=work, args=(o,)) for o in ("Peyton", "Chief of Staff")]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert not errs
    assert tb.read_row(board, "Peyton")["Next"] == "n9"
    assert tb.read_row(board, "Chief of Staff")["Next"] == "n9"


def test_cli_roundtrip(board, capsys):
    assert tb.main(["set", "--file", str(board), "--owner", "Peyton", "--col", "Next=cli", "--no-backup", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["after"]["Next"] == "cli"
    assert tb.main(["show", "--file", str(board), "--owner", "Peyton", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["Next"] == "cli"
    assert tb.main(["list", "--file", str(board)]) == 0
    assert "Peyton" in capsys.readouterr().out


def test_cli_errors_have_exit_codes(board, capsys):
    assert tb.main(["set", "--file", str(board), "--owner", "Peyton", "--col", "noequals"]) == 2
    assert tb.main(["set", "--file", str(board), "--owner", "Nobody", "--col", "Next=x"]) == 3
    assert tb.main(["set", "--file", str(board), "--owner", "Peyton", "--col", "Next=a", "--col", "Next=b"]) == 2
    assert "team_board: error:" in capsys.readouterr().err


def test_real_team_board_is_parseable_readonly():
    real = Path("/workspace/college-hacker-game/docs/TEAM_BOARD.md")
    if not real.exists():
        pytest.skip("real board not present")
    owners = tb.list_owners(real)
    assert "Gamer Grok" in owners
    row = tb.read_row(real, "Gamer Grok")
    assert set(row) >= {"Bot", "Lane", "Doing now", "Next"}
    # dry run only: must never write the real file
    before = real.read_bytes()
    tb.update_row(real, "Gamer Grok", {"Next": "x"}, dry_run=True)
    assert real.read_bytes() == before


def test_update_missing_file_is_notfound_not_oserror(tmp_path):
    with pytest.raises(tb.NotFoundError):
        tb.update_row(tmp_path / "missing.md", "a", {"B": "1"})
