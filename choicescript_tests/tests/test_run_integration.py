import shutil
import unittest

from hbt_cs import run


@unittest.skipUnless(shutil.which("node") and shutil.which("git"), "needs node and git")
class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run.ensure_choicescript()

    def test_real_rules_pass(self):
        res = run.run_suite(range(0, 6), 6, [], [], 3)
        bad = [(r["seed"], r["violations"]) for r in res if r["violations"] or not r["quick"] or not r["random"]]
        self.assertEqual(bad, [])

    def test_steered_tags_pass(self):
        res = run.run_suite(range(0, 3), 6, ["time_of_day=night", "habits=athletic", "lab_passed=true"], [], 3)
        self.assertTrue(all(r["quick"] and r["random"] and not r["violations"] for r in res), [r["violations"] for r in res])
        self.assertTrue(all(r["tags"]["athletic"] == 80 for r in res))

    def test_deliberate_bugs_are_caught(self):
        for m in ("tool_without_lab", "punch_down", "bus_after_cutoff", "first_fall_low_athletic", "pile_on_free", "boundary_ignored"):
            res = run.run_suite(range(0, 40), 10, [], [m], 7)
            self.assertTrue(any(r["violations"] for r in res), f"{m} was not caught")

    def test_trace_checker_alone_catches_a_bug(self):
        res = run.run_suite(range(0, 40), 10, [], ["tool_without_lab"], 7, soft=True)
        self.assertTrue(any(v["source"] == "trace" for r in res for v in r["violations"]))


if __name__ == "__main__":
    unittest.main()
