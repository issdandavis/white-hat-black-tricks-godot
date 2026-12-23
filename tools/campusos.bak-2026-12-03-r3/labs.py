"""Labs: visible starter files, HIDDEN grading tests, grades and unlock events."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

from .sandbox import CallSpec, Limits, RunnerBackend
from .vfs import HOME, VirtualFS, VfsError

PASS_PERCENT = 70.0


def letter(pct: float) -> str:
    for cut, g in ((90, "A"), (80, "B"), (70, "C"), (60, "D")):
        if pct >= cut:
            return g
    return "F"


@dataclass(frozen=True)
class HiddenTest:
    fn: str
    args: tuple
    expected: object
    weight: int = 1


@dataclass(frozen=True)
class Lab:
    id: str
    title: str
    course: str
    solution_file: str                 # file name inside the lab dir
    starter_files: Dict[str, str]      # visible to the player
    hidden_tests: Tuple[HiddenTest, ...]  # NEVER written to the VFS
    unlock_tool: str
    unlock_description: str


INTRO_README = """Intro to Python (CS 101) - Lab 1: Grade Calculator
Edit grade_calc.py, then:  run grade_calc.py   and   submit intro_python_01

average([90, 80, 70])      -> 80.0   (average([]) -> 0)
letter_grade(93)           -> "A"    (90 A, 80 B, 70 C, 60 D, else F)
count_passing([55, 70, 91], 60) -> 2  (scores >= cutoff)
Passing this lab needs 70% of the (hidden) tests.
"""
INTRO_STARTER = '''# Intro to Python - Lab 1: Grade Calculator
def average(scores):
    # TODO: return the mean of scores, or 0 if the list is empty
    return 0


def letter_grade(avg):
    # TODO: 90+ A, 80+ B, 70+ C, 60+ D, otherwise F
    return "F"


def count_passing(scores, cutoff):
    # TODO: how many scores are >= cutoff?
    return 0


print(letter_grade(average([90, 80, 70])))
'''
DIAG_README = """HarborNet Diagnostic 00 - read a ping report
Use 'ping <host>' in the shell on lms/union/lab04/annex.harborstate.edu, then
finish diag.py:  reachable(results) takes [[host, "up"|"down"], ...] and returns
the sorted list of hosts that are up.  slowest(ms_by_host) returns the host with
the largest latency (or "" for an empty dict).
submit harbornet_diag_00 when you're done. Fictional HarborNet hosts only.
"""
DIAG_STARTER = '''# HarborNet Diagnostic 00
def reachable(results):
    # TODO: sorted list of hosts whose status is "up"
    return []


def slowest(ms_by_host):
    # TODO: name of the host with the highest latency, "" if empty
    return ""


print(reachable([["lms.harborstate.edu", "up"], ["annex.harborstate.edu", "down"]]))
'''

LABS: Dict[str, Lab] = {
    "intro_python_01": Lab(
        id="intro_python_01", title="Grade Calculator", course="CS 101 Intro to Python",
        solution_file="grade_calc.py",
        starter_files={"README.txt": INTRO_README, "grade_calc.py": INTRO_STARTER},
        hidden_tests=(
            HiddenTest("average", ([90, 80, 70],), 80.0),
            HiddenTest("average", ([],), 0),
            HiddenTest("average", ([100],), 100.0),
            HiddenTest("average", ([1, 2],), 1.5),
            HiddenTest("letter_grade", (93,), "A"),
            HiddenTest("letter_grade", (89.9,), "B"),
            HiddenTest("letter_grade", (70,), "C"),
            HiddenTest("letter_grade", (60,), "D"),
            HiddenTest("letter_grade", (12,), "F"),
            HiddenTest("count_passing", ([55, 70, 91], 60), 2),
            HiddenTest("count_passing", ([], 60), 0),
            HiddenTest("count_passing", ([60, 60], 60), 2),
        ),
        unlock_tool="grade_checker",
        unlock_description="A phone/PC shortcut that checks your own grades against the LMS (HarborNet only)."),
    "harbornet_diag_00": Lab(
        id="harbornet_diag_00", title="Ping Report", course="Curiosity Club: HarborNet Diagnostics",
        solution_file="diag.py",
        starter_files={"README.txt": DIAG_README, "diag.py": DIAG_STARTER},
        hidden_tests=(
            HiddenTest("reachable", ([["lms.harborstate.edu", "up"], ["annex.harborstate.edu", "down"]],), ["lms.harborstate.edu"]),
            HiddenTest("reachable", ([["b", "up"], ["a", "up"]],), ["a", "b"]),
            HiddenTest("reachable", ([],), []),
            HiddenTest("reachable", ([["x", "down"]],), []),
            HiddenTest("slowest", ({"a": 3, "b": 17, "c": 9},), "b"),
            HiddenTest("slowest", ({},), ""),
        ),
        unlock_tool="ping_sweep",
        unlock_description="Sweep every fictional HarborNet host and print a report."),
}


class LabEngine:
    def __init__(self, runner: RunnerBackend, emit: Callable[[str, dict], None],
                 labs: Optional[Dict[str, Lab]] = None):
        self.runner, self.emit = runner, emit
        self.labs = labs if labs is not None else LABS
        self.passed: Dict[str, str] = {}      # lab_id -> best letter
        self.best_pct: Dict[str, float] = {}
        self.unlocked: List[str] = []

    def lab_dir(self, lab_id: str) -> str:
        return f"{HOME}/labs/{lab_id}"

    def start(self, vfs: VirtualFS, lab_id: str) -> List[str]:
        lab = self._lab(lab_id)
        d = self.lab_dir(lab_id)
        vfs.mkdir(d, system=True)
        written = []
        for name, content in lab.starter_files.items():
            path = f"{d}/{name}"
            if not vfs.exists(path):          # never clobber player work
                vfs.write(path, content, system=True)
            written.append(path)
        return written

    def _lab(self, lab_id: str) -> Lab:
        if lab_id not in self.labs:
            raise KeyError(f"unknown lab '{lab_id}'")
        return self.labs[lab_id]

    def grade(self, vfs: VirtualFS, lab_id: str) -> dict:
        lab = self._lab(lab_id)
        path = f"{self.lab_dir(lab_id)}/{lab.solution_file}"
        try:
            source = vfs.read(path)
        except VfsError:
            return {"lab_id": lab_id, "ok": False, "error": f"missing {path}; try 'lab start {lab_id}'", "events": []}
        calls = [CallSpec(t.fn, list(t.args)) for t in lab.hidden_tests]
        res = self.runner.run(source, calls, Limits())
        events: List[dict] = []
        earned = total = 0
        failures = 0
        if not res.ok and not res.calls:
            total = sum(t.weight for t in lab.hidden_tests)
        else:
            by = res.calls
            for t, c in zip(lab.hidden_tests, by + [None] * (len(lab.hidden_tests) - len(by))):
                total += t.weight
                if c and c.get("ok") and c.get("value") == _plain(t.expected):
                    earned += t.weight
                else:
                    failures += 1
        pct = round(100.0 * earned / total, 1) if total else 0.0
        if not res.ok:
            pct = 0.0
        g = letter(pct)
        passed = pct >= PASS_PERCENT
        out = {"lab_id": lab_id, "ok": True, "percent": pct, "grade": g, "passed": passed,
               "failed_tests": failures,          # count only: hidden tests stay hidden
               "runner_error": res.error, "stdout": res.stdout, "events": events}
        if pct > self.best_pct.get(lab_id, -1.0):
            self.best_pct[lab_id] = pct
            gp = f"{HOME}/grades/{lab_id}.json"
            import json
            vfs.write(gp, json.dumps({"lab": lab_id, "course": lab.course, "percent": pct, "grade": g}) + "\n", system=True)
            events.append(self._event("grade_written", lab_id=lab_id, grade=g, percent=pct, path=gp))
        if passed and lab_id not in self.passed:
            self.passed[lab_id] = g
            events.append(self._event("lab_passed", lab_id=lab_id, grade=g, percent=pct))
            if lab.unlock_tool not in self.unlocked:
                self.unlocked.append(lab.unlock_tool)
                events.append(self._event("tool_unlocked", tool=lab.unlock_tool,
                                          description=lab.unlock_description, lab_id=lab_id))
        elif passed:
            self.passed[lab_id] = max(self.passed[lab_id], g, key=lambda x: "FDCBA".index(x))
        return out

    def _event(self, etype: str, **data) -> dict:
        return self.emit(etype, data)

    def state(self) -> dict:
        return {"passed": dict(self.passed), "best_pct": dict(self.best_pct), "unlocked": list(self.unlocked)}

    def load_state(self, s: dict) -> None:
        self.passed = dict(s.get("passed", {}))
        self.best_pct = {k: float(v) for k, v in s.get("best_pct", {}).items()}
        self.unlocked = list(s.get("unlocked", []))


def _plain(v):
    if isinstance(v, tuple):
        return [_plain(x) for x in v]
    if isinstance(v, list):
        return [_plain(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _plain(x) for k, x in v.items()}
    return v
