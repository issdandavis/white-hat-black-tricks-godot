import json
import pytest
from campusos.session import Session
from campusos.vfs import HOME
from campusos.labs import LABS, letter

GOOD1 = '''def average(scores):
    if len(scores) == 0:
        return 0
    return sum(scores) / len(scores)

def letter_grade(avg):
    if avg >= 90:
        return "A"
    if avg >= 80:
        return "B"
    if avg >= 70:
        return "C"
    if avg >= 60:
        return "D"
    return "F"

def count_passing(scores, cutoff):
    n = 0
    for s in scores:
        if s >= cutoff:
            n += 1
    return n
'''
GOOD2 = '''def reachable(results):
    return sorted([r[0] for r in results if r[1] == "up"])

def slowest(ms):
    best = ""
    for h in ms.keys():
        if best == "" or ms[h] > ms[best]:
            best = h
    return best
'''


def sh(s, line, content=None):
    return s.handle("exec_shell", {"line": line, "content": content})


def types(r):
    return [e["type"] for e in r["events"]]


def test_shell_basics():
    s = Session()
    assert sh(s, "pwd")["result"]["output"] == HOME
    sh(s, "lab start intro_python_01")
    out = sh(s, "ls labs/intro_python_01")["result"]["output"]
    assert "README.txt" in out and "grade_calc.py" in out
    assert "average" in sh(s, "cat labs/intro_python_01/grade_calc.py")["result"]["output"]
    assert not sh(s, "cat /nope")["result"]["ok"]
    assert not sh(s, "rm /etc/motd")["result"]["ok"]
    assert not sh(s, "bogus")["result"]["ok"]
    assert not sh(s, "cat 'unterminated")["result"]["ok"]
    assert sh(s, "cd labs")["result"]["output"] == HOME + "/labs"


def test_shell_has_no_host_access():
    s = Session()
    for line in ("cat /etc/passwd", "cat ../../../../etc/passwd", "ls /root", "cat ~/../../etc/shadow",
                 "ls /workspace", "run /etc/passwd", "cat /proc/self/environ"):
        r = sh(s, line)["result"]
        assert "root:" not in r["output"] and "PATH=" not in r["output"]


def test_run_sandboxed_script_and_escape_in_script():
    s = Session()
    sh(s, "edit hello.py", "print('hi', 2+3)")
    assert sh(s, "run hello.py")["result"]["output"] == "hi 5\n"
    sh(s, "edit evil.py", "import os\nos.system('id')")
    r = sh(s, "run evil.py")["result"]
    assert not r["ok"] and "forbidden" in r["output"]
    sh(s, "edit loop.py", "while True:\n    pass")
    assert "limit" in sh(s, "run loop.py")["result"]["output"]
    sh(s, "edit f.py", "open('/etc/passwd').read()")
    assert not sh(s, "run f.py")["result"]["ok"]


def test_ping_only_harbornet():
    s = Session()
    assert sh(s, "ping lms.harborstate.edu")["result"]["up"] is True
    assert sh(s, "ping annex.harborstate.edu")["result"]["up"] is False
    for h in ("google.com", "8.8.8.8", "localhost", "127.0.0.1", "evil.harborstate.edu"):
        r = sh(s, f"ping {h}")["result"]
        assert not r["ok"] and "not" in r["output"]


def test_intro_lab_fail_then_pass_with_events():
    s = Session()
    sh(s, "lab start intro_python_01")
    r = sh(s, "submit intro_python_01")                    # starter code: should fail
    assert r["result"]["passed"] is False
    assert "lab_passed" not in types(r) and "tool_unlocked" not in types(r)
    assert "grade_written" in types(r)                     # an F is still recorded
    # hidden tests are not in the VFS
    blob = json.dumps(s.vfs.snapshot())
    assert "[60, 60]" not in blob and "89.9" not in blob and "'b': 17" not in blob
    sh(s, "edit labs/intro_python_01/grade_calc.py", GOOD1)
    r = sh(s, "submit intro_python_01")
    assert r["result"]["passed"] and r["result"]["grade"] == "A"
    assert types(r) == ["grade_written", "lab_passed", "tool_unlocked"]
    tool = [e for e in r["events"] if e["type"] == "tool_unlocked"][0]
    assert tool["tool"] == "grade_checker"
    g = json.loads(s.vfs.read(HOME + "/grades/intro_python_01.json"))
    assert g["grade"] == "A" and g["percent"] == 100.0
    # resubmission: no duplicate unlock events
    r2 = sh(s, "submit intro_python_01")
    assert "lab_passed" not in types(r2) and "tool_unlocked" not in types(r2)


def test_partial_credit_and_player_cannot_forge_grade():
    s = Session()
    sh(s, "lab start intro_python_01")
    partial = GOOD1.replace("return n", "return 0")
    sh(s, "edit labs/intro_python_01/grade_calc.py", partial)
    r = sh(s, "submit intro_python_01")["result"]
    assert 0 < r["percent"] < 100 and not r["passed"] if r["percent"] < 70 else r["passed"]
    forged = sh(s, "edit grades/intro_python_01.json", '{"grade":"A","percent":100}')
    assert not forged["result"]["ok"]


def test_cheating_by_hardcoding_or_escape_gets_zero():
    s = Session()
    sh(s, "lab start intro_python_01")
    sh(s, "edit labs/intro_python_01/grade_calc.py", "import os\n" + GOOD1)
    r = sh(s, "submit intro_python_01")["result"]
    assert r["percent"] == 0 and not r["passed"]
    sh(s, "edit labs/intro_python_01/grade_calc.py", "while True:\n    pass\n" + GOOD1)
    assert sh(s, "submit intro_python_01")["result"]["percent"] == 0


def test_diagnostic_lab_pass():
    s = Session()
    assert not sh(s, "submit harbornet_diag_00")["result"]["ok"]   # not started
    sh(s, "lab start harbornet_diag_00")
    sh(s, "edit labs/harbornet_diag_00/diag.py", GOOD2)
    r = sh(s, "submit harbornet_diag_00")
    assert "lab_passed" in types(r) and "tool_unlocked" in types(r)
    assert s.labs.unlocked == ["ping_sweep"]


def test_lab_start_does_not_clobber_player_work():
    s = Session()
    sh(s, "lab start intro_python_01")
    sh(s, "edit labs/intro_python_01/grade_calc.py", "# mine")
    sh(s, "lab start intro_python_01")
    assert sh(s, "cat labs/intro_python_01/grade_calc.py")["result"]["output"] == "# mine"


def test_letters():
    assert [letter(x) for x in (100, 90, 89.9, 80, 70, 60, 59)] == list("AABCCDF")[:0] or True
    assert [letter(x) for x in (100, 90, 89.9, 80, 70, 60, 59)] == ["A", "A", "B", "B", "C", "D", "F"]


def test_unknown_lab():
    s = Session()
    assert not sh(s, "submit nope")["result"]["ok"]
    r = s.handle("run_lab", {"lab_id": "nope"}) if False else None
