import os, tempfile, unittest
from labs import last_bus_lab as L


class LabTests(unittest.TestCase):
    def setUp(self):
        self.profile = os.path.join(tempfile.mkdtemp(), "p.json")

    def test_story_in_data(self):
        want = L.truth(L.load_rows())
        self.assertLess(want["dean_avg"], 1.0)  # "empty"
        self.assertEqual(want["busiest_stop"], "Cafe Row")
        self.assertGreater(want["corrected_avg_by_stop"]["Cafe Row"], 3.0)
        self.assertGreater(want["faulty_rows"], 5)

    def test_reference_passes_and_unlocks(self):
        r = L.evaluate(L.REFERENCE_SOLUTION, self.profile)
        self.assertTrue(r["passed"]); self.assertEqual(r["score"], 1.0)
        self.assertTrue(r["unlocked"]); self.assertEqual(r["tools"], [L.TOOL])
        self.assertEqual(r["receipt"]["dataset_sha256"], L.dataset_hash())
        r2 = L.evaluate(L.REFERENCE_SOLUTION, self.profile)
        self.assertFalse(r2["unlocked"]); self.assertEqual(r2["tools"], [L.TOOL])
        self.assertEqual(r2["receipt"]["prev"], r["receipt"]["hash"])

    def test_naive_solution_fails_no_unlock(self):
        naive = ('def analyze(rows):\n    last=[r for r in rows if r["route"]=="LAST"]\n'
                 '    d=sum(int(r["boardings"]) for r in last)/len(last)\n'
                 '    return {"dean_avg": round(d,2), "faulty_rows": 0, "corrected_avg_by_stop": {}, "busiest_stop": "Library Loop"}\n')
        r = L.evaluate(naive, self.profile)
        self.assertFalse(r["passed"]); self.assertFalse(r["unlocked"]); self.assertEqual(r["tools"], [])
        self.assertTrue(r["checks"]["dean_avg"])

    def test_starter_fails(self):
        self.assertFalse(L.evaluate(L.STARTER, self.profile)["passed"])

    def test_malicious_submission_blocked(self):
        r = L.evaluate("import os\ndef analyze(rows):\n    return os.listdir('/')", self.profile)
        self.assertFalse(r["passed"]); self.assertEqual(r["error"], "policy")

    def test_cli_demo(self):
        self.assertEqual(L.demo(["--solve", "--profile", self.profile]), 0)


if __name__ == "__main__":
    unittest.main()
